"""Programme YAML is read the same with or without PyYAML; never an empty file read as nothing (fail open)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import miniyaml  # noqa: E402

CATALOG = """\
apiVersion: launchpad/v1   # a comment
org: acme
services:
  acme-meta:    {stack: meta-pm, type: meta}
  acme-api:     {stack: python-backend, owner: api-team, providesApis: [orders-api, "order-events"]}
  acme-web:
    stack: nextjs-frontend
    consumesApis:
      - orders-api
item_ids: {initiative: 'INIT-{prog}-{nnn}',
  '*': '{KIND}-{prog}-{nnn}'}
claims:
  - {contract: CTR-01, version: 1, item: INIT-A-001, breaking: false}
  - contract: CTR-02
    version: 2
    breaking: true
empty:
flag: true
"""


class MiniYaml(unittest.TestCase):
    def test_the_subset_reads_like_pyyaml(self):
        got = miniyaml._Reader(CATALOG).doc()
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed to compare")
        self.assertEqual(got, yaml.safe_load(CATALOG))

    def test_an_apostrophe_inside_a_plain_scalar_is_a_character(self):
        """rc.9: `a ride's` in a one-line catalogue entry opened a quote and the next-steps script crashed."""
        text = ("services:\n"
                "  rides: {owner: rides-team, description: Rides API; a ride's lifecycle, apis: [r, s]}  # c\n"
                "  quoted: {q: 'it''s, one', n: \"x, y\", tag: d#e}\n"
                "  common: {description: Shared types (RideStatus, DriverStatus), apis: [t]}\n")
        self.assertEqual(miniyaml._Reader(text).doc(), {"services": {
            "rides": {"owner": "rides-team", "description": "Rides API; a ride's lifecycle", "apis": ["r", "s"]},
            "quoted": {"q": "it's, one", "n": "x, y", "tag": "d#e"},
            # YAML reads an unquoted comma in a flow map as the next entry: a key with no value
            "common": {"description": "Shared types (RideStatus", "DriverStatus)": None, "apis": ["t"]}}})
        try:
            import yaml
        except ImportError:
            return
        self.assertEqual(miniyaml._Reader(text).doc(), yaml.safe_load(text))

    def test_what_it_cannot_read_is_an_error_not_empty(self):
        with self.assertRaises(miniyaml.MiniYamlError):
            miniyaml._Reader("a: |\n  text\n").doc()
        with self.assertRaises(miniyaml.MiniYamlError):
            miniyaml._Reader("a: {b: 1\n").doc()

    def test_without_pyyaml_the_reader_is_used(self):
        saved = sys.modules.get("yaml")
        sys.modules["yaml"] = None  # import yaml → ImportError
        try:
            self.assertEqual(miniyaml.load("claims:\n  - {contract: CTR-01, version: 1}\n"),
                             {"claims": [{"contract": "CTR-01", "version": 1}]})
        finally:
            if saved is not None:
                sys.modules["yaml"] = saved
            else:
                del sys.modules["yaml"]


if __name__ == "__main__":
    unittest.main()
