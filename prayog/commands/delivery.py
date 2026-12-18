#!/usr/bin/env python3
"""Check the programme's delivery file and service catalogue against this pin's contract.

Usage: prayog delivery [META_DIR]   (default: the current directory)

Reads META_DIR/.prayog/delivery-*.yaml and .prayog/service-catalog-*.yaml (prayog/delivery.py has the formats).
A key this pin does not know is a warning; a bad value is a refusal naming the fix. Once the setup has written
.prayog/programme.json, a catalogue entry for a repo it does not list is a refusal.
Exit 0 when both pass (warnings printed), 1 on a refusal, 2 on a usage error. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import delivery
from prayog import manifest as pm
from prayog import yamlread


def check(meta: Path) -> tuple[list[str], list[str]]:
    """(refusals, warnings) for the meta repo's delivery file and catalogue."""
    lock, base = pm.contract(), meta / ".prayog"
    problems: list[str] = []
    warnings: list[str] = []
    for pattern, what in (("delivery-*.yaml", "delivery file"), ("service-catalog-*.yaml", "service catalogue")):
        found = sorted(base.glob(pattern))
        if len(found) != 1:
            problems.append(f".prayog/{pattern}: {'no' if not found else len(found)} {what}s — keep exactly one")
            continue
        try:
            raw = yamlread.load_file(found[0])
            if pattern.startswith("delivery"):
                warnings += delivery.Delivery(raw, lock, where=found[0].name).warnings
            else:
                known = pm.programme(meta).get("repos")
                delivery.check_catalog(raw, where=found[0].name, repos=set(known) if known else None)
        except (delivery.DeliveryError, yamlread.MiniYamlError) as exc:
            problems.append(str(exc))
    return problems, warnings


def main(argv: list[str]) -> int:
    args = argv[1:]
    if len(args) > 1 or (args and args[0].startswith("-")):
        print(__doc__.strip())
        return 2
    problems, warnings = check(Path(args[0] if args else ".").resolve())
    for w in warnings:
        print(f"WARN  {w}")
    for p in problems:
        print(f"FAIL  {p}")
    if not problems:
        print("PASS  the delivery file and the service catalogue")
    return 1 if problems else 0
