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
        question="Is this paper well formed under its format?",
        reads="One paper and the papers its header names",
        writes="Nothing",
    )
    p = sub.add_parser("checklist", help="print what the reviewer judges for a kind of paper")
    p.add_argument("kind")
    p.add_argument("--all", action="store_true", help="include what the command checks")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        run=lambda args: checklist.run(args.kind, args.all, args.json),
        question="What must a reviewer judge for this kind of paper?",
        reads="One format",
        writes="Nothing",
    )
    p = sub.add_parser("next", help="name the one next step for an item or a standing paper")
    p.add_argument("item")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        run=lambda args: next_cmd.run(args.item, args.json),
        question="What is the one next step for this item or standing paper?",
        reads="Paper headers, reviews, records, formats, the programme file",
        writes="Nothing",
    )
    p = sub.add_parser("record", help="write the run record, and the item record when the paper has a status")
    p.add_argument("paper")
    p.add_argument("--override")
    p.add_argument("--json", action="store_true")
    p.set_defaults(
        run=lambda args: record.run(args.paper, args.override, args.json),
        question="What just happened?",
        reads="The paper, and one JSON object on standard input",
        writes="One run file, and the item-record file when the paper has a status",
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
        question="Is the harness in this repo, at which release, and intact?",
        reads="A harness release and the target repo",
        writes="Harness files and the mount record",
    )
    return parser


def main(argv: list[str]) -> int:
    parser = parser_fn()
    try:
        args = parser.parse_args(argv)
    except SystemExit as err:
        return 2 if err.code else 0
    return args.run(args)
