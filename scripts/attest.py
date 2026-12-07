#!/usr/bin/env python3
"""Print a gate attestation for the decider to paste into the Approve review.

Usage: attest.py <gate> <id> --pr NUMBER --facts-ref SHA [--repo DIR]
                 [--upstream owner/name#PR@SHA ...]

Nobody writes digests by hand (sign-gate). Run it in the repo the gate merges
into, on the head you approve — after the drop is committed (sign-gate § Drop,
then sign). It prints the `attestation:` YAML: `head` is the current commit
(the one that merges), `facts-head` the commit the gate's facts were read at
(before the drop), and `digests` follow the contract's digest rule for every
artifact the gate keeps (`artifact-paths`). The stamp follows sign-gate's
§ Stamp (skill-version read from it, role = the gate's decider, act = sign);
`actor`, `actor-type` and `model` are left for the signer.

It refuses when the tree has uncommitted changes, when HEAD is not the pull
request's head on GitHub (push first), or when a spec attestation names no
upstream PRD head (`--upstream owner/meta#PR@SHA`).

Exit 0, or 1 with a reason. Stdlib only.
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

KEEP = {"prd": ["prd"], "spec": ["spec", "work-manifest", "test-cases"]}


def file_digest(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def digest(repo: Path, rel: str) -> str:
    """The contract's digest: a file's sha256, or a folder's sorted `{path} {file-digest}` lines."""
    p = repo / rel
    if p.is_file():
        return file_digest(p)
    lines = sorted(f"{f.relative_to(repo).as_posix()} {file_digest(f)}" for f in p.rglob("*") if f.is_file())
    return hashlib.sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()


def artifact_paths(repo: Path, gate: str, iid: str) -> list[str]:
    arts = pm.contract()["artifacts"]
    paths = [arts[a]["path"].replace("{id}", iid) for a in KEEP.get(gate, [])]
    if gate == "spec":
        sm = pm.manifest((repo / "docs" / "spec" / iid / "spec.md").read_text(encoding="utf-8"))[0] or {}
        paths += [d["adr"] for d in sm.get("decisions") or [] if isinstance(d, dict) and d.get("adr")]
    return [p for p in paths if (repo / p).exists()]


def main(argv: list[str]) -> int:
    args = argv[1:]
    opts: dict[str, list[str]] = {}
    for flag in ("--pr", "--facts-ref", "--repo", "--upstream"):
        while flag in args:
            i = args.index(flag)
            opts.setdefault(flag, []).append(args[i + 1])
            args = args[:i] + args[i + 2:]
    if len(args) != 2 or "--pr" not in opts or "--facts-ref" not in opts:
        print(__doc__)
        return 2
    gate, iid = args
    if gate not in KEEP:
        print(f"FAIL  attest.py signs the gates {sorted(KEEP)}; got {gate!r}")
        return 1
    repo = Path(opts.get("--repo", ["."])[0]).resolve()
    head = git(repo, "rev-parse", "HEAD")
    if git(repo, "status", "--porcelain"):
        print("FAIL  uncommitted changes — commit the drop and push it, then attest the pushed head")
        return 1
    pr = subprocess.run(["gh", "pr", "view", opts["--pr"][0], "--json", "headRefOid", "-q", ".headRefOid"],
                        cwd=repo, capture_output=True, text=True)
    if pr.returncode == 0 and pr.stdout.strip() and pr.stdout.strip() != head:
        print(f"FAIL  HEAD {head[:7]} is not pull request #{opts['--pr'][0]}'s head {pr.stdout.strip()[:7]} — "
              f"push the drop (git push), then re-run")
        return 1
    if gate == "spec" and not opts.get("--upstream"):
        print("FAIL  a spec attestation names the approved PRD — add --upstream owner/meta#PR@SHA "
              "(the merged PRD pull request and its attested head)")
        return 1
    facts = git(repo, "rev-parse", opts["--facts-ref"][0])
    remote = git(repo, "config", "--get", "remote.origin.url")
    slug = re.sub(r"\.git$", "", re.sub(r"^.*github\.com[:/]", "", remote))
    paths = artifact_paths(repo, gate, iid)
    if not paths:
        print(f"FAIL  no artifact the {gate} gate keeps exists for {iid} in {repo}")
        return 1
    ups = []
    for u in opts.get("--upstream", []):
        m = re.fullmatch(r"([\w.-]+/[\w.-]+)#(\d+)@([0-9a-f]{40})", u)
        if not m:
            print(f"FAIL  --upstream {u!r} is not owner/name#PR@SHA")
            return 1
        ups.append(m.groups())
    root = Path(__file__).resolve().parent.parent
    first = repo / paths[0]
    kind = pm.frontmatter(first.read_text(encoding="utf-8")).get("kind", "") if first.is_file() else ""
    out = ["attestation:", f"  item: {iid}", f"  kind: {kind or 'initiative'}", f"  gate: {gate}", f"  repo: {slug}",
           f"  pull-request: {int(opts['--pr'][0])}", f"  head: {head}", f"  facts-head: {facts}",
           "  artifact-paths:"] + [f"    - {p}" for p in paths] + ["  digests:"]
    out += [f"    {p}: {digest(repo, p)}" for p in paths]
    out += ["  upstream-heads:" + ("" if ups else " []")]
    out += [f"    - repo: {r}\n      pull-request: {n}\n      head: {h}" for r, n, h in ups]
    stamp_ver = re.search(r"^\| skill-version \| (\S+) \|$",
                          (root / "skills" / "sign-gate" / "SKILL.md").read_text(encoding="utf-8"), re.M)
    out += ["  stamp:", '    contract-version: "3"', "    skill: sign-gate",
            f"    skill-version: {stamp_ver.group(1) if stamp_ver else ''}",
            f"    kind: {kind or 'initiative'}", f"    repo: {slug}",
            f"    role: {pm.contract()['nodes'][gate].get('decider', '')}", "    lane: ops", "    act: sign",
            "    actor: <the signer's GitHub login>", "    actor-type: <human or agent>",
            "    model: <recorded at sign time; n/a for a person>"]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
