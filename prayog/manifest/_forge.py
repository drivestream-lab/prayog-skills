"""Forge reads through the session's seam (prayog/facts/forge.py): retries, the open pull request, the hold."""
from __future__ import annotations

import json
import re
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'retry', 'open_pr', 'item_hold', 'HELD_EXIT', 'UNCHECKED_EXIT', 'unchecked_line', 'held_line',
]


def retry(read, ok=lambda result: result is not None):
    """read() until ok(result), a few times with a short backoff: GitHub's API lags right after a merge or a
    push (search index, head ref). The delays (seconds, comma separated) come from PRAYOG_GH_RETRY_DELAYS
    (default 2,5: three tries). Returns the last result."""
    import os
    import time
    delays = [float(x) for x in os.environ.get("PRAYOG_GH_RETRY_DELAYS", "2,5").split(",") if x.strip()]
    result = read()
    for d in delays:
        if ok(result):
            break
        time.sleep(d)
        result = read()
    return result


def open_pr(repo: Path) -> tuple[int | None, str]:
    """(the number of the open pull request from the repo's current branch, or None; why it could not be read,
    or '' — no gh, no network, a session that reads no forge). One gh read, no retry."""
    import subprocess
    from prayog.facts import forge
    br = subprocess.run(["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True)
    if br.returncode != 0 or br.stdout.strip() in ("", "HEAD"):
        return None, ""
    what = f"whether a pull request from {br.stdout.strip()} is open"
    if forge.unread():
        return None, f"{what}: {forge.unread()}"
    r = forge.gh("pr", "list", "--state", "open", "--head", br.stdout.strip(), "--json", "number", cwd=repo, timeout=20)
    try:
        prs = json.loads(r.stdout) if r is not None and r.returncode == 0 else None
    except json.JSONDecodeError:
        prs = None
    if prs is None:
        return None, f"{what}: gh could not list the pull requests (gh auth, the network)"
    return (int(prs[0]["number"]) if prs else None), ""


# a remote origin: [scheme://][user@]host[:port](: or /)owner/name[.git] — a local path or file:// URL matches nothing
_REMOTE = re.compile(r"^(?:[\w+.-]+://)?(?:[^@/]+@)?([^/:]+)(?::\d+)?[:/]([\w.-]+)/[\w.-]+?(?:\.git)?/?$")


def item_hold(repo: Path, iid: str) -> tuple[str | None, str]:
    """(where the item is held: 'owner/name#N carries hold' when the item ticket (the issue whose body has the
    whole board marker, in any repo of the programme's owner) carries the contract's hold label, else None;
    why the hold could not be read, or ''). The owner is the programme's org (programme.json), else the origin's;
    the host is the origin's, whatever it is (github.com or an Enterprise host). A repo with no remote origin has
    no tickets: not held, nothing unread. The skills check the hold label themselves at start and before each
    forge action."""
    from prayog.facts import forge
    m = _REMOTE.match((pm._git(repo, "config", "--get", "remote.origin.url") or "").strip())
    if not m:
        return None, ""
    host = m.group(1)
    owner = str(pm.programme(pm.programme_meta(repo.resolve())).get("org") or "") or m.group(2)
    marker = pm.contract()["board"]["marker"].format(key=iid)
    label = pm.contract()["hold"]["label"]
    what = f"whether {iid} is held ({label})"
    if forge.unread():
        return None, f"{what}: {forge.unread()}"
    # the search finds the item's and its wave/task tickets' markers; only the whole item marker counts
    r = forge.gh("search", "issues", f"prayog-board: {iid}", "--owner", owner, "--include-prs=false",
                 "--json", "number,labels,body,repository", "--limit", "50", cwd=repo, timeout=30,
                 host=None if host == "github.com" else host)
    try:
        hits = json.loads(r.stdout) if r is not None and r.returncode == 0 else None
    except ValueError:
        hits = None
    if not isinstance(hits, list):
        return None, f"{what}: gh could not search the tickets (gh auth, the network)"
    for issue in hits:
        if marker in (issue.get("body") or "") and label in {x.get("name") for x in issue.get("labels") or []}:
            repo_name = (issue.get("repository") or {}).get("nameWithOwner", "?")
            return f"{repo_name}#{issue.get('number')} carries {label}", ""
    return None, ""


HELD_EXIT = 3  # prayog check and prayog lint task plan on a held item: never 0, so no caller reads a hold as PASS


UNCHECKED_EXIT = 4  # the command's whole answer is a read this session cannot make (docs/governor.md): never a pass


def unchecked_line(what: str) -> str:
    """What a command prints for each thing this session could not read: never a pass, never a refusal."""
    return f"NOT CHECKED HERE  {what}"


def held_line(where: str) -> str:
    """What a script prints, alone, for a held item (stop.md: a hold is a pause, not a stop)."""
    return (f"HELD  {where} — a hold is a pause: nothing is checked or planned, no stop comment; whoever set "
            f"{pm.contract()['hold']['label']} removes it, then re-run this")
