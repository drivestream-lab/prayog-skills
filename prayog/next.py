"""The module of next: the one next step for an item or a standing paper."""
from __future__ import annotations

import json
import sys

from prayog import place, programme
from prayog.paper import Unreadable

QUESTION = "What is the one next step for this item or standing paper?"
READS = "Paper headers, records, formats, the programme file"
WRITES = "Nothing"


def _print_text(answer: dict) -> None:
    step = answer.get("step")
    if step:
        print(f"{step['skill']} ({step['role']})")
        if step.get("by") == "person":
            print("by: person")
        print("inputs: " + ", ".join(step.get("inputs") or []))
        print(f"output: {step.get('output')}")
        print("capabilities: none")
        for row in step.get("later") or []:
            print(f"later: {row.get('id')} {row.get('words')}")
        from prayog import steps
        writers = {str(fmt.get("skill") or "") for fmt in steps.writer_formats(steps.load_all())}
        if step.get("skill") in writers:
            print("To stop after the understanding, say so when you start this step.")
    elif answer.get("place") == "done":
        print("nothing to do")
    for row in answer.get("waits") or []:
        hold = "holds approval" if row.get("holds_approval") else "holds nothing"
        title = row.get("title") or ""
        line = f"{row.get('id')} {title} {row.get('role')}: {row.get('why')} ({hold})".replace("  ", " ")
        if row.get("answer"):
            line += f" {row['answer']}"
        if row.get("touches"):
            line += f" touches {row['touches']}"
        print(line)
    if answer.get("approving_role"):
        print(f"approving role: {answer['approving_role']}")
    for row in answer.get("list") or []:
        print(f"list: {row.get('id')} {row.get('from')} {row.get('words')}")


def run(arg: str, as_json: bool) -> int:
    try:
        root = programme.find_root()
        answer = place.work(root, arg)
    except Unreadable as err:
        if as_json:
            print(json.dumps({"refused": {"code": err.code, "message": err.message}}))
        else:
            print(f"refused: {err.code}: {err.message}", file=sys.stderr)
        return 2
    payload = {
        "place": answer.get("place"),
        "step": answer.get("step"),
        "waits": answer.get("waits") or [],
        "list": answer.get("list") or [],
    }
    if as_json:
        print(json.dumps(payload))
        return 0
    _print_text(answer)
    said = programme.report(root, (answer.get("step") or {}).get("role"))
    if said:
        print(said)
    return 0
