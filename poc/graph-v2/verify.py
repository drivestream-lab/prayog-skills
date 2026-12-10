"""Evidence verifiers (layer 4): re-check what a step cited, without the agent and without any MCP.
workspace → git; figma → Figma REST API (token from FIGMA_TOKEN or ~/.config/prayog-poc/figma_token)."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

TOKEN_FILE = Path.home() / ".config/prayog-poc/figma_token"
API = "https://api.figma.com/v1"


def _git(repo: Path, *args) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return r.returncode, r.stdout


def workspace(root: Path, ev: dict) -> tuple[str, str]:
    """('ok'|'fail', why). ev: source, at '<repo>@<sha>', path, line, quote."""
    try:
        repo, sha = str(ev["at"]).split("@", 1)
        path, line, quote = ev["path"], int(ev["line"]), str(ev["quote"])
    except (KeyError, ValueError):
        return "fail", f"evidence needs at '<repo>@<commit>', path, line, quote: {ev}"
    rd = root / repo
    if not (rd / ".git").exists():
        return "fail", f"{repo} is not a repo in this programme"
    rc, _ = _git(rd, "cat-file", "-e", f"{sha}^{{commit}}")
    if rc:
        return "fail", f"{repo}@{sha}: no such commit"
    rc, _ = _git(rd, "merge-base", "--is-ancestor", sha, "develop")
    if rc:
        return "fail", f"{repo}@{sha} is not on develop"
    rc, text = _git(rd, "cat-file", "-p", f"{sha}:{path}")
    if rc:
        return "fail", f"{path} does not exist in {repo}@{sha}"
    lines = text.splitlines()
    if line < 1 or line > len(lines) or quote not in lines[line - 1]:
        got = lines[line - 1].strip() if 0 < line <= len(lines) else "(no such line)"
        return "fail", f"{repo}/{path}:{line} does not contain {quote!r} (it reads {got!r})"
    return "ok", f"{repo}/{path}:{line} @ {sha[:7]}"


def token() -> str | None:
    t = os.environ.get("FIGMA_TOKEN")
    if t:
        return t.strip()
    return TOKEN_FILE.read_text().strip() if TOKEN_FILE.exists() else None


def _get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"X-Figma-Token": token() or ""})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def figma_node(file: str, node: str, version: str | None = None) -> dict | None:
    q = f"{API}/files/{file}/nodes?ids={node}" + (f"&version={version}" if version else "")
    data = _get(q)
    return ((data.get("nodes") or {}).get(node) or {}).get("document")


def figma(ev: dict) -> tuple[str, str]:
    """('ok'|'fail'|'unverified', why). ev: source, file, node, version, states."""
    if not token():
        return "unverified", "no FIGMA_TOKEN — design evidence not re-checked"
    try:
        doc = figma_node(ev["file"], str(ev["node"]), str(ev.get("version") or "") or None)
    except urllib.error.HTTPError as e:
        return "fail", f"Figma API {e.code} for file {ev.get('file')} node {ev.get('node')} version {ev.get('version')}"
    except (KeyError, urllib.error.URLError) as e:
        return "fail", f"cannot check figma evidence: {e}"
    if not doc:
        return "fail", f"node {ev['node']} not found in {ev['file']} at version {ev.get('version')}"
    names = {c.get("name", "").lower() for c in doc.get("children") or []}
    missing = [s for s in ev.get("states") or [] if not any(s.lower() in n for n in names)]
    if missing:
        return "fail", f"node {ev['node']} has no frame for states {missing} (frames: {sorted(names)})"
    return "ok", f"figma {ev['file']} node {ev['node']} v{ev.get('version')}: {len(ev.get('states') or [])} states"


def figma_node_hash(file: str, node: str) -> str | None:
    """The node's current content hash (for staleness). None without a token or on error."""
    if not token() or not file or not node:
        return None
    try:
        doc = figma_node(file, str(node))
    except Exception:
        return None
    if not doc:
        return "missing"

    def strip(o):
        if isinstance(o, dict):
            return {k: strip(v) for k, v in sorted(o.items()) if k not in ("id",)}
        if isinstance(o, list):
            return [strip(v) for v in o]
        return o
    return "sha256:" + hashlib.sha256(json.dumps(strip(doc), sort_keys=True).encode()).hexdigest()


def figma_version(file: str) -> str | None:
    if not token():
        return None
    try:
        return str(_get(f"{API}/files/{file}?depth=1").get("version"))
    except Exception:
        return None
