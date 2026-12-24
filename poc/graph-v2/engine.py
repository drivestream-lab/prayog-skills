"""PoC graph v2 engine: loads the flow (workflow-v2.yaml) and the rules (contract-v2.yaml), reads state from
the sandbox files, and computes the frontier, staleness, claims and signer rules. See FORMATS.md."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import subprocess
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
WORKFLOW = HERE / "workflow-v2.yaml"
CONTRACT = HERE / "contract-v2.yaml"
SCENARIO = HERE / "scenario.yaml"
META = "poc-meta"


class Refusal(Exception):
    """What is wrong and the fix."""


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_yaml(p: Path):
    return yaml.safe_load(Path(p).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ graph (DAG) — used by the golden check
def dag(blocks, preds):
    """Nodes (name, type, preds) of a block graph; returns (nodes, exits). A fork or a parallel/loop body
    takes the entry preds; its exits are the union of its branches' exits."""
    nodes, cur = [], list(preds)
    for b in blocks or []:
        if not isinstance(b, dict):
            continue
        t = b.get("block")
        if t in ("step", "review", "gate"):
            name = b.get("skill") or b.get("id")
            nodes.append((name, "gate" if t == "gate" else "step", tuple(cur)))
            cur = [name]
        elif t in ("parallel", "loop"):
            sub, cur = dag(b.get("body"), cur)
            nodes += sub
        elif t == "fork":
            exits = []
            for br in b.get("branches") or []:
                sub, ex = dag(br.get("body"), cur)
                nodes += sub
                exits += ex
            cur = exits or cur
    return nodes, cur


def gate_walk(graph, gate: str) -> list[str]:
    """The steps a gate checks: every step between the gate and its nearest upstream gates, on its own
    branch(es), in graph order. Replaces rc.8's 'steps since the previous gate on a flattened line'."""
    nodes, _ = dag(graph, [])
    preds = {n: p for n, _, p in nodes}
    kinds = {n: t for n, t, _ in nodes}
    order = [n for n, _, _ in nodes]
    seen, out, stack = set(), set(), list(preds.get(gate, ()))
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        if kinds.get(n) == "gate":
            continue
        out.add(n)
        stack += preds.get(n, ())
    return [n for n in order if n in out]


# ------------------------------------------------------------------ the programme (sandbox)
def find_root(start: Path | None = None) -> Path:
    env = os.environ.get("POC_HOME")
    if env:
        return Path(env).resolve()
    p = (start or Path.cwd()).resolve()
    for d in [p, *p.parents]:
        if (d / ".poc-root").exists():
            return d
    raise Refusal("not inside a PoC sandbox — run from a folder under poc-graph-v2/ (or set POC_HOME)")


def frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---\n")
    return (yaml.safe_load(head) or {}), body


def write_artifact(path: Path, data: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("---\n" + yaml.safe_dump(data, sort_keys=False, allow_unicode=True) + "---\n" + body.rstrip() + "\n",
                    encoding="utf-8")


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else "missing"


def git(repo: Path, *args, check=True) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if check and r.returncode:
        raise Refusal(f"git {' '.join(args)} failed in {repo.name}: {r.stderr.strip()}")
    return r.stdout.strip()


class Ctx:
    def __init__(self, item, kind, lane=None, of=None, inst=None, key=None):
        self.item, self.kind, self.lane, self.of, self.inst, self.key = item, kind, lane, of, inst, key

    def but(self, **kw):
        c = Ctx(self.item, self.kind, self.lane, self.of, self.inst, self.key)
        for k, v in kw.items():
            setattr(c, k, v)
        return c


class Programme:
    def __init__(self, root: Path | None = None):
        self.root = root or find_root()
        self.wf = load_yaml(WORKFLOW)
        self.ct = load_yaml(CONTRACT)
        self.scn = load_yaml(SCENARIO) if SCENARIO.exists() else {}
        self.catalog = (load_yaml(self.repo(META) / "config/service-catalog.yaml") or {}).get("services") or {}
        self.gov = load_yaml(self.repo(META) / "config/governance.yaml") or {}
        self._figma_cache: dict = {}
        self.check()

    # ---- load checks (the contract refuses a bad setup before any walk)
    def check(self) -> None:
        conds = set(self.ct.get("conditions") or {})
        used = set()

        def walk(blocks):
            for b in blocks or []:
                if isinstance(b, dict):
                    if b.get("when"):
                        used.add(b["when"])
                    for br in b.get("branches") or []:
                        if br.get("when"):
                            used.add(br["when"])
                        walk(br.get("body"))
                    walk(b.get("body"))
        for k in (self.wf.get("kinds") or {}).values():
            walk(k.get("graph"))
        bad = (used - conds) | (used - set(COND))
        if bad:
            raise Refusal(f"workflow uses conditions the contract does not declare or the engine cannot compute: "
                          f"{sorted(bad)}")
        for lane, spec in (self.ct.get("lanes") or {}).items():
            if (self.gov.get("lanes") or {}).get(lane, {}).get("enabled") and spec.get("status") == "provisioned":
                missing = [s for s in spec.get("skills") or [] if not self.skill_installed(s)]
                if missing:
                    raise Refusal(f"lane {lane} is enabled in governance but its skills are not installed in {META}: "
                                  f"{', '.join(missing)} — install them (setup.sh --with-ux-skills) or set "
                                  f"lanes.{lane}.enabled: false")

    def skill_installed(self, skill: str) -> bool:
        return (self.repo(META) / ".cursor/skills" / skill / "SKILL.md").exists()

    # ---- paths
    def repo(self, name: str) -> Path:
        return self.root / name

    def rel(self, p: Path) -> str:
        return str(p.resolve().relative_to(self.root.resolve()))

    def kind_of(self, item: str) -> str:
        fm, _ = frontmatter(self.repo(META) / f"docs/prd/{item}.md")
        return fm.get("kind") or "initiative"

    def art_repo(self, art: str, ctx: Ctx) -> str:
        where = self.ct["artifacts"][art]["repo"]
        if where == "meta":
            return META
        if where == "provider":
            return ctx.inst["provider"]
        return ctx.key  # instance

    def art_path(self, art: str, ctx: Ctx) -> Path:
        a = self.ct["artifacts"][art]
        inst = ctx.inst or {}
        p = a["path"].format(id=ctx.item, contract=inst.get("id", ""), version=inst.get("version", ""), repo=ctx.key or "")
        return self.repo(self.art_repo(art, ctx)) / p

    def gate_repo(self, gid: str, ctx: Ctx) -> str:
        at = self.ct["gates"][gid]["at"]
        return META if at == "meta" else ctx.inst["provider"] if at == "provider" else ctx.key

    def receipt_path(self, gid: str, ctx: Ctx) -> Path:
        suffix = f"-{ctx.key}" if ctx.key else ""
        return self.repo(self.gate_repo(gid, ctx)) / f"docs/receipts/{ctx.item}/{gid}{suffix}.json"

    def branch(self, ctx: Ctx) -> str:
        b = self.ct["branches"]
        if ctx.lane == "pm":
            return b["work"].format(kind=ctx.kind, id=ctx.item)
        if ctx.key and ctx.of != "repo":
            return b["lane_instance"].format(kind=ctx.kind, id=ctx.item, lane=ctx.lane, instance=ctx.key)
        return b["lane"].format(kind=ctx.kind, id=ctx.item, lane=ctx.lane)

    # ---- records
    def questions(self, item: str) -> list[dict]:
        p = self.repo(META) / f"docs/questions/{item}.yaml"
        return (load_yaml(p) or []) if p.exists() else []

    def save_questions(self, item: str, qs: list[dict]) -> None:
        p = self.repo(META) / f"docs/questions/{item}.yaml"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(yaml.safe_dump(qs, sort_keys=False, allow_unicode=True), encoding="utf-8")

    def receipt(self, gid: str, ctx: Ctx) -> dict | None:
        p = self.receipt_path(gid, ctx)
        return json.loads(p.read_text()) if p.exists() else None

    def skip_path(self, item: str, lane: str) -> Path:
        return self.repo(META) / f"docs/skips/{item}/{lane}.json"

    def record_skip(self, item, lane, block, cond) -> Path:
        p = self.skip_path(item, lane)
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({"item": item, "lane": lane, "block": block, "condition": cond, "value": False,
                                     "reason": (self.ct.get("conditions") or {}).get(cond, cond) + " — false",
                                     "at": now()}, indent=1) + "\n")
        return p

    def claim_of(self, repo: str, branch: str) -> str | None:
        r = self.repo(repo)
        if not git(r, "branch", "--list", branch, check=False):
            return None
        return git(r, "config", f"branch.{branch}.claimedby", check=False) or "unknown"

    def claim(self, repo: str, branch: str, actor: str) -> None:
        r = self.repo(repo)
        by = self.claim_of(repo, branch)
        if by and by != actor:
            raise Refusal(f"taken by {by}: {branch} in {repo} — ask {by}, or release it with `poc release`")
        if not by:
            git(r, "branch", branch)
            git(r, "config", f"branch.{branch}.claimedby", actor)

    def release(self, repo: str, branch: str) -> None:
        r = self.repo(repo)
        if git(r, "branch", "--list", branch, check=False):
            git(r, "branch", "-D", branch)
            git(r, "config", "--remove-section", f"branch.{branch}", check=False)

    # ---- instances
    def instances(self, source: str, ctx: Ctx) -> list[tuple[str, dict]] | None:
        src = self.ct["sources"][source]
        p = self.art_path(src["artifact"], ctx.but(inst=None, key=None))
        if not p.exists():
            return None
        fm, _ = frontmatter(p)
        rows = fm.get(src["field"]) or []
        if src.get("select") == "in":
            answers = {q["q"]: q for q in self.questions(ctx.item)}
            keep = []
            for r in rows:
                if r.get("verdict") == "in":
                    keep.append(r)
                elif r.get("verdict") == "maybe":
                    q = answers.get(r.get("q")) or {}
                    if q.get("answer") and (q.get("options") or {}).get(q["answer"]) == "in":
                        keep.append(r)
            rows = keep
        return [(r[src["key"]], r) for r in rows]

    # ---- conditions
    def cond(self, name: str | None, ctx: Ctx) -> bool:
        return True if not name else bool(COND[name](self, ctx))

    # ---- identities, signers
    def ident(self, actor: str) -> dict:
        i = (self.ct.get("identities") or {}).get(actor)
        if not i:
            raise Refusal(f"unknown identity {actor!r} — one of {', '.join(self.ct['identities'])}")
        return i

    def needed(self, gid: str, ctx: Ctx) -> list[str]:
        out = []
        for s in self.ct["gates"][gid]["signers"]:
            if s == "owner:provider":
                out.append(self.catalog[ctx.inst["provider"]]["owner"])
            elif s == "owner:consumers":
                out += [self.catalog[c]["owner"] for c in ctx.inst.get("consumers") or []]
            elif s == "owner:instance":
                out.append(self.catalog[ctx.key]["owner"])
            else:
                out.append(s)
        return list(dict.fromkeys(out))

    def authors(self, gid: str, ctx: Ctx) -> set[str]:
        out = set()
        for art in self.ct["gates"][gid]["signs"]:
            p = self.art_path(art, ctx)
            if p.exists():
                out.add(frontmatter(p)[0].get("actor"))
        return {a for a in out if a}

    def eligible(self, gid: str, ctx: Ctx, teams: list[str]) -> list[str]:
        types = self.ct["autonomy"]["sign"].get(gid) or []
        authors = self.authors(gid, ctx)
        return [n for n, i in self.ct["identities"].items()
                if i["type"] in types and n not in authors and set(i["teams"]) & set(teams)]

    # ---- upstream + staleness
    def upstream(self, gid: str, ctx: Ctx) -> list[tuple[str, Ctx]]:
        base = ctx.but(of=None, inst=None, key=None)
        out = []
        for tok in self.ct["gates"][gid].get("upstream") or []:
            name, _, mod = tok.partition("@")
            if not mod:
                out.append((name, base))
            elif mod == "related":
                for key, c in self.instances("solution.contracts", base) or []:
                    if ctx.key == c["provider"] or ctx.key in (c.get("consumers") or []):
                        out.append((name, base.but(of="contract", inst=c, key=key, lane="contract")))
            elif mod == "if-ran":
                if not self.skip_path(ctx.item, name).exists() and (self.gov.get("lanes") or {}).get(name, {}).get("enabled"):
                    out.append((name, base))
            elif mod == "covered":
                plan = self.art_path("plan", base)
                for r in (frontmatter(plan)[0].get("covers") or []) if plan.exists() else []:
                    out.append((name, base.but(of="repo", inst={"repo": r}, key=r, lane="spec")))
        return out

    def pinned(self, gid: str, ctx: Ctx) -> dict[str, str]:
        """Digests a receipt pins: the gate's own signed artifacts and its upstream gates' signed artifacts."""
        paths = [self.art_path(a, ctx) for a in self.ct["gates"][gid]["signs"]]
        for ug, uc in self.upstream(gid, ctx):
            paths += [self.art_path(a, uc) for a in self.ct["gates"][ug]["signs"]]
        return {self.rel(p): sha(p) for p in paths}

    def figma_pins(self, gid: str, ctx: Ctx) -> dict[str, str]:
        """Figma node hashes a receipt pins (the ux artifact's evidence, own or upstream)."""
        import verify
        out = {}
        arts = [(a, ctx) for a in self.ct["gates"][gid]["signs"]]
        for ug, uc in self.upstream(gid, ctx):
            arts += [(a, uc) for a in self.ct["gates"][ug]["signs"]]
        for art, c in arts:
            if self.ct["artifacts"][art].get("evidence") != "figma":
                continue
            p = self.art_path(art, c)
            if not p.exists():
                continue
            for s in frontmatter(p)[0].get("screens") or []:
                ev = s.get("evidence") or {}
                key = f"figma:{ev.get('file')}:{ev.get('node')}"
                if key not in self._figma_cache:
                    self._figma_cache[key] = verify.figma_node_hash(ev.get("file"), ev.get("node"))
                out[key] = self._figma_cache[key]
        return out

    def gate_state(self, gid: str, ctx: Ctx) -> tuple[str, dict]:
        r = self.receipt(gid, ctx)
        if not r:
            return "open", {}
        changed = [p for p, d in (r.get("digests") or {}).items() if sha(self.root / p) != d]
        if r.get("figma"):
            cur = self.figma_pins(gid, ctx)
            changed += [k for k, v in r["figma"].items() if v and cur.get(k) and cur.get(k) != v]
        if changed:
            return "stale", {"changed": changed}
        signed = {s["team"] for s in r.get("signatures") or []}
        missing = [t for t in r["needed"] if t not in signed]
        if missing:
            return "partial", {"missing": missing, "receipt": r}
        return "done", {"receipt": r}

    # ---- the frontier
    def frontier(self, item: str) -> dict:
        kind = self.kind_of(item)
        out: list[dict] = []
        st = self.eval_seq(self.wf["kinds"][kind]["graph"], Ctx(item, kind), out)
        return {"schema_version": 1, "item": item, "kind": kind, "done": st == "done", "entries": out}

    def eval_seq(self, blocks, ctx: Ctx, out: list) -> str:
        status = "done"
        for i, b in enumerate(blocks):
            s = self.eval_block(b, ctx, out)
            if s == "open":
                for rest in blocks[i + 1:]:
                    if rest.get("block") != "stop":
                        out.append({"state": "waiting", "lane": rest.get("lane") or ctx.lane or rest.get("id"), "block": label(rest),
                                    "instance": ctx.key, "reason": f"after {label(b)}"})
                return "open"
            if s == "partial":
                status = "partial"
        return status

    def eval_block(self, b: dict, ctx: Ctx, out: list) -> str:
        t = b.get("block")
        if t in ("step", "review"):
            return self.eval_step(b, ctx.but(lane=b.get("lane") or ctx.lane), out)
        if t == "gate":
            return self.eval_gate(b["id"], ctx.but(lane=b.get("lane") or ctx.lane), out)
        if t == "stop":
            return "done"
        if t == "fork":
            states = []
            for br in b.get("branches") or []:
                c = ctx.but(lane=br["lane"])
                if not self.cond(br.get("when"), ctx):
                    rec = self.record_skip(ctx.item, br["lane"], b["id"], br["when"])
                    out.append({"state": "skipped", "lane": br["lane"], "block": b["id"],
                                "reason": f"{br['when']} is false", "record": self.rel(rec)})
                    states.append("done")
                    continue
                sp = self.skip_path(ctx.item, br["lane"])
                if sp.exists():
                    sp.unlink()
                states.append(self.eval_seq(br.get("body"), c, out))
            return "done" if all(s == "done" for s in states) else "open"
        if t == "parallel":
            c = ctx.but(lane=b.get("lane") or ctx.lane)
            if b.get("when") and not self.cond(b["when"], ctx):
                rec = self.record_skip(ctx.item, c.lane, b["id"], b["when"])
                out.append({"state": "skipped", "lane": c.lane, "block": b["id"], "reason": f"{b['when']} is false",
                            "record": self.rel(rec)})
                return "done"
            insts = self.instances(b["from"], ctx)
            if insts is None:
                out.append({"state": "waiting", "lane": c.lane, "block": b["id"],
                            "reason": f"its instances come from {b['from']}, not written yet"})
                return "open"
            results = []
            for key, inst in insts:
                ci = c.but(of=b["of"], inst=inst, key=key)
                unmet = self.needs_unmet(b.get("needs"), ci)
                if unmet:
                    out.append({"state": "waiting", "lane": c.lane, "block": b["id"], "instance": key,
                                "repo": key if b["of"] == "repo" else None,
                                "reason": f"waiting for {', '.join(unmet)}"})
                    results.append("open")
                    continue
                results.append(self.eval_seq(b.get("body"), ci, out))
            done = sum(r == "done" for r in results)
            if done == len(results):
                return "done"
            join = b.get("join", "all")
            if join == "each":
                return "partial"
            if join == "incremental":
                return "partial" if done else "open"
            return "open"
        raise Refusal(f"unknown block {t!r}")

    def needs_unmet(self, needs: dict | None, ctx: Ctx) -> list[str]:
        if not needs:
            return []
        block = self.find_block(needs["each"])
        gid = next(x["id"] for x in block["body"] if x.get("block") == "gate")
        base = ctx.but(of=None, inst=None, key=None)
        if not self.cond(block.get("when"), base):
            return []
        unmet = []
        for key, inst in self.instances(block["from"], base) or []:
            related = [inst.get(f) for f in needs["match"]]
            flat = [x for r in related for x in (r if isinstance(r, list) else [r])]
            if ctx.key in flat:
                s, _ = self.gate_state(gid, base.but(of=block["of"], inst=inst, key=key, lane=block.get("lane")))
                if s != "done":
                    unmet.append(f"{gid} {key}")
        return unmet

    def find_block(self, bid: str, blocks=None) -> dict:
        for b in blocks if blocks is not None else self.wf["kinds"]["initiative"]["graph"]:
            if b.get("id") == bid:
                return b
            for br in b.get("branches") or []:
                hit = self.find_block_or_none(bid, br.get("body"))
                if hit:
                    return hit
            hit = self.find_block_or_none(bid, b.get("body"))
            if hit:
                return hit
        raise Refusal(f"no block {bid}")

    def find_block_or_none(self, bid, blocks):
        try:
            return self.find_block(bid, blocks or [])
        except Refusal:
            return None

    def eval_step(self, b: dict, ctx: Ctx, out: list) -> str:
        skill, art = b["skill"], b["produces"]
        repo, path = self.art_repo(art, ctx), self.art_path(art, ctx)
        base = {"type": "step", "lane": ctx.lane, "of": ctx.of, "step": skill, "instance": ctx.key, "repo": repo,
                "branch": self.branch(ctx)}
        cmd = f"poc do {skill} {ctx.item}" + (f" {ctx.key}" if ctx.key else "")
        if b.get("covers"):
            block = self.find_block(b["covers"])
            gid = next(x["id"] for x in block["body"] if x.get("block") == "gate")
            signed = sorted(k for k, inst in self.instances(block["from"], ctx) or []
                            if self.gate_state(gid, ctx.but(of=block["of"], inst=inst, key=k,
                                                            lane=block.get("lane")))[0] == "done")
            covered = sorted(frontmatter(path)[0].get("covers") or []) if path.exists() else []
            if path.exists() and set(signed) <= set(covered):
                out.append({**base, "state": "done", "covers": covered})
                return "done"
            reason = (f"re-run: covers {covered}, signed specs now {signed}" if path.exists()
                      else f"covers the signed specs so far: {signed}")
            out.append({**base, "state": self._taken_or_runnable(repo, ctx), "reason": reason, "command": cmd,
                        **self._by(repo, ctx)})
            return "open"
        open_qs = [q for q in self.questions(ctx.item) if q.get("step") == skill and not q.get("answer")]
        if path.exists() and not open_qs:
            out.append({**base, "state": "done"})
            return "done"
        if path.exists():
            out.append({**base, "state": "blocked",
                        "questions": [{"q": q["q"], "owner_team": q["owner_team"], "question": q["question"],
                                       "options": q["options"], "recommendation": q.get("recommendation")}
                                      for q in open_qs]})
            return "open"
        out.append({**base, "state": self._taken_or_runnable(repo, ctx), "command": cmd,
                    "who": {"act": "author", "types": self.ct["autonomy"]["author"]}, **self._by(repo, ctx)})
        return "open"

    def _taken_or_runnable(self, repo, ctx):
        return "taken" if self.claim_of(repo, self.branch(ctx)) else "runnable"

    def _by(self, repo, ctx):
        by = self.claim_of(repo, self.branch(ctx))
        return {"by": by} if by else {}

    def eval_gate(self, gid: str, ctx: Ctx, out: list) -> str:
        repo = self.gate_repo(gid, ctx)
        st, info = self.gate_state(gid, ctx)
        base = {"type": "gate", "lane": ctx.lane, "of": ctx.of, "gate": gid, "instance": ctx.key, "repo": repo}
        cmd = f"poc sign {gid} {ctx.item}" + (f" {ctx.key}" if ctx.key else "")
        if st == "done":
            out.append({**base, "state": "done",
                        "signed_by": [s["actor"] for s in info["receipt"]["signatures"]]})
            return "done"
        ups = [f"{u} {uc.key}" if uc.key else u for u, uc in self.upstream(gid, ctx)
               if self.gate_state(u, uc)[0] != "done"]
        if ups and st != "stale":
            out.append({**base, "state": "waiting", "reason": f"upstream gate not done: {', '.join(ups)}"})
            return "open"
        if st == "stale":
            out.append({**base, "state": "stale", "changed": info["changed"], "command": cmd,
                        "who": self.eligible(gid, ctx, self.needed(gid, ctx)),
                        "reason": "re-sign after checking the change" + (f"; upstream first: {', '.join(ups)}" if ups else "")})
            return "open"
        if st == "partial":
            out.append({**base, "state": "partial", "missing": info["missing"], "command": cmd,
                        "who": self.eligible(gid, ctx, info["missing"])})
            return "open"
        out.append({**base, "state": "runnable", "command": cmd, "needed": self.needed(gid, ctx),
                    "who": self.eligible(gid, ctx, self.needed(gid, ctx))})
        return "open"

    # ---- locating a step or gate instance from the frontier (for do / sign)
    def find_entry(self, item: str, kind: str, name: str, key: str | None) -> dict | None:
        fr = self.frontier(item)
        for e in fr["entries"]:
            if e.get(kind) == name and (e.get("instance") or None) == (key or None):
                return e
        return None

    def ctx_for(self, item: str, lane: str | None, of: str | None, key: str | None) -> Ctx:
        c = Ctx(item, self.kind_of(item), lane=lane)
        if not key:
            return c
        src = "solution.contracts" if of == "contract" else "impact.in"
        for k, inst in self.instances(src, c) or []:
            if k == key:
                return c.but(of=of, inst=inst, key=k)
        raise Refusal(f"{key} is not an instance of {src} for {item}")

    def commit(self, repo: str, actor: str, msg: str) -> None:
        r = self.repo(repo)
        git(r, "add", "-A")
        if git(r, "status", "--porcelain"):
            git(r, "-c", f"user.name={actor}", "-c", f"user.email={actor}@poc.local", "commit", "-qm", msg)


def label(b: dict) -> str:
    return b.get("id") or b.get("skill") or b.get("block")


# Conditions: the fixed vocabulary, computed from files.
COND = {
    "lanes.ux.enabled": lambda P, c: bool((P.gov.get("lanes") or {}).get("ux", {}).get("enabled")),
    "catalog.services_gt_1": lambda P, c: sum(1 for s in P.catalog.values() if s.get("type") == "service") > 1,
    "solution.has_contracts": lambda P, c: bool(P.instances("solution.contracts", c)),
}
