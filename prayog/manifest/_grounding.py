"""The spec lane's grounding: service repo layout, the approved PRD and the grounding snapshot."""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'grounded_beside', 'prd_contracts', 'other_repos', 'layout', 'approved_prd', 'grounding_source',
    'grounding_snapshot', 'meta_clone_prd', 'prd_ids',
]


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


def layout(repo: Path) -> dict:
    """The repo's profile layout (adr_dir, the tests directories, …): its stack's, from the lock, by the
    `profile:` key the setup writes in .harness/profile.yaml."""
    prof = repo / ".harness" / "profile.yaml"
    if not prof.is_file():
        return {}
    from prayog import yamlread as miniyaml
    doc = miniyaml.load_file(prof) or {}
    return dict(pm.contract()["profiles"].get(str(doc.get("profile") or ""), {}))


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
    path = pm.kind_path(kind)
    for g in path:
        alt = (pm.gates().get(g) or {}).get("upstream_else")
        if alt:
            up = pm.gates()[g].get("upstream")
            return up if up in path else alt
    return None


def grounding_snapshot(repo: Path, iid: str) -> Path | None:
    """The snapshot every later spec-lane step reads what it grounds on from: the approved PRD
    (`docs/grounding/{id}/prd.md`) or, for a kind with no prd gate, the triaged intake issue
    (`docs/grounding/{id}/intake.md`)."""
    for art in ("grounding-prd", "grounding-intake"):
        p = repo / str(pm.contract()["artifacts"][art]["path"]).replace("{id}", iid)
        if p.is_file():
            return p
    return None


def meta_clone_prd(repo: Path, iid: str) -> Path | None:
    """The PRD on the meta clone beside the repo, named by the grounding's `prd_source.repo`."""
    g = repo / "docs" / "grounding" / iid / "report.md"
    src = ((pm.manifest(g.read_text(encoding="utf-8"))[0] or {}).get("prd_source") or {}) if g.is_file() else {}
    name = str(src.get("repo") or "").split("/")[-1]
    p = repo.parent / name / "docs" / "prd" / f"{iid}.md" if name else None
    return p if p is not None and p.is_file() else None


def prd_ids(m: dict) -> dict[str, set[str]]:
    """CAP / REQ / J / CTR ids a PRD manifest declares, by kind."""
    out: dict[str, set[str]] = {}
    for kind, items in (m.get("ids") or {}).items():
        out[kind] = {x.get("id") if isinstance(x, dict) else x for x in items or []} - {None}
    return out
