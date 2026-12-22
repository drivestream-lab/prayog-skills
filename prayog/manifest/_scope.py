"""What a run may read: the harness paths and each skill's read scope."""
from __future__ import annotations

import fnmatch
import re
import subprocess
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'HARNESS', 'HARNESS_PATHS', 'harness_problem', 'SKILL_READS', 'NEVER_READ', 'other_item_paper',
    'read_scope', 'DESIGN_READS', 'consumer_reads', 'code_access_problems', 'design_reads', 'code_excluded', 'read_back',
    'search_code', 'citation_problems',
]


HARNESS = "prayog-skills"


# everything the setup manages in a programme repo besides the skills: the profile copy and the constitution
HARNESS_PATHS = (HARNESS, ".harness", ".cursor/rules")


def harness_problem(repo: Path) -> str:
    """'' when the repo's harness (HARNESS_PATHS) is what the setup landed on its integration branch, untouched;
    else why not. The harness is laid down by the setup and never edited in a programme repo: a
    defect in it is a blocker to fix through the setup or upstream, not to patch here."""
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
    integ = pm.integration_ref(repo)
    others = [p for p in HARNESS_PATHS[1:] if (repo / p).exists()]
    edited = git(repo, "status", "--porcelain", "--", *others) if others else ""
    moved = git(repo, "diff", "--name-only", integ, "HEAD", "--", *others) if others else ""
    if edited or moved:
        paths = sorted({ln.split(maxsplit=1)[-1] for ln in edited.splitlines()} | set(moved.splitlines()))
        return (f"harness-modified: {', '.join(paths)} differ from what the setup landed on {integ} — restore them "
                f"(git checkout {integ} -- {' '.join(others)}); change the harness only through the setup "
                f"apply-harness, and {fix}")
    pinned = (git(repo, "ls-tree", integ, HARNESS).split() or ["", "", ""])[2]
    here = (git(repo, "ls-tree", "HEAD", HARNESS).split() or ["", "", ""])[2]
    if pinned and here and here != pinned:
        return (f"harness-modified: this branch pins {HARNESS} at {here[:7]}, not the pin on {integ} "
                f"({pinned[:7]}) — only the setup moves the pin: merge {integ} if it carries a newer "
                f"pin, else restore it (git checkout {integ} -- {HARNESS} && git submodule update), and {fix}")
    head = git(sub, "rev-parse", "HEAD")
    if here and head and head != here:
        return (f"harness-modified: {HARNESS}/ is checked out at {head[:7]}, not this branch's pin {here[:7]} — "
                f"git submodule update {HARNESS}, and {fix}")
    return ""


SKILL_READS = ["prayog-skills/skills/{skill}/*", "prayog-skills/skills/*/{skill}/*", "prayog-skills/references/*",
               "prayog-skills/delivery-contract.yaml", "prayog-skills/delivery-contract.lock.json",
               "prayog-skills/workflow.yaml"]


# never read in a programme repo, whatever the scope: the harness beyond a skill's own package and the shared
# references (SKILL_READS), and the agent runtimes (skill links, chat and agent transcripts)
NEVER_READ = ["prayog-skills/*", ".claude/*", ".cursor/*", ".agents/*", ".harness/skills/*"]


# the runtimes' skill links (.claude/skills/<name> → prayog-skills/skills/…/<name>): the same file as the harness copy
SKILL_LINK = re.compile(r"^(?:\.claude|\.cursor|\.agents|\.harness)/skills/([^/]+)/(.+)$")


def canonical_read(r: str, skill: str | None) -> str:
    """A read through a runtime's link to the skill's own package is the harness path it links to: the scope
    judges the file, not the path the runtime opened it by (walk 216, R76)."""
    m = SKILL_LINK.match(r) if skill else None
    return f"prayog-skills/skills/{skill}/{m.group(2)}" if m and m.group(1) == skill else r


def other_item_paper(rel: str, own: str) -> bool:
    """`rel` is an item-scoped paper (a contract artifact path with {id}) of another item than `own`. A path one
    template reads as this item's (docs/solution/{own}-rival.md) is never another's, though a shorter template
    reads it as item `{own}-rival`'s."""
    ids = set()
    for spec in pm.contract()["artifacts"].values():
        tpl = str(spec.get("path") or "")
        if "{id}" not in tpl:
            continue
        rx, named = "", False
        for i, p in enumerate(pm.PLACEHOLDER.split(tpl)):  # literal, placeholder, literal, …
            if i % 2 == 0:
                rx += re.escape(p)
            elif p == "id":
                rx += "(?P=id)" if named else "(?P<id>[^/]+)"
                named = True
            else:
                rx += "[^/]+"
        m = re.match(rx + ("" if tpl.endswith("/") else "(/|$)"), rel)
        if m:
            ids.add(m.group("id"))
    return bool(ids) and own not in ids


def read_scope(reads, patterns: list[str], own: str, skill: str | None = None, repo_wide: bool = False,
               siblings: bool = False, meta: str | None = None, design: str | None = None) -> list[str]:
    """Declared reads within the scope. `patterns` are the reads allowed by name (outside the repo: the PRD, the
    design papers, a provider's contract). With `repo_wide`, anything in this repo is readable too — its code at
    any depth, tests, docs, configs — except another item's papers and NEVER_READ. With `skill`, the skill's own
    package, the shared references and the contract are in scope: a skill tells the agent to read them and to
    declare every read. Another skill's package, the skills repo's tests and the validators' source stay out
    (borrowed-answer). With `siblings` (the design lanes, which read the programme's code), a clone beside the
    repo (`../<repo>/…`) is read under the same rule as this repo. `{meta}` is the
    meta repo's folder beside this one (pm.meta_name: the sibling holding programme.json, whatever its name) and
    `{design}` the solution-design repo's (pm.design_name: the repo programme.json gives that role); without one,
    the reads naming it are out."""
    errs = []
    places = {"{meta}": meta, "{design}": design}
    pats = [p.replace("{own}", own).replace("{meta}", meta or "").replace("{design}", design or "")
            for p in patterns if all(v or k not in p for k, v in places.items())]
    if skill:
        pats += [p.replace("{skill}", skill) for p in SKILL_READS]

    def in_repo(r: str) -> bool:
        return (not r.startswith(("/", "../")) and ":" not in r and ".." not in Path(r).parts
                and not any(fnmatch.fnmatch(r, p) for p in NEVER_READ) and not other_item_paper(r, own))
    def beside(r: str) -> bool:
        parts = r.split("/", 2)
        return len(parts) == 3 and parts[0] == ".." and parts[1] not in ("", ".", "..") and in_repo(parts[2])
    for r in reads if isinstance(reads, list) else []:
        r = canonical_read(r, skill) if isinstance(r, str) else r
        if not isinstance(r, str) or not (any(fnmatch.fnmatch(r, p) for p in pats) or (repo_wide and in_repo(r))
                                          or (siblings and beside(r))):
            errs.append(f"borrowed-answer: read {r!r} is outside the read scope")
    return errs


# what the spec lane grounds on beside the PRD — the signed solution and impact map in the solution-design repo,
# the contract ledger, and the signed contracts (this repo's own and those it consumes, from a provider clone
# beside it)
DESIGN_READS = ["../{design}/docs/solution/{own}.md", "../{design}/docs/impact/{own}.md",
                "../{design}/docs/contracts/ledger.yaml", "contracts/*", "../*/contracts/*"]


def consumer_reads(repo: Path, own: str) -> list[str]:
    """Read-scope patterns a consumer repo adds for the contracts it consumes (write-spec and review-spec
    § Read scope): the provider repo's spec, where the provider decided the CTR's interface, from a clone
    beside this repo or through the forge (`owner/name:path`). Empty unless the grounding names a consumer
    contract. The meta PRD's CTR row is in every spec-lane scope already."""
    gm = pm.manifest((repo / "docs" / "grounding" / own / "report.md").read_text(encoding="utf-8"))[0] \
        if (repo / "docs" / "grounding" / own / "report.md").is_file() else None
    if not any(isinstance(c, dict) and c.get("role") == "consumer" for c in (gm or {}).get("contracts") or []):
        return []
    return [f"../*/docs/spec/{own}/spec.md", f"*/*:docs/spec/{own}/spec.md"]


def design_reads(m: dict, own: str, skill: str) -> list[str]:
    """A design paper declares what it read (`read`, #246 D16): anything in its repo or a clone beside it except
    another item's papers, the harness and the agent runtimes (`borrowed-answer`)."""
    if not isinstance(m.get("read"), list):
        return ["bad-manifest: read lists every file read (the repo's own paths, a clone beside it as ../<repo>/…)"]
    return read_scope(m["read"], [], own, skill, repo_wide=True, siblings=True)


def code_access_problems(m: dict) -> list[str]:
    """A design paper names the sources that read the code (references/code-access.md § Record the source)."""
    allowed = (pm.contract().get("code_access") or {}).get("sources") or []
    if [s for s in m.get("code_access") or [] if s in allowed]:
        return []
    return [f"no-code-access: name the code-access source used (code_access: [{' | '.join(allowed)}]); a paper "
            f"from the catalogue alone is a guess"]


def _git(repo: Path, *a: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    return r.returncode, r.stdout


def code_excluded(path: str) -> bool:
    """A harness path (contract code_access.exclude): never evidence, never searched."""
    return any(path == x.rstrip("/") or path.startswith(x.rstrip("/") + "/")
               for x in (pm.contract().get("code_access") or {}).get("exclude") or [])


def read_back(root: Path, ev: dict) -> str | None:
    """None when a code citation {at: "<repo>@<commit>", path, line, quote} reads back with git from the clone
    beside the paper (`root` holds the clones) on the repo's integration branch; "harness" for a harness path;
    otherwise why not (references/code-access.md § The evidence, not the tool)."""
    try:
        name, sha = str(ev["at"]).split("@", 1)
        path, line, quote = str(ev["path"]), int(ev["line"]), str(ev["quote"])
    except (KeyError, ValueError, TypeError):
        return f"evidence needs at '<repo>@<commit>', path, line and quote: {ev}"
    repo = root / name.split("/")[-1]
    if not (repo / ".git").exists():
        return f"{name} is not cloned beside the paper's repo"
    if code_excluded(path):
        return "harness"
    if _git(repo, "cat-file", "-e", f"{sha}^{{commit}}")[0]:
        return f"{name}@{sha[:12]}: no such commit"
    if _git(repo, "merge-base", "--is-ancestor", sha, pm.integration_ref(repo))[0]:
        return f"{name}@{sha[:12]} is not on {pm.integration_ref(repo)}"
    rc, text = _git(repo, "cat-file", "-p", f"{sha}:{path}")
    if rc:
        return f"{path} does not exist in {name}@{sha[:12]}"
    lines = text.splitlines()
    if not 0 < line <= len(lines) or quote not in lines[line - 1]:
        got = lines[line - 1].strip() if 0 < line <= len(lines) else "(no such line)"
        return f"{name}/{path}:{line} does not contain {quote!r} (it reads {got!r})"
    return None


def citation_problems(root: Path, evs: list, who: str) -> list[str]:
    """`harness-evidence` / `unverified-evidence` for each citation of `who` that does not read back."""
    errs = []
    for ev in evs:
        bad = read_back(root, ev if isinstance(ev, dict) else {})
        if bad == "harness":
            errs.append(f"harness-evidence: {who} cites {ev.get('path')}, a harness file (code_access.exclude) — "
                        f"cite the product code")
        elif bad:
            errs.append(f"unverified-evidence: {who}: {bad}")
    return errs


def search_code(repo: Path, text: str) -> str | None:
    """The first place the text occurs on the repo's integration branch (harness excluded), or None."""
    spec = ["--", "."] + [f":(exclude){x.rstrip('/')}"
                          for x in (pm.contract().get("code_access") or {}).get("exclude") or []]
    rc, out = _git(repo, "grep", "-n", "-F", text, pm.integration_ref(repo), *spec)
    if rc or not out.strip():
        return None
    first = out.splitlines()[0].split(":", 3)  # <ref>:path:line:text
    return f"{first[1]}:{first[2]}" if len(first) >= 3 else first[0]

