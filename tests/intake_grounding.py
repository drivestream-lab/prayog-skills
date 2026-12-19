"""Test helper: turn the spec-lane base package (grounded on a PRD) into one grounded on the triaged intake issue.

A kind with no prd gate on its path (bug, enhancement, an extension kind, …) grounds its spec on the intake
issue (contract gates.spec.upstream_else: intake): /ground-prd writes docs/grounding/{id}/intake.md (the issue
body with its board marker, the triage stamp comment, and the REQs minted from the issue, each quoting it) and
records intake_source {repo, issue} instead of prd_source. This helper does that to a copy of the base package,
renaming the item and its kind, so a test can walk it through the spec gate.
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

BASE_ID = "INIT-FX-030"
J = re.compile(r"```json\n(.*?)\n```", re.S)

ISSUE = """Visitors lose what they typed when the name form fails.

Expected: past entries are offered when the visitor focuses the field. When the submit fails, a failure
notice is shown and nothing is confirmed. While the reply is pending, a waiting state shows, and it turns
into a failure after 10 s.
"""
REQS = [
    {"id": "REQ-01", "text": "past entries are offered on focus",
     "quote": "past entries are offered when the visitor focuses the field"},
    {"id": "REQ-02", "text": "a failed submit shows a failure notice",
     "quote": "When the submit fails, a failure notice is shown and nothing is confirmed."},
    {"id": "REQ-03", "text": "a pending reply shows a waiting state, bounded at 10 s",
     "quote": "a waiting state shows, and it turns into a failure after 10 s"},
]


def _manifest(path: Path, fn) -> None:
    text = path.read_text(encoding="utf-8")
    m = json.loads(J.search(text).group(1))
    fn(m)
    path.write_text(J.sub(lambda _: "```json\n" + json.dumps(m, indent=2) + "\n```", text, count=1), encoding="utf-8")


def stamp(kind: str, repo: str, skill: str = "ground-prd", role: str = "tech-lead", lane: str = "spec") -> str:
    return (f"---\ncontract-version: 3\nskill: {skill}\nskill-version: 3.0.0-rc.8\nkind: {kind}\nrepo: {repo}\n"
            f"role: {role}\nlane: {lane}\nact: judge\nactor: lead-a\nactor-type: human\nmodel: n/a\n---\n")


def intake_snapshot(iid: str, kind: str, repo: str, issue: int, title: str = "Name form keeps the visitor's input",
                    body: str = ISSUE, reqs: list[dict] | None = None) -> str:
    triage = (f"| skill | triage-item |\n| skill-version | 3.0.0-rc.8 |\n| kind | {kind} |\n| repo | {repo} |\n"
              f"| role | tech-lead |\n| act | triage |\n| actor | lead-a |\n| actor-type | human |")
    m = {"intake": {"repo": repo, "issue": issue}, "ids": {"reqs": reqs if reqs is not None else REQS}}
    return (stamp(kind, repo) + f"\n# Intake — {iid}: {title}\n\n## triage\n{triage}\n\n## issue\n{body}\n"
            f"<!-- prayog-board: {iid} -->\n\n## manifest\n```json\n{json.dumps(m, indent=2)}\n```\n")


def ground_on_intake(root: Path, iid: str, kind: str, issue: int = 31, api: str = "fx-api") -> Path:
    """Rewrite the package under root/<api> (and drop the meta clone): item `iid` of `kind`, grounded on the
    intake issue <owner>/<api>#issue. Returns the service repo."""
    repo = root / api
    shutil.rmtree(root / "fx-meta", ignore_errors=True)
    for sub in ("docs/grounding", "docs/spec"):
        src = repo / sub / BASE_ID
        if src.exists() and iid != BASE_ID:
            src.rename(repo / sub / iid)
    for p in list(repo.rglob("*.md")) + list(repo.rglob("*.yaml")):
        text = p.read_text(encoding="utf-8").replace(BASE_ID, iid)
        p.write_text(re.sub(r"^kind: initiative$", f"kind: {kind}", text, flags=re.M), encoding="utf-8")
    g = repo / "docs" / "grounding" / iid
    (g / "prd.md").unlink()
    owner = "drivestream-lab"
    (g / "intake.md").write_text(intake_snapshot(iid, kind, f"{owner}/{api}", issue), encoding="utf-8")

    def report(m: dict) -> None:
        m.pop("prd_source", None)
        m["intake_source"] = {"repo": f"{owner}/{api}", "issue": issue}
        m["read"] = [r.replace("prd.md", "intake.md") for r in m.get("read") or []]
    _manifest(g / "report.md", report)
    _manifest(repo / "docs" / "spec" / iid / "spec.md",   # no meta clone: the spec read the intake, not a PRD
              lambda m: m.update(read=[r for r in m.get("read") or [] if not r.startswith("../fx-meta/")]))
    wm = repo / "docs" / "spec" / iid / "manifest.yaml"
    doc = json.loads(wm.read_text(encoding="utf-8"))
    for w in doc.get("work") or []:
        for t in w.get("tasks") or []:
            if (t.get("context") or {}).get("prd-sections"):
                t["context"]["prd-sections"] = ["issue"]
    wm.write_text(json.dumps(doc, indent=2), encoding="utf-8")
    return repo
