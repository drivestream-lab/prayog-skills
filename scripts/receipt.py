#!/usr/bin/env python3
"""Check a gate's receipt for one item: the check every step runs on its upstream gate.

Usage: receipt.py <gate> <id> [--repo DIR] [--kind KIND] [--pr N] [--pr-json FILE]

A gate's receipt (contract `receipts`) is three facts on the repo the gate's
pull request merged into:
  attestation  the latest attestation for the gate and item, in an Approve
               review body or a pull-request comment (read together, in time
               order), that passes the same accept rules as policy-gate
               (records.attestation.accept, from .github/prayog/policy.json):
               its author is a decider or attester of the gate whom autonomy
               lets sign this kind, it is not among the change's authors, it
               was not edited by someone else, its digests are valid, and its
               head is the merged head. An ignored attestation never counts.
               A gate that signs nothing (`signs: []`, e.g. harness) takes a
               plain approval instead: an APPROVED review on the merged head
               by a decider of the gate who is not an author of the change
  digests      every signed path still has the digest the attestation recorded
  dropped      nothing the gate drops (check.py's drop list) is still there

Which pull request: --pr N reads that one. Otherwise the merged pull requests
that name the item (title or head branch; listed directly, not through the
search index, which lags): a merged repair pull request (`receipts.repair_title`,
`repair: <gate> <id>`) supersedes the original, so the latest one is checked;
else the latest merged pull request that carries an attestation for the gate
and item. The forge reads are retried briefly (it lags right after a merge).
--pr-json FILE gives the merged pull request without gh: number, headRefOid,
headRefName, author, commits (authors: the git author first, committer, parents), reviews (author, body, state, submittedAt,
editor, commit) and comments (author, body, createdAt, editor).

Refusals, each naming the repair `/sign-gate <gate> <id> --repair`:
  missing-receipt   no accepted attestation for this gate and item (merged
                    without the gate; each ignored one is named with why)
  bypassed-receipt  the only otherwise-valid attestation signs a head that is
                    not the merged head (an admin bypass, or a push after the sign)
  stale-receipt     a signed path changed or went after the gate (edited after it)
  undropped-papers  a paper the gate drops is still on the tree

The kind is --kind, else the `kind:` stamp on the item's artifacts, else (the
papers are dropped or merged away) the branch, the artifacts before the drop,
and the merged pull request's head branch and attestation (pm.resolve_kind).
A signed path that a later gate on the kind path drops by design (its
`drop-at`, e.g. the spec package at integrate) is not stale while that later
gate's own receipt holds. On PASS it prints `upstream: owner/name#PR@head`,
what a downstream attestation names as attest.py --upstream. A GraphQL error
from GitHub is a refusal of its own (graphql-error), never missing-receipt.

An optional gate the repo does not have (`optional_by`: the wave gate under
wave_signoff none or label) has no receipt: it prints `N/A` with the setting
and exits 0, never missing-receipt with a repair nobody can make.

Exit 0 when the receipt holds (or the gate is n/a), 1 otherwise, 2 on a usage
error. Stdlib only.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import attest  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import teams  # noqa: E402


def parse_attestation(text: str) -> dict | None:
    """The `attestation:` block attest.py writes (a fixed YAML shape) as a dict, or None."""
    m = re.search(r"^attestation:\s*$\n((?:[ \t]+.*\n?|\s*\n)+)", text, re.M)
    if not m:
        return None
    out: dict = {}
    key = None
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        top = re.fullmatch(r"  ([a-z-]+):\s*(.*)", line)
        if top:
            key, val = top.groups()
            out[key] = [] if val == "[]" else {} if val in ("{}", "") else val.strip('"')
            continue
        item = re.fullmatch(r"    - (?:([a-z-]+): )?(.*)", line)
        sub = re.fullmatch(r"(    |      )([^\s:][^:]*):\s*(.*)", line)
        if item and key:
            if not isinstance(out[key], list):
                out[key] = []
            out[key].append({item.group(1): item.group(2)} if item.group(1) else item.group(2))
        elif sub and key:
            if isinstance(out[key], list) and out[key] and isinstance(out[key][-1], dict) and sub.group(1) == "      ":
                out[key][-1][sub.group(2)] = sub.group(3)
            elif isinstance(out[key], dict):
                out[key][sub.group(2)] = sub.group(3).strip('"')
    return out


class GraphQLError(RuntimeError):
    """GitHub answered the query with `errors` (a malformed query, or a field the token cannot read)."""


def _gh(repo: Path, *args: str) -> dict | list | None:
    """gh's JSON answer, retried briefly while it is empty; a GraphQL `errors` answer raises GraphQLError
    (never read as "no pull request": that would turn every receipt into missing-receipt)."""
    def read():
        r = subprocess.run(["gh", *args], cwd=repo, capture_output=True, text=True)
        try:
            out = json.loads(r.stdout)
        except json.JSONDecodeError:
            return None
        if isinstance(out, dict) and out.get("errors"):
            raise GraphQLError("; ".join(str((e or {}).get("message") or e) for e in out["errors"]))
        return out if r.returncode == 0 else None
    return pm.retry(read)


def _slug(repo: Path) -> tuple[str, str] | None:
    try:
        url = attest.git(repo, "config", "--get", "remote.origin.url")
    except subprocess.CalledProcessError:
        return None
    m = re.search(r"github\.com[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?$", url)
    return m.groups() if m else None


LIST_Q = ("query($o:String!,$r:String!){repository(owner:$o,name:$r){pullRequests(states:MERGED,first:100,"
          "orderBy:{field:UPDATED_AT,direction:DESC}){nodes{number title headRefName mergedAt}}}}")
VIEW_Q = ("query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){"
          "number title state mergedAt headRefOid headRefName author{login} "
          "commits(first:100){nodes{commit{oid parents{totalCount} authors(first:20){nodes{user{login}}} committer{name email user{login}} signature{isValid wasSignedByGitHub}}}} "
          "reviews(last:100){nodes{author{login} body state submittedAt editor{login} commit{oid}}} "
          "comments(last:100){nodes{author{login} body createdAt editor{login}}}}}}")


def _graphql(repo: Path, query: str, **ints: int) -> dict:
    slug = _slug(repo)
    if not slug:
        return {}
    args = ["api", "graphql", "-f", f"query={query}", "-f", f"o={slug[0]}", "-f", f"r={slug[1]}"]
    args += [f"-F{k}={v}" for k, v in ints.items()]
    return (((_gh(repo, *args) or {}).get("data") or {}).get("repository") or {})


def view(repo: Path, number: int) -> dict | None:
    """The merged pull request in --pr-json's shape (see the module doc), or None."""
    d = _graphql(repo, VIEW_Q, n=number).get("pullRequest")
    if not d:
        return None
    nodes = lambda k: (d.get(k) or {}).get("nodes") or []  # noqa: E731
    login = lambda o: {"login": (o or {}).get("login") or ""}  # noqa: E731
    return {
        "number": d.get("number"), "title": d.get("title") or "", "state": d.get("state"),
        "mergedAt": d.get("mergedAt"), "headRefOid": d.get("headRefOid"), "headRefName": d.get("headRefName") or "",
        "author": login(d.get("author")),
        "commits": [attest.commit_of(c.get("commit") or {}) for c in nodes("commits")],
        "reviews": [{"author": login(r.get("author")), "body": r.get("body") or "", "state": r.get("state"),
                     "submittedAt": r.get("submittedAt") or "", "editor": login(r.get("editor")),
                     "commit": {"oid": (r.get("commit") or {}).get("oid")}} for r in nodes("reviews")],
        "comments": [{"author": login(c.get("author")), "body": c.get("body") or "", "createdAt": c.get("createdAt") or "",
                      "editor": login(c.get("editor"))} for c in nodes("comments")],
    }


def merged_prs(repo: Path, iid: str) -> list[dict]:
    """The merged pull requests that name the item in their title or head branch, latest merge first."""
    nodes = (_graphql(repo, LIST_Q).get("pullRequests") or {}).get("nodes") or []
    hits = [p for p in nodes if iid in (p.get("title") or "") or iid in (p.get("headRefName") or "")]
    return sorted(hits, key=lambda p: p.get("mergedAt") or "", reverse=True)


def policy_file(repo: Path) -> dict | None:
    """The repo's policy.json as written (teams, no people), or None when the repo has none."""
    try:
        return json.loads((repo / pm.contract()["policy_json"]["path"]).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def policy(repo: Path) -> dict | None:
    """policy_file with every decider list read from its team (teams.filled; TeamsUnreadable when a team
    cannot be read)."""
    pol = policy_file(repo)
    return None if pol is None else teams.filled(pol, repo)


def gate_rule(pol: dict, gate: str, kind: str) -> dict:
    """policy.json gates.<gate>, with the kind's own deciders / attesters when they differ (as policy-gate)."""
    base = dict((pol.get("gates") or {}).get(gate) or {})
    over = (base.pop("kinds", None) or {}).get(kind) or {}
    rule = {"decider_team": "", "deciders": [], "attesters": [], **base, **over}
    return rule


def autonomy(pol: dict, act: str, kind: str, gate: str) -> str:
    """human | agent: who may do the act for this gate and kind (policy.json autonomy; sign is keyed by gate,
    then kind; '*' and then human when unset)."""
    rule = (pol.get("autonomy") or {}).get(act) or {}
    if any(isinstance(v, dict) for v in rule.values()):
        rule = rule.get(gate) or rule.get("*") or {}
    return str(rule.get(kind, rule.get("*", "human")))


def is_agent(pol: dict, login: str) -> bool:
    return login.lower() in {a.lower() for a in pol.get("agents") or []}


def allowed(pol: dict, act: str, kind: str, login: str, gate: str) -> bool:
    """An agent identity acts only where autonomy lets an agent do the act; people always may (policy-gate)."""
    return not is_agent(pol, login) or autonomy(pol, act, kind, gate) == "agent"


def _login(post: dict, key: str = "author") -> str:
    return ((post.get(key) or {}).get("login") or "").lower()


def digest_problem(att: dict, gate: str, repo: Path) -> str:
    """'' when the attestation's digests are valid (accept `digests`), else why: the contract's algorithm;
    for a gate that signs artifacts, artifact-paths are exactly the digests' paths and, where facts-head is
    in the local clone, it is an ancestor of the signed head and each digest is the content there."""
    algo = pm.contract()["attestation_digest"]["algorithm"]
    stamp = att.get("stamp") if isinstance(att.get("stamp"), dict) else {}
    lacking = pm.missing_fields("attestation", {k: v for k, v in att.items() if v not in (None, "")}, stamp)
    if lacking:
        return f"it lacks {', '.join(lacking)} (records.attestation)"
    if str(att.get("digest-algorithm")) != algo:
        return f"digest-algorithm {att.get('digest-algorithm')} is not {algo}"
    if not pm.gates()[gate].get("signs"):
        return ""
    paths, digests = att.get("artifact-paths"), att.get("digests")
    if not isinstance(paths, list) or not paths:
        return "it lists no artifact-paths"
    if not isinstance(digests, dict) or set(digests) != set(paths):
        return "its artifact-paths are not the paths of its digests"
    facts, head = str(att.get("facts-head") or ""), str(att.get("head") or "")
    have = lambda ref: re.fullmatch(r"[0-9a-f]{40}", ref) and subprocess.run(  # noqa: E731
        ["git", "-C", str(repo), "cat-file", "-e", f"{ref}^{{commit}}"], capture_output=True).returncode == 0
    if not have(facts):
        return ""  # not fetched here: the stale check reads the merged tree
    if have(head) and subprocess.run(["git", "-C", str(repo), "merge-base", "--is-ancestor", facts, head],
                                     capture_output=True).returncode != 0:
        return f"facts-head {facts[:7]} is not {head[:7]} or an ancestor of it"
    src, tmp = pm.tree_at(repo, facts)
    try:
        for rel in paths:
            if not (src / rel).exists():
                return f"{rel} is not in the repo at facts-head {facts[:7]}"
            if attest.digest(src, rel) != str(digests.get(rel)):
                return f"digest mismatch: {rel} at {facts[:7]} is not the signed content"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return ""


def accept_problem(gate: str, kind: str, repo: Path, pol: dict | None, post: dict, att: dict, pr: dict) -> str:
    """'' when the attestation passes records.attestation.accept apart from `head`, else why it is ignored."""
    who = _login(post)
    if pol is None:
        return f"no {pm.contract()['policy_json']['path']} to read the {gate} deciders from"
    rule = gate_rule(pol, gate, kind)
    if who not in {x.lower() for x in [*rule["deciders"], *rule["attesters"]]}:
        return f"{who} is not a {rule['decider_team'] or gate} decider"
    if not allowed(pol, "sign", kind, who, gate):
        return f"{gate} needs a human signer; {who} is an agent"
    editor = _login(post, "editor")
    if editor and editor != who:
        return f"edited by {editor}"
    if pol.get("independent", True) and who in attest.authors(pr) and not pol.get("gate_self_sign"):
        return f"{who} is an author"
    if pol.get("independent", True) and attest.unattributed(pr):
        return "unattributed commits: " + ", ".join(attest.unattributed(pr))
    return digest_problem(att, gate, repo)


def posts(pr: dict) -> list[dict]:
    """Attestation sources in time order: Approve review bodies and pull-request comments together."""
    out = [dict(r, at=r.get("submittedAt") or "") for r in pr.get("reviews") or [] if r.get("state") == "APPROVED"]
    out += [dict(c, at=c.get("createdAt") or "") for c in pr.get("comments") or []]
    return sorted(out, key=lambda p: p["at"])


def choose(gate: str, iid: str, kind: str, repo: Path, pr: dict | None) -> tuple[dict | None, list[str]]:
    """(the receipt's attestation, why each other one for this gate and item was ignored).

    The latest accepted attestation on the merged head; when there is none, the latest one that fails only
    `head` (check() reports it as bypassed-receipt); else None."""
    if not pr:
        return None, []
    pol = policy(repo)
    accepted, off_head, ignored = [], [], []
    for post in posts(pr):
        att = parse_attestation(post.get("body") or "")
        if not att or att.get("gate") != gate or att.get("item") != iid:
            continue
        why = accept_problem(gate, kind, repo, pol, post, att, pr)
        if why:
            ignored.append(f"{_login(post) or '?'}: {why}")
        elif att.get("head") == pr.get("headRefOid"):
            accepted.append(att)
        else:
            off_head.append(att)
            ignored.append(f"{_login(post)}: head {str(att.get('head'))[:7]} is not the merged head "
                           f"{str(pr.get('headRefOid'))[:7]}")
    return (accepted or off_head or [None])[-1], ignored


def is_repair(gate: str, iid: str, title: str) -> bool:
    return title.strip() == pm.contract()["receipts"]["repair_title"].format(gate=gate, id=iid)


def fetch(gate: str, iid: str, kind: str, repo: Path, pr: str | None) -> dict | None:
    """The merged pull request that holds the receipt (see the module doc), or None."""
    if pr:
        return pm.retry(lambda: view(repo, int(pr)))

    def find() -> dict | None:
        found = merged_prs(repo, iid)
        repairs = [p for p in found if is_repair(gate, iid, p.get("title") or "")]
        for p in repairs[:1] or found:
            v = view(repo, int(p["number"]))
            if not v:
                continue
            if repairs or any((a := parse_attestation(x.get("body") or "")) and a.get("gate") == gate
                              and a.get("item") == iid for x in posts(v)) \
                    or (not pm.gates()[gate].get("signs") and approved_by_decider(gate, kind, repo, v)):
                return v
        return None
    return pm.retry(find)


def approved_by_decider(gate: str, kind: str, repo: Path, pr: dict | None) -> str | None:
    """The login of a decider of the gate (policy.json gates.<gate>.deciders) whom autonomy lets sign, who
    approved the pull request's merged head and is not an author of it (independence), or None."""
    pol = policy(repo)
    if not pr or not pr.get("headRefOid") or pol is None:
        return None
    deciders = {d.lower() for d in gate_rule(pol, gate, kind)["deciders"]}
    for rv in pr.get("reviews") or []:
        who = _login(rv)
        if rv.get("state") == "APPROVED" and (rv.get("commit") or {}).get("oid") == pr["headRefOid"] \
                and who in deciders and allowed(pol, "sign", kind, who, gate) \
                and not (pol.get("independent", True) and who in attest.authors(pr)
                         and not pol.get("gate_self_sign")):
            return who
    return None


def check(gate: str, iid: str, kind: str, repo: Path, att: dict | None, pr: dict | None,
          ignored: list[str] | None = None) -> list[str]:
    fix = pm.contract()["receipts"]["repair"].format(gate=gate, id=iid)
    if att is None and not pm.gates()[gate].get("signs") and approved_by_decider(gate, kind, repo, pr):
        drops, _ = pm.gate_drops(gate, iid, kind, repo)
        return [f"undropped-papers: {d} should have left with the {gate} gate — repair: {fix}" for d in drops]
    if att is None:
        plain = "" if pm.gates()[gate].get("signs") else \
            f" and no approval of the merged head by a {gate} decider who is not an author"
        why = f"; ignored: {'; '.join(ignored)}" if ignored else ""
        return [f"missing-receipt: no accepted {gate} attestation for {iid}{plain} (merged without the gate?){why} "
                f"— repair: {fix}"]
    out = []
    if pr and pr.get("headRefOid") and pr["headRefOid"] != att.get("head"):
        out.append(f"bypassed-receipt: pull request #{pr.get('number')} merged at {pr['headRefOid'][:7]}, but the "
                   f"{gate} attestation signs {str(att.get('head'))[:7]} (an admin bypass or a push after the sign) "
                   f"— repair: {fix}")
    digests = att.get("digests") if isinstance(att.get("digests"), dict) else {}
    path = pm.kind_path(kind)
    later_holds: dict[str, bool] = {}
    for rel, want in digests.items():
        art = pm.artifact_at(repo / rel)
        drop_at = pm.contract()["artifacts"][art].get("drop-at") if art else None
        if drop_at == gate and not (repo / rel).exists():
            continue  # the gate signed it and dropped it in the same pull request (integrate: the closeouts)
        if not (repo / rel).exists() and drop_at in pm.gates() and drop_at in path \
                and gate in path and path.index(drop_at) > path.index(gate):
            if drop_at not in later_holds:
                later_holds[drop_at] = later_receipt_holds(drop_at, iid, kind, repo)
            if later_holds[drop_at]:
                continue  # a later gate dropped it by design (drop-at), and its own receipt holds
            out.append(f"stale-receipt: {rel} is gone; the {drop_at} gate drops it by design, but no {drop_at} "
                       f"receipt holds for {iid} (receipt.py {drop_at} {iid}); while the {drop_at} pull request is "
                       f"open, run this check on its pre-drop commit (git switch --detach <facts-head>) — once it "
                       f"merged, repair: {fix}")
            continue
        if not (repo / rel).exists():
            out.append(f"stale-receipt: {rel} is gone since the {gate} gate signed it — repair: {fix}")
        elif attest.digest(repo, rel) != want:
            out.append(f"stale-receipt: {rel} changed after the {gate} gate signed it — repair: {fix}")
    drops, _ = pm.gate_drops(gate, iid, kind, repo)
    out += [f"undropped-papers: {d} should have left with the {gate} gate — repair: {fix}" for d in drops]
    return out


def later_receipt_holds(gate: str, iid: str, kind: str, repo: Path) -> bool:
    """A later gate's receipt holds: its merged pull request carries an accepted attestation and nothing
    is wrong with it (the drop that removed an earlier gate's signed paths went through that gate)."""
    pr = fetch(gate, iid, kind, repo, None)
    att, ignored = choose(gate, iid, kind, repo, pr)
    return att is not None and not check(gate, iid, kind, repo, att, pr, ignored)


def main(argv: list[str]) -> int:
    args, opts = [], {}
    it = iter(argv[1:])
    for a in it:
        if a in ("--repo", "--kind", "--pr", "--pr-json"):
            opts[a] = next(it, "")
        else:
            args.append(a)
    if len(args) != 2 or args[0] not in pm.gates():
        print(__doc__)
        return 2
    gate, iid = args
    repo = Path(opts.get("--repo", ".")).resolve()
    off = pm.optional_gate_off(gate, repo)
    if off:
        print(f"N/A   {gate} receipt for {iid}: {off} in {repo.name} — nothing signs the {gate} gate here, so "
              f"there is no receipt to check (and nothing to repair)")
        return 0
    try:
        kind, bad = pm.resolve_kind(repo, iid, opts.get("--kind"))
        pr = json.loads(Path(opts["--pr-json"]).read_text(encoding="utf-8")) if "--pr-json" in opts else None
        if bad and bad[0].startswith("unknown-kind:") and not opts.get("--kind"):
            # the papers are gone (dropped, merged): the merged pull request still names the kind
            pr = pr or fetch(gate, iid, None, repo, opts.get("--pr"))
            kind, bad = pm.resolve_kind(repo, iid, None, pr_kinds(gate, iid, pr))
        if bad:
            print(f"REFUSE  {bad[0]}\nFAIL  {gate} receipt for {iid}\n\nNext: receipt.py {gate} {iid} --kind <kind>")
            return 1
        if pr is None:
            pr = fetch(gate, iid, kind, repo, opts.get("--pr"))
        att, ignored = choose(gate, iid, kind, repo, pr)
        refuse = check(gate, iid, kind, repo, att, pr, ignored)
    except GraphQLError as e:
        print(f"REFUSE  graphql-error: GitHub refused the query ({e}) — check gh auth; if it names the query, "
              f"report it against receipt.py\nFAIL  {gate} receipt for {iid}")
        return 1
    except teams.TeamsUnreadable as e:
        print(f"REFUSE  teams-unreadable: {e}\nFAIL  {gate} receipt for {iid}")
        return 1
    for r in refuse:
        print(f"REFUSE  {r}")
    print(f"{'FAIL' if refuse else 'PASS'}  {gate} receipt for {iid}")
    if not refuse and att and pr and pr.get("number"):
        slug = _slug(repo)
        if slug:  # what a downstream attestation names as --upstream
            print(f"upstream: {slug[0]}/{slug[1]}#{pr['number']}@{att.get('head')}")
    return 1 if refuse else 0


def pr_kinds(gate: str, iid: str, pr: dict | None) -> dict[str, str | None]:
    """The kind the merged pull request names: its head branch ({kind}/{id}…) and its attestations for
    the gate and item (pm.resolve_kind hints)."""
    if not pr:
        return {}
    out = {f"pull request #{pr.get('number')} branch {pr.get('headRefName')}":
           pm.kind_from_branch(pr.get("headRefName") or "", iid)}
    for post in posts(pr):
        att = parse_attestation(post.get("body") or "")
        if att and att.get("gate") == gate and att.get("item") == iid:
            out[f"pull request #{pr.get('number')} {gate} attestation by {_login(post)}"] = att.get("kind")
    return out


if __name__ == "__main__":
    sys.exit(main(sys.argv))
