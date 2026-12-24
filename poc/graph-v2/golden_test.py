"""G1: the v2 engine walks rc.8's kind graphs exactly as rc.8 does. Reads the real rc.8 lock."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "scripts"))
import engine                    # noqa: E402
import prayog_manifest as pm     # noqa: E402

KINDS = ("initiative", "bug")


def main() -> int:
    graphs = pm.contract()["kind_graphs"]
    fails, checked = [], 0
    for kind in KINDS:
        gates = [n for n in pm.kind_path(kind) if n in pm.gates()]
        for g in gates:
            old, new = pm.walk_steps(kind, g), engine.gate_walk(graphs[kind], g)
            checked += 1
            mark = "ok  " if old == new else "DIFF"
            print(f"{mark} {kind:<11} {g:<10} rc.8 {old}  v2 {new}" if old != new else f"{mark} {kind:<11} {g:<10} {old}")
            if old != new:
                fails.append((kind, g))
    print(f"\nG1: {checked - len(fails)}/{checked} gate walks identical" + (f"; DIFF: {fails}" if fails else ""))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
