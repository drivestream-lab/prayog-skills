#!/usr/bin/env python3
"""Propose or check a work item id from its kind's id format.

Usage: prayog ids propose --kind KIND [--repo NAME] [--issue N] [--revision-of ID]
                           [--existing ID ...] [--existing-text FILE|-]
                           [--policy DIR | --meta DIR] [--json]
       prayog ids check ID --kind KIND [--repo NAME] [--issue N]
                           [--policy DIR | --meta DIR] [--json]

  --kind KIND          the item's kind (a contract kind)
  --repo NAME          the repo that holds the intake issue ({repo} is its code;
                       default: the --policy repo's GitHub origin name)
  --issue N            the intake issue number ({issue})
  --revision-of ID     propose the next revision of a rejected item (contract
                       item_id.revision: INIT-XXX-010 → INIT-XXX-010-001),
                       one more than the highest revision in use
  --existing ID        an item id already in use (repeatable)
  --existing-text F    text to scan for ids in use, '-' for stdin; the next
                       free {nnn} of the kind is one more than the highest id of
                       that kind found in it. {nnn} is counted programme-wide
                       (contract item_id.nnn_scope / nnn_sources): give it, from
                       every programme repo, the intake issues' board markers
                       (<!-- prayog-board: ID -->), the branch names
                       (git ls-remote --heads), the head branch of every pull
                       request in any state, closed and unmerged included
                       (gh pr list --state all --json headRefName), and the
                       integration branch's merge subjects (git log --merges
                       --format=%s)
  --programme SLUG     the programme slug a missing code is recommended from
                       (default: the common prefix of the repo names)
  --policy DIR         a repo whose .github/prayog/policy.json (contract
                       policy_json.path) holds item_ids, programme_code and
                       repo_codes, as the setup writes them (default: .)
  --meta DIR           read them from the meta repo's delivery file instead
                       (item_ids, programme_code, repos.<name>.code) and the
                       repo names from its .prayog/programme.json
  --json               print {verdict, id, kind, format, example, findings}

The formats are the contract's item_id.formats with the delivery file's item_ids over
them; a kind with no format of its own takes '*'. Placeholders: {prog}
programme_code, {repo} repos.<repo>.code, {issue} the intake issue number,
{nnn} the next free number of the kind (zero-padded to the count of n),
{KIND} the kind upper-cased. Every id also matches the contract's item_id
pattern (the outer rule).

propose prints the id the format gives (triage-item offers it as the
recommended option). check refuses an id outside its kind's format, naming
the format and an example; {repo} must be the intake repo's code and, with
--issue, {issue} the intake issue (a BUG-WEB-48 is refused in the api repo, a
BUG-API-31 for issue 48). With no formats written (no policy.json item_ids,
no --meta) only the outer rule applies.

Exit 0 on a proposal or a valid id, 1 on a refusal, 2 on a usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from prayog import manifest as pm


def from_meta(meta: Path) -> dict:
    """item_ids (merged over the contract formats), programme_code and repo_codes from the meta repo's delivery
    file; the repo names from its programme.json."""
    from prayog import yamlread as miniyaml
    files = sorted((meta / ".prayog").glob("delivery-*.yaml"))
    raw = (miniyaml.load_file(files[0]) or {}) if files else {}
    ids = {"item_ids": pm.id_formats({"item_ids": raw.get("item_ids") or {}})}
    if raw.get("programme_code"):
        ids["programme_code"] = str(raw["programme_code"])
    codes = {name: str(r["code"]) for name, r in (raw.get("repos") or {}).items()
             if isinstance(r, dict) and r.get("code")}
    if codes:
        ids["repo_codes"] = codes
    # the programme slug a missing code is recommended from
    ids["repo_names"] = list(pm.programme(meta).get("repos") or raw.get("repos") or {})
    return ids


def origin_name(repo: Path) -> str | None:
    """The repository name (without the owner) of the checkout's GitHub origin, or None."""
    r = subprocess.run(["git", "-C", str(repo), "config", "--get", "remote.origin.url"], capture_output=True, text=True)
    m = re.search(r"github\.com[:/][\w.-]+/([\w.-]+?)(?:\.git)?$", r.stdout.strip())
    return m.group(1) if m else None


def existing_ids(kind: str, ids: dict, given: list[str], text: str) -> list[str]:
    """The ids in use: the given ones plus every id of the kind's format found in the text, also where a
    suffix follows it (a task branch `{kind}/{id}-{task}`, `{kind}/{id}-integrate`): the longest leading
    run of a word's hyphen-joined parts that is an id counts."""
    rx = pm.item_id_regex(kind, ids)
    found = []
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9-]*", text):
        parts = m.group(0).split("-")
        found += [c for c in ("-".join(parts[:i]) for i in range(len(parts), 0, -1)) if rx.fullmatch(c)][:1]
    return list(dict.fromkeys([*given, *found]))


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="Propose or check a work item id from its kind's id format.")
    ap.add_argument("action", choices=["propose", "check"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--kind", required=True)
    ap.add_argument("--repo")
    ap.add_argument("--issue", type=int)
    ap.add_argument("--revision-of")
    ap.add_argument("--existing", action="append", default=[])
    ap.add_argument("--existing-text")
    ap.add_argument("--programme", help="the programme slug a missing code is recommended from (default: the "
                                        "common prefix of the programme's repo names)")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--policy", default=".")
    src.add_argument("--meta")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv[1:])
    if a.kind not in pm.contract()["kinds"]:
        ap.error(f"--kind {a.kind!r} is not a contract kind (one of: {', '.join(pm.contract()['kinds'])})")
    if (a.action == "check") != bool(a.id):
        ap.error("check takes the id to check; propose takes none")
    if a.revision_of and a.action != "propose":
        ap.error("--revision-of goes with propose")
    ids = from_meta(Path(a.meta)) if a.meta else pm.id_policy(Path(a.policy))
    repo = a.repo or origin_name(Path(a.policy))
    fmt, example = pm.id_format(a.kind, ids), pm.item_id_example(a.kind, ids, repo, a.issue)
    out = {"kind": a.kind, "format": fmt, "example": example, "id": a.id, "findings": []}
    if a.action == "propose":
        text = ""
        if a.existing_text:
            text = sys.stdin.read() if a.existing_text == "-" else Path(a.existing_text).read_text(encoding="utf-8")
        try:
            used = existing_ids(a.kind, ids, a.existing, text)
            out["id"] = (pm.next_revision(a.revision_of, a.kind, ids, used) if a.revision_of
                         else pm.render_item_id(a.kind, ids, repo, a.issue, used, a.programme))
        except pm.ItemIdError as e:
            out["findings"] = [str(e)]
    else:
        out["findings"] = pm.item_id_problems(a.id, a.kind, ids, repo, a.issue)
    out["verdict"] = "FAIL" if out["findings"] else "PASS"
    if a.json:
        print(json.dumps(out, indent=2))
    elif out["findings"]:
        for f in out["findings"]:
            print(f"FAIL  {f}")
    elif a.action == "propose":
        print(f"PASS  {out['id']} — the {a.kind} id format {fmt}")
        print(f"Next: offer {out['id']} as the recommended id (any id the format allows can replace it); "
              f"prayog ids check <id> --kind {a.kind} before you mark the intake issue")
    else:
        print(f"PASS  {a.id} matches the {a.kind} id format {fmt}" if ids.get("item_ids")
              else f"PASS  {a.id} matches the contract's item_id (no id formats written in policy.json yet)")
    return 1 if out["findings"] else 0
