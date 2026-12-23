#!/usr/bin/env python3
"""Phase 4 eval harness for the prayog lanes (start: the PM lane).

  run_evals.py run CASE.json --runtime claude|cursor-agent --model M [--out runs/]
      Build a workspace (evals/workspace + mounted skills), drive the skill with
      the simulated PM, then grade: turn discipline, decision ownership
      (must-ask), artifacts (validators), tokens and turns.
  run_evals.py planted SPEC.json|DIR --runtime R --model M [--out runs/]
      Plant a judge-only defect in lint-clean papers, run the lane's judge
      (/run-readiness, /review-spec, /review-solution or /review-contract),
      and record whether it caught the defect.
  run_evals.py grade-transcript FILE --skill S --id INIT-… [--expect k,k] [--docs DIR]
      Grade an existing Cursor or Claude Code transcript (e.g. a manual walk).
  run_evals.py report DIR
      Aggregate result.json files into a model × runtime × case matrix (markdown),
      plus any walk records (walk.json from `prayog check prd <id> --record --json`) under DIR.

Stdlib only; live runs need the runtime's CLI and an authenticated account.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
import artifact_grader  # noqa: E402
import must_ask  # noqa: E402
import planted as planted_mod  # noqa: E402
from prayog import manifest as pm
import runners  # noqa: E402
import simulated_pm  # noqa: E402
import trace_grader  # noqa: E402
import transcript  # noqa: E402


# --- workspace ----------------------------------------------------------------

def build_workspace(ws: Path, template: bool = True) -> None:
    """evals/workspace template (a meta repo) + skills mounted as the setup would (symlinks).

    template=False mounts the skills into an existing repo (a service repo for
    the spec lane) without copying the meta template.
    """
    if template:
        shutil.copytree(ROOT / "evals" / "workspace", ws, dirs_exist_ok=True)
    (ws / "prayog-skills").symlink_to(ROOT, target_is_directory=True)
    for mount in (".claude/skills", ".agents/skills"):
        (ws / mount).mkdir(parents=True, exist_ok=True)
        for skill_md in ROOT.glob("skills/**/SKILL.md"):
            link = ws / mount / skill_md.parent.name
            if not link.exists():
                link.symlink_to(skill_md.parent, target_is_directory=True)
    subprocess.run(["git", "init", "-q"], cwd=ws, check=False)


# --- grading ------------------------------------------------------------------

def outline_from_transcript(events: list[dict], initiative: str) -> dict | None:
    text = None
    for e in events:
        for t in e["tools"]:
            i = t.get("input") or {}
            path = str(i.get("path") or i.get("file_path") or "")
            body = i.get("contents") or i.get("content")
            if path.endswith(f"docs/outline/{initiative}.md") and isinstance(body, str):
                text = body
    return pm.manifest(text)[0] if text else None


def cost_usd(path: Path) -> float:
    """Sum `total_cost_usd` from runtime result lines (Claude Code reports it)."""
    total = 0.0
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        if o.get("type") == "result" and isinstance(o.get("total_cost_usd"), (int, float)):
            total += o["total_cost_usd"]
    return round(total, 4)


def result_usage(path: Path) -> dict | None:
    """Token totals from runtime result lines (Claude Code); None when not reported."""
    tin = tout = 0
    seen = False
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        u = o.get("usage") if o.get("type") == "result" else None
        if isinstance(u, dict):
            seen = True
            tin += int(u.get("input_tokens") or 0) + int(u.get("cache_read_input_tokens") or 0) \
                + int(u.get("cache_creation_input_tokens") or 0)
            tout += int(u.get("output_tokens") or 0)
    return {"in": tin, "out": tout} if seen else None


def grade_run(events: list[dict], skill: str, initiative: str,
              expected: list[str], docs: Path | None) -> dict:
    turns = transcript.turns(events)
    result = {"skill": skill, "initiative": initiative,
              "trace": trace_grader.grade(turns, initiative),
              "turns": len(turns),
              "tokens": {"in": sum(e["tokens"]["in"] for e in events),
                         "out": sum(e["tokens"]["out"] for e in events)}}
    if skill == "write-outline" and expected:
        m = None
        if docs and (docs / "outline" / f"{initiative}.md").is_file():
            m = pm.manifest((docs / "outline" / f"{initiative}.md").read_text(encoding="utf-8"))[0]
        result["must_ask"] = must_ask.grade(m or outline_from_transcript(events, initiative), expected)
    if docs and docs.is_dir():
        result["artifacts"] = artifact_grader.grade(docs, initiative)
    checks = [result["trace"]["pass"], result.get("must_ask", {}).get("pass", True)]
    checks += [a["pass"] for a in result.get("artifacts", [])]
    result["pass"] = all(checks)
    return result


# --- commands -----------------------------------------------------------------

def cmd_run(args) -> int:
    case = json.loads(Path(args.case).read_text(encoding="utf-8"))
    stamp = time.strftime("%Y%m%d-%H%M%S")
    run_dir = Path(args.out).resolve() / f"{case['id']}--{args.runtime}--{args.model.replace('/', '_')}--{stamp}"
    ws = run_dir / "workspace"
    build_workspace(ws)
    lines: list[str] = []
    session, prompt = None, case["prompt"]
    for _ in range(case.get("max_turns", 12)):
        session, new, final = runners.turn(args.runtime, args.model, prompt, ws, session)
        lines += new
        done = next(iter(sorted(ws.glob(case["done_when"]))), None)   # a path, or a glob (an id triage mints)
        if done is not None and "questions-open" not in done.read_text(encoding="utf-8"):
            break
        prompt = simulated_pm.answer(final, case["pm"].get("policy", "recommend"), case["pm"].get("answers"))
    (run_dir / "transcript.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    events = transcript.load(run_dir / "transcript.jsonl")
    result = grade_run(events, case["skill"], case["initiative"],
                       case.get("expected_must_ask", []), ws / "docs")
    if case.get("intake_from_prompt"):   # an agent PM passes only text a person gave it
        result["intake_from_prompt"] = artifact_grader.intake_from_prompt(ws / "docs", case["prompt"])
        result["pass"] = result["pass"] and result["intake_from_prompt"]["pass"]
    result.update({"kind": "run", "case": case["id"], "runtime": args.runtime, "model": args.model,
                   "cost_usd": cost_usd(run_dir / "transcript.jsonl")})
    usage = result_usage(run_dir / "transcript.jsonl")
    result["tokens"] = usage or {"in": None, "out": None}
    (run_dir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("case", "runtime", "model", "pass", "turns")}, indent=1))
    return 0 if result["pass"] else 1


def cmd_planted(args) -> int:
    specs = sorted(Path(args.spec).glob("*.json")) if Path(args.spec).is_dir() else [Path(args.spec)]
    rc = 0
    for sp in specs:
        spec = json.loads(sp.read_text(encoding="utf-8"))
        stamp = time.strftime("%Y%m%d-%H%M%S")
        run_dir = Path(args.out).resolve() / f"planted-{spec['id']}--{args.runtime}--{args.model.replace('/', '_')}--{stamp}"
        ws = run_dir / "workspace"
        if spec.get("lane") in planted_mod.DESIGN:    # the step runs in the meta repo or the provider repo
            planted_mod.build(spec, ROOT, ws)
            initiative = spec["item"]
            home = ws / ("eval-api" if spec["lane"] == "contract" else "eval-design")
            build_workspace(home, template=False)
            prompt = {"solution": f"/review-solution {initiative}", "solution-red": f"/write-solution-red {initiative}",
                      "solution-evaluate": f"/evaluate-solution {initiative}",
                      "contract": f"/review-contract {initiative} --contract {spec.get('contract')}"}[spec["lane"]]
        elif spec.get("lane", "pm") == "spec":          # service repo beside its meta clone
            cand = planted_mod.build(spec, ROOT, ws)
            initiative = cand.parent.name
            ws = cand.parents[3]
            build_workspace(ws, template=False)
            prompt = f"/review-spec {initiative}"
        else:
            build_workspace(ws)
            cand = planted_mod.build(spec, ROOT, ws)
            initiative = cand.parent.name
            prompt = {"red": "/write-prd-red", "evaluate": "/evaluate-prd"}.get(spec.get("lane", "pm"),
                                                                             "/run-readiness") + f" {initiative}"
        lines, session = [], None
        report = planted_mod.report_path(spec, ws, initiative)
        for _ in range(spec.get("max_turns", 6)):
            session, new, final = runners.turn(args.runtime, args.model, prompt, ws, session)
            lines += new
            if report.is_file():
                break
            prompt = simulated_pm.answer(final)
        (run_dir / "transcript.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        verdict = planted_mod.detected(spec, report)
        result = {"kind": "planted", "case": spec["id"], "runtime": args.runtime, "model": args.model,
                  "pass": verdict["detected"], "cost_usd": cost_usd(run_dir / "transcript.jsonl"), **verdict}
        (run_dir / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result))
        rc |= 0 if verdict["detected"] else 1
    return rc


def cmd_grade(args) -> int:
    events = transcript.load(Path(args.file))
    expected = [k for k in (args.expect or "").split(",") if k]
    result = grade_run(events, args.skill, args.id, expected, Path(args.docs) if args.docs else None)
    print(json.dumps(result, indent=2))
    return 0 if result["pass"] else 1


def cmd_report(args) -> int:
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(args.dir).rglob("result.json"))]
    runs = [r for r in rows if r.get("kind") == "run"]
    planted_rows = [r for r in rows if r.get("kind") == "planted"]
    out = ["# Eval report", "", "## Skill runs", "",
           "| Case | Runtime | Model | Pass | Turn discipline | Must-ask missing | Artifacts | Turns | Tokens in/out | Cost |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in runs:
        hard = [f["code"] for f in r["trace"]["findings"] if not f["warn"]]
        arts = r.get("artifacts", [])
        out.append(f"| {r['case']} | {r['runtime']} | {r['model']} | {'✅' if r['pass'] else '❌'} | "
                   f"{'ok' if not hard else ', '.join(sorted(set(hard)))} | "
                   f"{', '.join(r.get('must_ask', {}).get('missing', [])) or '—'} | "
                   f"{sum(a['pass'] for a in arts)}/{len(arts)} | {r['turns']} | "
                   f"{('%s/%s' % (r['tokens']['in'], r['tokens']['out'])) if r['tokens'].get('in') else 'not reported'} | "
                   f"{('$%.2f' % r['cost_usd']) if r.get('cost_usd') else 'not reported'} |")
    out += ["", "## Planted defects (judge detection)", "", "| Runtime | Model | Detected | Cases |", "|---|---|---|---|"]
    groups: dict[tuple, list] = {}
    for r in planted_rows:
        groups.setdefault((r["runtime"], r["model"]), []).append(r)
    for (rt, model), rs in sorted(groups.items()):
        hit = sum(r["pass"] for r in rs)
        out.append(f"| {rt} | {model} | {hit}/{len(rs)} | " +
                   ", ".join(f"{r['case']} {'✅' if r['pass'] else '❌'}" for r in rs) + " |")
    walks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(Path(args.dir).rglob("walk.json"))]
    if walks:
        out += ["", "## Walk records (prayog check prd --record)", "",
                "| Item | Phase | Pass | Readiness questions / rounds | Candidates | Promote | Owner decisions |",
                "|---|---|---|---|---|---|---|"]
        for w in (w for w in walks if "candidates_scored" in (w.get("record") or {})):
            r, p = w["record"], w["record"].get("promote")    # /evaluate-prd's, once the walk reached it
            out.append(f"| {w['id']} | {r['phase']} | {'✅' if w['verdict'] == 'PASS' else '❌'} | "
                       f"{r['readiness_questions']} / {r['readiness_rounds']} | {r['candidates_scored']} | "
                       f"{'—' if p is None else 'n=%s%s' % (p['chosen_n'], ' override' if p['override'] else '')} | "
                       f"{r['owner_decisions']['made_by_owner']}/{r['owner_decisions']['total']} |")
    print("\n".join(out))
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("case"); r.add_argument("--runtime", required=True, choices=list(runners.RUNTIMES))
    r.add_argument("--model", required=True); r.add_argument("--out", default="runs")
    p = sub.add_parser("planted"); p.add_argument("spec"); p.add_argument("--runtime", required=True, choices=list(runners.RUNTIMES))
    p.add_argument("--model", required=True); p.add_argument("--out", default="runs")
    g = sub.add_parser("grade-transcript"); g.add_argument("file"); g.add_argument("--skill", required=True)
    g.add_argument("--id", required=True)
    g.add_argument("--expect", default=""); g.add_argument("--docs")
    rp = sub.add_parser("report"); rp.add_argument("dir")
    args = ap.parse_args(argv[1:])
    return {"run": cmd_run, "planted": cmd_planted, "grade-transcript": cmd_grade, "report": cmd_report}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
