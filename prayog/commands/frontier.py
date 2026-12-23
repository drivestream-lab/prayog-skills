#!/usr/bin/env python3
"""The item's frontier: what can run now, what waits and on what, what is done.

Usage: prayog frontier [ID] [--repo DIR] [--kind KIND] [--json] [--all] [--step SKILL]

One calculation behind every next steps, the agents' JSON and the refusals: it walks
the item's kind graph (prayog/graph.py) against the state in files and on the forge — the
item's artifacts and their validators, question logs, the integration and feature
branch tips, skip records and step claims, and the item's pull requests read through
gh once per repo. A gate is done when its pull request has merged (a repo with no
remote, or a session that reads no forge: when the artifacts it signs are on the
branch it merges into); while its pull request is open, its next act is the decider
team approving it, and a Request-changes review on the head is a round that sends the
version back to its producer. A gate whose signed papers were made from an upstream
that has changed on the integration branch since is stale (references/sources.md). A
step is done once a gate after it is done (so papers a gate dropped never make a
correct walk look undone). The item ticket's hold label pauses everything runnable.
The programme is the folder holding the repo: the meta repo, the solution-design repo and
the service repos side by side, the layout the setup lays down; a gate any repo may hold whose branch is the
item's (closure) is one per repo whose role holds a paper it drops (the meta repo its PRD, the solution-design repo
its design papers). A stopped item (its owner chose stop at a gate's cap, or a step's outcome led to stop) runs
nothing more: each repo that still holds the item's papers on its integration branch closes it, its closure pull
request dropping them.

ID may be left out: it is inferred from the checked-out branch, else from the only
item with artifacts in the repo; several → the choices are listed (exit 2).
--step SKILL prints only whether that step can run here, and why not.

Text output is the next steps; --json is the schema-versioned frontier for agents.
Exit 0, or 2 when the item cannot be determined. Stdlib only (+ the repo's helpers).
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from prayog import graph
from prayog import manifest as pm

SCHEMA = 1


def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def _clip(text: str, n: int = 140) -> str:
    """Whole words, never cut mid-word: at a clause boundary when one is near, else at a word, with …."""
    text = " ".join(str(text).split())
    if len(text) <= n:
        return text
    cut = text[:n]
    for sep in ("; ", " — ", ", "):
        i = cut.rfind(sep)
        if i > n // 2:
            return cut[:i] + " …"
    return cut.rsplit(" ", 1)[0] + " …"


def check_mod():
    """prayog check (imported late: it reads the frontier's helpers too)."""
    from prayog.commands import check
    return check


def judge_reasons(doc: dict, n: int = 3) -> str:
    """What a revise must answer, whatever the author's own check says (walk 216, C41): each critical row the
    judge failed (candidate n, the row, its quote), then the judge's reasons (recommend.reasons)."""
    critical = [f"candidate {c.get('n')} {rid} critical: {_clip(str(row.get('quote') or ''), 80)}"
                for c in doc.get("candidates") or [] if isinstance(c, dict)
                for rid, row in (c.get("rows") or {}).items()
                if isinstance(row, dict) and row.get("verdict") == "FAIL" and row.get("severity") == "critical"]
    reasons = [_clip(str(r["text"]), 110) for r in ((doc.get("recommend") or {}).get("reasons") or [])
               if isinstance(r, dict) and r.get("text")]
    return "; ".join(critical + reasons[:max(n - len(critical), 1)])


def _why(messages: list[str], cmd: str = "") -> str:
    """A refusal as a reason a person reads: its words first, whole; the rule code, the count of the others and
    the command that prints them all in brackets at the end."""
    first = str(messages[0]) if messages else ""
    m = re.match(r"^([a-z][a-z0-9-]*): (.*)$", first, re.S)
    code, text = (m.group(1), m.group(2)) if m else ("", first)
    tail = "; ".join(x for x in (code, f"+{len(messages) - 1} more" if len(messages) > 1 else "") if x)
    tail += (f" — {cmd}" if tail and cmd else cmd)
    return _clip(text) + (f" ({tail})" if tail else "")


class Programme:
    """The repos side by side: the meta repo (the one holding .prayog/programme.json, whatever its name), the
    solution-design repo (the one programme.json gives that role) and the service repos (an app role, app_roles;
    without programme.json, every other checkout)."""

    def __init__(self, repo: Path):
        self.repo = repo.resolve()
        sibs = [d for d in pm.beside(self.repo) if (d / ".git").exists() and d.name != "prayog-skills"]
        self.meta = next((d for d in sibs if (d / pm.PROGRAMME_JSON).is_file()), None)
        self.facts = pm.programme(self.meta)
        roles = {n: r.get("role") for n, r in (self.facts.get("repos") or {}).items()}
        self.design = next((d for d in sibs if roles.get(d.name) == pm.DESIGN_ROLE), None)
        apps = pm.app_roles()
        self.services = [d for d in sibs if d not in (self.meta, self.design) and roles.get(d.name, "service") in apps]
        self._trees: dict[tuple[str, str], set[str]] = {}

    def role(self, repo: Path) -> str:
        """meta, solution-design or service (any app role)."""
        return "meta" if repo == self.meta else pm.DESIGN_ROLE if repo == self.design else "service"

    def home(self, role: str) -> Path | None:
        """The one repo of a role that is not an app (meta, solution-design), when it is cloned here."""
        return {"meta": self.meta, pm.DESIGN_ROLE: self.design}.get(role)

    def all(self) -> list[Path]:
        """Every repo of the programme cloned here, this checkout included."""
        return sorted({r for r in [self.repo, self.meta, self.design, *self.services] if r}, key=str)

    def delivery(self) -> dict:
        """The meta repo's delivery file ({} without one; an unreadable file is an error, never an empty file —
        that would make the frontier skip what the file switches on)."""
        files = sorted((self.meta / ".prayog").glob("delivery-*.yaml")) if self.meta else []
        if not files:
            return {}
        from prayog import yamlread as miniyaml
        return miniyaml.load_file(files[0]) or {}

    def service_names(self) -> list[str]:
        """The programme's service repos (programme.json), else the checkouts beside the meta repo."""
        return sorted(pm.service_repos(self.meta)) if self.facts else [d.name for d in self.services]

    def by_name(self, name: str) -> Path | None:
        d = self.repo.parent / name.split("/")[-1]
        return d if (d / ".git").exists() else None

    def integration(self, repo: Path) -> str:
        """The repo's integration branch as a ref (pm.integration_ref); "" when it cannot be read (nothing is
        signed there as far as the frontier can see)."""
        try:
            return pm.integration_ref(repo)
        except pm.IntegrationError:
            return ""

    def tree(self, repo: Path, ref: str) -> set[str]:
        key = (str(repo), ref)
        if key not in self._trees:
            out = _git(repo, "ls-tree", "-r", "--name-only", ref) if ref else ""
            self._trees[key] = set(out.splitlines())
        return self._trees[key]

    def ref_for(self, repo: Path, iid: str, into: str) -> str:
        if into == "feature":
            br = pm.contract()["branches"]["feature"].replace("{id}", iid)
            for ref in (f"origin/{br}", br):
                if _git(repo, "rev-parse", "--verify", "-q", ref):
                    return ref
            return ""
        return self.integration(repo)


class Frontier:
    def __init__(self, repo: Path, iid: str, kind: str | None = None):
        self.c = pm.contract()
        self.p = Programme(repo)
        self.iid = iid
        self.kind = kind or self._kind()
        self.entries: list[dict] = []
        self._prs: dict[str, list[dict] | None] = {}
        self.stopped: str | None = None   # where the item stopped, once a gate or a step stops it

    # -------------------------------------------------------------- facts
    def _kind(self) -> str | None:
        """The item's kind: its stamped papers, else the branch, else the one kind whose id format matches,
        else the triage record on the forge (the intake issue's stamp: before any paper is written)."""
        repos = [self.p.repo, *(r for r in self.p.all() if r != self.p.repo)]
        for r in repos:
            k, _ = pm.item_kind(r, self.iid)
            if k:
                return k
        k = pm.kind_from_branch(_git(self.p.repo, "branch", "--show-current"), self.iid, self.p.repo) \
            or next((x for x in (pm.kind_from_id(r, self.iid) for r in repos) if x), None)
        if k:
            return k
        rec, _ = pm.triage_record(self.p.repo, self.iid)
        k = str(((rec or {}).get("stamp") or {}).get("kind") or "")
        return k if k in self.c["kind_graphs"] else None

    def node_repo_role(self, node: str) -> str:
        """The repo role a node runs on: its gate's repo_role, else the role whose profile (role_profiles) the node
        names; any other profile is an app's (service)."""
        if node in self.c["gates"]:
            return self.c["gates"][node].get("repo_role") or "any"
        prof = (self.c["nodes"].get(node) or {}).get("profile")
        return next((r for r, q in self.c["role_profiles"].items() if q == prof), "service")

    def signed_on(self, gate: str, repo: Path, at: dict) -> bool:
        """The gate's signed artifacts are on the branch it merges into."""
        g = self.c["gates"][gate]
        signs = g.get("signs") or []
        if not signs:
            return False
        into = g["merge"]["into"]
        tree = self.p.tree(repo, self.p.ref_for(repo, self.iid, into))
        for art in signs:
            if not pm.item_scoped(art) and "{contract}" not in str(self.c["artifacts"][art]["path"]):
                continue  # a repo-level artifact the gate signs when present (an ADR): not the item's to have
            tpl = str(self.c["artifacts"][art]["path"])
            for k, v in (at or {}).items():
                tpl = tpl.replace("{" + k + "}", str(v))
            rx = pm._template_regex(tpl, self.iid)
            if not any(rx.fullmatch(p) or rx.match(p) for p in tree):
                return False
        return True

    def item_prs(self, repo: Path) -> list[dict] | None:
        """The item's open and merged pull requests in the repo (prayog/facts/pr.py item_prs), read once; None when
        the repo has no remote or the forge cannot be read here."""
        key = str(repo)
        if key not in self._prs:
            from prayog.facts import pr as pr_facts
            try:
                self._prs[key] = pr_facts.item_prs(repo, self.iid) if _git(repo, "remote") else None
            except pr_facts.GraphQLError:
                self._prs[key] = None
        return self._prs[key]

    def gate_prs(self, gid: str, repo: Path, at: dict) -> tuple[dict | None, dict | None]:
        """(the gate's latest merged pull request for the item, its open one), by the gate's head branch."""
        from prayog.commands import receipt
        prs = self.item_prs(repo) or []
        rx = receipt.head_pattern(gid, self.iid, at)
        return (receipt.merged_pr(gid, self.iid, prs, at),
                next((p for p in prs if p.get("state") == "OPEN" and rx.match(str(p.get("headRefName") or ""))), None))

    def team(self, gid: str, repo: Path) -> str:
        """Who approves the gate's pull request: the decider's team as the repo's policy binds it (policy.json
        deciders, org/team), else the decider role; a gate no decider signs, a reviewer who is not an author."""
        decider = pm.gate_decider(gid, self.kind) if gid in self.c["gates"] else ""
        if decider in ("", "none"):
            return "a reviewer who is not an author"
        from prayog.rules.papers import task
        pol = task.policy(repo)
        team = (pol.get("deciders") or {}).get(decider)
        return (f"{pol['org']}/{team}" if pol.get("org") else str(team)) if team else decider

    def approval(self, pr: dict, team: str) -> str:
        """The gate's act on its open pull request: the team approves its head, or, approved on the head, it merges."""
        head = pr.get("headRefOid")
        if any(r.get("state") == "APPROVED" and r.get("commit") == head for r in pr.get("reviews") or []):
            return f"merge PR #{pr['number']} — approved by {team} on its head; it merges once the prayog check passes"
        return f"{team} approves PR #{pr['number']}"

    def stale_signed(self, gid: str, repo: Path, e: dict) -> None:
        """A passed gate whose signed papers were made from an upstream that changed on the integration branch
        since (a source recorded signed that git now shows stale): the papers are of an earlier revision."""
        for art in (self.c["gates"].get(gid) or {}).get("signs") or []:
            for rel in pm.artifact_files(art, self.iid, repo) if art in self.c["artifacts"] else []:
                for s in pm.artifact_doc(repo / rel).get("sources") or []:
                    if isinstance(s, dict) and s.get("status") == "signed" and pm.source_status(repo, s)[0] == "stale":
                        e.update(state="stale", reason=f"{rel} was made from {s.get('path')} at "
                                 f"{str(s.get('commit'))[:12]}, which has changed on the integration branch since — "
                                 f"revise it and take it through the {gid} gate again")
                        return

    def open_questions(self, node: str, repo: Path) -> list[dict]:
        out = []
        for art in (self.c["nodes"].get(node) or {}).get("produces") or []:
            if "question" not in art:
                continue
            for rel in pm.artifact_files(art, self.iid, repo) if art in self.c["artifacts"] else []:
                for q in pm.question_blocks((repo / rel).read_text(encoding="utf-8")):
                    f = q["fields"]
                    if pm.is_blocking(f) and not f.get("answer"):
                        out.append({"q": q["id"], "question": f.get("question", ""), "kind": f.get("kind", ""),
                                    "file": rel})
        return out

    def packet_waiting(self, node: str, repo: Path) -> list[dict]:
        """The open entries of the decision packet this node wrote, while it waits for its owner (awaiting-owner).
        None when the kind graph has a node of its own that resolves the packet (the pm lane's /resolve-decisions,
        the solution lane's /resolve-solution, after promote): the judge collects its entries through the loops, and
        the owner resolves them there, never mid-loop (rule R5)."""
        art = pm.node_packet(node)
        if art and any(art in (hf.values() if isinstance(hf, dict) else [hf]) for hf in
                       ((self.c["nodes"].get(b["skill"]) or {}).get("handoff_from") for b in self.blocks) if hf):
            return []
        files = pm.artifact_files(art, self.iid, repo) if art else []
        if not files:
            return []
        text = (repo / files[0]).read_text(encoding="utf-8")
        blocks = [b for b in pm.question_blocks(text)  # the promoted paper's review: the packet's resolve node
                  if not pm.REVIEW_FROM.match(str(b["fields"].get("from", "")))]
        cycle = pm.packet_cycle(pm.packet_header(text))
        if pm.packet_status(blocks, cycle) != "awaiting-owner":
            return []
        return [b for b in pm.packet_current(blocks, cycle)
                if pm.blank(b["fields"].get("answer")) and pm.blank(b["fields"].get("send-back"))]

    # -------------------------------------------------------------- conditions and sources (graph v2)
    def cond(self, name: str | None) -> bool:
        if not name:
            return True
        if name == "lanes.ux.enabled":
            return bool(self.p.delivery().get("ux_lane", pm.contract()["governance"]["ux_lane"]["default"]))
        if name == "programme.services_gt_1":
            return len(self.p.service_names()) > 1
        if name == "solution.has_contracts":
            return bool(self.instances("solution.contracts"))
        if name == "prd.user_visible":
            m = self.paper_manifest("prd")
            return bool(m and (m.get("user_visible") or m.get("user-visible")))
        raise KeyError(f"unknown condition {name}")

    def paper_manifest(self, art: str) -> dict | None:
        """The manifest of an item paper that lives in the meta or the solution-design repo (its artifact's role)."""
        home = self.p.home(str(self.c["artifacts"][art].get("role")))
        if not home:
            return None
        for rel in pm.artifact_files(art, self.iid, home):
            m = pm.manifest((home / rel).read_text(encoding="utf-8"))[0]
            if m is not None:
                return m
        return None

    def instances(self, source: str):
        """[(key, instance)] for a `from:` source, or None while the artifact that lists them is not written."""
        src = (self.c.get("sources") or {})[source]
        m = self.paper_manifest(src["artifact"])
        if m is None:
            return None
        rows = [r for r in m.get(src["field"]) or [] if isinstance(r, dict)]
        if src.get("select") == "in":
            answers = self.answers(f"{src['artifact']}-questions")
            rows = [r for r in rows if r.get("verdict") == "in" or
                    (r.get("verdict") == "maybe" and answers.get(str(r.get("q"))) == "in")]
        return [(str(r[src["key"]]), r) for r in rows if r.get(src["key"])]

    def answers(self, art: str) -> dict[str, str]:
        """{Q: the chosen option's text} from a question log in the meta or the solution-design repo."""
        out: dict[str, str] = {}
        home = self.p.home(str((self.c["artifacts"].get(art) or {}).get("role")))
        if not home:
            return out
        for rel in pm.artifact_files(art, self.iid, home):
            for q in pm.question_blocks((home / rel).read_text(encoding="utf-8")):
                a = str(q["fields"].get("answer") or "").strip()
                letter = a[:1] if a else ""
                out[q["id"]] = (q["options"].get(letter) or a).split(".")[0].strip().lower() if a else ""
        return out

    def skip(self, lane: str, block: str, cond: str) -> None:
        self.entries.append({"state": "skipped", "type": "lane", "lane": lane, "name": block,
                             "reason": f"{cond} is false", "condition": cond})

    def lane_skipped(self, lane: str) -> bool:
        return any(e["state"] == "skipped" and e.get("lane") == lane for e in self.entries)

    def on_lane_branch(self, node: str, repo: Path, contract: str | None) -> str | None:
        """The lane branch (not checked out here) that already holds this step's paper: work in flight there.
        The checkout only shows its own branch; without this a step done on its lane branch looks undone."""
        from prayog.commands import claim
        br = claim.lane_branch(node, self.iid, self.kind, contract)
        if not br or _git(repo, "branch", "--show-current") == br:
            return None
        ref = next((r for r in (br, f"origin/{br}") if _git(repo, "rev-parse", "--verify", "-q", r)), None)
        if not ref:
            return None
        hf = (self.c["nodes"].get(node) or {}).get("handoff_from")
        arts = set(hf.values()) if isinstance(hf, dict) else {hf}
        tree = self.p.tree(repo, ref)
        for a in arts:
            tpl = str(self.c["artifacts"][a]["path"]).replace("{id}", self.iid)
            if contract:
                tpl = tpl.replace("{contract}", contract)
            rx = re.compile("^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(tpl)) + "$")
            if any(rx.match(f) for f in tree):
                return br
        return None

    def dispatch_step(self) -> str | None:
        """The step that records the item's kind (the first step of its kind graph: triage)."""
        first = next((b for b in graph.flat(self.c["kind_graphs"].get(self.kind) or []) if b.get("block") in ("step", "review")),
                     None) if self.kind else None
        return graph.node_name(first) if first else None

    def step_state(self, node: str, repo: Path, at: dict, contract: str | None = None) -> tuple[str, str]:
        from prayog.commands import check
        if not (self.c["nodes"].get(node) or {}).get("handoff_from"):
            if node == self.dispatch_step() and self.kind:
                return "done", ""  # triage decides the item's kind; a known kind is its record
            return "runnable", ""  # a step that leaves no artifact of its own: done once a later gate is
        path, _arts, problem = check.handoff_path(node, self.iid, repo, at)
        if problem:
            return "blocked", problem
        if not path:
            br = self.on_lane_branch(node, repo, contract)
            if br:
                return "elsewhere", f"in progress on {br} — git switch {br}"
            return "runnable", ""
        why = self.stale_why(node, path)
        if why:  # an earlier pass's paper (a return): the step runs again in this pass
            return "runnable", why
        qs = self.open_questions(node, repo)
        if qs:
            return "blocked", "waiting on " + ", ".join(f"{q['q']} ({q['kind']})" for q in qs)
        res = check.check_step(node, self.iid, repo, at=at)
        pm.warnings()  # the step's own warnings are prayog check's to print
        if res["verdict"] != "PASS":
            return "runnable", "revise — " + _why([f["message"] for f in res["findings"]],
                                                  f"prayog check {node} {self.iid}")
        if pm.uncommitted(path):  # written and passing: the step is finished; the only act left is the commit
            return "uncommitted", "written, check passed — commit the papers (/commit-workspace)"
        if res.get("outcome") and pm.outcome_target(node, str(res["outcome"])) == "stop":
            self.stopped = self.stopped or f"/{node} ({res['outcome']})"   # the walk ends here: the item closes
        return "done", ""

    def stale_why(self, node: str, path: Path | None) -> str:
        """Why the node's paper is of an earlier pass (its validator's stale hook), '' when it stands."""
        v = (self.c["nodes"].get(node) or {}).get("validator")
        rule = pm.rule(v) if v and path else None
        return rule.stale(path) if hasattr(rule, "stale") else ""

    # -------------------------------------------------------------- the walk
    def run(self) -> dict:
        if not self.kind or self.kind not in self.c["kind_graphs"]:
            return {"schema_version": SCHEMA, "item": self.iid, "kind": self.kind, "done": False, "entries": [],
                    "error": f"no kind for {self.iid}: stamp its artifacts or pass --kind"}
        g = self.c["kind_graphs"][self.kind]
        self.graph = g
        self._reached: dict[str, list[str]] = {}
        self.done_gates: set[tuple[str, str, str]] = set()
        state = self.seq(g, {"lane": None, "at": {}, "repo": None}, top=True)
        if self.stopped:
            state = self.close_stopped()
        problems = {r.name: pm.harness_problem(r) for r in self.p.all()}
        for e in self.entries:  # a repo whose harness is not the pin: nothing there may run until it is restored
            if problems.get(e.get("repo") or "") and e["state"] in ("runnable", "taken"):
                e.update(state="blocked", reason=problems[e["repo"]])
        self.commit_first()
        held, _ = pm.item_hold(self.p.meta or self.p.repo, self.iid)
        for e in self.entries if held else []:  # the ticket's hold label pauses the item: nothing runs
            if e["state"] in ("runnable", "taken"):
                e.update(state="blocked", reason=f"held — {held}; nothing runs until the label is removed")
        return {"schema_version": SCHEMA, "item": self.iid, "kind": self.kind, "done": state == "done",
                "held": held, **({"stopped": self.stopped} if self.stopped else {}), "entries": self.entries,
                "loops": self.loops(), "pending": self.lane_plan()}

    def holds(self, role: str, repo: Path) -> bool:
        """An artifact's (or a gate's) role names this repo's role."""
        from prayog.setup.programme import gate_applies
        return gate_applies(role or "any", self.p.role(repo), self.c["app_roles"])

    def item_papers(self, repo: Path) -> list[str]:
        """The item's papers of this repo's role on its integration branch (walk-time artifacts only)."""
        tree = self.p.tree(repo, self.p.ref_for(repo, self.iid, "integration"))
        rxs = [pm._template_regex(str(v["path"]), self.iid) for a, v in self.c["artifacts"].items()
               if v.get("lifecycle") == "walk-time" and pm.item_scoped(a) and self.holds(str(v.get("role")), repo)]
        return sorted(p for p in tree if any(rx.fullmatch(p) for rx in rxs))

    def close_stopped(self) -> str:
        """The item stopped: what was left to run is blocked, and each repo still holding the item's papers on its
        integration branch closes it — its closure pull request drops them (a stopped item's design papers leave
        the solution-design repo this way). Done once no repo holds any."""
        self.entries = [e for e in self.entries if e.get("gate") != "closure"]
        for e in self.entries:
            if e["state"] in ("runnable", "taken", "waiting", "elsewhere"):
                e.update(state="blocked", reason=f"the item stopped at {self.stopped}")
        out = "done"
        for repo in self.p.all():
            papers = self.item_papers(repo)
            if not papers:
                continue
            mark = len(self.entries)
            if self.gate("closure", {"repo": repo, "at": {}}) != "done":
                out = "open"
            for e in self.entries[mark:]:
                if e.get("gate") == "closure" and e["state"] != "done":
                    e.update(drops=papers, reason=f"the item stopped at {self.stopped}: its closure pull request "
                                                  f"drops {', '.join(papers)}" + (f" — {e['reason']}" if e.get("reason")
                                                                                   else ""))
        return out

    def commit_first(self) -> None:
        """Any uncommitted paper of the item is a commit before anything else, whichever step wrote it (a
        packet the owner answered in, with no step check of its own): named by the step that wrote it — the
        owner's answers are the packet's resolve step's — else the step that produces the paper. A paper whose step is
        still being written is that step's work, not a commit."""
        for repo in self.p.all():
            if any(e.get("repo") == repo.name and e["state"] == "uncommitted" for e in self.entries):
                continue
            paths, changer = self.uncommitted_papers(repo)
            step = changer or next((n for rel in paths for n, v in self.c["nodes"].items()
                                    if pm.artifact_at(repo / rel) in (v.get("produces") or [])), None)
            if not paths or not step or any(e.get("step") == step and e.get("repo") == repo.name and e["state"]
                                            in ("runnable", "blocked", "taken", "stale") for e in self.entries):
                continue
            self.entries.append({"state": "uncommitted", "type": "step", "step": step, "repo": repo.name,
                                 "lane": (self.c["nodes"].get(step) or {}).get("lane"), "papers": paths,
                                 **({"changed_by": changer} if changer else {})})

    def lane_plan(self) -> dict[str, list[str]]:
        """What is left in each lane, in walk order through its gate: the lane's steps — a skill's later run in
        a stage of its own named with it (/write-prd promote) — and the gate's pull request (forge open_pr),
        from the first one not done. A lane whose gate is signed has nothing left."""
        plan: dict[str, list[tuple]] = {}
        last = None
        for b in graph.flat(self.graph):
            t = b.get("block")
            if t == "gate":
                g = self.c["gates"].get(b.get("id")) or {}
                lane = (self.c.get("gate_lanes") or {}).get(b.get("id")) or last
                if not lane:
                    continue
                plan.setdefault(lane, [])
                plan[lane] += [("step", "open-pr", None, "/open-pr")] if self.pr_node(b["id"]) else []
                plan[lane].append(("gate", b["id"], None, self.gate_label(b["id"])))
            elif t in ("step", "review"):
                name, stage = b.get("skill"), b.get("stage")
                lane = (self.c["nodes"].get(name) or {}).get("lane")
                if not lane:
                    continue
                last = lane
                plan.setdefault(lane, []).append(("step", name, stage, self.command(b)))

        def done(item: tuple) -> bool:
            mine = [e for e in self.entries if (e.get("gate") if item[0] == "gate" else e.get("step") or
                                                e.get("name")) == item[1] and e.get("stage") == item[2]]
            return bool(mine) and all(e["state"] in ("done", "uncommitted", "skipped") for e in mine)
        def label(item: tuple) -> str:  # a step sent back runs as its entry says (a major judgement: /write-prd)
            mine = [e for e in self.entries if e.get("step") == item[1] and e.get("stage") == item[2]
                    and e.get("command")] if item[0] == "step" else []
            return mine[0]["command"] if mine else item[3]
        out = {}
        for lane, items in plan.items():
            gates = [x for x in items if x[0] == "gate"]
            if gates and all(done(g) for g in gates):
                continue
            first = next((i for i, x in enumerate(items) if not done(x)), len(items))
            out[lane] = list(dict.fromkeys(label(x) for x in items[first:]))
        return out

    def gate_label(self, gid: str) -> str:
        """A gate in the lane's plan: its decider approves its pull request."""
        decider = pm.gate_decider(gid, self.kind) if gid in self.c["gates"] else ""
        return f"{gid} gate ({decider if decider not in ('', 'none') else 'a reviewer'} approves)"

    def loops(self) -> list[dict]:
        """Each review loop this item is in (a node with a workflow loop whose paper exists), the step entry or the
        wait behind another step alike — so it survives the commit that hands the work back (C43): its stage, its
        round in that stage (the validator's stage_round; else the paper's round), the cap, and the decision
        packet's status."""
        from prayog.commands import check
        out, seen = [], set()
        for e in self.entries:
            node = e.get("step") or (e.get("name") if e.get("type") in ("step", "review") else None)
            n = self.c["nodes"].get(node or "") or {}
            if not n.get("loop"):
                continue
            repo = next((r for r in self.p.all() if r.name == e.get("repo")), None) or (self.repos_for(node, {"at": {}}) or [None])[0]
            if not repo or (node, repo.name) in seen:
                continue
            seen.add((node, repo.name))
            path = check.handoff_path(node, self.iid, repo, {})[0]
            if not path or not path.is_file():
                continue
            doc = pm.artifact_doc(path)
            fresh = bool(self.stale_why(node, path))
            if fresh:  # an earlier pass's judgement: the loop is the stage this pass is in, no round of it run yet
                doc = {"stage": e.get("stage"), "history": doc.get("history")}
            art = pm.node_packet(node)
            files = pm.artifact_files(art, self.iid, repo) if art else []
            status = ""
            if files:
                text = (repo / files[0]).read_text(encoding="utf-8")
                status = pm.packet_status(pm.question_blocks(text), pm.packet_cycle(pm.packet_header(text)))
            outcome = (doc.get("handoff") or {}).get("outcome")
            mod = pm.rule(n["validator"]) if n.get("validator") else None
            stage = doc.get("stage")
            out.append({"node": node, "stage": stage,
                        "round": mod.stage_round(doc) if hasattr(mod, "stage_round") else doc.get("round") or 1,
                        "cap": pm.loop_cap(node), "outcome": outcome, "packet": status,
                        "live": not self.after_done(node, repo, {}) and outcome != "pass",
                        "author": pm.outcome_target(node, "findings", stage), "fresh": fresh})
        return out

    def repos_for(self, node: str, ctx: dict) -> list[Path]:
        if ctx.get("repo"):
            return [ctx["repo"]]
        g = self.c["gates"].get(node) or {}
        if g.get("repo_role") == "any" and "{id}" in str(self.c["branches"].get(g["merge"]["from"], "")):
            mine = [r for r in [self.p.meta, self.p.design, *self.p.services] if r] or [self.p.repo]  # per repo
            return [r for r in mine if any(v.get("drop-at") == node and self.holds(str(v.get("role")), r)
                                           for v in self.c["artifacts"].values())]
        role = self.node_repo_role(node)
        if role in self.c["role_profiles"]:
            return [self.p.home(role) or self.p.repo]
        return [self.p.repo] if self.p.role(self.p.repo) == "service" else self.p.services[:1]

    def open_label(self, b: dict) -> str:
        """What a wait is behind: a fork names its open lanes (a skipped branch is not what anyone waits for)."""
        if b.get("block") == "fork" and getattr(self, "_fork_open", {}).get(id(b)):
            return " and ".join(f"the {lane} lane" for lane in self._fork_open[id(b)])
        return str(graph.node_name(b) or b.get("id"))

    def seq(self, blocks, ctx: dict, top: bool = False) -> str:
        status = "done"
        for i, b in enumerate(blocks or []):
            s = self.block(b, ctx)
            if s == "open":
                for rest in blocks[i + 1:]:
                    if rest.get("block") != "stop":
                        name = graph.skill_of(graph.node_name(rest)) or rest.get("id")
                        lane = (self.c.get("gate_lanes") or {}).get(name) if rest.get("block") == "gate" \
                            else (self.c["nodes"].get(name) or {}).get("lane")
                        self.entries.append({"state": "waiting", "type": rest.get("block"), "name": name,
                                             **({"lane": lane} if lane else {}),
                                             "instance": self._inst(ctx), "reason": "after " + self.open_label(b)})
                return "open"
            if s == "partial":
                status = "partial"
        return status

    def _inst(self, ctx: dict) -> str | None:
        at = ctx.get("at") or {}
        parts = [ctx["repo"].name] if ctx.get("repo") and self.p.role(ctx["repo"]) == "service" else []
        parts += [f"{k} {v}" for k, v in at.items()]
        return " · ".join(parts) or None

    def block(self, b: dict, ctx: dict) -> str:
        t = b.get("block")
        if b.get("when") and t != "fork" and not self.cond(b["when"]):
            self.skip(b.get("lane") or (self.c["nodes"].get(graph.skill_of(graph.node_name(b)) or "") or {})
                      .get("lane") or "", graph.skill_of(graph.node_name(b)) or b.get("id"), b["when"])
            return "done"
        if t in ("step", "review"):
            return self.step(b, ctx)
        if t == "gate":
            return self.gate(b["id"], ctx)
        if t == "stop":
            return "done"
        if t == "fork":
            states = []
            for br in b.get("branches") or []:
                if br.get("when") and not self.cond(br["when"]):
                    self.skip(br.get("lane"), b.get("id"), br["when"])
                    states.append("done")
                else:
                    states.append(self.seq(br.get("body"), {**ctx, "lane": br.get("lane")}))
            self._fork_open = {**getattr(self, "_fork_open", {}),
                               id(b): [br.get("lane") for br, s in zip(b.get("branches") or [], states) if s != "done"]}
            return "done" if all(s == "done" for s in states) else "open"
        if t in ("parallel", "loop"):
            return self.parallel(b, ctx)
        return "done"

    def parallel(self, b: dict, ctx: dict) -> str:
        of = b.get("of")
        if b.get("from"):
            return self.parallel_from(b, ctx)
        if of == "repo":
            items = [r for r in self.p.services if any(pm.artifact_files(a, self.iid, r)
                                                      for a in self.c["artifacts"] if "{" not in a)]
            items = items or ([self.p.repo] if self.p.role(self.p.repo) == "service" else self.p.services)
            res = [self.seq(b.get("body"), {**ctx, "repo": r}) for r in items]
        elif of == "wave":
            repo = ctx.get("repo") or self.p.repo
            waves = pm.item_waves(repo, self.iid)
            if not waves:
                self.entries.append({"state": "waiting", "type": "loop", "name": b.get("id"),
                                     "instance": self._inst(ctx), "reason": "no waves yet (the spec plans them)"})
                return "open"
            res = []
            for w in sorted(waves):
                waits = self.plan_waits(repo, w)
                if waits:  # the signed plan orders this wave after others (references: plan-build)
                    self.entries.append({"state": "waiting", "type": "loop", "name": b.get("id"), "repo": repo.name,
                                         "instance": self._inst({**ctx, "repo": repo, "at": {"wave": str(w)}}),
                                         "reason": "plan: after " + ", ".join(waits)})
                    res.append("open")
                    break
                s = self.seq(b.get("body"), {**ctx, "at": {**ctx.get("at", {}), "wave": str(w)}})
                res.append(s)
                # a wave's tasks may start once every task of the earlier waves is merged (build-task), even
                # while the earlier wave is still being closed; stop at a wave with an unmerged task
                if s != "done" and self.open_tasks(repo, w):
                    break
            return "done" if len(res) == len(waves) and all(r == "done" for r in res) else "open"
        elif of == "task":
            repo = ctx.get("repo") or self.p.repo
            wave = int((ctx.get("at") or {}).get("wave", 0) or 0)
            tasks = [t.get("id") for t in pm.item_waves(repo, self.iid).get(wave, []) if t.get("id")]
            res = [self.seq(b.get("body"), {**ctx, "at": {**ctx.get("at", {}), "task": t}}) for t in tasks]
        else:
            res = [self.seq(b.get("body"), ctx)]
        done = sum(r == "done" for r in res)
        if res and done == len(res):
            return "done"
        return "partial" if b.get("join") == "incremental" and done else "open"

    def wave_done(self, repo: Path, wave: int) -> bool:
        """A wave is done when its closeout is signed (the wave gate), or — with no wave gate — every task of it
        is merged."""
        if self.signed_on("wave", repo, {"wave": str(wave)}):
            return True
        tasks = pm.item_waves(repo, self.iid).get(wave, [])
        return bool(tasks) and all(self.signed_on("task", repo, {"task": t.get("id")}) for t in tasks if t.get("id"))

    def open_tasks(self, repo: Path, wave: int) -> list[str]:
        """The wave's tasks not merged into feature/{id} yet (no task record there)."""
        return [t["id"] for t in pm.item_waves(repo, self.iid).get(wave, [])
                if t.get("id") and not self.signed_on("task", repo, {"task": t["id"]})]

    def plan_waits(self, repo: Path, wave: int) -> list[str]:
        """What a wave waits for under the signed plan (as merged on the solution-design repo's integration branch):
        the provider wave of each library it needs, and — for a wave that switches something on for users — of each
        api or event it needs. [] without a signed plan."""
        text = pm.signed_text(self.p.design, f"docs/plan/{self.iid}.md")
        if text is None:
            return []
        from prayog.rules.papers import plan as plan_lint
        design = self.p.design
        m = pm.manifest(text)[0] or {}
        enables = {(str(o.get("repo")).split("/")[-1], o.get("wave")) for o in m.get("order") or []
                   if isinstance(o, dict) and o.get("enables")}
        types = plan_lint.contract_types(design, self.iid)
        root = design.parent
        providers: dict[str, tuple[str, int]] = {}
        mine: dict = {}
        for r in [str(x).split("/")[-1] for x in m.get("covers") or []]:
            for w in plan_lint.waves(root, r, self.iid) or []:
                for ref in w.get("provides") or []:
                    providers[str(ref)] = (r, w["wave"])
                if r == repo.name and w["wave"] == wave:
                    mine = w
        out = []
        for ref in map(str, mine.get("needs") or []):
            prov = providers.get(ref)
            if not prov or prov == (repo.name, wave):
                continue
            kind = types.get(ref)
            if kind == "library" or ((repo.name, wave) in enables and kind in ("api", "event")):
                prov_repo = self.p.by_name(prov[0])
                if prov_repo is None or not self.wave_done(prov_repo, prov[1]):
                    out.append(f"{prov[0]} W{prov[1]} ({ref}, {'released' if kind == 'library' else 'live'})")
        return out

    def parallel_from(self, b: dict, ctx: dict) -> str:
        """Instances named by an artifact (graph v2): contracts from the solution, repos from the impact map."""
        of, insts = b.get("of"), self.instances(b["from"])
        if insts is None:
            producer = (self.c.get("sources") or {})[b["from"]]["artifact"]
            producer_lane = next((v.get("lane") for v in self.c["nodes"].values()
                                  if producer in (v.get("produces") or [])), None)
            if producer_lane and self.lane_skipped(producer_lane):  # e.g. one service repo: no solution lane
                insts = [(n, {"repo": n}) for n in self.p.service_names()] if of == "repo" else []
            else:
                self.entries.append({"state": "waiting", "type": "parallel", "name": b.get("id"),
                                     "reason": f"its {of}s come from the {producer}, not written yet"})
                return "open"
        res = []
        for key, inst in insts:
            if of == "contract":
                repo = self.p.by_name(str(inst.get("provider") or ""))
                at = {"contract": key, "version": str(inst.get("version") or "")}
            else:
                repo, at = self.p.by_name(key), {}
            if repo is None:
                name = str(inst.get("provider") or key)
                need = pm.setup_needed(self.p.meta, name) if self.p.facts else None
                if need:  # a repo the setup has not created yet (planned) or not been told of (missing)
                    what = ", ".join(f"{k} {need[k]}" for k in ("role", "stack", "team") if need[k]) or \
                        "its role, stack and owner team"
                    self.entries.append({"state": "waiting", "type": "parallel", "name": b.get("id"), "instance": key,
                                         "code": "waiting-on-setup", "setup": need,
                                         "reason": f"waiting-on-setup: the setup creates {name} ({what}) — it is "
                                                   f"{need['status']}; build continues once it is live and cloned"})
                else:
                    self.entries.append({"state": "waiting", "type": "parallel", "name": b.get("id"), "instance": key,
                                         "reason": f"clone {name} beside the meta repo"})
                res.append("open")
                continue
            unmet = self.needs_unmet(b.get("needs"), key)
            if unmet:
                self.entries.append({"state": "waiting", "type": "parallel", "name": b.get("id"), "repo": repo.name,
                                     "instance": key, "reason": f"waiting for {', '.join(unmet)}"})
                res.append("open")
                continue
            res.append(self.seq(b.get("body"), {**ctx, "repo": repo, "at": {**(ctx.get("at") or {}), **at}}))
        done = sum(r == "done" for r in res)
        if done == len(res):
            return "done"
        return "partial" if b.get("join") == "incremental" and done else "open"

    def needs_unmet(self, needs: dict | None, key: str) -> list[str]:
        """The upstream instances this instance waits for (`needs: {each: <parallel>, match: [fields]}`)."""
        if not needs:
            return []
        up = next((x for x in graph.flat(self.graph) if x.get("id") == needs["each"]), None)
        if not up or (up.get("when") and not self.cond(up["when"])):
            return []
        gid = next((x["id"] for x in graph.flat(up.get("body")) if x.get("block") == "gate"), None)
        out = []
        for k, inst in self.instances(up["from"]) or []:
            vals = []
            for f in needs["match"]:
                v = inst.get(f)
                vals += v if isinstance(v, list) else [v]
            if key in [str(x) for x in vals if x]:
                repo = self.p.by_name(str(inst.get("provider") or "")) or self.p.repo
                if not self.signed_on(gid, repo, {"contract": k, "version": str(inst.get("version") or "")}):
                    out.append(f"{gid} {k}")
        return out

    def covered(self, b: dict) -> tuple[bool, str]:
        """A `covers:` step is done when its artifact lists every instance whose gate is done."""
        up = next((x for x in graph.flat(self.graph) if x.get("id") == b["covers"]), None)
        gid = next((x["id"] for x in graph.flat((up or {}).get("body")) if x.get("block") == "gate"), None)
        ready = [k for k, _ in (self.instances(up["from"]) or []) if self.p.by_name(k)
                 and self.signed_on(gid, self.p.by_name(k), {})] if up and up.get("from") else []
        m = self.paper_manifest((b.get("produces") or [""])[0]) or {}
        have = [str(x) for x in m.get("covers") or []]
        if m and set(ready) <= set(have):
            return True, ""
        return False, (f"re-run: covers {have}, ready now {ready}" if m else f"covers the ready ones: {ready}")

    def after_done(self, node: str, repo: Path, at: dict) -> bool:
        """A gate downstream of the node (on its path) is done: the node is done, even if its papers were dropped."""
        for g in self.c["gates"]:
            if graph.ran_before(self.graph, node, g) and self.signed_on(g, repo, at):
                return True
        return False

    def step(self, b: dict, ctx: dict) -> str:
        node = b.get("skill")
        out = "done"
        if b.get("covers"):
            repo = self.p.home(self.node_repo_role(node)) or self.p.repo
            ok, why = self.covered(b)
            if ok:
                self.entries.append({"state": "done", "type": "step", "step": node, "repo": repo.name})
                return "done"
            claim = _git(repo, "config", "--get", f"prayog.claim.{self.iid}.{node}")
            self.entries.append({"state": "taken" if claim else "runnable", "type": "step", "step": node,
                                 "lane": (self.c["nodes"].get(node) or {}).get("lane"), "repo": repo.name,
                                 "command": f"/{node}", "reason": why, **({"by": claim} if claim else {})})
            return "open"
        for repo in self.repos_for(node, ctx):
            at = {k: v for k, v in (ctx.get("at") or {}).items() if k in ("task", "wave", "contract", "version")}
            staged = self.stage_state(b, repo)
            if self.after_done(node, repo, at):
                st, why = "done", ""
            elif staged:
                st, why = staged
            else:
                st, why = self.step_state(node, repo, at, (ctx.get("at") or {}).get("contract"))
            inst = (ctx.get("at") or {}).get("contract")
            claim = _git(repo, "config", "--get", f"prayog.claim.{self.iid}.{node}" + (f".{inst}" if inst else "")) \
                if st == "runnable" else ""
            lane = (self.c["nodes"].get(node) or {}).get("lane")
            e = {"state": "taken" if claim else st, "type": "step", "step": node, "lane": lane, "repo": repo.name,
                 "instance": self._inst({**ctx, "repo": repo}), "command": self.command(b),
                 "driver": pm.lane_driver(lane, repo),
                 **({"stage": b["stage"]} if b.get("stage") else {}),
                 **({"judge": True} if (self.c["lanes"].get(lane) or {}).get("judge") == node else {}),
                 # the step that resolves a gate's decision packet is its owner's, in person
                 **({"owner": ((self.c["lanes"].get(lane) or {}).get("personas") or [None])[0]}
                    if (self.c["nodes"].get(node) or {}).get("handoff_from") in pm.packet_artifacts().values()
                    else {})}
            if why:
                e["reason"] = why
            if claim:
                e["by"] = claim
            if st == "uncommitted":
                e["papers"], changer = self.uncommitted_papers(repo)
                if changer:
                    e["changed_by"] = changer
            finished = st in ("done", "uncommitted")  # an uncommitted step is written; what follows may be named
            owner = self.packet_waiting(node, repo) if finished and not self.after_done(node, repo, at) else []
            if owner:  # the judge handed its owner decisions to the owner: the owner's turn, then the judge again
                who = ", ".join(f"{b['id']} ({b['fields'].get('kind')})" for b in owner)
                res = pm.packet_resolver(next(g for g, a in pm.packet_artifacts().items() if a == pm.node_packet(node)))
                e.update(state="waiting", reason=f"after /{res} — the owner decides {who}")
                self.entries.append(e)
                self.entries.append({"state": "runnable", "type": "step", "step": res, "lane": lane,
                                     "repo": repo.name, "instance": e["instance"], "command": f"/{res}",
                                     "owner": next(iter({(pm.decision_kind(str(b['fields'].get('kind'))) or {})
                                                         .get("owner") for b in owner} - {None}), None),
                                     "reason": f"the owner decides {who} (decision packet awaiting-owner)"})
                out = "open"
                continue
            if finished and b.get("block") == "review" and not staged and not self.after_done(node, repo, at):
                back = self.review_sent_back(node, repo, at, e)
                if back:
                    if st == "uncommitted":  # the review's own papers still need their commit, whatever comes next
                        self.entries.append(dict(e, state="uncommitted"))
                    e.update(back)
            self.entries.append(e)
            if e["state"] not in ("done", "uncommitted", "skipped"):
                out = "open"
        return out

    def command(self, b: dict) -> str:
        """The step's command: a skill's later run in a stage of its own is named with it (/write-prd promote);
        a judge's run is the judge, whatever it judges."""
        stages = [x.get("stage") for x in self.blocks if x.get("skill") == b.get("skill")]
        later = b.get("block") == "step" and b.get("stage") and stages and b.get("stage") != stages[0]
        return f"/{b.get('skill')} {b['stage']}" if later else f"/{b.get('skill')}"

    @property
    def blocks(self) -> list[dict]:
        """The kind graph's step and review blocks, in walk order."""
        return check_mod().node_blocks(self.kind)

    def reached(self, repo: Path) -> list[str]:
        if repo.name not in self._reached:
            self._reached[repo.name] = check_mod().reached_nodes(self.kind, self.iid, repo)
        return self._reached[repo.name]

    def stage_state(self, b: dict, repo: Path) -> tuple[str, str] | None:
        """Where a node stands from the walk's papers (prayog check reached_nodes), or None to judge it on its own
        paper (step_state): a staged node is done once a node after it is reached — its stage passed; a node the
        step before it handed past is skipped (no-rival → the evaluation); a skill's later stage not reached yet
        is its next run."""
        names = [graph.node_name(x) for x in self.blocks]
        me = graph.node_name(b)
        if me not in names:
            return None
        i, got = names.index(me), self.reached(repo)
        prev = self.blocks[i - 1] if i else None
        if prev is not None and names[i - 1] in got and me not in got:
            path = check_mod().handoff_path(prev["skill"], self.iid, repo, {})[0]
            out = (pm.artifact_doc(path).get("handoff") or {}).get("outcome") if path else None
            tgt = pm.outcome_target(prev["skill"], str(out), prev.get("stage")) if out else None
            ahead = {graph.skill_of(n) for n in names[i + 1:]} - {graph.skill_of(n) for n in names[:i]}
            if tgt and tgt != b.get("skill") and tgt in ahead:  # handed forward past me, not sent back
                return "skipped", f"/{prev['skill']} handed on {out} to /{tgt}"
        if b.get("stage") and b.get("block") == "review" and me in got:
            path = check_mod().handoff_path(b["skill"], self.iid, repo, {})[0]
            doc = pm.artifact_doc(path) if path else {}
            out = (doc.get("handoff") or {}).get("outcome")
            behind = {graph.skill_of(n) for n in names[:i]}
            if doc.get("stage") == b["stage"] and out and out != "pass" \
                    and pm.outcome_target(b["skill"], str(out), b["stage"]) in behind:
                return None   # this stage's judge sent the work back: review_sent_back routes it, whatever follows
        if b.get("stage") and any(n in got for n in names[i + 1:]):
            return "done", ""
        first = next(n for n in names if graph.skill_of(n) == b.get("skill"))
        if b.get("stage") and me != first and me not in got:
            return "runnable", ""
        return None

    def review_sent_back(self, node: str, repo: Path, at: dict, e: dict) -> dict | None:
        """A review whose outcome is not pass sends the work back (its handoff.next): the authoring step runs
        again, and the review again once the work is newer than it — never the gate on a failed review."""
        from prayog.commands import check
        if not (self.c["nodes"].get(node) or {}).get("handoff_from"):
            return None  # a review block with no paper of its own (triage) sends nothing back
        path = check.handoff_path(node, self.iid, repo, at)[0]
        h = dict((pm.artifact_doc(path).get("handoff") or {}) if path else {})
        if not h or h.get("outcome") == "pass":
            return None
        h["next"] = pm.outcome_target(node, str(h.get("outcome")), e.get("stage"))  # derived from the contract
        doc = pm.artifact_doc(path)
        validator = (self.c["nodes"].get(node) or {}).get("validator")
        mod = pm.rule(validator) if validator else None
        rnd = mod.stage_round(doc) if hasattr(mod, "stage_round") else doc.get("round") or 1  # the cap's count
        cap = pm.loop_cap(node) if (self.c["nodes"].get(node) or {}).get("loop") else None
        found = judge_reasons(doc)
        author = next((x for x in reversed(self.entries) if x.get("step") == h.get("next")
                       and x.get("repo") == e.get("repo") and x.get("instance") == e.get("instance")), None)
        work = check.handoff_path(h["next"], self.iid, repo, at)[0] if author else None
        if work and work.is_file() and work.stat().st_mtime > path.stat().st_mtime:
            if author["state"] == "runnable":  # revised, its own check still fails: the judge's reasons stand (C41)
                author.update(command=f"/{h['next']}", reason="; ".join(
                    x for x in (author.get("reason"), f"/{node} round {rnd} found: {found}" if found else "") if x))
                return {"state": "waiting", "reason": f"after /{h.get('next')} revises (round {rnd} "
                                                      f"{h.get('outcome')})"}
            own = pm.outcome_target(node, "findings", e.get("stage"))   # the stage's own author
            mine = next((x for x in reversed(self.entries) if x.get("step") == own and x.get("repo") == e.get("repo")
                         and x.get("instance") == e.get("instance")), None) if own and own != h["next"] else None
            paper = check.handoff_path(own, self.iid, repo, at)[0] if mine else None
            if paper and paper.is_file() and paper.stat().st_mtime <= work.stat().st_mtime:
                # sent upstream (reshape): the upstream paper is revised, the stage's own paper not yet
                mine.update(state="runnable", command=f"/{own}",
                            reason=f"revise after /{h['next']} (round {rnd} {h.get('outcome')})")
                return {"state": "waiting", "reason": f"after /{own} revises (round {rnd} {h.get('outcome')})"}
            nxt = f"round {rnd + 1}" + (f" of {cap}" if cap else "")
            return {"state": "runnable", "reason": f"{nxt}: judge the revised work (round {rnd} found: {found})"
                    if found else f"{nxt}: re-review, revised after round {rnd}"}
        if author:
            author.update(state="runnable", command=f"/{h['next']}",
                          reason=f"revise: /{node} round {rnd} → {h.get('outcome')}" + (f" — {found}" if found else ""))
        elif h.get("next") in (self.c.get("nodes") or {}):  # sent back across lanes (a grounding → the live PRD)
            where = (self.repos_for(h["next"], {"at": {}}) or [None])[0]
            cmd = f"/{h['next']}" + (f" {h['mode']}" if h.get("mode") else "")
            if not any(x.get("step") == h["next"] and x.get("state") == "runnable" for x in self.entries):
                self.entries.append({"state": "runnable", "type": "step", "step": h["next"], "command": cmd,
                                     "lane": (self.c["nodes"][h["next"]] or {}).get("lane"),
                                     **({"repo": where.name} if where else {}),
                                     "reason": f"{node} in {e.get('repo')} sent it back ({h.get('outcome')})"})
        return {"state": "waiting", "reason": f"after /{h.get('next')} revises (round {rnd} {h.get('outcome')})"}

    def gate(self, gid: str, ctx: dict) -> str:
        why_off = None
        out = "done"
        for repo in self.repos_for(gid, ctx):
            try:
                why_off = pm.optional_gate_off(gid, repo)
            except Exception:
                why_off = None
            at = {k: v for k, v in (ctx.get("at") or {}).items() if k in ("task", "wave", "contract", "version")}
            if why_off:
                self.entries.append({"state": "skipped", "type": "gate", "gate": gid, "repo": repo.name,
                                     "instance": self._inst({**ctx, "repo": repo}), "reason": why_off})
                continue
            merged, open_ = self.gate_prs(gid, repo, at)
            done = bool(merged) or self.signed_on(gid, repo, at) or self.after_done(gid, repo, at)
            team = self.team(gid, repo)
            e = {"state": "done" if done else "runnable", "type": "gate", "gate": gid, "repo": repo.name,
                 "instance": self._inst({**ctx, "repo": repo}), "who": team, "lane": self.gate_lane(gid),
                 **({"pr": merged["number"]} if merged else {})}
            if done:
                self.stale_signed(gid, repo, e)
            else:
                self.sent_back(gid, repo, at, e, open_)
                if e["state"] == "runnable" and open_:  # its pull request judges the facts (the prayog check)
                    if self.pr_node(gid):
                        self.entries.append({"state": "done", "type": "step", "step": "open-pr", "repo": repo.name,
                                             "lane": e.get("lane"), "instance": e.get("instance"),
                                             "pr": open_["number"]})
                    e.update(pr=open_["number"], act=self.approval(open_, team))
                elif e["state"] == "runnable":
                    refusals = self.gate_refusals(gid, repo, at)
                    if refusals:  # say why it does not proceed; whoever runs the walk resolves it
                        e.update(state="blocked", reason=_why(refusals, f"prayog check {gid} {self.iid} prints them all"))
                    else:  # the facts pass: the gate's pull request opens before anyone approves it
                        self.open_pr_step(gid, repo, e, at)
            self.entries.append(e)
            if not done:
                out = "open"
        return out


    def pr_node(self, gid: str) -> str | None:
        """The external action that opens the gate's pull request (forge open_pr whose pass is the gate)."""
        return next((n for n, v in self.c["nodes"].items() if v.get("type") == "external-action"
                     and (v.get("forge") or {}).get("action") == "open_pr"
                     and (v.get("outcomes") or {}).get("pass") == gid), None)

    def gate_branches(self, gid: str, repo: Path, at: dict) -> tuple[str, str]:
        """The gate's pull request: from its head branch (gates.<gate>.merge.from) into its base (merge.into)."""
        m = self.c["gates"][gid]["merge"]
        br, vals = self.c["branches"], {"kind": self.kind, "id": self.iid, "lane": m.get("lane", ""), **(at or {})}

        def name(key: str) -> str:
            if key == "integration":
                return pm.integration_name(repo) or str(br["roles"]["integration"]["default"])
            t = br.get(key) if isinstance(br.get(key), str) else ((br.get("roles") or {}).get(key) or {}).get("default")
            try:
                return str(t or key).format(**vals)
            except (KeyError, IndexError):
                return str(t or key)
        return name(m.get("from", "work")), name(m.get("into", "integration"))

    def open_pr_step(self, gid: str, repo: Path, e: dict, at: dict) -> None:
        """No pull request of the gate is open (a repo with no remote has none): opening it is the lane's next step
        and the gate waits for it; a gate no open_pr action leads to is approved on the pull request its team opens."""
        head, into = self.gate_branches(gid, repo, at)
        if not self.pr_node(gid):
            e["act"] = f"{e['who']} approves the pull request from {head} into {into}"
            return
        unread = "" if self.item_prs(repo) is not None or not _git(repo, "remote") else \
            f"whether a pull request from {head} is open: gh could not list the pull requests"
        self.entries.append({"lane": e.get("lane"), "repo": repo.name, "instance": e.get("instance"), "type": "step",
                             "step": "open-pr", "state": "runnable", "command": "/open-pr",
                             "note": f"a ready pull request from {head} into {into}, not a draft"
                                     + (f" ({pm.unchecked_line(unread)})" if unread else "")})
        e.update(state="waiting", reason="after /open-pr — the gate is approved on its pull request")

    def gate_lane(self, gid: str) -> str | None:
        """The lane whose papers the gate signs (contract gate_lanes), else the lane of the step before it."""
        lane = (self.c.get("gate_lanes") or {}).get(gid)
        if lane:
            return lane
        before = next((x for x in reversed(self.entries) if x.get("step")), None)
        return (before or {}).get("lane")

    def uncommitted_papers(self, repo: Path) -> tuple[list[str], str | None]:
        """The item's uncommitted papers in the repo, and the step that changed them when it is not the step
        that owns the paper: a decision packet written beside them is the owner's review or decisions."""
        out = _git(repo, "status", "--porcelain", "--untracked-files=all")
        paths = [ln.split(maxsplit=1)[1] for ln in out.splitlines() if pm.names_item(ln, self.iid)]
        gates = {a: g for g, a in pm.packet_artifacts().items()}
        for rel in paths:  # the owner answered in the packet since the last commit: the packet's resolve step wrote it
            if pm.artifact_at(repo / rel) not in gates:
                continue
            def answered(text: str) -> set[str]:
                return {b["id"] + str(b["fields"].get("answer")) for b in pm.question_blocks(text)
                        if not pm.blank(b["fields"].get("answer")) and b["fields"].get("answered-by") == "owner"}
            if answered((repo / rel).read_text(encoding="utf-8")) - answered(_git(repo, "show", f"HEAD:{rel}")):
                return paths, pm.packet_resolver(gates[pm.artifact_at(repo / rel)])
        return paths, None

    def gate_refusals(self, gid: str, repo: Path, at: dict) -> list[str]:
        """What the gate's own script refuses on the facts now (its refusals only, nothing written)."""
        script = (self.c["gates"].get(gid) or {}).get("script")
        if not script:
            return []
        try:
            mod = pm.rule(script)
            extra = {"instance": at} if "instance" in mod.gate.__code__.co_varnames else {}
            out = mod.gate(self.iid, self.kind, repo, gid, **extra)
        except Exception:  # noqa: BLE001 — a gate that cannot be evaluated here is the signer's to run
            return []
        return [r for r in out or [] if r]

    def sent_back(self, gid: str, repo: Path, at: dict, e: dict, pr: dict | None = None) -> None:
        """A hold at the pull request, or a Request-changes review on its head, sends the version back — the
        producer runs again until its papers change (a push), then the review, then the gate; each Request-changes
        review is a gate round, and at the cap (gate_rounds) the owner decides."""
        st = pm.send_back_state(self.kind, gid, self.iid, repo, at)
        asked = [r for r in (pr or {}).get("reviews") or [] if r.get("state") == "CHANGES_REQUESTED"]
        decisive = [r for r in (pr or {}).get("reviews") or [] if r.get("state") in ("APPROVED", "CHANGES_REQUESTED")]
        rounds = len(asked) + (st["refusals"] if st else 0)
        if decisive and decisive[-1]["state"] == "CHANGES_REQUESTED" and decisive[-1].get("commit") == pr.get("headRefOid"):
            node, _ = pm.send_back_route(self.kind, gid, "gate")
            if node:
                why = (f"revise: changes requested on PR #{pr['number']} by {decisive[-1].get('author')} "
                       f"(round {rounds})")
                mine = next((x for x in reversed(self.entries) if x.get("step") == node and x.get("repo") == e["repo"]
                             and x.get("instance") == e["instance"]), None)
                if mine:
                    mine.update(state="runnable", reason=why)
                    mine.pop("by", None)
                else:
                    self.entries.append({"state": "runnable", "type": "step", "step": node, "repo": e["repo"],
                                         "instance": e["instance"], "command": f"/{node}", "reason": why,
                                         "lane": (self.c["nodes"].get(node) or {}).get("lane")})
                e.update(state="waiting", reason=f"after /{node} (changes requested on PR #{pr['number']}, "
                                                 f"round {rounds})")
                return
        if not st:
            cap = int(self.c["gate_rounds"])
            if asked and rounds >= cap:
                k = (self.c["gates"].get(gid) or {}).get("escalation")
                e["reason"] = (f"last round: {rounds} Request-changes reviews (gate_rounds) — another is a {k} "
                               f"question to its owner (references/escalation.md)")
            return
        last, where = st["last"], ("held at the pull request" if st["last"].get("at") == "pr" else "refused at the gate")
        if st["pending"]:
            node = last["work"] if st["pending"] == "work" else last["review"]
            mine = next((x for x in reversed(self.entries) if x.get("step") == node and x.get("repo") == e["repo"]
                         and x.get("instance") == e["instance"]), None)
            why = (f"revise: {where} (round {last['round']}) — {_clip(str(last.get('reason')), 110)}"
                   if st["pending"] == "work" else f"re-review: revised after it was {where} (round {last['round']})")
            if mine:
                mine.update(state="runnable", reason=why)
                mine.pop("by", None)
            else:
                self.entries.append({"state": "runnable", "type": "step", "step": node, "repo": e["repo"],
                                     "instance": e["instance"], "command": f"/{node}", "reason": why,
                                     "lane": (self.c["nodes"].get(node) or {}).get("lane")})
            e.update(state="waiting", reason=f"after /{node} ({where}, round {last['round']})")
            return
        esc = st["escalation"] or {}
        if esc.get("decision") == "stop":
            e.update(state="blocked", reason=f"stopped by its owner at the cap ({esc.get('question')})")
            self.stopped = self.stopped or f"the {gid} gate ({esc.get('question')})"
        elif esc.get("decision") == "accept":
            e["reason"] = f"the owner accepted at the cap ({esc.get('question')}): sign, the findings as callouts"
        elif rounds >= st["cap"]:
            k = (self.c["gates"].get(gid) or {}).get("escalation")
            e["reason"] = (f"last round: {rounds} refusals (gate_rounds) — another refusal is a {k} "
                           f"question to its owner (prayog send-back prints how)")


# ------------------------------------------------------------------ inference and rendering
def infer_item(repo: Path) -> tuple[str | None, list[str]]:
    """The item from the checked-out branch, else the only item with artifacts here; else the choices."""
    br = _git(repo, "branch", "--show-current")
    named = pm.item_from_branch(br or "", repo)
    if named:
        return named, []
    ids = set()
    for art, spec in pm.contract()["artifacts"].items():
        root = str(spec["path"]).split("{id}")[0]
        d = repo / root
        if root and d.is_dir():
            for p in d.iterdir():
                hit = re.match(r"^([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)", p.name)
                if hit:
                    ids.add(hit.group(1))
    ids = sorted(ids)
    return (ids[0], []) if len(ids) == 1 else (None, ids)


def _name(e: dict) -> str:
    if e.get("step"):
        return f"/{e['step']}"
    if e.get("gate"):
        return f"{e['gate']} gate"
    if e.get("type") in ("step", "review"):
        return f"/{e.get('name')}"
    return f"{e.get('name')} gate" if e.get("type") == "gate" else f"{e.get('name')}"


def render(fr: dict, full: bool = False, me: str | None = None) -> str:
    """What happens next, as plain lines a person and an agent read the same way (no box, no columns), told
    from the lane the next step belongs to: a review loop while it is live; papers that only need their commit
    and the step that changed them; the next step, who runs it and why; what is blocked or taken; what is
    still pending in the lane, ending at its gate; what is done in it. Nothing beyond the lane."""
    if fr.get("error"):
        return f"Next for {fr['item']}: {fr['error']}"
    fr = dict(fr, entries=[dict(e, state="runnable", reason="your claim") if e["state"] == "taken" and me and
                           e.get("by") == me else e for e in fr["entries"]])
    entries = fr["entries"]
    if fr["done"]:
        return f"Next for {fr['item']} ({fr['kind']}): nothing — the item is complete."
    held = [f"- Held: {fr['held']} — the item is paused; nothing runs until the label is removed."] \
        if fr.get("held") else []
    acting = ("uncommitted", "runnable", "blocked", "taken", "stale", "elsewhere")
    lane = next((e.get("lane") for st in acting for e in entries
                 if e["state"] == st and e.get("lane")), None)
    inlane = [e for e in entries if not lane or e.get("lane") in (lane, None)]
    lines = [f"Next for {fr['item']} ({fr['kind']})" + (f" — {lane} lane:" if lane else ":")] + held

    def where(e: dict) -> str:
        inst = e.get("instance") or ""
        inst = inst[len(e.get("repo", "")):].lstrip(" ·") if e.get("repo") and inst.startswith(e["repo"]) else inst
        return (f" in {e['repo']}" if e.get("repo") else "") + (f" ({inst})" if inst else "")

    def what(e: dict) -> str:  # the exact command, item id included, so any runner can act on the line
        if not e.get("command"):
            return _name(e)
        cmd = e["command"]
        if fr["item"] in cmd:
            return cmd
        return f"{cmd.split()[0]} {fr['item']}" + "".join(f" {w}" for w in cmd.split()[1:])

    live = [lp for lp in fr.get("loops") or [] if lp.get("live", lp.get("outcome") != "pass")]
    for lp in live:  # live until its judge passes the stage
        pair = (f"/{lp['author']} ↔ /{lp['node']}" if lp.get("author") else f"/{lp['node']}") \
            + (f" {lp['stage']}" if lp.get("stage") else "")
        lines.append(f"- Loop: {pair}, round {lp['round']} of {lp['cap']} → {lp['outcome'] or 'open'}"
                     + (f"; decision packet {lp['packet']}" if lp.get("packet") else "") + ".")
    work = str(pm.contract()["branches"]["work"]).format(kind=fr["kind"], id=fr["item"])
    pending = [e for e in entries if e["state"] == "uncommitted"]
    for repo in dict.fromkeys(e.get("repo") for e in pending):  # one line per repo: every paper it holds
        es = [e for e in pending if e.get("repo") == repo]
        by = next((e["changed_by"] for e in es if e.get("changed_by")), None) or es[-1].get("step")
        papers = list(dict.fromkeys(p for e in es for p in e.get("papers") or []))
        lines.append(f"- Commit first: /{by}" + (f" changed {', '.join(papers)}" if papers else " is written")
                     + (f" in {repo}" if repo else "") + f" — commit on the work branch {work} (/commit-workspace), "
                     "never on the integration branch.")
    for e in [x for x in entries if x["state"] == "stale"]:
        lines.append(f"- Stale: {_name(e)}{where(e)} — {e.get('reason', '')}.")
    for e in [x for x in entries if x["state"] == "runnable"]:
        if e.get("gate"):  # the engine says the act: the decider team approves the gate's pull request, or it merges
            act = e.get("act") or f"{e.get('who')} approves the {e['gate']} gate's pull request"
            lines.append(f"- {'Merge' if act.startswith('merge ') else 'Approval'}: {act.removeprefix('merge ')}"
                         f"{where(e)}" + (f". Why: {e['reason']}" if e.get("reason") else "") + ".")
            continue
        who = (e["note"] if e.get("note")
               else "a new chat or a sub-agent given only the files" if e.get("judge")
               else "an agent may run it" if e.get("driver") == "agent"
               else f"{e['owner']}, in person — a human skill" if e.get("owner") else "")
        lines.append(f"- {'Then run' if pending else 'Run'} {what(e)}{where(e)}" + (f" ({who})" if who else "")
                     + (f". Why: {e['reason']}" if e.get("reason") else "") + ".")
    for e in [x for x in entries if x["state"] == "elsewhere"]:
        lines.append(f"- Elsewhere: {_name(e)}{where(e)} — {e.get('reason', '')}.")
    for e in [x for x in entries if x["state"] == "blocked"]:
        lines.append(f"- Blocked: {_name(e)}{where(e)} — {e.get('reason', '')}.")
    for e in [x for x in entries if x["state"] == "taken"]:
        lines.append(f"- Taken: {_name(e)}{where(e)} by {e.get('by')} — if that session has ended (a stop releases "
                     f"it), free it: prayog claim {e.get('step')} {fr['item']} --release.")
    for e in [x for x in inlane if x["state"] == "skipped"]:
        lines.append(f"- Skipped: {_name(e)}{where(e)} — {e.get('reason', '')}.")
    if full:
        for e in [x for x in entries if x["state"] == "waiting"]:
            lines.append(f"- Waiting: {_name(e)}{where(e)}" + (f" — {e['reason']}" if e.get("reason") else "") + ".")
    if "pending" in fr:  # the lane's steps through its gate, from the contract
        left = (fr["pending"] or {}).get(lane) or []
    else:
        left = list(dict.fromkeys(_name(x) for x in inlane if x["state"] in ("runnable", "waiting", "blocked",
                                  "taken", "stale") and (not lane or x.get("lane") == lane)))
    if left:
        lines.append(f"- Pending in the {lane} lane: " + ", ".join(left) + ".")
    again = {x.get("step") for x in entries if x["state"] in ("runnable", "waiting", "taken", "blocked")}
    done = [x for x in inlane if x["state"] in ("done", "uncommitted") and x.get("step") not in again - {None}
            and (not lane or x.get("lane") == lane)]
    names = list(dict.fromkeys(_name(d) + (" signed" if d.get("gate") else "") for d in done))
    for lp in fr.get("loops") or []:  # a loop reads as one pair with its rounds, so far while it runs
        a, j = f"/{lp.get('author')}", f"/{lp['node']}"
        if not lp.get("author") or lp.get("fresh") \
                or (lane and (pm.contract()["nodes"].get(lp["node"]) or {}).get("lane") != lane):
            continue   # a loop no round of this pass has run is no pair yet
        at = next((i for i, n in enumerate(names) if n in (a, j)), len(names))
        names = [n for n in names if n not in (a, j)]
        rounds = f"{lp['round']} round{'s' if lp['round'] != 1 else ''}"
        stage = f" {lp['stage']}" if lp.get("stage") else ""
        names.insert(min(at, len(names)), f"{a} ↔ {j}{stage} ({rounds}{' so far' if lp in live else ''})")
    if names:
        lines.append(f"- Done in the {lane} lane: " + ", ".join(names) + "." if lane else "- Done: " + ", ".join(names) + ".")
    before = [x for x in entries if x["state"] == "done" and lane and x.get("lane") not in (lane, None)]
    if before and not done:  # the lane just opened: close the one before it in one line, with how it ended
        last = before[-1]
        lines.append(f"- Done in the {last['lane']} lane: {_name(last)}" + (" signed." if last.get("gate") else "."))
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    argv = argv[1:]  # argv[0] is the program name
    args = [a for a in argv if not a.startswith("--")]
    opt = {argv[i]: argv[i + 1] for i in range(len(argv) - 1) if argv[i] in ("--repo", "--kind", "--step")}
    repo = Path(opt.get("--repo", ".")).resolve()
    iid = args[0] if args and not args[0].startswith("-") and args[0] not in opt.values() else None
    if not iid:
        iid, choices = infer_item(repo)
        if not iid:
            print("Which item? " + (", ".join(choices) if choices else "none found here — pass the item id"))
            return 2
    fr = Frontier(repo, iid, opt.get("--kind")).run()
    if "--step" in opt:
        hits = [e for e in fr["entries"] if e.get("step") == opt["--step"]]
        print(json.dumps(hits, indent=1) if "--json" in argv else
              "\n".join(f"{e['state']}: /{e['step']} in {e['repo']}" + (f" — {e['reason']}" if e.get("reason") else "")
                        for e in hits) or f"/{opt['--step']} is not on {iid}'s path yet")
        return 0
    print(json.dumps(fr, indent=1) if "--json" in argv else render(fr, full="--all" in argv, me=_git(repo, "config", "user.name") or None))
    return 0
