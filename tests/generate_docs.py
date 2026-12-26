"""Build the generated documents from the command parser and the formats."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import formats  # noqa: E402
from prayog.cli import parser_fn  # noqa: E402


def _option_names(parser: argparse.ArgumentParser) -> list[str]:
    names = []
    for action in parser._actions:
        if action.option_strings:
            if action.option_strings == ["-h", "--help"]:
                continue
            names.append("/".join(action.option_strings))
        elif action.dest != "help":
            names.append(action.dest)
    return names


def commands_text() -> str:
    parser = parser_fn()
    lines = [
        "# Commands",
        "",
        "Generated from the command. Do not edit by hand.",
        "",
        "Every command exits 0 for pass, 1 for findings and 2 for refused, and takes `--json`.",
        "",
    ]
    sub = next(action for action in parser._actions if isinstance(action, argparse._SubParsersAction))
    for name, subparser in sub.choices.items():
        help_text = next(
            (choice.help for choice in sub._choices_actions if choice.dest == name),
            "",
        )
        lines += [
            f"## `{name}`",
            "",
            f"- Question: {subparser.get_default('question')}",
            f"- Reads: {subparser.get_default('reads')}",
            f"- Writes: {subparser.get_default('writes')}",
            f"- Does: {help_text}",
            f"- Arguments: {', '.join(f'`{item}`' for item in _option_names(subparser)) or 'none'}",
            "",
        ]
    return "\n".join(lines) + "\n"


def formats_text() -> str:
    lines = [
        "# Formats",
        "",
        "Generated from `formats/`. Do not edit by hand.",
        "",
        "## Ids",
        "",
        "| Prefix | Kind | Lives in |",
        "| --- | --- | --- |",
    ]
    lives = {}
    kinds = {}
    for name in formats.names():
        fmt = formats.load(name)
        for section in fmt.get("section") or []:
            pattern = section.get("item_id")
            if not pattern:
                continue
            prefix = pattern.split("-", 1)[0]
            kinds[prefix] = section["title"]
            lives.setdefault(prefix, [])
            if fmt["paper"] not in lives[prefix]:
                lives[prefix].append(fmt["paper"])
    for prefix in sorted(kinds):
        lines.append(f"| {prefix} | {kinds[prefix]} | {', '.join(lives[prefix])} |")
    lines.append("")
    for name in formats.names():
        fmt = formats.load(name)
        lines += [
            f"## {fmt['paper']}",
            "",
            f"- Version: {fmt['version']}",
            f"- Size: {fmt['max_words']} words"
            + ("" if any(a.get("rule") == "max-words" for a in fmt["attribute"]) else " (a signal)"),
            f"- Skill: {fmt['skill']}",
            f"- Role: {fmt['role']}",
            "",
        ]
        for section in fmt.get("section") or []:
            lines.append(f"- Section: {section['title']}")
        if fmt.get("section"):
            lines.append("")
        for attr in fmt["attribute"]:
            lines.append(f"- {attr['id']} ({attr['kind']}): {attr['statement']}")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    (ROOT / "docs" / "commands.md").write_text(commands_text(), encoding="utf-8")
    (ROOT / "docs" / "formats.md").write_text(formats_text(), encoding="utf-8")
