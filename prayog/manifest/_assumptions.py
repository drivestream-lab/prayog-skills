"""The assumption register every lane's paper keeps (references/assumptions.md): one entry shape, one close rule,
and the ledger across the item's signed papers — what each lane was handed and whether it closed it."""
from __future__ import annotations

import json
import re
from pathlib import Path

from prayog import manifest as pm

__all__ = ['register_problems', 'handed_to', 'unclosed', 'open_entries', 'lane_after', 'item_registers',
           'item_contracts', 'unregistered', 'spike_problems', 'open_at_gate', 'open_spikes', 'targets',
           'TARGET_KINDS', 'log_item', 'path_slots', 'lane_ids', 'targeted']

CLOSED = ("confirmed", "refuted", "overridden", "accepted-risk")


def lane_after(lane: str, later: str) -> bool:
    """`later` comes after `lane` in the contract's carry_lane order (readiness comes before every lane)."""
    order = ["readiness", *pm.vocab("carry_lane")]
    return later in order and (lane not in order or order.index(later) > order.index(lane))


def register_problems(entries, lane: str, where: str) -> list[str]:
    """The register's entries, each in the shared shape, closed the way its kind allows (`bad-register`,
    `carried-not-code`, `carried-backwards`, `unsettled-fact-accepted`, `unchecked-close`)."""
    if entries is None:
        return []
    if not isinstance(entries, list):
        return [f"bad-register: {where} assumptions is a list of entries (references/assumptions.md)"]
    errs: list[str] = []
    for a in entries:
        if not isinstance(a, dict) or not pm.id_ok("ASM", a.get("id")) or pm.blank(a.get("assumption")):
            errs.append(f"bad-register: {where} entry {a!r} is {{id: ASM-nn, assumption, kind, evidence, confirm_by: "
                        f"{{who, stage}}, status, status_note, if_false?, shown_false_by?}}")
            continue
        aid, status, kind = a["id"], a.get("status"), a.get("kind")
        cb = a.get("confirm_by") if isinstance(a.get("confirm_by"), dict) else {}
        for value, vocab in ((kind, "assumption_kind"), (status, "assumption_status"),
                             (a.get("evidence"), "assumption_evidence"), (cb.get("stage"), "confirm_stage")):
            if value not in pm.vocab(vocab):
                errs.append(f"bad-register: {where} {aid} {vocab} {value!r} is not one of "
                            f"{', '.join(pm.vocab(vocab))}")
        if status != "open" and pm.blank(a.get("status_note")):
            errs.append(f"bad-register: {where} {aid} is {status} without status_note (who closed it, and how)")
        if status in ("confirmed", "refuted") and a.get("evidence") not in ("observed", "declared"):
            errs.append(f"unchecked-close: {where} {aid} is {status} but its evidence is {a.get('evidence')!r} — a "
                        f"checked close names who checked it and the source; a decision without a check is "
                        f"overridden")
        if status == "carried":
            if kind != "code":
                errs.append(f"carried-not-code: {where} {aid} is a {kind} handed on — only a code fact goes to a "
                            f"later lane; a fact is checked in this lane, a bet accepted with its signal")
            if not lane_after(lane, str(cb.get("stage"))) or cb.get("stage") not in pm.vocab("carry_lane") \
                    or pm.blank(cb.get("who")) or pm.blank(a.get("if_false")):
                errs.append(f"carried-backwards: {where} {aid} is handed to {cb.get('stage')!r} — hand a code fact "
                            f"to a later lane of carry_lane than {lane}, with who checks it there and if_false")
        if status == "accepted-risk" and kind != "bet":
            errs.append(f"unsettled-fact-accepted: {where} {aid} is a {kind} accepted as a risk — only a bet is")
    return errs


def handed_to(lane: str, papers: list[tuple[str, dict]]) -> list[tuple[str, dict]]:
    """(paper, entry) for every assumption an upstream paper's register hands to this lane."""
    return [(name, a) for name, m in papers for a in (m or {}).get("assumptions") or []
            if isinstance(a, dict) and a.get("status") == "carried"
            and (a.get("confirm_by") or {}).get("stage") == lane]


def unclosed(lane: str, handed: list[tuple[str, dict]], own) -> list[str]:
    """`assumption-unclosed`: an assumption handed to this lane that its register does not close (or hand on to a
    later lane). Naming it is not closing it."""
    mine = {a.get("id"): a for a in own or [] if isinstance(a, dict)}
    out = []
    for name, a in handed:
        got = mine.get(a.get("id"))
        stage = ((got or {}).get("confirm_by") or {}).get("stage")
        if got is None or got.get("status") == "open" or \
                (got.get("status") == "carried" and not lane_after(lane, str(stage))):
            out.append(f"assumption-unclosed: {a.get('id')} was handed to {lane} by {name} — close it in this "
                       f"paper's assumptions register (confirmed / refuted with who checked it and the source, or "
                       f"overridden by its owner), or hand it on to a later lane (references/assumptions.md)")
    return out


def unregistered(lane: str, handed: list[tuple[str, dict]], own) -> list[str]:
    """`assumption-unregistered`: an assumption handed to this lane that its register does not hold. A lane whose
    gate is its last clearing point (the spec lane: /resolve-spec) registers each here and closes it there; its
    gate refuses one still open (`assumption-open-at-gate`)."""
    mine = {a.get("id") for a in own or [] if isinstance(a, dict)}
    return [f"assumption-unregistered: {a.get('id')} was handed to {lane} by {name} — enter it in this paper's "
            f"assumptions register (references/assumptions.md); naming it elsewhere is not registering it"
            for name, a in handed if a.get("id") not in mine]


def item_registers(item: str, at: str, *, meta: Path | None = None, design: Path | None = None,
                   contracts: list[Path] = (), specs: list[Path] = ()) -> list[tuple[str, dict]]:
    """(paper, manifest) of the item's signed papers that keep a register: the PRD on meta, the impact map and
    solution on the design repo, each contract file given, each repo's work-manifest (the spec lane's register).
    `at` is the reader's gate: a paper that gate signs is the lane's own, read where it is; every other is read as
    signed, on its repo's integration branch (pm.signed_text)."""
    def read(repo: Path | None, rel: str, gate: str) -> str | None:
        if repo is None:
            return None
        if gate == at:
            f = repo / rel
            return f.read_text(encoding="utf-8") if f.is_file() else None
        return pm.signed_text(repo, rel)
    out: list[tuple[str, dict]] = []
    for label, repo, rel, gate in (("the PRD", meta, f"docs/prd/{item}.md", "prd"),
                                   ("the impact map", design, f"docs/impact/{item}.md", "solution"),
                                   ("the solution", design, f"docs/solution/{item}.md", "solution")):
        text = read(repo, rel, gate)
        if text is not None:
            out.append((label, pm.manifest(text)[0] or {}))
    for f in contracts:
        text = read(f.parents[3], f.relative_to(f.parents[3]).as_posix(), "contract")
        if text is not None:
            out.append((f"{f.parents[2].name}'s {f.parent.parent.name.removeprefix(item + '-')} {f.parent.name}",
                        pm.manifest(text)[0] or {}))
    for repo in specs:
        text = read(repo, f"docs/spec/{item}/manifest.yaml", "spec")
        try:
            doc = json.loads(text) if text is not None else None
        except json.JSONDecodeError:
            doc = None
        if isinstance(doc, dict):
            out.append((f"{repo.name}'s work-manifest", doc))
    return out


def spike_problems(m: dict) -> list[str]:
    """A spike names the register entries it closes (`closes: [ASM-nn]`), each in this paper's register."""
    mine = {a.get("id") for a in m.get("assumptions") or [] if isinstance(a, dict)}
    errs = []
    for s in m.get("spikes") or []:
        if not isinstance(s, dict):
            continue
        closes = s.get("closes")
        if not isinstance(closes, list) or not closes:
            errs.append(f"unlinked-spike: {s.get('id')} names the assumptions it closes (closes: [ASM-nn]) — a spike "
                        f"learns what an entry of the register needs")
        else:
            errs += [f"unlinked-spike: {s.get('id')} closes {c}, which is not in this paper's assumptions register"
                     for c in closes if c not in mine]
    return errs


def open_entries(papers: list[tuple[str, dict]]) -> list[tuple[str, str]]:
    """(paper, id) of every assumption still open across the given papers' registers."""
    return [(name, str(a.get("id"))) for name, m in papers for a in (m or {}).get("assumptions") or []
            if isinstance(a, dict) and a.get("status") == "open"]


def item_contracts(design: Path | None, item: str) -> list[Path]:
    """The contract files the item's signed solution names that are signed on their provider's integration branch
    (contracts/{item}-{CTR}/v{n}/contract.md in the provider's clone beside the design repo)."""
    text = pm.signed_text(design, f"docs/solution/{item}.md")
    if text is None:
        return []
    out = []
    for c in (pm.manifest(text)[0] or {}).get("contracts") or []:
        if isinstance(c, dict):
            prov = design.parent / str(c.get("provider")).split("/")[-1]
            rel = f"contracts/{item}-{c.get('id')}/v{c.get('version')}/contract.md"
            if prov.is_dir() and pm.signed_text(prov, rel) is not None:
                out.append(prov / rel)
    return out


def settled(papers: list[tuple[str, dict]], lane: str) -> set[str]:
    """Ids closed in some register, or handed on to a lane after `lane`: nothing left for this gate."""
    out = set()
    for _, m in papers:
        for a in (m or {}).get("assumptions") or []:
            if not isinstance(a, dict):
                continue
            stage = str((a.get("confirm_by") or {}).get("stage"))
            if a.get("status") in CLOSED or (a.get("status") == "carried" and lane_after(lane, stage)):
                out.add(str(a.get("id")))
    return out


def open_at_gate(lane: str, papers: list[tuple[str, dict]]) -> list[str]:
    """`assumption-open-at-gate`: an entry of the given registers (this lane's papers and the ones before it)
    still open, or handed to this lane or an earlier one and closed nowhere."""
    done = settled(papers, lane)
    out = [f"assumption-open-at-gate: {aid} is open in {name} — close it (confirmed / refuted with who checked it "
           f"and the source, or overridden by its owner) or hand a code fact to a later lane "
           f"(references/assumptions.md)" for name, aid in open_entries(papers)]
    seen = set()
    for name, m in papers:
        for a in (m or {}).get("assumptions") or []:
            aid = str((a or {}).get("id")) if isinstance(a, dict) else ""
            stage = str((a.get("confirm_by") or {}).get("stage")) if aid else ""
            if aid and a.get("status") == "carried" and not lane_after(lane, stage) and aid not in done \
                    and aid not in seen:
                seen.add(aid)
                out.append(f"assumption-open-at-gate: {aid} was handed to {stage} by {name} and no register closes "
                           f"it — the {stage} lane closes it in its own register (references/assumptions.md)")
    return out


def open_spikes(lane: str, solution: dict, papers: list[tuple[str, dict]]) -> list[str]:
    """`open-spike`: a spike of the solution not closed while an entry it closes is neither closed nor handed on to
    a lane after this one (a spike that names none is open until it closes)."""
    done = settled(papers, lane)
    out = []
    for s in solution.get("spikes") or []:
        if not isinstance(s, dict) or s.get("status") == "closed":
            continue
        left = [str(c) for c in s.get("closes") or [] if str(c) not in done]
        if left or not s.get("closes"):
            out.append(f"open-spike: {s.get('id')} ({s.get('question')}) is open"
                       f"{' and ' + ', '.join(left) + ' it closes is still open' if left else ''} — close the "
                       f"spike, or close or hand on each entry it closes (references/assumptions.md)")
    return out


# what a question may clear (references/question-message.md § Targets): an assumption (any lane's register entry),
# an open question, a decision, or a rubric row
TARGET_KINDS = ("ASM", "OPQ", "PDC", "SLD", "SDC")


def targets(fields: dict) -> list[str]:
    """A question's meta `targets:` — the ids it clears, comma separated."""
    return [t for t in re.split(r"[\s,]+", str(fields.get("targets") or "")) if t]


def targeted(blocks: list[dict], kind: str | None = None) -> set[str]:
    """Every id the given question blocks target (of one kind prefix when given)."""
    return {t for b in blocks for t in targets(b["fields"]) if kind is None or t.startswith(kind + "-")}


def path_slots(path: Path) -> dict[str, str]:
    """The placeholders ({id}, {contract}, …) of the contract artifact path a file matches; {} for none."""
    art = pm.artifact_at(path)
    if not art:
        return {}
    tpl = str(pm.contract()["artifacts"][art]["path"]).rstrip("/")
    seen: set[str] = set()

    def slot(x: str) -> str:
        if x in seen:
            return f"(?P={x})"
        seen.add(x)
        return f"(?P<{x}>[^/]+)"
    pat = "".join(slot(x) if i % 2 else re.escape(x) for i, x in enumerate(pm.PLACEHOLDER.split(tpl)))
    parts = path.resolve().parts
    for i in range(len(parts)):
        m = re.fullmatch(pat, "/".join(parts[i:]))
        if m:
            return m.groupdict()
    return {}


def log_item(path: Path) -> str | None:
    """The item id a lane's log or packet belongs to: the {id} of the contract artifact path it matches."""
    return path_slots(path).get("id")


def _ids_in(obj, out: set[str], register: set[str], in_register: bool = False) -> None:
    if isinstance(obj, dict):
        if isinstance(obj.get("id"), str):
            out.add(obj["id"])
            if in_register:
                register.add(obj["id"])
        for k, v in obj.items():
            _ids_in(v, out, register, k == "assumptions")
    elif isinstance(obj, list):
        for v in obj:
            _ids_in(v, out, register, in_register)


def lane_ids(path: Path) -> tuple[set[str] | None, set[str] | None]:
    """(every id the item's papers in this repo define, the ids of their assumptions registers): what a question
    of the log at `path` may target, and where an `[assumed]` fact it rests on is registered. The lane's logs and
    packets are not papers: an id they name defines nothing. (None, None) for a log at no contract path."""
    item, repo = log_item(path), pm.docs_root(path)
    ids: set[str] = set()
    register: set[str] = set()
    if not item:
        return None, None
    asks = {str(a["path"]) for n, a in pm.contract()["artifacts"].items() if "question" in n or "decision" in n}
    for top in ("docs", "contracts"):
        for f in sorted((repo / top).rglob("*")) if (repo / top).is_dir() else []:
            rel = f.relative_to(repo).as_posix()
            if not f.is_file() or item not in rel or f.suffix not in (".md", ".yaml", ".json") \
                    or (pm.artifact_at(f) and str(pm.contract()["artifacts"][pm.artifact_at(f)]["path"]) in asks):
                continue
            _ids_in(pm.artifact_doc(f), ids, register)
    return ids, register
