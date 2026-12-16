#!/usr/bin/env python3
"""Print a gate attestation for the decider to paste into the Approve review.

Usage: attest.py <gate> <id> --pr NUMBER --facts-ref SHA --signer LOGIN
                 --actor-type human|agent [--model MODEL] [--on-behalf-of LOGIN] [--kind KIND]
                 [--repo DIR] [--upstream owner/name#PR@SHA | owner/name#ISSUE ...]

--kind is needed only when the kind is ambiguous: by default it is the `kind:`
stamp on the item's artifacts, and after the drop the stamp at --facts-ref,
the checked-out branch ({kind}/{id}-integrate) or the dropped artifacts
(prayog_manifest.resolve_kind).

Nobody writes digests by hand (sign-gate). Run it in the repo the gate's pull
request lives in, on the head you approve, after the drop is committed
(sign-gate § Drop, then sign). Everything comes from the gate's contract
declaration (references/gate-script.md). No gate name is written here:

  head            the current commit (the one that merges)
  facts-head      the commit the gate's facts were read at (before the drop)
  digest-algorithm  the contract's digest algorithm (records.attestation.digest)
  artifact-paths  what the gate `signs`, resolved as check.py resolves it, read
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

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

FLAGS = ("--pr", "--facts-ref", "--repo", "--upstream", "--signer", "--actor-type", "--model", "--kind",
         "--on-behalf-of")


def _hash(data: bytes) -> str:
    return hashlib.new(pm.contract()["attestation_digest"]["algorithm"], data).hexdigest()


def file_digest(p: Path) -> str:
    return _hash(p.read_bytes())


def digest(repo: Path, rel: str) -> str:
    """The contract's digest (attestation_digest): a file's hash, or a folder's sorted
    `{path} {file-digest}` lines."""
    p = repo / rel
    if p.is_file():
        return file_digest(p)
    lines = sorted(f"{f.relative_to(repo).as_posix()} {file_digest(f)}" for f in p.rglob("*") if f.is_file())
    return _hash(("\n".join(lines) + "\n").encode("utf-8"))


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()


PR_Q = ("query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){"
        "headRefOid isDraft author{login} commits(first:100){nodes{commit{oid parents{totalCount} "
        "authors(first:20){nodes{user{login}}} committer{name email user{login}} signature{isValid wasSignedByGitHub}}}}}}}")


def slug(repo: Path) -> tuple[str, str] | None:
    """(owner, name) of the repo's GitHub origin, or None."""
    r = subprocess.run(["git", "-C", str(repo), "config", "--get", "remote.origin.url"], capture_output=True, text=True)
    m = re.search(r"github\.com[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?$", r.stdout.strip())
    return m.groups() if m else None


def commit_of(c: dict) -> dict:
    """A GraphQL commit node → {oid, parents, authors: [{login}] (the git author first, then Co-Authored-By
    trailers, as GitHub lists them), committer: {login, name, email}, github_signed}. A merge GitHub makes on
    the web has no committer user (login ''): its committer is the git identity `GitHub <noreply@github.com>`,
    and GitHub signs it (github_signed: the signature is valid and was signed by GitHub)."""
    login = lambda o: {"login": ((o or {}).get("user") or {}).get("login") or ""}  # noqa: E731
    cm, sig = c.get("committer") or {}, c.get("signature") or {}
    return {"oid": c.get("oid"), "parents": (c.get("parents") or {}).get("totalCount", 0),
            "authors": [login(a) for a in (c.get("authors") or {}).get("nodes") or []],
            "committer": login(cm) | {"name": cm.get("name") or "", "email": cm.get("email") or ""},
            "github_signed": bool(sig.get("isValid") and sig.get("wasSignedByGitHub"))}


def read_pr(repo: Path, number: str) -> dict | None:
    """The pull request's head, draft state, opener and commits (author and committer), or None when it
    cannot be read."""
    s = slug(repo)
    if not s or not str(number).isdigit():
        return None
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={PR_Q}", "-f", f"o={s[0]}", "-f", f"r={s[1]}",
                        f"-Fn={number}"], cwd=repo, capture_output=True, text=True)
    try:
        d = ((json.loads(r.stdout).get("data") or {}).get("repository") or {}).get("pullRequest") \
            if r.returncode == 0 else None
    except (json.JSONDecodeError, AttributeError):
        return None
    if not isinstance(d, dict) or not d.get("headRefOid"):
        return None
    return {"headRefOid": d["headRefOid"], "isDraft": bool(d.get("isDraft")),
            "author": {"login": (d.get("author") or {}).get("login") or ""},
            "commits": [commit_of(n.get("commit") or {}) for n in (d.get("commits") or {}).get("nodes") or []]}


def exempt_merge(c: dict) -> bool:
    """A merge commit (two or more parents) that GitHub itself committed: its committer's login (REST:
    `web-flow`) or git email (GraphQL, where a GitHub merge has no committer user: `noreply@github.com`) is one
    of the contract's `independence.merge_exempt_committers`, and (`merge_exempt_requires: github-signature`)
    GitHub signed it — anyone can write that email into a local commit, nobody but GitHub can sign it so.
    That covers the "Merge pull request" and "Update branch" buttons. A commit read without its parents or
    its signature (gh's shape) is never exempt, so the rule fails closed."""
    ind = pm.contract()["independence"]
    exempt = {x.lower() for x in ind.get("merge_exempt_committers") or []}
    cm = c.get("committer") or {}
    signed = c.get("github_signed") is True or ind.get("merge_exempt_requires") != "github-signature"
    return int(c.get("parents") or 0) >= 2 and signed and bool({(cm.get("login") or "").lower(),
                                                                (cm.get("email") or "").lower()} & exempt)


def authors(pr: dict) -> set[str]:
    """The change's authors (independence.authors): the pull request's opener and every commit's git author
    (the first of GitHub's `authors`) and committer, merge commits included (`merge_commits: count`: a merge
    can carry a conflict resolution); the one exception is a merge GitHub committed (exempt_merge).
    Co-Authored-By co-authors (the rest of `authors`) never count."""
    logins = {(pr.get("author") or {}).get("login", "")}
    for c in pr.get("commits") or []:
        if exempt_merge(c):
            continue
        logins.add(((c.get("authors") or [{}])[0] or {}).get("login", ""))
        logins.add((c.get("committer") or {}).get("login", ""))
    return {x.lower() for x in logins if x}


def unattributed(pr: dict) -> list[str]:
    """Commits independence cannot attribute (fail closed): a non-exempt commit whose git author — who
    wrote it — has no GitHub login. Its author could be anyone, the signer included, so the check refuses
    instead of skipping it."""
    return [str(c.get("oid") or "?")[:12] for c in pr.get("commits") or []
            if not exempt_merge(c) and not ((c.get("authors") or [{}])[0] or {}).get("login")]


UNATTRIBUTED = ("commit(s) {shas} have no GitHub author — independence cannot tell who wrote them; set git "
                "user.email to an address linked to the committing account, rewrite or re-make the commits, push, "
                "then re-run")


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


def signer_refusal(gate: str, kind: str, opts: dict, repo: Path) -> str | None:
    """Why policy-gate would not accept this signer's attestation, from the repo's policy.json (the same
    rules as records.attestation.accept): the signer is a decider or attester of the gate, --actor-type
    matches the governance agents list, and an agent signs only where autonomy.sign.<gate>.<kind> is agent.
    The refusal names who may sign."""
    import receipt  # receipt imports this module; read the shared policy rules lazily
    path = pm.contract()["policy_json"]["path"]
    try:
        pol = receipt.policy(repo)
    except receipt.teams.TeamsUnreadable as e:
        return f"the {gate} signers cannot be read: {e}"
    if pol is None:
        return f"no {path} in {repo.name} to read the {gate} signers from — apply the programme setup to the " \
               f"repo (it writes the file), then re-run"
    who, kind_of = opts["--signer"].lower(), opts["--actor-type"]
    rule, mode = receipt.gate_rule(pol, gate, kind), receipt.autonomy(pol, "sign", kind, gate)
    agents = {a.lower() for a in pol.get("agents") or []}
    people = sorted(d for d in rule["deciders"] if d.lower() not in agents)
    bots = sorted({a for a in [*rule["deciders"], *rule["attesters"]] if a.lower() in agents}) if mode == "agent" else []
    team = rule["decider_team"] or pm.gate_decider(gate, kind)
    may = (", ".join(people) or f"nobody (the {team} team has no members — add one in the forge)") + \
        (f"; agents: {', '.join(bots)}" if bots else "")
    if kind_of == "agent" and mode != "agent":
        return f"the {gate} gate needs a human signer for kind {kind} (autonomy.sign.{gate}.{kind}: {mode}) — " \
               f"a person of the {team} team signs: {may}"
    if kind_of == "agent" and who not in agents:
        return f"{opts['--signer']} is not a governance agent ({path} agents) — sign as --actor-type human, or list " \
               f"the identity in governance agents and re-apply the setup; who may sign: {may}"
    if kind_of == "human" and who in agents:
        return f"{opts['--signer']} is a governance agent — sign with --actor-type agent --model <id>, or a person " \
               f"signs; who may sign: {may}"
    if who not in {x.lower() for x in [*rule["deciders"], *rule["attesters"]]}:
        return f"{opts['--signer']} is not a signer of the {gate} gate ({path} gates.{gate} deciders and " \
               f"attesters) — who may sign: {may}"
    return None


def refusal(gate: str, iid: str, opts: dict, repo: Path, kind: str, head: str) -> str | None:
    c = pm.contract()
    if pm.gate_decider(gate, kind) in ("", "none"):
        return f"the {gate} gate has no decider ({pm.gates()[gate].get('enforced_by', 'its policy check')} guards it); " \
               f"there is nothing to attest"
    why = signer_refusal(gate, kind, opts, repo)
    if why:
        return why
    dirty = uncommitted(gate, iid, kind, repo)
    if dirty:
        more = f" (+{len(dirty) - 5} more)" if len(dirty) > 5 else ""
        return f"uncommitted changes ({', '.join(dirty[:5])}{more}) — commit the drop and push it, then attest " \
               f"the pushed head"
    who = opts["--signer"].lower()
    for art in pm.gates()[gate].get("signs") or []:  # independence reads the stamps too
        for rel in pm.artifact_files(art, iid, repo):
            p = repo / rel
            if p.suffix == ".md" and p.is_file() and who in pm.stamp_people(pm.frontmatter(p.read_text(encoding="utf-8"))):
                return f"{opts['--signer']} is named in {rel}'s stamp (actor or on-behalf-of): an agent's work for " \
                       f"a person is that person's work, and they never sign it (independence) — another member " \
                       f"of the {pm.gate_decider(gate, kind)} team signs"
    undropped = pm.gate_drops(gate, iid, kind, repo)[0]  # the tree is HEAD now: what policy-gate reads
    if undropped:
        return f"papers not dropped: {', '.join(undropped)} — commit the drop (the PR's opener or agent), then sign"
    n = opts["--pr"]
    # the forge lags right after a push: re-read briefly until the head shows (pm.retry)
    pr = pm.retry(lambda: read_pr(repo, n), lambda p: p is not None and p["headRefOid"] == head)
    if pr is None:
        return f"cannot read pull request #{n}'s head — check gh auth and the network, then re-run (nothing is attested)"
    if pr.get("isDraft"):
        return f"pull request #{n} is a draft — mark it ready for review first"
    if pr["headRefOid"] != head:
        return f"HEAD {head[:7]} is not pull request #{n}'s head {pr['headRefOid'][:7]} — push the drop (git push), " \
               f"then re-run"
    import receipt
    self_sign = bool((receipt.policy_file(repo) or {}).get("gate_self_sign"))  # governance gate_self_sign
    if self_sign and opts["--signer"].lower() in authors(pr):
        opts["self-signed"] = True   # allowed by the programme, and said on the attestation
    elif c["independence"].get("reviewer") == "not-an-author" and unattributed(pr) \
            and opts["--signer"].lower() not in authors(pr):
        return UNATTRIBUTED.format(shas=", ".join(unattributed(pr)))
    if c["independence"].get("reviewer") == "not-an-author" and opts["--signer"].lower() in authors(pr) \
            and not opts.get("self-signed"):
        return f"{opts['--signer']} is among pull request #{n}'s authors; the signer must not be an author " \
               f"(independence) — another member of the {pm.gate_decider(gate, kind)} team signs"
    up, ups = pm.gates()[gate].get("upstream"), opts.get("--upstream") or []
    if up and up in pm.kind_path(kind) and not any(UP_GATE.fullmatch(u) for u in ups):
        return f"a {gate} attestation names the signed {up} gate — add --upstream owner/name#PR@SHA " \
               f"(the merged {up} pull request and its attested head)"
    alt = pm.gates()[gate].get("upstream_else")
    if up and up not in pm.kind_path(kind) and alt and not any(UP_INTAKE.fullmatch(u) for u in ups):
        return f"the {kind} path has no {up} gate, so a {gate} attestation names the {alt} it grounded on — add " \
               f"--upstream owner/name#ISSUE (the triaged intake issue: the grounding's intake_source)"
    return None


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
        print(f"FAIL  {bad[0]}\n\nNext: attest.py {gate} {iid} … --kind <kind>")
        return 1
    if gate not in pm.kind_path(kind):
        print(f"FAIL  the {kind} path has no {gate} gate")
        return 1
    head = git(repo, "rev-parse", "HEAD")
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
    facts = git(repo, "rev-parse", opts["--facts-ref"])
    src, tmp = (repo, None) if facts == head else pm.tree_at(repo, facts)
    try:
        paths = pm.signed_paths(gate, iid, src)
        digests = {p: digest(src, p) for p in paths}
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    if pm.gates()[gate].get("signs") and not paths:
        print(f"FAIL  no artifact the {gate} gate signs ({', '.join(pm.gates()[gate]['signs'])}) exists for {iid} "
              f"in {repo.name} at {facts[:7]}")
        return 1
    slug = re.sub(r"\.git$", "", re.sub(r"^.*github\.com[:/]", "", git(repo, "config", "--get", "remote.origin.url")))
    skill = pm.contract()["nodes"][gate].get("skill") or "sign-gate"
    ver = re.search(r"^\| skill-version \| (\S+) \|$",
                    (pm.ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8"), re.M)
    stamp = {"contract-version": '"3"', "skill": skill, "skill-version": ver.group(1) if ver else "",
             "kind": kind, "repo": slug, "role": pm.gate_decider(gate, kind), "lane": pm.lane_of(skill) or "",
             "act": "sign", "actor": opts["--signer"], "actor-type": opts["--actor-type"],
             **({"on-behalf-of": opts["--on-behalf-of"]} if opts["--actor-type"] == "agent" else {}),
             "model": opts.get("--model") or "n/a"}
    out = ["attestation:", f"  item: {iid}", f"  kind: {kind}", f"  gate: {gate}", f"  repo: {slug}",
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
    out += ["  stamp:"] + [f"    {k}: {stamp[k]}" for k in fields if k in stamp]
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
