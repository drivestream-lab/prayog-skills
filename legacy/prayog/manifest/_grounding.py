"""The spec lane's grounding: service repo layout, the signed papers it grounds on (read where they merged) and the
grounding snapshot of the solution."""
from __future__ import annotations

import hashlib
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'grounded_beside', 'prd_contracts', 'other_repos', 'layout', 'signed_text', 'grounded_solution',
    'design_solution', 'item_prd', 'impacted', 'contract_digest', 'prd_ids',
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


def other_repos(impacted_names, repo: str, programme: list[str] | None, *, root: Path | None = None,
                iid: str = "") -> list[str]:
    """Programme repos besides this one that the signed impact map puts in (never outside systems), less those a
    clone beside this repo (`root`) shows already grounded for the item."""
    me = repo.split("/")[-1]
    keep = {p.split("/")[-1] for p in programme or []} - {me}
    names = {str(n).split("/")[-1] for n in impacted_names or ()} & keep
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


def signed_text(repo: Path | None, rel: str) -> str | None:
    """A signed paper as merged: in a git checkout, the file on the repo's integration branch (pm.integration_ref),
    never the working tree; a directory that is no checkout has no branch, so its files are what there is. None
    when it is not there."""
    if repo is None:
        return None
    if (repo / ".git").exists():
        import subprocess
        r = subprocess.run(["git", "-C", str(repo), "show", f"{pm.integration_ref(repo)}:{rel}"], capture_output=True)
        return r.stdout.decode("utf-8") if r.returncode == 0 else None
    f = repo / rel
    return f.read_text(encoding="utf-8") if f.is_file() else None


def grounded_solution(repo: Path, iid: str) -> Path | None:
    """The signed solution's snapshot /ground-solution wrote (`docs/grounding/{id}/solution.md`): every later
    spec-lane step grounds on this version; its source is the grounding manifest's `solution_source`."""
    p = repo / "docs" / "grounding" / iid / "solution.md"
    return p if p.is_file() else None


def _design(repo: Path) -> Path | None:
    try:
        return pm.design_repo(repo)
    except pm.DesignRepoError:
        return None


def design_solution(repo: Path, iid: str) -> str | None:
    """The signed solution on the solution-design repo's integration branch (None when it has not merged there)."""
    return signed_text(_design(repo), f"docs/solution/{iid}.md")


def item_prd(repo: Path, iid: str) -> str | None:
    """The signed PRD on the meta repo's integration branch (None when it has not merged there)."""
    return signed_text(pm.programme_meta(repo.resolve()), f"docs/prd/{iid}.md")


def impacted(repo: Path, iid: str) -> set[str]:
    """The repos the signed impact map puts in (verdict in or maybe), on the design repo's integration branch."""
    text = signed_text(_design(repo), f"docs/impact/{iid}.md")
    m = (pm.manifest(text)[0] or {}) if text is not None else {}
    return {str(r.get("repo")).split("/")[-1] for r in m.get("repos") or []
            if isinstance(r, dict) and r.get("verdict") in ("in", "maybe")}


def contract_digest(design_or_here: Path, provider: str, iid: str, cid: str, version) -> str | None:
    """sha256 of a signed contract version on its provider's integration branch (the provider's clone beside this
    one); None when it has not merged there."""
    prov = design_or_here.resolve().parent / str(provider).split("/")[-1]
    text = signed_text(prov if prov.is_dir() else None, f"contracts/{iid}-{cid}/v{version}/contract.md")
    return hashlib.sha256(text.encode("utf-8")).hexdigest() if text is not None else None


def prd_ids(m: dict) -> dict[str, set[str]]:
    """CAP / REQ / J / CTR ids a PRD manifest declares, by kind."""
    out: dict[str, set[str]] = {}
    for kind, items in (m.get("ids") or {}).items():
        out[kind] = {x.get("id") if isinstance(x, dict) else x for x in items or []} - {None}
    return out
