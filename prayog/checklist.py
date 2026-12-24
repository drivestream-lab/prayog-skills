"""What a reviewer must judge for a kind of paper. Read from the format, never restated."""
from __future__ import annotations

from prayog import formats


def rows(kind: str, everything: bool = False) -> tuple[dict, list[dict]]:
    """The format, and its judgement attributes (or all of them when `everything`)."""
    fmt = formats.load(kind)
    return fmt, [a for a in fmt["attribute"] if everything or a["kind"] == "judgement"]
