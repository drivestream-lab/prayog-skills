"""Deterministic WorkManifest contract validator tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import yaml

from scripts.workmanifest_contract import (
    extract_declared_coverage,
    extract_workmanifest_yaml,
    validate_workmanifest,
    _valid_repo_path,
)


ROOT = Path(__file__).parent.parent
FIXTURES = ROOT / "tests" / "fixtures" / "workmanifest"


def _codes(errors: list[dict[str, str]]) -> set[str]:
    return {e["code"] for e in errors}


class WorkManifestContractTest(unittest.TestCase):
    def test_valid_fixture_passes(self) -> None:
        text = (FIXTURES / "valid.yaml").read_text(encoding="utf-8")
        errors = validate_workmanifest(text)
        self.assertEqual(errors, [])

    def test_valid_fixture_keeps_v3_task_context(self) -> None:
        data = yaml.safe_load((FIXTURES / "valid.yaml").read_text(encoding="utf-8"))
        task = data["work"][0]["tasks"][0]
        self.assertEqual(task["title"], "health endpoint")
        self.assertEqual(task["kind"], "enhancement")
        self.assertEqual(
            set(task["context"]),
            {"prd-sections", "spec-sections", "adrs", "code-paths"},
        )
        self.assertEqual(validate_workmanifest(data), [])

    def test_valid_round_trip_mapping(self) -> None:
        data = yaml.safe_load((FIXTURES / "valid.yaml").read_text(encoding="utf-8"))
        self.assertIsInstance(data, dict)
        errors = validate_workmanifest(data)
        self.assertEqual(errors, [])
        self.assertEqual(data["apiVersion"], "prayog/v1")
        self.assertEqual(data["kind"], "WorkManifest")
        self.assertIn("depends_on", data["work"][0]["tasks"][1])
        self.assertIn("exit", data["work"][0]["tasks"][0])
        self.assertIn("verification", data["work"][0])

    def test_extract_from_plan_section(self) -> None:
        plan = (
            "# Plan\n\n"
            "## 9. WorkManifest seed\n\n"
            "```yaml\n"
            + (FIXTURES / "valid.yaml").read_text(encoding="utf-8")
            + "\n```\n\n"
            "## 10. Coding-readiness unlock\n\n"
            "note\n"
        )
        extracted = extract_workmanifest_yaml(plan)
        self.assertIsNotNone(extracted)
        errors = validate_workmanifest(plan)
        self.assertEqual(errors, [])

    def test_invalid_missing_dependency(self) -> None:
        text = (FIXTURES / "invalid_missing_dependency.yaml").read_text(encoding="utf-8")
        errors = validate_workmanifest(text)
        self.assertIn("depends_on_missing", _codes(errors))

    def test_invalid_cycle(self) -> None:
        text = (FIXTURES / "invalid_cycle.yaml").read_text(encoding="utf-8")
        errors = validate_workmanifest(text)
        self.assertIn("depends_on_cycle", _codes(errors))

    def test_invalid_path_action(self) -> None:
        text = (FIXTURES / "invalid_path_action.yaml").read_text(encoding="utf-8")
        codes = _codes(validate_workmanifest(text))
        self.assertIn("file_path", codes)
        self.assertIn("file_action", codes)

    def test_invalid_vague_exit(self) -> None:
        text = (FIXTURES / "invalid_vague_exit.yaml").read_text(encoding="utf-8")
        codes = _codes(validate_workmanifest(text))
        self.assertIn("exit_criteria_vague", codes)
        self.assertTrue(
            {"exit_proof_command", "exit_proof_expected", "exit_proof_evidence"} & codes
        )

    def test_invalid_missing_req(self) -> None:
        text = (FIXTURES / "invalid_missing_req.yaml").read_text(encoding="utf-8")
        self.assertIn("implements", _codes(validate_workmanifest(text)))

    def test_invalid_unit_as_live(self) -> None:
        text = (FIXTURES / "invalid_unit_as_live.yaml").read_text(encoding="utf-8")
        self.assertIn("unit_as_live", _codes(validate_workmanifest(text)))

    def test_invalid_missing_cleanup_stop(self) -> None:
        text = (FIXTURES / "invalid_missing_cleanup_stop.yaml").read_text(encoding="utf-8")
        codes = _codes(validate_workmanifest(text))
        self.assertIn("live_cleanup", codes)
        self.assertIn("live_stop_conditions", codes)

    def test_rejects_launchpad_identity(self) -> None:
        data = yaml.safe_load((FIXTURES / "valid.yaml").read_text(encoding="utf-8"))
        data["apiVersion"] = "launchpad/v1"
        errors = validate_workmanifest(data)
        self.assertIn("identity", _codes(errors))

    def test_rejects_mutable_status(self) -> None:
        data = yaml.safe_load((FIXTURES / "valid.yaml").read_text(encoding="utf-8"))
        data["work"][0]["status"] = "Backlog"
        errors = validate_workmanifest(data)
        self.assertIn("mutable_field", _codes(errors))

    def test_error_shape_is_structured(self) -> None:
        text = (FIXTURES / "invalid_cycle.yaml").read_text(encoding="utf-8")
        for err in validate_workmanifest(text):
            self.assertEqual(set(err), {"code", "message", "path"})
            self.assertTrue(err["code"])
            self.assertTrue(err["message"])

    def test_extract_declared_coverage_parses_marker(self) -> None:
        self.assertEqual(
            extract_declared_coverage("# prayog:covers: REQ-01, REQ-02\n"),
            ["REQ-01", "REQ-02"],
        )
        self.assertEqual(
            extract_declared_coverage("# prayog:covers: CAP-01, J-01, REQ-01\n"),
            ["CAP-01", "J-01", "REQ-01"],
        )

    def test_extract_declared_coverage_none_when_absent(self) -> None:
        self.assertIsNone(extract_declared_coverage("no marker here\n"))

    def test_live_coverage_skipped_without_base_path(self) -> None:
        # Same fixture that passes today — omitting base_path must never add
        # a coverage-check error, even though the referenced file isn't
        # actually opened.
        text = (FIXTURES / "valid.yaml").read_text(encoding="utf-8")
        self.assertEqual(validate_workmanifest(text), [])

    def test_live_coverage_matches_when_marker_present(self) -> None:
        text = (FIXTURES / "valid.yaml").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            script = base / "tests" / "verify" / "verify_health.py"
            script.parent.mkdir(parents=True)
            script.write_text("# prayog:covers: REQ-01\nprint('PASS')\n")
            errors = validate_workmanifest(text, base_path=base)
            self.assertEqual(errors, [])

    def test_live_coverage_mismatch_when_marker_disjoint(self) -> None:
        text = (FIXTURES / "valid.yaml").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            script = base / "tests" / "verify" / "verify_health.py"
            script.parent.mkdir(parents=True)
            script.write_text("# prayog:covers: REQ-99\nprint('PASS')\n")
            errors = validate_workmanifest(text, base_path=base)
            self.assertIn("live_coverage_mismatch", _codes(errors))

    def test_live_coverage_no_marker_is_not_an_error(self) -> None:
        text = (FIXTURES / "valid.yaml").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            script = base / "tests" / "verify" / "verify_health.py"
            script.parent.mkdir(parents=True)
            script.write_text("print('PASS')  # no marker — legacy artifact\n")
            errors = validate_workmanifest(text, base_path=base)
            self.assertNotIn("live_coverage_mismatch", _codes(errors))

    def test_valid_repo_path_accepts_bracket_literals(self) -> None:
        self.assertTrue(_valid_repo_path("src/api/health.py"))
        self.assertTrue(
            _valid_repo_path(
                "app/api/pravah/remote-operations/commands/[commandId]/route.ts"
            )
        )
        self.assertTrue(
            _valid_repo_path(
                "app/api/pravah/remote-operations/batches/[batchId]/route.ts"
            )
        )
        self.assertTrue(
            _valid_repo_path(
                "app/api/pravah/remote-operations/controls/[commandType]/route.ts"
            )
        )
        self.assertTrue(_valid_repo_path("src/app/[id]/route.ts"))
        self.assertTrue(_valid_repo_path("packages/web/app/api/[id]/route.ts"))
        self.assertTrue(_valid_repo_path("pages/api/[id].ts"))
        self.assertTrue(_valid_repo_path("app/blog/[slug].tsx"))

    def test_valid_repo_path_rejects_globs_and_unsafe(self) -> None:
        self.assertFalse(_valid_repo_path("src/*.ts"))
        self.assertFalse(_valid_repo_path("src/file?.ts"))
        self.assertFalse(_valid_repo_path("app/api/**/route.ts"))
        self.assertFalse(_valid_repo_path("/etc/passwd"))
        self.assertFalse(_valid_repo_path("~/x"))
        self.assertFalse(_valid_repo_path("../x"))
        self.assertFalse(_valid_repo_path("src/../etc/passwd"))

    def test_bracket_literals_in_full_manifest(self) -> None:
        data = yaml.safe_load((FIXTURES / "valid.yaml").read_text(encoding="utf-8"))
        data["work"][0]["tasks"][0]["files"] = [
            {
                "path": "app/api/pravah/remote-operations/commands/[commandId]/route.ts",
                "action": "create",
            },
            {
                "path": "app/api/pravah/remote-operations/batches/[batchId]/route.ts",
                "action": "create",
            },
            {
                "path": "app/api/pravah/remote-operations/controls/[commandType]/route.ts",
                "action": "modify",
            },
        ]
        self.assertEqual(validate_workmanifest(data), [])

    def test_glob_wildcard_in_manifest_is_file_path(self) -> None:
        data = yaml.safe_load((FIXTURES / "valid.yaml").read_text(encoding="utf-8"))
        data["work"][0]["tasks"][0]["files"] = [{"path": "src/*.ts", "action": "create"}]
        self.assertIn("file_path", _codes(validate_workmanifest(data)))

    def test_valid_with_journeys_and_cap_covers(self) -> None:
        text = (FIXTURES / "valid_with_journeys.yaml").read_text(encoding="utf-8")
        self.assertEqual(validate_workmanifest(text), [])

    def test_valid_with_human_observations(self) -> None:
        text = (FIXTURES / "valid_with_human_observations.yaml").read_text(encoding="utf-8")
        self.assertEqual(validate_workmanifest(text), [])

    def test_invalid_log_only_evidence(self) -> None:
        text = (FIXTURES / "invalid_log_only_evidence.yaml").read_text(encoding="utf-8")
        self.assertIn("live_log_only_evidence", _codes(validate_workmanifest(text)))

    def test_invalid_journey_shape_j1(self) -> None:
        text = (FIXTURES / "invalid_live_missing_journey_shape.yaml").read_text(
            encoding="utf-8"
        )
        self.assertIn("live_covers", _codes(validate_workmanifest(text)))

    def test_invalid_journey_one_digit(self) -> None:
        text = (FIXTURES / "invalid_live_journey_one_digit.yaml").read_text(
            encoding="utf-8"
        )
        self.assertIn("live_covers", _codes(validate_workmanifest(text)))

    def test_invalid_live_req_only_covers(self) -> None:
        text = (FIXTURES / "invalid_live_req_only_covers.yaml").read_text(encoding="utf-8")
        self.assertIn("live_covers_prove_rung", _codes(validate_workmanifest(text)))

    def test_invalid_live_missing_fixtures(self) -> None:
        text = (FIXTURES / "invalid_live_missing_fixtures.yaml").read_text(
            encoding="utf-8"
        )
        self.assertIn("live_fixtures", _codes(validate_workmanifest(text)))

    def test_cover_id_shape_rejects_short_and_long(self) -> None:
        from scripts.workmanifest_contract import _valid_cover_id

        self.assertTrue(_valid_cover_id("J-01"))
        self.assertTrue(_valid_cover_id("CAP-01"))
        self.assertFalse(_valid_cover_id("J-1"))
        self.assertFalse(_valid_cover_id("J-001"))
        self.assertFalse(_valid_cover_id("J1"))
        self.assertFalse(_valid_cover_id("CAP-1"))
        self.assertFalse(_valid_cover_id("CAP-001"))


if __name__ == "__main__":
    unittest.main()
