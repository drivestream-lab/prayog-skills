#!/usr/bin/env python3
"""Check a gate's receipt for one item: the check every step runs on its upstream gate.

Usage: receipt.py <gate> <id> [--repo DIR] [--kind KIND] [--pr N]
                  [--attestation FILE --pr-json FILE]

A gate's receipt (contract `receipts`) is three facts on the repo the gate's
pull request merged into:
  attestation  the gate's attestation (attest.py) is on the merged pull request
               (an Approve review body or a pull-request comment), on its merged head.
               A gate that signs nothing (`signs: []`, e.g. harness) takes a plain
               approval instead: an APPROVED review on the merged head by a decider
               of the gate (.github/prayog/policy.json gates.<gate>.deciders) who is
               not an author of the change
  digests      every signed path still has the digest the attestation recorded
  dropped      nothing the gate drops (check.py's drop list) is still there

The attestation is read with gh from the merged pull requests that mention the
item (--pr N reads that one). --attestation FILE (a review body) and --pr-json
FILE (`gh pr view N --json number,headRefOid,state,author,commits,reviews`)
give the same inputs without gh.

Refusals, each naming the repair `/sign-gate <gate> <id> --repair`:
  missing-receipt   no attestation for this gate and item (merged without the gate)
  bypassed-receipt  the attestation's head is not the merged head (an admin
                    bypass, or a push after the sign)
  stale-receipt     a signed path changed or went after the gate (edited after it)
  undropped-papers  a paper the gate drops is still on the tree

Exit 0 when the receipt holds, 1 otherwise, 2 on a usage error. Stdlib only.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import attest  # noqa: E402
import prayog_manifest as pm  # noqa: E402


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


def _gh(repo: Path, *args: str) -> dict | list | None:
    r = subprocess.run(["gh", *args], cwd=repo, capture_output=True, text=True)
    try:
        return json.loads(r.stdout) if r.returncode == 0 else None
    except json.JSONDecodeError:
        return None


def fetch(gate: str, iid: str, repo: Path, pr: str | None) -> tuple[dict | None, dict | None]:
    """(the latest attestation for gate+item, its merged pull request) from the forge."""
    nums = [pr] if pr else [str(p["number"]) for p in _gh(repo, "pr", "list", "--state", "merged", "--search", iid,
                                                       "--json", "number") or []]
    for n in nums:
        view = _gh(repo, "pr", "view", n, "--json", "number,headRefOid,state,author,commits,reviews,comments") or {}
        posts = (view.get("reviews") or []) + (view.get("comments") or [])  # records.attestation.location
        for rv in reversed(posts):
            att = parse_attestation(rv.get("body") or "")
            if att and att.get("gate") == gate and att.get("item") == iid:
                return att, view
        if view and (pr or (not pm.gates()[gate].get("signs") and approved_by_decider(gate, repo, view))):
            return None, view
    return None, None


def approved_by_decider(gate: str, repo: Path, pr: dict | None) -> str | None:
    """The login of a decider of the gate (policy.json gates.<gate>.deciders) who approved the
    pull request's merged head and is not an author of it (independence), or None."""
    if not pr or not pr.get("headRefOid"):
        return None
    try:
        pol = json.loads((repo / pm.contract()["policy_json"]["path"]).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    deciders = {d.lower() for d in ((pol.get("gates") or {}).get(gate) or {}).get("deciders") or []}
    for rv in pr.get("reviews") or []:
        who = ((rv.get("author") or {}).get("login") or "").lower()
        if rv.get("state") == "APPROVED" and (rv.get("commit") or {}).get("oid") == pr["headRefOid"] \
                and who in deciders and who not in attest.authors(pr):
            return who
    return None


def check(gate: str, iid: str, kind: str, repo: Path, att: dict | None, pr: dict | None) -> list[str]:
    fix = pm.contract()["receipts"]["repair"].format(gate=gate, id=iid)
    if att is None and not pm.gates()[gate].get("signs") and approved_by_decider(gate, repo, pr):
        drops, _ = pm.gate_drops(gate, iid, kind, repo)
        return [f"undropped-papers: {d} should have left with the {gate} gate — repair: {fix}" for d in drops]
    if att is None:
        plain = "" if pm.gates()[gate].get("signs") else \
            f" and no approval of the merged head by a {gate} decider who is not an author"
        return [f"missing-receipt: no {gate} attestation for {iid}{plain} (merged without the gate?) — repair: {fix}"]
    out = []
    if pr and pr.get("headRefOid") and pr["headRefOid"] != att.get("head"):
        out.append(f"bypassed-receipt: pull request #{pr.get('number')} merged at {pr['headRefOid'][:7]}, but the "
                   f"{gate} attestation signs {str(att.get('head'))[:7]} (an admin bypass or a push after the sign) "
                   f"— repair: {fix}")
    digests = att.get("digests") if isinstance(att.get("digests"), dict) else {}
    for rel, want in digests.items():
        art = pm.artifact_at(repo / rel)
        if art and pm.contract()["artifacts"][art].get("drop-at") == gate and not (repo / rel).exists():
            continue  # the gate signed it and dropped it in the same pull request (integrate: the closeouts)
        if not (repo / rel).exists():
            out.append(f"stale-receipt: {rel} is gone since the {gate} gate signed it — repair: {fix}")
        elif attest.digest(repo, rel) != want:
            out.append(f"stale-receipt: {rel} changed after the {gate} gate signed it — repair: {fix}")
    drops, _ = pm.gate_drops(gate, iid, kind, repo)
    out += [f"undropped-papers: {d} should have left with the {gate} gate — repair: {fix}" for d in drops]
    return out


def main(argv: list[str]) -> int:
    args, opts = [], {}
    it = iter(argv[1:])
    for a in it:
        if a in ("--repo", "--kind", "--pr", "--attestation", "--pr-json"):
            opts[a] = next(it, "")
        else:
            args.append(a)
    if len(args) != 2 or args[0] not in pm.gates() or ("--attestation" in opts) != ("--pr-json" in opts):
        print(__doc__)
        return 2
    gate, iid = args
    repo = Path(opts.get("--repo", ".")).resolve()
    kind, bad = pm.resolve_kind(repo, iid, opts.get("--kind"))
    if bad:
        print(f"REFUSE  {bad[0]}\nFAIL  {gate} receipt for {iid}\n\nNext: receipt.py {gate} {iid} --kind <kind>")
        return 1
    if "--attestation" in opts:
        att = parse_attestation(Path(opts["--attestation"]).read_text(encoding="utf-8"))
        pr = json.loads(Path(opts["--pr-json"]).read_text(encoding="utf-8"))
        att = att if att and att.get("gate") == gate and att.get("item") == iid else None
    else:
        att, pr = fetch(gate, iid, repo, opts.get("--pr"))
    refuse = check(gate, iid, kind, repo, att, pr)
    for r in refuse:
        print(f"REFUSE  {r}")
    print(f"{'FAIL' if refuse else 'PASS'}  {gate} receipt for {iid}")
    return 1 if refuse else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
