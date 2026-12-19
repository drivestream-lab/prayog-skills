"""The delivery file and the service catalogue (prayog/delivery.py): the examples pass; every refusal names
its fix; a key this pin does not know is a warning."""
from __future__ import annotations

import copy
import io
import json
import shutil
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

import pytest

from prayog import delivery, yamlread
from prayog import manifest as pm
from prayog.commands import delivery as command

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "docs" / "examples"
LOCK = pm.contract()
DELIVERY = yamlread.load_file(EXAMPLES / ".prayog" / "delivery-example-org.yaml")
CATALOG = yamlread.load_file(EXAMPLES / ".prayog" / "service-catalog-example-org.yaml")


def load(**patch) -> delivery.Delivery:
    raw = copy.deepcopy(DELIVERY)
    for k, v in patch.items():
        if v is None:
            raw.pop(k, None)
        else:
            raw[k] = v
    return delivery.Delivery(raw, LOCK)


def refused(match: str, **patch) -> str:
    with pytest.raises(delivery.DeliveryError, match=match) as err:
        load(**patch)
    assert " — " in str(err.value)  # names the fix
    return str(err.value)


def test_the_examples_pass() -> None:
    for f in (EXAMPLES / ".prayog").glob("*.yaml"):  # the session's python3 may have no PyYAML
        assert yamlread._Reader(f.read_text(encoding="utf-8")).doc() == yamlread.load_file(f), f.name
    d = load()
    assert d.warnings == []
    assert d.deciders["release-decider"] == "pe-team" and d.repos["example-api"]["task_gate"] == "verified"
    assert d.stacks == {"python-backend": ["test-driven-development"]}
    assert set(delivery.check_catalog(CATALOG, repos={"example-meta", "example-api"})) == {"example-meta", "example-api"}
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(EXAMPLES / ".prayog", Path(tmp) / ".prayog")
        out = io.StringIO()
        with redirect_stdout(out):
            assert command.main(["prayog delivery", tmp]) == 0
        assert "PASS" in out.getvalue()


def test_every_governance_key_of_the_contract_is_checked() -> None:
    """A key the contract adds needs a checker here (by its listed values, its key or its shape)."""
    for key, spec in {**delivery.keys(LOCK, "programme"), **delivery.keys(LOCK, "repo")}.items():
        assert (isinstance(spec.get("values"), (list, str)) or key in delivery._BY_KEY
                or str(spec.get("shape")) in delivery._BY_SHAPE), key


def test_an_invalid_delivery_value_is_refused() -> None:
    refused("is invalid", repos={"example-api": {"task_gate": "paired"}})
    refused("not a kind", kind_flows={"epic": {"flow": "feature"}})
    refused("not a branch role", repos={"example-api": {"required_checks": {"staging": ["pytest"]}}})
    refused("agents never hold bypass", bypass=[{"type": "integration", "actor": "example-agent"}])
    refused("not a code", programme_code="ex")
    refused("no team for", deciders={"intent-decider": "pm-team"})
    refused("not a team slug", verifiers="QA Team")
    refused("must be \\{skills", stacks={"python-backend": ["tdd"]})
    refused("is not a Delivery file", kind="Governance")
    refused("not a contract type with a stub", stub_tools={"library": "serve {spec} --port {port}"})
    refused("serves \\{spec\\} on \\{port\\}", stub_tools={"api": "gen {spec} -o {out}"})


def test_a_code_the_formats_need_is_required_and_repo_codes_are_distinct() -> None:
    refused("programme_code.*required", programme_code=None)
    refused("used by more than one repo", repos={"a": {"code": "API"}, "b": {"code": "API"}})


def test_a_key_this_pin_does_not_know_is_a_warning() -> None:
    d = load(future_key=True, repos={"example-api": {"future_repo_key": 1}})
    assert any("future_key" in w and "ignored" in w for w in d.warnings)
    assert any("future_repo_key" in w for w in d.warnings)
    assert any("move it under repos" in w for w in load(task_gate="verified").warnings)


def test_a_catalogue_entry_with_setup_facts_or_for_an_unknown_repo_is_refused() -> None:
    for field in ("stack", "teams", "status"):
        raw = copy.deepcopy(CATALOG)
        raw["services"]["example-api"][field] = "x"
        with pytest.raises(delivery.DeliveryError, match="setup fact.*the setup file holds them"):
            delivery.check_catalog(raw)
    with pytest.raises(delivery.DeliveryError, match="not a repo of the programme"):
        delivery.check_catalog(CATALOG, repos={"example-meta"})
    raw = copy.deepcopy(CATALOG)
    raw["services"]["example-api"]["consumesApis"] = "payments-api"
    with pytest.raises(delivery.DeliveryError, match="list of names"):
        delivery.check_catalog(raw)


def test_the_command_refuses_a_catalogue_entry_for_a_repo_programme_json_does_not_list() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(EXAMPLES / ".prayog", Path(tmp) / ".prayog")
        out = io.StringIO()
        with redirect_stdout(out):
            assert command.main(["prayog delivery", tmp]) == 0  # before the setup: no programme.json to check against
        (Path(tmp) / ".prayog" / "programme.json").write_text(json.dumps({"repos": {"example-meta": {}}}))
        out = io.StringIO()
        with redirect_stdout(out):
            assert command.main(["prayog delivery", tmp]) == 1
        assert "is not a repo of the programme" in out.getvalue()
        listed = {name: {} for name in yamlread.load_file(next((Path(tmp) / ".prayog").glob("service-catalog-*.yaml")))["services"]}
        (Path(tmp) / ".prayog" / "programme.json").write_text(json.dumps({"repos": listed}))
        with redirect_stdout(io.StringIO()):
            assert command.main(["prayog delivery", tmp]) == 0


def test_the_command_refuses_a_missing_file() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / ".prayog").mkdir()
        out = io.StringIO()
        with redirect_stdout(out):
            assert command.main(["prayog delivery", tmp]) == 1
        assert "no delivery files" in out.getvalue()
