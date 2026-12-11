"""Validate an impact map: which repos an item touches, with evidence anyone can re-check (rc.9, #192).

Usage: impact_lint.py docs/impact/{id}.md

The impact map lives in the meta repo; the programme's repos are cloned beside it
(the layout launchpad sets up). Every claim is re-checked here, without the agent
and without any MCP: what was cited is read back with git, and what was declared
absent is searched for again.

Manifest (```json under ## manifest):
  {item, sources: [...], callouts: [...]        (references/sources.md; the PRD is mandatory)
   code_access: [workspace | github-search | code-graph],
   repos: [{repo, verdict: in | maybe | out, why,
            link: call | event | data | library | pipeline,                 # in / maybe
            evidence: [{source, at: "<repo>@<commit>", path, line, quote}],   # in / maybe: a use site
            searched: ["<text searched for>", ...],                         # out
            q: "Q<n>",                                                      # maybe
            access: catalog-only}],                                         # an unreadable repo
   handoff: {stage: map-impact, outcome: pass | needs-input, next}}

Findings:
  bad-manifest          missing / invalid manifest, repo row or vocabulary
  bad-stamp-lane        the stamp does not name map-impact and its lane
  no-code-access        no code-access source named (contract code_access.sources)
  missing-evidence      an in / maybe row cites nothing
  unverified-evidence   a citation does not read back: no such repo, commit, file or line, or
                        the line does not contain the quote, or the commit is not on the repo's
                        integration branch
  harness-evidence      a citation points into harness files (contract code_access.exclude)
  unsearched-out        an out row records no searches
  out-contradicted      a search an out row records finds the text in that repo
  unasked-maybe         a maybe row names no question, or its question is not in the log
  unknown-repo          a row names a repo that is not cloned beside the meta repo (and is not catalog-only)
  unmapped-repo         a service repo in the catalog has no row
  missing-link          an in / maybe row names no link type (contract code_access.link_types)
  bad-access            a catalog-only row is out, or no callout names it
  bad-handoff           handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "map-impact"
VERDICTS = ("in", "maybe", "out")


def _git(repo: Path, *a: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    return r.returncode, r.stdout


def code_access() -> dict:
    return pm.contract().get("code_access") or {}


def excluded(path: str) -> bool:
    return any(path == x.rstrip("/") or path.startswith(x.rstrip("/") + "/") for x in code_access().get("exclude") or [])


def integration(repo: Path) -> str:
    return pm.integration_ref(repo)


def verify(root: Path, ev: dict) -> str | None:
    """None when the citation reads back; otherwise why not."""
    try:
        name, sha = str(ev["at"]).split("@", 1)
        path, line, quote = str(ev["path"]), int(ev["line"]), str(ev["quote"])
    except (KeyError, ValueError, TypeError):
        return f"evidence needs at '<repo>@<commit>', path, line and quote: {ev}"
    repo = root / name.split("/")[-1]
    if not (repo / ".git").exists():
        return f"{name} is not cloned beside the meta repo"
    if excluded(path):
        return "harness"
    if _git(repo, "cat-file", "-e", f"{sha}^{{commit}}")[0]:
        return f"{name}@{sha[:12]}: no such commit"
    if _git(repo, "merge-base", "--is-ancestor", sha, integration(repo))[0]:
        return f"{name}@{sha[:12]} is not on {integration(repo)}"
    rc, text = _git(repo, "cat-file", "-p", f"{sha}:{path}")
    if rc:
        return f"{path} does not exist in {name}@{sha[:12]}"
    lines = text.splitlines()
    if not 0 < line <= len(lines) or quote not in lines[line - 1]:
        got = lines[line - 1].strip() if 0 < line <= len(lines) else "(no such line)"
        return f"{name}/{path}:{line} does not contain {quote!r} (it reads {got!r})"
    return None


def search(repo: Path, text: str) -> str | None:
    """The first place the text occurs on the repo's integration branch (harness excluded), or None."""
    spec = ["--", "."] + [f":(exclude){x.rstrip('/')}" for x in code_access().get("exclude") or []]
    rc, out = _git(repo, "grep", "-n", "-F", text, integration(repo), *spec)
    if rc or not out.strip():
        return None
    first = out.splitlines()[0].split(":", 3)  # <ref>:path:line:text
    return f"{first[1]}:{first[2]}" if len(first) >= 3 else first[0]


def catalog_services(meta: Path) -> set[str]:
    """The catalog's service repos (not the meta repo), {} without a catalog."""
    import miniyaml
    files = sorted((meta / "config").glob("service-catalog-*.yaml"))
    svcs = ((miniyaml.load_file(files[0]) or {}).get("services") or {}) if files else {}
    return {n for n, s in svcs.items() if isinstance(s, dict) and s.get("type", "service") != "meta"
            and s.get("stack") != "meta-pm" and n != meta.name}


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    root = path.resolve().parents[3] if len(path.resolve().parents) > 3 else path.resolve().parent
    allowed = code_access().get("sources") or []
    if not [s for s in m.get("code_access") or [] if s in allowed]:
        errs.append(f"no-code-access: name the code-access source used ({', '.join(allowed)}); an impact map "
                    f"from the catalog alone is a guess")
    rows = m.get("repos")
    if not isinstance(rows, list) or not rows:
        return errs + ["bad-manifest: repos is a non-empty list of rows"]
    meta = path.resolve().parents[2]
    for name in sorted(catalog_services(meta) - {str(r.get("repo")).split("/")[-1] for r in rows
                                                  if isinstance(r, dict)}):
        errs.append(f"unmapped-repo: {name} is a service repo in the catalog with no row — every repo is in, "
                    f"maybe or out")
    links = set(code_access().get("link_types") or {})
    called = " ".join(str(c.get("what", "")) for c in m.get("callouts") or [] if isinstance(c, dict))
    asked = {q["id"] for p in path.parent.glob(f"{path.stem}-questions.md")
             for q in pm.question_blocks(p.read_text(encoding="utf-8"))}
    for r in rows:
        if not isinstance(r, dict) or r.get("verdict") not in VERDICTS or not r.get("repo") or not r.get("why"):
            errs.append(f"bad-manifest: each row has repo, verdict ({' | '.join(VERDICTS)}) and why: {r}")
            continue
        name = str(r["repo"]).split("/")[-1]
        repo = root / name
        if r["verdict"] in ("in", "maybe") and r.get("link") not in links:
            errs.append(f"missing-link: {name} is {r['verdict']}; name how it is linked to the change "
                        f"({' | '.join(sorted(links))})")
        if r.get("access") == "catalog-only":
            if r["verdict"] == "out" or name not in called:
                errs.append(f"bad-access: {name} could not be read — it cannot be out, and a callout names it")
            if r["verdict"] == "maybe" and (not r.get("q") or r["q"] not in asked):
                errs.append(f"unasked-maybe: {name} is a maybe; name its question (q) in the impact questions log")
            continue
        if not (repo / ".git").exists():
            errs.append(f"unknown-repo: {r['repo']} is not cloned beside the meta repo ({root})")
            continue
        if r["verdict"] in ("in", "maybe"):
            evs = r.get("evidence") or []
            if not evs:
                errs.append(f"missing-evidence: {name} is {r['verdict']} but cites no code")
            for ev in evs:
                bad = verify(root, ev if isinstance(ev, dict) else {})
                if bad == "harness":
                    errs.append(f"harness-evidence: {name} cites {ev.get('path')}, a harness file "
                                f"(code_access.exclude) — cite the product code")
                elif bad:
                    errs.append(f"unverified-evidence: {bad}")
        if r["verdict"] == "out":
            searched = [s for s in r.get("searched") or [] if str(s).strip()]
            if not searched:
                errs.append(f"unsearched-out: {name} is out but records no searches — list what you searched for")
            for s in searched:
                hit = search(repo, str(s))
                if hit:
                    errs.append(f"out-contradicted: {name} is out, but {s!r} is at {name}/{hit} — re-judge it "
                                f"(in, or a maybe question for its owner)")
        if r["verdict"] == "maybe" and (not r.get("q") or r["q"] not in asked):
            errs.append(f"unasked-maybe: {name} is a maybe; name its question (q) and write it to the "
                        f"impact questions log for its owner")
    outcome = (m.get("handoff") or {}).get("outcome")
    errs += pm.check_handoff(m, SKILL, outcome)
    return errs


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    errs = lint(Path(argv[1]))
    print("FAIL" if errs else "PASS", argv[1])
    for e in errs:
        print("  " + e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
