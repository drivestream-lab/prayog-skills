#!/usr/bin/env python3
"""Print a gate attestation for the decider to paste into the Approve review.

Usage: attest.py <gate> <id> --pr NUMBER --facts-ref SHA --signer LOGIN
                 --actor-type human|agent [--model MODEL] [--kind KIND]
                 [--repo DIR] [--upstream owner/name#PR@SHA ...]

Nobody writes digests by hand (sign-gate). Run it in the repo the gate's pull
request lives in, on the head you approve, after the drop is committed
(sign-gate § Drop, then sign). Everything comes from the gate's contract
declaration (references/gate-script.md). No gate name is written here:

  head            the current commit (the one that merges)
  facts-head      the commit the gate's facts were read at (before the drop)
  digest-algorithm  the contract's digest algorithm (records.attestation.digest)
  artifact-paths  what the gate `signs`, resolved as check.py resolves it, read
                  at facts-head (a gate may sign what it drops: integrate signs
                  the closeouts and drops them in the same pull request)
  digests         the contract's digest rule for each of those paths at facts-head
  upstream-heads  required when the gate's `upstream` gate is on the item's
                  kind path (`--upstream owner/name#PR@SHA`)
  stamp           stamp_fields: sign-gate's skill-version, role = the gate's
                  decider (or the kind's, `decider_from`), act = sign, actor =
                  --signer, actor-type, model (n/a for a person)

It refuses (FAIL, exit 1):
  - a gate whose decider is none (policy-review guards it, not an attestation)
  - uncommitted changes
  - a pull request it cannot read (fails closed: no head, no attestation)
  - a draft pull request, or a HEAD that is not the pull request's head
    (both reads are retried briefly first: the forge lags right after a push)
  - a signer among the change's authors (the pull request author or a commit
    author) when the contract's independence rule names the reviewer
    `not-an-author`
  - a missing --upstream when the upstream gate is on the kind path
  - a gate that signs artifacts of which none exists for the item

Exit 0, 1 with a reason, 2 on a usage error. Stdlib only.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

FLAGS = ("--pr", "--facts-ref", "--repo", "--upstream", "--signer", "--actor-type", "--model", "--kind")


def _hash(data: bytes) -> str:
    return hashlib.new(pm.contract()["attestation_digest"]["algorithm"], data).hexdigest()


def file_digest(p: Path) -> str:
    return _hash(p.read_bytes())


def digest(repo: Path, rel: str) -> str:
    """The contract's digest (attestation_digest): a file's hash, or a folder's sorted
    `{path} {file-digest}` lines."""
    p = repo / rel
    if p.is_file():
        return file_digest(p)
    lines = sorted(f"{f.relative_to(repo).as_posix()} {file_digest(f)}" for f in p.rglob("*") if f.is_file())
    return _hash(("\n".join(lines) + "\n").encode("utf-8"))


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()


def read_pr(repo: Path, number: str) -> dict | None:
    """The pull request's head, draft state and authors, or None when it cannot be read."""
    r = subprocess.run(["gh", "pr", "view", number, "--json", "headRefOid,isDraft,author,commits"],
                       cwd=repo, capture_output=True, text=True)
    try:
        pr = json.loads(r.stdout) if r.returncode == 0 else None
    except json.JSONDecodeError:
        return None
    return pr if isinstance(pr, dict) and pr.get("headRefOid") else None


def authors(pr: dict) -> set[str]:
    """The change's authors (independence.authors): the opener and every commit author, a merge
    commit's excepted when the read says so (`parents` count)."""
    logins = {(pr.get("author") or {}).get("login", "")}
    logins |= {a.get("login", "") for c in pr.get("commits") or [] if int(c.get("parents") or 0) < 2
               for a in c.get("authors") or []}
    return {x.lower() for x in logins if x}


def refusal(gate: str, iid: str, opts: dict, repo: Path, kind: str, head: str) -> str | None:
    c = pm.contract()
    if pm.gate_decider(gate, kind) in ("", "none"):
        return f"the {gate} gate has no decider ({pm.gates()[gate].get('enforced_by', 'its policy check')} guards it); " \
               f"there is nothing to attest"
    if git(repo, "status", "--porcelain"):
        return "uncommitted changes — commit the drop and push it, then attest the pushed head"
    n = opts["--pr"]
    # the forge lags right after a push: re-read briefly until the head shows (pm.retry)
    pr = pm.retry(lambda: read_pr(repo, n), lambda p: p is not None and p["headRefOid"] == head)
    if pr is None:
        return f"cannot read pull request #{n}'s head — check gh auth and the network, then re-run (nothing is attested)"
    if pr.get("isDraft"):
        return f"pull request #{n} is a draft — mark it ready for review first"
    if pr["headRefOid"] != head:
        return f"HEAD {head[:7]} is not pull request #{n}'s head {pr['headRefOid'][:7]} — push the drop (git push), " \
               f"then re-run"
    if c["independence"].get("reviewer") == "not-an-author" and opts["--signer"].lower() in authors(pr):
        return f"{opts['--signer']} is among pull request #{n}'s authors; the signer must not be an author " \
               f"(independence) — another member of the {pm.gate_decider(gate, kind)} team signs"
    up = pm.gates()[gate].get("upstream")
    if up and up in pm.kind_path(kind) and not opts.get("--upstream"):
        return f"a {gate} attestation names the signed {up} gate — add --upstream owner/name#PR@SHA " \
               f"(the merged {up} pull request and its attested head)"
    return None


def main(argv: list[str]) -> int:
    args = argv[1:]
    opts: dict = {"--upstream": []}
    while any(f in args for f in FLAGS):
        f = next(f for f in FLAGS if f in args)
        i = args.index(f)
        if i + 1 >= len(args):
            print(__doc__)
            return 2
        if f == "--upstream":
            opts[f].append(args[i + 1])
        else:
            opts[f] = args[i + 1]
        args = args[:i] + args[i + 2:]
    need = ("--pr", "--facts-ref", "--signer", "--actor-type")
    if len(args) != 2 or any(f not in opts for f in need) or opts["--actor-type"] not in ("human", "agent") \
            or (opts["--actor-type"] == "agent" and not opts.get("--model")):
        print(__doc__)
        return 2
    gate, iid = args
    if gate not in pm.gates():
        print(f"FAIL  {gate!r} is not a contract gate ({', '.join(pm.gates())})")
        return 1
    repo = Path(opts.get("--repo", ".")).resolve()
    kind, bad = pm.resolve_kind(repo, iid, opts.get("--kind"))
    if bad:
        print(f"FAIL  {bad[0]}\n\nNext: attest.py {gate} {iid} … --kind <kind>")
        return 1
    if gate not in pm.kind_path(kind):
        print(f"FAIL  the {kind} path has no {gate} gate")
        return 1
    head = git(repo, "rev-parse", "HEAD")
    why = refusal(gate, iid, opts, repo, kind, head)
    if why:
        print(f"FAIL  {why}")
        return 1
    ups = []
    for u in opts["--upstream"]:
        m = re.fullmatch(r"([\w.-]+/[\w.-]+)#(\d+)@([0-9a-f]{40})", u)
        if not m:
            print(f"FAIL  --upstream {u!r} is not owner/name#PR@SHA")
            return 1
        ups.append(m.groups())
    facts = git(repo, "rev-parse", opts["--facts-ref"])
    src, tmp = (repo, None) if facts == head else pm.tree_at(repo, facts)
    try:
        paths = pm.signed_paths(gate, iid, src)
        digests = {p: digest(src, p) for p in paths}
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    if pm.gates()[gate].get("signs") and not paths:
        print(f"FAIL  no artifact the {gate} gate signs ({', '.join(pm.gates()[gate]['signs'])}) exists for {iid} "
              f"in {repo.name} at {facts[:7]}")
        return 1
    slug = re.sub(r"\.git$", "", re.sub(r"^.*github\.com[:/]", "", git(repo, "config", "--get", "remote.origin.url")))
    skill = pm.contract()["nodes"][gate].get("skill") or "sign-gate"
    ver = re.search(r"^\| skill-version \| (\S+) \|$",
                    (pm.ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8"), re.M)
    stamp = {"contract-version": '"3"', "skill": skill, "skill-version": ver.group(1) if ver else "",
             "kind": kind, "repo": slug, "role": pm.gate_decider(gate, kind), "lane": pm.lane_of(skill) or "",
             "act": "sign", "actor": opts["--signer"], "actor-type": opts["--actor-type"],
             "model": opts.get("--model") or "n/a"}
    out = ["attestation:", f"  item: {iid}", f"  kind: {kind}", f"  gate: {gate}", f"  repo: {slug}",
           f"  pull-request: {int(opts['--pr'])}", f"  head: {head}", f"  facts-head: {facts}",
           f"  digest-algorithm: {pm.contract()['attestation_digest']['algorithm']}",
           "  artifact-paths:" + ("" if paths else " []")] + [f"    - {p}" for p in paths]
    out += ["  digests:" + ("" if paths else " {}")] + [f"    {p}: {digests[p]}" for p in paths]
    out += ["  upstream-heads:" + ("" if ups else " []")]
    out += [f"    - repo: {r}\n      pull-request: {n}\n      head: {h}" for r, n, h in ups]
    out += ["  stamp:"] + [f"    {k}: {stamp[k]}" for k in pm.contract()["stamp_fields"]]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
