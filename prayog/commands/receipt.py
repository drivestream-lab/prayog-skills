#!/usr/bin/env python3
"""Look up a gate's merged pull request for one item: the check a step runs on its upstream gate.

Usage: prayog receipt <gate> <id> [--repo DIR] [--merged-json FILE]

A gate is passed when its pull request merged: the rulesets let it merge only with the approval of its head and
the `prayog` check. The receipt is that merged pull request — the latest merged one whose head branch is the
gate's route for the item (contract gates.<gate>.merge.from: `{kind}/{id}` for a work branch, `{kind}/{id}-{lane}`
for a lane, `{kind}/{id}-contract-…` for a contract, `{kind}/{id}-closure` for closure), listed directly, not
through the search index, which lags (the read is retried briefly right after a merge). --merged-json FILE gives
the merged pull requests without gh: a JSON list of {number, title, headRefName, baseRefName, headRefOid,
mergedAt}.

Refusals:
  missing-receipt   no merged pull request of the gate for the item — merge it first
  undropped-papers  a paper the gate drops is still on the tree (prayog check's drop list)

On PASS it prints `upstream: owner/name#N@head` — the merged pull request and its head — what /open-pr records.
An optional gate the repo does not have (`optional_by`: the wave gate under wave_signoff none or label) has no
receipt: it prints `N/A` with the setting and exits 0.

Exit 0 when the receipt holds (or the gate is n/a), 1 otherwise, 2 on a usage error, 4 (UNCHECKED) when the
pull requests cannot be read — a session that reads no forge (docs/governor.md), gh failing — and no
--merged-json is given. Stdlib only.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from prayog import manifest as pm
from prayog.facts import forge
from prayog.facts import pr as pr_facts
from prayog.facts import repo as git_repo


def head_pattern(gate: str, iid: str, at: dict | None = None) -> re.Pattern[str]:
    """The head branch of the gate's pull request for the item: its route's branch kind with the item filled in
    (and the instance, `at`: a task, a wave, a contract)."""
    c = pm.contract()
    merge = c["gates"][gate].get("merge") or {}
    b = c["branches"]
    template = re.escape(str(b[merge["from"]] if isinstance(b.get(merge["from"]), str)
                             else b["roles"][merge["from"]]["default"]))   # a branch role (release: integration)
    at = at or {}
    fills = {"kind": "(?:" + "|".join(re.escape(k) for k in c["kinds"]) + ")", "id": re.escape(iid),
             "lane": re.escape(str(merge.get("lane") or "")),
             **{k: re.escape(str(at[k])) if at.get(k) else rx
                for k, rx in (("contract", r"[^/]+"), ("task", r"[^/]+"), ("wave", r"\d+"))}}
    for key, rx in fills.items():
        template = template.replace(re.escape("{" + key + "}"), rx)
    return re.compile(f"^{template}$")


def merged_pr(gate: str, iid: str, merged: list[dict], at: dict | None = None) -> dict | None:
    """The latest merged pull request of the gate for the item, or None."""
    rx = head_pattern(gate, iid, at)
    hits = [p for p in merged if rx.match(str(p.get("headRefName") or "")) and p.get("state", "MERGED") == "MERGED"]
    return max(hits, key=lambda p: str(p.get("mergedAt") or ""), default=None)


def main(argv: list[str]) -> int:
    args, opts = [], {}
    it = iter(argv[1:])
    for a in it:
        if a in ("--repo", "--merged-json"):
            opts[a] = next(it, "")
        else:
            args.append(a)
    if len(args) != 2 or args[0] not in pm.gates():
        print(__doc__)
        return 2
    gate, iid = args
    repo = Path(opts.get("--repo", ".")).resolve()
    off = pm.optional_gate_off(gate, repo)
    if off:
        print(f"N/A   {gate} receipt for {iid}: {off} in {repo.name} — no {gate} pull request merges here")
        return 0
    if "--merged-json" in opts:
        merged = json.loads(Path(opts["--merged-json"]).read_text(encoding="utf-8"))
    elif forge.unread():
        print(pm.unchecked_line(f"the {gate} receipt for {iid}: {forge.unread()} (or pass --merged-json FILE)"))
        print(f"UNCHECKED  {gate} receipt for {iid}")
        return pm.UNCHECKED_EXIT
    else:
        try:
            merged = pm.retry(lambda: pr_facts.merged(repo, iid),
                              ok=lambda m: m is not None and merged_pr(gate, iid, m) is not None)
        except pr_facts.GraphQLError as e:
            print(f"REFUSE  graphql-error: GitHub refused the query ({e}) — check gh auth\nFAIL  {gate} receipt for {iid}")
            return 1
        if merged is None:
            print(pm.unchecked_line(f"the {gate} receipt for {iid}: gh could not list the pull requests (gh auth, "
                                    f"the network, a repo with no GitHub remote)"))
            print(f"UNCHECKED  {gate} receipt for {iid}")
            return pm.UNCHECKED_EXIT
    pr = merged_pr(gate, iid, merged or [])
    refuse = [] if pr else [f"missing-receipt: no merged {gate} pull request for {iid} — merge it first (its head "
                            f"branch: {pm.contract()['branches'][pm.gates()[gate]['merge']['from']]})"]
    kind, _ = pm.resolve_kind(repo, iid, None)
    if pr:
        kind = kind or pm.kind_from_branch(str(pr.get("headRefName") or ""), iid)
    if kind:
        drops, _ = pm.gate_drops(gate, iid, kind, repo)
        refuse += [f"undropped-papers: {d} should have left with the {gate} gate — drop it through a pull request"
                   for d in drops]
    for r in refuse:
        print(f"REFUSE  {r}")
    print(f"{'FAIL' if refuse else 'PASS'}  {gate} receipt for {iid}")
    if pr and not refuse:
        slug = git_repo.slug(repo)
        where = f"{slug[0]}/{slug[1]}" if slug else repo.name
        print(f"upstream: {where}#{pr.get('number')}@{pr.get('headRefOid')}")
    return 1 if refuse else 0
