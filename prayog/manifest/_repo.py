"""An item in a repo, from git and the files: its kind, flow, waves, artifacts, signed and dropped paths."""
from __future__ import annotations

import json
import re
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'integration_ref', 'find_repo', 'uncommitted', 'tree_at', 'off_path', 'item_waves',
    'feature_branch_exists', 'item_flow', '_template_regex', 'confined', 'artifact_files', 'artifact_doc',
    'signed_paths', 'item_kind', 'kind_from_branch', '_git', 'kind_at', 'dropped_kind', 'resolve_kind',
    'repo_role', 'optional_gate_off', '_instance_match', 'gate_drops', '_git_out', 'lane_driver',
    'docs_root',
]


def integration_ref(repo: Path) -> str:
    """The repo's integration branch as a ref: origin/HEAD when set, else the contract's integration and release
    role defaults (origin/ first). HEAD when none exists."""
    import subprocess
    def ok(*a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    head = ok("symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD").stdout.strip()
    roles = pm.contract()["branches"]["roles"]
    names = [str(roles[r]["default"]) for r in ("integration", "release") if r in roles]
    for ref in ([head] if head else []) + [x for n in names for x in (f"origin/{n}", n)]:
        if ok("rev-parse", "--verify", "-q", ref).returncode == 0:
            return ref
    return "HEAD"


def find_repo(path: Path) -> Path | None:
    """The service repo holding a file: the nearest parent with .harness/profile.yaml."""
    for d in path.resolve().parents:
        if (d / ".harness" / "profile.yaml").is_file():
            return d
    return None


def uncommitted(path: Path) -> bool:
    """The file has changes git has not committed (modified, added or untracked) — in a git checkout."""
    import subprocess
    r = subprocess.run(["git", "-C", str(path.parent), "status", "--porcelain", "--", path.name],
                       capture_output=True, text=True)
    return r.returncode == 0 and bool(r.stdout.strip())


def tree_at(path: Path, ref: str):
    """A read-only copy of `path`'s repo at `ref` (references: sign-gate § Drop, then sign), with
    its sibling repos linked beside it so `../{meta}/` still resolves. Returns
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


def off_path(fm: dict, skill: str) -> list[str]:
    """The stamp's kind (as triage recorded it) does not run this skill: its kind graph has no such step."""
    kind = str(fm.get("kind") or "")
    if kind not in pm.contract()["kind_graphs"] or skill in pm.kind_path(kind):
        return []
    return [f"wrong-kind: this item's kind is {kind}, whose path ({' → '.join(pm.kind_path(kind))}) has no {skill}; "
            f"triage routes it (a change to what users see goes through /ground-prd), never a second {skill}"]


def _own_checkout(repo: Path) -> bool:
    top = _git(repo, "rev-parse", "--show-toplevel")
    return bool(top) and Path(top).resolve() == repo.resolve()


def item_waves(repo: Path, iid: str, kind: str | None = None, also: str | None = None) -> dict[int, list[dict]]:
    """The item's waves, {wave: [task]}: the work-manifest's; for a kind whose path writes no work-manifest (a
    chore), the task records' (each record's task and wave; `also` adds a task about to start), so close-wave,
    the flow and the integrate gate need no hand-written manifest."""
    data = pm.json_doc(repo / "docs" / "spec" / iid / "manifest.yaml")[0] if \
        (repo / "docs" / "spec" / iid / "manifest.yaml").is_file() else None
    out: dict[int, list[dict]] = {}
    for w in (data or {}).get("work") or []:
        if isinstance(w, dict) and isinstance(w.get("wave"), int):
            out[w["wave"]] = [t for t in w.get("tasks") or [] if isinstance(t, dict)]
    if out or not kind or pm.produces_on_path(kind, "work-manifest"):
        return out
    names = [Path(rel).stem for rel in artifact_files("task-record", iid, repo)] + ([also] if also else [])
    for task in dict.fromkeys(names):
        m = pm.TASK_ID.match(task or "")
        if m:
            out.setdefault(int(m.group(1)), []).append({"id": task, "implements": []})
    return dict(sorted(out.items()))


def feature_branch_exists(repo: Path, iid: str) -> bool:
    """feature/{id} is in this checkout (a local branch or origin's): the item moved to the feature flow."""
    if not _own_checkout(repo):
        return False
    br = pm.contract()["branches"]["feature"].replace("{id}", iid)
    return any(_git(repo, "rev-parse", "--verify", "-q", ref) for ref in (f"refs/heads/{br}", f"refs/remotes/origin/{br}"))


def item_flow(repo: Path, kind: str, iid: str, tasks: int) -> str:
    """feature | shortcut | none for the item now: the kind flow (governance overrides it through policy.json
    kind_flows). shortcut-if-single-task is the shortcut while the item has one task and no feature/{id}; a
    second task, or feature/{id} once it is cut (a grown shortcut moved), makes it feature."""
    try:
        pol = json.loads((repo / pm.binding()["policy_json"]["path"]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pol = {}
    over = (((pol if isinstance(pol, dict) else {}).get("kind_flows") or {}).get(kind) or {}).get("flow")
    f = over or (pm.contract()["kind_flows"].get(kind) or {}).get("flow", "none")
    if f == "shortcut-if-single-task":
        return "shortcut" if tasks <= 1 and not feature_branch_exists(repo, iid) else "feature"
    return f


def _template_regex(tpl: str, iid: str) -> re.Pattern:
    out, pos = "", 0
    for m in pm.PLACEHOLDER.finditer(tpl):
        out += re.escape(tpl[pos:m.start()])
        name = m.group(1)
        out += (re.escape(iid) if name == "id" else r"\d+" if name in ("n", "nnnn", "wave")
                else r"[a-z0-9][a-z0-9-]*" if name == "slug"
                else r"[^\0]+?" if name in pm._layout_keys() else r"[A-Za-z0-9][A-Za-z0-9._-]*")
        pos = m.end()
    return re.compile(out + re.escape(tpl[pos:].rstrip("/")))


def _template_root(tpl: str, iid: str) -> str:
    """The declared folder an artifact lives under: its path up to the first placeholder other than {id}."""
    m = next((m for m in pm.PLACEHOLDER.finditer(tpl) if m.group(1) != "id"), None)
    head = (tpl[:m.start()] if m else tpl).replace("{id}", iid)
    return head.rsplit("/", 1)[0] if "/" in head else ""


def confined(repo: Path, art: str, iid: str, rel: str) -> bool:
    """rel resolves inside the repo, under the artifact's declared folder, and matches its path pattern."""
    tpl = str(pm.contract()["artifacts"][art]["path"])
    repo = repo.resolve()
    root = (repo / _template_root(tpl, iid)).resolve()
    p = (repo / rel).resolve()
    return p.is_relative_to(root) and p.is_relative_to(repo) and \
        _template_regex(tpl, iid).fullmatch(rel.rstrip("/")) is not None


def artifact_files(art: str, iid: str, repo: Path) -> list[str]:
    """Repo-relative paths of the item's instances of an artifact that exist ({n}/{task}/{wave}: every match).
    A repo-level artifact (a layout folder, e.g. an ADR) is never globbed; see signed_paths."""
    tpl = str(pm.contract()["artifacts"][art]["path"])
    if any(m.group(1) in pm._layout_keys() for m in pm.PLACEHOLDER.finditer(tpl)):
        return []
    if not pm.item_scoped(art):
        if "{contract}" not in tpl:
            return []
        # a contract version is keyed by contract, not item: the item's are those whose manifest names it
        hits = sorted(repo.glob(pm.PLACEHOLDER.sub("*", tpl)))
        return [h.relative_to(repo).as_posix() for h in hits
                if h.is_file() and str(artifact_doc(h).get("item") or "") == iid]
    pattern = pm.PLACEHOLDER.sub(lambda m: iid if m.group(1) == "id" else "*", tpl).rstrip("/")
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
        return pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    return pm.json_doc(path)[0] or {}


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
    signs = pm.gates()[gate].get("signs") or []
    own = [p for a in signs for p in artifact_files(a, iid, repo)]
    out = []
    for a in signs:
        if pm.item_scoped(a) and not any(m.group(1) in pm._layout_keys()
                                      for m in pm.PLACEHOLDER.finditer(str(pm.contract()["artifacts"][a]["path"]))):
            out += artifact_files(a, iid, repo)
        else:
            out += [n for p in own for n in _named(artifact_doc(repo / p), a)
                    if (repo / n).exists() and confined(repo, a, iid, n)]
    return list(dict.fromkeys(out))


def item_kind(repo: Path, iid: str) -> tuple[str | None, list[str]]:
    """The item's kind from the `kind:` stamp on its markdown artifacts in this repo:
    (kind or None when unstamped, refusals for an unknown or mixed kind)."""
    seen = {}
    for art in pm.contract()["artifacts"]:
        for rel in artifact_files(art, iid, repo):
            p = repo / rel
            if p.is_file() and p.suffix == ".md":
                k = pm.frontmatter(p.read_text(encoding="utf-8")).get("kind")
                if k:
                    seen.setdefault(k, rel)
    bad = [f"unknown-kind: {rel} is stamped kind {k!r}, not a contract kind ({', '.join(pm.contract()['kind_graphs'])})"
           for k, rel in seen.items() if k not in pm.contract()["kind_graphs"]]
    if len(seen) > 1:
        bad.append("mixed-kind: the item's artifacts name different kinds: " +
                   ", ".join(f"{rel} {k}" for k, rel in seen.items()))
    return (next(iter(seen)) if len(seen) == 1 else None), bad


def kind_from_branch(branch: str, iid: str, repo: Path | None = None) -> str | None:
    """The contract kind a branch name carries for this item (`{kind}/{id}`, `{kind}/{id}-integrate`, …), or None
    — None on another item's branch (`…/INIT-X-010-001` is not `INIT-X-010`'s)."""
    if pm.item_from_branch(branch or "", repo) != iid:
        return None
    for pat in pm.contract()["branches"].values():
        if not (isinstance(pat, str) and "{kind}" in pat and "{id}" in pat):
            continue
        rx, pos = "", 0
        for m in pm.PLACEHOLDER.finditer(pat):
            rx += re.escape(pat[pos:m.start()])
            rx += {"kind": "(?P<kind>[a-z][a-z0-9-]*)", "id": re.escape(iid)}.get(m.group(1), "[^/]+")
            pos = m.end()
        hit = re.fullmatch(rx + re.escape(pat[pos:]), branch or "")
        if hit and hit.group("kind") in pm.contract()["kind_graphs"]:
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
    tpls = [str(a["path"]) for n, a in pm.contract()["artifacts"].items() if pm.item_scoped(n)]
    seen = set()
    for rel in names:
        if rel.endswith(".md") and any(_template_regex(t, iid).fullmatch(rel) for t in tpls):
            k = pm.frontmatter(_git(repo, "show", f"{ref}:{rel}") or "").get("kind")
            if k:
                seen.add(k)
    return next(iter(seen)) if len(seen) == 1 else None


def dropped_kind(repo: Path, iid: str) -> tuple[str, str] | None:
    """(kind, sha) from the item's artifacts as they were just before the latest commit that removed them
    (a gate's drop), or None. Lets a step after the drop know the kind its dropped papers carried."""
    specs = sorted({":(glob)" + pm.PLACEHOLDER.sub(lambda m: iid if m.group(1) == "id" else "*", str(a["path"]))
                    .rstrip("/") + ("/**" if str(a["path"]).endswith("/") else "")
                    for n, a in pm.contract()["artifacts"].items() if pm.item_scoped(n)})
    sha = _git(repo, "log", "-1", "--diff-filter=D", "--format=%H", "HEAD", "--", *specs)
    k = kind_at(repo, f"{sha}^", iid) if sha else None
    return (k, sha) if k else None


def resolve_kind(repo: Path, iid: str, override: str | None = None,
                 hints: dict[str, str | None] | None = None) -> tuple[str | None, list[str]]:
    """The item's kind, never a guess (a wrong kind picks the wrong path and gates): --kind; else the
    `kind:` stamp on the item's artifacts in the repo; else (before anything is stamped, e.g. a chore's
    first task, or once a gate dropped them) what still names it: the checked-out branch
    (`{kind}/{id}-…`), the artifacts as they were before the drop, the caller's hints ({source: kind}: the
    facts-head, the merged pull request's branch, its attestation), and the one kind whose id format
    (policy.json item_ids) the id matches.
    Sources that disagree are ambiguous-kind. (kind or None, refusals naming the fix)."""
    kinds = ", ".join(pm.contract()["kind_graphs"])
    if override:
        if override in pm.contract()["kind_graphs"]:
            return override, []
        return None, [f"unknown-kind: {override!r} is not a contract kind; pass --kind <one of: {kinds}>"]
    k, bad = item_kind(repo, iid)
    if k or bad:
        return (k if not bad else None), bad
    found: dict[str, str] = {}
    branch = _git(repo, "symbolic-ref", "--short", "-q", "HEAD") or ""
    if kind_from_branch(branch, iid, repo):
        found[f"branch {branch}"] = kind_from_branch(branch, iid, repo)
    dropped = dropped_kind(repo, iid)
    if dropped:
        found[f"the artifacts before {dropped[1][:7]}"] = dropped[0]
    found.update({src: v for src, v in (hints or {}).items() if v in pm.contract()["kind_graphs"]})
    by_id = pm.kind_from_id(repo, iid)
    if by_id:
        found[f"the id format {pm.id_format(by_id, pm.id_policy(repo))}"] = by_id
    if len(set(found.values())) == 1:
        return next(iter(found.values())), []
    if found:
        return None, [f"ambiguous-kind: {iid}'s kind differs by source (" +
                      ", ".join(f"{src}: {v}" for src, v in found.items()) + f"); pass --kind <one of: {kinds}>"]
    return None, [f"unknown-kind: {iid} has no kind stamp; pass --kind <one of: {kinds}> or stamp kind: in the "
                  f"item's artifacts"]


def repo_role(repo: Path) -> str | None:
    """meta, service (any app repo) or None, from the layout folders the repo holds (repo_layout)."""
    lay = pm.contract()["repo_layout"]
    meta = set(lay.get("meta", {}).get("folders") or [])
    app = {f for r, v in lay.items() if r != "meta" for f in v.get("folders") or []} - meta
    has_meta = any((repo / f).is_dir() for f in meta)
    has_app = any((repo / f).is_dir() for f in app)
    return "meta" if has_meta and not has_app else "service" if has_app and not has_meta else None


def optional_gate_off(gate: str, repo: Path) -> str | None:
    """Why an optional gate (`optional_by`, e.g. the wave gate by wave_signoff) does not exist in this repo
    ("no wave gate (wave_signoff none)"), or None: the repo's setting (policy.json, else the contract default)
    does not name the gate."""
    key = pm.gates()[gate].get("optional_by")
    if not key:
        return None
    from prayog.rules.papers import closeout as closeout_lint
    val = closeout_lint.policy(repo).get(key) or pm.contract()[key].get("default")
    if pm.contract()[key].get(val) == gate:
        return None
    return f"no {gate} gate ({key} {val})"


def _instance_match(tpl: str, rel: str, iid: str, instance: dict) -> bool:
    """`rel` is the instance's file of an artifact template (its {contract} etc. as given; others any)."""
    rx = "".join(re.escape(part) if i % 2 == 0 else
                 (re.escape(iid) if part == "id" else re.escape(str(instance[part])) if part in instance else "[^/]+")
                 for i, part in enumerate(pm.PLACEHOLDER.split(tpl)))
    return re.fullmatch(rx.rstrip("/") + "/?", rel) is not None


def gate_drops(gate: str, iid: str, kind: str, repo: Path,
               instance: dict | None = None) -> tuple[list[str], list[str]]:
    """The paths a passing gate drops, derived from the contract (never from a gate script), and
    refusals for a drop that would leave its declared folder (unconfined-drop). A gate per instance (one
    contract) drops only that instance's papers."""
    c = pm.contract()
    arts = c["artifacts"]
    from prayog import graph
    before = {graph.skill_of(n) for n in graph.ancestors(pm.contract()["kind_graphs"].get(kind), gate)} \
        if gate in pm.kind_path(kind) else set()
    step_points = {p for p, v in c["drop_points"].items() if p not in pm.gates() and v["node"] in before}
    here = {a for a, v in arts.items() if v.get("drop-at") == gate}
    leftovers = {a for a, v in arts.items() if v.get("drop-at") in step_points}
    gone = here | leftovers | {a for a, v in arts.items() if v.get("drop-at") in before}
    drops, refuse = [], []
    for a in sorted(here | leftovers):
        for rel in artifact_files(a, iid, repo):
            if instance and not _instance_match(str(arts[a]["path"]), rel, iid, instance):
                continue
            folder = pm._item_folder(str(arts[a]["path"]))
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
            sup = pm.scalar(doc[field] if field in doc else pm.frontmatter(p.read_text(encoding="utf-8")).get(field))
            if not sup:
                continue
            rel = str(v["path"]).replace("{id}", str(sup))
            if not (isinstance(sup, str) and pm.item_id_ok(sup) and confined(repo, a, str(sup), rel)):
                refuse.append(f"unconfined-drop: {live} supersedes {sup!r}, which leaves {_template_root(str(v['path']), iid)}/; "
                              f"nothing is dropped for it")
            elif (repo / rel).exists():
                drops.append(rel)
    if gate in (c["item_id"].get("superseded_drop_at") or []) and not instance:
        for old in pm.superseded_ids(iid, kind, pm.id_policy(repo)):  # a revision restarts the item (#248)
            for a in sorted(arts):
                drops += artifact_files(a, old, repo)
    drops += [r for r in pm.send_back_drops(gate, iid, kind, repo, instance) if r not in drops]
    return sorted(dict.fromkeys(drops)), refuse


def _git_out(repo: Path, *a: str) -> str | None:
    import subprocess
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def lane_driver(lane: str | None, repo: Path | None = None) -> str:
    """Who drives a lane — human | agent: the repo's policy.json autonomy.authorize (governance), else the
    contract's autonomy.authorize; the lane's own key wins over '*'."""
    rules = []
    if repo is not None:
        try:
            rules.append(json.loads((repo / pm.binding()["policy_json"]["path"]).read_text(encoding="utf-8"))
                         .get("autonomy", {}).get("authorize") or {})
        except (OSError, ValueError):
            pass
    rules.append(pm.contract()["autonomy"].get("authorize") or {})
    for rule in rules:
        for key in (lane, "*"):
            if key and key in rule:
                return str(rule[key])
    return "human"


def docs_root(path: Path) -> Path:
    """The repo a paper under docs/ belongs to: the folder holding its docs/."""
    parts = path.resolve().parts
    return Path(*parts[:len(parts) - 1 - parts[::-1].index("docs")]) if "docs" in parts else path.resolve().parent
