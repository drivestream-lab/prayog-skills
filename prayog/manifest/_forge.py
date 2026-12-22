"""Forge reads through the session's seam (prayog/facts/forge.py): retries, the open pull request, the hold."""
from __future__ import annotations

import datetime
import json
import re
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'retry', 'open_pr', 'item_hold', 'triage_record', 'stamp_table', 'HELD_EXIT', 'UNCHECKED_EXIT',
    'unchecked_line', 'held_line', 'merged_on',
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


def _origin(repo: Path) -> tuple[str, str] | None:
    """(host, owner to search: the programme's org, else the origin's), or None for a repo with no remote origin."""
    m = _REMOTE.match((pm._git(repo, "config", "--get", "remote.origin.url") or "").strip())
    if not m:
        return None
    return m.group(1), str(pm.programme(pm.programme_meta(repo.resolve())).get("org") or "") or m.group(2)


def _item_tickets(repo: Path, iid: str, what: str) -> tuple[list[dict] | None, str]:
    """(the issues whose body carries the item's whole board marker, in any repo of the programme's owner; why
    they could not be read, or ''). [] for a repo with no remote origin: it has no tickets. The host is the
    origin's, whatever it is (github.com or an Enterprise host)."""
    from prayog.facts import forge
    o = _origin(repo)
    if not o:
        return [], ""
    host, owner = o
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
    marker = pm.contract()["board"]["marker"].format(key=iid)
    return [i for i in hits if marker in (i.get("body") or "")], ""


def item_hold(repo: Path, iid: str) -> tuple[str | None, str]:
    """(where the item is held: 'owner/name#N carries hold' when the item ticket (the issue whose body has the
    whole board marker, in any repo of the programme's owner) carries the contract's hold label, else None;
    why the hold could not be read, or ''). The owner is the programme's org (programme.json), else the origin's.
    A repo with no remote origin has no tickets: not held, nothing unread. The skills check the hold label
    themselves at start and before each forge action."""
    label = pm.contract()["hold"]["label"]
    hits, unread = _item_tickets(repo, iid, f"whether {iid} is held ({label})")
    for issue in hits or []:
        if label in {x.get("name") for x in issue.get("labels") or []}:
            repo_name = (issue.get("repository") or {}).get("nameWithOwner", "?")
            return f"{repo_name}#{issue.get('number')} carries {label}", ""
    return None, unread


_ROW = re.compile(r"^\|\s*([a-z][a-z-]*)\s*\|\s*(.*?)\s*\|\s*$", re.M)


def stamp_table(text: str) -> dict[str, str]:
    """A stamp written as a `| Field | Value |` table (the triage stamp comment on an issue) → {field: value}; only
    the table above the comment's first `## ` section (the stored intake below it is the PM's text)."""
    head = re.split(r"^## ", text or "", maxsplit=1, flags=re.M)[0]
    return {k: v.strip("`") for k, v in _ROW.findall(head) if k != "field"}


def triage_record(repo: Path, iid: str) -> tuple[dict | None, str]:
    """(the item's triage record on the forge — {repo: owner/name, number, labels, body, stamp: the latest triage
    stamp comment as {field: value} or {}, comment: that comment's text (the stored intake), stamps: how many
    triage stamp comments} — or None when no issue carries the item's marker; why it could not be read, or '').
    A repo with no remote origin has none: its triage record is the intake file (contract intake)."""
    from prayog.facts import forge
    what = f"{iid}'s triage record (the intake issue, its labels and stamp comment)"
    hits, unread = _item_tickets(repo, iid, what)
    if hits is None:
        return None, unread
    for issue in hits:  # the intake issue is the one the triage stamp sits on
        name = (issue.get("repository") or {}).get("nameWithOwner", "")
        r = forge.gh("issue", "view", str(issue.get("number")), "-R", name, "--json", "comments", cwd=repo,
                     timeout=30)
        try:
            comments = json.loads(r.stdout).get("comments") if r is not None and r.returncode == 0 else None
        except ValueError:
            comments = None
        if comments is None:
            return None, f"{what}: gh could not read {name}#{issue.get('number')}'s comments"
        stamps = [(st, c.get("body") or "") for st, c in ((stamp_table(c.get("body") or ""), c) for c in comments)
                  if st.get("skill") == "triage-item"]
        if stamps or len(hits) == 1:
            return {"repo": name, "number": issue.get("number"), "body": issue.get("body") or "",
                    "labels": sorted(x.get("name") for x in issue.get("labels") or []),
                    "stamp": stamps[-1][0] if stamps else {}, "comment": stamps[-1][1] if stamps else "",
                    "stamps": len(stamps)}, ""
    return None, ""


def merged_on(repo: Path, branch: str) -> tuple[datetime.date | None, str]:
    """(the day the pull request from `branch` merged in this repo, or None when none has; why it could not be
    read, or ''). A repo with no forge remote has no merges to read: that is unread, never 'not merged'."""
    from prayog.facts import forge
    what = f"when {branch} merged in {repo.name}"
    top = pm._git(repo, "rev-parse", "--show-toplevel")
    if not top or Path(top.strip()).resolve() != repo.resolve() or not _origin(repo):
        return None, f"{what}: {repo.name} is not a checkout with a forge remote"
    if forge.unread():
        return None, f"{what}: {forge.unread()}"
    r = forge.gh("pr", "list", "--state", "merged", "--head", branch, "--json", "mergedAt", "--limit", "1",
                 cwd=repo, timeout=20)
    try:
        prs = json.loads(r.stdout) if r is not None and r.returncode == 0 else None
    except ValueError:
        prs = None
    if not isinstance(prs, list):
        return None, f"{what}: gh could not list the merged pull requests (gh auth, the network)"
    at = str((prs[0] if prs else {}).get("mergedAt") or "")
    try:
        return (datetime.date.fromisoformat(at[:10]) if at else None), ""
    except ValueError:
        return None, f"{what}: gh gave a merge date {at!r} that is not a date"


HELD_EXIT = 3  # prayog check and prayog lint task plan on a held item: never 0, so no caller reads a hold as PASS


UNCHECKED_EXIT = 4  # the command's whole answer is a read this session cannot make (docs/governor.md): never a pass


def unchecked_line(what: str) -> str:
    """What a command prints for each thing this session could not read: never a pass, never a refusal."""
    return f"NOT CHECKED HERE  {what}"


def held_line(where: str) -> str:
    """What a script prints, alone, for a held item (stop.md: a hold is a pause, not a stop)."""
    return (f"HELD  {where} — a hold is a pause: nothing is checked or planned, no stop comment; whoever set "
            f"{pm.contract()['hold']['label']} removes it, then re-run this")
