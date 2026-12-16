#!/usr/bin/env python3
"""Check a gate's receipt for one item: the check every step runs on its upstream gate.

Usage: prayog receipt <gate> <id> [--repo DIR] [--kind KIND] [--pr N] [--pr-json FILE]

A gate's receipt (contract `receipts`) is three facts on the repo the gate's
pull request merged into:
  attestation  the latest attestation for the gate and item, a fenced yaml
               block in an Approve review body or a pull-request comment (read
               together, in time order), that passes policy-gate's accept rules
               (records.attestation.accept; prayog/rules/policy.py, from
               .github/prayog/policy.json):
               its author is a decider or attester of the gate whom autonomy
               lets sign this kind, it is not among the change's authors, it
               was not edited by someone else, its digests are valid, and its
               head is the merged head. An ignored attestation never counts.
               A gate that signs nothing (`signs: []`, e.g. harness) takes a
               plain approval instead: an APPROVED review on the merged head
               by a decider of the gate who is not an author of the change
  digests      every signed path still has the digest the attestation recorded
  dropped      nothing the gate drops (prayog check's drop list) is still there

Which pull request: --pr N reads that one. Otherwise the merged pull requests
that name the item (title or head branch; listed directly, not through the
search index, which lags): a merged repair pull request (`receipts.repair_title`,
`repair: <gate> <id>`) supersedes the original, so the latest one is checked;
else the latest merged pull request that carries an attestation for the gate
and item. The forge reads are retried briefly (it lags right after a merge).
--pr-json FILE gives the merged pull request without gh, in the shape
prayog/facts/pr.py describes.

Refusals, each naming the repair `/sign-gate <gate> <id> --repair`:
  missing-receipt   no accepted attestation for this gate and item (merged
                    without the gate; each ignored one is named with why)
  bypassed-receipt  the only otherwise-valid attestation signs a head that is
                    not the merged head (an admin bypass, or a push after the sign)
  stale-receipt     a signed path changed or went after the gate (edited after it)
  undropped-papers  a paper the gate drops is still on the tree

The kind is --kind, else the `kind:` stamp on the item's artifacts, else (the
papers are dropped or merged away) the branch, the artifacts before the drop,
and the merged pull request's head branch and attestation (pm.resolve_kind).
A signed path that a later gate on the kind path drops by design (its
`drop-at`, e.g. the spec package at integrate) is not stale while that later
gate's own receipt holds. On PASS it prints `upstream: owner/name#PR@head`,
what a downstream attestation names as prayog attest --upstream. A GraphQL error
from GitHub is a refusal of its own (graphql-error), never missing-receipt.

An optional gate the repo does not have (`optional_by`: the wave gate under
wave_signoff none or label) has no receipt: it prints `N/A` with the setting
and exits 0, never missing-receipt with a repair nobody can make.

Exit 0 when the receipt holds (or the gate is n/a), 1 otherwise, 2 on a usage
error, 4 (UNCHECKED) when the session reads no forge and no --pr-json is given
(docs/governor.md). A fact it cannot read here (a team, a signed commit not in
the clone) is printed as NOT CHECKED HERE, never guessed. Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path

from prayog import manifest as pm
from prayog.facts import forge
from prayog.facts import pr as pr_facts
from prayog.facts import repo as git_repo
from prayog.facts import teams
from prayog.rules import policy


def judged(gate: str, iid: str, kind: str, repo: Path, pr: dict | None) -> dict:
    """The receipt's attestation, judged by records.attestation.accept (policy.attestation_problem) on the merged
    pull request: {att: the latest accepted one on the merged head, else the latest that fails only `head`
    (check() reports it as bypassed-receipt), else None; ignored: why each other one was ignored; unchecked:
    what could not be read here}. None for a repo without policy.json reads as every attestation ignored."""
    out: dict = {"att": None, "ignored": [], "unchecked": []}
    if not pr:
        return out
    f = pr_facts.to_facts(pr)
    mine = [(n, a) for n in f.notes if (a := policy.parse_attestation(n.get("body") or ""))
            and a.get("gate") == gate and a.get("item") == iid]
    pol = git_repo.policy_file(repo)
    if pol is None:
        out["ignored"] = [f"{n['author'] or '?'}: no {pm.contract()['policy_json']['path']} to read the {gate} "
                          f"deciders from" for n, _ in mine]
        return out
    pol, unread = teams.for_signers(pol, repo, gate, [n["author"] for n, _ in mine])
    out["unchecked"] += [unread] if unread else []
    missing = pr_facts.read_contents(f, repo, policy.algorithm(pol))
    accepted, off_head = [], []
    for note, att in mine:
        unread_facts = str(att.get("facts-head") or "") in missing
        why = policy.attestation_problem(pol, f, note, att, [gate], kind, iid, at_head=False,
                                         digests=not unread_facts)
        if unread_facts and not why:
            out["unchecked"].append(f"{note['author']}'s digests at facts-head {str(att['facts-head'])[:7]} "
                                    f"(the commit is not in this clone)")
        if why:
            out["ignored"].append(f"{note['author'] or '?'}: {why}")
        elif att.get("head") == f.head_sha:
            accepted.append(att)
        else:
            off_head.append(att)
            out["ignored"].append(f"{note['author']}: head {str(att.get('head'))[:7]} is not the merged head "
                                  f"{f.head_sha[:7]}")
    out["att"] = (accepted or off_head or [None])[-1]
    return out


def is_repair(gate: str, iid: str, title: str) -> bool:
    return title.strip() == pm.contract()["receipts"]["repair_title"].format(gate=gate, id=iid)


def attested(pr: dict, gate: str, iid: str) -> bool:
    return any((a := policy.parse_attestation(n.get("body") or "")) and a.get("gate") == gate and a.get("item") == iid
               for n in pr_facts.notes(pr))


def fetch(gate: str, iid: str, kind: str, repo: Path, pr: str | None) -> dict | None:
    """The merged pull request that holds the receipt (see the module doc), or None."""
    if pr:
        return pm.retry(lambda: pr_facts.view(repo, pr))

    def find() -> dict | None:
        found = pr_facts.merged(repo, iid)
        repairs = [p for p in found if is_repair(gate, iid, p.get("title") or "")]
        for p in repairs[:1] or found:
            v = pr_facts.view(repo, p["number"])
            if v and (repairs or attested(v, gate, iid)
                      or (not pm.gates()[gate].get("signs") and plain_signer(gate, kind, repo, v)[0])):
                return v
        return None
    return pm.retry(find)


def plain_signer(gate: str, kind: str, repo: Path, pr: dict | None) -> tuple[str | None, str]:
    """(a decider whose approval of the merged head signs a gate that signs nothing (policy.plain_signers), or
    None; what could not be checked here)."""
    pol = git_repo.policy_file(repo)
    if not pr or not pr.get("headRefOid") or pol is None:
        return None, ""
    f = pr_facts.to_facts(pr)
    pol, unread = teams.for_signers(pol, repo, gate, policy.fresh_approvers(f))
    return next(iter(policy.plain_signers(pol, f, gate, kind)), None), unread


def check(gate: str, iid: str, kind: str, repo: Path, att: dict | None, pr: dict | None,
          ignored: list[str] | None = None) -> list[str]:
    fix = pm.contract()["receipts"]["repair"].format(gate=gate, id=iid)
    if att is None and not pm.gates()[gate].get("signs") and plain_signer(gate, kind, repo, pr)[0]:
        drops, _ = pm.gate_drops(gate, iid, kind, repo)
        return [f"undropped-papers: {d} should have left with the {gate} gate — repair: {fix}" for d in drops]
    if att is None:
        plain = "" if pm.gates()[gate].get("signs") else \
            f" and no approval of the merged head by a {gate} decider who is not an author"
        why = f"; ignored: {'; '.join(ignored)}" if ignored else ""
        return [f"missing-receipt: no accepted {gate} attestation for {iid}{plain} (merged without the gate?){why} "
                f"— repair: {fix}"]
    out = []
    if pr and pr.get("headRefOid") and pr["headRefOid"] != att.get("head"):
        out.append(f"bypassed-receipt: pull request #{pr.get('number')} merged at {pr['headRefOid'][:7]}, but the "
                   f"{gate} attestation signs {str(att.get('head'))[:7]} (an admin bypass or a push after the sign) "
                   f"— repair: {fix}")
    digests = att.get("digests") if isinstance(att.get("digests"), dict) else {}
    algo = pm.contract()["attestation_digest"]["algorithm"]
    path = pm.kind_path(kind)
    later_holds: dict[str, bool] = {}
    for rel, want in digests.items():
        art = pm.artifact_at(repo / rel)
        drop_at = pm.contract()["artifacts"][art].get("drop-at") if art else None
        if drop_at == gate and not (repo / rel).exists():
            continue  # the gate signed it and dropped it in the same pull request (integrate: the closeouts)
        if not (repo / rel).exists() and drop_at in pm.gates() and drop_at in path \
                and gate in path and path.index(drop_at) > path.index(gate):
            if drop_at not in later_holds:
                later_holds[drop_at] = later_receipt_holds(drop_at, iid, kind, repo)
            if later_holds[drop_at]:
                continue  # a later gate dropped it by design (drop-at), and its own receipt holds
            out.append(f"stale-receipt: {rel} is gone; the {drop_at} gate drops it by design, but no {drop_at} "
                       f"receipt holds for {iid} (prayog receipt {drop_at} {iid}); while the {drop_at} pull request is "
                       f"open, run this check on its pre-drop commit (git switch --detach <facts-head>) — once it "
                       f"merged, repair: {fix}")
            continue
        if not (repo / rel).exists():
            out.append(f"stale-receipt: {rel} is gone since the {gate} gate signed it — repair: {fix}")
        elif git_repo.path_digest(repo, None, rel, algo) != want:
            out.append(f"stale-receipt: {rel} changed after the {gate} gate signed it — repair: {fix}")
    drops, _ = pm.gate_drops(gate, iid, kind, repo)
    out += [f"undropped-papers: {d} should have left with the {gate} gate — repair: {fix}" for d in drops]
    return out


def later_receipt_holds(gate: str, iid: str, kind: str, repo: Path) -> bool:
    """A later gate's receipt holds: its merged pull request carries an accepted attestation and nothing
    is wrong with it (the drop that removed an earlier gate's signed paths went through that gate)."""
    pr = fetch(gate, iid, kind, repo, None)
    j = judged(gate, iid, kind, repo, pr)
    return j["att"] is not None and not check(gate, iid, kind, repo, j["att"], pr, j["ignored"])


def main(argv: list[str]) -> int:
    args, opts = [], {}
    it = iter(argv[1:])
    for a in it:
        if a in ("--repo", "--kind", "--pr", "--pr-json"):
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
        print(f"N/A   {gate} receipt for {iid}: {off} in {repo.name} — nothing signs the {gate} gate here, so "
              f"there is no receipt to check (and nothing to repair)")
        return 0
    try:
        kind, bad = pm.resolve_kind(repo, iid, opts.get("--kind"))
        pr = pr_facts.read_file(opts["--pr-json"]) if "--pr-json" in opts else None
        if bad and bad[0].startswith("unknown-kind:") and not opts.get("--kind"):
            # the papers are gone (dropped, merged): the merged pull request still names the kind
            pr = pr or fetch(gate, iid, None, repo, opts.get("--pr"))
            kind, bad = pm.resolve_kind(repo, iid, None, pr_kinds(gate, iid, pr))
        if bad:
            print(f"REFUSE  {bad[0]}\nFAIL  {gate} receipt for {iid}\n\nNext: prayog receipt {gate} {iid} --kind <kind>")
            return 1
        if pr is None and forge.unread():
            print(pm.unchecked_line(f"the {gate} receipt for {iid}: {forge.unread()} (or pass --pr-json FILE)"))
            print(f"UNCHECKED  {gate} receipt for {iid}")
            return pm.UNCHECKED_EXIT
        if pr is None:
            pr = fetch(gate, iid, kind, repo, opts.get("--pr"))
        j = judged(gate, iid, kind, repo, pr)
        refuse = check(gate, iid, kind, repo, j["att"], pr, j["ignored"])
        unchecked = j["unchecked"] + ([u] if j["att"] is None and (u := plain_signer(gate, kind, repo, pr)[1]) else [])
    except pr_facts.GraphQLError as e:
        print(f"REFUSE  graphql-error: GitHub refused the query ({e}) — check gh auth; if it names the query, "
              f"report it against prayog receipt\nFAIL  {gate} receipt for {iid}")
        return 1
    for r in refuse:
        print(f"REFUSE  {r}")
    for u in dict.fromkeys(unchecked):
        print(pm.unchecked_line(u))
    print(f"{'FAIL' if refuse else 'PASS'}  {gate} receipt for {iid}")
    att = j["att"]
    if not refuse and att and pr and pr.get("number"):
        slug = git_repo.slug(repo)
        if slug:  # what a downstream attestation names as --upstream
            print(f"upstream: {slug[0]}/{slug[1]}#{pr['number']}@{att.get('head')}")
    return 1 if refuse else 0


def pr_kinds(gate: str, iid: str, pr: dict | None) -> dict[str, str | None]:
    """The kind the merged pull request names: its head branch ({kind}/{id}…) and its attestations for
    the gate and item (pm.resolve_kind hints)."""
    if not pr:
        return {}
    out = {f"pull request #{pr.get('number')} branch {pr.get('headRefName')}":
           pm.kind_from_branch(pr.get("headRefName") or "", iid)}
    for note in pr_facts.notes(pr):
        att = policy.parse_attestation(note.get("body") or "")
        if att and att.get("gate") == gate and att.get("item") == iid:
            out[f"pull request #{pr.get('number')} {gate} attestation by {note['author']}"] = att.get("kind")
    return out
