"""prayog check | checklist | path | codes

Exit codes: 0 pass, 1 findings, 2 the command could not judge (it refuses, it never lets work through).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from prayog import checker, formats
from prayog.paper import Unreadable

VERSION = (formats.ROOT / "VERSION").read_text(encoding="utf-8").strip()


def cmd_check(args) -> int:
    findings = checker.check(Path(args.paper))
    if args.json:
        print(json.dumps([f.__dict__ for f in findings], indent=1))
    else:
        for f in findings:
            print(f.line())
        print(f"{len(findings)} finding(s)" if findings else "pass: no findings from the command's checks")
    return 1 if findings else 0


def cmd_checklist(args) -> int:
    fmt = formats.load(args.kind)
    rows = [a for a in fmt["attribute"] if args.all or a["kind"] == "judgement"]
    if args.json:
        print(json.dumps(rows, indent=1))
        return 0
    print(f"{fmt['paper']} format {fmt['version']}, at most {fmt['max_words']} words")
    for a in rows:
        weight = "must fix" if a.get("must_fix", True) else "note"
        print(f"{a['id']} [{a['kind']}, {weight}] {a['statement']}")
    return 0


def cmd_path(args) -> int:
    print(formats.load(args.kind)["path"].format(id=args.id, of=args.of))
    return 0


def cmd_codes(args) -> int:
    for name in formats.names():
        for a in formats.load(name)["attribute"]:
            print(f"{a['id']}\t{a['kind']}\t{a['statement']}")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="prayog", description=f"Prayog {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("check", help="check a paper against its format; reports every finding")
    p.add_argument("paper")
    p.add_argument("--json", action="store_true")
    p.set_defaults(run=cmd_check)
    p = sub.add_parser("checklist", help="print what the reviewer judges for a kind of paper")
    p.add_argument("kind")
    p.add_argument("--all", action="store_true", help="include what the command checks")
    p.add_argument("--json", action="store_true")
    p.set_defaults(run=cmd_checklist)
    p = sub.add_parser("path", help="print where a paper of an item lives")
    p.add_argument("kind")
    p.add_argument("id")
    p.add_argument("--of", default="paper", help="for a review: the kind of paper it reviews")
    p.set_defaults(run=cmd_path)
    p = sub.add_parser("codes", help="list every finding code")
    p.set_defaults(run=cmd_codes)
    args = parser.parse_args(argv)
    try:
        return args.run(args)
    except Unreadable as err:
        print(f"refused: {err}", file=sys.stderr)
        return 2
