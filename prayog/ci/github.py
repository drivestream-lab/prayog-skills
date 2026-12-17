"""The policy checks' GitHub adapter: what the generated workflows run.

It reads the pull request, the push or the comment through the GitHub API,
fills the decider teams live with the policy token (fails closed without it),
asks prayog/rules/policy.py (the rules, beside it) for the verdicts, and posts them as
commit statuses, an audit issue or a check annotation. It decides nothing.

Modes (argv[1]):
  evaluate      policy.yml: posts the commit statuses policy-review, policy-gate and
                (into integration / release) policy-audit on the PR head, and removes
                task/verified in the same job when a push lands (synchronize). A task PR (into the feature
                branch, or a shortcut task PR into the integration branch) gets policy-review; a held PR or
                item ticket (the hold label) fails policy-review and policy-gate.
  audit         policy-audit.yml: a push to an integration or feature branch must come
                from a merged pull request whose policy statuses passed on its head and
                were posted by policy.yml on a trusted event (provenance). A finding
                posts policy-audit=failure and opens an issue with a NEXT line. The merge that
                first adds the policy files passes when its gate passes on its head.
  branch-name   policy-branch-name.yml: the head branch is a branch kind the base accepts.
  merge-source  policy-merge-source.yml: the head's branch kind may merge into the base, and the head meets
                its containment rules (an integrate branch contains the tip of feature/{id}: compare API).
"""

from __future__ import annotations

import base64
import json
import os
import re
import sys
import traceback
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from prayog.rules.policy import (  # noqa: E402 — the rules, vendored beside this file
    BOOTSTRAP,
    ConfigError,
    Facts,
    HARNESS_FIX,
    POLICY_JSON,
    Verdict,
    algorithm,
    audit_next,
    audit_prefix,
    audit_push,
    audit_title,
    audited_branch,
    base_role,
    bootstrap_finding,
    branch_name_verdict,
    classify,
    commit_facts,
    containment,
    content_digest,
    description,
    drop_paths,
    evaluate,
    failure_text,
    fill_teams,
    item_id_fields,
    load_config,
    merge_source_verdict,
    next_fix,
    parse_attestation,
    pr_kind,
    short,
    token_fix,
)

class GitHub:
    def __init__(self, token: str, repo: str, api: str = "https://api.github.com",
                 policy_path: str = POLICY_JSON) -> None:
        self.token, self.repo, self.api = token, repo, api.rstrip("/")
        self.policy_path = policy_path

    def req(self, method: str, path: str, body: Any = None, params: dict[str, Any] | None = None) -> Any:
        url = self.api + path + ("?" + urllib.parse.urlencode(params) if params else "")
        data = json.dumps(body).encode() if body is not None else None
        rq = urllib.request.Request(url, data=data, method=method, headers={
            "Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "prayog-policy"})
        with urllib.request.urlopen(rq, timeout=30) as resp:
            raw = resp.read()
        return json.loads(raw) if raw else {}

    def paginate(self, path: str, params: dict[str, Any] | None = None) -> list[Any]:
        out: list[Any] = []
        page = 1
        while True:
            got = self.req("GET", path, params={**(params or {}), "per_page": 100, "page": page})
            items = got if isinstance(got, list) else []
            out += items
            if len(items) < 100:
                return out
            page += 1

    def graphql(self, query: str, variables: dict[str, Any]) -> dict[str, Any]:
        return self.req("POST", "/graphql", {"query": query, "variables": variables}).get("data") or {}

    def team_members(self, token: str, org: str, team: str) -> list[str]:
        """A team's members, read with the policy token (GITHUB_TOKEN cannot read org teams)."""
        return [m["login"] for m in GitHub(token, self.repo, self.api).paginate(f"/orgs/{org}/teams/{team}/members")]

    def r(self, tail: str) -> str:
        return f"/repos/{self.repo}{tail}"

    def config(self, ref: str) -> dict[str, Any]:
        got = self.req("GET", self.r(f"/contents/{POLICY_JSON}"), params={"ref": ref})
        return json.loads(base64.b64decode(got["content"]).decode("utf-8"))

    def has_config(self, ref: str) -> bool:
        try:
            self.config(ref)
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return False
            raise
        return True

    def trusted_config(self) -> dict[str, Any] | None:
        """policy.json from the commit the evaluator itself runs from (the file next to it in the sparse
        checkout): never the pull request's base or head, so a branch cut before a harness bump cannot pair
        a new evaluator with an old configuration. None before the policy files exist (the bootstrap PR)."""
        return load_config(self.policy_path)

    def open_findings(self, branch: str) -> list[str]:
        prefix = audit_prefix(branch)
        return [i["title"] for i in self.paginate(self.r("/issues"), {"state": "open"})
                if "pull_request" not in i and str(i.get("title", "")).startswith(prefix)]

    def file_digests(self, sha: str, paths: list[str], algo: str = "sha256") -> dict[str, str] | None:
        """path → content digest for the files at a commit under the given paths, read through the API (one
        recursive tree, then each blob); None when the tree is too large to list in one read."""
        tree = self.req("GET", self.r(f"/git/trees/{sha}"), params={"recursive": "1"})
        if tree.get("truncated"):
            return None
        out: dict[str, str] = {}
        for e in tree.get("tree") or []:
            path = e.get("path", "")
            if e.get("type") != "blob" or not any(path == p or path.startswith(p.rstrip("/") + "/") for p in paths):
                continue
            blob = self.req("GET", self.r(f"/git/blobs/{e['sha']}"))
            out[path] = content_digest(base64.b64decode(blob.get("content") or ""), algo)
        return out

    def exists(self, path: str, ref: str) -> bool:
        """A file or folder is in the repo at a commit (contents API: 404 when it is not)."""
        try:
            self.req("GET", self.r(f"/contents/{urllib.parse.quote(path.rstrip('/'))}"), params={"ref": ref})
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return False
            raise
        return True

    def is_ancestor(self, sha: str, head: str) -> bool:
        """sha is head or an ancestor of it (compare API: identical or ahead)."""
        if sha == head:
            return True
        try:
            got = self.req("GET", self.r(f"/compare/{sha}...{head}"))
        except urllib.error.HTTPError:
            return False
        return got.get("status") in ("identical", "ahead")

    def tip_contained(self, branch: str, head: str) -> tuple[str, bool] | None:
        """(the branch's tip sha, whether head contains it: the tip is head or an ancestor of it), or None when
        the branch does not exist."""
        try:
            tip = self.req("GET", self.r(f"/branches/{urllib.parse.quote(branch, safe='')}"))["commit"]["sha"]
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            raise
        return tip, self.is_ancestor(tip, head)

    def signed_contents(self, f: Facts, algo: str) -> None:
        """Read the files each attestation on the current head signs, at the head and at its facts-head (when
        that is the head or an ancestor of it), into f.contents; the facts-heads that are, into f.ancestors."""
        wanted: dict[str, set[str]] = {}
        for note in f.notes:
            got = parse_attestation(note.get("body") or "")
            paths = (got or {}).get("artifact-paths")
            if not got or got.get("head") != f.head_sha or not isinstance(paths, list):
                continue
            facts_head = str(got.get("facts-head") or "")
            if not re.fullmatch(r"[0-9a-f]{40}", facts_head) or not (
                    facts_head in f.ancestors or self.is_ancestor(facts_head, f.head_sha)):
                continue
            f.ancestors.add(facts_head)
            for ref in (f.head_sha, facts_head):
                wanted.setdefault(ref, set()).update(str(p) for p in paths)
        for ref, paths in wanted.items():
            read = self.file_digests(ref, sorted(paths), algo)
            if read is not None:
                f.contents[ref] = read

    def item_ticket(self, cfg: dict[str, Any], kind: str, item: str) -> dict[str, Any] | None:
        """The item ticket of an item ({repo, number, labels}), or None when there is none to be found. An id whose
        format names the repo and the intake issue (BUG-{repo}-{issue}) is that issue; any other id is the issue
        in a programme repo whose body carries the whole board marker (policy.json board_marker). The id is a
        well-formed item id (the branch pattern matched it), and is sent as a query parameter only."""
        org = str(cfg.get("org") or "")
        repos = set((cfg.get("repo_codes") or {}).keys())
        fields = item_id_fields(cfg, kind, item)
        if fields.get("repo") and fields.get("issue"):
            name = next((n for n, c in (cfg.get("repo_codes") or {}).items() if c == fields["repo"]), "")
            if not name:
                return None
            got = self.req("GET", f"/repos/{org}/{name}/issues/{int(fields['issue'])}")
            if got.get("pull_request"):
                return None
            return {"repo": name, "number": got["number"], "labels": [lb["name"] for lb in got.get("labels") or []]}
        marker = str(cfg.get("board_marker") or "").replace("{key}", item)
        if not marker:
            return None
        quoted = marker.removeprefix("<!--").strip()
        got = self.req("GET", "/search/issues", params={"q": f'"{quoted}" in:body org:{org} is:issue', "per_page": 20})
        for hit in got.get("items") or []:
            name = str(hit.get("repository_url") or "").rsplit("/", 1)[-1]
            if marker in str(hit.get("body") or "") and (not repos or name in repos):
                return {"repo": name, "number": hit["number"], "labels": [lb["name"] for lb in hit.get("labels") or []]}
        return None

    def ticket_hold(self, cfg: dict[str, Any], head: dict[str, str], kind: str) -> dict[str, str] | None:
        """The hold on the pull request's item ticket ({where, by}: who added the hold label, from the ticket's
        events), or None when the ticket carries no hold or cannot be read (the run log says which)."""
        label = str(cfg.get("hold_label") or "")
        item = head.get("id", "")
        if not label or not item:
            return None
        try:
            ticket = self.item_ticket(cfg, kind, item)
            if not ticket or label not in ticket["labels"]:
                return None
            where = f"{cfg.get('org')}/{ticket['repo']}#{ticket['number']}"
            events = self.paginate(f"/repos/{cfg.get('org')}/{ticket['repo']}/issues/{ticket['number']}/events")
        except (urllib.error.URLError, KeyError, ValueError) as exc:
            print(f"item ticket of {item} not read ({exc}): its hold is not checked")
            return None
        by = next(((e.get("actor") or {}).get("login", "") for e in reversed(events)
                   if e.get("event") == "labeled" and (e.get("label") or {}).get("name") == label), "")
        return {"where": where, "by": by}

    def facts(self, number: int, cfg: dict[str, Any]) -> Facts:
        pr = self.req("GET", self.r(f"/pulls/{number}"))
        commits = self.paginate(self.r(f"/pulls/{number}/commits"))
        reviews = self.paginate(self.r(f"/pulls/{number}/reviews"))
        files = self.paginate(self.r(f"/pulls/{number}/files"))
        events = self.paginate(self.r(f"/issues/{number}/events"))
        owner, name = self.repo.split("/", 1)
        q = ("query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){"
             "comments(last:100){nodes{author{login} body editor{login} url}}"
             "reviews(last:100){nodes{author{login} body state editor{login} url}}}}}")
        d = ((self.graphql(q, {"o": owner, "r": name, "n": number}).get("repository") or {}).get("pullRequest") or {})
        notes = [*((d.get("comments") or {}).get("nodes") or []),
                 *[n for n in ((d.get("reviews") or {}).get("nodes") or []) if n.get("state") == "APPROVED"]]
        f = Facts(
            number=number, head_sha=pr["head"]["sha"], head_ref=pr["head"]["ref"], base_ref=pr["base"]["ref"],
            opener=pr["user"]["login"], title=str(pr.get("title") or ""), draft=bool(pr.get("draft")),
            labels=[lb["name"] for lb in pr.get("labels") or []],
            commits=[commit_facts(c) for c in commits],
            reviews=[{"user": (r.get("user") or {}).get("login"), "state": r.get("state"),
                      "commit_id": r.get("commit_id")} for r in reviews],
            files=[{"filename": x["filename"], "status": x.get("status", "")} for x in files],
            label_events=[{"event": e.get("event"), "label": (e.get("label") or {}).get("name"),
                           "actor": (e.get("actor") or {}).get("login")} for e in events
                          if e.get("event") in ("labeled", "unlabeled")],
            notes=[{"author": (n.get("author") or {}).get("login"), "body": n.get("body") or "",
                    "editor": (n.get("editor") or {}).get("login"), "url": n.get("url")} for n in notes],
        )
        self.signed_contents(f, algorithm(cfg))
        head = classify(f.head_ref, cfg) or {}
        rules = containment(cfg, head, base_role(f.base_ref, cfg) or "")
        if rules:
            f.tips = {r["branch"]: tip for r in rules if (tip := self.tip_contained(r["branch"], f.head_sha))}
        item = head.get("id", "")
        drops = sorted({p for g in (cfg.get("gates") or {}) for p in drop_paths(cfg, g, item)}) if item else []
        if drops:
            f.present = {p for p in drops if self.exists(p, f.head_sha)}
        audited = audited_branch(cfg, f.head_ref)
        if audited:
            f.open_findings = self.open_findings(audited)
        if cfg.get("hold_label") not in f.labels:
            f.held = self.ticket_hold(cfg, head, head.get("kind") or pr_kind(f, cfg))
        if head.get("type") == "closeout" and cfg.get("wave_signoff") == "label":
            title = f"{head.get('id')} wave {head.get('wave')}: {cfg['repo']}"
            issues = self.paginate(self.r("/issues"), {"state": "all", "labels": cfg["wave_label"]})
            f.wave_accepted = any(str(i.get("title", "")).startswith(title) for i in issues)
        return f

    def status(self, sha: str, v: Verdict, run_url: str) -> None:
        self.req("POST", self.r(f"/statuses/{sha}"), {"state": v.state, "context": v.context,
                                                      "description": description(v.why), "target_url": run_url})


def live_teams(gh: GitHub, cfg: dict[str, Any], token: str) -> None:
    """fill_teams from the teams read live with the policy token. Fails closed (ConfigError) when the token is
    missing or cannot read a team: a check that cannot tell who may sign never passes."""
    if not token:
        raise ConfigError(f"no POLICY_TOKEN: the decider teams cannot be read — {token_fix(cfg)}", token_fix(cfg))
    teams: dict[str, list[str]] = {}

    def members(team: str) -> list[str]:
        if team not in teams:
            try:
                teams[team] = gh.team_members(token, str(cfg["org"]), team)
            except urllib.error.HTTPError as exc:
                raise ConfigError(f"the team {cfg['org']}/{team} cannot be read (HTTP {exc.code}) — "
                                  f"{token_fix(cfg)}", token_fix(cfg)) from exc
        return teams[team]

    fill_teams(cfg, members)


def _log_failure(exc: BaseException) -> None:
    """The job log: a known refusal (ConfigError) is its message and fix; anything else is a bug, so its traceback."""
    if isinstance(exc, ConfigError):
        print(f"FAIL  {exc}", file=sys.stderr)
    else:
        traceback.print_exc()


def _summary(lines: list[str]) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    print("\n".join(lines))
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")


def _pr_number(gh: GitHub, event_name: str, event: dict[str, Any]) -> int | None:
    if event_name == "workflow_run":
        wr = event.get("workflow_run") or {}
        prs = wr.get("pull_requests") or []
        if prs:
            return int(prs[0]["number"])
        owner = ((wr.get("head_repository") or {}).get("owner") or {}).get("login", "")
        listed = gh.paginate(gh.r("/pulls"), {"state": "open", "head": f"{owner}:{wr.get('head_branch')}"})
        hit = next((p for p in listed if p["head"]["sha"] == wr.get("head_sha")), listed[0] if listed else None)
        return int(hit["number"]) if hit else None
    if event_name == "issue_comment":
        issue = event.get("issue") or {}
        return int(issue["number"]) if issue.get("pull_request") else None
    pr = event.get("pull_request") or {}
    return int(pr["number"]) if pr else None


def run_evaluate(gh: GitHub, event_name: str, event: dict[str, Any], run_url: str) -> int:
    number = _pr_number(gh, event_name, event)
    if number is None:
        print("no pull request for this event")
        return 0
    pr = gh.req("GET", gh.r(f"/pulls/{number}"))
    cfg: dict[str, Any] | None = None
    try:
        cfg = gh.trusted_config()
        return _evaluate_pr(gh, event_name, event, run_url, number, pr, cfg)
    except Exception as exc:  # never end without a status: post the failure and its fix, then fail the job
        _log_failure(exc)
        why = failure_text(exc)
        role = base_role(pr["base"]["ref"], cfg) if cfg else None
        contexts = (cfg or {}).get("role_checks", {}).get(role) if role else None
        for context in contexts or ["policy-gate"]:
            gh.status(pr["head"]["sha"], Verdict(context, False, why, [next_fix(exc)]), run_url)
        _summary([f"## policy on #{number}: failure — {why}", f"  - NEXT: {next_fix(exc)}"])
        return 1


def _evaluate_pr(gh: GitHub, event_name: str, event: dict[str, Any], run_url: str, number: int,
                 pr: dict[str, Any], cfg: dict[str, Any] | None) -> int:
    if cfg is None:
        print(f"{BOOTSTRAP}: no {POLICY_JSON} on the default branch yet")
        return 0
    if base_role(pr["base"]["ref"], cfg) is None:
        print(f"base {pr['base']['ref']}: not a governed branch")
        return 0
    if event_name == "pull_request_target" and event.get("action") == "synchronize":
        names = {lb["name"] for lb in pr.get("labels") or []}
        for label in cfg.get("remove_on_push") or []:
            if label in names:
                gh.req("DELETE", gh.r(f"/issues/{number}/labels/{urllib.parse.quote(label)}"))
                print(f"removed {label}: new push {short(pr['head']['sha'])}")
    live_teams(gh, cfg, os.environ.get("POLICY_TOKEN", ""))
    f = gh.facts(number, cfg)
    verdicts = evaluate(cfg, f)
    lines = [f"## policy on #{number} ({f.head_ref} → {f.base_ref}, head {short(f.head_sha)})"]
    for v in verdicts:
        gh.status(f.head_sha, v, run_url)
        lines.append(f"- **{v.context}**: {v.state} — {v.why}")
        lines += [f"  - NEXT: {n}" for n in v.needs]
    _summary(lines)
    return 0


def run_audit(gh: GitHub, event: dict[str, Any], actor: str, run_url: str) -> int:
    branch = str(event.get("ref", "")).removeprefix("refs/heads/")
    sha = event.get("after") or os.environ.get("GITHUB_SHA", "")
    try:
        cfg = gh.trusted_config()
        if cfg is None:
            raise ConfigError(f"no {POLICY_JSON} in the checkout the evaluator runs from — {HARNESS_FIX}")
        live_teams(gh, cfg, os.environ.get("POLICY_TOKEN", ""))
        return _audit_push(gh, cfg, branch, sha, actor, run_url)
    except Exception as exc:  # never end without a status
        _log_failure(exc)
        why = failure_text(exc)
        gh.status(sha, Verdict("policy-audit", False, why, [next_fix(exc)]), run_url)
        _summary([f"## policy-audit {branch} {short(sha)}: failure — {why}", f"  - NEXT: {next_fix(exc)}"])
        return 1


def _audit_push(gh: GitHub, cfg: dict[str, Any], branch: str, sha: str, actor: str, run_url: str) -> int:
    prs = gh.req("GET", gh.r(f"/commits/{sha}/pulls"))
    pr = next((p for p in prs if p.get("merged_at") and p["base"]["ref"] == branch and p.get("merge_commit_sha") == sha),
              None)
    statuses: dict[str, dict[str, Any]] = {}
    runs: dict[str, dict[str, Any]] = {}
    info = None
    if pr:
        info = {"number": pr["number"], "head": pr["head"]["sha"], "merged_by": (pr.get("merged_by") or {}).get("login")}
        for s in gh.paginate(gh.r(f"/commits/{pr['head']['sha']}/statuses")):  # newest first
            statuses.setdefault(s["context"], {"state": s["state"], "creator": (s.get("creator") or {}).get("login"),
                                               "run_id": (re.search(r"/actions/runs/(\d+)", s.get("target_url") or "")
                                                          or [None, None])[1]})
        for s in statuses.values():
            rid = s.get("run_id")
            if rid and rid not in runs:
                try:
                    run = gh.req("GET", gh.r(f"/actions/runs/{rid}"))
                    runs[rid] = {"path": run.get("path"), "event": run.get("event")}
                except urllib.error.HTTPError:
                    pass
    finding = audit_push(cfg, branch, sha, actor, info, statuses, runs)
    f = gh.facts(pr["number"], cfg) if finding and pr else None
    if f and not gh.has_config(pr["base"]["sha"]):
        finding = bootstrap_finding(cfg, f)
        if not finding:
            print(f"PR #{pr['number']} first added the policy files; its gate passes on {short(f.head_sha)}")
    token = os.environ.get("POLICY_TOKEN", "")
    if not finding and token:  # rule-suites need an admin-read token; GITHUB_TOKEN cannot read them
        try:
            suites = GitHub(token, gh.repo, gh.api).req("GET", gh.r("/rulesets/rule-suites"),
                                                        params={"ref": f"refs/heads/{branch}", "rule_suite_result": "bypass"})
            hit = next((s for s in suites if s.get("after_sha") == sha), None)
            if hit:
                finding = f"push {short(sha)} to {branch} bypassed the rulesets (by {hit.get('actor_name')})"
        except urllib.error.HTTPError as exc:
            print(f"rule-suites unreadable ({exc.code})")
    v = Verdict("policy-audit", not finding, finding or f"{branch} {short(sha)}: arrived through a gated pull request")
    gh.status(sha, v, run_url)
    if finding:
        gh.req("POST", gh.r("/issues"), {"title": audit_title(branch, sha), "body": (
            f"{finding}\n\nRun: {run_url}\n\n{audit_next(cfg, branch, sha, f)} policy-gate refuses pull requests "
            f"from {branch} while this issue is open.")})
    _summary([f"## policy-audit {branch} {short(sha)}: {v.state} — {v.why}"])
    return 0


BRANCH_CHECK_NAMES = {"branch-name": "policy-branch-name", "merge-source": "policy-merge-source"}


def _workflow_escape(text: str) -> str:
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def report_branch_check(mode: str, ok: bool, text: str) -> None:
    """A branch check's verdict where the pull request shows it: an annotation on the check run (the description,
    cut to GitHub's 140 characters), the job summary (in full) and the log."""
    check = BRANCH_CHECK_NAMES.get(mode, mode)
    level = "notice" if ok else "error"
    print(f"::{level} title={check}::{_workflow_escape(description(text))}")
    _summary([f"## {check}: {'success' if ok else 'failure'} — {text}"])
    print(("OK: " if ok else "REFUSED: ") + text)


def run_branch_check(mode: str, gh: GitHub, event: dict[str, Any]) -> int:
    """policy-branch-name / policy-merge-source. A check run belongs to the head commit, and every pull request
    with that head shows it, so the verdict names the pull request and head branch it was computed for."""
    pr = event.get("pull_request") or {}
    head, base = pr["head"]["ref"], pr["base"]["ref"]
    try:
        cfg = gh.trusted_config()
        if cfg is None:
            print(f"OK: {BOOTSTRAP}")
            return 0
        if mode == "branch-name":
            ok, why = branch_name_verdict(head, base, cfg)
        else:
            role = base_role(base, cfg)
            got = classify(head, cfg) or {}
            rules = containment(cfg, got, role) if role else []
            tips = {r["branch"]: tip for r in rules if (tip := gh.tip_contained(r["branch"], pr["head"]["sha"]))}
            ok, why = merge_source_verdict(head, base, cfg, tips)
    except Exception as exc:  # never a bare failure: name the fix
        _log_failure(exc)
        ok, why = False, failure_text(exc)
    number = f"#{pr.get('number', '?')}"
    report_branch_check(mode, ok, f"{number} {why}" if why.startswith(head) else f"{number} {head}: {why}")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else ""
    if mode not in ("evaluate", "audit", "branch-name", "merge-source"):
        print("usage: prayog/ci/github.py evaluate|audit|branch-name|merge-source", file=sys.stderr)
        return 2
    gh = GitHub(os.environ["GITHUB_TOKEN"], os.environ["GITHUB_REPOSITORY"],
                os.environ.get("GITHUB_API_URL", "https://api.github.com"))
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as fh:
        event = json.load(fh)
    run_url = (f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{gh.repo}/actions/runs/"
               f"{os.environ.get('GITHUB_RUN_ID', '')}")
    if mode == "evaluate":
        return run_evaluate(gh, os.environ.get("GITHUB_EVENT_NAME", ""), event, run_url)
    if mode == "audit":
        return run_audit(gh, event, os.environ.get("GITHUB_ACTOR", ""), run_url)
    return run_branch_check(mode, gh, event)


if __name__ == "__main__":  # the workflows: PYTHONPATH=.github/prayog python3 -m prayog.ci.github <mode>
    sys.exit(main(sys.argv))
