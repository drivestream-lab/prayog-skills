"""Graph v2 (#203): the DAG walk equals rc.8's flattened walk on every rc.8 kind (golden), and forks work."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import graph                      # noqa: E402
import prayog_manifest as pm      # noqa: E402


def legacy_walk(path: list[str], gate: str, gates: set[str]) -> list[str]:
    """rc.8's walk_steps on a flattened line, kept here as the golden reference."""
    before = path[:path.index(gate)]
    last = max((i for i, n in enumerate(before) if n in gates), default=-1)
    return [n for n in before[last + 1:] if n not in gates]


def legacy_flat(blocks):
    out = []
    for b in blocks or []:
        if isinstance(b, dict):
            out.append(b)
            out += legacy_flat(b.get("body"))
    return out


class GoldenRc8(unittest.TestCase):
    def test_every_kind_and_gate_walks_as_rc8(self):
        gates = set(pm.gates())
        for kind, g in pm.contract()["kind_graphs"].items():
            if any(b.get("block") == "fork" for b in graph.flat(g)):
                continue
            path = [b.get("skill") or b.get("id") for b in legacy_flat(g) if b.get("block") in graph.NODE_BLOCKS]
            for gate in [n for n in path if n in gates]:
                with self.subTest(kind=kind, gate=gate):
                    self.assertEqual(graph.gate_walk(g, gate), legacy_walk(path, gate, gates))
                    self.assertEqual(set(graph.ancestors(g, gate)), set(path[:path.index(gate)]))


class Fork(unittest.TestCase):
    G = [{"block": "step", "skill": "write-prd"}, {"block": "gate", "id": "prd"},
         {"block": "fork", "id": "design", "join": "all", "branches": [
             {"lane": "ux", "body": [{"block": "step", "skill": "design-ux"}, {"block": "gate", "id": "ux"}]},
             {"lane": "solution", "body": [{"block": "review", "skill": "map-impact"},
                                           {"block": "step", "skill": "write-solution"},
                                           {"block": "gate", "id": "solution"}]}]},
         {"block": "parallel", "id": "per-repo", "of": "repo", "body": [
             {"block": "step", "skill": "write-spec"}, {"block": "gate", "id": "spec"}]}]

    def test_branch_walk_stays_on_its_branch(self):
        self.assertEqual(graph.gate_walk(self.G, "solution"), ["map-impact", "write-solution"])
        self.assertEqual(graph.gate_walk(self.G, "ux"), ["design-ux"])

    def test_join_after_fork_has_both_gates_upstream(self):
        self.assertEqual(graph.gate_walk(self.G, "spec"), ["write-spec"])
        anc = set(graph.ancestors(self.G, "write-spec"))
        self.assertTrue({"ux", "solution", "prd", "design-ux", "map-impact"} <= anc)

    def test_flat_includes_branches(self):
        names = [graph.node_name(b) for b in graph.flat(self.G) if b.get("block") in graph.NODE_BLOCKS]
        self.assertIn("design-ux", names)
        self.assertIn("map-impact", names)


if __name__ == "__main__":
    unittest.main()
