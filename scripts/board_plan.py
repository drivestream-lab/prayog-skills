#!/usr/bin/env python3
"""Plan the board projection for one work item (references: delivery-contract.yaml `board`).

Usage: board_plan.py --id ID --kind KIND --intake owner/name --facts FACTS.json
                     [--prd META/docs/prd/ID.md]
                     [--manifest SVC/docs/spec/ID/manifest.yaml --repo owner/name ...]
                     [--manifest SVC/docs/spec/ID/tasks --repo owner/name ...]
                     [--flow FLOW]

The board is a one-way projection of validated artifacts and forge facts.
Every ticket type is read from the lock's `board.tickets`; this script names
none. A type's declaration says everything:

  source      `intake`: one ticket per item, in the repo that holds the
              intake issue (`--intake`: the repo whose issue carries the
              board marker; meta for an initiative, the service repo a daily
              kind was filed on).
              `work-manifest`: one ticket per manifest entry, per repo. The
              first such type under a non-manifest parent takes the
              manifest's top-level list (`work`); its child type takes the
              first list of objects inside each entry (`tasks`), and so on.
              For a kind whose path writes no work-manifest (a chore),
              `--manifest` names the repo's task records directory
              (`docs/spec/ID/tasks`) instead: the waves and tasks come from
              the records (each record's task id and wave; the title is the
              first line of its `built` section), as close-wave reads them.
              After the integrate drop, read that directory at the integrate
              pull request's facts-head (e.g. a `git worktree` of it).
  key, title  formats; placeholders `{id}`, `{kind}`, `{repo}` (repository
              name without the owner), `{title}` (the entry's, or the live
              PRD's for an intake ticket), `{<type>}` for the type and every
              ancestor (the entry's `id`, else its first scalar field), and
              the entry's other scalar fields (`{path}`).
  parent      the type it hangs under (a GitHub sub-issue of that ticket).
  adopt       the ticket is an existing issue (the intake issue, whose key
              marker triage wrote): never created, its body left as written.
  labels      formats with `{kind}`.
  body        the body lists the ticket's children with their state and
              attributes, under a progress line that calls them by this name.
  link        the forge object the ticket links to (facts `link`).
  attributes  facts the ticket shows, each from the source label
              `{type}/{attribute}` in the label registry (who and when).

Each created ticket's body carries the contract's `board.marker` (`<!-- prayog-board: KEY -->`); a re-run
finds the ticket by that marker and never duplicates it.

FACTS.json is what has happened on the forge (sync-board gathers it):
  {"reached": [step…],               item-level steps (triage-item, prd, release, closure)
   "repos": {"owner/name": [step…]}, steps signed in that repo (spec, integrate)
   "tickets": {KEY: {"reached": [step…],                 steps of that ticket
                     "link": {number, url, state},       when its type declares `link`
                     "<attribute>": {actor, actor-type, at}}},
   "hold": bool, "stopped": bool,    the item carries the hold label; the owner chose stop
   "stops": [stop record…]}          `records.<board.blocked_by>`; open on this item → blocked

States: only steps on the kind's path (`kind_graphs.<kind>`, plus the forge
actions its steps lead to) count. A ticket takes the state of the latest
reached step in `board.derive.<type>`, counting its repo's steps, its own and
its descendants'. A root ticket counts the item steps and every repo's steps,
and is done at `kind_flows.<kind>.done_at` (a per-repo step once every repo
reached it). On a shortcut flow a ticket whose children are all done is done.
Overlays: `stopped` stops every ticket not done; an open stop record shows
every open ticket as `stops.board_state`; `hold` marks every ticket `held`
(sync-board writes nothing for a held item).

Prints JSON {"schema_version": 2, "id", "kind", "flow", "held", "repos":
{owner/name: [key…]}, "tickets": [{key, kind, repo_role, repo, adopt, title,
body, labels, parent, state, closed, held, link, attributes, progress}]} on
stdout (parents before children) — a supported, versioned interface
(docs/README.md § Board plan). Exit 0, or 1 with findings:
  bad-source   a task records directory for a kind whose path writes a work-manifest, or
               one with no record of this item;
               the PRD is another item's (only its id and title are read: a merged PRD is
               never re-linted for the board); a work-manifest fails spec_lint
               (before the spec gate) or is not this item's signed manifest (after it);
               an unknown kind. A rule newer than the source's stamp skill-version
               (contract stamp.since) only WARNs, on stderr: a skill bump never
               fails an already-merged source
  bad-facts    a fact names an unknown step or ticket key, an attribute lacks actor/at,
               or a stop record lacks a field
  no-ticket    a repo reached a step that creates manifest tickets but no work-manifest was given
Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import re
import string
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SCHEMA_VERSION = 2  # the output is a supported interface for walkers (docs/README.md § Board plan)
DONE, STOPPED = "done", "stopped"  # the board.states the overlays name; plan() checks them against the lock
INTAKE, MANIFEST = "intake", "work-manifest"  # the ticket sources this script can read


def _title(prd: Path, iid: str) -> str:
    text = prd.read_text(encoding="utf-8")
    m = re.search(r"^#\s+(.+)$", text, re.M)
    head = (m.group(1).strip() if m else "").removeprefix(iid).strip(" :—-")
    if head:
        return head
    summary = pm.sections(text).get("summary", "")
    first = re.split(r"(?<=[.!?])\s", " ".join(summary.split()), maxsplit=1)[0]
    return re.sub(r"\s*\([A-Z]{3}-\d{2}(?:,\s*[A-Z]{3}-\d{2})*\)", "", first)[:80] or iid


def kind_path(c: dict, kind: str) -> set[str]:
    """Skills and gates on the kind's graph, plus the forge actions those steps lead to."""
    on: set[str] = set()

    def walk(blocks) -> None:
        for b in blocks or []:
            if isinstance(b, dict):
                on.add(b.get("skill") or b.get("id"))
                walk(b.get("body"))
    walk(c["kind_graphs"].get(kind))
    nodes = c["nodes"]
    on |= {t for n in list(on) for t in ((nodes.get(n) or {}).get("outcomes") or {}).values()
           if (nodes.get(t) or {}).get("type") == "external-action"}
    return on - {None}


def _derive(order: dict, reached: set[str]) -> str:
    state = ""
    for step, st in order.items():
        if step in reached:
            state = st
    return state


def _children(entry: dict) -> list[dict]:
    """The first list of objects inside a manifest entry (or the manifest itself)."""
    for v in entry.values():
        if isinstance(v, list) and v and all(isinstance(x, dict) for x in v):
            return v
    return []


def _ident(entry: dict):
    """A manifest entry's identifier: its `id`, else its first scalar field (a wave's number)."""
    if "id" in entry:
        return entry["id"]
    return next((v for v in entry.values() if isinstance(v, (str, int))), None)


def _fmt(fmt: str, values: dict) -> str:
    return string.Formatter().vformat(fmt, (), values)


def _entry_line(e: dict) -> str:
    parts = []
    if e.get("implements"):
        parts.append(f"implements {', '.join(e['implements'])}")
    ex = e.get("exit") or {}
    if ex.get("criteria"):
        parts.append(f"exit: {'; '.join(ex['criteria'])}")
    if ex.get("proof"):
        parts.append(f"proof: {ex['proof'].get('kind', '')} `{ex['proof'].get('command', '')}`")
    return "; ".join(parts)


def _manifest(mpath: Path, iid: str) -> tuple[dict | None, str | None]:
    import spec_lint
    wm, why = pm.json_doc(mpath)
    if (mpath.parent.parent.parent / "grounding" / iid / "report.md").is_file():  # before the spec gate
        serrs = spec_lint.lint(mpath.parent / "spec.md")
        if serrs:
            return None, f"bad-source: {mpath.parent / 'spec.md'} fails spec_lint ({serrs[0]})"
        return wm, None
    tasks = [t.get("id") for w in (wm or {}).get("work") or [] for t in w.get("tasks") or []]
    if wm is None or wm.get("initiative") != iid or not tasks or not all(pm.TASK_ID.match(str(t)) for t in tasks):
        return None, f"bad-source: {mpath} is not {iid}'s work-manifest ({why or 'initiative or task ids'})"
    return wm, None


def _records(tasks_dir: Path, iid: str, kind: str) -> tuple[dict | None, str | None]:
    """A work-manifest-shaped plan ({work: [{number, tasks: [{id, title}]}]}) from the item's task records,
    for a kind whose path writes no work-manifest."""
    if pm.produces_on_path(kind, "work-manifest"):
        return None, (f"bad-source: {tasks_dir} is a task records directory, but the {kind} path writes a "
                      f"work-manifest — give --manifest <repo>/docs/spec/{iid}/manifest.yaml")
    waves: dict[int, list[dict]] = {}
    for rec in sorted(tasks_dir.glob("*.md")):
        m = pm.TASK_ID.match(rec.stem)
        doc = pm.manifest(rec.read_text(encoding="utf-8"))[0] if m else None
        if not m or not isinstance(doc, dict) or doc.get("task") != rec.stem or iid not in str(doc.get("branch", "")):
            continue
        built = pm.sections(rec.read_text(encoding="utf-8")).get("built", "").strip().splitlines()
        waves.setdefault(int(m.group(1)), []).append({"id": rec.stem, "title": (built[0].strip() if built else "")[:80]})
    if not waves:
        return None, f"bad-source: {tasks_dir} holds no task record of {iid} (docs/spec/{iid}/tasks/TSK-W<n>-<nn>.md)"
    # the work-manifest's shape (an entry's identifier is its first scalar field; its children its first list)
    return {"work": [{"number": n, "tasks": ts} for n, ts in sorted(waves.items())]}, None


class _Planner:
    def __init__(self, c: dict, iid: str, kind: str, intake: str, facts: dict, title: str | None,
                 manifests: dict[str, dict], path: set[str]) -> None:
        self.c, self.iid, self.kind, self.intake, self.facts = c, iid, kind, intake, facts
        self.title, self.manifests, self.path = title, manifests, path
        self.shortcut = False
        b = c["board"]
        self.types, self.derive, self.closed = b["tickets"], b["derive"], set(b["closed"])
        self.done_at = (c["kind_flows"].get(kind) or {}).get("done_at")
        self.repos_f = {r: set(s or []) & path for r, s in (facts.get("repos") or {}).items()}
        self.tickets_f = facts.get("tickets") or {}
        self.labels = {lab["name"] for lab in c["labels"]}
        self.held = bool(facts.get("hold"))
        self.out: list[dict] = []

    def children_of(self, t: str | None) -> list[str]:
        return [k for k, v in self.types.items() if v.get("parent") == t]

    def attr_labels(self, t: str) -> dict[str, str]:
        got = {a: f"{t}/{a}" for a in self.types[t].get("attributes") or []}
        for name in got.values():
            if name not in self.labels:
                raise SystemExit(f"board_plan: lock labels lack {name} for board.tickets.{t}.attributes")
        return got

    def instances(self, t: str, parent: dict | None) -> list[dict]:
        """[{repo, entry, values}] for type t under the parent instance."""
        src = self.types[t].get("source")
        base = {"id": self.iid, "kind": self.kind}
        if src == INTAKE:
            return [{"repo": self.intake, "entry": None, "values": base | {"title": self.title}}]
        if src != MANIFEST:
            raise SystemExit(f"board_plan: board.tickets.{t}.source {src!r} is not one this script reads")
        if parent is None or parent["entry"] is None:  # first manifest type: each repo's top-level list
            pairs = [(repo, e, base | {"repo": repo.split("/")[-1]})
                     for repo, wm in self.manifests.items() for e in _children(wm)]
        else:
            pairs = [(parent["repo"], e, parent["values"]) for e in _children(parent["entry"])]
        return [{"repo": repo, "entry": e,
                 "values": {k: v for k, v in e.items() if isinstance(v, (str, int))} | vals
                 | {t: _ident(e), "title": e.get("title", "")}} for repo, e, vals in pairs]

    def build(self, t: str, inst: dict, parent_key: str | None) -> dict:
        """Plan one ticket and its subtree; returns {key, state, reached, attrs, row}."""
        spec = self.types[t]
        key = _fmt(spec["key"], inst["values"])
        mine = self.tickets_f.get(key) or {}
        root = inst["entry"] is None
        if root:
            reached = set(self.facts.get("reached") or []) & self.path
            for steps in self.repos_f.values():
                reached |= steps - {self.done_at}
            if self.repos_f and all(self.done_at in s for s in self.repos_f.values()):
                reached.add(self.done_at)
        else:
            reached = set(self.repos_f.get(inst["repo"]) or set())
        reached |= set(mine.get("reached") or []) & self.path
        slot = len(self.out)
        kids = [self.build(ct, ci, key) for ct in self.children_of(t) for ci in self.instances(ct, inst)]
        for k in kids:
            reached |= k["reached"]
        state = DONE if root and self.done_at in reached else _derive(self.derive.get(t) or {}, reached)
        if not root and self.shortcut and kids and all(k["state"] == DONE for k in kids):
            state = DONE
        attrs = {a: (dict(mine[a], label=lab) if mine.get(a) else None) for a, lab in self.attr_labels(t).items()}
        link = {"type": spec["link"], **mine["link"]} if spec.get("link") and mine.get("link") else None
        progress = None
        listed = kids
        if kids:
            progress = {"total": len(listed), "done": sum(k["state"] == DONE for k in listed)}
            for a in {a for k in listed for a in k["attrs"]}:
                progress[a] = sum(bool(k["attrs"].get(a)) for k in listed)
        body = None
        if not spec.get("adopt"):
            lines = [pm.contract()["board"]["marker"].format(key=key)]
            if inst["entry"] is not None and _entry_line(inst["entry"]):
                lines.append(_entry_line(inst["entry"]))
            if link:
                lines.append(f"{link['type']}: {link.get('url')}")
            lines += [f"{a}: {v['actor']} ({v.get('actor-type', 'human')}) at {v['at']} — `{v['label']}`"
                      for a, v in attrs.items() if v]
            if spec.get("body") and progress:
                extra = "".join(f", {progress[a]} {a}" for a in progress if a not in ("total", "done"))
                lines.append(f"{progress['done']} of {progress['total']} {spec['body']} done{extra}.")
                lines += [k["row"] for k in listed]
            body = "\n".join(lines)
        if state:
            self.out.insert(slot, {
                "key": key, "kind": t, "repo_role": spec.get("repo_role"), "repo": inst["repo"],
                "adopt": spec.get("adopt"),
                "title": None if inst["values"].get("title") is None else _fmt(spec["title"], inst["values"]),
                "body": body, "labels": [_fmt(x, inst["values"]) for x in spec.get("labels") or []],
                "parent": parent_key, "state": state, "closed": state in self.closed, "held": self.held,
                "link": link, "attributes": attrs or None, "progress": progress})
        got = [a for a, v in attrs.items() if v]
        row = (f"- **{inst['values'].get(t)}** {inst['values'].get('title', '')} — {state or 'not started'}"
               + (f", {', '.join(got)}" if got else ""))
        return {"type": t, "key": key, "state": state, "reached": reached, "attrs": attrs, "row": row}

    def walk(self) -> list[tuple[str, str]]:
        """(type, key) of every ticket the artifacts define, whatever its state."""
        found: list[tuple[str, str]] = []

        def walk(t: str, inst: dict) -> None:
            found.append((t, _fmt(self.types[t]["key"], inst["values"])))
            for ct in self.children_of(t):
                for ci in self.instances(ct, inst):
                    walk(ct, ci)
        for t in self.children_of(None):
            for inst in self.instances(t, None):
                walk(t, inst)
        return found

    def keys(self) -> set[str]:
        return {k for _t, k in self.walk()}

    def leaves(self) -> int:
        return sum(1 for t, _k in self.walk() if not self.children_of(t) and self.types[t].get("source") == MANIFEST)


def _facts_problems(c: dict, facts: dict, keys: set[str], attrs: set[str]) -> list[str]:
    steps = set(c["nodes"]) | set(c["gates"])
    errs: list[str] = []

    def bad_steps(where: str, got) -> None:
        errs.extend(f"bad-facts: {where} names unknown step {s!r}" for s in got or [] if s not in steps)

    bad_steps("reached", facts.get("reached"))
    for repo, got in (facts.get("repos") or {}).items():
        bad_steps(f"repos.{repo}", got)
    for key, tf in (facts.get("tickets") or {}).items():
        if key not in keys:
            errs.append(f"bad-facts: ticket {key!r} is not a planned key")
        bad_steps(f"tickets.{key}", (tf or {}).get("reached"))
        for a in attrs:
            v = (tf or {}).get(a)
            if v is not None and not (isinstance(v, dict) and v.get("actor") and v.get("at")):
                errs.append(f"bad-facts: tickets.{key}.{a} needs actor and at")
    fields = c["records"][c["board"]["blocked_by"]]
    for i, rec in enumerate(facts.get("stops") or []):
        missing = [f for f in fields if f not in (rec or {})]
        if missing:
            errs.append(f"bad-facts: stop record {i + 1} lacks {', '.join(missing)}")
    return errs


def plan(iid: str, kind: str, intake: str, facts: dict, prd: Path | None = None,
         manifests: list[tuple[Path, str]] = (), flow: str | None = None) -> tuple[dict, list[str]]:
    c = pm.contract()
    board = c["board"]
    closed = set(board["closed"])
    if not ({DONE, STOPPED} <= closed <= set(board["states"])):
        raise SystemExit(f"board_plan: lock board.closed {sorted(closed)} no longer names {DONE!r} and {STOPPED!r}")
    if kind not in c["kinds"]:
        return {}, [f"bad-source: unknown kind {kind!r} (lock kinds: {', '.join(c['kinds'])})"]
    title = None
    if prd is not None:
        # the board reads only the item id and the title: the PRD merged through its gate, so it is not
        # re-linted here (a later skill's rules never fail an already-merged PRD)
        if pm.initiative_of(prd)[1] != iid:
            return {}, [f"bad-source: {prd} is the PRD of {pm.initiative_of(prd)[1]!r}, not {iid!r}"]
        title = _title(prd, iid)
    errs: list[str] = []
    docs: dict[str, dict] = {}
    for mpath, repo in manifests:
        wm, why = _records(mpath, iid, kind) if mpath.is_dir() else _manifest(mpath, iid)
        if why:
            errs.append(why)
        else:
            docs[repo] = wm
    manifest_steps = {s for t, v in board["tickets"].items() if v.get("source") == MANIFEST
                      for s in board["derive"].get(t) or {}}
    for repo, got in (facts.get("repos") or {}).items():
        hit = sorted(set(got or []) & manifest_steps)
        if repo not in docs and hit and not errs:
            errs.append(f"no-ticket: {repo} reached {', '.join(hit)} but no work-manifest (or, for a kind "
                        f"with none, task records directory) was given for it")
    if errs:
        return {}, errs

    kf = c["kind_flows"].get(kind) or {}
    flow = flow or kf.get("flow")
    p = _Planner(c, iid, kind, intake, facts, title, docs, kind_path(c, kind))
    # `shortcut-if-single-task`: the item has one ticket of the leaf type (a task) across every repo
    p.shortcut = flow == "shortcut" or (flow == "shortcut-if-single-task" and p.leaves() == 1)
    shortcut = p.shortcut
    attrs = {a for v in board["tickets"].values() for a in v.get("attributes") or []}
    errs = _facts_problems(c, facts, p.keys(), attrs)
    if errs:
        return {}, errs
    for t in p.children_of(None):
        for inst in p.instances(t, None):
            p.build(t, inst, None)
    tickets = p.out
    iid_open_stop = any((r or {}).get("item") == iid and (r or {}).get("status") == "open"
                        for r in facts.get("stops") or [])
    for t in tickets:
        if facts.get("stopped") and t["state"] != DONE:
            t["state"] = STOPPED
        elif iid_open_stop and t["state"] not in closed:
            t["state"] = c["stops"]["board_state"]
        t["closed"] = t["state"] in closed
    repos: dict[str, list[str]] = {}
    for t in tickets:
        repos.setdefault(t["repo"], []).append(t["key"])
    return {"schema_version": SCHEMA_VERSION, "id": iid, "kind": kind,
            "flow": "shortcut" if shortcut else flow, "held": p.held, "repos": repos, "tickets": tickets}, []


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", required=True)
    ap.add_argument("--kind", required=True)
    ap.add_argument("--intake", required=True,
                    help="owner/name of the repo that holds the intake issue (its board marker): meta for an "
                         "initiative, the service repo a daily kind was filed on")
    ap.add_argument("--facts", required=True, help="forge facts JSON (see above)")
    ap.add_argument("--prd")
    ap.add_argument("--manifest", action="append", default=[])
    ap.add_argument("--repo", action="append", default=[])
    ap.add_argument("--flow", help="governance kind_flows.<kind>.flow override")
    a = ap.parse_args(argv[1:])
    if len(a.manifest) != len(a.repo):
        print("FAIL  give one --repo owner/name per --manifest")
        return 2
    facts, why = pm.json_doc(Path(a.facts))
    if facts is None:
        print(f"FAIL  board plan\n      bad-facts: {a.facts} ({why})")
        return 1
    out, errs = plan(a.id, a.kind, a.intake, facts, Path(a.prd) if a.prd else None,
                     list(zip(map(Path, a.manifest), a.repo)), a.flow)
    for w in pm.warnings():  # a source rule newer than the source's stamp (stamp.since): stdout stays the plan
        print(f"WARN  {w}", file=sys.stderr)
    if errs:
        print("FAIL  board plan")
        for e in errs:
            print(f"      {e}")
        return 1
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
