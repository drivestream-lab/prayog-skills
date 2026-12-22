#!/usr/bin/env python3
"""Validate an intake (contract artifact intake; skills/triage-item § The intake).

Usage: prayog lint intake docs/intake/{id}.md [...]

The intake is the PM's text as triage stored it: the triage stamp as frontmatter, `## intake` (the title, the
labels, the ask and the board marker) and, for a kind in the artifact's context_kinds, `## context` (one
`### <part>` per context part the PM gave, their own text) and `## context-check`. The stamp's intake-digest is
the sha256 of the stored text from `## intake` on; its context-check names the parts missing. On a forge the
triage comment on the intake issue carries the same text, and /write-outline commits its verbatim copy as the
first commit on the item's work branch; with no forge remote, triage writes the file and it is the record.

Findings:
  bad-stamp-lane     the stamp does not name triage-item and its lane
  unknown-kind       the stamp's kind is not a contract kind
  bad-id             the id (the file name) is outside its kind's id format
  missing-section    ## intake is missing; or, for a context kind, ## context or ## context-check
  unmarked-intake    the intake has no board marker for this id
  unlabelled-intake  the intake's labels do not carry kind/{kind}
  intake-changed     the stamp's intake-digest is not the sha256 of the stored text (the text changed after
                     triage, or the digest was never computed from it)
  bad-context-check  an unknown `### <part>` under ## context; or the stamp's context-check or the
                     ## context-check table is not what the context holds
Warns (never refuses) when a context kind's intake is missing context parts (context-missing).
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from prayog import manifest as pm

SKILL = "triage-item"
ARTIFACT = "intake"
HEAD = "## intake"
COMPLETE, NOT_APPLICABLE = "complete", "n/a"


def spec() -> dict:
    return pm.contract()["artifacts"][ARTIFACT]


def has_remote(repo: Path) -> bool:
    """The repo has a forge remote (any `git remote`): the triage record is then the intake issue."""
    return bool(pm._git(repo, "remote"))


def stored(text: str) -> str:
    """The stored text the digest covers: from the `## intake` heading on, each line's trailing space dropped."""
    lines = (text or "").replace("\r\n", "\n").split("\n")
    start = next((i for i, ln in enumerate(lines) if ln.rstrip() == HEAD), None)
    if start is None:
        return ""
    return "\n".join(ln.rstrip() for ln in lines[start:]).strip("\n") + "\n"


def digest(text: str) -> str:
    """The intake-digest of a stored intake (a file or the triage comment): sha256:<hex> of its stored text."""
    return "sha256:" + hashlib.sha256(stored(text).encode("utf-8")).hexdigest()


def context_parts(text: str) -> dict[str, str]:
    """{part: its text} for every `### <part>` under ## context (lower-cased heading)."""
    ctx = pm.sections(stored(text)).get("context", "")
    parts = re.split(r"^###\s+(.+?)\s*$", ctx, flags=re.M)
    return {parts[i].strip().lower(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def context_check(text: str, kind: str) -> dict[str, str] | None:
    """{part: given | missing} for every contract context part, or None for a kind that brings no context."""
    if kind not in spec()["context_kinds"]:
        return None
    got = context_parts(text)
    return {p: "given" if got.get(p) else "missing" for p in spec()["context_parts"]}


def check_line(check: dict[str, str] | None) -> str:
    """The stamp's context-check value: complete, missing: <parts>, or n/a."""
    if check is None:
        return NOT_APPLICABLE
    missing = [p for p, v in check.items() if v == "missing"]
    return f"missing: {', '.join(missing)}" if missing else COMPLETE


def record_problems(text: str, fm: dict, iid: str, where: str) -> list[str]:
    """The findings on a stored intake (the file, or the triage comment) against its stamp `fm`."""
    kind = fm.get("kind", "")
    secs = pm.sections(stored(text))
    errs = [f"missing-section: {where} has no {HEAD}"] if HEAD[3:] not in secs else []
    check = context_check(text, kind) if kind in pm.contract()["kind_graphs"] else None
    if check is not None:
        errs += [f"missing-section: {where} has no ## {s} (a {kind} brings its context)"
                 for s in ("context", "context-check") if s not in secs]
    body = secs.get("intake", "")
    marker = pm.contract()["board"]["marker"].format(key=iid)
    if HEAD[3:] in secs and marker not in body:
        errs.append(f"unmarked-intake: {where} has no board marker {marker} under {HEAD}")
    labels = re.search(r"^\*\*Labels:\*\*(.*)$", body, re.M)
    if HEAD[3:] in secs and kind and not (labels and re.search(rf"`?kind/{re.escape(kind)}`?", labels.group(1))):
        errs.append(f"unlabelled-intake: {where}'s **Labels:** line does not carry kind/{kind}")
    if fm.get("intake-digest") != digest(text):
        errs.append(f"intake-changed: {where}'s stamp has intake-digest {fm.get('intake-digest')!r}; its stored text "
                    f"is {digest(text)} — the intake never changes once triaged (new facts arrive as answers; a "
                    f"re-triage is a new revision)")
    unknown = sorted(set(context_parts(text)) - set(spec()["context_parts"]))
    if unknown:
        errs.append(f"bad-context-check: ## context has {', '.join(unknown)}; its parts are "
                    f"{', '.join(spec()['context_parts'])}")
    want = check_line(check)
    if fm.get("context-check") != want:
        errs.append(f"bad-context-check: the stamp's context-check is {fm.get('context-check')!r}; the context "
                    f"holds {want!r}")
    table = dict(re.findall(r"^\|\s*([a-z]+)\s*\|\s*(given|missing)\s*\|\s*$", secs.get("context-check", ""), re.M))
    if check is not None and "context-check" in secs and table != check:
        errs.append(f"bad-context-check: the ## context-check table is not what the context holds "
                    f"({', '.join(f'{p} {v}' for p, v in check.items())})")
    if check is not None and want != COMPLETE:
        pm._WARNINGS.append(f"context-missing: {where} has no {want.removeprefix('missing: ')} — the PM supplies "
                            f"the context with the intake; the outline asks what it would have answered")
    return errs


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    fm = pm.frontmatter(text)
    iid = path.stem
    repo = path.resolve().parents[2]
    errs = pm.check_stamp(fm, SKILL)
    kind = fm.get("kind", "")
    if kind not in pm.contract()["kind_graphs"]:
        errs.append(f"unknown-kind: the stamp's kind {kind!r} is not a contract kind "
                    f"({', '.join(pm.contract()['kind_graphs'])})")
    else:
        errs += [f"bad-id: {e}" for e in pm.item_id_problems(iid, kind, pm.id_policy(repo))]
    return errs + record_problems(text, fm, iid, path.name)


def copy_problems(repo: Path, iid: str) -> list[str]:
    """The intake the walk reads (the step the artifact's copied_by names checks it): there, unchanged since its
    first commit, clean, and — on a forge — the triage comment's text (its digest). A forge this session cannot
    read is a NOT CHECKED HERE warning, never a pass."""
    path = repo / str(spec()["path"]).replace("{id}", iid)
    rel = path.relative_to(repo).as_posix()
    if not path.is_file():
        how = ("commit the triage comment's text, verbatim, as the first commit on the item's work branch"
               if has_remote(repo) else "/triage-item writes it")
        return [f"missing-intake: no {rel} — {how}"]
    errs = lint(path)
    top = pm._git_out(repo, "rev-parse", "--show-toplevel") or ""
    commits = (pm._git_out(repo, "log", "--format=%H", "--", rel) or "").split() \
        if top and Path(top).resolve() == repo.resolve() else []   # its own history, never an enclosing repo's
    if len(commits) > 1:
        errs.append(f"intake-changed: {rel} changed after it was committed ({len(commits)} commits) — the intake "
                    f"never changes; new facts arrive as answers, a re-triage is a new revision")
    if has_remote(repo):
        rec, unread = pm.triage_record(repo, iid)
        if unread:
            pm._WARNINGS.append(pm.unchecked_line(f"{rel} against the triage comment: {unread}"))
        elif rec and (rec.get("stamp") or {}).get("intake-digest") != digest(path.read_text(encoding="utf-8")):
            errs.append(f"intake-changed: {rel} is not the triage comment on {rec['repo']}#{rec['number']} "
                        f"(digest {(rec.get('stamp') or {}).get('intake-digest')!r}) — copy it verbatim")
    return errs
