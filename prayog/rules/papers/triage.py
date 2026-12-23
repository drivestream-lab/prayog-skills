#!/usr/bin/env python3
"""Check an item's triage record (skills/triage-item § Outputs).

Usage: prayog check triage-item <id>   (or prayog lint triage <id> [--repo DIR])

The record is the intake issue on the forge — the issue whose body carries the item's board marker, its labels
and the triage stamp comment with the stored intake — or, in a programme with no forge remote, the intake file
(contract intake, `prayog lint intake`). There is no handoff file: the check reads the record where it lives.

Findings:
  missing-triage     no intake issue carries the item's board marker (nor an intake file, with no remote)
  missing-stamp      the intake issue has no triage stamp comment (a `| Field | Value |` table, skill triage-item)
  missing-section / unmarked-intake / intake-changed / bad-context-check
                     the stored intake in the stamp comment (prayog lint intake's rules on the same text)
  bad-stamp(-lane)   the stamp's fields (prayog check's stamp rules: skill, lane, act, identity)
  unknown-kind       the stamp's kind is not a contract kind
  bad-id             the item id is outside its kind's id format
  wrong-repo         the stamp's repo is not the intake issue's repo as owner/name
  unlabelled-intake  the issue's labels are not exactly one kind/{kind} — the stamp's kind
  bad-label          an attr/ label outside the contract's attributes
  missing-log        no triage question log (contract triage-questions), or no answered `triage` question in it
  question-log       the log fails prayog lint questions
Exit 0 when clean, 1 with findings; a session that reads no forge cannot check it (NOT CHECKED HERE).
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import intake
from prayog.rules.papers import questions as questions_lint

SKILL = "triage-item"


def attributes() -> set[str]:
    """The attr/ labels triage may set (the contract's labels set_by triage-item)."""
    return {str(lb.get("name")) for lb in pm.binding()["labels"] if lb.get("set_by") == SKILL
            and str(lb.get("name", "")).startswith("attr/")}


def check_record(rec: dict, iid: str, repo: Path) -> list[str]:
    """The findings on a forge triage record (pm.triage_record)."""
    where = f"{rec['repo']}#{rec['number']}"
    st = rec.get("stamp") or {}
    if not st:
        return [f"missing-stamp: {where} has no triage stamp comment (a | Field | Value | table naming skill "
                f"triage-item; skills/triage-item § Stamp)"]
    errs = pm.check_stamp(st, SKILL)
    kind = st.get("kind", "")
    if kind not in pm.contract()["kind_graphs"]:
        errs.append(f"unknown-kind: the stamp's kind {kind!r} is not a contract kind "
                    f"({', '.join(pm.contract()['kind_graphs'])})")
    else:
        errs += [f"bad-id: {e}" for e in pm.item_id_problems(iid, kind, pm.id_policy(repo))]
    if st.get("repo") != rec["repo"]:
        errs.append(f"wrong-repo: the stamp's repo is {st.get('repo')!r}; the intake issue is in {rec['repo']} "
                    f"(the repo as owner/name)")
    kinds = [lb for lb in rec["labels"] if lb.startswith("kind/")]
    if kinds != [f"kind/{kind}"]:
        errs.append(f"unlabelled-intake: {where} carries {kinds or 'no kind label'}; it carries exactly "
                    f"kind/{kind} (the stamp's kind)")
    allowed = attributes()
    errs += [f"bad-label: {where} carries {lb}, which is not a contract attribute ({', '.join(sorted(allowed))})"
             for lb in rec["labels"] if lb.startswith("attr/") and lb not in allowed]
    return errs + intake.record_problems(rec.get("comment") or "", st, iid, f"{where}'s triage comment")


def check_log(repo: Path, iid: str) -> list[str]:
    """The triage question log: present, lint-clean, with the `triage` question answered."""
    log = repo / str(pm.contract()["artifacts"]["triage-questions"]["path"]).replace("{id}", iid)
    rel = log.relative_to(repo).as_posix()
    if not log.is_file():
        return [f"missing-log: no {rel} — the kind, attributes and id are confirmed as a `triage` question and "
                f"recorded with prayog ask record {rel}"]
    errs = [f"question-log: {e}" for e in questions_lint.lint(log)]
    if not any(b["fields"].get("kind") == "triage" and not pm.blank(b["fields"].get("answer", ""))
               for b in pm.question_blocks(log.read_text(encoding="utf-8"))):
        errs.append(f"missing-log: {rel} has no answered `triage` question (the kind, attributes and id)")
    return errs


def check_item(repo: Path, iid: str) -> tuple[list[str], str]:
    """(findings, why the record could not be read or ''): the forge record, else the intake file; and the
    question log either way."""
    if not intake.has_remote(repo):
        local = repo / str(pm.contract()["artifacts"]["intake"]["path"]).replace("{id}", iid)
        if not local.is_file():
            return [f"missing-triage: no {local.relative_to(repo).as_posix()} for {iid} (this repo has no forge "
                    f"remote: the intake is the local file)"], ""
        return intake.lint(local) + check_log(repo, iid), ""
    rec, unread = pm.triage_record(repo, iid)
    if unread:
        return [], unread
    if rec is None:
        return [f"missing-triage: no intake issue carries {pm.contract()['board']['marker'].format(key=iid)} "
                f"(triage writes it on the issue's body)"], ""
    return check_record(rec, iid, repo) + check_log(repo, iid), ""


def main(argv: list[str]) -> int:
    """`prayog lint triage <id> [--repo DIR]`: the same check as `prayog check triage-item <id>`."""
    args = argv[1:]
    repo = Path(args[args.index("--repo") + 1]).resolve() if "--repo" in args else Path(".").resolve()
    ids = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--repo")]
    if len(ids) != 1:
        print(__doc__)
        return 2
    errs, unread = check_item(repo, ids[0])
    if unread:
        print(pm.unchecked_line(unread))
        return pm.UNCHECKED_EXIT
    print(("FAIL  " if errs else "PASS  ") + f"triage of {ids[0]}")
    for e in errs:
        print(f"      {e}")
    return 1 if errs else 0
