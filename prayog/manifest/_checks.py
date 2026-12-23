"""Checks every paper shares (stamp, handoff, forge block, contributors), the shared rule CLIs and the next step."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'next_step', 'run_main', '_WARNINGS', 'warnings', 'missing_fields', 'check_stamp',
    'agent_stamp_problems', 'stamp_people', 'uncredited_contributors', 'check_handoff', 'PIN_OWNED', 'check_forge',
    'FORGE_DERIVED_TARGETS', 'role_branch', 'forge_refs', 'kind_problems', 'artifact_at', 'producer_lane', 'loop_report',
    'handoff_artifact', 'handoff_line', 'ending', 'owner_decided', 'gate_main', 'role_warning',
    'version_key', 'pin_version',
]


def next_step(stage: str, outcome: str, iid: str, *, path: Path, here: Path | None = None,
              others: list[str] | None = None, notes: list[str] | None = None, questions: str = "",
              at: str | None = None) -> list[str]:
    """The run's one `Next:` line (references/next-step.md § End), from the step's handoff outcome through the
    contract: `Next: <command> in <repo> — <why>`. A chain with arrows when the outcome leads through a pull
    request and a gate. The why is the outcome, then the paper's own reason (the judge's failing rows and its
    recommend reasons), the should-fix notes and the other repos the step names. `path`: the step's paper; `here`:
    the repo the line starts in (default: the paper's); `at`: the workflow stage the step ran in
    (steps.<step>.stages).
    """
    c = pm.contract()
    nodes = c["nodes"]
    here = here or pm.docs_root(path)
    target = pm.outcome_target(stage, outcome, at) if stage in c["skills"] else \
        (nodes.get(stage, {}).get("outcomes") or {}).get(outcome)
    if target == "stop" and outcome == "pass":   # the step's own hop ends here; the item goes on in its kind graph
        target = _graph_next(stage, at, iid, here) or target
    chain: list[str] = ["/sync-board"] if ((nodes.get(stage) or {}).get("forge") or {}).get("sync_board") else []
    runs_in, judged = here.name, False
    while target and len(chain) < 6:
        node = nodes.get(target, {})
        kind = node.get("type")
        if target == stage:
            chain = [f"answer the blocking questions in {questions or 'questions.md'}, then /{stage} {iid}"]
            break
        if kind == "skill":
            word = _target_stage(stage, at, outcome, target)
            if not [x for x in chain if x != "/sync-board"]:
                runs_in = _runs_in(target, here)
                judged = any(lane.get("judge") == target for lane in c["lanes"].values())
            chain.append(f"/{target} {iid}" + (f" {word}" if word else ""))
            break
        if kind == "external-action":
            chain += ["/commit-workspace", "/open-pr"]
        elif kind == "gate":
            chain.append(f"{node.get('decider')} approves the {target} pull request")
        if (node.get("forge") or {}).get("sync_board"):
            chain.append("/sync-board")
        elif kind == "stop":
            chain = [f"nothing for {iid}"]
            break
        target = (node.get("outcomes") or {}).get("pass")
    chain = chain or [f"nothing for {iid}"]
    line = chain[0] + f" in {runs_in}" + (", in a new chat or a sub-agent given only the files" if judged else "")
    line += "".join(f" → {x}" for x in chain[1:])
    reason = paper_reason(path, outcome)
    why = [f"/{stage}" + (f" {at}" if at else "") + f" {outcome}" + (f": {reason}" if reason else "")]
    why += list(notes or [])
    why += [f"also /ground-solution {iid} in {', '.join(others)}"] if others else []
    return ["Next: " + line + " — " + "; ".join(why)]


def _graph_next(stage: str, at: str | None, iid: str, here: Path) -> str | None:
    """The skill after this step in the item's kind graph (workflow.yaml `next`), for a step whose own outcomes end
    its hop (triage: pass → stop): the order is the workflow's, never inferred from the item's state."""
    from prayog import graph
    kind = pm.resolve_kind(here, iid)[0]
    blocks = pm.contract()["kind_graphs"].get(kind or "")
    me = f"{stage}@{at}" if at else stage
    b = next((x for x in graph.flat(blocks or []) if graph.node_name(x) == me), None)
    return graph.skill_of(str(b["next"])) if b and b.get("next") else None


def _target_stage(stage: str, at: str | None, outcome: str, target: str) -> str | None:
    """The stage word a handed-forward command carries (/write-prd {id} promote): the kind graph's next node after
    the step's own, when it is a later stage of the target skill. A send-back (findings) runs the target at its own
    first stage, as the skill picks it."""
    if outcome == pm.handoff_outcome("review_outcome", "findings"):
        return None
    from prayog import graph
    me = f"{stage}@{at}" if at else stage
    for blocks in pm.contract()["kind_graphs"].values():
        flat = graph.flat(blocks)
        b = next((x for x in flat if graph.node_name(x) == me), None)
        skill, _, st = str((b or {}).get("next") or "").partition("@")
        if skill == target and st:
            first = next(x.get("stage") for x in flat if x.get("skill") == target)
            return st if st != first else None
    return None


def _runs_in(node: str, here: Path) -> str:
    """The repo a step runs in: the meta or the solution-design repo for a step of that role's profile
    (role_profiles), when it is cloned beside this one; else this repo."""
    prof = (pm.contract()["nodes"].get(node) or {}).get("profile")
    role = next((r for r, q in pm.contract()["role_profiles"].items() if q == prof), None)
    home = None
    if role == "meta":
        home = pm.programme_meta(here)
    elif role == pm.DESIGN_ROLE:
        try:
            home = pm.design_repo(here)
        except pm.DesignRepoError:
            home = None
    return (home or here).name


def paper_reason(path: Path, outcome: str, n: int = 200) -> str:
    """The paper's own one-line reason for its outcome: a judge's failing rows when it sends the work back, then
    its recommend reasons; '' when the paper gives none."""
    doc = pm.artifact_doc(path) if path.is_file() else {}
    failing = []
    if outcome != "pass":
        failing = [f"candidate {c.get('n')} {rid}" for c in doc.get("candidates") or [] if isinstance(c, dict)
                   for rid, row in (c.get("rows") or {}).items()
                   if isinstance(row, dict) and row.get("verdict") == "FAIL"]
        rows = doc.get("rows") if isinstance(doc.get("rows"), dict) else {}
        failing += [rid for rid, row in rows.items() if isinstance(row, dict) and row.get("verdict") == "FAIL"]
    reasons = [" ".join(str(r["text"]).split()) for r in ((doc.get("recommend") or {}).get("reasons") or [])
               if isinstance(r, dict) and r.get("text")]
    text = "; ".join(([f"failing {', '.join(failing)}"] if failing else []) + reasons)
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + " …"


def run_main(argv: list[str], lint, doc: str, after_pass=None) -> int:
    """Shared validator CLI: PASS / FAIL per file; on PASS of one file, the NEXT block."""
    import sys
    if len(argv) < 2 or any(a in ("-h", "--help") for a in argv[1:]):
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
    if not bad and after_pass and len(argv) == 2:   # the next step is prayog check's, never a lint's
        print()
        print("\n".join(ln for ln in after_pass(Path(argv[1])) if not ln.startswith("Next:")))
    sys.stdout.flush()
    return 1 if bad else 0


_WARNINGS: list[str] = []


def warnings() -> list[str]:
    """The warnings the validators raised since the last call (and clears them)."""
    out = list(dict.fromkeys(_WARNINGS))
    _WARNINGS.clear()
    return out


def missing_fields(record: str, m: dict, fm: dict) -> list[str]:
    """The records.<record> fields missing from manifest m."""
    return [f for f in pm.contract()["records"][record] if f not in m]


def version_key(version: str) -> tuple | None:
    """A prayog version's order (3.0.0-rc.9 < 3.0.0-rc.9.1 < 3.0.0-rc.10 < 3.0.0), or None when it is not one."""
    m = re.match(r"^(\d+)\.(\d+)\.(\d+)(?:-rc\.(\d+)(?:\.(\d+))?)?$", str(version).strip().strip('"'))
    if not m:
        return None
    major, minor, patch, rc, lane = m.groups()
    return (int(major), int(minor), int(patch), 0 if rc else 1, int(rc or 0), int(lane or 0))


_PIN: list[str] = []


def pin_version() -> str:
    """This pin's prayog version: the newest of VERSION and its skills' skill-version (the unreleased next one)."""
    if not _PIN:
        found = [(pm.ROOT / "VERSION").read_text(encoding="utf-8").strip()]
        for md in pm.ROOT.glob("skills/**/SKILL.md"):
            m = re.search(r"^\| skill-version \| (\S+) \|$", md.read_text(encoding="utf-8"), re.M)
            found += [m.group(1)] if m else []
        _PIN.append(max((v for v in found if version_key(v)), key=version_key))
    return _PIN[0]


def newer_paper(fm: dict[str, str]) -> list[str]:
    """A paper a newer prayog wrote: this pin cannot judge rules it does not know."""
    mine, theirs = pin_version(), str(fm.get("skill-version") or "").strip().strip('"')
    major = int(re.sub(r"\D", "", str(pm.contract()["contract"])) or 0)
    contract = str(fm.get("contract-version") or "").strip().strip('"')
    if contract.isdigit() and int(contract) > major:
        return [f"newer-paper: written under contract v{contract}; this repo's prayog-skills pin speaks v{major} — "
                f"raise this repo's pin to a release of contract v{contract}"]
    if version_key(theirs) and version_key(theirs) > version_key(mine):
        return [f"newer-paper: written by prayog-skills {theirs}; this repo's pin is {mine} — raise this repo's "
                f"pin to {theirs} or later, then run this again"]
    return []


def check_stamp(fm: dict[str, str], skill: str) -> list[str]:
    """The artifact's stamp names this skill and its lane from the contract; a newer prayog's paper is refused."""
    errs = newer_paper(fm)
    empty = [f for f in pm.contract()["stamp_fields"] if f in fm and not str(fm[f]).strip().strip('"')]
    if empty:
        errs.append(f"bad-stamp: {', '.join(empty)} empty — the stamp names each (prayog stamp "
                    f"fills them from the session and the repo)")
    if fm.get("skill") != skill:
        errs.append(f"bad-stamp-lane: stamp skill {fm.get('skill')!r} is not {skill}")
    want = pm.lane_of(skill)
    if fm.get("lane") != want:
        errs.append(f"bad-stamp-lane: stamp lane {fm.get('lane')!r}; {skill} is in lane {want!r}")
    act = pm.contract()["stamp_acts"].get(skill)
    if fm.get("act") and fm["act"] != act:
        errs.append(f"bad-stamp: act {fm['act']!r}; {skill} records the act {act!r} (stamp.acts)")
    if fm.get("actor-type") and fm["actor-type"] not in pm.contract()["autonomy"]["values"]:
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
    raw = fm.get(pm.contract()["stamp_contributor_field"])
    names = raw if isinstance(raw, list) else str(raw or "").strip().strip("[]").split(",")
    return out | {str(n).strip().strip("'\"").lower() for n in names if str(n).strip().strip("'\"")}


def _commit_identities(repo: Path, path: Path) -> list[tuple[str, set[str]]]:
    """Each identity git shows committed to a paper: (the name shown, every name it may go by — its author name,
    its GitHub login from a noreply email, and its email's local part)."""
    r = subprocess.run(["git", "-C", str(repo), "log", "--format=%an%x00%ae", "--", str(path)],
                       capture_output=True, text=True)
    out: dict[str, set[str]] = {}
    for line in r.stdout.splitlines() if r.returncode == 0 else []:
        name, _, email = line.partition("\x00")
        local = email.split("@", 1)[0]
        login = local.split("+", 1)[-1] if email.endswith("@users.noreply.github.com") else ""
        shown = (login or name).strip().lower()
        if shown:
            out.setdefault(shown, set()).update(x.strip().lower() for x in (name, login, local) if x.strip())
    return list(out.items())


def uncredited_contributors(repo: Path, path: Path, fm: dict) -> set[str]:
    """Who committed to the paper and is not in its stamp: a commit identity that goes by any name the stamp
    holds (stamp_people) is credited — the person an agent worked for commits under their own git name."""
    people = stamp_people(fm)
    return {shown for shown, names in _commit_identities(repo, path) if not names & people}


def check_handoff(m: dict, skill: str, outcome: str | None = None, stage: str | None = None) -> list[str]:
    """The handoff is {stage, outcome} (+ forge at a pull-request step). Where the outcome leads is the
    contract's (steps.<step>.outcomes; at a workflow stage, steps.<step>.stages.<stage>), derived — a skill need
    not name it; a `next` it writes must agree."""
    h = m.get("handoff")
    if not isinstance(h, dict):
        return ["bad-handoff: manifest has no handoff {stage, outcome}"]
    errs = []
    if h.get("stage") != skill:
        errs.append(f"bad-handoff: stage {h.get('stage')!r} is not {skill}")
    if outcome is not None and h.get("outcome") != outcome:
        errs.append(f"bad-handoff: outcome {h.get('outcome')!r}; the artifact says {outcome!r}")
    target = pm.outcome_target(skill, h.get("outcome", ""), stage)
    if target is None:
        errs.append(f"bad-handoff: {skill} has no outcome {h.get('outcome')!r} in the workflow"
                    + (f" at stage {stage}" if stage else ""))
    elif "next" in h:
        errs.append(f"bad-handoff: leave next out — where {skill}/{h.get('outcome')} leads ({target}) is the "
                    f"contract's, derived")
    if target:
        errs += check_forge(h, baton_target(target))
    return errs


def baton_target(target: str) -> str:
    """The step a handoff's forge baton serves: the target itself, or — past an owner's resolve step whose pass
    opens a pull request (resolve-spec: its packet keeps no manifest) — that pull-request step."""
    node = pm.contract()["nodes"].get(target) or {}
    after = (node.get("outcomes") or {}).get("pass")
    if node.get("handoff_from") in pm.packet_artifacts().values() and \
            (pm.contract()["nodes"].get(after) or {}).get("type") == "external-action":
        return after
    return target


PIN_OWNED = ("action", "draft", "labels")


def check_forge(h: dict, target: str) -> list[str]:
    """At a pull-request step the manifest's handoff carries the forge baton
    (references/next-step.md): every slot the pin requires, `body-from` and
    `includable`, every placeholder filled; the pin owns action, draft and labels."""
    node = pm.contract()["nodes"].get(target) or {}
    if node.get("type") != "external-action":
        return ["bad-forge: handoff.forge only at a pull-request step"] if "forge" in h else []
    f = h.get("forge")
    if not isinstance(f, dict):
        return [f"bad-forge: handoff.next is {target}; the manifest's handoff carries forge "
                f"{{title, body-from, includable}} (references/next-step.md)"]
    need = list((node.get("forge") or {}).get("requires") or []) + ["body-from"]
    errs = [f"bad-forge: forge.{k} is missing" for k in need if not isinstance(f.get(k), str) or pm.blank(f.get(k))]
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
    c = pm.contract()
    out = set()
    for n, v in c["nodes"].items():
        gate = (v.get("outcomes") or {}).get("pass") if v.get("type") == "external-action" else None
        merge = (c["gates"].get(gate) or {}).get("merge") if gate else None
        if merge and merge["from"] in ("lane", "contract_lane"):
            out.add(n)
    return out


def role_branch(role: str, repo: Path | None = None) -> str:
    """A branch role's name: the programme's (.prayog/programme.json branches, in the meta repo beside), else the
    contract's default."""
    from prayog.manifest._programme import programme, programme_meta
    default = str(pm.contract()["branches"]["roles"][role]["default"])
    named = (programme(programme_meta(repo)).get("branches") or {}) if repo is not None else {}
    return str(named.get(role) or default)


def forge_refs(stage: str, outcome: str, iid: str, kind: str, values: dict | None = None,
               repo: Path | None = None) -> tuple[str | None, str | None]:
    """(head, base) of the pull request a step's outcome leads to, from the contract: the gate it reaches, that
    gate's merge route (from a branch kind into a role) and the branch patterns. (None, None) when the outcome
    is not a pull request or a placeholder has no value."""
    c = pm.contract()
    target = pm.outcome_target(stage, outcome)
    gate = ((c["nodes"].get(target) or {}).get("outcomes") or {}).get("pass") if target else None
    merge = (c["gates"].get(gate) or {}).get("merge") if gate else None
    if not merge:
        return None, None
    vals = {"kind": kind, "id": iid, **({"lane": merge["lane"]} if merge.get("lane") else {}), **(values or {})}
    head = pm.PLACEHOLDER.sub(lambda m: str(vals.get(m.group(1), "{" + m.group(1) + "}")), str(c["branches"][merge["from"]]))
    base = role_branch(merge["into"], repo) if merge["into"] in c["branches"]["roles"] else None
    return (None, None) if "{" in head else (head, base)


def _includable_problems(h: dict, target: str, f: dict) -> list[str]:
    """`includable` carries what the step produced, plus earlier artifacts the gate this pull
    request leads to reads and drops (references/manifest-core.md § includable)."""
    c = pm.contract()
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


def kind_problems(kind: str, lane: str) -> list[str]:
    """A question's decision kind is a contract kind its asker's lane may ask: its own
    lane's kinds, and product (pm) kinds from a downstream lane."""
    lanes = pm.contract()["decision_kinds_lanes"]
    if kind not in lanes:
        return [f"bad-kind: {kind!r} is not a decision kind ({', '.join(sorted(lanes))})"]
    if lanes[kind] != lane and not (lanes[kind] == "pm" and lane != "pm"):
        return [f"bad-kind: the {lane} lane does not ask {kind!r} (a {lanes[kind]} decision)"]
    return []


def artifact_at(path: Path) -> str | None:
    """The contract artifact whose path pattern a file's path ends with (any item id), or None. Of several, the
    most specific (the most literal characters): `docs/solution/{id}-review.md` over `docs/solution/{id}.md`."""
    parts = path.resolve().parts
    hits = []
    for name, a in pm.contract()["artifacts"].items():
        tpl = str(a["path"]).rstrip("/")
        if "/" not in tpl:
            continue
        pat = re.compile(pm.PLACEHOLDER.sub("[^/]+", re.escape(tpl).replace(r"\{", "{").replace(r"\}", "}")))
        if any(pat.fullmatch("/".join(parts[i:])) for i in range(len(parts))):
            hits.append((len(pm.PLACEHOLDER.sub("", tpl)), name))
    return max(hits)[1] if hits else None


def loop_report(log: Path, node: str) -> dict:
    """The manifest of the report a loop's judge writes (the node's handoff_from) for the item whose question log
    this is: same repo, same item id. {} when there is none yet."""
    art, rep = artifact_at(log), handoff_artifact(node, "pass")
    arts = pm.contract()["artifacts"]
    if not art or not isinstance(rep, str) or rep not in arts:
        return {}
    tpl, rtpl = str(arts[art]["path"]), str(arts[rep]["path"])
    if not set(pm.PLACEHOLDER.findall(rtpl)) <= set(pm.PLACEHOLDER.findall(tpl)):
        return {}
    pat = pm.PLACEHOLDER.sub(lambda x: f"(?P<{x.group(1)}>[^/]+)", re.escape(tpl).replace(r"\{", "{").replace(r"\}", "}"))
    hit = re.search(r"(?:^|/)" + pat + "$", log.resolve().as_posix())
    if not hit:
        return {}
    root = log.resolve().as_posix()[:hit.start() + (1 if hit.group(0).startswith("/") else 0)]
    return pm.artifact_doc(Path(root) / pm.PLACEHOLDER.sub(lambda x: hit.group(x.group(1)), rtpl))


def producer_lane(path: Path) -> str | None:
    """The lane of the skill that produces the artifact at this path (lock skills.<s>.produces)."""
    art = artifact_at(path)
    return next((v.get("lane") for v in pm.contract()["skills"].values() if art and art in (v.get("produces") or [])), None)


def handoff_artifact(skill: str, outcome: str) -> str | None:
    """The artifact whose manifest carries this step's handoff (workflow handoff_from)."""
    hf = (pm.contract()["nodes"].get(skill) or {}).get("handoff_from")
    return hf.get(outcome) if isinstance(hf, dict) else hf


def handoff_line(skill: str, outcome: str, path: Path) -> list[str]:
    art = handoff_artifact(skill, outcome)
    return [f"Handoff: {path} (manifest; {art})"] if art else []


def _artifact_of(path: str, iid: str) -> str | None:
    for name, a in pm.contract()["artifacts"].items():
        pat = re.escape(str(a["path"])).replace(re.escape("{id}"), re.escape(iid))
        pat = re.sub(r"\\\{[a-z_]+\\\}", "[^/]+", pat)
        if re.fullmatch(pat.rstrip("/") + "/?", path.rstrip("/")) or path.rstrip("/") + "/" == str(a["path"]).replace("{id}", iid):
            return name
    return None


def ending(path: Path, skill: str, iid: str, stage: str | None = None) -> list[str]:
    """The run ending (references/next-step.md) from the validated manifest's handoff outcome (at the workflow
    stage the step ran in, for a staged step)."""
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    outcome = str((m.get("handoff") or {}).get("outcome") or "pass")
    return next_step(skill, outcome, iid, path=path, at=stage) + handoff_line(skill, outcome, path)


def owner_decided(decision: dict | None, answered_by: dict[str, str] | None = None) -> bool:
    """A decision the owner made: answered through a question, the owner's answer in the decision packet
    (`owner`, its q the packet's), or the PM's promote.

    `grounding` is the PM's answer to a question a service's /ground-solution raised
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
    return decision.get("source_stage") in ("outline", "readiness", "owner") \
        and isinstance(decision.get("q"), str) and bool(pm.QID.match(decision["q"]))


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
    served = [g for g, v in pm.gates().items() if v.get("script") == module.removeprefix("prayog.rules.")]
    gate = opts.get("--gate") or (served[0] if len(served) == 1 else None)
    if len(args) != 2 or gate not in served:
        print(doc)
        return 2
    repo, iid = Path(args[0]).resolve(), args[1]
    tmp = None
    try:
        if opts.get("--ref"):
            repo, tmp = pm.tree_at(repo, opts["--ref"])
        kind, refuse = pm.resolve_kind(repo, iid, opts.get("--kind"))
        mod = pm.gate_script(gate)
        drops = []
        key = pm.gates()[gate].get("instance")
        instance = None
        if key:
            from prayog.commands import check
            val = opts.get(f"--{key}") or check._from_branch(Path(args[0]).resolve(), iid, key)
            if not val:
                refuse.append(f"which-{key}: the {gate} gate is per {key} — pass --{key} <id>, or run on its "
                              f"branch ({pm.contract()['branches'].get(key + '_lane', '')})")
            instance = {key: val} if val else None
        if kind and (instance or not key):
            import inspect
            per = instance and "instance" in inspect.signature(mod.gate).parameters
            refuse += mod.gate(iid, kind, repo, gate, instance=instance) if per else mod.gate(iid, kind, repo, gate)
            source_risks = pm.gate_callouts(gate, iid, repo, instance)  # references/sources.md
            from prayog.item_facts import ItemFacts
            refuse += pm.gate_upstream_refusals(gate, iid, repo, kind, ItemFacts(repo, iid).holds, instance)
            drops, unconfined = pm.gate_drops(gate, iid, kind, repo, instance)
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


def role_warning(role: str, where: str) -> None:
    """A role the registry lacks is the owner's declaration all the same: warn, never refuse."""
    import difflib
    if role and role not in pm.registry_roles():
        near = difflib.get_close_matches(role, pm.registry_roles(), n=1)
        _WARNINGS.append(f"unknown-role: {where} names {role!r}, not a role in the registry (roles)"
                         + (f" — did you mean {near[0]}?" if near else " — add it to roles.optional if the "
                            "programme has one"))
