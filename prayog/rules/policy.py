"""The `prayog` check's rules: the one policy check a governed repo requires (contract bindings.github.check).

The setup copies this file and its forge adapter (prayog/ci/github.py) verbatim, from the repo's pinned
prayog-skills, under `.github/prayog/` with the package layout kept (contract `bindings.github.evaluator`; the lock
carries their text). The generated workflow runs the adapter on pull_request_target from the commit its own
definition was loaded from, and the adapter reads its configuration, `.github/prayog/policy.json`, from that same
checkout: it never checks out or runs pull-request code, and code and configuration never come from different
harness versions. policy.json carries `schema_version`; on any other version, or any error, the check still
posts a failure that names the fix (re-apply the setup and land its pull request).

One verdict, `prayog`, from five rules (each a list of what is wrong, each naming its fix):
  routing  the head is a branch kind the base role accepts, its item id matches its kind's format, a task or
           closeout branch merges into its own item's feature branch, and the head meets its containment rule
           (an integrate head contains the tip of feature/{id}: read through the compare API)
  labels   each label the head's branch kind requires (policy.json required_labels) is on the pull request and
           was last applied by someone who is not an author of it (authors); a bot counts as a person
  papers   no path the pull request's gate drops (policy.json gates.<gate>.drops) exists at the head
  harness  a harness path (.github/, .prayog/) changes only from a harness work branch (`harness/{id}`); a
           standing branch as the head (integration into release) carries changes checked where they came in
  hold     the pull request carries no hold label
Approvals are not the check's: every ruleset requires one on the head (native review settings).

The gate a pull request leads to is told from its branch alone: the route (from, into, lane) its branch kind
and base role name, on its kind's path (policy.json kind_gates). No title, comment or changed file decides it.

Every verdict is a pure function of policy.json and the facts (unit-tested offline in tests/test_policy.py) and
names no forge API; prayog/ci/github.py, beside it, gathers the facts and posts the verdict. Standard library
only: the runner needs nothing installed.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any

POLICY_JSON = ".github/prayog/policy.json"
# The policy.json shape this evaluator reads. The setup renders it into policy.json;
# bump it with any change to the shape the evaluator relies on.
SCHEMA_VERSION = 3
CHECK = "prayog"
HARNESS_FIX = "re-apply the programme setup on this repo and land its pull request"
NA = "n/a"
BOOTSTRAP = "policy files not yet on the base branch: bootstrap PR"
STATUS_MAX = 140  # GitHub caps a commit status description at 140 characters


# ── branches ─────────────────────────────────────────────────────────────────


def _pattern_regex(pattern: str, cfg: dict[str, Any]) -> re.Pattern[str]:
    """A branch pattern (`{kind}/{id}-{task}`) as a regex with named groups."""
    item = cfg["item_id"].strip("^$")
    task = re.escape(cfg["task_id"]).replace(r"\{wave\}", r"(?P<twave>\d+)").replace(r"\{nn\}", r"\d+")
    out = re.escape(pattern)
    out = out.replace(r"\{kind\}", "(?P<kind>" + "|".join(re.escape(k) for k in cfg["kinds"]) + ")")
    out = out.replace(r"\{id\}", f"(?P<id>{item})")
    out = out.replace(r"\{task\}", f"(?P<task>{task})")
    out = out.replace(r"\{wave\}", r"(?P<wave>\d+)")
    lanes = cfg["branches"].get("lanes") or []  # the lanes with paper pull requests of their own
    out = out.replace(r"\{lane\}", "(?P<lane>" + ("|".join(re.escape(x) for x in lanes) or "(?!)") + ")")
    out = out.replace(r"\{contract\}", "(?P<contract>" + cfg["branches"].get("contract_id", r"(?!)") + ")")
    return re.compile(f"^{out}$")


def classify(ref: str, cfg: dict[str, Any]) -> dict[str, str] | None:
    """What a branch is: {type: <a branch role or kind>, kind?, id?, task?, wave?, lane?}.

    The standing roles (integration, release) match by name; every other branch kind by its pattern, in
    policy.json branches.match_order (the most specific pattern first: `{kind}/{id}` would swallow a task,
    closeout, integrate or closure branch)."""
    b = cfg["branches"]
    for role in b["accepts"]:
        if "{" not in b[role] and ref == b[role]:
            return {"type": role}
    for kind in b["match_order"]:
        m = _pattern_regex(b[kind], cfg).match(ref)
        if m:
            got = {k: v for k, v in m.groupdict().items() if v is not None}
            if "twave" in got:
                got["wave"] = got.pop("twave")
            return {"type": kind, **got}
    return None


def base_role(ref: str, cfg: dict[str, Any]) -> str | None:
    """The branch role of a pull request's base (integration, release, feature: branches.accepts), else None."""
    got = classify(ref, cfg)
    if not got:
        return None
    return got["type"] if got["type"] in cfg["branches"]["accepts"] else None


def fill(pattern: str, head: dict[str, str]) -> str:
    """A branch pattern with the head's fields filled in (`feature/{id}` → `feature/INIT-SHOP-012`)."""
    for key, value in head.items():
        pattern = pattern.replace("{" + key + "}", value)
    return pattern


def containment(cfg: dict[str, Any], head: dict[str, str], role: str) -> list[dict[str, str]]:
    """The containment rules (policy.json gates.<gate>.contains) a head branch into `role` must meet: for each,
    {gate, branch (the branch whose tip the head must contain, filled in), refuses (the lock's text)}."""
    out = []
    for gate, rule in (cfg.get("gates") or {}).items():
        contains = rule.get("contains") or {}
        if not contains or contains.get("applies_to") != head.get("type") or rule.get("into") != role:
            continue
        out.append({"gate": gate, "branch": fill(cfg["branches"][contains["branch"]], head),
                    "refuses": str(contains.get("refuses") or "")})
    return out


def accepted_heads(cfg: dict[str, Any], role: str) -> str:
    """The head branches a base role accepts, as the refusals name them (`{kind}/{id}, {kind}/{id}-integrate`)."""
    b = cfg["branches"]
    return ", ".join(b.get(a, a) for a in b["accepts"].get(role, []))


def branch_name_verdict(head: str, base: str, cfg: dict[str, Any]) -> tuple[bool, str]:
    """The head is well formed as a branch kind the base role accepts, and the item id it carries matches its
    kind's id format (policy.json item_ids; the kind comes from the branch prefix)."""
    role = base_role(base, cfg)
    if role is None:
        return True, f"{NA}: {base} is not a governed branch"
    got = classify(head, cfg)
    if not got or got["type"] not in cfg["branches"]["accepts"].get(role, []):
        return False, (f"{head} is not a branch {base} accepts ({accepted_heads(cfg, role)}) — "
                       f"rename the branch (git branch -m <new>) and open the pull request again")
    if got.get("kind") and got.get("id") and not item_id_matches(cfg, got["kind"], got["id"]):
        fmt = item_id_format(cfg, got["kind"])
        renamed = fill(cfg["branches"][got["type"]], {**got, "id": example_item_id(cfg, got["kind"], symbolic=True)})
        return False, (f"rename the branch: git branch -m {renamed}, then open the pull request again — "
                       f"{got['id']} is not a {got['kind']} id: the format is {fmt}")  # the fix first: 140 chars
    return True, f"{head} is a {got['type']} branch"


# ── item ids ─────────────────────────────────────────────────────────────────
# policy.json item_ids: the effective id format per kind ('*' for a kind with none of its own), with the
# placeholders the contract lists (item_id.placeholders): {prog} the programme code, {repo} the code of the
# repo that holds the intake issue (any programme repo), {issue} the intake issue number, a run of n ({nnn})
# the next free number zero-padded to that many digits (3 or more n), {KIND} the kind upper-cased.

ITEM_ID_PLACEHOLDERS = ("prog", "repo", "issue", "KIND")
_PLACEHOLDER_RE = re.compile(r"\{([^{}]*)\}")


def known_placeholder(name: str) -> bool:
    """A placeholder this evaluator can check: one of ITEM_ID_PLACEHOLDERS or a run of 3 or more n."""
    return name in ITEM_ID_PLACEHOLDERS or re.fullmatch(r"n{3,}", name) is not None


def placeholders(fmt: str) -> list[str]:
    return _PLACEHOLDER_RE.findall(fmt)


def item_id_format(cfg: dict[str, Any], kind: str) -> str:
    """The kind's id format (its own, else '*'), or "" when policy.json carries no formats."""
    formats = cfg.get("item_ids") or {}
    return str(formats.get(kind) or formats.get("*") or "")


def _placeholder_regex(name: str, kind: str, cfg: dict[str, Any]) -> str:
    if name == "prog":
        return re.escape(str(cfg.get("programme_code") or "")) or "(?!)"
    if name == "repo":
        codes = sorted(set((cfg.get("repo_codes") or {}).values()))
        return "(?:" + "|".join(re.escape(c) for c in codes) + ")" if codes else "(?!)"
    if name == "issue":
        return r"[1-9]\d*"
    if name == "KIND":
        return re.escape(kind.upper())
    width = len(name)  # a run of n: zero-padded to its width, longer once the numbers outgrow it
    return rf"(?:\d{{{width}}}|[1-9]\d{{{width},}})"


def _revision_regex(cfg: dict[str, Any]) -> str:
    """The optional revision any item id may end with (policy.json item_id_revision, `-{rrr}`), as a regex."""
    parts = _PLACEHOLDER_RE.split(str(cfg.get("item_id_revision") or ""))
    if len(parts) < 3:
        return ""
    return "(?:" + "".join(re.escape(p) if i % 2 == 0 else rf"\d{{{len(p)}}}" for i, p in enumerate(parts)) + ")?"


def item_id_regex(fmt: str, kind: str, cfg: dict[str, Any]) -> re.Pattern[str]:
    parts = _PLACEHOLDER_RE.split(fmt)  # literal, name, literal, name, …
    return re.compile("^" + "".join(re.escape(p) if i % 2 == 0 else _placeholder_regex(p, kind, cfg)
                                    for i, p in enumerate(parts)) + _revision_regex(cfg) + "$")


def render_item_id(fmt: str, kind: str, *, prog: str, repo: str, issue: int | str = 1, number: int | str = 1) -> str:
    """An id from a format: the codes, the issue number and the number (zero-padded) filled in. A str number
    (`<nnn>`) is written as given."""
    def value(m: re.Match[str]) -> str:
        name = m.group(1)
        given = {"prog": prog, "repo": repo, "issue": str(issue), "KIND": kind.upper()}
        if name in given:
            return given[name]
        return number if isinstance(number, str) else str(number).zfill(len(name))
    return _PLACEHOLDER_RE.sub(value, fmt)


def example_item_id(cfg: dict[str, Any], kind: str, symbolic: bool = False) -> str:
    """An example id of the kind for this repo (its own code for {repo}). symbolic: the numbers stay
    placeholders (`HARNESS-SHOP-<nnn>`, `BUG-API-<issue>`), so a suggested rename never names an id another
    change already took (number 1 is the programme's first id)."""
    codes = cfg.get("repo_codes") or {}
    repo = str(codes.get(cfg.get("repo")) or next(iter(codes.values()), "") or "<repo code>")
    fmt = item_id_format(cfg, kind)
    if symbolic:
        runs = [p for p in placeholders(fmt) if re.fullmatch(r"n{3,}", p)]
        return render_item_id(fmt, kind, prog=str(cfg.get("programme_code") or "<programme code>"), repo=repo,
                              issue="<issue>", number=f"<{runs[0] if runs else 'nnn'}>")
    return render_item_id(fmt, kind, prog=str(cfg.get("programme_code") or "<programme code>"), repo=repo)


def item_id_matches(cfg: dict[str, Any], kind: str, item: str) -> bool:
    """The item id matches its kind's format; True when policy.json carries no formats (the outer rule only)."""
    fmt = item_id_format(cfg, kind)
    return not fmt or item_id_regex(fmt, kind, cfg).match(item) is not None


def merge_source_verdict(head: str, base: str, cfg: dict[str, Any],
                         tips: dict[str, tuple[str, bool]] | None = None) -> tuple[bool, str]:
    """The head's branch kind is in the base's accepts; a task or closeout branch merges into its own item's
    feature branch; and the head meets every containment rule for it (an integrate branch contains the tip of
    feature/{id}).

    tips: branch → (its tip sha, whether the head contains it), read through the compare API; a branch
    missing from it does not exist, and a rule on a branch that is gone passes (nothing left to contain)."""
    role = base_role(base, cfg)
    if role is None:
        return True, f"{NA}: {base} is not a governed branch"
    got = classify(head, cfg)
    if not got or got["type"] not in cfg["branches"]["accepts"].get(role, []):
        return False, (f"{head} cannot merge into {base} — open the pull request from a branch {base} accepts: "
                       f"{accepted_heads(cfg, role)}")
    if "{" in cfg["branches"][role]:
        want = classify(base, cfg) or {}
        if got.get("id") != want.get("id"):
            return False, (f"{head} belongs to {got.get('id')}, not {want.get('id')} — open it into "
                           f"{fill(cfg['branches'][role], got)}")
    held = []
    for rule in containment(cfg, got, role):
        tip = (tips or {}).get(rule["branch"])
        if tip is None:  # gone (deleted after the integrate merge): nothing to contain
            held.append(f"{rule['branch']} is gone: nothing to contain")
        elif not tip[1]:
            text = rule["refuses"] or f"{head} does not contain the tip of {rule['branch']} ({{sha}}) — merge it"
            return False, fill(text, {**got, "head": head, "sha": short(tip[0])})
        else:
            held.append(f"contains the tip of {rule['branch']}")
    contained = "; ".join(held)
    return True, f"{head} → {base}" + (f" ({contained})" if contained else "")


# ── facts ────────────────────────────────────────────────────────────────────


@dataclass
class Facts:
    """Everything the verdict reads, gathered from the forge for one pull request."""
    number: int
    head_sha: str
    head_ref: str
    base_ref: str
    opener: str
    labels: list[str] = field(default_factory=list)
    commits: list[dict[str, Any]] = field(default_factory=list)   # {sha, author, committer, committer_email,
    #                                                               github_signed, parents}
    files: list[dict[str, str]] = field(default_factory=list)     # {filename, status}
    label_events: list[dict[str, str]] = field(default_factory=list)  # {event, label, actor} in order
    tips: dict[str, tuple[str, bool]] | None = None   # containment: branch → (tip, contained); None: not read
    present: set[str] | None = None                   # the gate's drop paths that exist at the head; None: not read


def authors(cfg: dict[str, Any], f: Facts) -> set[str]:
    """The change's authors (policy.json from the contract's independence block): the opener and every commit's
    author and committer, by their GitHub login. A merge commit counts too (merge_commits: count): its author may
    have resolved a conflict in it, and that is code. The exception is a merge GitHub made (github_merge), which
    carries no hand-written change; an exempt committer is never itself an author. Co-Authored-By trailers never
    count: a co-author named in a commit message is not an identity that acted on the forge."""
    exempt = {str(e).lower() for e in cfg.get("merge_exempt_committers") or []}
    count_merges = cfg.get("merge_commits", "count") == "count"
    out = {f.opener} - {""}
    for c in f.commits:
        if len(c.get("parents") or []) >= 2 and (not count_merges or github_merge(cfg, c)):
            continue
        out |= {c[k] for k in ("author", "committer") if c.get(k) and c[k].lower() not in exempt}
    return out


def github_merge(cfg: dict[str, Any], c: dict[str, Any]) -> bool:
    """A merge commit GitHub made (its merge and "Update branch" buttons): two or more parents, a committer in
    merge_exempt_committers (lower-cased), by GitHub login (web-flow, as REST reports it) or by git committer
    email (GitHub's noreply identity), ignoring case; and, with merge_exempt_requires github-signature (the
    default, so an older policy.json fails closed), a signature GitHub verified. A local merge that only names
    noreply@github.com as its committer, unsigned or unverified, is authorship; a commit read without its
    parents never is a merge."""
    exempt = {str(e).lower() for e in cfg.get("merge_exempt_committers") or []}
    signed = str(cfg.get("merge_exempt_requires") or "github-signature") == "github-signature"
    named = bool((c.get("committer") and c["committer"].lower() in exempt)
                 or (c.get("committer_email") and c["committer_email"].lower() in exempt))
    return len(c.get("parents") or []) >= 2 and named and (not signed or bool(c.get("github_signed")))


def commit_facts(c: dict[str, Any]) -> dict[str, Any]:
    """A pull-request commit as Facts reads it: the author's and committer's GitHub logins (the API's
    `author` / `committer` users, never the message's Co-Authored-By trailers), the git committer email, whether
    GitHub verified its signature (verification.verified with reason valid) and its parents."""
    commit = c.get("commit") or {}
    verification = commit.get("verification") or {}
    return {"sha": c.get("sha"), "author": (c.get("author") or {}).get("login"),
            "committer": (c.get("committer") or {}).get("login"),
            "committer_email": (commit.get("committer") or {}).get("email"),
            "github_signed": verification.get("verified") is True and verification.get("reason") == "valid",
            "parents": c.get("parents") or []}


def unattributed(cfg: dict[str, Any], f: Facts) -> list[str]:
    """Commits whose git author has no GitHub login (fail closed), GitHub's own merges apart: who wrote them
    cannot be told, so a label's setter cannot be shown not to be an author."""
    return [short(str(c.get("sha") or "")) for c in f.commits if not github_merge(cfg, c) and not c.get("author")]


UNATTRIBUTED_FIX = ("no GitHub author — set git user.email to an address linked to the committing account, "
                    "re-make the commits and push")


def short(sha: str) -> str:
    return sha[:7]


# ── the gate a pull request leads to ─────────────────────────────────────────


def gates_for(cfg: dict[str, Any], head: dict[str, str], role: str) -> list[str]:
    """The gate(s) whose route (from, into, lane) the head branch kind and base role name, on the head kind's
    path (kind_gates) when the branch carries a kind. The contract keeps it to one (prove_contract)."""
    kind = head.get("kind", "")
    out = []
    for gate, rule in (cfg.get("gates") or {}).items():
        if rule.get("into") != role or rule.get("from") != head.get("type"):
            continue
        if rule.get("lane") and rule["lane"] != head.get("lane"):
            continue
        if kind and gate not in (cfg.get("kind_gates") or {}).get(kind, []):
            continue
        out.append(gate)
    return out


def drop_paths(cfg: dict[str, Any], gate: str, item: str) -> list[str]:
    """The paths of the papers a gate drops for an item (policy.json gates.<gate>.drops, from artifacts.drop-at)."""
    return [p.replace("{id}", item) for p in ((cfg.get("gates") or {}).get(gate) or {}).get("drops", [])
            if "{" not in p.replace("{id}", "")]


def wanted_drops(cfg: dict[str, Any], head_ref: str, base_ref: str) -> list[str]:
    """The drop paths the papers rule reads at the head: those of the gate the pull request leads to."""
    head = classify(head_ref, cfg) or {}
    role = base_role(base_ref, cfg)
    if not head.get("id") or role is None:
        return []
    return sorted({p for g in gates_for(cfg, head, role) for p in drop_paths(cfg, g, head["id"])})


# ── the rules ────────────────────────────────────────────────────────────────


def routing(cfg: dict[str, Any], f: Facts) -> list[str]:
    """`wrong-branch: …` (the branch kind, its item id, its item), or the containment rule's own refusal."""
    ok, why = branch_name_verdict(f.head_ref, f.base_ref, cfg)
    if ok:
        ok, why = merge_source_verdict(f.head_ref, f.base_ref, cfg, f.tips)
    if ok:
        return []
    return [why if re.match(r"^[a-z-]+: ", why) else f"wrong-branch: {why}"]


def setter(f: Facts, label: str) -> str:
    """Who last applied the label (its label events), '' when no event names one."""
    return next((e.get("actor") or "" for e in reversed(f.label_events)
                 if e.get("event") == "labeled" and e.get("label") == label), "")


def labels(cfg: dict[str, Any], f: Facts, head: dict[str, str]) -> list[str]:
    """Each label the head's branch kind requires is on the pull request, last applied by someone who is not an
    author of it. An unattributed commit fails closed: the setter could be its author."""
    wanted = (cfg.get("required_labels") or {}).get(head.get("type", ""), [])
    if not wanted:
        return []
    who = ", ".join(sorted(authors(cfg, f)))
    lost = unattributed(cfg, f)
    if lost:
        return [f"unattributed-commit: {', '.join(lost)}: {UNATTRIBUTED_FIX}"]
    out = []
    for label in wanted:
        by = setter(f, label)
        if label not in f.labels:
            out.append(f"missing-label: needs {label}, added by someone who is not an author of this pull request "
                       f"(authors: {who})")
        elif not by:
            out.append(f"unattributed-label: no label event names who added {label} — remove it and add it again")
        elif by in authors(cfg, f):
            out.append(f"label-by-author: {label} was added by {by}, an author of this pull request — someone who "
                       f"is not an author (authors: {who}) adds it again")
    return out


def papers(cfg: dict[str, Any], f: Facts) -> list[str]:
    """No path the gate drops exists at the head: a gate's papers leave in the pull request that passes it."""
    there = [p for p in wanted_drops(cfg, f.head_ref, f.base_ref) if f.present is not None and p in f.present]
    if not there:
        return []
    return [f"undropped-papers: {', '.join(there)} — commit the drop on {f.head_ref} (its opener or agent), then "
            f"approve the new head"]


def harness(cfg: dict[str, Any], f: Facts, head: dict[str, str]) -> list[str]:
    """A harness path changes only from a harness work branch. A standing branch as the head (integration into
    release) carries changes already checked where they came in."""
    if head.get("type") == "work" and head.get("kind") == cfg.get("harness_kind") \
            or head.get("type") in cfg["branches"]["accepts"]:
        return []
    paths = [str(p) for p in cfg.get("harness_paths") or []]
    hit = [x["filename"] for x in f.files
           if any(x["filename"] == p.rstrip("/") or x["filename"].startswith(p.rstrip("/") + "/") for p in paths)]
    if not hit:
        return []
    return [f"harness-path: changes {', '.join(hit[:3])}{' …' if len(hit) > 3 else ''}: {' and '.join(paths)} change "
            f"only from a {cfg.get('harness_kind')}/<id> branch — move the change to a harness pull request"]


def hold(cfg: dict[str, Any], f: Facts) -> list[str]:
    label = str(cfg.get("hold_label") or "")
    if not label or label not in f.labels:
        return []
    by = setter(f, label) or "someone"
    return [f"held: {by} added {label} — remove the {label} label to resume"]


# ── the verdict ──────────────────────────────────────────────────────────────


@dataclass
class Verdict:
    ok: bool
    why: str
    needs: list[str] = field(default_factory=list)  # what is wrong, each naming its fix
    context: str = CHECK

    @property
    def state(self) -> str:
        return "success" if self.ok else "failure"


def description(why: str) -> str:
    """A commit status description within GitHub's 140 characters: cut at a word boundary and marked with …
    (the run summary keeps the full text)."""
    if len(why) <= STATUS_MAX:
        return why
    cut = why[:STATUS_MAX - 1]
    space = cut.rfind(" ")
    return (cut[:space] if space > STATUS_MAX // 2 else cut).rstrip(" ,;:") + "…"


def evaluate(cfg: dict[str, Any], f: Facts) -> Verdict:
    """The `prayog` verdict on a pull request: n/a into a branch that is not governed; else every rule's
    problems, the hold first."""
    role = base_role(f.base_ref, cfg)
    if role is None:
        return Verdict(True, f"{NA}: {f.base_ref} is not a governed branch")
    head = classify(f.head_ref, cfg) or {"type": "unknown"}
    routed = routing(cfg, f)
    found = hold(cfg, f) + routed + harness(cfg, f, head)
    if not routed:
        gates = gates_for(cfg, head, role) if head.get("id") else []
        if len(gates) > 1:
            found.append(f"ambiguous-route: the routes of {' and '.join(gates)} both take {f.head_ref} into "
                         f"{f.base_ref} — {HARNESS_FIX}")
        found += papers(cfg, f) + labels(cfg, f, head)
    if found:
        return Verdict(False, "; ".join(found), found)
    wanted = (cfg.get("required_labels") or {}).get(head.get("type", ""), [])
    by = "; ".join(f"{lb} by {setter(f, lb)}" for lb in wanted)
    return Verdict(True, f"{f.head_ref} → {f.base_ref}" + (f"; {by}" if by else ""))


# ── configuration ────────────────────────────────────────────────────────────


class ConfigError(Exception):
    """policy.json is unreadable or of a schema this evaluator does not read; the message names the fix, and `fix`
    is the NEXT line."""

    def __init__(self, message: str, fix: str = HARNESS_FIX) -> None:
        super().__init__(message)
        self.fix = fix


def next_fix(exc: BaseException) -> str:
    return exc.fix if isinstance(exc, ConfigError) else HARNESS_FIX


def check_config(cfg: Any) -> dict[str, Any]:
    """The parsed policy.json when its schema_version is the one this evaluator reads, else ConfigError."""
    if not isinstance(cfg, dict):
        raise ConfigError(f"{POLICY_JSON} is not a JSON object — {HARNESS_FIX}")
    got = cfg.get("schema_version")
    if got != SCHEMA_VERSION:
        older = "an older" if got is None or (isinstance(got, int) and got < SCHEMA_VERSION) else "an unknown"
        raise ConfigError(f"{POLICY_JSON} has {older} schema ({got if got is not None else 'no schema_version'}; "
                          f"this evaluator reads {SCHEMA_VERSION}) — {HARNESS_FIX}")
    return cfg


def load_config(path: str) -> dict[str, Any] | None:
    """policy.json from the evaluator's own checkout, checked; None when it is not there (the bootstrap PR)."""
    if not os.path.isfile(path):
        return None
    try:
        with open(path, encoding="utf-8") as fh:
            cfg = json.load(fh)
    except (OSError, ValueError) as exc:
        raise ConfigError(f"{POLICY_JSON} is unreadable ({exc}) — {HARNESS_FIX}") from exc
    return check_config(cfg)


def failure_text(exc: BaseException) -> str:
    """A failure status for an evaluator that could not decide: the fix first, so the 140-character cut keeps it."""
    if isinstance(exc, ConfigError):
        return str(exc)
    return f"policy evaluator failed — {HARNESS_FIX} ({type(exc).__name__}: {exc})"
