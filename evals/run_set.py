"""Run a set of planted cases. Writes one JSON line per run under the work folder.

    python3 evals/run_set.py <work-dir> <model> review|shape|held
"""
from __future__ import annotations

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import run as runner  # noqa: E402
from probe import command_v  # noqa: E402

REVIEW = (
    [HERE / "brief" / "cases" / f"{name}.toml" for name in (
        "brief-appetite-too-small", "brief-measure-unreadable", "brief-no-evidence",
        "brief-no-how-often", "brief-no-target", "brief-no-why-now",
        "brief-states-solution", "brief-clean",
    )]
    + [HERE / "prd" / "cases" / f"{name}.toml" for name in (
        "prd-asks-known-answer", "prd-brief-risk-dropped", "prd-measure-changed",
        "prd-missing-party", "prd-scope-exceeded", "prd-states-solution",
        "prd-unconfirmed-as-fact", "prd-untestable-example", "prd-missing-party-three",
        "prd-answered-question", "prd-unnamed-scope-edge", "prd-named-scope-edge", "prd-clean",
    )]
    + [HERE / "context" / "cases" / f"{name}.toml" for name in (
        "context-opinion-as-fact", "context-facts-contradict", "context-clean",
    )]
)
SHAPE = sorted((HERE / "shape" / "cases").glob("*.toml")) + sorted(
    (HERE / "visit" / "cases").glob("*.toml")
)
HELD = [
    HERE / "held" / "brief" / "cases" / "brief-held-clean.toml",
    HERE / "held" / "brief" / "cases" / "brief-held-no-evidence.toml",
    HERE / "held" / "brief" / "cases" / "brief-held-solution.toml",
    HERE / "held" / "prd" / "cases" / "prd-held-missing-party.toml",
    HERE / "held" / "prd" / "cases" / "prd-held-solution.toml",
    HERE / "held" / "prd-clean" / "cases" / "prd-held-clean.toml",
]


def write_results(work: Path, probe: str, runs: list) -> None:
    (work / "results.json").write_text(
        json.dumps({"probe": probe, "runs": runs}, indent=2) + "\n", encoding="utf-8",
    )


def one(case: Path, skill: str, model: str, out: Path) -> dict:
    proc = subprocess.run(
        [sys.executable, str(HERE / "run_case.py"), str(case), skill, model, str(out)],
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
    work = Path(sys.argv[1]).resolve()
    model = sys.argv[2]
    kind = sys.argv[3]
    work.mkdir(parents=True, exist_ok=True)
    jobs = []
    if kind == "review":
        cases, skill, runs_n = REVIEW, "review-paper", 5
        probe_case = REVIEW[0]
    elif kind == "shape":
        cases, skill, runs_n = SHAPE, "shape-item", 5
        probe_case = SHAPE[0]
    elif kind == "held":
        cases, skill, runs_n = HELD, "review-paper", 1
        probe_case = HELD[0]
    else:
        raise SystemExit(__doc__)
    probe_dir = work / "_probe"
    runner.prepare(probe_case, probe_dir, skill)
    found = command_v(probe_dir, model, work / "probe.log")
    if found:
        write_results(work, found, [])
        raise SystemExit(f"prayog is on the agent's PATH: {found}")
    for case in cases:
        for n in range(1, runs_n + 1):
            jobs.append((case, skill, work / f"{case.stem}-{n}"))
    results = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(one, case, skill, model, out) for case, skill, out in jobs]
        stop = False
        for fut in as_completed(futs):
            row = fut.result()
            results.append(row)
            print(json.dumps(row), flush=True)
            if row.get("stop_batch"):
                stop = True
                break
        if stop:
            pool.shutdown(wait=True, cancel_futures=True)
            results = []
            for other in futs:
                if other.cancelled():
                    continue
                row = other.result()
                results.append(row)
            write_results(work, found, results)
            raise SystemExit(2)
    write_results(work, found, results)


if __name__ == "__main__":
    main()
