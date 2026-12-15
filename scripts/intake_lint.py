#!/usr/bin/env python3
"""Validate a local intake (contract artifact intake-local; skills/triage-item § Local programme).

Usage: intake_lint.py docs/intake/{id}.md [...]

A local programme has no forge remote, so there is no intake issue to label or comment on: /triage-item writes
the issue as a file in the repo that holds the item — the title, the labels, the body with the board marker,
and the triage stamp (frontmatter). Every later skill reads the item's kind from that stamp, as it reads the
stamp comment on an issue.

Findings:
  has-remote         the repo has a forge remote: the intake is the issue there, never a file
  bad-stamp-lane     the stamp does not name triage-item and its lane
  unknown-kind       the stamp's kind is not a contract kind
  bad-id             the id (the file name) is outside its kind's id format
  missing-section    ## issue or ## triage is missing
  unmarked-intake    the issue body has no board marker for this id
  unlabelled-intake  the issue's labels do not carry kind/{kind}
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "triage-item"
SECTIONS = ("issue", "triage")


def has_remote(repo: Path) -> bool:
    """The repo has a forge remote (any `git remote`): the intake is then an issue, not a file."""
    return bool(pm._git(repo, "remote"))


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    fm = pm.frontmatter(text)
    secs = pm.sections(text)
    iid = path.stem
    repo = path.resolve().parents[2]
    errs: list[str] = []
    if has_remote(repo):
        errs.append("has-remote: this repo has a forge remote, so the intake is the issue there (labels, the board "
                    "marker, the stamp comment) — write no local intake")
    errs += pm.check_stamp(fm, SKILL)
    kind = fm.get("kind", "")
    if kind not in pm.contract()["kind_graphs"]:
        errs.append(f"unknown-kind: the stamp's kind {kind!r} is not a contract kind "
                    f"({', '.join(pm.contract()['kind_graphs'])})")
    else:
        errs += [f"bad-id: {e}" for e in pm.item_id_problems(iid, kind, pm.id_policy(repo))]
    errs += [f"missing-section: ## {s}" for s in SECTIONS if s not in secs]
    issue = secs.get("issue", "")
    marker = pm.contract()["board"]["marker"].format(key=iid)
    if "issue" in secs and marker not in issue:
        errs.append(f"unmarked-intake: the issue body has no board marker {marker}")
    labels = re.search(r"^\*\*Labels:\*\*(.*)$", issue, re.M)
    if "issue" in secs and kind and not (labels and re.search(rf"`?kind/{re.escape(kind)}`?", labels.group(1))):
        errs.append(f"unlabelled-intake: the issue's **Labels:** line does not carry kind/{kind}")
    return errs


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    for arg in argv[1:]:
        errs = lint(Path(arg))
        print(("FAIL  " if errs else "PASS  ") + arg)
        for e in errs:
            print(f"      {e}")
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
