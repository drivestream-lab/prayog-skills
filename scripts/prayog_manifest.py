#!/usr/bin/env python3
"""Shared parsing and contract lookups for the prayog validators (stdlib only).

Every validator (outline_lint, prd_lint, readiness_lint, questions_lint,
prd_gate) uses this module; none parses on its own or copies a vocabulary.
Vocabularies, lanes, decision ownership and workflow outcomes come from
delivery-contract.lock.json (generated from delivery-contract.yaml and
workflow.yaml by scripts/gen_contract_lock.py).
"""
from __future__ import annotations

import fnmatch
import json
import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "delivery-contract.lock.json"

ID = re.compile(r"\b(CAP|REQ|J|CTR|OQ|A|D)-(\d{2})\b")
DEF_ROW = re.compile(r"^\|\s*((?:CAP|REQ|J|CTR|OQ|A|D)-\d{2})\s*\|", re.M)
EXTERNAL = re.compile(r"\bINIT-[A-Z0-9]+-\d{3}\s+((?:CAP|REQ|J|CTR|OQ|A|D)-\d{2})\b")
SHORT_EXTERNAL = re.compile(r"(?<![-\w])\d{3}\s+((?:CAP|REQ|J|CTR|OQ|A|D)-\d{2})\b")
INIT = re.compile(r"^INIT-[A-Z0-9]+-\d{3}$")
QID = re.compile(r"^Q\d+$")
ID_KINDS = {"CAP": "caps", "REQ": "reqs", "J": "journeys", "CTR": "contracts",
            "OQ": "open_questions", "A": "assumptions", "D": "decisions"}


# --- contract ---------------------------------------------------------------

@lru_cache(maxsize=1)
def contract() -> dict:
    return json.loads(LOCK.read_text(encoding="utf-8"))


def vocab(name: str) -> list[str]:
    return list(contract()["manifest"]["vocab"][name])


def lane_of(skill: str) -> str | None:
    return (contract()["skills"].get(skill) or {}).get("lane")


def outcome_target(skill: str, outcome: str) -> str | None:
    return ((contract()["skills"].get(skill) or {}).get("outcomes") or {}).get(outcome)


def decision_kind(kind: str) -> dict | None:
    return contract()["decision_kinds"].get(kind)


def source_stages() -> list[str]:
    return list(contract()["manifest"]["source_stages"])


def handoff_outcome(table: str, key: str) -> str | None:
    return (contract()["handoff"].get(table) or {}).get(key)


# --- next step (shown to the person after every run) -------------------------

GATE_DROP_AT = {"prd": "prd-gate", "spec": "spec-gate"}


def next_step(stage: str, outcome: str, iid: str, *, repo: str = "", others: list[str] | None = None,
              notes: list[str] | None = None, include: list[str] | None = None,
              questions: str = "") -> list[str]:
    """The NEXT block: what the person runs next, who, where — derived from the workflow.

    Walks from (stage, outcome) through PR actions and gates to the next skill,
    so the person sees every step until the next piece of authoring work.
    """
    c = contract()
    nodes, roles = c["nodes"], c["skill_roles"]
    here = f" ({repo})" if repo else ""
    out = [f"NEXT — {stage} {outcome} for {iid}{here}"]
    target = (nodes.get(stage, {}).get("outcomes") or {}).get(outcome)
    n, steps = 0, 0
    while target and steps < 6:
        steps += 1
        node = nodes.get(target, {})
        kind = node.get("type")
        if target == stage:
            out.append(f"{n + 1}. Answer the open blocking questions in {questions or 'questions.md'}, "
                       f"then re-run /{stage} {iid}")
            break
        if kind == "skill":
            role = roles.get(target, "")
            back_to_pm = node.get("lane") == "pm" and nodes.get(stage, {}).get("lane") != "pm"
            judge = any(l.get("judge") == target for l in c["lanes"].values())
            line = f"/{target}" + (" revise-live" if back_to_pm else "") + f" {iid}" + (f" — {role}" if role else "")
            line += " — in the meta repo" if back_to_pm else ""
            line += " — in a new chat, by someone who did not write what it judges" if judge else ""
            out.append(f"Then: {line}" if n else f"{n + 1}. {line}")
            if back_to_pm:
                out.append(f"   then re-run /ground-prd {iid} here")
            break
        if kind == "external-action":
            forge = node.get("forge") or {}
            files = ", ".join(include or []) or "this initiative's papers"
            n += 1
            out.append(f"{n}. /commit-workspace — commit {files} on a branch")
            n += 1
            labels = ", ".join(forge.get("apply_labels") or [])
            out.append(f"{n}. /open-draft-pr — opens the {target.replace('-pr-action', '')} pull request"
                       + (f" (label {labels})" if labels else ""))
        elif kind == "gate":
            drops = [a["path"].replace("{id}", iid) for a in c["artifacts"].values()
                     if a.get("drop-at") == GATE_DROP_AT.get(target)]
            n += 1
            out.append(f"{n}. /sign-gate {target} — the {node.get('decider')} signs on the pull request "
                       f"(merges {node.get('merge', '').replace('-', ' ')})"
                       + (f"; drops {', '.join(drops)}" if drops else ""))
        elif kind == "stop":
            out.append(f"{n + 1}. Stop — nothing further for {iid} here")
            break
        target = (node.get("outcomes") or {}).get("pass")
    if others:
        out.append("Other repos this PRD touches: " + "; ".join(others) + f" — run /ground-prd {iid} there")
    if notes:
        out.append("Notes for the builder: " + "; ".join(notes))
    return out


CONTEXT_ID = re.compile(r"\b(?:CAP|REQ|J|CTR|OQ|B|SD|AT|TC|G)-\d{2}\b|\bTASK-W\d+-\d{2}\b")
PATHLIKE = re.compile(r"[\w.-]+(?:/[\w.-]+)+")


def cites_context(text: str, repo: Path | None = None) -> bool:
    """True when text cites this initiative: a PRD / spec id, or a path that exists in the repo."""
    if CONTEXT_ID.search(text or ""):
        return True
    return bool(repo) and any((repo / m.group(0)).exists() for m in PATHLIKE.finditer(text or ""))


def find_repo(path: Path) -> Path | None:
    """The service repo holding a file: the nearest parent with .harness/profile.yaml."""
    for d in path.resolve().parents:
        if (d / ".harness" / "profile.yaml").is_file():
            return d
    return None


def uncontextual_questions(blocks: list[dict], repo: Path) -> list[str]:
    """Spec-lane questions whose scenario and example cite nothing of this initiative."""
    return [f"uncontextual-question: {q['id']} scenario and example cite no PRD or spec id and no repo path; "
            f"build them from this initiative" for q in blocks
            if not cites_context(q["fields"].get("scenario", "") + " " + q["fields"].get("example", ""), repo)]


def other_repos(prd_manifest: dict, repo: str) -> list[str]:
    """Repos the PRD's contracts name besides this one: `name (provider|consumer of CTR-nn, …)`."""
    me = repo.split("/")[-1]
    seen: dict[str, list[str]] = {}
    for c in (prd_manifest.get("ids") or {}).get("contracts") or []:
        if not isinstance(c, dict):
            continue
        for side in ("provider", "consumer"):
            name = str(c.get(side) or "")
            if name and name.split("/")[-1] != me:
                seen.setdefault(name, []).append(f"{side} of {c.get('id')}")
    return [f"{n} ({', '.join(v)})" for n, v in sorted(seen.items())]


def run_main(argv: list[str], lint, doc: str, after_pass=None) -> int:
    """Shared validator CLI: PASS / FAIL per file; on PASS of one file, the NEXT block."""
    import sys
    if len(argv) < 2:
        print(doc)
        return 2
    bad = 0
    for arg in argv[1:]:
        errs = lint(Path(arg))
        print(("FAIL  " if errs else "PASS  ") + arg)
        for e in errs:
            print(f"      {e}")
        bad += bool(errs)
    if not bad and after_pass and len(argv) == 2:
        print()
        print("\n".join(after_pass(Path(argv[1]))))
    sys.stdout.flush()
    return 1 if bad else 0


# --- service repos (spec lane) ----------------------------------------------

def layout(repo: Path) -> dict:
    """The repo's profile layout (source_roots, adr_dir, …) from the lock.

    The profile name is the `profile:` key launchpad writes at the top of
    .harness/profile.yaml; the layout itself comes from the lock, never from
    parsing YAML here.
    """
    prof = repo / ".harness" / "profile.yaml"
    name = None
    if prof.is_file():
        for line in prof.read_text(encoding="utf-8").splitlines():
            if line.startswith("profile:"):
                name = line.split(":", 1)[1].strip()
                break
    return dict(contract()["profiles"].get(name or "", {}))


def approved_prd(repo: Path, iid: str) -> Path | None:
    """The approved PRD snapshot /ground-prd wrote (`docs/grounding/{id}/prd.md`).

    Every spec-lane step reads the PRD from this snapshot, so all of them
    ground on the same version; its source is the grounding manifest's
    `prd_source`.
    """
    p = repo / "docs" / "grounding" / iid / "prd.md"
    return p if p.is_file() else None


def meta_clone_prd(repo: Path, iid: str) -> Path | None:
    """The PRD on a sibling meta clone (`../*-meta/docs/prd/{id}.md`), when one exists."""
    hits = sorted(repo.parent.glob(f"*-meta/docs/prd/{iid}.md"))
    return hits[0] if hits else None


def prd_ids(m: dict) -> dict[str, set[str]]:
    """CAP / REQ / J / CTR ids a PRD manifest declares, by kind."""
    out: dict[str, set[str]] = {}
    for kind, items in (m.get("ids") or {}).items():
        out[kind] = {x.get("id") if isinstance(x, dict) else x for x in items or []} - {None}
    return out


def json_doc(path: Path) -> tuple[dict | None, str]:
    """A JSON document (a manifest.yaml written in JSON form is valid YAML)."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return None, f"{path.name} is not a JSON document ({e})"
    return (data, "") if isinstance(data, dict) else (None, f"{path.name} is not a JSON object")


# --- text -------------------------------------------------------------------

def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    out = {}
    for line in text.split("\n---\n", 1)[0].splitlines()[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def body(text: str) -> str:
    return text.split("\n---\n", 1)[-1] if text.startswith("---") else text


def sections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    parts = re.split(r"^##\s+(.+?)\s*$", text, flags=re.M)
    for i in range(1, len(parts), 2):
        out[parts[i].strip().lower()] = parts[i + 1]
    return out


def manifest(text: str) -> tuple[dict | None, str]:
    """The json block under `## manifest`, or (None, why)."""
    m = re.search(r"```json\s*\n(.*?)\n```", sections(text).get("manifest", ""), re.S)
    if not m:
        return None, "no ```json block under ## manifest"
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        return None, f"invalid json ({e.msg} at line {e.lineno})"
    return (data, "") if isinstance(data, dict) else (None, "manifest is not a json object")


def blank(v) -> bool:
    return not isinstance(v, str) or not v.strip()


def table_ids(text: str) -> set[str]:
    return set(DEF_ROW.findall(text))


# --- questions log ----------------------------------------------------------

def question_blocks(text: str) -> list[dict]:
    """`## Q{n}` blocks → [{id, fields, options, body}]."""
    out = []
    for m in re.finditer(r"^##\s+(Q\d+)\b.*?$(.*?)(?=^##\s+Q\d+\b|\Z)", text, re.M | re.S):
        b = m.group(2)
        fields = {f.group(1).lower(): f.group(2).strip()
                  for f in re.finditer(r"^-[ \t]*([a-z_-]+):[ \t]*(.*)$", b, re.M)}
        options = {o.group(1): o.group(2) for o in
                   re.finditer(r"^[ \t]+-[ \t]*([A-E]):[ \t]*(.*)$", b, re.M)}
        out.append({"id": m.group(1), "fields": fields, "options": options, "body": b})
    return out


def applies_to(q: dict, default: int) -> set[int]:
    raw = q["fields"].get("applies-to")
    return {int(x) for x in re.findall(r"\d+", raw)} if raw else {default}


# --- paths ------------------------------------------------------------------

def initiative_of(path: Path) -> tuple[Path, str]:
    """(docs/prd root, initiative id) for a live PRD or a candidate file."""
    if INIT.match(path.parent.name):
        return path.parent.parent, path.parent.name
    return path.parent, path.stem


def read_scope(reads, patterns: list[str], own: str) -> list[str]:
    errs = []
    pats = [p.replace("{own}", own) for p in patterns]
    for r in reads if isinstance(reads, list) else []:
        if not isinstance(r, str) or not any(fnmatch.fnmatch(r, p) for p in pats):
            errs.append(f"borrowed-answer: read {r!r} is outside the read scope")
    return errs


# --- shared checks ----------------------------------------------------------

def check_stamp(fm: dict[str, str], skill: str) -> list[str]:
    """The artifact's stamp names this skill and its lane from the contract."""
    errs = []
    if fm.get("skill") != skill:
        errs.append(f"bad-stamp-lane: stamp skill {fm.get('skill')!r} is not {skill}")
    want = lane_of(skill)
    if fm.get("lane") != want:
        errs.append(f"bad-stamp-lane: stamp lane {fm.get('lane')!r}; {skill} is in lane {want!r}")
    return errs


def check_handoff(m: dict, skill: str, outcome: str | None = None) -> list[str]:
    """handoff.next is the workflow target of (stage, outcome)."""
    h = m.get("handoff")
    if not isinstance(h, dict):
        return ["bad-handoff: manifest has no handoff {stage, outcome, next}"]
    errs = []
    if h.get("stage") != skill:
        errs.append(f"bad-handoff: stage {h.get('stage')!r} is not {skill}")
    if outcome is not None and h.get("outcome") != outcome:
        errs.append(f"bad-handoff: outcome {h.get('outcome')!r}; the artifact says {outcome!r}")
    target = outcome_target(skill, h.get("outcome", ""))
    if target is None:
        errs.append(f"bad-handoff: {skill} has no outcome {h.get('outcome')!r} in the workflow")
    elif h.get("next") != target:
        errs.append(f"bad-handoff: next {h.get('next')!r}; the workflow sends {skill}/{h.get('outcome')} to {target!r}")
    return errs


def owner_decided(decision: dict | None) -> bool:
    """A decision the owner made: answered through a question, or the PM's promote.

    `grounding` is the PM's answer to a question a service's /ground-prd raised
    (it also names that service's `repo`).
    """
    if not isinstance(decision, dict):
        return False
    if decision.get("source_stage") == "promote":
        return True
    return decision.get("source_stage") in ("outline", "readiness", "grounding") and isinstance(decision.get("q"), str) \
        and bool(QID.match(decision["q"]))
