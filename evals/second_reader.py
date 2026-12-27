"""Four information-only second-reader runs on the 3 draft PRDs of round two.

Written for the full sets. Do not run in this push.
Each PRD is the draft of `rounds/03-write-requirements` from one round-two chain.
The different model reads chain 2, which holds the real contradiction and the
rule nobody decided.

    python3 evals/second_reader.py <work-dir>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

RUNS = (
    {
        "id": "same-1",
        "prd": "docs/phases/scratch.1-runs/after-115-r2/chain/run1/rounds/03-write-requirements/prd.md",
        "model": "grok-4.7-high",
        "session": "fresh",
    },
    {
        "id": "same-2",
        "prd": "docs/phases/scratch.1-runs/after-115-r2/chain/run2/rounds/03-write-requirements/prd.md",
        "model": "grok-4.7-high",
        "session": "fresh",
    },
    {
        "id": "same-3",
        "prd": "docs/phases/scratch.1-runs/after-115-r2/chain/run3/rounds/03-write-requirements/prd.md",
        "model": "grok-4.7-high",
        "session": "fresh",
    },
    {
        "id": "other-1",
        "prd": "docs/phases/scratch.1-runs/after-115-r2/chain/run2/rounds/03-write-requirements/prd.md",
        "model": "cursor-grok-4.6-high",
        "session": "fresh",
    },
)


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(json.dumps({"written": True, "run": False, "runs": list(RUNS)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
