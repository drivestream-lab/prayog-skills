"""The lock declares what it is (contract, lock_schema, manifest_schema), and a rename or removal of anything a
reader may rely on needs a lock_schema bump (tools/gen_contract_lock.py against tools/lock-shape.json)."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_contract_lock as gen  # noqa: E402

LOCK = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))
PREV = json.loads((ROOT / "tools" / "lock-shape.json").read_text(encoding="utf-8"))


def test_the_lock_declares_what_it_is() -> None:
    assert LOCK["contract"] == "sdd-delivery/v3"
    assert isinstance(LOCK["lock_schema"], int) and isinstance(LOCK["manifest_schema"], int)
    assert gen.shape_problem(PREV, LOCK) == ""


def test_an_added_key_or_member_keeps_the_schema() -> None:
    lock = copy.deepcopy(LOCK)
    lock["board"]["new_field"] = "x"
    lock["board"]["states"].append("Parked")
    assert gen.shape_problem(PREV, lock) == ""


def test_a_removal_without_a_bump_is_refused() -> None:
    lock = copy.deepcopy(LOCK)
    del lock["board"]["marker"]
    assert "board.marker" in gen.shape_problem(PREV, lock) and "bump lock_schema" in gen.shape_problem(PREV, lock)


def test_a_rename_or_a_removed_member_without_a_bump_is_refused() -> None:
    lock = copy.deepcopy(LOCK)
    lock["bindings"]["github"]["branch_rules"] = lock["bindings"]["github"].pop("rulesets")
    assert "bindings.github.rulesets" in gen.shape_problem(PREV, lock)
    lock = copy.deepcopy(LOCK)
    state = lock["board"]["states"].pop()
    assert f"board.states[]={state}" in gen.shape_problem(PREV, lock)


def test_a_bump_allows_it_and_the_schema_never_goes_down() -> None:
    lock = copy.deepcopy(LOCK)
    del lock["board"]["marker"]
    lock["lock_schema"] += 1
    assert gen.shape_problem(PREV, lock) == ""
    lock["lock_schema"] = PREV["lock_schema"] - 1
    assert "below" in gen.shape_problem(PREV, lock)
