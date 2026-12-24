"""Build the generated documents from the command list and the formats."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import formats  # noqa: E402

COMMANDS = (
    ("check", "Is this paper well formed under its format?", "One paper and the papers its header names", "Nothing"),
    ("checklist", "What must a reviewer judge for this kind of paper?", "One format", "Nothing"),
    ("next", "What is the one next step for this item or standing paper?", "Paper headers, reviews, records, formats, the programme file", "Nothing"),
    ("record", "What just happened?", "The paper, and one JSON object on standard input", "One run file, and the item-record file when the paper has a status"),
    ("mount", "Is the harness in this repo, at which release, and intact?", "A harness release and the target repo", "Harness files and the mount record"),
)


def commands_text() -> str:
    lines = [
        "# Commands",
        "",
        "Generated from the command. Do not edit by hand.",
        "",
        "Every command exits 0 for pass, 1 for findings and 2 for refused, and takes `--json`.",
        "",
    ]
    for name, question, reads, writes in COMMANDS:
        lines += [
            f"## `{name}`",
            "",
            f"- Question: {question}",
            f"- Reads: {reads}",
            f"- Writes: {writes}",
            "",
        ]
    lines += [
        "The only other options are `checklist --all`, `record --override`, and for `mount`:",
        "`--role`, `--skills-dir`, `--dry-run`, `--check`.",
        "",
    ]
    return "\n".join(lines)


def formats_text() -> str:
    lines = [
        "# Formats",
        "",
        "Generated from `formats/`. Do not edit by hand.",
        "",
    ]
    for name in formats.names():
        fmt = formats.load(name)
        lines += [
            f"## {fmt['paper']}",
            "",
            f"- Version: {fmt['version']}",
            f"- Size limit: {fmt['max_words']} words",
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
