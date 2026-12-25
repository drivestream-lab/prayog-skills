"""Drive T3 batches. Writes one JSON line per run under the work folder.

    python3 evals/t3_drive.py <work-dir> <model> review|shape|held
"""
from __future__ import annotations

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

REVIEW = (
    [HERE / "brief" / "cases" / f"{name}.toml" for name in (
        "brief-appetite-too-small", "brief-measure-unreadable", "brief-no-evidence",
        "brief-no-how-often", "brief-no-why-now", "brief-out-of-scope-no-why",
        "brief-states-solution", "brief-clean",
    )]
    + [HERE / "prd" / "cases" / f"{name}.toml" for name in (
        "prd-asks-known-answer", "prd-brief-risk-dropped", "prd-measure-changed",
        "prd-missing-party", "prd-scope-exceeded", "prd-states-solution",
        "prd-unconfirmed-as-fact", "prd-untestable-example", "prd-missing-party-three",
        "prd-clean",
    )]
    + [HERE / "context" / "cases" / f"{name}.toml" for name in (
        "context-opinion-as-fact", "context-facts-contradict", "context-clean",
    )]
)
SHAPE = sorted((HERE / "shape" / "cases").glob("*.toml"))
HELD = [
    HERE / "held" / "brief" / "cases" / "brief-held-clean.toml",
    HERE / "held" / "brief" / "cases" / "brief-held-no-evidence.toml",
    HERE / "held" / "brief" / "cases" / "brief-held-solution.toml",
    HERE / "held" / "prd" / "cases" / "prd-held-missing-party.toml",
    HERE / "held" / "prd" / "cases" / "prd-held-solution.toml",
    HERE / "held" / "prd-clean" / "cases" / "prd-held-clean.toml",
]


def one(case: Path, skill: str, model: str, out: Path) -> dict:
    proc = subprocess.run(
        [sys.executable, str(HERE / "t3_batch.py"), str(case), skill, model, str(out)],
        cwd=ROOT, capture_output=True, text=True,
    )
    line = (proc.stdout or "").strip().splitlines()
    if line:
        try:
            row = json.loads(line[-1])
        except json.JSONDecodeError:
            row = None
        else:
            if row.get("stop_batch") or proc.returncode == 0:
                return row
    if proc.returncode != 0 or not line:
        return {"case": case.stem, "skill": skill, "model": model, "score": "failed", "error": proc.stderr}
    return json.loads(line[-1])


def main() -> None:
    work = Path(sys.argv[1])
    model = sys.argv[2]
    kind = sys.argv[3]
    work.mkdir(parents=True, exist_ok=True)
    jobs = []
    if kind == "review":
        cases, skill, runs = REVIEW, "review-paper", 5
    elif kind == "shape":
        cases, skill, runs = SHAPE, "shape-item", 5
    elif kind == "held":
        cases, skill, runs = HELD, "review-paper", 1
    else:
        raise SystemExit(__doc__)
    for case in cases:
        for n in range(1, runs + 1):
            jobs.append((case, skill, work / f"{case.stem}-{n}"))
    results = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {pool.submit(one, case, skill, model, out): (case, out) for case, skill, out in jobs}
        for fut in as_completed(futs):
            row = fut.result()
            results.append(row)
            print(json.dumps(row), flush=True)
            if row.get("stop_batch"):
                pool.shutdown(wait=False, cancel_futures=True)
                (work / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
                raise SystemExit(2)
    (work / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
