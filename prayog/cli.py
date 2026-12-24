"""Arguments and exit codes for prayog. Each command lives in its own module."""
from __future__ import annotations

import argparse

from prayog import checker, checklist, formats

VERSION = (formats.ROOT / "VERSION").read_text(encoding="utf-8").strip()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="prayog", description=f"Prayog {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("check", help="check a paper against its format; reports every finding")
    p.add_argument("paper")
    p.add_argument("--json", action="store_true")
    p.set_defaults(run=lambda args: checker.run(args.paper, args.json))
    p = sub.add_parser("checklist", help="print what the reviewer judges for a kind of paper")
    p.add_argument("kind")
    p.add_argument("--all", action="store_true", help="include what the command checks")
    p.add_argument("--json", action="store_true")
    p.set_defaults(run=lambda args: checklist.run(args.kind, args.all, args.json))
    try:
        args = parser.parse_args(argv)
    except SystemExit as err:
        return 2 if err.code else 0
    return args.run(args)
