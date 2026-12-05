#!/usr/bin/env python3
"""Check a PM-lane walk from its files alone, and write the walk record.

Usage: walk_check.py DOCS INIT-ID [--json]
       walk_check.py --lane spec REPO INIT-ID [--json]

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
decisions made by their owner, and every finding.

--lane spec checks a service repo's spec lane (REPO is the service root, its
meta clone beside it): ground_lint, then spec_lint, tests_lint and
review_lint as far as the walk has got, and spec_gate once there is a review.
Its record: the grounding verdict, PRD ids in scope, open items by route,
questions, decisions by disposition and ADRs, tasks and waves, test cases,
and the review's action and failed rows.

Markdown by default, JSON with --json. Exit 0 when every check passes, 1
otherwise. Stdlib only.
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
import review_lint  # noqa: E402
import spec_gate  # noqa: E402
import spec_lint  # noqa: E402
import tests_lint  # noqa: E402
import ground_lint  # noqa: E402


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


def walk_spec(repo: Path, iid: str) -> dict:
    repo = repo.resolve()
    g = repo / "docs" / "grounding" / iid / "report.md"
    sdir = repo / "docs" / "spec" / iid
    spec, review = sdir / "spec.md", sdir / "review.md"
    cov = sdir / "test-cases.md"
    checks: list[dict] = []

    def check(name: str, findings: list[str]) -> None:
        checks.append({"check": name, "pass": not findings, "findings": findings})

    phase = "grounding"
    for name, path, fn in (("ground_lint", g, ground_lint.lint), ("spec_lint", spec, spec_lint.lint),
                           ("tests_lint", cov, tests_lint.lint), ("review_lint", review, review_lint.lint)):
        if path.is_file():
            check(name, fn(path))
            phase = name.replace("_lint", "")
    if review.is_file():
        check("spec_gate", spec_gate.gate(repo, iid)[0])
    if not checks:
        check("files", [f"no grounding report for {iid} under {repo}"])

    gm, sm, cm, rm = (manifest_of(p) for p in (g, spec, cov, review))
    wm = pm.json_doc(sdir / "manifest.yaml")[0] or {}
    qs = [b for q in (g.parent / "questions.md", sdir / "questions.md") if q.is_file()
          for b in pm.question_blocks(q.read_text(encoding="utf-8"))]
    routes: dict[str, int] = {}
    for it in gm.get("items") or []:
        routes[it.get("route")] = routes.get(it.get("route"), 0) + 1
    disp: dict[str, int] = {}
    for d in sm.get("decisions") or []:
        disp[d.get("disposition")] = disp.get(d.get("disposition"), 0) + 1
    rows = rm.get("rows") or {}
    state, unblock = spec_state(repo, iid, checks, gm, sm, rm, qs)
    return {
        "initiative": iid, "lane": "spec", "phase": phase,
        "pass": all(c["pass"] for c in checks), "checks": checks,
        "record": {
            "grounding_verdict": gm.get("verdict"),
            "reqs_in": sum(1 for r in gm.get("reqs") or [] if r.get("verdict") == "in"),
            "reqs_total": len(gm.get("reqs") or []),
            "items_by_route": routes,
            "questions": len(qs),
            "decisions_by_disposition": disp,
            "adrs": [d.get("adr") for d in sm.get("decisions") or [] if d.get("adr")],
            "waves": len(wm.get("work") or []),
            "tasks": sum(len(w.get("tasks") or []) for w in wm.get("work") or []),
            "test_cases": len(cm.get("cases") or []),
            "negative_cases": sum(1 for c in cm.get("cases") or [] if c.get("path") == "negative"),
            "review": (rm.get("recommend") or {}).get("action"),
            "state": state,
            "unblock": unblock,
            "review_round": rm.get("round"),
            "round_cap": pm.loop_cap("review-spec"),
            "escalation": (rm.get("escalation") or {}).get("choice"),
            "accepted_risks": len(((rm.get("escalation") or {}).get("accepted")) or []),
            "counterparts": counterparts(repo, iid, gm),
            "failed_rows": sorted(k for k, v in rows.items() if isinstance(v, dict) and v.get("verdict") == "FAIL"),
        },
    }


def spec_state(repo: Path, iid: str, checks: list[dict], gm: dict, sm: dict, rm: dict,
               qs: list[dict]) -> tuple[str, str]:
    """Where the spec lane stands and the one-line way out (references/unblock.md)."""
    findings = [f for c in checks for f in c["findings"]]
    gq = repo / "docs" / "grounding" / iid / "questions.md"
    sq = repo / "docs" / "spec" / iid / "questions.md"

    def open_in(path: Path) -> bool:
        return path.is_file() and any(b["fields"].get("blocks", "").lower() == "true" and not b["fields"].get("answer")
                                      for b in pm.question_blocks(path.read_text(encoding="utf-8")))
    ground = next((c["findings"] for c in checks if c["check"] == "ground_lint"), [])
    if not gm or any(f.startswith("ungrounded-prd") for f in ground):
        return "no approved PRD", f"merge the PRD on meta, or run /ground-prd {iid} with the merged pull request"
    if any("stale-prd" in f for f in findings):
        return "stale PRD", f"re-run /ground-prd {iid}, then the lane from there"
    if open_in(gq):
        return "waiting on the product-manager", f"answer the blocking questions in {gq.relative_to(repo)}, then /ground-prd {iid}"
    if (gm.get("handoff") or {}).get("outcome") == "findings":
        return "the PRD must change first", f"/write-prd revise-live {iid} in the meta repo, then /ground-prd {iid}"
    if open_in(sq):
        return "waiting on the tech-lead", f"answer the blocking questions in {sq.relative_to(repo)}, then /write-spec {iid}"
    action = (rm.get("recommend") or {}).get("action")
    if not sm:
        return "progressing", f"/write-spec {iid}"
    if not rm:
        return "progressing", f"/write-tests {iid}, then /review-spec {iid} in a new chat"
    rnd, cap = rm.get("round") or 1, pm.loop_cap("review-spec")
    if action == "back-to-pm":
        return "a product decision in the spec", f"/write-prd revise-live {iid} in the meta repo, then /ground-prd {iid}"
    if action == "findings":
        if rnd >= cap and not rm.get("escalation"):
            return f"review loop exhausted (round {rnd} of {cap})", "answer the escalation question: accept / extend once / upstream / stop"
        return f"review loop (round {rnd} of {cap})", f"/write-spec {iid} to revise, then /review-spec {iid} in a new chat"
    if action == "stop":
        return "stopped", "the PM may split the item"
    gate = next((c for c in checks if c["check"] == "spec_gate"), None)
    if gate and not gate["pass"]:
        return "the gate refuses", gate["findings"][0]
    return "ready for the spec pull request", "/commit-workspace → /open-draft-pr → /sign-gate spec (design-decider)"


def counterparts(repo: Path, iid: str, gm: dict) -> list[str]:
    """Other programme repos the PRD's contracts name: grounded on the same PRD version?"""
    prd = pm.approved_prd(repo, iid)
    if prd is None:
        return []
    prd_m = pm.manifest(prd.read_text(encoding="utf-8"))[0] or {}
    me = repo.name
    mine = (gm.get("prd_source") or {}).get("sha")
    out = []
    for other in pm.other_repos(prd_m, me, gm.get("programme_repos")):
        g = repo.parent / other / "docs" / "grounding" / iid / "report.md"
        if not g.is_file():
            out.append(f"{other}: not grounded here (no clone, or /ground-prd not run)")
            continue
        sha = ((pm.manifest(g.read_text(encoding="utf-8"))[0] or {}).get("prd_source") or {}).get("sha")
        out.append(f"{other}: {'same PRD version' if sha == mine else 'a different PRD version (' + str(sha)[:7] + ')'}")
    return out


def markdown_spec(w: dict) -> str:
    r = w["record"]
    out = [f"# Walk check — {w['initiative']} spec lane ({w['phase']}): {'PASS' if w['pass'] else 'FAIL'}", "",
           "| Check | Result |", "|---|---|"]
    out += [f"| {c['check']} | {'PASS' if c['pass'] else 'FAIL — ' + '; '.join(c['findings'])} |" for c in w["checks"]]
    out += ["", "| Walk | |", "|---|---|",
            f"| Grounding | {r['grounding_verdict'] or '—'}; {r['reqs_in']}/{r['reqs_total']} REQs in scope |",
            f"| Open items by route | {r['items_by_route'] or '—'} |",
            f"| Questions (grounding + spec) | {r['questions']} |",
            f"| Decisions by disposition | {r['decisions_by_disposition'] or '—'}; ADRs: {len(r['adrs'])} |",
            f"| Waves / tasks | {r['waves']} / {r['tasks']} |",
            f"| Test cases (negative) | {r['test_cases']} ({r['negative_cases']}) |",
            f"| Review | {r['review'] or '—'}; failed rows: {', '.join(r['failed_rows']) or 'none'} |",
            f"| Review round | {r['review_round'] or '—'} of {r['round_cap']}"
            + (f"; escalated: {r['escalation']} ({r['accepted_risks']} accepted risks)" if r['escalation'] else "") + " |",
            f"| Counterparts | {'; '.join(r['counterparts']) or '—'} |",
            "", f"**State:** {r['state']}", f"**Unblock:** {r['unblock']}"]
    return "\n".join(out)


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
    spec = args[:2] == ["--lane", "spec"]
    if spec:
        args = args[2:]
    if len(args) != 2:
        print(__doc__)
        return 2
    w = walk_spec(Path(args[0]), args[1]) if spec else walk(Path(args[0]), args[1])
    print(json.dumps(w, indent=2) if "--json" in argv else (markdown_spec(w) if spec else markdown(w)))
    return 0 if w["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
