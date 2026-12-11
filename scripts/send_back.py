"""Send a version back to its producer (#206 rules 1-2): a hold at the pull request, or a refusal at the gate.

Usage:
  send_back.py <gate> <id> --at pr   --reason "<why>" [--finding "<row: what fails>"]... [instance] [--model M]
  send_back.py <gate> <id> --at gate --reason "<why>" [--finding "..."]... [instance] [--model M]
  send_back.py <gate> <id> --escalated extend|accept|stop --question Q<n> [instance] [--model M]
  send_back.py <gate> <id> --show [instance]
  instance: --contract CTR-02 | --task TSK-W1-01 | --wave 2;  --kind <kind> when the papers do not say it;
  --repo <path> (default .)

`--at pr`: whoever authorizes the pull request holds it — the work goes back to the producer of the papers
(the pull request step's `revise` outcome); it counts against the lane's review loop, never the gate's rounds.
`--at gate`: the signer refuses this version — the work goes back to the producer (the gate's `revise`
outcome), and the review runs again before the gate. A gate refuses at most defaults.gate_rounds times; the
next refusal is the owner's escalation question (the gate's `escalation` kind, asked in the lane's question
log): `extend` allows one more round, `accept` means the decider signs with the findings as callouts, `stop`
ends the item. `failed` (stop the item) is never a send-back.

The record is the contract's `send-back` artifact (docs/send-back/{id}/{gate}.md, in the gate's repo):
walk-time, dropped when the gate passes. Each round keeps the digest of the producer's and the review's papers
as they were, so the frontier knows when each has moved on (content, not timestamps).

Refusals (exit 1): unknown gate / no send-back route; an empty reason; the last round not yet revised (work)
or re-reviewed (review); the gate's rounds used up (escalate); an escalation answer that is not an answered
question of the escalation kind; a stopped item. Stdlib only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402
import stamp  # noqa: E402

DECISIONS = ("extend", "accept", "stop")


def _instance(a: argparse.Namespace) -> dict:
    return {k: v for k, v in (("contract", a.contract), ("task", a.task), ("wave", a.wave)) if v}


def _doc(path: Path) -> dict:
    return pm.artifact_doc(path) if path.is_file() else {}


def render(m: dict) -> str:
    rows = "\n".join(f"| {r['round']} | {r['at']} | {r['actor']}"
                     f"{' for ' + r['on-behalf-of'] if r.get('on-behalf-of') else ''} | /{r['work']} | "
                     f"{r['reason']} |" for r in m["rounds"])
    esc = m.get("escalation")
    tail = (f"\n\n## escalation\n\n{esc['decision']} — answered in {esc['question']} by {esc['actor']} "
            f"({esc['time']})") if esc else ""
    return (f"# Send-back: {m['gate']} gate · {m['item']}\n\n"
            f"| round | at | by | back to | reason |\n|---|---|---|---|---|\n{rows}{tail}\n\n"
            f"## manifest\n\n```json\n{json.dumps(m, indent=1)}\n```\n")


def escalation_answered(repo: Path, iid: str, at: dict, nodes: list[str], kind: str, qid: str) -> str:
    """'' when question `qid` is an answered `kind` question in the lane's question log, else why not."""
    import check  # noqa: F401  (handoff paths)
    c = pm.contract()
    for node in nodes:
        for art in (c["nodes"].get(node) or {}).get("produces") or []:
            if "question" not in art or art not in c["artifacts"]:
                continue
            for rel in pm.artifact_files(art, iid, repo):
                for q in pm.question_blocks((repo / rel).read_text(encoding="utf-8")):
                    if q["id"] != qid.lstrip("Q") and q["id"] != qid:
                        continue
                    f = q["fields"]
                    if f.get("kind") != kind:
                        return f"{qid} is a {f.get('kind')!r} question; the escalation is a {kind} question"
                    if pm.blank(f.get("answer")):
                        return f"{qid} is not answered yet"
                    return ""
    return f"no question {qid} in the lane's question log ({', '.join(nodes)})"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("gate")
    ap.add_argument("id")
    ap.add_argument("--at", choices=("pr", "gate"))
    ap.add_argument("--reason", default="")
    ap.add_argument("--finding", action="append", default=[])
    ap.add_argument("--escalated", choices=DECISIONS)
    ap.add_argument("--question", default="")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--contract")
    ap.add_argument("--task")
    ap.add_argument("--wave")
    ap.add_argument("--kind")
    ap.add_argument("--model")
    ap.add_argument("--repo", default=".")
    a = ap.parse_args(argv)
    repo, iid, gate, at = Path(a.repo).resolve(), a.id, a.gate, _instance(a)
    if gate not in pm.gates():
        print(f"REFUSED  {gate} is not a gate")
        return 1
    kind = a.kind or pm.item_kind(repo, iid)[0]
    if not kind:
        print(f"REFUSED  no kind for {iid}: pass --kind")
        return 1
    path = pm.send_back_path(repo, iid, gate, at)
    state = pm.send_back_state(kind, gate, iid, repo, at)
    if a.show:
        print(path.read_text(encoding="utf-8") if path.is_file() else f"no send-back for {gate} {iid}")
        return 0
    m = _doc(path) or {"item": iid, "gate": gate, "rounds": []}
    esc = m.get("escalation") or {}
    if esc.get("decision") == "stop":
        print(f"REFUSED  the owner stopped {iid} at the {gate} gate ({esc.get('question')})")
        return 1
    who, problem = stamp.identity(repo, a.model)
    if problem:
        print(f"REFUSED  {problem}")
        return 1
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    g = pm.gates()[gate]
    ekind = g.get("escalation")

    if a.escalated:
        if not state or state["refusals"] < state["cap"]:
            print(f"REFUSED  nothing to escalate: the {gate} gate has rounds left")
            return 1
        if esc:
            print(f"REFUSED  already escalated: {esc.get('decision')} ({esc.get('question')}); an extension is once")
            return 1
        producer, review = pm.send_back_route(kind, gate, "gate")
        why = escalation_answered(repo, iid, at, [n for n in (producer, review) if n], ekind, a.question)
        if why:
            print(f"REFUSED  {why}")
            return 1
        m["escalation"] = {"decision": a.escalated, "question": a.question, "time": now, **who}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render(m), encoding="utf-8")
        print(f"RECORDED  {a.escalated}: {path.relative_to(repo)}")
        return 0

    if not a.at:
        print("REFUSED  say where it is sent back from: --at pr | --at gate")
        return 1
    if pm.blank(a.reason):
        print("REFUSED  a send-back names its reason (--reason): the producer acts on it")
        return 1
    producer, review = pm.send_back_route(kind, gate, a.at)
    if not producer:
        where = pm.pr_step(gate) if a.at == "pr" else gate
        print(f"REFUSED  {where or gate} has no revise outcome: nothing to send back to")
        return 1
    if state and state["pending"]:
        last = state["last"]
        step = last["work"] if state["pending"] == "work" else last["review"]
        print(f"REFUSED  round {last['round']} is still with /{step}: it has not "
              f"{'revised' if state['pending'] == 'work' else 're-run'} since")
        return 1
    if a.at == "gate" and state and state["refusals"] >= state["cap"]:
        if esc.get("decision") == "accept":
            print(f"REFUSED  the owner accepted at the cap ({esc.get('question')}): sign, with the findings as callouts")
            return 1
        owner = (pm.contract()["decision_kinds"].get(ekind) or {}).get("owner")
        print(f"REFUSED  the {gate} gate has refused {state['refusals']} times (defaults.gate_rounds): ask the "
              f"{ekind} question to the {owner} (extend once, accept, stop), then "
              f"send_back.py {gate} {iid} --escalated <decision> --question Q<n>")
        return 1
    import check
    hp = lambda node: check.handoff_path(node, iid, repo, at)[0] if node else None  # noqa: E731
    m["rounds"].append({"at": a.at, "round": len(m["rounds"]) + 1, "reason": a.reason.strip(),
                        "findings": [f.strip() for f in a.finding if f.strip()],
                        "work": producer, "work-digest": pm.file_digest(hp(producer)),
                        "review": review, "review-digest": pm.file_digest(hp(review)), "time": now, **who})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(m), encoding="utf-8")
    print(f"RECORDED  {path.relative_to(repo)} — back to /{producer}"
          + (f", then /{review}" if review else "") + f", then the {gate} gate")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
