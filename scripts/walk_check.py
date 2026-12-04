#!/usr/bin/env python3
"""Check a PM-lane walk from its files alone, and write the walk record.

Usage: walk_check.py DOCS INIT-ID [--json]

DOCS is a meta repo's docs/ directory. The phase is read from the files: with a
live PRD docs/prd/{id}.md it is post-promote, otherwise pre-promote. No chat
transcript is needed, so the check is independent of how the walk was run.

  pre-promote   outline_lint on the outline, prd_lint on every candidate,
                readiness_lint on the report (which runs questions_lint)
  post-promote  prd_gate (live PRD under --gate prd, readiness, blocking
                questions) and readiness_lint --post-promote (rows, red team,
                promote decision, answers folded into the live PRD)

The walk record: questions asked and rounds, candidates scored, red team, the
promote decision (recommended, chosen, override, the PM's why), owner
decisions made by their owner, and every finding. Markdown by default, JSON
with --json. Exit 0 when every check passes, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outline_lint  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import prd_gate  # noqa: E402
import prd_lint  # noqa: E402
import readiness_lint  # noqa: E402


def manifest_of(path: Path) -> dict:
    return (pm.manifest(path.read_text(encoding="utf-8"))[0] or {}) if path.is_file() else {}


def walk(docs: Path, iid: str) -> dict:
    live = docs / "prd" / f"{iid}.md"
    outline = docs / "outline" / f"{iid}.md"
    cand_dir = docs / "prd" / iid
    report = docs / "readiness" / iid / "report.md"
    qfile = docs / "readiness" / iid / "questions.md"
    phase = "post-promote" if live.is_file() else "pre-promote"

    checks: list[dict] = []

    def check(name: str, findings: list[str]) -> None:
        checks.append({"check": name, "pass": not findings, "findings": findings})

    if phase == "pre-promote":
        if outline.is_file():
            check("outline_lint", outline_lint.lint(outline))
        for c in sorted(cand_dir.glob("*.md")) if cand_dir.is_dir() else []:
            check(f"prd_lint {c.stem}", prd_lint.lint(c))
        if report.is_file():
            check("readiness_lint", readiness_lint.lint(report))
    else:
        refuse, _ = prd_gate.gate(docs, iid)
        check("prd_gate", refuse)
        if report.is_file():
            check("readiness_lint --post-promote", readiness_lint.lint(report, post_promote=True))
    if not checks:
        check("files", [f"no outline, candidate, report or live PRD for {iid} under {docs}"])

    om, rm = manifest_of(outline), manifest_of(report)
    blocks = pm.question_blocks(qfile.read_text(encoding="utf-8")) if qfile.is_file() else []
    rounds = {q["fields"].get("round") for q in blocks if q["fields"].get("round")}
    rec = rm.get("recommend") if isinstance(rm.get("recommend"), dict) else {}
    pdec = rm.get("promote_decision") if isinstance(rm.get("promote_decision"), dict) else None
    rt = rm.get("red_team") if isinstance(rm.get("red_team"), dict) else {}

    prd = live if live.is_file() else max(cand_dir.glob("*.md"), key=lambda p: int(p.stem) if p.stem.isdigit() else 0,
                                          default=Path("/nonexistent"))
    owner = [d for d in manifest_of(prd).get("decisions") or []
             if isinstance(d, dict) and (pm.decision_kind(d.get("kind", "")) or {}).get("ask") == "always"]

    return {
        "initiative": iid,
        "phase": phase,
        "pass": all(c["pass"] for c in checks),
        "checks": checks,
        "record": {
            "outline_questions": len(om.get("questions") or []),
            "readiness_questions": len(blocks),
            "readiness_rounds": len(rounds),
            "candidates_scored": len(rm.get("candidates") or []),
            "red_team": rt.get("verdict"),
            "recommend": {"action": rec.get("action"), "n": rec.get("n")},
            "promote": None if pdec is None else {
                "chosen_n": pdec.get("chosen_n"),
                "override": pdec.get("chosen_n") != rec.get("n"),
                "why": pdec.get("why"),
                "answers": len(pdec.get("answers") or []),
            },
            "owner_decisions": {"total": len(owner), "made_by_owner": sum(pm.owner_decided(d) for d in owner)},
        },
    }


def markdown(w: dict) -> str:
    r = w["record"]
    p = r["promote"]
    out = [f"# Walk check — {w['initiative']} ({w['phase']}): {'PASS' if w['pass'] else 'FAIL'}", "",
           "| Check | Result |", "|---|---|"]
    out += [f"| {c['check']} | {'PASS' if c['pass'] else 'FAIL — ' + '; '.join(c['findings'])} |" for c in w["checks"]]
    out += ["", "| Walk | |", "|---|---|",
            f"| Outline questions | {r['outline_questions']} |",
            f"| Readiness questions / rounds | {r['readiness_questions']} / {r['readiness_rounds']} |",
            f"| Candidates scored | {r['candidates_scored']} |",
            f"| Red team | {r['red_team'] or '—'} |",
            f"| Readiness recommends | {r['recommend']['action']} n={r['recommend']['n']} |",
            f"| Promote | {'—' if p is None else 'n=%s%s' % (p['chosen_n'], ' (override, %s answers)' % p['answers'] if p['override'] else '')} |",
            f"| PM's why | {'—' if p is None else p['why']} |",
            f"| Owner decisions made by the owner | {r['owner_decisions']['made_by_owner']}/{r['owner_decisions']['total']} |"]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if a != "--json"]
    if len(args) != 2:
        print(__doc__)
        return 2
    w = walk(Path(args[0]), args[1])
    print(json.dumps(w, indent=2) if "--json" in argv else markdown(w))
    return 0 if w["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
