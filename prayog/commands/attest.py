#!/usr/bin/env python3
"""Print a gate attestation for the decider to paste into the Approve review.

Usage: prayog attest <gate> <id> --pr NUMBER --facts-ref SHA --signer LOGIN
                 --actor-type human|agent [--model MODEL] [--on-behalf-of LOGIN] [--kind KIND]
                 [--repo DIR] [--upstream owner/name#PR@SHA | owner/name#ISSUE ...]

--kind is needed only when the kind is ambiguous: by default it is the `kind:`
stamp on the item's artifacts, and after the drop the stamp at --facts-ref,
the checked-out branch ({kind}/{id}-integrate) or the dropped artifacts
(prayog.manifest.resolve_kind).

Nobody writes digests by hand (sign-gate). Run it in the repo the gate's pull
request lives in, on the head you approve, after the drop is committed
(sign-gate § Drop, then sign). Everything comes from the gate's contract
declaration (references/gate-script.md). No gate name is written here:

  head            the current commit (the one that merges)
  facts-head      the commit the gate's facts were read at (before the drop)
  digest-algorithm  the contract's digest algorithm (records.attestation.digest)
  artifact-paths  what the gate `signs`, resolved as prayog check resolves it, read
                  at facts-head (a gate may sign what it drops: integrate signs
                  the closeouts and drops them in the same pull request)
  digests         the contract's digest rule for each of those paths at facts-head
  upstream-heads  required when the gate's `upstream` gate is on the item's
                  kind path (`--upstream owner/name#PR@SHA`: its merged pull
                  request and attested head); when it is not and the gate
                  declares `upstream_else: intake`, the triaged intake issue
                  the walk grounded on (`--upstream owner/name#ISSUE`, the
                  grounding's intake_source)
  stamp           stamp_fields: sign-gate's skill-version, role = the gate's
                  decider (or the kind's, `decider_from`), act = sign, actor =
                  --signer, actor-type, model (n/a for a person)

It refuses (FAIL, exit 1):
  - a gate whose decider is none (policy-review guards it, not an attestation)
  - a signer policy-gate would not accept, read from the repo's policy.json
    (no file refuses too): one who is not a decider or attester of the gate,
    an --actor-type that does not match the governance agents list, or an
    agent where autonomy.sign.<gate>.<kind> is human; the refusal names who
    may sign
  - uncommitted changes: a changed tracked file, or an untracked file inside
    what the gate signs or drops (other untracked files, e.g. build output,
    and ignored files do not count); the refusal names them
  - papers not dropped: a path the gate drops (its `drop-at` artifacts) is
    still at the head it would attest; policy-gate refuses the same, so the
    drop is committed before anyone signs
  - a pull request it cannot read (fails closed: no head, no attestation)
  - a draft pull request, or a HEAD that is not the pull request's head
    (both reads are retried briefly first: the forge lags right after a push)
  - a signer among the change's authors (the pull request's opener, or a
    commit's git author or committer, merge commits included except one
    GitHub committed and signed (independence.merge_exempt_committers and
    merge_exempt_requires: its merge and "Update branch" buttons); never a Co-Authored-By co-author) when
    the contract's independence rule names the reviewer `not-an-author`
  - a missing --upstream when the upstream gate is on the kind path, or, with
    no upstream gate there, the intake issue under `upstream_else: intake`
  - a gate that signs artifacts of which none exists for the item

Exit 0, 1 with a reason, 2 on a usage error. Stdlib only.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from prayog import manifest as pm
from prayog.facts import forge
from prayog.facts import pr as pr_facts
from prayog.facts import repo as git_repo
from prayog.facts import teams
from prayog.rules import policy

FLAGS = ("--pr", "--facts-ref", "--repo", "--upstream", "--signer", "--actor-type", "--model", "--kind",
         "--on-behalf-of")


def uncommitted(gate: str, iid: str, kind: str, repo: Path) -> list[str]:
    """Changes that make the working tree differ from HEAD for this attestation: every change to a tracked
    file, and an untracked file only inside what the gate signs or drops (it would change a digest or
    hide a drop). Ignored files never show (git respects .gitignore); other untracked files, such as build
    output a .gitignore does not list, do not matter to the attestation."""
    out = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "--untracked-files=all"],
                         capture_output=True, text=True, check=True).stdout.splitlines()
    scope = [p.rstrip("/") for p in pm.signed_paths(gate, iid, repo) + pm.gate_drops(gate, iid, kind, repo)[0]]
    dirty = []
    for line in out:
        status, path = line[:2], line[3:].strip().strip('"')
        if status != "??" or any(path == s or path.startswith(s + "/") for s in scope):
            dirty.append(path)
    return dirty


def signer_policy(gate: str, kind: str, signer: str, repo: Path) -> tuple[dict | None, str, str]:
    """(the repo's policy.json with the gate's deciders read when the signer is a person, why the signer is
    refused, what was not checked here). policy-gate's rule (policy.signer_problem) decides; it names who may
    sign."""
    pol = git_repo.policy_file(repo)
    if pol is None:
        return None, f"no {pm.contract()['policy_json']['path']} in {repo.name} to read the {gate} signers from — " \
                     f"apply the programme setup to the repo (it writes the file), then re-run", ""
    pol, unread = teams.for_signers(pol, repo, gate, [signer])
    return pol, "", unread


def canonical(pol: dict, gate: str, login: str) -> str:
    """The login as policy.json and the teams spell it (GitHub logins ignore case; a typed --signer may not)."""
    rule = (pol.get("gates") or {}).get(gate) or {}
    known = [*(pol.get("agents") or []), *(rule.get("deciders") or []), *(rule.get("attesters") or []),
             *[x for k in (rule.get("kinds") or {}).values() for x in [*(k.get("deciders") or []),
                                                                      *(k.get("attesters") or [])]]]
    return next((k for k in known if k.lower() == login.lower()), login)


def refusal(gate: str, iid: str, opts: dict, repo: Path, kind: str, head: str) -> str | None:
    if pm.gate_decider(gate, kind) in ("", "none"):
        return f"the {gate} gate has no decider ({pm.gates()[gate].get('enforced_by', 'its policy check')} guards it); " \
               f"there is nothing to attest"
    pol, why, unread = signer_policy(gate, kind, opts["--signer"], repo)
    signer = opts["--signer"] = canonical(pol, gate, opts["--signer"]) if pol else opts["--signer"]
    why = why or policy.signer_problem(pol, gate, kind, signer, opts["--actor-type"])
    if why:
        return why
    if unread:
        opts["unchecked"] = unread
    dirty = uncommitted(gate, iid, kind, repo)
    if dirty:
        more = f" (+{len(dirty) - 5} more)" if len(dirty) > 5 else ""
        return f"uncommitted changes ({', '.join(dirty[:5])}{more}) — commit the drop and push it, then attest " \
               f"the pushed head"
    for art in pm.gates()[gate].get("signs") or []:  # independence reads the stamps too
        for rel in pm.artifact_files(art, iid, repo):
            p = repo / rel
            if p.suffix == ".md" and p.is_file() and signer.lower() in pm.stamp_people(pm.frontmatter(p.read_text(encoding="utf-8"))):
                return f"{signer} is named in {rel}'s stamp (actor or on-behalf-of): an agent's work for " \
                       f"a person is that person's work, and they never sign it (independence) — another member " \
                       f"of the {pm.gate_decider(gate, kind)} team signs"
    undropped = pm.gate_drops(gate, iid, kind, repo)[0]  # the tree is HEAD now: what policy-gate reads
    if undropped:
        return f"papers not dropped: {', '.join(undropped)} — commit the drop (the PR's opener or agent), then sign"
    n = opts["--pr"]
    # the forge lags right after a push: re-read briefly until the head shows (pm.retry)
    if forge.unread():
        return f"cannot read pull request #{n}: {forge.unread()} — an attestation is made where the forge is read " \
               f"(PRAYOG_FORGE=gh with a credential)"
    pr = pm.retry(lambda: pr_facts.view(repo, n), lambda p: p is not None and p.get("headRefOid") == head)
    if pr is None or not pr.get("headRefOid"):
        return f"cannot read pull request #{n}'s head — check gh auth and the network, then re-run (nothing is attested)"
    if pr.get("isDraft"):
        return f"pull request #{n} is a draft — mark it ready for review first"
    if pr["headRefOid"] != head:
        return f"HEAD {head[:7]} is not pull request #{n}'s head {pr['headRefOid'][:7]} — push the drop (git push), " \
               f"then re-run"
    up, ups = pm.gates()[gate].get("upstream"), opts.get("--upstream") or []
    if up and up in pm.kind_path(kind) and not any(UP_GATE.fullmatch(u) for u in ups):
        return f"a {gate} attestation names the signed {up} gate — add --upstream owner/name#PR@SHA " \
               f"(the merged {up} pull request and its attested head)"
    alt = pm.gates()[gate].get("upstream_else")
    if up and up not in pm.kind_path(kind) and alt and not any(UP_INTAKE.fullmatch(u) for u in ups):
        return f"the {kind} path has no {up} gate, so a {gate} attestation names the {alt} it grounded on — add " \
               f"--upstream owner/name#ISSUE (the triaged intake issue: the grounding's intake_source)"
    f = pr_facts.to_facts(pr)
    if policy.independent(pol, f, signer):
        lost = policy.unattributed_problem(pol, f)
        return f"{lost}: {policy.UNATTRIBUTED_FIX}, then re-run" if lost else None
    if pol.get("gate_self_sign"):
        opts["self-signed"] = True   # allowed by the programme, and said on the attestation
        return None
    return f"{signer} is among pull request #{n}'s authors; the signer must not be an author " \
           f"(independence) — another member of the {pm.gate_decider(gate, kind)} team signs"


UP_GATE = re.compile(r"([\w.-]+/[\w.-]+)#(\d+)@([0-9a-f]{40})")  # upstream-heads.item: a gate's merged PR and head
UP_INTAKE = re.compile(r"([\w.-]+/[\w.-]+)#(\d+)")  # upstream-heads.intake: the triaged intake issue


def main(argv: list[str]) -> int:
    args = argv[1:]
    opts: dict = {"--upstream": []}
    while any(f in args for f in FLAGS):
        f = next(f for f in FLAGS if f in args)
        i = args.index(f)
        if i + 1 >= len(args):
            print(__doc__)
            return 2
        if f == "--upstream":
            opts[f].append(args[i + 1])
        else:
            opts[f] = args[i + 1]
        args = args[:i] + args[i + 2:]
    need = ("--pr", "--facts-ref", "--signer", "--actor-type")
    if len(args) != 2 or any(f not in opts for f in need) or opts["--actor-type"] not in ("human", "agent") \
            or (opts["--actor-type"] == "agent" and not (opts.get("--model") and opts.get("--on-behalf-of"))):
        print(__doc__)
        return 2
    gate, iid = args
    if gate not in pm.gates():
        print(f"FAIL  {gate!r} is not a contract gate ({', '.join(pm.gates())})")
        return 1
    repo = Path(opts.get("--repo", ".")).resolve()
    facts_kind = pm.kind_at(repo, opts["--facts-ref"], iid)
    kind, bad = pm.resolve_kind(repo, iid, opts.get("--kind"), {f"facts-head {opts['--facts-ref'][:7]}": facts_kind})
    if bad:
        print(f"FAIL  {bad[0]}\n\nNext: prayog attest {gate} {iid} … --kind <kind>")
        return 1
    if gate not in pm.kind_path(kind):
        print(f"FAIL  the {kind} path has no {gate} gate")
        return 1
    head = git_repo.git(repo, "rev-parse", "HEAD")
    why = refusal(gate, iid, opts, repo, kind, head)
    if why:
        print(f"FAIL  {why}")
        return 1
    ups = []
    for u in opts["--upstream"]:
        m = UP_GATE.fullmatch(u) or UP_INTAKE.fullmatch(u)
        if not m:
            print(f"FAIL  --upstream {u!r} is not owner/name#PR@SHA (an upstream gate) or owner/name#ISSUE "
                  f"(the intake issue)")
            return 1
        ups.append(m.groups())
    facts = git_repo.git(repo, "rev-parse", opts["--facts-ref"])
    src, tmp = (repo, None) if facts == head else pm.tree_at(repo, facts)
    try:
        paths = pm.signed_paths(gate, iid, src)
        algo = pm.contract()["attestation_digest"]["algorithm"]
        digests = {p: git_repo.path_digest(src, None, p, algo) for p in paths}
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    if pm.gates()[gate].get("signs") and not paths:
        print(f"FAIL  no artifact the {gate} gate signs ({', '.join(pm.gates()[gate]['signs'])}) exists for {iid} "
              f"in {repo.name} at {facts[:7]}")
        return 1
    slug = "/".join(git_repo.slug(repo) or ("", ""))
    skill = pm.contract()["nodes"][gate].get("skill") or "sign-gate"
    ver = re.search(r"^\| skill-version \| (\S+) \|$",
                    (pm.ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8"), re.M)
    stamp = {"contract-version": '"3"', "skill": skill, "skill-version": ver.group(1) if ver else "",
             "kind": kind, "repo": slug, "role": pm.gate_decider(gate, kind), "lane": pm.lane_of(skill) or "",
             "act": "sign", "actor": opts["--signer"], "actor-type": opts["--actor-type"],
             **({"on-behalf-of": opts["--on-behalf-of"]} if opts["--actor-type"] == "agent" else {}),
             "model": opts.get("--model") or "n/a"}
    out = ["```yaml", "attestation:", f"  item: {iid}", f"  kind: {kind}", f"  gate: {gate}", f"  repo: {slug}",
           f"  pull-request: {int(opts['--pr'])}", f"  head: {head}", f"  facts-head: {facts}",
           *(["  self-signed: true"] if opts.get("self-signed") else []),
           f"  digest-algorithm: {pm.contract()['attestation_digest']['algorithm']}",
           "  artifact-paths:" + ("" if paths else " []")] + [f"    - {p}" for p in paths]
    out += ["  digests:" + ("" if paths else " {}")] + [f"    {p}: {digests[p]}" for p in paths]
    out += ["  upstream-heads:" + ("" if ups else " []")]
    out += [f"    - repo: {u[0]}\n      pull-request: {u[1]}\n      head: {u[2]}" if len(u) == 3 else
            f"    - repo: {u[0]}\n      issue: {u[1]}" for u in ups]
    fields = [*pm.contract()["stamp_fields"], *[f for f in pm.contract().get("stamp_agent_fields") or []
                                                if f in stamp and f not in pm.contract()["stamp_fields"]]]
    out += ["  stamp:"] + [f"    {k}: {stamp[k]}" for k in fields if k in stamp] + ["```"]
    print("\n".join(out))
    if opts.get("unchecked"):
        print("\n" + pm.unchecked_line(f"{opts['unchecked']} — policy-gate reads the team when you post it"))
    return 0
