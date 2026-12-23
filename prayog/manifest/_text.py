"""Paper text: frontmatter, sections, the manifest block, tables and the questions log."""
from __future__ import annotations

import json
import re
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'QID', 'PATHLIKE', 'json_doc', 'frontmatter', 'scalar', 'body', 'sections', 'manifest', 'blank',
    'table_ids', 'OPTION_COLS', 'OPTION_EXTRA', 'options_table', 'OPTION_ROW', 'OPTION_HEAD',
    'question_blocks', 'REST', 'rests_on', 'applies_to',
]


QID = re.compile(r"^Q\d+$")


# a repo path: with a folder (src/app/routes.py), or a top-level file with an extension (README.md)
PATHLIKE = re.compile(r"[\w.-]+(?:/[\w.-]+)+|(?<![\w./-])[\w-]+(?:\.[\w-]+)+(?![\w/-])")


def json_doc(path: Path) -> tuple[dict | None, str]:
    """A JSON document (a manifest.yaml written in JSON form is valid YAML)."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return None, f"{path.name} is not a JSON document ({e})"
    return (data, "") if isinstance(data, dict) else (None, f"{path.name} is not a JSON object")


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    out = {}
    for line in text.split("\n---\n", 1)[0].splitlines()[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def scalar(value):
    """A manifest or frontmatter value, with null, ~, empty and none read as absent (None)."""
    if value is None or (isinstance(value, str) and value.strip().lower() in ("", "null", "~", "none")):
        return None
    return value


def body(text: str) -> str:
    return text.split("\n---\n", 1)[-1] if text.startswith("---") else text


def sections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    parts = re.split(r"^##\s+(.+?)\s*$", text, flags=re.M)
    for i in range(1, len(parts), 2):
        out[parts[i].strip().lower()] = parts[i + 1]
    return out


def manifest(text: str) -> tuple[dict | None, str]:
    """The json block under `## manifest`, or (None, why)."""
    m = re.search(r"```json\s*\n(.*?)\n```", sections(text).get("manifest", ""), re.S)
    if not m:
        return None, "no ```json block under ## manifest"
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        return None, f"invalid json ({e.msg} at line {e.lineno})"
    return (data, "") if isinstance(data, dict) else (None, "manifest is not a json object")


def blank(v) -> bool:
    return not isinstance(v, str) or not v.strip()


def table_ids(text: str) -> set[str]:
    return set(pm.DEF_ROW.findall(text))


OPTION_COLS = ("text", "pros", "cons")  # the persisted options table; an assumption question adds `closes`,


OPTION_EXTRA = ("edit", "closes")       # a review question `edit` (what the option changes in the paper)


def options_table(options: list[dict]) -> str:
    """The question log's options: one markdown table row per option (`| **A** | text | pros | cons |`), with an
    `edit` column when any option says what it changes in the paper (a gate review) and a `closes` column when any
    option closes an assumption. Cells hold no `|` (prayog ask flattens them)."""
    cols = OPTION_COLS + tuple(c for c in OPTION_EXTRA if any(o.get(c) for o in options))
    head = "| option | " + " | ".join(cols) + " |\n|" + "---|" * (len(cols) + 1)
    rows = "\n".join(f"| **{o['id']}** | " + " | ".join(str(o.get(c) or "") for c in cols) + " |" for o in options)
    return f"{head}\n{rows}"


OPTION_ROW = re.compile(r"^\|\s*\*\*([A-E])\*\*\s*\|(.*)\|\s*$", re.M)


OPTION_HEAD = re.compile(r"^\|\s*option\s*\|(.*)\|\s*$", re.M)


def question_blocks(text: str) -> list[dict]:
    """`## Q{n}` blocks → [{id, fields, options, option_parts, body}]; options from the block's options table."""
    out = []
    for m in re.finditer(r"^##\s+(Q\d+)\b.*?$(.*?)(?=^##\s+Q\d+\b|\Z)", text, re.M | re.S):
        b = m.group(2)
        fields = {f.group(1).lower(): f.group(2).strip()
                  for f in re.finditer(r"^-[ \t]*([a-z_-]+):[ \t]*(.*)$", b, re.M)}
        head = OPTION_HEAD.search(b)
        cols = [c.strip().lower() for c in head.group(1).split("|")] if head else list(OPTION_COLS)
        options: dict[str, str] = {}
        parts: dict[str, dict[str, str]] = {}
        for r in OPTION_ROW.finditer(b):
            cells = dict(zip(cols, (c.strip() for c in r.group(2).split("|"))))
            options[r.group(1)] = cells.get("text", "")
            parts[r.group(1)] = {k: v for k, v in cells.items() if k != "text" and v}
        out.append({"id": m.group(1), "fields": fields, "options": options, "option_parts": parts, "body": b})
    return out


REST = re.compile(r"^(.+?)\s*\[\s*([a-z-]+)\s*(?::\s*(.*?))?\s*\]$")


def _facts(raw: str) -> list[str]:
    """The facts of a rests-on line: split on `;` outside a quotation ("…", “…”) and outside a `[status: source]`
    tag, so a quoted source that holds a semicolon stays one fact."""
    out, cur, quote, depth = [], [], "", 0
    pairs = {'"': '"', "“": "”"}
    for ch in raw:
        if quote:
            quote = "" if ch == quote else quote
        elif ch in pairs:
            quote = pairs[ch]
        elif ch == "[":
            depth += 1
        elif ch == "]":
            depth = max(0, depth - 1)
        elif ch == ";" and not depth:
            out.append("".join(cur))
            cur = []
            continue
        cur.append(ch)
    return out + ["".join(cur)]


def rests_on(raw: str) -> tuple[list[dict], list[str]]:
    """A recommendation's `rests-on`: `<fact> [observed: <source>]; <fact> [assumed]; …` — each fact the
    recommendation depends on, with its status from the contract (assumption_evidence) and, when observed,
    where it was observed. → ([{fact, status, source}], findings)."""
    statuses = pm.vocab("assumption_evidence")
    items, errs = [], []
    parts = [p.strip() for p in _facts(str(raw or "")) if p.strip()]
    if not parts:
        return [], ["bad-rests-on: name each fact the recommendation rests on, with its status "
                    f"(`<fact> [{statuses[0]}: <source>]`; one of {', '.join(statuses)})"]
    for p in parts:
        m = REST.match(p)
        if not m or m.group(2) not in statuses:
            errs.append(f"bad-rests-on: {p!r} — write `<fact> [<status>]`, the status one of {', '.join(statuses)}")
            continue
        fact, status, source = m.group(1).strip(), m.group(2), (m.group(3) or "").strip()
        if status == "observed" and not source:
            errs.append(f"bad-rests-on: {fact!r} is observed — say where: `[observed: <source>]`")
        items.append({"fact": fact, "status": status, "source": source})
    return items, errs


def applies_to(q: dict, default: int) -> set[int]:
    raw = q["fields"].get("applies-to")
    return {int(x) for x in re.findall(r"\d+", raw)} if raw else {default}
