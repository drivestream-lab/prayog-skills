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
    gated = any(attr.get("rule") == "max-words" for attr in fmt["attribute"])
    size = f"at most {fmt['max_words']} words" if gated else f"{fmt['max_words']} words is a signal"
    return f"{fmt['paper']} format {fmt['version']}, {size}"


def run(kind: str, include_all: bool, as_json: bool) -> int:
    try:
        rows = attributes(kind, include_all)
        title = heading(kind)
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
        print(json.dumps({"attributes": rows}))
        return 0
    print(title)
    for row in rows:
        weight = "must fix" if row["must_fix"] else "note"
        print(f"{row['code']} [{row['kind']}, {weight}] {row['statement']}")
    return 0
