"""Validate a contract version: the promise a provider makes to its consumers.

Usage: prayog lint contract contracts/{id}-{contract}/v{version}/contract.md

Lives in the provider repo. The detail a consumer builds against: the operations or
messages and their fields, errors and examples, the spec (OpenAPI or AsyncAPI) they build against, and
whether this version breaks the previous one — computed, never just declared.

Manifest (```json under ## manifest):
  {item, contract, version, type: api | event | schema | library, provider, consumers: [...],
   fields: [{name: "<operation or message>.<field>", type, required: bool, example, constraint?,
             values?: [...], extensible?: bool}],                      # every field typed, with an example
   errors: [...], examples: [...],
   spec: "<path to the OpenAPI / AsyncAPI / schema file, relative to the repo>",  # api, event: required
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
  bad-spec               the spec does not read as OpenAPI (api) or AsyncAPI (event)
  mislabelled-breaking   `breaking` differs from what the previous version shows (oasdiff when installed,
                         else the fields): a field gone, its type changed, optional made required, or a
                         value added to a closed (non-extensible) set of values
  untyped-field          a field without a type and an example
  missing-section        a schema section is absent (skills/write-contract/references/contract-schema.md)
  bad-handoff            handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only (oasdiff is used when it is installed).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from prayog import manifest as pm

SKILL = "write-contract"
SECTIONS = ("summary", "operations", "fields", "errors", "examples", "compatibility", "callouts",
            "manifest")
TYPES = tuple(pm.vocab("contract_type"))
SPECCED = {"api": "OpenAPI", "event": "AsyncAPI"}   # the types whose promise is a spec file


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
    """What in `new` breaks a consumer of `old` (Zalando compatibility: only optional additions are safe)."""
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
    out += [f"{n} added as required" for n in sorted(set(b) - set(a)) if b[n].get("required")
            and str(new.get("type")) in ("api", "schema")]
    return out


def computed_breaking(repo: Path, path: Path, m: dict) -> tuple[bool | None, str]:
    """(breaking, how) from the previous version: oasdiff on the specs when both exist and it is installed,
    else whether a field of the previous version is gone. None when there is no previous version."""
    prev = previous(path, int(m.get("version") or 0), str(m.get("api") or ""))
    if not prev:
        return None, "first version"
    pm_ = pm.manifest(prev.read_text(encoding="utf-8"))[0] or {}
    a, b = pm_.get("spec"), m.get("spec")
    if a and b and shutil.which("oasdiff") and (repo / a).is_file() and (repo / b).is_file():
        r = subprocess.run(["oasdiff", "breaking", str(repo / a), str(repo / b), "--fail-on", "ERR"],
                           capture_output=True, text=True)
        return r.returncode != 0, "oasdiff"
    found = breaks(pm_, m)
    return bool(found), ("; ".join(found)) if found else "only optional additions since the previous version"


def spec_problems(repo: Path, m: dict) -> list[str]:
    """An api or event contract carries its machine-readable promise (#219): the OpenAPI or AsyncAPI file, in the
    repo, readable. How a consumer verifies against it — a mock, the provider's build, its own tool — is the
    team's verification strategy, never prayog's."""
    if m.get("type") not in SPECCED:
        return [f"missing-spec: {m['spec']} is not in the repo"] if m.get("spec") and not (repo / str(m["spec"])).is_file() else []
    spec = str(m.get("spec") or "")
    if not spec or not (repo / spec).is_file():
        return [f"missing-spec: an {m.get('type')} contract names its {SPECCED[m['type']]} file (spec), the promise "
                f"consumers build against" + (f" — {spec} is not in the repo" if spec else "")]
    from prayog import yamlread
    try:
        text = (repo / spec).read_text(encoding="utf-8")
        doc = json.loads(text) if spec.endswith(".json") else yamlread.load(text)
    except (OSError, ValueError) as e:
        return [f"bad-spec: {spec} does not read as {SPECCED[m['type']]} ({e})"]
    key = SPECCED[m["type"]].lower()
    if not isinstance(doc, dict) or key not in doc:
        return [f"bad-spec: {spec} is not an {SPECCED[m['type']]} document (no `{key}:` version key)"]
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
    for f in m.get("fields") or []:
        if not isinstance(f, dict) or not f.get("name") or not f.get("type") or "example" not in f:
            errs.append(f"untyped-field: every field is {{name, type, required, example}} — consumers build "
                        f"against types and examples: {f}")
    errs += pm.unowned_questions(repo / "docs" / "contracts" / str(m["item"]) / f"{m['contract']}-questions.md", "contract")
    secs = pm.sections(text)
    for s in SECTIONS:
        if s not in secs:
            errs.append(f"missing-section: ## {s}")
    computed, how = computed_breaking(repo, path, m)
    if computed is not None and computed != m["breaking"]:
        errs.append(f"mislabelled-breaking: declared breaking={str(m['breaking']).lower()}, but {how} — breaking "
                    f"is computed from the previous version, not chosen")
    errs += pm.code_access_problems(m)
    errs += pm.design_reads(m, str(m.get("item")), SKILL)
    errs += pm.check_handoff(m, SKILL, (m.get("handoff") or {}).get("outcome"))
    return errs
