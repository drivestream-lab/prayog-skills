#!/usr/bin/env python3
"""Plan the board projection for one work item (references: delivery-contract.yaml `board`).

Usage: prayog board-plan --id ID --kind KIND --intake owner/name --facts FACTS.json
                     [--intake-text META/docs/intake/ID.md]
                     [--prd META/docs/prd/ID.md] [--programme META/.prayog/programme.json]
                     [--impact DESIGN/docs/impact/ID.md] [--solution DESIGN/docs/solution/ID.md]
                     [--plan DESIGN/docs/plan/ID.md]
                     [--manifest SVC/docs/spec/ID/manifest.yaml --repo owner/name ...]
                     [--flow FLOW]

The board is a one-way projection of validated artifacts and forge facts.
Every ticket type is read from the lock's `board.tickets`; this script names
none. A type's declaration says everything:

  source      `intake`: one ticket per item, in the repo that holds the
              intake issue (`--intake`: the repo whose issue carries the
              board marker; meta for an item triaged from intake text, the
              repo of the issue it was triaged from).
              `impact`: one ticket per repo the signed impact map puts `in`
              (`--impact`), in that repo; its owner is the programme's org
              (`--programme`).
              `solution`: one ticket per contract of the signed solution
              (`--solution`), in its provider's repo — under that repo's
              ticket when its parent type is read from the impact map.
              `work-manifest`: one ticket per manifest entry, per repo. The
              first such type under a non-manifest parent takes the
              manifest's top-level list (`work`) — of the parent's repo only,
              when the parent is a repo's ticket; its child type takes the
              first list of objects inside each entry (`tasks`), and so on.
              After the integrate drop, read the work-manifest at the
              integrate pull request's facts-head (e.g. a `git worktree` of it).
              The impact map, solution and plan merged through their gates:
              each is read for its item and the rows the board needs, never
              re-linted.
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
  order       `plan`: the signed plan's `order` (`--plan`) gives each such
              ticket its `Order` (its place, from 1) and `blocked_by` (the
              keys of the waves its `after` names).
  ready       {from, to, gate}: a ticket in state `from` a builder may claim
              takes state `to` when the item reached its gate's upstream
              (pm.gate_upstream, derived from consumes, as the item runs it:
              a gate whose `when` does not hold hands over its own upstream —
              the plan's, programme.services_gt_1, is read from `--programme`;
              without it the plan is taken to apply; a gate per instance, a
              contract's, is reached per contract ticket), its parent is blocked by no ticket
              that is not done, every ticket of its type under its parent's
              earlier siblings is done (the repo's earlier waves), and it has
              no assignee (facts `assignees`).

  ref / refs  a type's `ref` is how an entry names its ticket (`{contract}@v{version}`); a type's `refs` maps
              an entry field to the type it names: `needs` makes that ticket a blocker (`blocked_by`, and a
              `needs:` body line), any other field lists the entry's ticket on it (`provided by:`). A ref no
              ticket has, and a referenced ticket nothing in its repo's given work-manifest provides, is a
              `notes` line (`unknown-ref`, `unprovided`) — never a ticket.

Fields (`board.fields`, each with its `fill`): `lane` — the lane of the
latest step on the kind path the ticket reached — the steps its derive row
counts, its own and its descendants' (a forge action counts as the step it
leads to);
`contract` — a solution-sourced ticket's contract (`CTR-nn@vN`); `order` — as
above; `appetite` — the item's: the live PRD's `budget.weeks`; `estimate` — the
latest lane's best-effort estimate as one line (`plan 7 wk (2027-W05–2027-W11)`):
the item's from the plan, else the solution, else the impact map (the papers
given); a repo's from its work-manifest (`spec 3 wk`); a wave's from its row in
the plan's order; `actual` — the item's weeks from the PRD gate's merge to the
closure's merge (today while open; facts `merged`); `context` — the item's,
for a kind in the intake's context_kinds: `supplied` (every context part
given), `partial` or `missing` (none given), from the stored intake
(`--intake-text`: meta's docs/intake/ID.md, or the triage comment saved to a
file). Shown, never compared. A field with nothing to fill is null.

Each created ticket's body carries the contract's `board.marker` (`<!-- prayog-board: KEY -->`); a re-run
finds the ticket by that marker and never duplicates it.

FACTS.json is what has happened on the forge (sync-board gathers it):
  {"reached": [step…],               item-level steps (triage-item, prd, solution, plan, release, closure)
   "repos": {"owner/name": [step…]}, steps signed in that repo (spec, task-pr-action, integrate)
   "tickets": {KEY: {"reached": [step…],                 steps of that ticket
                     "link": {number, url, state},       when its type declares `link`
                     "assignees": [login…],              the ticket's assignees (a claimed task)
                     "<attribute>": {actor, actor-type, at}}},
   "merged": {"prd": DATE, "closure": DATE},  the days the PRD gate's and the closure's pull
                                     requests merged (YYYY-MM-DD; either absent until it has)
   "hold": bool, "stopped": bool,    the item carries the hold label; the owner chose stop
   "stops": [stop record…]}          `records.<board.blocked_by>`; open on this item → blocked

States: only steps on the kind's path (`kind_graphs.<kind>`, plus the forge
actions its steps lead to) count. A ticket takes the state of the latest
reached step in `board.derive.<type>`, counting the item steps, its repo's
steps, its own and its descendants'. A root ticket counts the item steps and
every repo's steps, and is done at `kind_flows.<kind>.done_at` (a per-repo
step once every repo reached it).
Overlays: `stopped` stops every ticket not done; an open stop record shows
every open ticket as `stops.board_state`; `hold` marks every ticket `held`
(sync-board writes nothing for a held item).

Prints JSON {"schema_version": 3, "id", "kind", "flow", "held", "repos":
{owner/name: [key…]}, "tickets": [{key, kind, repo_role, repo, adopt, title,
body, labels, parent, state, closed, close_reason, held, link, attributes,
progress, fields, blocked_by}]} on
stdout (parents before children) — a supported, versioned interface
(docs/README.md § Board plan). Exit 0, or 1 with findings:
  bad-source   the PRD is another item's (only its id and title are read: a merged PRD is
               never re-linted for the board); the impact map, solution or plan is
               another item's or has no manifest; a work-manifest fails spec_lint
               (before the spec gate) or is not this item's signed manifest (after it),
               or is for a repo the impact map does not put in; the plan's `after`
               names a wave its order does not hold; no programme org for the
               impact map's repos; an unknown kind
  bad-facts    a fact names an unknown step or ticket key, an attribute lacks actor/at,
               a stop record lacks a field, `assignees` is not a list of logins, or a
               `merged` day is not a date
  no-ticket    a repo reached a step that creates manifest tickets but no work-manifest was given;
               the item reached a step that creates impact or solution tickets but that
               paper was not given
Stdlib only.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import string
import sys
from pathlib import Path

from prayog import manifest as pm

SCHEMA_VERSION = 3  # the output is a supported interface for walkers (docs/README.md § Board plan)
DONE, STOPPED = "done", "stopped"  # the board.states the overlays name; plan() checks them against the lock
INTAKE, IMPACT, SOLUTION, MANIFEST = "intake", "impact", "solution", "work-manifest"  # the sources it reads
FILLS = {"lane", "contract", "order", "appetite", "estimate", "actual", "context"}  # the fills this script computes
CONTEXT = {"supplied", "partial", "missing"}  # the Context options the intake's context check maps to


def _title(prd: Path, iid: str) -> str:
    text = prd.read_text(encoding="utf-8")
    m = re.search(r"^#\s+(.+)$", text, re.M)
    head = (m.group(1).strip() if m else "").removeprefix(iid).strip(" :—-")
    if head:
        return head
    summary = pm.sections(text).get("summary", "")
    first = re.split(r"(?<=[.!?])\s", " ".join(summary.split()), maxsplit=1)[0]
    return re.sub(r"\s*\(" + pm.ANY_ID + r"(?:,\s*" + pm.ANY_ID + r")*\)", "", first)[:80] or iid


def kind_path(c: dict, kind: str) -> list[str]:
    """Skills and gates on the kind's graph in order, nested blocks included (a parallel's body, a fork's
    branches), each followed by the forge actions it leads to."""
    on: list[str] = []
    nodes = c["nodes"]

    def walk(blocks) -> None:
        for b in blocks or []:
            if not isinstance(b, dict):
                continue
            step = b.get("skill") or b.get("id")
            if step and b.get("block") in ("step", "review", "gate"):
                on.append(step)
                on.extend(t for t in ((nodes.get(step) or {}).get("outcomes") or {}).values()
                          if (nodes.get(t) or {}).get("type") == "external-action")
            walk(b.get("body"))
            walk(b.get("branches"))
    walk(c["kind_graphs"].get(kind))
    return list(dict.fromkeys(on))


def lane_of(c: dict, step: str) -> str | None:
    """The lane a step runs in: a skill's, a gate's (gate_lanes), a forge action's the step it leads to."""
    node = c["nodes"].get(step) or {}
    if node.get("lane"):
        return node["lane"]
    if step in c["gate_lanes"]:
        return c["gate_lanes"][step]
    nxt = (node.get("outcomes") or {}).get("pass")
    return lane_of(c, nxt) if node.get("type") == "external-action" and nxt else None


def _paper(path: Path, iid: str, what: str) -> tuple[dict | None, str | None]:
    """A signed design paper's manifest: read for its rows, never re-linted (it merged through its gate)."""
    m, why = pm.manifest(path.read_text(encoding="utf-8")) if path.is_file() else (None, "no such file")
    if m is None:
        return None, f"bad-source: {path} is not a {what} with a manifest ({why})"
    if m.get("item") != iid:
        return None, f"bad-source: {path} is the {what} of {m.get('item')!r}, not {iid!r}"
    return m, None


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
    from prayog.rules.papers import spec as spec_lint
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


class _Planner:
    def __init__(self, c: dict, iid: str, kind: str, intake: str, facts: dict, title: str | None,
                 manifests: dict[str, dict], path: list[str], papers: dict[str, dict], org: str,
                 item_fields: dict) -> None:
        self.c, self.iid, self.kind, self.intake, self.facts = c, iid, kind, intake, facts
        self.title, self.manifests, self.papers, self.org = title, manifests, papers, org
        self.item_fields = item_fields   # the root ticket's appetite, estimate, actual and context
        self.path, self.rank = set(path), {s: i for i, s in enumerate(path)}
        b = c["board"]
        self.types, self.derive, self.closed = b["tickets"], b["derive"], set(b["closed"])
        self.fills = {v["fill"]: f for f, v in (b.get("fields") or {}).items() if v.get("fill")}
        unknown = set(self.fills) - FILLS
        if unknown:
            raise SystemExit(f"board_plan: board.fields fill {sorted(unknown)} is not one this script computes")
        self.item_f = set(facts.get("reached") or []) & self.path
        self.order: dict[str, tuple[int, list[str]]] = {}   # ticket key → (Order, blocked_by keys)
        self.reached: dict[str, set[str]] = {}               # ticket key → the steps it reached
        self.wave_estimate: dict[str, str] = {}             # ticket key → its row's estimate in the plan's order
        self.done_at = (c["kind_flows"].get(kind) or {}).get("done_at")
        self.repos_f = {r: set(s or []) & self.path for r, s in (facts.get("repos") or {}).items()}
        self.tickets_f = facts.get("tickets") or {}
        self.labels = {lab["name"] for lab in pm.binding(c)["labels"]}
        self.held = bool(facts.get("hold"))
        self.out: list[dict] = []
        self.needs: dict[str, list[tuple[str, str]]] = {}      # ticket key → [(ref, key of the ticket it needs)]
        self.provided: dict[str, list[str]] = {}               # ticket key → keys of the tickets that provide it
        self.notes: list[str] = []

    def children_of(self, t: str | None) -> list[str]:
        return [k for k, v in self.types.items() if v.get("parent") == t]

    def attr_labels(self, t: str) -> dict[str, str]:
        got = {a: f"{t}/{a}" for a in self.types[t].get("attributes") or []}
        for name in got.values():
            if name not in self.labels:
                raise SystemExit(f"board_plan: lock labels lack {name} for board.tickets.{t}.attributes")
        return got

    def instances(self, t: str, parent: dict | None) -> list[dict]:
        """[{type, repo, entry, values}] for type t under the parent instance."""
        src = self.types[t].get("source")
        base = {"id": self.iid, "kind": self.kind}
        under_repo = parent is not None and parent["entry"] is not None   # the parent is one repo's ticket
        if src == INTAKE:
            return [{"type": t, "repo": self.intake, "entry": None, "values": base | {"title": self.title}}]
        if src == IMPACT:
            rows = [r for r in (self.papers.get(IMPACT) or {}).get("repos") or []
                    if isinstance(r, dict) and r.get("verdict") == "in" and r.get("repo")]
            return [{"type": t, "repo": f"{self.org}/{r['repo']}", "entry": r,
                     "values": base | {"repo": r["repo"], t: r["repo"], "title": r["repo"]}} for r in rows]
        if src == SOLUTION:
            got = [x for x in (self.papers.get(SOLUTION) or {}).get("contracts") or []
                   if isinstance(x, dict) and x.get("id") and x.get("provider")]
            if under_repo:
                got = [x for x in got if x["provider"] == parent["values"].get("repo")]
            return [{"type": t, "repo": parent["repo"] if under_repo else f"{self.org}/{x['provider']}", "entry": x,
                     "values": {k: v for k, v in x.items() if isinstance(v, (str, int))} | base
                     | {"repo": x["provider"], t: x["id"], "contract": x["id"], "title": x.get("api", "")}}
                    for x in got]
        if src != MANIFEST:
            raise SystemExit(f"board_plan: board.tickets.{t}.source {src!r} is not one this script reads")
        if parent is None or self.types[parent["type"]].get("source") != MANIFEST:
            # first manifest type: each repo's top-level list (the parent repo's only, under a repo's ticket)
            pairs = [(repo, e, base | {"repo": repo.split("/")[-1]})
                     for repo, wm in self.manifests.items() if not under_repo or repo == parent["repo"]
                     for e in _children(wm)]
        else:
            pairs = [(parent["repo"], e, parent["values"]) for e in _children(parent["entry"])]
        return [{"type": t, "repo": repo, "entry": e,
                 "values": {k: v for k, v in e.items() if isinstance(v, (str, int))} | vals
                 | {t: _ident(e), "title": e.get("title", "")}} for repo, e, vals in pairs]

    def plan_order(self) -> list[str]:
        """Order and blocked_by of the tickets the signed plan orders (`order: plan`); a finding for each `after`
        the order does not hold."""
        plan = self.papers.get("plan")
        if not plan:
            return []
        errs: list[str] = []
        base = {"id": self.iid, "kind": self.kind}
        rows = [w for w in plan.get("order") or [] if isinstance(w, dict)]
        for t, spec in self.types.items():
            if spec.get("order") != "plan":
                continue
            key = lambda w: _fmt(spec["key"], base | {"repo": w.get("repo"), t: w.get("wave")})  # noqa: E731
            known = {key(w) for w in rows}
            for n, w in enumerate(rows, 1):
                after = [key(a) for a in w.get("after") or [] if isinstance(a, dict)]
                errs += [f"bad-source: the plan's order has no {a} (an `after` of {key(w)})" for a in after
                         if a not in known]
                self.order[key(w)] = (n, after)
                self.wave_estimate[key(w)] = f"plan {pm.estimate_text(w.get('estimate'))}"
        return errs

    def link_refs(self) -> None:
        """A ticket type's `refs` (an entry field → the ticket type it names by that type's `ref`): `needs` makes
        the named ticket a blocker; `provides` lists the entry's ticket on the named one. A ref no ticket has, and
        a named ticket no given work-manifest provides in its own repo, is a note — never a ticket."""
        by_ref: dict[str, tuple[str, str]] = {}            # ref → (key, repo) of the ticket that answers it
        found: list[tuple[str, str, dict]] = []

        def walk(t: str, inst: dict) -> None:
            key = _fmt(self.types[t]["key"], inst["values"])
            found.append((t, key, inst))
            if self.types[t].get("ref"):
                by_ref[_fmt(self.types[t]["ref"], inst["values"])] = (key, inst["repo"])
            for ct in self.children_of(t):
                for ci in self.instances(ct, inst):
                    walk(ct, ci)
        for t in self.children_of(None):
            for inst in self.instances(t, None):
                walk(t, inst)
        for t, key, inst in found:
            for field, target in (self.types[t].get("refs") or {}).items():
                for ref in (inst["entry"] or {}).get(field) or []:
                    got = by_ref.get(str(ref))
                    if got is None:
                        self.notes.append(f"unknown-ref: {key} {field} {ref}, which no {target} ticket is "
                                          f"(not invented)")
                    elif field == "needs":
                        self.needs.setdefault(key, []).append((str(ref), got[0]))
                    else:
                        self.provided.setdefault(got[0], []).append(key)
        provides = {f for spec in self.types.values() for f, _t in (spec.get("refs") or {}).items() if f != "needs"}
        for ref, (key, repo) in by_ref.items():
            if provides and repo in self.manifests and key not in self.provided:
                self.notes.append(f"unprovided: {ref} — nothing in {repo}'s work-manifest provides it")

    def build(self, t: str, inst: dict, parent_key: str | None) -> dict:
        """Plan one ticket and its subtree; returns {key, state, reached, attrs, row}."""
        spec = self.types[t]
        key = _fmt(spec["key"], inst["values"])
        mine = self.tickets_f.get(key) or {}
        root = inst["entry"] is None
        if root:
            reached = set(self.item_f)
            for steps in self.repos_f.values():
                reached |= steps - {self.done_at}
            if self.repos_f and all(self.done_at in s for s in self.repos_f.values()):
                reached.add(self.done_at)
        else:
            reached = self.item_f | set(self.repos_f.get(inst["repo"]) or set())
        reached |= set(mine.get("reached") or []) & self.path
        slot = len(self.out)
        kids = [self.build(ct, ci, key) for ct in self.children_of(t) for ci in self.instances(ct, inst)]
        for k in kids:
            reached |= k["reached"]
        # the steps the ticket's Lane reads: those its derive row counts, its own and its descendants'
        lsteps = (reached & set(self.derive.get(t) or {})) | (set(mine.get("reached") or []) & self.path)
        lsteps |= {s for k in kids for s in k["lsteps"]}
        state = DONE if root and self.done_at in reached else _derive(self.derive.get(t) or {}, reached)
        self.reached[key] = reached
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
            lines += [f"needs: {ref} ({k})" for ref, k in self.needs.get(key, [])]
            lines += [f"provided by: {k}" for k in self.provided.get(key, [])]
            if spec.get("body") and progress:
                extra = "".join(f", {progress[a]} {a}" for a in progress if a not in ("total", "done"))
                lines.append(f"{progress['done']} of {progress['total']} {spec['body']} done{extra}.")
                lines += [k["row"] for k in listed]
            body = "\n".join(lines)
        if state:
            order, blocked_by = self.order.get(key, (None, []))
            blocked_by = blocked_by + [k for _r, k in self.needs.get(key, []) if k not in blocked_by]
            laned = [s for s in lsteps if lane_of(self.c, s)]
            vals = inst["values"]
            wm = self.manifests.get(inst["repo"]) if spec.get("source") == IMPACT else None
            fills = {"lane": lane_of(self.c, max(laned, key=self.rank.__getitem__)) if laned else None,
                     "contract": (f"{vals['contract']}@v{vals['version']}" if vals.get("version") else vals["contract"])
                     if spec.get("source") == SOLUTION else None,
                     "order": order, "appetite": None, "actual": None, "context": None,
                     "estimate": f"spec {pm.estimate_text(wm.get('estimate'))}" if wm is not None
                     else self.wave_estimate.get(key)}
            if root:
                fills |= self.item_fields
            self.out.insert(slot, {
                "key": key, "kind": t, "repo_role": spec.get("repo_role"), "repo": inst["repo"],
                "adopt": spec.get("adopt"),
                "title": None if vals.get("title") is None else _fmt(spec["title"], vals),
                "body": body, "labels": [_fmt(x, vals) for x in spec.get("labels") or []],
                "parent": parent_key, "state": state, "closed": state in self.closed, "held": self.held,
                "link": link, "attributes": attrs or None, "progress": progress,
                "fields": {field: fills[fill] for fill, field in self.fills.items()}, "blocked_by": blocked_by})
        got = [a for a, v in attrs.items() if v]
        row = (f"- **{inst['values'].get(t)}** {inst['values'].get('title', '')} — {state or 'not started'}"
               + (f", {', '.join(got)}" if got else ""))
        return {"type": t, "key": key, "state": state, "reached": reached, "lsteps": lsteps, "attrs": attrs,
                "row": row}

    def ready(self, holds) -> None:
        """A ticket of a type that declares `ready` moves from its `from` state to its `to` state when a builder may
        claim it (board_plan § ready). Read after every ticket's state is known: a blocker may be in another repo."""
        by = {t["key"]: t for t in self.out}
        for t in self.out:
            r = self.types[t["kind"]].get("ready")
            if not r or t["state"] != r["from"] or (self.tickets_f.get(t["key"]) or {}).get("assignees"):
                continue
            ups = [u for u in pm.gate_upstream(r["gate"], self.kind, holds) if not pm.gates()[u].get("instance")]
            if any(u not in self.reached[t["key"]] for u in ups):
                continue
            parent = by.get(t["parent"])
            if parent is not None:
                if any((by.get(b) or {}).get("state") != DONE for b in parent["blocked_by"]):
                    continue
                sibs = [s["key"] for s in self.out if s["kind"] == parent["kind"] and s["parent"] == parent["parent"]
                        and s["repo"] == parent["repo"]]
                earlier = set(sibs[:sibs.index(parent["key"])])
                if any(c["state"] != DONE for c in self.out if c["parent"] in earlier and c["kind"] == t["kind"]):
                    continue
            t["state"] = r["to"]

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
        who = (tf or {}).get("assignees")
        if who is not None and not (isinstance(who, list) and all(isinstance(x, str) and x for x in who)):
            errs.append(f"bad-facts: tickets.{key}.assignees is a list of logins")
        for a in attrs:
            v = (tf or {}).get(a)
            if v is not None and not (isinstance(v, dict) and v.get("actor") and v.get("at")):
                errs.append(f"bad-facts: tickets.{key}.{a} needs actor and at")
    for what, day in (facts.get("merged") or {}).items():
        try:
            datetime.date.fromisoformat(str(day))
        except ValueError:
            errs.append(f"bad-facts: merged.{what} {day!r} is not a day (YYYY-MM-DD)")
    fields = c["records"][c["board"]["blocked_by"]]
    for i, rec in enumerate(facts.get("stops") or []):
        missing = [f for f in fields if f not in (rec or {})]
        if missing:
            errs.append(f"bad-facts: stop record {i + 1} lacks {', '.join(missing)}")
    return errs


def _item_fields(kind: str, prd_manifest: dict, papers: dict[str, dict], facts: dict,
                 intake_text: Path | None) -> dict:
    """The root ticket's appetite, estimate, actual and context (board_plan § Fields)."""
    budget = prd_manifest.get("budget") if isinstance(prd_manifest.get("budget"), dict) else {}
    weeks = budget.get("weeks")
    lane = next((n for n in ("plan", SOLUTION, IMPACT) if n in papers), None)
    merged = facts.get("merged") or {}
    return {"appetite": weeks if weeks is not None and not pm.weeks_problem(weeks, "") else None,
            "estimate": f"{lane} {pm.estimate_text(papers[lane].get('estimate'))}" if lane else None,
            "actual": pm.actual_weeks(datetime.date.fromisoformat(merged["prd"]),
                                      datetime.date.fromisoformat(merged["closure"]) if merged.get("closure")
                                      else datetime.date.today()) if merged.get("prd") else None,
            "context": pm.context_state(intake_text.read_text(encoding="utf-8"), kind) if intake_text else None}


def plan(iid: str, kind: str, intake: str, facts: dict, prd: Path | None = None,
         manifests: list[tuple[Path, str]] = (), flow: str | None = None, *, programme: Path | None = None,
         impact: Path | None = None, solution: Path | None = None,
         build_plan: Path | None = None, intake_text: Path | None = None) -> tuple[dict, list[str]]:
    c = pm.contract()
    board = c["board"]
    closed = set(board["closed"])
    if not ({DONE, STOPPED} <= closed <= set(board["states"])):
        raise SystemExit(f"board_plan: lock board.closed {sorted(closed)} no longer names {DONE!r} and {STOPPED!r}")
    if kind not in c["kinds"]:
        return {}, [f"bad-source: unknown kind {kind!r} (lock kinds: {', '.join(c['kinds'])})"]
    title, prd_manifest = None, {}
    if intake_text is not None and not intake_text.is_file():
        return {}, [f"bad-source: {intake_text} is not a stored intake (no such file)"]
    if prd is not None:
        # the board reads only the item id and the title: the PRD merged through its gate, so it is not
        # re-linted here (a later skill's rules never fail an already-merged PRD)
        if pm.initiative_of(prd)[1] != iid:
            return {}, [f"bad-source: {prd} is the PRD of {pm.initiative_of(prd)[1]!r}, not {iid!r}"]
        title = _title(prd, iid)
        prd_manifest = pm.manifest(prd.read_text(encoding="utf-8"))[0] or {}
    errs: list[str] = []
    papers: dict[str, dict] = {}
    for name, path, what in ((IMPACT, impact, "impact map"), (SOLUTION, solution, "solution"),
                             ("plan", build_plan, "plan")):
        if path is not None:
            m, why = _paper(path, iid, what)
            errs += [why] if why else []
            papers[name] = m or {}
    org = str(pm.programme(programme.parent.parent).get("org") or "") if programme is not None else ""
    if (impact is not None or solution is not None) and not org:
        errs.append("bad-source: no programme org for the impacted repos — give --programme "
                    "<meta>/.prayog/programme.json (its `org`)")
    impacted = {f"{org}/{r.get('repo')}" for r in (papers.get(IMPACT) or {}).get("repos") or []
                if isinstance(r, dict) and r.get("verdict") == "in"}
    docs: dict[str, dict] = {}
    for mpath, repo in manifests:
        wm, why = _manifest(mpath, iid)
        if why:
            errs.append(why)
        else:
            docs[repo] = wm
    manifest_steps = {s for t, v in board["tickets"].items() if v.get("source") == MANIFEST
                      for s in board["derive"].get(t) or {}}
    for repo, got in (facts.get("repos") or {}).items():
        hit = sorted(set(got or []) & manifest_steps)
        if repo not in docs and hit and not errs:
            errs.append(f"no-ticket: {repo} reached {', '.join(hit)} but no work-manifest was given for it")
    by_source = {v.get("source") for v in board["tickets"].values()}
    if IMPACT in by_source and impact is not None:
        errs += [f"bad-source: a work-manifest for {repo}, which the impact map does not put in (its repos: "
                 f"{', '.join(sorted(impacted)) or 'none'})" for repo in docs if repo not in impacted]
    path = kind_path(c, kind)
    for src, given, flag in ((IMPACT, impact, "--impact"), (SOLUTION, solution, "--solution")):
        hit = sorted({s for t, v in board["tickets"].items() if v.get("source") == src
                      for s in board["derive"].get(t) or {}} & set(facts.get("reached") or []) & set(path))
        if src in by_source and given is None and hit and not errs:
            errs.append(f"no-ticket: the item reached {', '.join(hit)} but no {src} was given ({flag})")
    if errs:
        return {}, errs

    kf = c["kind_flows"].get(kind) or {}
    flow = flow or kf.get("flow")
    attrs = {a for v in board["tickets"].values() for a in v.get("attributes") or []}
    p = _Planner(c, iid, kind, intake, facts, title, docs, path, papers, org, {})
    errs = p.plan_order() + _facts_problems(c, facts, p.keys(), attrs)
    if errs:
        return {}, errs
    p.item_fields = _item_fields(kind, prd_manifest, papers, facts, intake_text)
    p.link_refs()
    for t in p.children_of(None):
        for inst in p.instances(t, None):
            p.build(t, inst, None)
    services = len(pm.service_repos(programme.parent.parent)) if programme is not None else None

    def holds(cond: str) -> bool:
        if cond == "programme.services_gt_1":
            return services is None or services > 1
        raise KeyError(f"board_plan: condition {cond} is not one the board reads")
    p.ready(holds)
    tickets = p.out
    iid_open_stop = any((r or {}).get("item") == iid and (r or {}).get("status") == "open"
                        for r in facts.get("stops") or [])
    for t in tickets:
        if facts.get("stopped") and t["state"] != DONE:
            t["state"] = STOPPED
        elif iid_open_stop and t["state"] not in closed:
            t["state"] = c["stops"]["board_state"]
        t["closed"] = t["state"] in closed
        t["close_reason"] = board["close_reasons"].get(t["state"])
    repos: dict[str, list[str]] = {}
    for t in tickets:
        repos.setdefault(t["repo"], []).append(t["key"])
    return {"schema_version": SCHEMA_VERSION, "id": iid, "kind": kind,
            "flow": flow, "held": p.held, "repos": repos, "tickets": tickets, "notes": p.notes}, []


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", required=True)
    ap.add_argument("--kind", required=True)
    ap.add_argument("--intake", required=True,
                    help="owner/name of the repo that holds the intake issue (its board marker): meta for an "
                         "item triaged from intake text, the repo of the issue it was triaged from")
    ap.add_argument("--facts", required=True, help="forge facts JSON (see above)")
    ap.add_argument("--intake-text", help="the stored intake (meta's docs/intake/ID.md, or the triage comment saved "
                                          "to a file): the item's Context field")
    ap.add_argument("--prd")
    ap.add_argument("--programme", help="the meta repo's .prayog/programme.json (its org owns the impacted repos)")
    ap.add_argument("--impact", help="the signed impact map (docs/impact/ID.md in the solution-design repo)")
    ap.add_argument("--solution", help="the signed solution (docs/solution/ID.md)")
    ap.add_argument("--plan", help="the signed plan (docs/plan/ID.md): wave order and blocked-by")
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
    opt = lambda v: Path(v) if v else None  # noqa: E731
    out, errs = plan(a.id, a.kind, a.intake, facts, opt(a.prd), list(zip(map(Path, a.manifest), a.repo)), a.flow,
                     programme=opt(a.programme), impact=opt(a.impact), solution=opt(a.solution),
                     build_plan=opt(a.plan), intake_text=opt(a.intake_text))
    for w in pm.warnings():  # stdout stays the plan
        print(f"WARN  {w}", file=sys.stderr)
    if errs:
        print("FAIL  board plan")
        for e in errs:
            print(f"      {e}")
        return 1
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0
