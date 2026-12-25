"""Arguments and exit codes for prayog. Each command lives in its own module."""
from __future__ import annotations

import argparse

from prayog import checker, checklist, formats, mount, next as next_cmd, record

VERSION = (formats.ROOT / "VERSION").read_text(encoding="utf-8").strip()


def parser_fn() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="prayog", description=f"Prayog {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("check", help="check a paper against its format; reports every finding")
    p.add_argument("paper")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        run=lambda args: checker.run(args.paper, args.json),
        question=checker.QUESTION, reads=checker.READS, writes=checker.WRITES,
    )
    p = sub.add_parser("checklist", help="print what the reviewer judges for a kind of paper")
    p.add_argument("kind")
    p.add_argument("--all", action="store_true", help="include what the command checks")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        run=lambda args: checklist.run(args.kind, args.all, args.json),
        question=checklist.QUESTION, reads=checklist.READS, writes=checklist.WRITES,
    )
    p = sub.add_parser("next", help="name the one next step for an item or a standing paper")
    p.add_argument("item")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        run=lambda args: next_cmd.run(args.item, args.json),
        question=next_cmd.QUESTION, reads=next_cmd.READS, writes=next_cmd.WRITES,
    )
    p = sub.add_parser("record", help="write the run record, and the item record when the format defines a status and the paper belongs to an item")
    p.add_argument("paper")
    p.add_argument("--override")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        run=lambda args: record.run(args.paper, args.override, args.json),
        question=record.QUESTION, reads=record.READS, writes=record.WRITES,
    )
    p = sub.add_parser("mount", help="place one release into one repo, or check what was placed")
    p.add_argument("repo", nargs="?")
    p.add_argument("--role")
    p.add_argument("--skills-dir", default=".claude/skills")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--check", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        run=lambda args: mount.run(
            args.repo, args.role, args.skills_dir, args.dry_run, args.check, args.json,
        ),
        question=mount.QUESTION, reads=mount.READS, writes=mount.WRITES,
    )
    return parser


def main(argv: list[str]) -> int:
    parser = parser_fn()
    try:
        args = parser.parse_args(argv)
    except SystemExit as err:
        return 2 if err.code else 0
    return args.run(args)
