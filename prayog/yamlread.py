"""Read the programme's YAML (.prayog/*.yaml, docs/contracts/ledger.yaml) with or without PyYAML.

Skills run on whatever python3 the session has; a missing PyYAML must never make a check read an empty
file and pass (fail open). `load` uses PyYAML when installed, else this stdlib reader of the subset the
programme files use: block maps and lists by indentation, flow maps and lists ({a: 1, b: [x, y]}),
quoted and plain scalars, ints, floats, true/false, null, # comments. Anything else raises
MiniYamlError naming the line — install PyYAML (`pip install pyyaml`) for full YAML.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any


class MiniYamlError(ValueError):
    pass


def load(text: str) -> Any:
    try:
        import yaml
    except ImportError:
        return _Reader(text).doc()
    return yaml.safe_load(text)


def load_file(path: Path) -> Any:
    return load(Path(path).read_text(encoding="utf-8"))


def _quoted(s: str) -> list[bool]:
    """For each character of s, whether it is inside a quoted scalar (its quotes included). A quote opens one only
    where a scalar starts (line start, after `:`, `-`, `[`, `{` or `,`); inside a plain scalar it is a character
    (`a ride's`). In single quotes `''` is a quote; in double quotes a backslash escapes the next character."""
    flags, q, i = [False] * len(s), None, 0
    while i < len(s):
        ch = s[i]
        if q:
            flags[i] = True
            if q == "'" and ch == "'" and i + 1 < len(s) and s[i + 1] == "'":
                flags[i + 1] = True
                i += 2
                continue
            if q == '"' and ch == "\\" and i + 1 < len(s):
                flags[i + 1] = True
                i += 2
                continue
            if ch == q:
                q = None
        elif ch in "'\"" and (not s[:i].rstrip() or s[:i].rstrip()[-1] in ":[{,-"):
            q, flags[i] = ch, True
        i += 1
    return flags


def _strip_comment(s: str) -> str:
    out = []
    inq = _quoted(s)
    for i, ch in enumerate(s):
        if not inq[i] and ch == "#" and (i == 0 or s[i - 1] in " \t"):
            break
        out.append(ch)
    return "".join(out).rstrip()


def _scalar(s: str) -> Any:
    s = s.strip()
    if s == "" or s in ("~", "null", "Null", "NULL"):
        return None
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"":
        body = s[1:-1]
        return body.replace("''", "'") if s[0] == "'" else body.encode().decode("unicode_escape")
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    if re.fullmatch(r"[-+]?\d+", s):
        return int(s)
    if re.fullmatch(r"[-+]?\d+\.\d*", s):
        return float(s)
    return s


def _flow(s: str, line: int) -> Any:
    s = s.strip()
    pos = 0

    def value() -> Any:
        nonlocal pos
        while pos < len(s) and s[pos] == " ":
            pos += 1
        if pos < len(s) and s[pos] == "{":
            pos += 1
            out: dict = {}
            while True:
                while pos < len(s) and s[pos] in " ,":
                    pos += 1
                if pos < len(s) and s[pos] == "}":
                    pos += 1
                    return out
                k = token(":,}")
                if pos < len(s) and s[pos] == ":":
                    pos += 1
                    out[str(_scalar(k))] = value()
                else:  # a flow entry with no `:` is a key with a null value, as in YAML
                    out[str(_scalar(k))] = None
        if pos < len(s) and s[pos] == "[":
            pos += 1
            arr: list = []
            while True:
                while pos < len(s) and s[pos] in " ,":
                    pos += 1
                if pos < len(s) and s[pos] == "]":
                    pos += 1
                    return arr
                arr.append(value())
        return _scalar(token(",}]"))

    inq = _quoted(s)

    def token(stops: str) -> str:
        nonlocal pos
        start = pos
        while pos < len(s):
            ch = s[pos]
            if not inq[pos] and ch in stops and (ch != ":" or pos + 1 == len(s) or s[pos + 1] == " "):
                break
            pos += 1
        if pos >= len(s) and stops == ":,}":
            raise MiniYamlError(f"line {line}: cannot read flow mapping {s!r} (install PyYAML)")
        return s[start:pos].strip()

    v = value()
    if s[pos:].strip():
        raise MiniYamlError(f"line {line}: unexpected {s[pos:]!r} (install PyYAML)")
    return v


class _Reader:
    def __init__(self, text: str):
        self.lines: list[tuple[int, int, str]] = []
        pending: tuple[int, str] | None = None  # a flow collection still open: (line, text so far)
        for n, raw in enumerate(text.splitlines(), 1):
            if raw.strip() in ("---", "...") or raw.lstrip().startswith("%"):
                continue
            body = _strip_comment(raw)
            if not body.strip():
                continue
            if pending:
                body = pending[1] + " " + body.strip()
                n = pending[0]
                pending = None
            if _depth(body) > 0:
                pending = (n, body)
                continue
            if "\t" in raw[: len(raw) - len(raw.lstrip())]:
                raise MiniYamlError(f"line {n}: tab indentation")
            self.lines.append((n, len(body) - len(body.lstrip()), body.strip()))
        if pending:
            raise MiniYamlError(f"line {pending[0]}: unclosed flow collection")
        self.i = 0

    def doc(self) -> Any:
        if not self.lines:
            return None
        v = self.block(self.lines[0][1])
        if self.i < len(self.lines):
            raise MiniYamlError(f"line {self.lines[self.i][0]}: unexpected indentation (install PyYAML)")
        return v

    def block(self, ind: int) -> Any:
        n, _, text = self.lines[self.i]
        if text.startswith("- ") or text == "-":
            return self.seq(ind)
        if text[0] in "{[":
            self.i += 1
            return _flow(text, n)
        if _key(text) is not None:
            return self.map(ind)
        self.i += 1
        return _scalar(text)

    def value_after(self, rest: str, ind: int, n: int) -> Any:
        if rest in ("|", ">", "|-", ">-"):
            raise MiniYamlError(f"line {n}: block scalars need PyYAML")
        if rest:
            return _flow(rest, n) if rest[0] in "{[" else _scalar(rest)
        if self.i < len(self.lines) and self.lines[self.i][1] > ind:
            return self.block(self.lines[self.i][1])
        if self.i < len(self.lines) and self.lines[self.i][1] == ind and self.lines[self.i][2].startswith("- "):
            return self.seq(ind)  # a list at the key's own indentation
        return None

    def map(self, ind: int) -> dict:
        out: dict = {}
        while self.i < len(self.lines):
            n, cur, text = self.lines[self.i]
            if cur < ind or (cur == ind and text.startswith("- ")):
                break
            if cur > ind:
                raise MiniYamlError(f"line {n}: unexpected indentation (install PyYAML)")
            kv = _key(text)
            if kv is None:
                raise MiniYamlError(f"line {n}: expected `key: value` (install PyYAML)")
            self.i += 1
            k, rest = kv
            out[k] = self.value_after(rest, ind, n)
        return out

    def seq(self, ind: int) -> list:
        out: list = []
        while self.i < len(self.lines):
            n, cur, text = self.lines[self.i]
            if cur != ind or not (text.startswith("- ") or text == "-"):
                break
            rest = text[1:].strip()
            self.i += 1
            if not rest:
                out.append(self.block(self.lines[self.i][1]) if self.i < len(self.lines)
                           and self.lines[self.i][1] > ind else None)
            elif rest[0] in "{[":
                out.append(_flow(rest, n))
            elif _key(rest) is not None:  # "- key: v" then more keys indented under it
                inner = ind + 2
                self.lines.insert(self.i, (n, inner, rest))
                out.append(self.map(inner))
            else:
                out.append(_scalar(rest))
        return out


def _depth(s: str) -> int:
    d = 0
    inq = _quoted(s)
    for i, ch in enumerate(s):
        if inq[i]:
            continue
        if ch in "{[":
            d += 1
        elif ch in "}]":
            d -= 1
    return d


def _key(text: str) -> tuple[str, str] | None:
    m = re.match(r"""^("[^"]*"|'[^']*'|[^'"{\[][^:]*?):(?:\s+(.*))?$""", text)
    if not m:
        return None
    k = m.group(1)
    return str(_scalar(k)), (m.group(2) or "").strip()
