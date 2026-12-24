#!/usr/bin/env python3
"""Render one repo's setup manifest from the setup facts, the delivery file and the catalogue (docs/setup-interface.md).

Usage: prayog render-setup --facts FACTS.json --meta META_DIR --repo NAME

Run with the repo's own pin (its mounted prayog-skills): the manifest is that pin's. Prints the manifest as JSON on
stdout and each warning on stderr. Exit 0, 1 with a refusal naming the fix, 2 on a usage error. Stdlib only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from prayog import delivery, yamlread
from prayog import manifest as pm
from prayog.setup.facts import check_facts
from prayog.setup.programme import Programme
from prayog.setup.render import manifest


def render(facts_path: Path, meta: Path, repo: str) -> dict:
    lock = pm.contract()
    facts = check_facts(json.loads(facts_path.read_text(encoding="utf-8")), lock)
    found = {p: sorted((meta / ".prayog").glob(p)) for p in ("delivery-*.yaml", "service-catalog-*.yaml")}
    for pattern, files in found.items():
        if len(files) != 1:
            raise delivery.DeliveryError(f"{meta.name}/.prayog/{pattern}", f"{len(files)} files", "keep exactly one")
    d = delivery.Delivery(yamlread.load_file(found["delivery-*.yaml"][0]), lock, where=found["delivery-*.yaml"][0].name)
    cat_file = found["service-catalog-*.yaml"][0]
    catalog = delivery.check_catalog(yamlread.load_file(cat_file), where=cat_file.name, repos=set(facts["repos"]))
    return manifest(lock, Programme(facts, d, catalog, lock), repo)


def main(argv: list[str]) -> int:
    args = argv[1:]
    try:
        opts = {args[i]: args[i + 1] for i in range(0, len(args), 2)}
    except IndexError:
        opts = {}
    if sorted(opts) != ["--facts", "--meta", "--repo"]:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        out = render(Path(opts["--facts"]), Path(opts["--meta"]), opts["--repo"])
    except (delivery.DeliveryError, yamlread.MiniYamlError, OSError, ValueError) as exc:
        print(f"FAIL  {exc}", file=sys.stderr)
        return 1
    for w in out["warnings"]:
        print(f"WARN  {w}", file=sys.stderr)
    print(json.dumps(out, indent=1))
    return 0
