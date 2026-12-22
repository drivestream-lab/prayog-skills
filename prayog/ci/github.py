"""The `prayog` check's GitHub adapter: what the generated workflow runs.

On pull_request_target it reads the pull request through the GitHub API with the workflow's automatic
GITHUB_TOKEN (this repo only), removes the labels a push clears (contract bindings.github.check.removes_on_push)
when a push lands, asks prayog/rules/policy.py (the rules, beside it) for the verdict, and posts it as the
commit status `prayog` on the pull request head. It decides nothing, and it never ends without a status: an
error posts a failure that names the fix.
"""

from __future__ import annotations

import json
import os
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
    POLICY_JSON,
    Verdict,
    base_role,
    classify,
    commit_facts,
    containment,
    description,
    evaluate,
    failure_text,
    load_config,
    next_fix,
    short,
    wanted_drops,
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

    def r(self, tail: str) -> str:
        return f"/repos/{self.repo}{tail}"

    def trusted_config(self) -> dict[str, Any] | None:
        """policy.json from the commit the evaluator itself runs from (the file next to it in the sparse
        checkout): never the pull request's head, so code and configuration come from one harness version.
        None before the policy files exist (the bootstrap PR)."""
        return load_config(self.policy_path)

    def exists(self, path: str, ref: str) -> bool:
        """A file or folder is in the repo at a commit (contents API: 404 when it is not)."""
        try:
            self.req("GET", self.r(f"/contents/{urllib.parse.quote(path.rstrip('/'))}"), params={"ref": ref})
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return False
            raise
        return True

    def tip_contained(self, branch: str, head: str) -> tuple[str, bool] | None:
        """(the branch's tip sha, whether head contains it: the tip is head or an ancestor of it), or None when
        the branch does not exist."""
        try:
            tip = self.req("GET", self.r(f"/branches/{urllib.parse.quote(branch, safe='')}"))["commit"]["sha"]
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                return None
            raise
        if tip == head:
            return tip, True
        got = self.req("GET", self.r(f"/compare/{tip}...{head}"))
        return tip, got.get("status") in ("identical", "ahead")

    def facts(self, pr: dict[str, Any], cfg: dict[str, Any]) -> Facts:
        number = int(pr["number"])
        events = self.paginate(self.r(f"/issues/{number}/events"))
        f = Facts(
            number=number, head_sha=pr["head"]["sha"], head_ref=pr["head"]["ref"], base_ref=pr["base"]["ref"],
            opener=pr["user"]["login"], labels=[lb["name"] for lb in pr.get("labels") or []],
            commits=[commit_facts(c) for c in self.paginate(self.r(f"/pulls/{number}/commits"))],
            files=[{"filename": x["filename"], "status": x.get("status", "")}
                   for x in self.paginate(self.r(f"/pulls/{number}/files"))],
            label_events=[{"event": e.get("event"), "label": (e.get("label") or {}).get("name"),
                           "actor": (e.get("actor") or {}).get("login")} for e in events
                          if e.get("event") in ("labeled", "unlabeled")],
        )
        rules = containment(cfg, classify(f.head_ref, cfg) or {}, base_role(f.base_ref, cfg) or "")
        if rules:
            f.tips = {r["branch"]: tip for r in rules if (tip := self.tip_contained(r["branch"], f.head_sha))}
        f.present = {p for p in wanted_drops(cfg, f.head_ref, f.base_ref) if self.exists(p, f.head_sha)}
        return f

    def status(self, sha: str, v: Verdict, run_url: str) -> None:
        self.req("POST", self.r(f"/statuses/{sha}"), {"state": v.state, "context": v.context,
                                                      "description": description(v.why), "target_url": run_url})


def _summary(lines: list[str]) -> None:
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    print("\n".join(lines))
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")


def run(gh: GitHub, event: dict[str, Any], run_url: str) -> int:
    pr = event.get("pull_request") or {}
    if not pr:
        print("no pull request for this event")
        return 0
    try:
        cfg = gh.trusted_config()
        if cfg is None:
            print(f"{BOOTSTRAP}: no {POLICY_JSON} on the base branch yet")
            return 0
        if base_role(pr["base"]["ref"], cfg) is None:
            print(f"base {pr['base']['ref']}: not a governed branch")
            return 0
        if event.get("action") == "synchronize":
            names = {lb["name"] for lb in pr.get("labels") or []}
            for label in cfg.get("removes_on_push") or []:
                if label in names:
                    gh.req("DELETE", gh.r(f"/issues/{pr['number']}/labels/{urllib.parse.quote(label, safe='')}"))
                    print(f"removed {label}: new push {short(pr['head']['sha'])}")
            pr = gh.req("GET", gh.r(f"/pulls/{pr['number']}"))
        f = gh.facts(pr, cfg)
        v = evaluate(cfg, f)
    except Exception as exc:  # never end without a status: post the failure and its fix, then fail the job
        if isinstance(exc, ConfigError):
            print(f"FAIL  {exc}", file=sys.stderr)
        else:
            traceback.print_exc()
        why = failure_text(exc)
        gh.status(pr["head"]["sha"], Verdict(False, why, [next_fix(exc)]), run_url)
        _summary([f"## prayog on #{pr['number']}: failure — {why}", f"  - NEXT: {next_fix(exc)}"])
        return 1
    gh.status(f.head_sha, v, run_url)
    _summary([f"## prayog on #{f.number} ({f.head_ref} → {f.base_ref}, head {short(f.head_sha)}): {v.state} — "
              f"{v.why}", *[f"  - NEXT: {n}" for n in v.needs]])
    return 0


def main(argv: list[str]) -> int:
    if len(argv) > 1:
        print("usage: python3 -m prayog.ci.github (the prayog workflow, on pull_request_target)", file=sys.stderr)
        return 2
    gh = GitHub(os.environ["GITHUB_TOKEN"], os.environ["GITHUB_REPOSITORY"],
                os.environ.get("GITHUB_API_URL", "https://api.github.com"))
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as fh:
        event = json.load(fh)
    run_url = (f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{gh.repo}/actions/runs/"
               f"{os.environ.get('GITHUB_RUN_ID', '')}")
    return run(gh, event, run_url)


if __name__ == "__main__":  # the workflow: PYTHONPATH=.github/prayog python3 -m prayog.ci.github
    sys.exit(main(sys.argv))
