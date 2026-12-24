"""The module of `checklist`: what a paper must have, read from its format."""
from __future__ import annotations

import json

from prayog import formats


def rows(kind: str, all_attributes: bool) -> tuple[dict, list[dict]]:
    fmt = formats.load(kind)
    chosen = [a for a in fmt["attribute"] if all_attributes or a["kind"] == "judgement"]
    return fmt, chosen


def report(kind: str, all_attributes: bool, as_json: bool) -> int:
    fmt, chosen = rows(kind, all_attributes)
    if as_json:
        print(json.dumps(chosen, indent=1))
        return 0
    print(f"{fmt['paper']} format {fmt['version']}, at most {fmt['max_words']} words")
    for attr in chosen:
        weight = "must fix" if attr.get("must_fix", True) else "note"
        print(f"{attr['id']} [{attr['kind']}, {weight}] {attr['statement']}")
    return 0
