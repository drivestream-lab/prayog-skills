"""The kind graph as a DAG: a gate's walk, forks and joins, and the grammar the contract's graphs are checked by."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import graph                      # noqa: E402
import prayog_manifest as pm      # noqa: E402


class GateWalk(unittest.TestCase):
    """A gate's walk is exactly the steps upstream of it that no earlier gate on the way already signs."""

    def test_every_kind_and_gate(self):
        gates = set(pm.gates())
        for kind, g in pm.contract()["kind_graphs"].items():
            names = [graph.node_name(b) for b in graph.flat(g) if b.get("block") in graph.NODE_BLOCKS]
            for gate in [n for n in names if n in gates]:
                with self.subTest(kind=kind, gate=gate):
                    up = set(graph.ancestors(g, gate))
                    covered = {s for e in up & gates for s in graph.ancestors(g, e)}
                    want = {s for s in up - gates if s not in covered}
                    walk = graph.gate_walk(g, gate)
                    self.assertEqual(set(walk), want)
                    self.assertEqual(len(walk), len(set(walk)))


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



class Grammar(unittest.TestCase):
    BLOCKS = ["step", "review", "gate", "parallel", "loop", "fork", "stop"]
    CONDS = {"lanes.ux.enabled": "", "catalog.services_gt_1": ""}
    SRCS = {"impact.in": {}, "solution.contracts": {}}

    def errs(self, g):
        return graph.validate(g, self.BLOCKS, self.CONDS, self.SRCS)

    def test_fork_example_is_valid(self):
        g = Fork.G[:3] + [{"block": "parallel", "id": "per-repo", "of": "repo", "from": "impact.in",
                           "join": "incremental", "body": [{"block": "gate", "id": "spec"}]},
                          {"block": "step", "skill": "plan-build", "covers": "per-repo"}]
        g[2] = dict(g[2], branches=[dict(b, when="lanes.ux.enabled") if b["lane"] == "ux" else b
                                    for b in g[2]["branches"]])
        self.assertEqual(self.errs(g), [])

    def test_refusals(self):
        bad = [{"block": "fork", "id": "f", "branches": [{"lane": "a", "when": "nope", "body": []}]},
               {"block": "parallel", "id": "p", "from": "nowhere", "join": "each", "body": []},
               {"block": "step", "skill": "s", "needs": {"each": "missing", "match": ["x"]}, "covers": "missing"},
               {"block": "teleport"}]
        e = " | ".join(self.errs(bad))
        for frag in ("not a declared condition", "at least two branches", "not a declared source",
                     "join is all or incremental", "needs names a parallel", "covers 'missing'", "unknown block"):
            self.assertIn(frag, e)


if __name__ == "__main__":
    unittest.main()
