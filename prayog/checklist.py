"""The module of checklist: what a paper must have, for its writer or its reviewer."""
from __future__ import annotations

import json
import sys

from prayog import formats
from prayog.paper import Unreadable

QUESTION = "What must a reviewer judge for this kind of paper?"
READS = "One format"
WRITES = "Nothing"


def attributes(kind: str, include_all: bool) -> list[dict]:
    fmt = formats.load(kind)
    rows = []
    for attr in fmt["attribute"]:
        if include_all or attr["kind"] == "judgement":
            rows.append({
                "code": attr["id"],
                "kind": attr["kind"],
                "must_fix": attr.get("must_fix", True),
                "statement": attr["statement"],
            })
    return rows


def heading(kind: str) -> str:
    fmt = formats.load(kind)
    return f"{fmt['paper']} format {fmt['version']}"


def journey(kind: str) -> dict | None:
    table = formats.load(kind).get("journey")
    if not table:
        return None
    return {
        "moments": list(table.get("moments") or []),
        "ids": list(table.get("ids") or []),
        "shape": (
            "each row is a person; each cell is design, or one or more of those ids"
            + ("; each moment also holds what the builder would decide alone, or nothing"
               if table.get("alone") else "")
        ),
    }


def tried(kind: str) -> dict | None:
    fmt = formats.load(kind)
    keys = {sec.get("key") for sec in fmt.get("section") or []}
    if not keys & {"limits", "behaviour", "requirements", "rules"}:
        return None
    return {"shape": "each row is id, case, result, against; against holds each id and the words it was held against; a semicolon parts two entries"}


def run(kind: str, include_all: bool, as_json: bool) -> int:
    try:
        rows = attributes(kind, include_all)
        title = heading(kind)
        table = journey(kind)
        trial = tried(kind)
    except Unreadable as err:
        if as_json:
            print(json.dumps({"refused": {"code": err.code, "message": err.message}}))
        else:
            print(f"refused: {err.code}: {err.message}", file=sys.stderr)
        return 2
    except Exception as err:
        if as_json:
            print(json.dumps({"refused": {"code": "bad-format", "message": str(err)}}))
        else:
            print(f"refused: bad-format: {err}", file=sys.stderr)
        return 2
    if as_json:
        payload = {"attributes": rows}
        if table:
            payload["journey"] = table
        if trial:
            payload["tried"] = trial
        print(json.dumps(payload))
        return 0
    print(title)
    for row in rows:
        weight = "must fix" if row["must_fix"] else "note"
        print(f"{row['code']} [{row['kind']}, {weight}] {row['statement']}")
    if table:
        print("journey moments: " + "; ".join(table["moments"]))
        print("journey ids: " + ", ".join(table["ids"]))
        print("journey shape: " + table["shape"])
    if trial:
        print("tried shape: " + trial["shape"])
    return 0
