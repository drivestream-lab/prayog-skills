"""Facts from the local clone: git objects at a commit, ancestry, the origin's owner/name.

Nothing here judges; the rules read what this returns.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from prayog import manifest as pm
from prayog.rules import policy

SHA = re.compile(r"[0-9a-f]{40}")


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()


def has_commit(repo: Path, sha: str) -> bool:
    return bool(SHA.fullmatch(sha or "")) and subprocess.run(
        ["git", "-C", str(repo), "cat-file", "-e", f"{sha}^{{commit}}"], capture_output=True).returncode == 0


def is_ancestor(repo: Path, older: str, newer: str) -> bool:
    """older is newer or an ancestor of it (both in the clone)."""
    return has_commit(repo, older) and has_commit(repo, newer) and subprocess.run(
        ["git", "-C", str(repo), "merge-base", "--is-ancestor", older, newer], capture_output=True).returncode == 0


def slug(repo: Path) -> tuple[str, str] | None:
    """(owner, name) of the repo's GitHub origin, or None."""
    r = subprocess.run(["git", "-C", str(repo), "config", "--get", "remote.origin.url"], capture_output=True, text=True)
    m = re.search(r"github\.com[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?$", r.stdout.strip())
    return (m.group(1), m.group(2)) if m else None


def file_digests(repo: Path, ref: str | None, paths: list[str], algo: str) -> dict[str, str]:
    """path → content digest (policy.content_digest) of every file under `paths` (a file or a folder), at the
    commit `ref`, or in the working tree when ref is None. The digest rule (policy.path_digest) reads this."""
    out: dict[str, str] = {}
    if ref is None:
        for rel in paths:
            p = repo / rel
            files = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file()) if p.is_dir() else []
            for f in files:
                out[f.relative_to(repo).as_posix()] = policy.content_digest(f.read_bytes(), algo)
        return out
    listed = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "--name-only", ref, "--",
                             *[p.rstrip("/") for p in paths]], capture_output=True, text=True)
    for name in listed.stdout.splitlines() if listed.returncode == 0 else []:
        blob = subprocess.run(["git", "-C", str(repo), "cat-file", "blob", f"{ref}:{name}"], capture_output=True)
        if blob.returncode == 0:
            out[name] = policy.content_digest(blob.stdout, algo)
    return out


def path_digest(repo: Path, ref: str | None, path: str, algo: str) -> str | None:
    """The contract's digest of one path (a file, or a folder's sorted lines) at ref, or None when absent."""
    return policy.path_digest(file_digests(repo, ref, [path], algo), path, algo)


def policy_file(repo: Path) -> dict | None:
    """The repo's policy.json as written (teams, no people), or None when the repo has none."""
    try:
        return json.loads((repo / pm.contract()["policy_json"]["path"]).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
