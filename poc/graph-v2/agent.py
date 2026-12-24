"""PoC orchestrator (Mandate-style). Each round: read the frontier, run every runnable step an agent may do
(all of them in that round — the parallel fan-out), sign the gates autonomy lets an agent sign, and report
what waits for a human. It uses the same commands and checks a person uses; it cannot skip ahead.

usage: poc-agent ID [--once | --until-stuck | --live] [--llm] [--as agent-1]"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine as E   # noqa: E402
import poc           # noqa: E402


def round_once(item: str, actor: str, llm: bool = False) -> tuple[list[str], list[str]]:
    P = E.Programme()
    fr = P.frontier(item)
    ident = P.ident(actor)
    acted, waiting = [], []
    for e in fr["entries"]:
        st = e["state"]
        tag = f"{e.get('step') or e.get('gate')}{' ' + e['instance'] if e.get('instance') else ''} @ {e.get('repo')}"
        if e.get("type") == "step" and st in ("runnable", "taken"):
            if st == "taken" and e.get("by") != actor:
                waiting.append(f"{tag}: taken by {e['by']} — skipped")
                continue
            if llm and not acted:
                acted.append(run_llm(e, item, actor))
                continue
            try:
                poc.do(item, e["step"], e.get("instance"), actor, e["repo"])
                acted.append(f"/{tag}")
            except E.Refusal as r:
                waiting.append(f"{tag}: refused — {r}")
        elif e.get("type") == "gate" and st in ("runnable", "partial", "stale"):
            allowed = ident["type"] in (P.ct["autonomy"]["sign"].get(e["gate"]) or [])
            if not allowed:
                waiting.append(f"sign {tag}: needs a human ({', '.join(e.get('who') or []) or 'no eligible signer'})")
                continue
            try:
                poc.sign(item, e["gate"], e.get("instance"), actor, e["repo"])
                acted.append(f"signed {tag}")
            except E.Refusal as r:
                waiting.append(f"sign {tag}: {r}")
        elif st == "blocked":
            for q in e["questions"]:
                waiting.append(f"{tag}: owner question {q['q']} ({q['owner_team']}) — an agent never answers it")
    return acted, waiting


def run_llm(e: dict, item: str, actor: str) -> str:
    """One step done by a real Claude Code agent in that repo, following the skill (L1)."""
    root = E.find_root()
    repo = root / e["repo"]
    args = f"{item}" + (f" {e['instance']}" if e.get("instance") and e.get("of") != "repo" else "")
    prompt = (f"Run the /{e['step']} skill for {args} as described in .claude/skills/{e['step']}/SKILL.md, "
              f"passing --as {actor}. Do the work the skill asks for, run its command, and finish by printing the "
              f"command output.")
    env = dict(os.environ, POC_ACTOR=actor, POC_HOME=str(root))
    r = subprocess.run(["claude", "-p", prompt, "--permission-mode", "acceptEdits",
                        "--allowedTools", "Bash", "Read", "Write", "Grep", "Glob"],
                       cwd=repo, env=env, capture_output=True, text=True, timeout=900)
    tail = (r.stdout or r.stderr).strip().splitlines()[-12:]
    return f"/{e['step']} via claude -p (exit {r.returncode}):\n      " + "\n      ".join(tail)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="poc-agent")
    ap.add_argument("item")
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--until-stuck", action="store_true")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--llm", action="store_true")
    ap.add_argument("--as", dest="actor", default="agent-1")
    a = ap.parse_args(argv)
    n = 0
    try:
        while True:
            n += 1
            acted, waiting = round_once(a.item, a.actor, a.llm)
            if acted or not a.live:
                print(f"── round {n} ({a.actor}) " + "─" * 40)
                for x in acted:
                    print(f"  ran   {x}")
                for x in waiting:
                    print(f"  wait  {x}")
                if not acted:
                    print("  nothing an agent may do now")
            if E.Programme().frontier(a.item)["done"]:
                print("✓ flow complete")
                break
            if a.live:
                time.sleep(3)
                continue
            if not a.until_stuck or not acted:
                break
            a.llm = False
        print("\n" + poc.render(E.Programme().frontier(a.item), a.actor))
        return 0
    except KeyboardInterrupt:
        return 0
    except E.Refusal as r:
        print(f"REFUSED  {r}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
