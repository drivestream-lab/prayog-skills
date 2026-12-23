"""Validate a contract version: the promise a provider makes to its consumers.

Usage: prayog lint contract contracts/{id}-{contract}/v{version}/contract.md

Lives in the provider repo. The detail a consumer builds against: the operations or
messages and their fields, errors and examples, the machine-readable spec they build against, and
whether this version breaks the previous one — computed, never just declared.

Manifest (```json under ## manifest):
  {item, contract, version, type: api | event | schema | library, provider, consumers: [...],
   fields: [{name: "<operation or message>.<field>", type, required: bool, example, constraint?,
             values?: [...], extensible?: bool, in?: request | response}],  # every field typed, with an example
   errors: [...], examples: [...],
   spec: "<path to the machine-readable spec, in the format the team uses, relative to the repo>",  # api, event
   breaking: bool,
   handoff: {stage: write-contract, outcome: pass | needs-input, next}}

Findings:
  unowned-question       a question in the contract's log without a contract-lane kind or a lane persona as raiser
  borrowed-answer     a declared read outside the read scope (another item's papers, the harness, transcripts)
  no-code-access      no code-access source named (references/code-access.md; contract code_access.sources)
  bad-manifest           missing / invalid manifest or vocabulary
  bad-stamp-lane         the stamp does not name write-contract and its lane
  wrong-place            the file is not at contracts/{id}-{contract}/v{version}/contract.md (the CTR
                         written in full: it outlives its item)
  missing-spec           an api or event contract with no spec, or a spec not in the repo
  mislabelled-breaking   `breaking` differs from what the previous version's fields show: a field gone, its
                         type changed, optional made required, a value added to a closed (non-extensible) set,
                         or a required field added to what consumers send (an api field not `in: response`;
                         a schema field)
  untyped-field          a field without a type and an example
  missing-section        a schema section is absent (skills/write-contract/references/contract-schema.md)
  bad-handoff            handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm

SKILL = "write-contract"
SECTIONS = ("summary", "operations", "fields", "errors", "examples", "compatibility", "callouts",
            "manifest")
TYPES = tuple(pm.vocab("contract_type"))
SPECCED = ("api", "event")   # the types whose promise is a spec file, in the format the team uses


def previous(path: Path, version: int, api: str = "") -> Path | None:
    """The previous version of the same interface (`api`) in this repo — written by whichever item changed it
    last (contracts/<item>-<CTR>/v<n-1>/)."""
    if version <= 1:
        return None
    for p in sorted(path.parents[2].glob(f"*/v{version - 1}/contract.md")):
        if not api or str((pm.manifest(p.read_text(encoding="utf-8"))[0] or {}).get("api") or "") == api:
            return p
    return None


def field_map(m: dict) -> dict[str, dict]:
    """name → field."""
    return {str(f["name"]): f for f in m.get("fields") or [] if isinstance(f, dict) and f.get("name")}


def breaks(old: dict, new: dict) -> list[str]:
    """What in `new` breaks a consumer of `old`: only optional additions, and additions consumers only read, are
    safe."""
    a, b = field_map(old), field_map(new)
    out = [f"{n} gone" for n in sorted(set(a) - set(b))]
    for n in sorted(set(a) & set(b)):
        x, y = a[n], b[n]
        if x.get("type") and y.get("type") and x["type"] != y["type"]:
            out.append(f"{n} type {x['type']} → {y['type']}")
        if not x.get("required") and y.get("required"):
            out.append(f"{n} made required")
        added = set(map(str, y.get("values") or [])) - set(map(str, x.get("values") or []))
        if added and not y.get("extensible"):
            out.append(f"{n} gains {', '.join(sorted(added))} in a closed set (mark it extensible, or it breaks "
                       f"consumers that handle every value)")
    out += [f"{n} added as required" for n in sorted(set(b) - set(a)) if b[n].get("required") and (
        str(new.get("type")) == "schema" or (str(new.get("type")) == "api" and b[n].get("in") != "response"))]
    return out


def computed_breaking(path: Path, m: dict) -> tuple[bool | None, str]:
    """(breaking, how) from the previous version's fields — the same answer on every machine, whatever tools are
    installed. None when there is no previous version."""
    prev = previous(path, int(m.get("version") or 0), str(m.get("api") or ""))
    if not prev:
        return None, "first version"
    pm_ = pm.manifest(prev.read_text(encoding="utf-8"))[0] or {}
    found = breaks(pm_, m)
    return bool(found), ("; ".join(found)) if found else "only optional additions since the previous version"


def spec_problems(repo: Path, m: dict) -> list[str]:
    """An api or event contract carries its machine-readable promise (#219), in whatever format the team uses
    (OpenAPI, AsyncAPI, protobuf, a frame layout, ...); whether it agrees with the fields is the judge's I2. How a
    consumer verifies against it is the team's verification strategy, never prayog's."""
    spec = str(m.get("spec") or "")
    if spec and not (repo / spec).is_file():
        return [f"missing-spec: {spec} is not in the repo"]
    if not spec and m.get("type") in SPECCED:
        return [f"missing-spec: an {m.get('type')} contract names its machine-readable spec (spec), the promise "
                f"consumers build against, in the format the team uses"]
    return []


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    ok = (pm.id_regex("CTR").match(str(m.get("contract"))) and isinstance(m.get("version"), int)
          and m.get("item") and m.get("api")
          and m.get("type") in TYPES and m.get("provider") and isinstance(m.get("consumers"), list)
          and isinstance(m.get("fields"), list) and m.get("fields") and isinstance(m.get("breaking"), bool))
    if not ok:
        return errs + [f"bad-manifest: item, contract (CTR-n), api (the interface, a catalog providesApis name), "
                       f"version (int), type ({'|'.join(TYPES)}), provider, "
                       f"consumers, fields (non-empty) and breaking (bool) are required"]
    home = f"{m['item']}-{m['contract']}"
    if path.parent.name != f"v{m['version']}" or path.parents[1].name != home:
        errs.append(f"wrong-place: {m['item']} {m['contract']} v{m['version']} lives at "
                    f"contracts/{home}/v{m['version']}/contract.md")
    repo = path.resolve().parents[3]
    errs += spec_problems(repo, m)
    from prayog.rules.gates import contract as contract_gate
    design = contract_gate.design_solution(repo, str(m["item"]))[0]
    errs += pm.register_problems(m.get("assumptions"), "contract", "the contract")
    errs += pm.unclosed("contract", pm.handed_to("contract", pm.item_registers(str(m["item"]), "contract", design=design)),
                        m.get("assumptions"))
    for f in m.get("fields") or []:
        if not isinstance(f, dict) or not f.get("name") or not f.get("type") or "example" not in f:
            errs.append(f"untyped-field: every field is {{name, type, required, example}} — consumers build "
                        f"against types and examples: {f}")
        elif f.get("in") not in (None, "request", "response"):
            errs.append(f"bad-manifest: {f['name']} in: {f['in']!r} — a field is in the request (consumers send "
                        f"it) or the response (consumers read it)")
    errs += pm.unowned_questions(repo / "docs" / "contracts" / str(m["item"]) / f"{m['contract']}-questions.md", "contract")
    secs = pm.sections(text)
    for s in SECTIONS:
        if s not in secs:
            errs.append(f"missing-section: ## {s}")
    computed, how = computed_breaking(path, m)
    if computed is not None and computed != m["breaking"]:
        errs.append(f"mislabelled-breaking: declared breaking={str(m['breaking']).lower()}, but {how} — breaking "
                    f"is computed from the previous version, not chosen")
    errs += pm.code_access_problems(m)
    errs += pm.design_reads(m, str(m.get("item")), SKILL)
    errs += pm.check_handoff(m, SKILL, (m.get("handoff") or {}).get("outcome"))
    return errs
