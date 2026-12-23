"""What the item's papers and branches say, for the guarantees that read them: whether a kind-graph condition
holds (a gate's upstream, a step's upstream), whether a gate's signed papers are on the branch it merges into,
and the order the signed plan gives the waves (a task starts once what its wave needs has closed).

The programme is the folder holding the repo: the meta repo, the solution-design repo and the service repos side
by side, the layout the setup lays down. Nothing here decides what runs next: that is the step's own handoff
outcome (prayog check). Stdlib only (+ the repo's helpers).
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from prayog import manifest as pm


def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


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

    def home(self, role: str) -> Path | None:
        """The one repo of a role that is not an app (meta, solution-design), when it is cloned here."""
        return {"meta": self.meta, pm.DESIGN_ROLE: self.design}.get(role)

    def delivery(self) -> dict:
        """The meta repo's delivery file ({} without one; an unreadable file is an error, never an empty file —
        that would make a condition false that the file switches on)."""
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

    def tree(self, repo: Path, ref: str) -> set[str]:
        key = (str(repo), ref)
        if key not in self._trees:
            out = _git(repo, "ls-tree", "-r", "--name-only", ref) if ref else ""
            self._trees[key] = set(out.splitlines())
        return self._trees[key]

    def ref_for(self, repo: Path, iid: str, into: str) -> str:
        """The branch a gate merges into, as a ref: the item's feature branch, else the repo's integration branch
        (pm.integration_ref); "" when it cannot be read (nothing is signed there as far as this can see)."""
        if into == "feature":
            br = pm.contract()["branches"]["feature"].replace("{id}", iid)
            for ref in (f"origin/{br}", br):
                if _git(repo, "rev-parse", "--verify", "-q", ref):
                    return ref
            return ""
        try:
            return pm.integration_ref(repo)
        except pm.IntegrationError:
            return ""


class ItemFacts:
    """One item's facts across the programme's repos."""

    def __init__(self, repo: Path, iid: str):
        self.c = pm.contract()
        self.p = Programme(repo)
        self.iid = iid

    # -------------------------------------------------------------- the kind graph's conditions
    def holds(self, name: str | None) -> bool:
        """A kind-graph condition (`when:`) holds for the item."""
        if not name:
            return True
        if name == "lanes.ux.enabled":
            return bool(self.p.delivery().get("ux_lane", self.c["governance"]["ux_lane"]["default"]))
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

    # -------------------------------------------------------------- signed papers
    def gate_signed(self, gate: str, repo: Path, at: dict) -> bool:
        """The gate's signed artifacts are on the branch it merges into."""
        g = self.c["gates"][gate]
        signs = g.get("signs") or []
        if not signs:
            return False
        tree = self.p.tree(repo, self.p.ref_for(repo, self.iid, g["merge"]["into"]))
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

    # -------------------------------------------------------------- the waves' order (build follows the signed plan)
    def wave_closed(self, repo: Path, wave: int) -> bool:
        """A wave is closed when its closeout is signed (the wave gate), or — with no wave gate — every task of it
        is merged."""
        if self.gate_signed("wave", repo, {"wave": str(wave)}):
            return True
        tasks = pm.item_waves(repo, self.iid).get(wave, [])
        return bool(tasks) and all(self.gate_signed("task", repo, {"task": t.get("id")}) for t in tasks if t.get("id"))

    def unmerged_tasks(self, repo: Path, wave: int) -> list[str]:
        """The wave's tasks not merged into feature/{id} yet (no task record there)."""
        return [t["id"] for t in pm.item_waves(repo, self.iid).get(wave, [])
                if t.get("id") and not self.gate_signed("task", repo, {"task": t["id"]})]

    def wave_waits(self, repo: Path, wave: int) -> list[str]:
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
                if prov_repo is None or not self.wave_closed(prov_repo, prov[1]):
                    out.append(f"{prov[0]} W{prov[1]} ({ref}, {'released' if kind == 'library' else 'live'})")
        return out


def item_here(repo: Path) -> tuple[str | None, list[str]]:
    """The item from the checked-out branch, else the only item with artifacts here; else the choices."""
    named = pm.item_from_branch(_git(repo, "branch", "--show-current") or "", repo)
    if named:
        return named, []
    ids = set()
    for spec in pm.contract()["artifacts"].values():
        root = str(spec["path"]).split("{id}")[0]
        d = repo / root
        if root and d.is_dir():
            for p in d.iterdir():
                hit = re.match(r"^([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)", p.name)
                if hit:
                    ids.add(hit.group(1))
    found = sorted(ids)
    return (found[0], []) if len(found) == 1 else (None, found)
