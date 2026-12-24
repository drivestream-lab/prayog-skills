"""Arguments and exit codes of the prayog command. No other logic lives here."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from prayog import checker, checklist, formats
from prayog.paper import Unreadable

VERSION = (formats.ROOT / "VERSION").read_text(encoding="utf-8").strip()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="prayog", description=f"Prayog {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)
    check_p = sub.add_parser("check", help="check a paper against its format; reports every finding")
    check_p.add_argument("paper")
    check_p.add_argument("--json", action="store_true")
    list_p = sub.add_parser("checklist", help="print what a paper must have; --all includes what the command checks")
    list_p.add_argument("kind")
    list_p.add_argument("--all", action="store_true", help="every attribute, for the writer")
    list_p.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "check":
            return checker.report(Path(args.paper), args.json)
        return checklist.report(args.kind, args.all, args.json)
    except Unreadable as err:
        print(err.line(), file=sys.stderr)
        return 2
