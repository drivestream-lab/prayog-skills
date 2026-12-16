#!/usr/bin/env python3
"""Shared parsing and contract lookups for the prayog validators (stdlib only).

Every validator (outline_lint, prd_lint, readiness_lint, questions_lint,
prd_gate) uses this module; none parses on its own or copies a vocabulary.
Vocabularies, lanes, decision ownership and workflow outcomes come from
delivery-contract.lock.json (generated from delivery-contract.yaml and
workflow.yaml by tools/gen_contract_lock.py).
"""
from __future__ import annotations

import fnmatch
import json
import re
import subprocess
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "delivery-contract.lock.json"

QID = re.compile(r"^Q\d+$")


# --- contract ---------------------------------------------------------------

@lru_cache(maxsize=1)
def contract() -> dict:
    return json.loads(LOCK.read_text(encoding="utf-8"))


# --- forge reads -------------------------------------------------------------

def retry(read, ok=lambda result: result is not None):
    """read() until ok(result), a few times with a short backoff: GitHub's API lags right after a merge or a
    push (search index, head ref). The delays (seconds, comma separated) come from PRAYOG_GH_RETRY_DELAYS
    (default 2,5: three tries). Returns the last result."""
    import os
    import time
    delays = [float(x) for x in os.environ.get("PRAYOG_GH_RETRY_DELAYS", "2,5").split(",") if x.strip()]
    result = read()
    for d in delays:
        if ok(result):
            break
        time.sleep(d)
        result = read()
    return result


# --- ids (contract `ids`, references/ids.md) ----------------------------------

def _artifact_ids() -> dict:
    return contract()["ids"]["artifact"]


def id_regex(prefix: str) -> re.Pattern:
    """An artifact id's pattern from its registered format (ids.artifact.<prefix>.format): {nn} is two or more
    digits, any other placeholder digits — never a pattern written into a script."""
    fmt = str(_artifact_ids()[prefix].get("format") or prefix + "-{nn}")
    rx = "".join(re.escape(p) if i % 2 == 0 else (r"\d{2,}" if p == "nn" else r"\d+")
                 for i, p in enumerate(PLACEHOLDER.split(fmt)))
    return re.compile(f"^{rx}$")


def integration_ref(repo: Path) -> str:
    """The repo's integration branch as a ref: origin/HEAD when set, else the contract's integration and release
    role defaults (origin/ first). HEAD when none exists."""
    import subprocess
    def ok(*a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    head = ok("symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD").stdout.strip()
    roles = contract()["branches"]["roles"]
    names = [str(roles[r]["default"]) for r in ("integration", "release") if r in roles]
    for ref in ([head] if head else []) + [x for n in names for x in (f"origin/{n}", n)]:
        if ok("rev-parse", "--verify", "-q", ref).returncode == 0:
            return ref
    return "HEAD"


HARNESS = "prayog-skills"
# everything launchpad manages in a programme repo besides the skills: the profile copy and the constitution
HARNESS_PATHS = (HARNESS, ".harness", ".cursor/rules")


def harness_problem(repo: Path) -> str:
    """'' when the repo's harness (HARNESS_PATHS) is what launchpad landed on its integration branch, untouched;
    else why not. The harness is set up by launchpad apply-harness and never edited in a programme repo: a
    defect in it is a blocker to fix through launchpad or upstream, not to patch here."""
    import subprocess
    sub = repo / HARNESS
    if not (sub / ".git").exists():
        return ""

    def git(where: Path, *a: str) -> str:
        r = subprocess.run(["git", "-C", str(where), *a], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else ""
    fix = "report the defect upstream; the harness is never edited in a programme repo"
    changed = git(sub, "status", "--porcelain")
    if changed:
        return (f"harness-modified: {HARNESS}/ has local changes ({len(changed.splitlines())} paths) — restore it "
                f"(git -C {HARNESS} checkout -- . && git -C {HARNESS} clean -fd) and {fix}")
    integ = integration_ref(repo)
    others = [p for p in HARNESS_PATHS[1:] if (repo / p).exists()]
    edited = git(repo, "status", "--porcelain", "--", *others) if others else ""
    moved = git(repo, "diff", "--name-only", integ, "HEAD", "--", *others) if others else ""
    if edited or moved:
        paths = sorted({ln.split(maxsplit=1)[-1] for ln in edited.splitlines()} | set(moved.splitlines()))
        return (f"harness-modified: {', '.join(paths)} differ from what launchpad landed on {integ} — restore them "
                f"(git checkout {integ} -- {' '.join(others)}); change the harness only through launchpad "
                f"apply-harness, and {fix}")
    pinned = (git(repo, "ls-tree", integ, HARNESS).split() or ["", "", ""])[2]
    here = (git(repo, "ls-tree", "HEAD", HARNESS).split() or ["", "", ""])[2]
    if pinned and here and here != pinned:
        return (f"harness-modified: this branch pins {HARNESS} at {here[:7]}, not the pin on {integ} "
                f"({pinned[:7]}) — only launchpad apply-harness moves the pin: merge {integ} if it carries a newer "
                f"pin, else restore it (git checkout {integ} -- {HARNESS} && git submodule update), and {fix}")
    head = git(sub, "rev-parse", "HEAD")
    if here and head and head != here:
        return (f"harness-modified: {HARNESS}/ is checked out at {head[:7]}, not this branch's pin {here[:7]} — "
                f"git submodule update {HARNESS}, and {fix}")
    return ""


def id_name(token: str) -> str | None:
    """The registry name of an artifact id (`CTR-03` → contract)."""
    a = _artifact_ids().get(token.split("-", 1)[0])
    return a["name"] if a else None


def _id_alt(namespace: str | None = None) -> str:
    return "|".join(k for k, a in _artifact_ids().items() if k != "TSK" and (namespace is None or a["namespace"] == namespace))


def id_ok(prefix: str, value) -> bool:
    """An artifact id has its registry shape (`BEH-01`, `TSK-W1-02`)."""
    if prefix == "TSK":
        return isinstance(value, str) and TASK_ID.fullmatch(value) is not None
    return isinstance(value, str) and re.fullmatch(re.escape(prefix) + r"-\d{2}", value) is not None


def bad_ids(prefix: str, values) -> list[str]:
    """`bad-id` findings for values that are not `prefix` ids (references/ids.md)."""
    return [f"bad-id: {v!r} is not a {id_name(prefix + '-00')} id ({prefix}-nn, references/ids.md)"
            for v in values if not id_ok(prefix, v)]


def unnamed_ids(text: str) -> list[str]:
    """Artifact ids whose first mention carries neither their name before them nor `(…)` after."""
    out, seen = [], set()
    for m in CONTEXT_ID.finditer(text or ""):
        tok = m.group(0)
        if tok in seen:
            continue
        seen.add(tok)
        name = (id_name(tok) or "").lower()
        before = text[max(0, m.start() - 40):m.start()].lower()
        if not (text[m.end():].lstrip().startswith("(") or name in before or name.split()[-1] in before):
            out.append(tok)
    return out


def name_them(ids: list[str]) -> str:
    """The fix for every unnamed id at once: `write 'requirement REQ-11', 'decision PDC-08'`."""
    return "write " + ", ".join(f"'{id_name(t) or ''} {t}'".replace("' ", "'") for t in ids) + \
        " (or 'ID (…)'; references/ids.md)"


def check_rows(*letters: str) -> list[str]:
    """Rubric row ids from the registry (`check_rows("R", "V")`)."""
    return [r for k in letters for r in contract()["ids"]["checks"][k]["rows"]]


# PRD ids (product namespace) and the manifest key each lives under
ID = re.compile(r"\b(" + _id_alt("product") + r")-(\d{2})\b")
DEF_ROW = re.compile(r"^\|\s*((?:" + _id_alt("product") + r")-\d{2})\s*\|", re.M)
ID_KINDS = {k: a["manifest_key"] for k, a in _artifact_ids().items() if a.get("manifest_key")}
TASK_ID = re.compile(r"^TSK-W(\d+)-\d{2}$")
# any artifact id of the initiative (questions and ADRs must cite one)
CONTEXT_ID = re.compile(r"\b(?:" + _id_alt() + r")-\d{2}\b|\bTSK-W\d+-\d{2}\b")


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

def next_step(stage: str, outcome: str, iid: str, *, others: list[str] | None = None,
              notes: list[str] | None = None, questions: str = "") -> list[str]:
    """The crisp run ending (references/next-step.md), derived from the workflow.

    `Next:` is one line — a chain with arrows when the next authoring step is
    behind a pull request and a gate — then `Also:` for other programme repos
    and `Notes:` for should-fix items, each only when there is something to say.
    """
    c = contract()
    nodes, roles = c["nodes"], c["skill_roles"]
    target = (nodes.get(stage, {}).get("outcomes") or {}).get(outcome)
    chain: list[str] = []
    commit_first = ((nodes.get(stage, {}).get("forge") or {}).get("commit_workspace") == "required"
                    and nodes.get(target or "", {}).get("type") != "external-action" and target != stage)
    while target and len(chain) < 6:
        node = nodes.get(target, {})
        kind = node.get("type")
        if target == stage:
            chain = [f"answer the blocking questions in {questions or 'questions.md'}, then /{stage} {iid}"]
            break
        if kind == "skill":
            role = roles.get(target, "")
            back_to_pm = node.get("lane") == "pm" and nodes.get(stage, {}).get("lane") != "pm"
            judge = any(l.get("judge") == target for l in c["lanes"].values())
            if chain:
                chain.append(f"/{target} {iid} ({role})")
            elif back_to_pm:
                chain.append(f"/{target} revise-live {iid} — {role}, in the meta repo; then /ground-prd {iid} here")
            elif judge:
                chain.append(f"/{target} {iid} — {role}, in a new chat or a sub-agent given only the files")
            else:
                chain.append(f"/{target} {iid} — {role}, this repo")
            break
        if kind == "external-action":
            chain += ["/commit-workspace", "/open-pr"]
        elif kind == "gate" and node.get("blocking") is False:
            chain.append(f"(optional: /sign-gate {target} ({node.get('decider')}) on a pull request)")
        elif kind == "gate":
            chain.append(f"/sign-gate {target} ({node.get('decider')})")
        if (node.get("forge") or {}).get("sync_board"):
            chain.append("/sync-board")
        elif kind == "stop":
            chain = [f"nothing for {iid} in this repo"]
            break
        target = (node.get("outcomes") or {}).get("pass")
    if commit_first:
        chain.insert(0, "/commit-workspace")
    out = ["Next: " + " → ".join(chain)]
    if others:
        out.append("Also: " + "; ".join(f"/ground-prd {iid} — in {o}" for o in others))
    if notes:
        out.append("Notes: " + "; ".join(notes))
    return out


def open_pr(repo: Path) -> tuple[int | None, str]:
    """(the number of the open pull request from the repo's current branch, or None; why it could not be read,
    or '' — no gh, no network, a session that reads no forge). One gh read, no retry."""
    import subprocess
    from prayog.facts import forge
    br = subprocess.run(["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True)
    if br.returncode != 0 or br.stdout.strip() in ("", "HEAD"):
        return None, ""
    what = f"whether a pull request from {br.stdout.strip()} is open"
    if forge.unread():
        return None, f"{what}: {forge.unread()}"
    r = forge.gh("pr", "list", "--state", "open", "--head", br.stdout.strip(), "--json", "number", cwd=repo, timeout=20)
    try:
        prs = json.loads(r.stdout) if r is not None and r.returncode == 0 else None
    except json.JSONDecodeError:
        prs = None
    if prs is None:
        return None, f"{what}: gh could not list the pull requests (gh auth, the network)"
    return (int(prs[0]["number"]) if prs else None), ""


def grounded_beside(root: Path, name: str, iid: str) -> bool:
    """True when a clone of programme repo `name` beside this repo has grounded the item: its grounding
    report (or, after the spec gate dropped it, its spec) is on any branch of the clone."""
    import subprocess
    sib = root.resolve().parent / name
    if not (sib / ".git").exists():
        return False
    paths = [f"docs/grounding/{iid}/report.md", f"docs/spec/{iid}/spec.md"]
    if any((sib / p).is_file() for p in paths):
        return True
    r = subprocess.run(["git", "-C", str(sib), "log", "--all", "-1", "--format=%H", "--", *paths],
                       capture_output=True, text=True)
    return r.returncode == 0 and bool(r.stdout.strip())


def prd_contracts(prd_manifest: dict) -> list[dict]:
    """The PRD's contracts, where prd_lint keeps them (`ids.contracts`): every lane reads them through this."""
    return [c for c in ((prd_manifest.get("ids") or {}).get("contracts") or []) if isinstance(c, dict)]


def other_repos(prd_manifest: dict, repo: str, programme: list[str] | None, *, root: Path | None = None,
                iid: str = "") -> list[str]:
    """Programme repos besides this one that the PRD's contracts name (never outside systems), less those a
    clone beside this repo (`root`) shows already grounded for the item."""
    me = repo.split("/")[-1]
    keep = {p.split("/")[-1] for p in programme or []} - {me}
    names = set()
    for ctr in prd_contracts(prd_manifest):
        for side in ("provider", "consumer"):
            n = str(ctr.get(side) or "").split("/")[-1]
            if n in keep:
                names.add(n)
    return sorted(n for n in names if not (root and iid and grounded_beside(root, n, iid)))


# --- rounds and escalation (references/escalation.md) --------------------------

def loop_cap(node: str) -> int:
    """The loop's max-rounds from the workflow node (lock)."""
    return int(((contract()["nodes"].get(node) or {}).get("loop") or {}).get("max-rounds") or 5)


def no_entity(m: dict) -> bool:
    """The shape keeps no durable entity: lifecycle.entity is null with a why (no stages, no states)."""
    life = m.get("lifecycle")
    return isinstance(life, dict) and "entity" in life and life["entity"] is None and not blank(life.get("why"))


def shape_na(m: dict) -> dict[str, str]:
    """Readiness rows the candidate's shape makes N/A, with why: no durable entity → R17 (states and
    lifecycle); no human-facing actor (user_facing: false) → R16 (user-facing detail)."""
    out = {}
    if no_entity(m):
        out["R17"] = "the shape keeps no durable entity (lifecycle.entity: null)"
    if m.get("user_facing") is False:
        out["R16"] = "no human-facing actor (user_facing: false)"
    return out


def catalog_services(meta: Path) -> set[str]:
    """The service catalogue's service repos (not the meta repo); empty without a catalogue."""
    from prayog import yamlread as miniyaml
    files = sorted((meta / "config").glob("service-catalog-*.yaml"))
    svcs = ((miniyaml.load_file(files[0]) or {}).get("services") or {}) if files else {}
    return {n for n, s in svcs.items() if isinstance(s, dict) and s.get("type", "service") != "meta"
            and s.get("stack") != "meta-pm" and n != meta.name}


def question_cap(node: str) -> int | None:
    """The loop's max-questions from the workflow node (lock): the most questions one round asks."""
    q = ((contract()["nodes"].get(node) or {}).get("loop") or {}).get("max-questions")
    return int(q) if q else None


def check_ledger(m: dict) -> tuple[list[str], int, list[dict]]:
    """round is an int >= 1 and history keeps every earlier round in order."""
    errs: list[str] = []
    rnd = m.get("round")
    if not isinstance(rnd, int) or rnd < 1:
        return ["bad-manifest: round must be an int >= 1"], 1, []
    hist = [h for h in m.get("history") or [] if isinstance(h, dict)]
    if [h.get("round") for h in hist] != list(range(1, rnd)):
        errs.append(f"lost-history: round {rnd} keeps history for rounds {[h.get('round') for h in hist]}; "
                    f"it must list every earlier round 1..{rnd - 1} (copy the previous round's ledger forward)")
    return errs, rnd, hist


def loop_node(lane: str) -> str | None:
    """The workflow node whose author-judge loop the lane runs (`loop:` on a node of that lane)."""
    return next((n for n, v in contract()["nodes"].items() if v.get("loop") and v.get("lane") == lane), None)


def escalation_kinds(lane: str | None = None) -> list[str]:
    """Decision kinds marked `escalation: true` (of one lane, when given)."""
    return [k for k, v in contract()["decision_kinds"].items()
            if v.get("escalation") and (lane is None or v.get("lane") == lane)]


def answered_by() -> list[str]:
    """Who may answer a question (records.question `answered-by`; manifest.vocab.answered_by).
    An `escalation: true` kind, and any question raised on a capped loop, is answered by `owner`."""
    return vocab("answered_by")


def dependency_field(kind: str) -> str | None:
    """The question field a kind names its dependency in (decision_kinds.<kind>.dependency)."""
    return (decision_kind(kind) or {}).get("dependency")


def names_dependency(fields: dict) -> bool:
    """A question of a `dependency:` kind names what it waits on in that field, not true/false."""
    field = dependency_field(str(fields.get("kind") or ""))
    return bool(field) and str(fields.get(field, "")).strip().lower() not in ("", "true", "false")


def policy_problems(fields: dict, qid: str) -> list[str]:
    """`answered-by: policy` names an answer policy the owner recorded; rc.9 records none, so a policy may not
    answer a question that holds the step (`blocks: true`) or an `ask: always` owner decision."""
    if str(fields.get("answered-by") or "").strip() != "policy":
        return []
    kind = decision_kind(str(fields.get("kind") or "")) or {}
    if is_blocking(fields) or kind.get("ask") == "always":
        errs: list[str] = []
        errs.append(f"unrecorded-policy: {qid} is answered by policy, but no answer policy is recorded for it and it "
               f"{'holds the step' if is_blocking(fields) else 'is an owner decision (ask: always)'} — its owner "
               f"answers (answered-by: owner)")
        return errs
    return []


def is_blocking(fields: dict) -> bool:
    """A question that holds the step: `blocks: true`, or a `dependency:` kind naming its dependency."""
    return str(fields.get("blocks", "")).strip().lower() == "true" or names_dependency(fields)


def escalation_problems(fields: dict, qid: str, *, capped_loop: str | None = None) -> list[str]:
    """An escalation (an `escalation: true` kind, or any question raised on the capped loop of
    node `capped_loop`) is answered by its owner in person, never by a policy or by whoever is
    acting; on a capped loop its kind is an escalation kind of that loop's lane."""
    kind = str(fields.get("kind") or "")
    dk = decision_kind(kind) or {}
    if not (dk.get("escalation") or capped_loop):
        return []
    errs = []
    if capped_loop:
        node = contract()["nodes"].get(capped_loop) or {}
        lane, want = node.get("lane"), (node.get("loop") or {}).get("kind")
        if kind not in escalation_kinds(lane):
            errs.append(f"bad-escalation-kind: {qid} is raised on the capped {capped_loop} loop, so it is an "
                        f"escalation; its kind is {kind or 'missing'!r}, not an escalation kind of the {lane} "
                        f"lane — write kind: {want}")
        dk = dk if dk.get("escalation") else decision_kind(str(want)) or {}
    answer, by = str(fields.get("answer") or "").strip(), str(fields.get("answered-by") or "").strip()
    if answer and by != "owner":
        team = f"the {dk['mention']} team" if dk.get("mention") else "the owner"
        errs.append(f"policy-answered-escalation: {qid} is an escalation answered-by {by or 'nobody named'!r}; "
                    f"only its owner ({dk.get('owner', 'the owner')}) answers it in person (answered-by: owner), "
                    f"never a policy or whoever is acting — clear the answer and ask {team}")
    return errs


def check_escalation(m: dict, *, rnd: int, hist: list[dict], cap: int, looping: bool,
                     answered: dict[str, dict], open_critical: list[str],
                     node: str) -> tuple[list[str], str | None]:
    """At the cap, a loop that would go round again asks its owner (escalation). `answered` maps
    each answered question id to its fields; the escalation question is raised on node's capped
    loop, so it is an escalation of the loop's kind whatever kind its record names."""
    errs: list[str] = []
    extended = [h for h in hist if h.get("choice") == "extend"]
    effective = cap + sum(int(h.get("extra_rounds") or 0) for h in extended)
    esc = m.get("escalation") if isinstance(m.get("escalation"), dict) else None
    if looping and rnd >= effective and esc is None:
        errs.append(f"unescalated-exhaustion: round {rnd} of {effective} would loop again; ask the owner the "
                    f"escalation question (accept / extend / upstream / stop)")
    if esc is None:
        return errs, None
    choice = esc.get("choice")
    if esc.get("q") not in answered:
        errs.append("unescalated-exhaustion: escalation names no answered question in the questions log")
    else:
        errs += escalation_problems(answered[esc["q"]], esc["q"], capped_loop=node)
    if choice not in vocab("escalation_choice"):
        errs.append(f"bad-manifest: escalation.choice {choice!r} not in {vocab('escalation_choice')}")
        return errs, None
    if blank(esc.get("why")):
        errs.append("bad-manifest: escalation.why is the owner's reason, in their words")
    if choice == "extend":
        if extended:
            errs.append("second-extension: a loop is extended once; choose accept, upstream or stop")
        if not isinstance(esc.get("extra_rounds"), int) or esc["extra_rounds"] < 1:
            errs.append("bad-manifest: an extension grants extra_rounds >= 1")
    if choice == "accept":
        covered = {a.get("row") for a in esc.get("accepted") or [] if isinstance(a, dict) and not blank(a.get("risk"))}
        missing = [r for r in open_critical if r not in covered]
        if missing:
            errs.append(f"uncovered-risk: accepting leaves {missing} without an accepted risk and its reason")
    return errs, choice


# a repo path: with a folder (src/app/routes.py), or a top-level file with an extension (README.md)
PATHLIKE = re.compile(r"[\w.-]+(?:/[\w.-]+)+|(?<![\w./-])[\w-]+(?:\.[\w-]+)+(?![\w/-])")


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
        for w in warnings():
            print(f"WARN  {arg}\n      {w}")
        bad += bool(errs)
    if not bad and after_pass and len(argv) == 2:
        print()
        print("\n".join(after_pass(Path(argv[1]))))
    sys.stdout.flush()
    return 1 if bad else 0


# --- service repos (spec lane) ----------------------------------------------

def layout(repo: Path) -> dict:
    """The repo's profile layout (adr_dir, the tests directories, …): its stack's, from the lock, by the
    `profile:` key launchpad writes in .harness/profile.yaml."""
    prof = repo / ".harness" / "profile.yaml"
    if not prof.is_file():
        return {}
    from prayog import yamlread as miniyaml
    doc = miniyaml.load_file(prof) or {}
    return dict(contract()["profiles"].get(str(doc.get("profile") or ""), {}))


def approved_prd(repo: Path, iid: str) -> Path | None:
    """The approved PRD snapshot /ground-prd wrote (`docs/grounding/{id}/prd.md`).

    Every spec-lane step reads the PRD from this snapshot, so all of them
    ground on the same version; its source is the grounding manifest's
    `prd_source`.
    """
    p = repo / "docs" / "grounding" / iid / "prd.md"
    return p if p.is_file() else None


def grounding_source(kind: str) -> str | None:
    """What the spec lane grounds on for the kind, derived from its kind path (never from a kind name): a gate
    on the path that declares `upstream_else` (the spec gate) grounds on its `upstream` gate's signed artifact
    when that gate is on the path too (`prd`), otherwise on the `upstream_else` artifact (`intake`: the triaged
    intake issue). None when no gate on the path declares one (the kind writes no spec)."""
    path = kind_path(kind)
    for g in path:
        alt = (gates().get(g) or {}).get("upstream_else")
        if alt:
            up = gates()[g].get("upstream")
            return up if up in path else alt
    return None


def grounding_snapshot(repo: Path, iid: str) -> Path | None:
    """The snapshot every later spec-lane step reads what it grounds on from: the approved PRD
    (`docs/grounding/{id}/prd.md`) or, for a kind with no prd gate, the triaged intake issue
    (`docs/grounding/{id}/intake.md`)."""
    for art in ("grounding-prd", "grounding-intake"):
        p = repo / str(contract()["artifacts"][art]["path"]).replace("{id}", iid)
        if p.is_file():
            return p
    return None


def meta_clone_prd(repo: Path, iid: str) -> Path | None:
    """The PRD on the meta clone beside the repo, named by the grounding's `prd_source.repo`."""
    g = repo / "docs" / "grounding" / iid / "report.md"
    src = ((manifest(g.read_text(encoding="utf-8"))[0] or {}).get("prd_source") or {}) if g.is_file() else {}
    name = str(src.get("repo") or "").split("/")[-1]
    p = repo.parent / name / "docs" / "prd" / f"{iid}.md" if name else None
    return p if p is not None and p.is_file() else None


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


def scalar(value):
    """A manifest or frontmatter value, with null, ~, empty and none read as absent (None)."""
    if value is None or (isinstance(value, str) and value.strip().lower() in ("", "null", "~", "none")):
        return None
    return value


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

OPTION_COLS = ("text", "pros", "cons")  # the persisted options table; an assumption question adds `closes`,
OPTION_EXTRA = ("edit", "closes")       # a review question `edit` (what the option changes in the paper)


def options_table(options: list[dict]) -> str:
    """The question log's options: one markdown table row per option (`| **A** | text | pros | cons |`), with an
    `edit` column when any option says what it changes in the paper (a gate review) and a `closes` column when any
    option closes an assumption. Cells hold no `|` (prayog ask flattens them)."""
    cols = OPTION_COLS + tuple(c for c in OPTION_EXTRA if any(o.get(c) for o in options))
    head = "| option | " + " | ".join(cols) + " |\n|" + "---|" * (len(cols) + 1)
    rows = "\n".join(f"| **{o['id']}** | " + " | ".join(str(o.get(c) or "") for c in cols) + " |" for o in options)
    return f"{head}\n{rows}"


OPTION_ROW = re.compile(r"^\|\s*\*\*([A-E])\*\*\s*\|(.*)\|\s*$", re.M)
OPTION_HEAD = re.compile(r"^\|\s*option\s*\|(.*)\|\s*$", re.M)


def question_blocks(text: str) -> list[dict]:
    """`## Q{n}` blocks → [{id, fields, options, option_parts, body}]; options from the block's options table."""
    out = []
    for m in re.finditer(r"^##\s+(Q\d+)\b.*?$(.*?)(?=^##\s+Q\d+\b|\Z)", text, re.M | re.S):
        b = m.group(2)
        fields = {f.group(1).lower(): f.group(2).strip()
                  for f in re.finditer(r"^-[ \t]*([a-z_-]+):[ \t]*(.*)$", b, re.M)}
        head = OPTION_HEAD.search(b)
        cols = [c.strip().lower() for c in head.group(1).split("|")] if head else list(OPTION_COLS)
        options: dict[str, str] = {}
        parts: dict[str, dict[str, str]] = {}
        for r in OPTION_ROW.finditer(b):
            cells = dict(zip(cols, (c.strip() for c in r.group(2).split("|"))))
            options[r.group(1)] = cells.get("text", "")
            parts[r.group(1)] = {k: v for k, v in cells.items() if k != "text" and v}
        out.append({"id": m.group(1), "fields": fields, "options": options, "option_parts": parts, "body": b})
    return out


REST = re.compile(r"^(.+?)\s*\[\s*([a-z-]+)\s*(?::\s*(.*?))?\s*\]$")


def rests_on(raw: str) -> tuple[list[dict], list[str]]:
    """A recommendation's `rests-on`: `<fact> [observed: <source>]; <fact> [assumed]; …` — each fact the
    recommendation depends on, with its status from the contract (assumption_evidence) and, when observed,
    where it was observed. → ([{fact, status, source}], findings)."""
    statuses = vocab("assumption_evidence")
    items, errs = [], []
    parts = [p.strip() for p in str(raw or "").split(";") if p.strip()]
    if not parts:
        return [], ["bad-rests-on: name each fact the recommendation rests on, with its status "
                    f"(`<fact> [{statuses[0]}: <source>]`; one of {', '.join(statuses)})"]
    for p in parts:
        m = REST.match(p)
        if not m or m.group(2) not in statuses:
            errs.append(f"bad-rests-on: {p!r} — write `<fact> [<status>]`, the status one of {', '.join(statuses)}")
            continue
        fact, status, source = m.group(1).strip(), m.group(2), (m.group(3) or "").strip()
        if status == "observed" and not source:
            errs.append(f"bad-rests-on: {fact!r} is observed — say where: `[observed: <source>]`")
        items.append({"fact": fact, "status": status, "source": source})
    return items, errs


def applies_to(q: dict, default: int) -> set[int]:
    raw = q["fields"].get("applies-to")
    return {int(x) for x in re.findall(r"\d+", raw)} if raw else {default}


# --- paths ------------------------------------------------------------------

def item_id_ok(iid: str) -> bool:
    """A work item id matches the contract's item_id pattern."""
    c = contract()["item_id"]
    return len(iid) <= int(c.get("max_length", 64)) and re.fullmatch(c["pattern"], iid) is not None


# --- item id formats (contract item_id.formats; governance item_ids) --------------------------

ID_SLOT = re.compile(r"\{([A-Za-z]+)\}")
ID_KEYS = ("item_ids", "programme_code", "repo_codes")


class ItemIdError(ValueError):
    """An id that cannot be rendered; the message names the fix."""


def id_policy(repo: Path) -> dict:
    """The id settings launchpad writes into the repo's policy.json (contract policy_json.path):
    item_ids, programme_code, repo_codes. {} when the file is missing (only the outer rule applies)."""
    try:
        data = json.loads((repo / contract()["policy_json"]["path"]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: data[k] for k in ID_KEYS if k in data} if isinstance(data, dict) else {}


def id_formats(ids: dict) -> dict[str, str]:
    """The effective formats: the contract's item_id.formats with the programme's item_ids over them."""
    return {**contract()["item_id"]["formats"], **(ids.get("item_ids") or {})}


def id_format(kind: str, ids: dict) -> str:
    """The kind's id format, else the '*' format."""
    f = id_formats(ids)
    return f.get(kind) or f["*"]


def _nnn(slot: str) -> int:
    """The width of an {nnn} slot (the count of n), 0 when the slot is not one."""
    return len(slot) if re.fullmatch(r"n{3,}", slot) else 0


def _code_re() -> str:
    return contract()["item_id"]["code_pattern"].lstrip("^").rstrip("$")


def _slot_check(kind: str, fmt: str) -> None:
    held = set(contract()["item_id"]["placeholders"])
    for slot in ID_SLOT.findall(fmt):
        if slot not in held and not _nnn(slot):
            raise ItemIdError(f"bad-format: the {kind} id format {fmt} names {{{slot}}}, which is not a placeholder "
                              f"(item_id.placeholders: {', '.join(sorted(held))}); fix governance item_ids.{kind}")


def item_id_regex(kind: str, ids: dict, fixed: dict | None = None) -> re.Pattern:
    """The kind's format as a regex: codes are the programme's (any declared repo code for {repo}), an
    {issue} is digits, an {nnn} is the group `nnn` (zero-padded to its width). `fixed` pins slot values."""
    fmt, fixed = id_format(kind, ids), fixed or {}
    _slot_check(kind, fmt)
    repos = sorted(set((ids.get("repo_codes") or {}).values()))
    out, pos = [], 0
    for m in ID_SLOT.finditer(fmt):
        out.append(re.escape(fmt[pos:m.start()]))
        slot, pos = m.group(1), m.end()
        if slot in fixed:
            out.append(re.escape(str(fixed[slot])))
        elif slot == "prog":
            out.append(re.escape(ids["programme_code"]) if ids.get("programme_code") else _code_re())
        elif slot == "repo":
            out.append("(?:" + "|".join(map(re.escape, repos)) + ")" if repos else _code_re())
        elif slot == "issue":
            out.append("[1-9][0-9]*")
        elif slot == "KIND":
            out.append(re.escape(kind.upper()))
        else:
            w = _nnn(slot)
            out.append(f"(?P<nnn>[0-9]{{{w}}}|[1-9][0-9]{{{w},}})")
    out.append(re.escape(fmt[pos:]))
    return re.compile("".join(out))


def suggest_code(name: str, prefix: str = "") -> str:
    """A code recommended from a name (launchpad recommends alike): the initials of its hyphen-joined words,
    or the one word upper-cased, after dropping the programme prefix (`shop-api` with prefix `shop` → API;
    `order-desk` → OD); '' when none fits item_id.code_pattern."""
    rest = name[len(prefix) + 1:] if prefix and name.startswith(prefix + "-") else name
    words = [w for w in re.split(r"[^A-Za-z0-9]+", rest) if w]
    while words and not words[0][0].isalpha():
        words.pop(0)
    if not words:
        return ""
    code = ("".join(w[0] for w in words) if len(words) > 1 else words[0]).upper()
    if len(code) < 2:
        code = (code + words[0][1:2].upper()) if len(words[0]) > 1 else ""
    code = code[:10]
    return code if re.fullmatch(contract()["item_id"]["code_pattern"], code) else ""


def programme_slug(repos) -> str:
    """The programme's slug from its repo names: the hyphen-joined words every name starts with (`shop-meta`,
    `shop-api` → shop); with one name, that name without its last word. '' when there is none."""
    split = [str(n).split("/")[-1].split("-") for n in dict.fromkeys(repos or []) if n]
    if not split:
        return ""
    if len(split) == 1:
        return "-".join(split[0][:-1])
    out = []
    for words in zip(*split):
        if len(set(words)) != 1:
            break
        out.append(words[0])
    return "-".join(out) if all(len(s) > len(out) for s in split) else ""


def _code_hint(name: str, prefix: str = "") -> str:
    code = suggest_code(name, prefix) if name else ""
    return f" (recommended: {code}, from {name})" if code else ""


def render_item_id(kind: str, ids: dict, repo: str | None = None, issue: int | None = None,
                   existing=(), programme: str | None = None) -> str:
    """The id the kind's format gives an item filed on `repo` (its short code) from intake issue `issue`,
    with the next free number of the kind among `existing` ids. Raises ItemIdError naming the fix."""
    fmt = id_format(kind, ids)
    _slot_check(kind, fmt)
    where = f"the {kind} id format {fmt}"
    vals: dict[str, str] = {}
    slug = programme or programme_slug([*(ids.get("repo_codes") or {}), *(ids.get("repo_names") or []),
                                        *([repo] if repo else [])])
    for slot in ID_SLOT.findall(fmt):
        if slot == "prog":
            if not ids.get("programme_code"):
                raise ItemIdError(f"no-programme-code: {where} needs {{prog}}: set programme_code"
                                  f"{_code_hint(slug)} in the governance file and run launchpad (it writes "
                                  f"policy.json)")
            vals[slot] = ids["programme_code"]
        elif slot == "repo":
            code = (ids.get("repo_codes") or {}).get(repo or "")
            if not code:
                raise ItemIdError(f"no-repo-code: {where} needs {{repo}}: set repos.{repo or '<repo>'}.code"
                                  f"{_code_hint(repo or '', slug)} in "
                                  f"the governance file and run launchpad (it writes policy.json)"
                                  + ("" if repo else "; name the repo that holds the intake issue (--repo)"))
            vals[slot] = code
        elif slot == "issue":
            if not issue or int(issue) < 1:
                raise ItemIdError(f"no-issue: {where} needs {{issue}}: pass the intake issue number (--issue N)")
            vals[slot] = str(int(issue))
        elif slot == "KIND":
            vals[slot] = kind.upper()
    taken = set(existing)
    pinned = item_id_regex(kind, ids, vals)
    for slot in ID_SLOT.findall(fmt):
        if _nnn(slot):
            used = [int(m.group("nnn")) for e in taken if (m := pinned.fullmatch(e))]
            vals[slot] = str(max(used, default=0) + 1).zfill(_nnn(slot))
    iid = ID_SLOT.sub(lambda m: vals[m.group(1)], fmt)
    if iid in taken:
        raise ItemIdError(f"taken: {iid} is already an item id ({where}); the intake issue already has an item, "
                          f"so triage that item instead of minting a second id")
    if not item_id_ok(iid):
        raise ItemIdError(f"bad-format: {where} renders {iid!r}, outside the contract's item_id pattern; "
                          f"fix governance item_ids.{kind}")
    return iid


def item_id_example(kind: str, ids: dict, repo: str | None = None, issue: int | None = None) -> str:
    """A sample id of the kind's format, for refusals: the programme's codes where it declares them, the
    given repo's code and intake issue number when known."""
    fmt = id_format(kind, ids)
    codes = ids.get("repo_codes") or {}
    repos = list(codes.values())
    sample = {"prog": ids.get("programme_code") or "PROG",
              "repo": codes.get(repo or "") or (repos[0] if repos else "REPO"),
              "issue": str(issue) if issue else "31", "KIND": kind.upper()}
    return ID_SLOT.sub(lambda m: sample.get(m.group(1)) or "1".zfill(_nnn(m.group(1)) or 3), fmt)


def item_id_problems(iid: str, kind: str | None, ids: dict, repo: str | None = None,
                     issue: int | None = None) -> list[str]:
    """Refusals for an item id: the outer item_id rule, then (when the programme's formats are written,
    `ids` from id_policy or a governance file) the kind's format. `repo` (the repo that holds the intake
    issue) pins {repo} to its code and `issue` pins {issue}, so an id of another repo or issue is refused.
    Each names the expected format."""
    if not item_id_ok(iid):
        return [f"bad-item-id: {iid!r} does not match the contract's item_id"]
    if not kind or not ids.get("item_ids"):
        return []
    fixed = {}
    code = (ids.get("repo_codes") or {}).get(repo or "")
    if code:
        fixed["repo"] = code
    if issue:
        fixed["issue"] = str(int(issue))
    try:
        ok = item_id_regex(kind, ids).fullmatch(iid)
        pinned = item_id_regex(kind, ids, fixed).fullmatch(iid) if ok and fixed else ok
    except ItemIdError as e:
        return [str(e)]
    if pinned:
        return []
    example = item_id_example(kind, ids, repo, issue)
    if ok:
        bound = " and ".join(([f"{{repo}} {code} ({repo})"] if code else []) + ([f"{{issue}} {issue}"] if issue else []))
        return [f"bad-item-id: {iid!r} has the {kind} id format {id_format(kind, ids)} but not this intake's "
                f"{bound} (e.g. {example}); triage-item proposes one: prayog ids propose --kind {kind}"]
    return [f"bad-item-id: {iid!r} does not match the {kind} id format {id_format(kind, ids)} "
            f"(e.g. {example}); triage-item proposes one: prayog ids propose --kind {kind}"]


def initiative_of(path: Path) -> tuple[Path, str]:
    """(docs/prd root, item id): a candidate docs/prd/{id}/{n}.md takes its folder's name."""
    if path.stem.isdigit():
        return path.parent.parent, path.parent.name
    return path.parent, path.stem


def prd_items(root: Path) -> list[Path]:
    """Live PRDs and candidates under a docs/prd root, whatever the programme's id scheme."""
    return sorted(p for p in list(root.glob("*.md")) + list(root.glob("*/*.md"))
                  if item_id_ok(initiative_of(p)[1]))


def external_refs(prose: str, known: set[str], own: str) -> tuple[set[int], list[str]]:
    """Positions of another PRD's ids written as `<id> REQ-nn`, and short forms
    (`<last part of an id> REQ-nn`) that leave the PRD ambiguous."""
    ids = r"(?:" + _id_alt("product") + r")-\d{2}"
    starts: set[int] = set()
    short: list[str] = []
    others = sorted(known - {own}, key=len, reverse=True)
    if others:
        for mm in re.finditer(r"(?<![\w-])(" + "|".join(map(re.escape, others)) + r")\s+(" + ids + r")\b", prose):
            starts.add(mm.start(2))
    tails = {k.rsplit("-", 1)[-1] for k in others}
    tails = {t for t in tails if t and t != own.rsplit("-", 1)[-1]}
    if tails:
        for mm in re.finditer(r"(?<![\w-])(" + "|".join(map(re.escape, sorted(tails))) + r")\s+(" + ids + r")\b", prose):
            if mm.start(2) not in starts:
                short.append(mm.group(0))
                starts.add(mm.start(2))
    return starts, short


SKILL_READS = ["prayog-skills/skills/{skill}/*", "prayog-skills/references/*",
               "prayog-skills/delivery-contract.yaml", "prayog-skills/delivery-contract.lock.json",
               "prayog-skills/workflow.yaml"]


# never read in a programme repo, whatever the scope: the harness beyond a skill's own package and the shared
# references (SKILL_READS), and the agent runtimes (skill links, chat and agent transcripts)
NEVER_READ = ["prayog-skills/*", ".claude/*", ".cursor/*", ".agents/*", ".harness/skills/*"]


def other_item_paper(rel: str, own: str) -> bool:
    """`rel` is an item-scoped paper (a contract artifact path with {id}) of another item than `own`."""
    for spec in contract()["artifacts"].values():
        tpl = str(spec.get("path") or "")
        if "{id}" not in tpl:
            continue
        rx, named = "", False
        for i, p in enumerate(PLACEHOLDER.split(tpl)):  # literal, placeholder, literal, …
            if i % 2 == 0:
                rx += re.escape(p)
            elif p == "id":
                rx += "(?P=id)" if named else "(?P<id>[^/]+)"
                named = True
            else:
                rx += "[^/]+"
        m = re.match(rx + ("" if tpl.endswith("/") else "(/|$)"), rel)
        if m and m.group("id") != own:
            return True
    return False


def read_scope(reads, patterns: list[str], own: str, skill: str | None = None, repo_wide: bool = False) -> list[str]:
    """Declared reads within the scope. `patterns` are the reads allowed by name (outside the repo: the PRD, the
    design papers, a provider's contract). With `repo_wide`, anything in this repo is readable too — its code at
    any depth, tests, docs, configs — except another item's papers and NEVER_READ. With `skill`, the skill's own
    package, the shared references and the contract are in scope: a skill tells the agent to read them and to
    declare every read. Another skill's package, the skills repo's tests and the validators' source stay out
    (borrowed-answer)."""
    errs = []
    pats = [p.replace("{own}", own) for p in patterns]
    if skill:
        pats += [p.replace("{skill}", skill) for p in SKILL_READS]

    def in_repo(r: str) -> bool:
        return (not r.startswith(("/", "../")) and ":" not in r and ".." not in Path(r).parts
                and not any(fnmatch.fnmatch(r, p) for p in NEVER_READ) and not other_item_paper(r, own))
    for r in reads if isinstance(reads, list) else []:
        if not isinstance(r, str) or not (any(fnmatch.fnmatch(r, p) for p in pats) or (repo_wide and in_repo(r))):
            errs.append(f"borrowed-answer: read {r!r} is outside the read scope")
    return errs


# what the spec lane grounds on beside the PRD — the signed solution and impact map at meta, the contract
# ledger, and the signed contracts (this repo's own and those it consumes, from a provider clone beside it)
DESIGN_READS = ["../*-meta/docs/solution/{own}.md", "../*-meta/docs/impact/{own}.md",
                "../*-meta/docs/contracts/ledger.yaml", "contracts/*", "../*/contracts/*"]


def consumer_reads(repo: Path, own: str) -> list[str]:
    """Read-scope patterns a consumer repo adds for the contracts it consumes (write-spec and review-spec
    § Read scope): the provider repo's spec, where the provider decided the CTR's interface, from a clone
    beside this repo or through the forge (`owner/name:path`). Empty unless the grounding names a consumer
    contract. The meta PRD's CTR row is in every spec-lane scope already."""
    gm = manifest((repo / "docs" / "grounding" / own / "report.md").read_text(encoding="utf-8"))[0] \
        if (repo / "docs" / "grounding" / own / "report.md").is_file() else None
    if not any(isinstance(c, dict) and c.get("role") == "consumer" for c in (gm or {}).get("contracts") or []):
        return []
    return [f"../*/docs/spec/{own}/spec.md", f"*/*:docs/spec/{own}/spec.md"]


# --- shared checks ----------------------------------------------------------

_WARNINGS: list[str] = []


def uncommitted(path: Path) -> bool:
    """The file has changes git has not committed (modified, added or untracked) — in a git checkout."""
    import subprocess
    r = subprocess.run(["git", "-C", str(path.parent), "status", "--porcelain", "--", path.name],
                       capture_output=True, text=True)
    return r.returncode == 0 and bool(r.stdout.strip())


def warnings() -> list[str]:
    """The warnings the validators raised since the last call (and clears them)."""
    out = list(dict.fromkeys(_WARNINGS))
    _WARNINGS.clear()
    return out


def missing_fields(record: str, m: dict, fm: dict) -> list[str]:
    """The records.<record> fields missing from manifest m."""
    return [f for f in contract()["records"][record] if f not in m]


def check_stamp(fm: dict[str, str], skill: str) -> list[str]:
    """The artifact's stamp names this skill and its lane from the contract."""
    errs = []
    if fm.get("skill") != skill:
        errs.append(f"bad-stamp-lane: stamp skill {fm.get('skill')!r} is not {skill}")
    want = lane_of(skill)
    if fm.get("lane") != want:
        errs.append(f"bad-stamp-lane: stamp lane {fm.get('lane')!r}; {skill} is in lane {want!r}")
    act = contract()["stamp_acts"].get(skill)
    if fm.get("act") and fm["act"] != act:
        errs.append(f"bad-stamp: act {fm['act']!r}; {skill} records the act {act!r} (stamp.acts)")
    if fm.get("actor-type") and fm["actor-type"] not in contract()["autonomy"]["values"]:
        errs.append(f"bad-stamp: actor-type {fm['actor-type']!r} is human or agent")
    errs += agent_stamp_problems(fm)
    return errs


def agent_stamp_problems(fm: dict) -> list[str]:
    """An agent's stamp names the person it worked for and its runtime model (stamp.agent_fields)."""
    errs: list[str] = []
    if str(fm.get("actor-type") or "") != "agent":
        return errs
    if not str(fm.get("on-behalf-of") or "").strip():
        errs.append("bad-stamp: an agent's stamp names the person it worked for "
                                         "(on-behalf-of: <login>) — identity comes from the session")
    if str(fm.get("model") or "").strip().lower() in ("", "n/a", "none", "unknown"):
        errs.append("bad-stamp: an agent's stamp names its model from the runtime, never n/a")
    return errs


def stamp_people(fm: dict) -> set[str]:
    """Who a stamp makes responsible for the work: its actor, the person an agent worked for, and every
    contributor (stamp.contributor_field)."""
    out = {str(fm.get(k)).lower() for k in ("actor", "on-behalf-of") if fm.get(k)}
    raw = fm.get(contract()["stamp_contributor_field"])
    names = raw if isinstance(raw, list) else str(raw or "").strip().strip("[]").split(",")
    return out | {str(n).strip().strip("'\"").lower() for n in names if str(n).strip().strip("'\"")}


def git_contributors(repo: Path, path: Path) -> set[str]:
    """The people git shows committed to a paper: each author's GitHub login where the email is GitHub's
    noreply form (<id>+<login>@users.noreply.github.com), else the author name."""
    r = subprocess.run(["git", "-C", str(repo), "log", "--format=%an%x00%ae", "--", str(path)],
                       capture_output=True, text=True)
    out = set()
    for line in r.stdout.splitlines() if r.returncode == 0 else []:
        name, _, email = line.partition("\x00")
        login = email.split("@", 1)[0].split("+", 1)[-1] if email.endswith("@users.noreply.github.com") else ""
        out.add((login or name).strip().lower())
    return {x for x in out if x}


def check_handoff(m: dict, skill: str, outcome: str | None = None) -> list[str]:
    """The handoff is {stage, outcome} (+ forge at a pull-request step). Where the outcome leads is the
    contract's (steps.<step>.outcomes), derived — a skill need not name it; a `next` it writes must agree."""
    h = m.get("handoff")
    if not isinstance(h, dict):
        return ["bad-handoff: manifest has no handoff {stage, outcome}"]
    errs = []
    if h.get("stage") != skill:
        errs.append(f"bad-handoff: stage {h.get('stage')!r} is not {skill}")
    if outcome is not None and h.get("outcome") != outcome:
        errs.append(f"bad-handoff: outcome {h.get('outcome')!r}; the artifact says {outcome!r}")
    target = outcome_target(skill, h.get("outcome", ""))
    if target is None:
        errs.append(f"bad-handoff: {skill} has no outcome {h.get('outcome')!r} in the workflow")
    elif "next" in h:
        errs.append(f"bad-handoff: leave next out — where {skill}/{h.get('outcome')} leads ({target}) is the "
                    f"contract's, derived")
    if target:
        errs += check_forge(h, target)
    return errs


PIN_OWNED = ("action", "draft", "apply_labels", "revise_labels", "remove_labels")


def check_forge(h: dict, target: str) -> list[str]:
    """At a pull-request step the manifest's handoff carries the forge baton
    (references/next-step.md): every slot the pin requires, `body-from` and
    `includable`, every placeholder filled; the pin owns action, draft and labels."""
    node = contract()["nodes"].get(target) or {}
    if node.get("type") != "external-action":
        return ["bad-forge: handoff.forge only at a pull-request step"] if "forge" in h else []
    f = h.get("forge")
    if not isinstance(f, dict):
        return [f"bad-forge: handoff.next is {target}; the manifest's handoff carries forge "
                f"{{title, body-from, includable}} (references/next-step.md)"]
    need = list((node.get("forge") or {}).get("requires") or []) + ["body-from"]
    errs = [f"bad-forge: forge.{k} is missing" for k in need if not isinstance(f.get(k), str) or blank(f.get(k))]
    if not isinstance(f.get("includable"), list) or not f.get("includable"):
        errs.append("bad-forge: forge.includable lists the paths the pull request carries")
    errs += [f"bad-forge: forge.{k} — the workflow pin owns it; leave it out" for k in PIN_OWNED if k in f]
    loose = [v for v in [*(str(x) for x in f.get("includable") or []), *(str(v) for k, v in f.items() if k != "includable")]
             if "{" in v or "}" in v]
    if loose:
        errs.append(f"bad-forge: unfilled placeholder in {loose[0]!r}")
    errs += [f"bad-forge: forge.{k} — branches come from the contract (prayog check prints them); leave it out"
             for k in ("head_ref", "base_ref") if k in f and target in FORGE_DERIVED_TARGETS()]
    errs += _includable_problems(h, target, f)
    return list(dict.fromkeys(errs))


def FORGE_DERIVED_TARGETS() -> set[str]:
    """Pull-request steps whose branches forge_refs derives (lane, contract and work routes); the build lane's
    task and closeout records keep theirs (task_lint / closeout_lint compute and check them)."""
    c = contract()
    out = set()
    for n, v in c["nodes"].items():
        gate = (v.get("outcomes") or {}).get("pass") if v.get("type") == "external-action" else None
        merge = (c["gates"].get(gate) or {}).get("merge") if gate else None
        if isinstance(merge, dict) and merge.get("from") in ("lane", "contract_lane"):
            out.add(n)
    return out


def role_branch(role: str, repo: Path | None = None) -> str:
    """A branch role's name: the programme's (governance policy.<role>_branch in the meta repo beside), else the
    contract's default."""
    default = str(contract()["branches"]["roles"][role]["default"])
    if repo is not None:
        for d in [repo, *sorted(repo.parent.glob("*-meta"))]:
            files = sorted((d / "config").glob("governance-*.yaml"))
            if files:
                from prayog import yamlread as miniyaml
                pol = (miniyaml.load_file(files[0]) or {}).get("policy") or {}
                return str(pol.get(f"{role}_branch") or default)
    return default


def forge_refs(stage: str, outcome: str, iid: str, kind: str, values: dict | None = None,
               repo: Path | None = None) -> tuple[str | None, str | None]:
    """(head, base) of the pull request a step's outcome leads to, from the contract: the gate it reaches, that
    gate's merge route (from a branch kind into a role) and the branch patterns. (None, None) when the outcome
    is not a pull request or a placeholder has no value."""
    c = contract()
    target = outcome_target(stage, outcome)
    gate = ((c["nodes"].get(target) or {}).get("outcomes") or {}).get("pass") if target else None
    merge = (c["gates"].get(gate) or {}).get("merge") if gate else None
    if not isinstance(merge, dict):
        return None, None
    vals = {"kind": kind, "id": iid, **({"lane": merge["lane"]} if merge.get("lane") else {}), **(values or {})}
    head = PLACEHOLDER.sub(lambda m: str(vals.get(m.group(1), "{" + m.group(1) + "}")), str(c["branches"][merge["from"]]))
    base = role_branch(merge["into"], repo) if merge["into"] in c["branches"]["roles"] else None
    return (None, None) if "{" in head else (head, base)


def _includable_problems(h: dict, target: str, f: dict) -> list[str]:
    """`includable` carries what the step produced, plus earlier artifacts the gate this pull
    request leads to reads and drops (references/manifest-core.md § includable)."""
    c = contract()
    gate = (c["nodes"].get(target, {}).get("outcomes") or {}).get("pass")
    dropped = {a for a, v in c["artifacts"].items() if v.get("drop-at") and
               c["drop_points"].get(v["drop-at"], {}).get("node") == gate}
    produced = set(((c["skills"].get(h.get("stage")) or {}).get("produces")) or [])
    iid = str(f.get("title", "")).split(":", 1)[-1].strip()
    errs = []
    for p in f.get("includable") or []:
        art = _artifact_of(str(p), iid)
        if art and art not in produced and art not in dropped and c["artifacts"][art].get("lifecycle") != "keep-on-integration":
            errs.append(f"bad-forge: includable {p} ({art}) is neither produced by {h.get('stage')} nor read and "
                        f"dropped by the {gate} gate")
    return errs


def tree_at(path: Path, ref: str):
    """A read-only copy of `path`'s repo at `ref` (references: sign-gate § Drop, then sign), with
    its sibling repos linked beside it so `../*-meta` still resolves. Returns
    (the same path inside the copy, the temporary root to remove)."""
    import shutil
    import subprocess
    import tempfile
    path = path.resolve()
    top = Path(subprocess.run(["git", "-C", str(path if path.is_dir() else path.parent), "rev-parse",
                               "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip())
    tmp = Path(tempfile.mkdtemp(prefix="gate-at-ref-"))
    dest = tmp / top.name
    dest.mkdir()
    archive = subprocess.run(["git", "-C", str(top), "archive", ref], capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", str(dest)], input=archive, check=True)
    for sib in top.parent.iterdir():
        if sib != top and sib.is_dir() and not (tmp / sib.name).exists():
            (tmp / sib.name).symlink_to(sib)
    sub_mod = top / "prayog-skills"
    if sub_mod.exists() and not (dest / "prayog-skills" / "delivery-contract.yaml").exists():
        shutil.rmtree(dest / "prayog-skills", ignore_errors=True)
        (dest / "prayog-skills").symlink_to(sub_mod)
    return dest / path.relative_to(top), tmp


def kind_problems(kind: str, lane: str) -> list[str]:
    """A question's decision kind is a contract kind its asker's lane may ask: its own
    lane's kinds, and product (pm) kinds from a downstream lane."""
    lanes = contract()["decision_kinds_lanes"]
    if kind not in lanes:
        return [f"bad-kind: {kind!r} is not a decision kind ({', '.join(sorted(lanes))})"]
    if lanes[kind] != lane and not (lanes[kind] == "pm" and lane != "pm"):
        return [f"bad-kind: the {lane} lane does not ask {kind!r} (a {lanes[kind]} decision)"]
    return []


def artifact_at(path: Path) -> str | None:
    """The contract artifact whose path pattern a file's path ends with (any item id), or None."""
    parts = path.resolve().parts
    for name, a in contract()["artifacts"].items():
        tpl = str(a["path"]).rstrip("/")
        if "/" not in tpl:
            continue
        pat = re.compile(PLACEHOLDER.sub("[^/]+", re.escape(tpl).replace(r"\{", "{").replace(r"\}", "}")))
        if any(pat.fullmatch("/".join(parts[i:])) for i in range(len(parts))):
            return name
    return None


def producer_lane(path: Path) -> str | None:
    """The lane of the skill that produces the artifact at this path (lock skills.<s>.produces)."""
    art = artifact_at(path)
    return next((v.get("lane") for v in contract()["skills"].values() if art and art in (v.get("produces") or [])), None)


def handoff_artifact(skill: str, outcome: str) -> str | None:
    """The artifact whose manifest carries this step's handoff (workflow handoff_from)."""
    hf = (contract()["nodes"].get(skill) or {}).get("handoff_from")
    return hf.get(outcome) if isinstance(hf, dict) else hf


def handoff_line(skill: str, outcome: str, path: Path) -> list[str]:
    art = handoff_artifact(skill, outcome)
    return [f"Handoff: {path} (manifest; {art})"] if art else []


def _artifact_of(path: str, iid: str) -> str | None:
    for name, a in contract()["artifacts"].items():
        pat = re.escape(str(a["path"])).replace(re.escape("{id}"), re.escape(iid))
        pat = re.sub(r"\\\{[a-z_]+\\\}", "[^/]+", pat)
        if re.fullmatch(pat.rstrip("/") + "/?", path.rstrip("/")) or path.rstrip("/") + "/" == str(a["path"]).replace("{id}", iid):
            return name
    return None


def ending(path: Path, skill: str, iid: str) -> list[str]:
    """The run ending (references/next-step.md) from the validated manifest's handoff outcome."""
    m = manifest(path.read_text(encoding="utf-8"))[0] or {}
    outcome = str((m.get("handoff") or {}).get("outcome") or "pass")
    return next_step(skill, outcome, iid) + handoff_line(skill, outcome, path)


def owner_decided(decision: dict | None, answered_by: dict[str, str] | None = None) -> bool:
    """A decision the owner made: answered through a question, the owner's answer in the decision packet
    (`owner`, its q the packet's), or the PM's promote.

    `grounding` is the PM's answer to a question a service's /ground-prd raised
    (it also names that service's `repo`). With `answered_by` ({Q: answered-by} from the
    question log), a question answered by a policy or by whoever was acting is not the
    owner's decision.
    """
    if not isinstance(decision, dict):
        return False
    if decision.get("source_stage") == "promote":
        return True
    if answered_by is not None and answered_by.get(str(decision.get("q"))) not in (None, "", "owner"):
        return False
    return decision.get("source_stage") in ("outline", "readiness", "grounding", "owner") \
        and isinstance(decision.get("q"), str) and bool(QID.match(decision["q"]))


# --- gates, kinds and the walk (contract `gates`, `kind_graphs`; references/gate-script.md) ----

PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")


def gates() -> dict:
    return contract()["gates"]


def _flat(blocks) -> list[dict]:
    """Every block of a kind graph in order, nested bodies and fork branches included (prayog/graph.py)."""
    from prayog import graph
    return graph.flat(blocks)


def kind_path(kind: str) -> list[str]:
    """The item's path: its kind graph's steps and gates in order, nested blocks included."""
    return [b.get("skill") or b.get("id") for b in _flat(contract()["kind_graphs"].get(kind))
            if b.get("block") in ("step", "review", "gate")]


def off_path(fm: dict, skill: str) -> list[str]:
    """The stamp's kind (as triage recorded it) does not run this skill: its kind graph has no such step."""
    kind = str(fm.get("kind") or "")
    if kind not in contract()["kind_graphs"] or skill in kind_path(kind):
        return []
    return [f"wrong-kind: this item's kind is {kind}, whose path ({' → '.join(kind_path(kind))}) has no {skill}; "
            f"triage routes it (a change to what users see goes through /ground-prd), never a second {skill}"]


def produces_on_path(kind: str, art: str) -> bool:
    """A step on the kind's graph produces the artifact (e.g. a chore's path writes no work-manifest)."""
    return any(art in (b.get("produces") or []) for b in _flat(contract()["kind_graphs"].get(kind)))


def _own_checkout(repo: Path) -> bool:
    top = _git(repo, "rev-parse", "--show-toplevel")
    return bool(top) and Path(top).resolve() == repo.resolve()


def item_waves(repo: Path, iid: str, kind: str | None = None, also: str | None = None) -> dict[int, list[dict]]:
    """The item's waves, {wave: [task]}: the work-manifest's; for a kind whose path writes no work-manifest (a
    chore), the task records' (each record's task and wave; `also` adds a task about to start), so close-wave,
    the flow and the integrate gate need no hand-written manifest."""
    data = json_doc(repo / "docs" / "spec" / iid / "manifest.yaml")[0] if \
        (repo / "docs" / "spec" / iid / "manifest.yaml").is_file() else None
    out: dict[int, list[dict]] = {}
    for w in (data or {}).get("work") or []:
        if isinstance(w, dict) and isinstance(w.get("wave"), int):
            out[w["wave"]] = [t for t in w.get("tasks") or [] if isinstance(t, dict)]
    if out or not kind or produces_on_path(kind, "work-manifest"):
        return out
    names = [Path(rel).stem for rel in artifact_files("task-record", iid, repo)] + ([also] if also else [])
    for task in dict.fromkeys(names):
        m = TASK_ID.match(task or "")
        if m:
            out.setdefault(int(m.group(1)), []).append({"id": task, "implements": []})
    return dict(sorted(out.items()))


def feature_branch_exists(repo: Path, iid: str) -> bool:
    """feature/{id} is in this checkout (a local branch or origin's): the item moved to the feature flow."""
    if not _own_checkout(repo):
        return False
    br = contract()["branches"]["feature"].replace("{id}", iid)
    return any(_git(repo, "rev-parse", "--verify", "-q", ref) for ref in (f"refs/heads/{br}", f"refs/remotes/origin/{br}"))


def item_flow(repo: Path, kind: str, iid: str, tasks: int) -> str:
    """feature | shortcut | none for the item now: the kind flow (governance overrides it through policy.json
    kind_flows). shortcut-if-single-task is the shortcut while the item has one task and no feature/{id}; a
    second task, or feature/{id} once it is cut (a grown shortcut moved), makes it feature."""
    try:
        pol = json.loads((repo / contract()["policy_json"]["path"]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pol = {}
    over = (((pol if isinstance(pol, dict) else {}).get("kind_flows") or {}).get(kind) or {}).get("flow")
    f = over or (contract()["kind_flows"].get(kind) or {}).get("flow", "none")
    if f == "shortcut-if-single-task":
        return "shortcut" if tasks <= 1 and not feature_branch_exists(repo, iid) else "feature"
    return f


def walk_steps(kind: str, gate: str) -> list[str]:
    """The steps on the kind path since the previous gate: the walk record a gate checks."""
    from prayog import graph
    if gate not in kind_path(kind):
        return []
    return graph.gate_walk(contract()["kind_graphs"].get(kind), gate)


def gate_decider(gate: str, kind: str) -> str:
    """The gate's decider, or the kind's own when the gate has `decider_from` (kind_flows.<key>)."""
    g = gates()[gate]
    src = g.get("decider_from")
    if src:
        table, key = src.split(".", 1)
        return (contract()[table].get(kind) or {}).get(key) or g.get("decider", "")
    return g.get("decider", "")


def _layout_keys() -> set[str]:
    return {k for lay in contract()["profiles"].values() for k in lay}


def _template_regex(tpl: str, iid: str) -> re.Pattern:
    out, pos = "", 0
    for m in PLACEHOLDER.finditer(tpl):
        out += re.escape(tpl[pos:m.start()])
        name = m.group(1)
        out += (re.escape(iid) if name == "id" else r"\d+" if name in ("n", "nnnn", "wave")
                else r"[a-z0-9][a-z0-9-]*" if name in ("slug", "area")
                else r"[^\0]+?" if name in _layout_keys() else r"[A-Za-z0-9][A-Za-z0-9._-]*")
        pos = m.end()
    return re.compile(out + re.escape(tpl[pos:].rstrip("/")))


def _template_root(tpl: str, iid: str) -> str:
    """The declared folder an artifact lives under: its path up to the first placeholder other than {id}."""
    m = next((m for m in PLACEHOLDER.finditer(tpl) if m.group(1) != "id"), None)
    head = (tpl[:m.start()] if m else tpl).replace("{id}", iid)
    return head.rsplit("/", 1)[0] if "/" in head else ""


def confined(repo: Path, art: str, iid: str, rel: str) -> bool:
    """rel resolves inside the repo, under the artifact's declared folder, and matches its path pattern."""
    tpl = str(contract()["artifacts"][art]["path"])
    repo = repo.resolve()
    root = (repo / _template_root(tpl, iid)).resolve()
    p = (repo / rel).resolve()
    return p.is_relative_to(root) and p.is_relative_to(repo) and \
        _template_regex(tpl, iid).fullmatch(rel.rstrip("/")) is not None


def item_scoped(art: str) -> bool:
    """An artifact the item owns: its path is built from the item id."""
    return "{id}" in str(contract()["artifacts"][art]["path"])


def artifact_files(art: str, iid: str, repo: Path) -> list[str]:
    """Repo-relative paths of the item's instances of an artifact that exist ({n}/{task}/{wave}: every match).
    A repo-level artifact (a layout folder, e.g. an ADR) is never globbed; see signed_paths."""
    tpl = str(contract()["artifacts"][art]["path"])
    if any(m.group(1) in _layout_keys() for m in PLACEHOLDER.finditer(tpl)):
        return []
    if not item_scoped(art):
        if "{contract}" not in tpl:
            return []
        # a contract version is keyed by contract, not item: the item's are those whose manifest names it
        hits = sorted(repo.glob(PLACEHOLDER.sub("*", tpl)))
        return [h.relative_to(repo).as_posix() for h in hits
                if h.is_file() and str(artifact_doc(h).get("item") or "") == iid]
    pattern = PLACEHOLDER.sub(lambda m: iid if m.group(1) == "id" else "*", tpl).rstrip("/")
    hits = sorted(repo.glob(pattern)) if "*" in pattern else [repo / pattern]
    out = []
    for h in hits:
        if h.exists() and h.is_relative_to(repo):
            rel = h.relative_to(repo).as_posix() + ("/" if tpl.endswith("/") else "")
            if confined(repo, art, iid, rel):
                out.append(rel)
    return sorted(out, key=lambda r: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", r)])


def artifact_doc(path: Path) -> dict:
    """An artifact's manifest: the `## manifest` json of a markdown file, or a json/yaml document."""
    if not path.is_file():
        return {}
    if path.suffix == ".md":
        return manifest(path.read_text(encoding="utf-8"))[0] or {}
    return json_doc(path)[0] or {}


def _named(obj, key: str) -> list[str]:
    if isinstance(obj, dict):
        return [v for k, v in obj.items() if k == key and isinstance(v, str)] + \
            [x for v in obj.values() for x in _named(v, key)]
    if isinstance(obj, list):
        return [x for v in obj for x in _named(v, key)]
    return []


def signed_paths(gate: str, iid: str, repo: Path) -> list[str]:
    """What the gate signs (gates.<gate>.signs) for this item: the item's artifacts, and a repo-level
    artifact (an ADR) wherever the other signed artifacts' manifests name it under its own name."""
    signs = gates()[gate].get("signs") or []
    own = [p for a in signs for p in artifact_files(a, iid, repo)]
    out = []
    for a in signs:
        if item_scoped(a) and not any(m.group(1) in _layout_keys()
                                      for m in PLACEHOLDER.finditer(str(contract()["artifacts"][a]["path"]))):
            out += artifact_files(a, iid, repo)
        else:
            out += [n for p in own for n in _named(artifact_doc(repo / p), a)
                    if (repo / n).exists() and confined(repo, a, iid, n)]
    return list(dict.fromkeys(out))


def item_kind(repo: Path, iid: str) -> tuple[str | None, list[str]]:
    """The item's kind from the `kind:` stamp on its markdown artifacts in this repo:
    (kind or None when unstamped, refusals for an unknown or mixed kind)."""
    seen = {}
    for art in contract()["artifacts"]:
        for rel in artifact_files(art, iid, repo):
            p = repo / rel
            if p.is_file() and p.suffix == ".md":
                k = frontmatter(p.read_text(encoding="utf-8")).get("kind")
                if k:
                    seen.setdefault(k, rel)
    bad = [f"unknown-kind: {rel} is stamped kind {k!r}, not a contract kind ({', '.join(contract()['kind_graphs'])})"
           for k, rel in seen.items() if k not in contract()["kind_graphs"]]
    if len(seen) > 1:
        bad.append("mixed-kind: the item's artifacts name different kinds: " +
                   ", ".join(f"{rel} {k}" for k, rel in seen.items()))
    return (next(iter(seen)) if len(seen) == 1 else None), bad


def kind_from_branch(branch: str, iid: str) -> str | None:
    """The contract kind a branch name carries for this item (`{kind}/{id}`, `{kind}/{id}-integrate`, …), or None."""
    for pat in contract()["branches"].values():
        if not (isinstance(pat, str) and "{kind}" in pat and "{id}" in pat):
            continue
        rx, pos = "", 0
        for m in PLACEHOLDER.finditer(pat):
            rx += re.escape(pat[pos:m.start()])
            rx += {"kind": "(?P<kind>[a-z][a-z0-9-]*)", "id": re.escape(iid)}.get(m.group(1), "[^/]+")
            pos = m.end()
        hit = re.fullmatch(rx + re.escape(pat[pos:]), branch or "")
        if hit and hit.group("kind") in contract()["kind_graphs"]:
            return hit.group("kind")
    return None


def _git(repo: Path, *args: str) -> str | None:
    import subprocess
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def kind_at(repo: Path, ref: str, iid: str) -> str | None:
    """The `kind:` stamp of the item's markdown artifacts at a commit (read through git, no checkout);
    None when there is none there or they disagree."""
    names = (_git(repo, "ls-tree", "-r", "--name-only", ref) or "").splitlines()
    tpls = [str(a["path"]) for n, a in contract()["artifacts"].items() if item_scoped(n)]
    seen = set()
    for rel in names:
        if rel.endswith(".md") and any(_template_regex(t, iid).fullmatch(rel) for t in tpls):
            k = frontmatter(_git(repo, "show", f"{ref}:{rel}") or "").get("kind")
            if k:
                seen.add(k)
    return next(iter(seen)) if len(seen) == 1 else None


def dropped_kind(repo: Path, iid: str) -> tuple[str, str] | None:
    """(kind, sha) from the item's artifacts as they were just before the latest commit that removed them
    (a gate's drop), or None. Lets a step after the drop know the kind its dropped papers carried."""
    specs = sorted({":(glob)" + PLACEHOLDER.sub(lambda m: iid if m.group(1) == "id" else "*", str(a["path"]))
                    .rstrip("/") + ("/**" if str(a["path"]).endswith("/") else "")
                    for n, a in contract()["artifacts"].items() if item_scoped(n)})
    sha = _git(repo, "log", "-1", "--diff-filter=D", "--format=%H", "HEAD", "--", *specs)
    k = kind_at(repo, f"{sha}^", iid) if sha else None
    return (k, sha) if k else None


def item_hold(repo: Path, iid: str) -> tuple[str | None, str]:
    """(where the item is held: 'owner/name#N carries hold' when the item ticket (the issue whose body has the
    whole board marker, in any repo of the checkout's GitHub owner) carries the contract's hold label, else None;
    why the hold could not be read, or ''). A repo with no GitHub origin has no tickets: not held, nothing
    unread. The skills check the hold label themselves at start and before each forge action."""
    from prayog.facts import forge
    m = re.search(r"github\.com[:/]([\w.-]+)/", _git(repo, "config", "--get", "remote.origin.url") or "")
    if not m:
        return None, ""
    marker = contract()["board"]["marker"].format(key=iid)
    label = contract()["hold"]["label"]
    what = f"whether {iid} is held ({label})"
    if forge.unread():
        return None, f"{what}: {forge.unread()}"
    # the search finds the item's and its wave/task tickets' markers; only the whole item marker counts
    r = forge.gh("search", "issues", f"prayog-board: {iid}", "--owner", m.group(1), "--include-prs=false",
                 "--json", "number,labels,body,repository", "--limit", "50", cwd=repo, timeout=30)
    try:
        hits = json.loads(r.stdout) if r is not None and r.returncode == 0 else None
    except ValueError:
        hits = None
    if not isinstance(hits, list):
        return None, f"{what}: gh could not search the tickets (gh auth, the network)"
    for issue in hits:
        if marker in (issue.get("body") or "") and label in {x.get("name") for x in issue.get("labels") or []}:
            repo_name = (issue.get("repository") or {}).get("nameWithOwner", "?")
            return f"{repo_name}#{issue.get('number')} carries {label}", ""
    return None, ""


HELD_EXIT = 3  # prayog check and prayog lint task plan on a held item: never 0, so no caller reads a hold as PASS
UNCHECKED_EXIT = 4  # the command's whole answer is a read this session cannot make (docs/governor.md): never a pass


def unchecked_line(what: str) -> str:
    """What a command prints for each thing this session could not read: never a pass, never a refusal."""
    return f"NOT CHECKED HERE  {what}"


def held_line(where: str) -> str:
    """What a script prints, alone, for a held item (stop.md: a hold is a pause, not a stop)."""
    return (f"HELD  {where} — a hold is a pause: nothing is checked or planned, no stop comment; whoever set "
            f"{contract()['hold']['label']} removes it, then re-run this")


def kind_from_id(repo: Path, iid: str) -> str | None:
    """The one kind whose id format (the repo's policy.json item_ids) the id matches, or None (no formats
    written, no match, or more than one: the `*` format alone never decides)."""
    ids = id_policy(repo)
    if not ids.get("item_ids"):
        return None
    formats = id_formats(ids)
    hits = []
    for kind in contract()["kind_graphs"]:
        if kind not in formats:
            continue
        try:
            if item_id_regex(kind, ids).fullmatch(iid):
                hits.append(kind)
        except ItemIdError:
            continue
    return hits[0] if len(hits) == 1 else None


def resolve_kind(repo: Path, iid: str, override: str | None = None,
                 hints: dict[str, str | None] | None = None) -> tuple[str | None, list[str]]:
    """The item's kind, never a guess (a wrong kind picks the wrong path and gates): --kind; else the
    `kind:` stamp on the item's artifacts in the repo; else (before anything is stamped, e.g. a chore's
    first task, or once a gate dropped them) what still names it: the checked-out branch
    (`{kind}/{id}-…`), the artifacts as they were before the drop, the caller's hints ({source: kind}: the
    facts-head, the merged pull request's branch, its attestation), and the one kind whose id format
    (policy.json item_ids) the id matches.
    Sources that disagree are ambiguous-kind. (kind or None, refusals naming the fix)."""
    kinds = ", ".join(contract()["kind_graphs"])
    if override:
        if override in contract()["kind_graphs"]:
            return override, []
        return None, [f"unknown-kind: {override!r} is not a contract kind; pass --kind <one of: {kinds}>"]
    k, bad = item_kind(repo, iid)
    if k or bad:
        return (k if not bad else None), bad
    found: dict[str, str] = {}
    branch = _git(repo, "symbolic-ref", "--short", "-q", "HEAD") or ""
    if kind_from_branch(branch, iid):
        found[f"branch {branch}"] = kind_from_branch(branch, iid)
    dropped = dropped_kind(repo, iid)
    if dropped:
        found[f"the artifacts before {dropped[1][:7]}"] = dropped[0]
    found.update({src: v for src, v in (hints or {}).items() if v in contract()["kind_graphs"]})
    by_id = kind_from_id(repo, iid)
    if by_id:
        found[f"the id format {id_format(by_id, id_policy(repo))}"] = by_id
    if len(set(found.values())) == 1:
        return next(iter(found.values())), []
    if found:
        return None, [f"ambiguous-kind: {iid}'s kind differs by source (" +
                      ", ".join(f"{src}: {v}" for src, v in found.items()) + f"); pass --kind <one of: {kinds}>"]
    return None, [f"unknown-kind: {iid} has no kind stamp; pass --kind <one of: {kinds}> or stamp kind: in the "
                  f"item's artifacts"]


def repo_role(repo: Path) -> str | None:
    """meta, service (any app repo) or None, from the layout folders the repo holds (repo_layout)."""
    lay = contract()["repo_layout"]
    meta = set(lay.get("meta", {}).get("folders") or [])
    app = {f for r, v in lay.items() if r != "meta" for f in v.get("folders") or []} - meta
    has_meta = any((repo / f).is_dir() for f in meta)
    has_app = any((repo / f).is_dir() for f in app)
    return "meta" if has_meta and not has_app else "service" if has_app and not has_meta else None


def optional_gate_off(gate: str, repo: Path) -> str | None:
    """Why an optional gate (`optional_by`, e.g. the wave gate by wave_signoff) does not exist in this repo
    ("no wave gate (wave_signoff none)"), or None: the repo's setting (policy.json, else the contract default)
    does not name the gate."""
    key = gates()[gate].get("optional_by")
    if not key:
        return None
    from prayog.rules.papers import closeout as closeout_lint
    val = closeout_lint.policy(repo).get(key) or contract()[key].get("default")
    if contract()[key].get(val) == gate:
        return None
    return f"no {gate} gate ({key} {val})"


def _instance_match(tpl: str, rel: str, iid: str, instance: dict) -> bool:
    """`rel` is the instance's file of an artifact template (its {contract} etc. as given; others any)."""
    rx = "".join(re.escape(part) if i % 2 == 0 else
                 (re.escape(iid) if part == "id" else re.escape(str(instance[part])) if part in instance else "[^/]+")
                 for i, part in enumerate(PLACEHOLDER.split(tpl)))
    return re.fullmatch(rx.rstrip("/") + "/?", rel) is not None


def gate_drops(gate: str, iid: str, kind: str, repo: Path,
               instance: dict | None = None) -> tuple[list[str], list[str]]:
    """The paths a passing gate drops, derived from the contract (never from a gate script), and
    refusals for a drop that would leave its declared folder (unconfined-drop). A gate per instance (one
    contract) drops only that instance's papers."""
    c = contract()
    arts = c["artifacts"]
    from prayog import graph
    before = set(graph.ancestors(contract()["kind_graphs"].get(kind), gate)) if gate in kind_path(kind) else set()
    step_points = {p for p, v in c["drop_points"].items() if p not in gates() and v["node"] in before}
    here = {a for a, v in arts.items() if v.get("drop-at") == gate}
    leftovers = {a for a, v in arts.items() if v.get("drop-at") in step_points}
    gone = here | leftovers | {a for a, v in arts.items() if v.get("drop-at") in before}
    drops, refuse = [], []
    for a in sorted(here | leftovers):
        for rel in artifact_files(a, iid, repo):
            if instance and not _instance_match(str(arts[a]["path"]), rel, iid, instance):
                continue
            folder = _item_folder(str(arts[a]["path"]))
            if not instance and folder and all(x in gone for x, v in arts.items()
                                               if str(v["path"]).startswith(folder)):
                rel = folder.replace("{id}", iid)
            drops.append(rel)
    for a, v in arts.items():
        if v.get("superseded-drop-at") != gate:
            continue
        for live in artifact_files(a, iid, repo):
            p = repo / live
            field, doc = v.get("supersedes-field") or "", artifact_doc(p)
            sup = scalar(doc[field] if field in doc else frontmatter(p.read_text(encoding="utf-8")).get(field))
            if not sup:
                continue
            rel = str(v["path"]).replace("{id}", str(sup))
            if not (isinstance(sup, str) and item_id_ok(sup) and confined(repo, a, str(sup), rel)):
                refuse.append(f"unconfined-drop: {live} supersedes {sup!r}, which leaves {_template_root(str(v['path']), iid)}/; "
                              f"nothing is dropped for it")
            elif (repo / rel).exists():
                drops.append(rel)
    drops += [r for r in send_back_drops(gate, iid, kind, repo, instance) if r not in drops]
    return sorted(dict.fromkeys(drops)), refuse


# ------------------------------------------------------------------ send-back: a version sent back to its producer
def send_back_name(gate: str, at: dict | None = None) -> str:
    """The record's name for a gate and instance: `prd`, `contract-CTR-02`, `task-TSK-W1-01`, `wave-W2`."""
    at = at or {}
    if at.get("contract"):
        return f"{gate}-{at['contract']}"
    if at.get("task"):
        return f"{gate}-{at['task']}"
    if at.get("wave"):
        return f"{gate}-W{at['wave']}"
    return gate


def send_back_path(repo: Path, iid: str, gate: str, at: dict | None = None) -> Path:
    tpl = str(contract()["artifacts"]["send-back"]["path"])
    return repo / tpl.replace("{id}", iid).replace("{gate}", send_back_name(gate, at))


def send_back_gate(name: str) -> str | None:
    """The gate a record's name belongs to (the longest gate id it starts with)."""
    hits = [g for g in gates() if name == g or name.startswith(g + "-")]
    return max(hits, key=len) if hits else None


def send_back_drops(gate: str, iid: str, kind: str, repo: Path, instance: dict | None = None) -> list[str]:
    """A passing gate drops its own send-back record, and any left by a gate before it on the kind's path."""
    from prayog import graph
    before = set(graph.ancestors(contract()["kind_graphs"].get(kind), gate)) if gate in kind_path(kind) else set()
    own = send_back_name(gate, instance)
    out = []
    for rel in artifact_files("send-back", iid, repo):
        name = Path(rel).stem
        g = send_back_gate(name)
        if name == own or (not instance and name == gate) or g in before:
            out.append(rel)
    return out


def pr_step(gate: str) -> str | None:
    """The pull request step whose pass is the gate, or a review whose pass is the gate (a task's pull request
    opens before its review)."""
    nodes = contract()["nodes"]
    nxt = lambda n: ((nodes.get(n) or {}).get("outcomes") or {}).get("pass")  # noqa: E731
    return next((n for n, s in nodes.items() if (s.get("forge") or {}).get("action") == "open_pr"
                 and (nxt(n) == gate or (nxt(n) not in gates() and nxt(nxt(n)) == gate))), None)


def send_back_route(kind: str, gate: str, at_stage: str) -> tuple[str | None, str | None]:
    """(producer, review) a send-back returns to: the producer is the `revise` outcome of the pull request step
    (`at: pr`) or of the gate (`at: gate`); the review is the last review block between them on the kind's graph."""
    from prayog import graph
    node = pr_step(gate) if at_stage == "pr" else gate
    producer = ((contract()["nodes"].get(node) or {}).get("outcomes") or {}).get("revise") if node else None
    if not producer:
        return None, None
    order = [graph.node_name(b) for b in graph.flat(contract()["kind_graphs"].get(kind) or [])]
    blocks = {graph.node_name(b): b for b in graph.flat(contract()["kind_graphs"].get(kind) or [])}
    if producer not in order or gate not in order:
        return producer, None
    between = order[order.index(producer) + 1:order.index(gate)]
    review = next((n for n in reversed(between) if (blocks.get(n) or {}).get("block") == "review"), None)
    return producer, review


def file_digest(path: Path | None) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest() if path and path.is_file() else ""


def send_back_state(kind: str, gate: str, iid: str, repo: Path, at: dict | None = None) -> dict | None:
    """Where a gate's send-back stands: None with no record; else the last round, `pending` (`work`: the
    producer has not revised since; `review`: the review has not re-run since; None: back at the gate),
    the refusals so far, the cap (defaults.gate_rounds, +1 once the owner extends) and the escalation."""
    from prayog.commands import check
    path = send_back_path(repo, iid, gate, at)
    if not path.is_file():
        return None
    m = artifact_doc(path)
    rounds = [r for r in m.get("rounds") or [] if isinstance(r, dict)]
    if not rounds:
        return None
    last = rounds[-1]
    esc = m.get("escalation") if isinstance(m.get("escalation"), dict) else None
    cap = int(contract()["gate_rounds"]) + (1 if esc and esc.get("decision") == "extend" else 0)
    hp = lambda node: check.handoff_path(node, iid, repo, at or {})[0] if node else None  # noqa: E731
    pending = None
    if last.get("work") and file_digest(hp(last["work"])) == last.get("work-digest"):
        pending = "work"
    elif last.get("review") and last.get("review-digest") and \
            file_digest(hp(last["review"])) == last.get("review-digest"):
        pending = "review"
    return {"path": path, "last": last, "pending": pending, "cap": cap, "escalation": esc,
            "refusals": sum(1 for r in rounds if r.get("at") == "gate"), "rounds": len(rounds)}


def _item_folder(tpl: str) -> str | None:
    """The folder an item owns in an artifact path (`docs/readiness/{id}/`), or None."""
    parts = tpl.split("/")
    for i, part in enumerate(parts[:-1]):
        if part == "{id}":
            return "/".join(parts[:i + 1]) + "/"
    return None


def rule(ref: str):
    """The rule module a contract key names: `papers.<paper>` (a step's validator), `gates.<gate>` (a gate's
    script) — prayog/rules/<ref>.py."""
    import importlib
    return importlib.import_module(f"prayog.rules.{ref}")


def rule_exists(ref: str) -> bool:
    """Whether the rule module a contract key names is in this release."""
    return (ROOT / "prayog" / "rules" / (ref.replace(".", "/") + ".py")).is_file()


def gate_script(gate: str):
    """The gate's script module (gates.<gate>.script), or None for a gate without one."""
    name = gates()[gate].get("script")
    return rule(name) if name else None


def gate_main(argv: list[str], module: str, doc: str) -> int:
    """The shared gate-script CLI: REPO ID [--kind KIND] [--gate GATE] [--ref SHA] [--contract CTR-nn]. A gate
    per instance (gates.<gate>.instance: contract) checks one contract: --contract, else the branch's."""
    import shutil
    opts, args = {}, []
    it = iter(argv[1:])
    for a in it:
        if a in ("--kind", "--gate", "--ref", "--contract"):
            opts[a] = next(it, "")
        else:
            args.append(a)
    served = [g for g, v in gates().items() if v.get("script") == module.removeprefix("prayog.rules.")]
    gate = opts.get("--gate") or (served[0] if len(served) == 1 else None)
    if len(args) != 2 or gate not in served:
        print(doc)
        return 2
    repo, iid = Path(args[0]).resolve(), args[1]
    tmp = None
    try:
        if opts.get("--ref"):
            repo, tmp = tree_at(repo, opts["--ref"])
        kind, refuse = resolve_kind(repo, iid, opts.get("--kind"))
        mod = gate_script(gate)
        drops = []
        key = gates()[gate].get("instance")
        instance = None
        if key:
            from prayog.commands import check
            val = opts.get(f"--{key}") or check._from_branch(Path(args[0]).resolve(), iid, key)
            if not val:
                refuse.append(f"which-{key}: the {gate} gate is per {key} — pass --{key} <id>, or run on its "
                              f"branch ({contract()['branches'].get(key + '_lane', '')})")
            instance = {key: val} if val else None
        if kind and (instance or not key):
            import inspect
            per = instance and "instance" in inspect.signature(mod.gate).parameters
            refuse += mod.gate(iid, kind, repo, gate, instance=instance) if per else mod.gate(iid, kind, repo, gate)
            source_risks, unsigned = gate_source_risks(gate, iid, repo, instance)  # references/sources.md
            refuse += unsigned
            drops, unconfined = gate_drops(gate, iid, kind, repo, instance)
            refuse += unconfined
        for r in refuse:
            print(f"REFUSE  {r}")
        for d in drops if not refuse else []:
            print(f"drop: {d}")
        for r in (mod.accepted_risks(iid, kind, repo, gate) if kind and hasattr(mod, "accepted_risks") else []) \
                + (source_risks if kind and (instance or not key) else []):
            print(f"ACCEPTED RISK  {r} — signing this gate accepts it")
        print(f"{'FAIL' if refuse else 'PASS'}  {gate} gate")
        return 1 if refuse else 0
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)


# --- sources and callouts (references/sources.md) ---------------------------

SOURCE_STATUSES = ("signed", "unsigned", "stale", "partial", "missing")


def _git_out(repo: Path, *a: str) -> str | None:
    import subprocess
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def source_repo(here: Path, name: str | None) -> Path:
    """The checkout a source lives in: this repo, or a clone beside it."""
    n = str(name or "").split("/")[-1]
    return here if not n or n == here.name else here.parent / n


def source_status(here: Path, src: dict) -> tuple[str | None, str | None]:
    """(the status git shows for a source row, a problem reading it). None status: not computable."""
    repo = source_repo(here, src.get("repo"))
    path, commit = str(src.get("path") or ""), str(src.get("commit") or "")
    if not (here / ".git").exists():
        return None, None  # a bare checkout (no git): the status cannot be computed, and is not refused
    if not repo.is_dir():
        return None, f"{src.get('repo')} is not cloned beside {here.name}"
    if not (repo / ".git").exists():
        return None, None  # beside, but not a git checkout: the status cannot be computed
    at = _git_out(repo, "rev-parse", "-q", "--verify", f"{commit}:{path}") if commit else None
    if not at:
        return None, f"{path} is not in {repo.name} at {commit[:12] or '(no commit)'}"
    on = _git_out(repo, "rev-parse", "-q", "--verify", f"{integration_ref(repo)}:{path}")
    return ("unsigned" if not on else "signed" if on == at else "stale"), None


def signing_gate(art: str) -> str | None:
    """The gate that signs an artifact (contract gates.<gate>.signs)."""
    return next((g for g, v in contract()["gates"].items() if art in (v.get("signs") or [])), None)


def same_gate(art: str, node: str) -> bool:
    """An upstream signed by the same gate as this step's own papers (the impact map with the solution): being
    unsigned while the lane is in flight is how it should be, not a risk."""
    mine = {signing_gate(a) for a in (contract()["nodes"].get(node) or {}).get("produces") or []} - {None}
    return signing_gate(art) in mine


def check_sources(m: dict, node: str, here: Path, iid: str, fm: dict | None = None) -> list[str]:
    """The step's upstream as its manifest records it, against the contract's `consumes` for the step."""
    return _source_problems(m, node, here, iid, str((fm or {}).get("kind") or ""))


def _source_problems(m: dict, node: str, here: Path, iid: str, kind: str = "") -> list[str]:
    consumes = (contract()["nodes"].get(node) or {}).get("consumes") or []
    # mandatory only where the kind's path produces it (a chore's path writes no work-manifest)
    consumes = [dict(c, mandatory=bool(c.get("mandatory")) and (not kind or produces_on_path(kind, c["artifact"])))
                for c in consumes]
    if not consumes:
        return []
    errs: list[str] = []
    rows = [s for s in m.get("sources") or [] if isinstance(s, dict)]
    called = {str(c.get("source")) for c in m.get("callouts") or [] if isinstance(c, dict) and c.get("what")}
    arts = contract()["artifacts"]
    for need in consumes:
        art = need["artifact"]
        mine = [s for s in rows if s.get("artifact") == art]
        present = [s for s in mine if s.get("status") != "missing"]
        if need.get("mandatory") and not present:
            errs.append(f"missing-source: {art} is the basis of {node} — without it there is nothing to trace to "
                        f"(record it in sources, read at its commit)")
    for s in rows:
        art, st = s.get("artifact"), s.get("status")
        if art not in arts:
            errs.append(f"bad-source: {art!r} is not a contract artifact")
            continue
        if st not in SOURCE_STATUSES:
            errs.append(f"bad-source: {art} status {st!r} is not one of {', '.join(SOURCE_STATUSES)}")
            continue
        if st != "signed" and str(art) not in called and not (st == "unsigned" and same_gate(str(art), node)):
            errs.append(f"uncalled-out: {art} is {st} — say what that means for this artifact (callouts)")
        if st == "missing":
            continue
        if not _template_regex(str(arts[art]["path"]), iid).fullmatch(str(s.get("path") or "")):
            errs.append(f"wrong-source-path: {art} lives at {arts[art]['path']}, not {s.get('path')!r}")
            continue
        got, problem = source_status(here, s)
        if problem:
            errs.append(f"unread-source: {art}: {problem}")
        elif got is not None and st != "partial" and got != st:
            errs.append(f"wrong-source-status: {art} is recorded {st}, git shows {got}")
    return errs


def gate_source_risks(gate: str, iid: str, repo: Path, instance: dict | None = None) -> tuple[list[str], list[str]]:
    """(callouts of the papers a gate signs — accepted by signing, refusals: a mandatory upstream still not
    signed). Recomputed at signing time; papers without sources add nothing."""
    risks, refuse = [], []
    c = contract()
    producers = {a: n for n, v in c["nodes"].items() for a in (v.get("produces") or [])}
    for art in (c["gates"].get(gate) or {}).get("signs") or []:
        for rel in artifact_files(art, iid, repo):
            if instance and "{contract}" in str(c["artifacts"][art]["path"]) and \
                    not _instance_match(str(c["artifacts"][art]["path"]), rel, iid, instance):
                continue
            doc = artifact_doc(repo / rel)
            mandatory = {x["artifact"] for x in (c["nodes"].get(producers.get(art, "")) or {}).get("consumes") or []
                         if x.get("mandatory")}
            for co in doc.get("callouts") or []:
                if isinstance(co, dict) and co.get("what"):
                    risks.append(f"{rel}: {co.get('source')} — {co['what']}"
                                 + (f" ({co['effect']})" if co.get("effect") else ""))
            for s in doc.get("sources") or []:
                if not isinstance(s, dict) or s.get("artifact") not in mandatory or s.get("status") == "missing" \
                        or signing_gate(str(s.get("artifact"))) == gate:  # signed by this very gate
                    continue
                got, _ = source_status(repo, s)
                if got == "unsigned":
                    refuse.append(f"unsigned-upstream: {rel} was made from {s.get('artifact')} that is not signed "
                                  f"({s.get('path')} in {s.get('repo')}) — sign it first, then this gate")
    return risks, refuse


# --- citations of papers deleted before the citing one ---------------

def _drop_node(art: str) -> str | None:
    """The node at which an artifact is dropped (its drop point's node), None when it is kept."""
    c = contract()
    d = (c["artifacts"].get(art) or {}).get("drop-at")
    return (c["drop_points"].get(d) or {}).get("node") if d else None


def outlived_by(cited: str, citing: str, kind: str) -> bool:
    """`cited` is deleted before `citing`: dropped at a node that comes before the citing artifact's drop (or the
    citing artifact is never dropped)."""
    a, b = _drop_node(cited), _drop_node(citing)
    if a is None or a == b:
        return False
    if b is None:
        return True
    from prayog import graph
    g = contract()["kind_graphs"].get(kind)
    return a in set(graph.ancestors(g, b)) if g else False


def walk_time_citations(text: str, citing: str, iid: str, kind: str) -> list[str]:
    """Paths, in the body, to papers deleted before this one (a structural fact, never a guess at prose: a
    decision's source is the manifest's source_stage + q; prose citations are the judges' to flag)."""
    c = contract()
    body = text.split("## manifest", 1)[0]
    out = []
    for art, spec in c["artifacts"].items():
        if not outlived_by(art, citing, kind):
            continue
        rx = _template_regex(str(spec["path"]), iid).pattern.lstrip("^").rstrip("$")
        hit = re.search(r"(?<![\w./-])" + rx + r"(?![\w/-])", body)
        if hit:
            out.append(f"walk-time-citation: cites {hit.group(0)!r} ({art}), which is deleted before this paper — "
                       f"cite the durable form (the decision's source_stage and q, or fold the answer in)")
    return list(dict.fromkeys(out))


def item_formats_regex(repo: Path | None = None) -> str:
    """An item id as the programme's id formats write it (the contract's item_id.formats, with the repo's
    policy.json item_ids over them), never the generic id shape: `INIT-SAP-001-CTR-02` is not an item."""
    c = contract()["item_id"]
    code = str(c["code_pattern"]).strip("^$")

    def slot(name: str) -> str:
        if name == "issue":
            return r"\d+"
        if re.fullmatch(r"n+", name):
            return r"\d{%d,}" % len(name)
        return code  # prog, repo, team, …: a code

    alts = ["".join(re.escape(p).replace(re.escape("{KIND}"), "[A-Z][A-Z0-9]*") if i % 2 == 0 else slot(p)
                    for i, p in enumerate(PLACEHOLDER.split(fmt)))
            for fmt in id_formats(id_policy(repo) if repo else {}).values()]
    return "(?:" + "|".join(alts) + ")"


def item_from_branch(branch: str, repo: Path | None = None) -> str | None:
    """The item a branch names, from the contract's branch patterns (never a hand-written shape): every branch
    kind's pattern with {kind} the contract's kinds, {id} the item id pattern, the rest any one segment part;
    the most specific pattern that matches wins."""
    c = contract()
    kinds = "|".join(re.escape(k) for k in c["kinds"])
    item = item_formats_regex(repo)
    task_fmt = str(c["ids"]["artifact"]["TSK"]["format"])
    task = "".join(re.escape(p) if i % 2 == 0 else (r"\d+" if p == "wave" else r"\d{2,}")
                   for i, p in enumerate(PLACEHOLDER.split(task_fmt)))
    ctr = next((f"{k}-\\d{{2,}}" for k, a in c["ids"]["artifact"].items() if a.get("name") == "contract"), r"(?!)")
    slot = {"kind": f"(?:{kinds})", "id": f"(?P<id>{item})", "task": f"(?:{task})", "wave": r"\d+",
            "lane": "(?:" + ("|".join(re.escape(x) for x in c["branches"].get("lanes") or []) or "(?!)") + ")",
            "contract": f"(?:{ctr.replace(chr(92)*2, chr(92))})"}
    pats = [str(v) for v in c["branches"].values() if isinstance(v, str) and "{id}" in v]
    pats += [str(r.get("default")) for r in c["branches"]["roles"].values() if "{id}" in str(r.get("default"))]
    best = None
    for pat in sorted(set(pats), key=lambda x: -len(PLACEHOLDER.sub("", x))):
        rx = "".join(re.escape(part) if i % 2 == 0 else (slot.get(part) or r"[^/]+?")
                     for i, part in enumerate(PLACEHOLDER.split(pat)))
        mm = re.fullmatch(rx, branch or "")
        if mm:
            best = mm.group("id")
            break
    return best


def lane_driver(lane: str | None, repo: Path | None = None) -> str:
    """Who drives a lane — human | agent: the repo's policy.json autonomy.authorize (governance), else the
    contract's autonomy.authorize; the lane's own key wins over '*'."""
    rules = []
    if repo is not None:
        try:
            rules.append(json.loads((repo / contract()["policy_json"]["path"]).read_text(encoding="utf-8"))
                         .get("autonomy", {}).get("authorize") or {})
        except (OSError, ValueError):
            pass
    rules.append(contract()["autonomy"].get("authorize") or {})
    for rule in rules:
        for key in (lane, "*"):
            if key and key in rule:
                return str(rule[key])
    return "human"


def docs_root(path: Path) -> Path:
    """The repo a paper under docs/ belongs to: the folder holding its docs/."""
    parts = path.resolve().parts
    return Path(*parts[:len(parts) - 1 - parts[::-1].index("docs")]) if "docs" in parts else path.resolve().parent


def answered_questions(repo: Path, iid: str) -> dict[str, dict]:
    """Every answered question of the item in this repo, across its question logs: id → fields."""
    out: dict[str, dict] = {}
    for art in contract()["artifacts"]:
        if "question" not in art:
            continue
        for rel in artifact_files(art, iid, repo):
            for q in question_blocks((repo / rel).read_text(encoding="utf-8")):
                if not blank(q["fields"].get("answer")):
                    out[q["id"]] = q["fields"]
    return out


# ------------------------------------------------------------------ the owner's decision packet
PACKET_REF = re.compile(r"^([a-z][a-z-]*) (Q\d+)$")
PACKET_HEAD = ("status", "cycle", "checked-at")
REVIEW_FROM = re.compile(r"^review [a-z-]+ \S+$")   # a review entry (gates.<gate>.review): `review <check> <ref>`


def registry_roles() -> list[str]:
    """Every role the contract names: who works (core, optional) and who signs (deciders)."""
    r = contract()["roles"]
    return [x for k in ("core", "optional", "deciders") for x in r.get(k) or []]


def role_warning(role: str, where: str) -> None:
    """A role the registry lacks is the owner's declaration all the same: warn, never refuse."""
    import difflib
    if role and role not in registry_roles():
        near = difflib.get_close_matches(role, registry_roles(), n=1)
        _WARNINGS.append(f"unknown-role: {where} names {role!r}, not a role in the registry (roles)"
                         + (f" — did you mean {near[0]}?" if near else " — add it to roles.optional if the "
                            "programme has one"))


def packet_artifacts() -> dict[str, str]:
    """gate → the artifact its owner resolves before it (gates.<gate>.packet, decision_packet)."""
    return {g: v["packet"] for g, v in contract()["gates"].items() if isinstance(v, dict) and v.get("packet")}


def node_packet(node: str) -> str | None:
    """The packet artifact this node writes (a lane judge), or None."""
    made = (contract()["nodes"].get(node) or {}).get("produces") or []
    return next((a for a in packet_artifacts().values() if a in made), None)


def packet_header(text: str) -> dict[str, str]:
    """The packet's `- status:` / `- cycle:` / `- checked-at:` lines, above its first question."""
    head = re.split(r"^##\s+Q\d+\b", body(text), maxsplit=1, flags=re.M)[0]
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"^-[ \t]*([a-z-]+):[ \t]*(.*)$", head, re.M)
            if m.group(1) in PACKET_HEAD}


def packet_cycle(header: dict) -> int:
    return int(header["cycle"]) if str(header.get("cycle", "")).isdigit() else 0


def packet_current(blocks: list[dict], cycle: int) -> list[dict]:
    """The entries of the packet's current cycle (each cycle is one round of the log)."""
    return [b for b in blocks if str(b["fields"].get("round", "")).strip() == str(cycle)]


def packet_status(blocks: list[dict], cycle: int) -> str:
    """What the current cycle's entries say: any sent back → sent-back; any unanswered → awaiting-owner."""
    cur = packet_current(blocks, cycle)
    if any(not blank(b["fields"].get("send-back")) for b in cur):
        return "sent-back"
    if any(blank(b["fields"].get("answer")) for b in cur):
        return "awaiting-owner"
    return "resolved"


def chosen_option(text: str) -> str:
    """The option letter an answer or a provisional answer leads with ('' for the owner's own words)."""
    m = re.match(r"^\**([A-E])\**(?:\b|$)", str(text or "").strip())
    return m.group(1) if m else ""


def packet_changed(entry: dict) -> bool:
    """The owner's answer is not the provisional one: another option, their own words, or a send-back."""
    f = entry["fields"]
    if not blank(f.get("send-back")):
        return True
    if blank(f.get("answer")):
        return False
    mine = chosen_option(f.get("answer"))
    return not mine or mine != chosen_option(f.get("provisional"))


def lane_answers(repo: Path, iid: str, lane: str) -> list[dict]:
    """Every answered question of the item in the lane's papers (its question logs, and the `questions` of its
    manifests — the outline's), the packet excepted: [{ref, kind, answered_by}]. The ref is `<artifact> Q<n>`."""
    packets = set(packet_artifacts().values())
    out: list[dict] = []
    for node, n in contract()["nodes"].items():
        if n.get("lane") != lane:
            continue
        for art in n.get("produces") or []:
            if art in packets or art not in contract()["artifacts"]:
                continue
            for rel in artifact_files(art, iid, repo):
                text = (repo / rel).read_text(encoding="utf-8")
                if "question" in art:
                    out += [{"ref": f"{art} {b['id']}", "kind": b["fields"].get("kind", ""),
                             "answered_by": b["fields"].get("answered-by") or "owner",
                             "waits": b["fields"].get("kind") == "assumption" and chosen_close(b) == "open"}
                            for b in question_blocks(text) if not blank(b["fields"].get("answer"))]
                    continue
                for q in artifact_doc(repo / rel).get("questions") or []:
                    if isinstance(q, dict) and isinstance(q.get("id"), str) and not blank(q.get("answer")):
                        out.append({"ref": f"{art} {q['id']}", "kind": "",
                                    "answered_by": q.get("answered_by") or "owner"})
    seen: set[str] = set()
    return [a for a in out if not (a["ref"] in seen or seen.add(a["ref"]))]


def owner_answers_owed(repo: Path, iid: str, lane: str) -> list[dict]:
    """The lane's owner decisions someone other than the owner answered (acting, policy), and the assumptions the
    owner left `open` to bring the answer later: each waits in the packet for its owner. A question with no kind is
    a challenge check's (an outline's): the owner's."""
    out = []
    for a in lane_answers(repo, iid, lane):
        dk = decision_kind(a["kind"]) or {}
        if (a["answered_by"] == "owner" and not a.get("waits")) or dk.get("escalation"):
            continue
        if not a["kind"] or dk.get("ask") in ("always", "on-fail"):
            out.append(a)
    return out


def packet_problems(path: Path, text: str, blocks: list[dict]) -> list[str]:
    """The decision packet's own rules (decision_packet): its header, every entry the owner's, owner
    decisions never batched, roots first, the cap, and the send-back limit."""
    errs: list[str] = []
    dp = contract()["decision_packet"]
    head = packet_header(text)
    cycle = packet_cycle(head)
    if head.get("status") not in vocab("packet_status") or cycle < 1 or blank(head.get("checked-at")):
        errs.append(f"bad-packet-header: the packet opens with `- status:` ({', '.join(vocab('packet_status'))}), "
                    f"`- cycle:` (1, 2, …) and `- checked-at:` (when its facts were checked)")
        return errs
    now = packet_status(blocks, cycle)
    if head["status"] != now:
        errs.append(f"packet-status-drift: status is {head['status']}, its entries say {now}")
    cur = packet_current(blocks, cycle)
    if not cur:
        errs.append(f"bad-packet-header: cycle {cycle} has no entries (each cycle is one round of the packet)")
    roots, seen_other = set(dp["roots"]), None
    for b in blocks:
        f, qid = b["fields"], b["id"]
        review = REVIEW_FROM.match(str(f.get("from", "")))   # the owner's review: asked, never answered for them
        if not review and (not PACKET_REF.match(str(f.get("from", ""))) or blank(f.get("provisional"))):
            errs.append(f"bad-packet-entry: {qid} names `from` (the question it was answered in: `<artifact> Q<n>`) "
                        f"and `provisional` (the answer given for the owner)")
        if (not blank(f.get("answer")) or not blank(f.get("send-back"))) and f.get("answered-by") != "owner":
            errs.append(f"not-owner-answer: {qid} is answered by {f.get('answered-by') or 'nobody named'}; only "
                        f"its owner answers the packet (answered-by: owner)")
        dk = decision_kind(str(f.get("kind", ""))) or {}
        if dk.get("ask") == "always" and str(f.get("blocks", "")).lower() != "true":
            errs.append(f"batched-owner-decision: {qid} is an owner decision ({f.get('kind')}); it holds the "
                        f"packet (blocks: true) and is answered on its own, never accepted with the defaults")
    for b in cur:
        if b["fields"].get("kind") in roots:
            if seen_other:
                errs.append(f"roots-not-first: {b['id']} ({b['fields'].get('kind')}) comes after {seen_other}; "
                            f"the roots ({', '.join(dp['roots'])}) are decided first")
        elif seen_other is None:
            seen_other = b["id"]
    owner_now = [b for b in cur if str(b["fields"].get("blocks", "")).lower() == "true"]
    if len(owner_now) > dp["cap"] and (not cur or cur[0]["fields"].get("kind") != "scope-change"):
        errs.append(f"packet-over-cap: {len(owner_now)} owner decisions in one packet (cap {dp['cap']}); the "
                    f"packet opens with a scope-change question recommending a smaller phase")
    if cycle > dp["send_backs"] and any(not blank(b["fields"].get("send-back")) for b in cur):
        errs.append(f"send-back-limit: cycle {cycle} is past the {dp['send_backs']} send-backs; the owner's way "
                    f"out is the loop's escalation (promote, cut to what is ready, or stop)")
    return errs


def acceptance_problems(accepted: list[dict], paper: Path | None, stage: str, answered: dict[str, dict]) -> list[str]:
    """#206 rule 3: a failing row the owner accepts is recorded as accepted, never as a pass or an override —
    it names the owner's question, answered in person (answered-by: owner), and a reason; and it is copied into
    the signed paper's callouts ({source: <stage>, ref: <row>, what, effect, accepted_by}) so it outlives the
    review the gate drops."""
    errs: list[str] = []
    refs = {str(co.get("ref")) for co in (artifact_doc(paper).get("callouts") or [] if paper and paper.is_file() else [])
            if isinstance(co, dict) and co.get("source") == stage}
    for a in accepted:
        rid, q = str(a.get("id") or a.get("row")), str(a.get("question") or a.get("q") or "")
        if q not in answered:
            errs.append(f"unanswered-acceptance: {rid} is accepted but names no answered question of its owner ({q or 'none'})")
        elif str(answered[q].get("answered-by") or "").strip() != "owner":
            errs.append(f"policy-answered-acceptance: {rid} rests on {q}, answered-by "
                        f"{answered[q].get('answered-by')!r}; only its owner accepts a failing row, in person")
        if blank(a.get("reason") or a.get("risk")):
            errs.append(f"bad-manifest: accepted {rid} needs the owner's reason")
        if rid not in refs:
            errs.append(f"uncopied-acceptance: copy accepted {rid} into {paper.name if paper else 'the signed paper'}'s "
                        f"callouts as {{source: {stage}, ref: {rid}, what, effect, accepted_by}} — the review is dropped "
                        f"at the gate, the paper is not")
    return errs


def judge_rows(m: dict, rows: tuple[str, ...], review: Path, paper_art: str, stage: str) -> tuple[dict, list[str]]:
    """A judge's rows: each PASS, FAIL or ACCEPTED (the owner accepts a failing row) with a quote; returns
    {row: verdict} and the findings, the acceptance problems included."""
    errs, got = [], {}
    for rid in rows:
        r = next((x for x in m.get("rows") or [] if isinstance(x, dict) and str(x.get("id")) == rid), {})
        if r.get("verdict") not in ("PASS", "FAIL", "ACCEPTED") or not str(r.get("quote") or "").strip():
            errs.append(f"missing-row: {rid} needs a PASS / FAIL / ACCEPTED verdict and a quote from the files")
        got[rid] = r.get("verdict")
    accepted = [x for x in m.get("rows") or [] if isinstance(x, dict) and x.get("verdict") == "ACCEPTED"]
    if accepted:
        repo = docs_root(review)
        src = next((s for s in m.get("sources") or [] if isinstance(s, dict) and s.get("artifact") == paper_art), {})
        paper = repo / str(src["path"]) if src.get("path") else None
        errs += acceptance_problems(accepted, paper, stage, answered_questions(repo, str(m.get("item") or "")))
    return got, errs


def reason_problems(m: dict, rows: tuple[str, ...]) -> list[str]:
    """A judge's recommend.reasons: each {id, text, rows} names the rows it rests on (a field, not a phrase)."""
    rs = (m.get("recommend") or {}).get("reasons")
    if not isinstance(rs, list) or not rs:
        return ["unnumbered-reasons: recommend.reasons needs [{id, text, rows}, ...]"]
    return [f"unanchored-reason: reason {r.get('id') if isinstance(r, dict) else r} names no rows "
            f"(rows: [{rows[0]}, …])" for r in rs
            if not (isinstance(r, dict) and r.get("text") and r.get("rows") and set(map(str, r["rows"])) <= set(rows))]


def judge_close(m: dict, rows: tuple[str, ...], stage: str, want: str, by: str = "the rows") -> list[str]:
    """The end every row judge shares: reasons anchored to rows, recommend.action is what the rows (and the
    judge's own extra facts: `by`) require, and the handoff carries the outcome."""
    errs = reason_problems(m, rows)
    got = (m.get("recommend") or {}).get("action")
    if got != want:
        errs.append(f"wrong-next-step: recommend.action is {got!r}; {by} require {want!r}")
    return errs + check_handoff(m, stage, (m.get("handoff") or {}).get("outcome"))


def carried_unsettled(prd_m: dict, stage: str, text: str) -> list[str]:
    """Assumptions the PM lane carried to this lane (status carried, confirm_by.stage) that its papers never name."""
    return [str(a.get("id")) for a in (prd_m or {}).get("assumptions") or []
            if isinstance(a, dict) and a.get("status") == "carried"
            and (a.get("confirm_by") or {}).get("stage") == stage
            and not re.search(rf"\b{re.escape(str(a.get('id')))}\b", text)]


def chosen_close(block: dict) -> str:
    """The close an answered assumption question chose: its option's `closes` cell, or the meta `closes:` map."""
    letter = chosen_option(block["fields"].get("answer", ""))
    cell = ((block.get("option_parts") or {}).get(letter) or {}).get("closes")
    if cell:
        return cell
    got = dict(x.strip().split("=", 1) for x in (block["fields"].get("closes") or "").split(",") if "=" in x)
    return got.get(letter, "")
