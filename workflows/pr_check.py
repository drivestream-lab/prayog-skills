"""The pull-request check of a mounted programme. The workflow calls this file."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path


def _formats(root: Path) -> list[dict]:
    folder = root / ".prayog" / "formats"
    if not folder.is_dir():
        folder = root / "formats"
    rows = []
    for path in sorted(folder.glob("*.toml")):
        rows.append(tomllib.loads(path.read_text(encoding="utf-8")))
    return rows


def _pattern(path: str) -> re.Pattern:
    escaped = re.escape(path)
    escaped = escaped.replace(r"\{id\}", r"[^/]+")
    escaped = escaped.replace(r"\{of\}", r"[^/]+")
    escaped = escaped.replace(r"\{name\}", r"[^/]+")
    return re.compile("^" + escaped + "$")


def paper_kind(root: Path, rel: str) -> str | None:
    rel = rel.replace("\\", "/")
    name = Path(rel).name
    for fmt in _formats(root):
        if _pattern(fmt["path"]).match(rel):
            if "/" not in fmt["path"] and "/" not in rel:
                continue
            return fmt["paper"]
        if fmt.get("home") == "same" and _pattern(fmt["path"]).match(name):
            folder = str(Path(rel).parent).replace("\\", "/")
            if folder == ".":
                continue
            holds_paper = False
            for other in _formats(root):
                if other.get("per") == "paper":
                    continue
                pattern = other["path"]
                parent = str(Path(pattern).parent).replace("\\", "/")
                if parent in (".", ""):
                    continue
                if _pattern(parent).match(folder) or folder == parent:
                    holds_paper = True
                    break
            if holds_paper:
                return fmt["paper"]
    return None


def _status(path: Path) -> str | None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("+++"):
        return None
    for line in text.splitlines()[1:]:
        if line.strip() == "+++":
            break
        if line.startswith("status"):
            return line.split("=", 1)[1].strip().strip('"')
    return None


def changed_files(root: Path, base: str) -> list[str]:
    diff = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...HEAD"],
        cwd=root, capture_output=True, text=True, check=False,
    )
    if diff.returncode != 0:
        raise RuntimeError(diff.stderr.strip() or "cannot compare with the base branch")
    return [line for line in diff.stdout.splitlines() if line]


def run(root: Path, base: str, prayog: str) -> int:
    try:
        names = changed_files(root, base)
    except RuntimeError as err:
        print(err, file=sys.stderr)
        return 1
    failed = 0
    for name in names:
        path = root / name
        if not path.is_file():
            continue
        kind = paper_kind(root, name)
        if kind is None:
            continue
        status = _status(path)
        if status != "draft":
            result = subprocess.run([prayog, "check", str(path)], cwd=root)
            if result.returncode != 0:
                failed = 1
        if status and status != "approved":
            print(f"{name}: status {status} cannot sit on the default branch")
            failed = 1
    return failed


if __name__ == "__main__":
    base = os.environ.get("PRAYOG_BASE", "")
    if not base:
        print("PRAYOG_BASE is not set", file=sys.stderr)
        raise SystemExit(1)
    prayog = os.environ.get("PRAYOG_BIN", ".prayog/bin/prayog")
    raise SystemExit(run(Path(".").resolve(), base, prayog))
