#!/usr/bin/env python3
"""Every skill package meets the bar: sections, asking procedure, references, stamps, separation."""

from __future__ import annotations

import json
import sys
from pathlib import Path
import re

try:
    import yaml
except ImportError:
    print("FAIL  PyYAML is required for prove_skills.py")
    sys.exit(1)

from prove_contract import EXPECTED_SKILLS
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog import manifest as pm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FRONTMATTER_DELIM = "---"


def fail(msg: str, errors: list[str]) -> None:
    errors.append(msg)


def skill_dir(name: str) -> Path:
    return ROOT / "skills" / name


def skill_md(name: str) -> Path:
    return skill_dir(name) / "SKILL.md"


def load_frontmatter(text: str) -> dict:
    if not text.startswith(FRONTMATTER_DELIM):
        return {}
    parts = text.split(FRONTMATTER_DELIM, 2)
    if len(parts) < 3:
        return {}
    raw = yaml.safe_load(parts[1])
    return raw if isinstance(raw, dict) else {}


def has_ci(text: str, needle: str) -> bool:
    return needle.lower() in text.lower()


def require_all(name: str, text: str, needles: list[str], errors: list[str], *, label: str) -> None:
    for needle in needles:
        if not has_ci(text, needle):
            fail(f"{name}: missing {label} {needle!r}", errors)


def profile_skills(name: str) -> list[str]:
    path = ROOT / "profiles" / f"{name}.yaml"
    return re.findall(r"(?m)^  - ([a-z][a-z0-9-]{0,39})$", path.read_text(encoding="utf-8")) if path.is_file() else []


def prove_role_profiles(lock: dict, errors: list[str]) -> None:
    """Each repo role that is not an app (role_profiles) mounts exactly the skills whose node runs there (the node's
    profile), plus the shared ops lane: a design skill is never mounted on meta, a PM skill never on the design
    repo, an app skill on neither."""
    roles = lock["role_profiles"]
    nodes = {n: v for n, v in lock["nodes"].items() if v.get("type") == "skill"}
    for role, prof in roles.items():
        if not (ROOT / "profiles" / f"{prof}.yaml").is_file():
            fail(f"missing profiles/{prof}.yaml (role_profiles.{role})", errors)
            continue
        mounted = profile_skills(prof)
        for n, v in nodes.items():
            if v.get("profile") == prof and v.get("status") != "provisioned" and n not in mounted:
                fail(f"profiles/{prof}.yaml missing {n}, a skill that runs on the {role} repo", errors)
        for n in mounted:
            v = nodes.get(n)
            if v and v.get("profile") != prof and v.get("lane") != "ops":
                fail(f"profiles/{prof}.yaml mounts {n}, which runs on the "
                     f"{next((r for r, q in roles.items() if q == v.get('profile')), 'app')} repo", errors)


def prove_present_and_named(name: str, errors: list[str]) -> str | None:
    path = skill_md(name)
    rel = path.relative_to(ROOT).as_posix()
    if not path.is_file():
        fail(f"{name}: missing {rel}", errors)
        return None
    text = path.read_text(encoding="utf-8")
    meta = load_frontmatter(text)
    if meta.get("name") != name:
        fail(f"{name}: frontmatter name is {meta.get('name')!r}, want {name}", errors)
    return text


def prove_skill_dir(name: str, errors: list[str]) -> None:
    if not skill_dir(name).is_dir():
        fail(f"{name}: missing skills/{name}/", errors)


def prove_triage_item(text: str, errors: list[str]) -> None:
    require_all(
        "triage-item",
        text,
        [
            "initiative",
            "enhancement",
            "bug",
            "incident-fix",
            "chore",
            "rollout",
            "data-migration",
            "deprecation",
        ],
        errors,
        label="kind",
    )
    require_all(
        "triage-item",
        text,
        ["security", "performance", "infrastructure", "docs"],
        errors,
        label="attribute",
    )
    if re.search(r"\bspike\b", text):
        fail("triage-item: names the spike kind, which is gone", errors)
    if not all(n in text for n in ("**issue link**", "**intake text**", "converge on the same intake")):
        fail("triage-item: accepts an **issue link** or **intake text**, and both converge on the same intake",
             errors)
    if not all(n in text for n in ("prayog ids propose", "prayog ids check", "recommended", "within the format")):
        fail("triage-item: proposes the id from the kind's format (prayog ids propose) as the recommended option, "
             "allows an override within the format and checks it (prayog ids check)", errors)


def prove_review_spec(text: str, errors: list[str]) -> None:
    if "handoff.forge" not in text or "body-from" not in text:
        fail("review-spec: missing v3 spec-pr forge baton", errors)
    require_all(
        "review-spec",
        text,
        ["## Sequence", "### Read scope", "Fresh context", "references/spec-checks.md", "prayog check review-spec",
         "docs/spec/{id}/review.md", "verbatim", "unquoted-verdict", "wrong-next-step",
         "comment-from", "borrowed-answer", "| role | tech-lead |", "not the author", "sub-agent", "leaked-brief",
         "next-step.md", "escalation.md", "carried", "dropped-finding"],
        errors,
        label="v3 architecture",
    )
    prove_reference("review-spec/references/spec-checks.md",
                    [f"**S{i} " for i in range(1, 11)] + ["critical", "should-fix", PRD_REJECTED], errors)


def prove_write_outline(text: str, errors: list[str]) -> None:
    require_all(
        "write-outline",
        text,
        ["problem", "users", "outcome", "out-of-scope", "success-measure"],
        errors,
        label="#50 section",
    )
    require_all(
        "write-outline",
        text,
        ["job", "actors", "non-goals"],
        errors,
        label="golden section",
    )
    if "docs/outline/{id}.md" not in text:
        fail("write-outline: missing path docs/outline/{id}.md", errors)
    # PM-lane depth (v2 prd-think T1 ported as a challenge module)
    require_all(
        "write-outline",
        text,
        ["why-now", "kill-assumption", "adjacent", "challenge"],
        errors,
        label="challenge section",
    )
    rows = pm.check_rows("C")
    span = f"{rows[0]}–{rows[-1]}"
    if "references/challenge.md" not in text or span not in text:
        fail(f"write-outline: must run {span} from references/challenge.md", errors)
    if "one question per turn" not in text.lower():
        fail("write-outline: must ask one question per turn", errors)
    prove_thin_brief_discovery(text, errors)
    if "parked-without-owner" not in text:
        fail("write-outline: must refuse parked-without-owner", errors)
    for code in ("unasked-owner-decision", "asked-without-answer", "outline-before-answers",
                 "borrowed-answer", "prayog check write-outline", "## Sequence", "### Read scope",
                 "### Question message", "### Manifest", "prompt-architecture.md",
                 "manifest-core.md", "\"handoff\"",
                 "\"effect\"", "\"exposures\"", "\"thresholds\"", "question-message.md", "\"jobs\"", "bundle-undecided", "bundle-unsplit"):
        if code not in text:
            fail(f"write-outline: must carry {code}", errors)
    prove_reference(
        "write-outline/references/challenge.md",
        [*pm.check_rows("C"), "Fails if", "where the count lands",
         "who confirms", "by when", "answer\nis no", "checkable fact", "spike",
         "is **asked**, not parked", "not the brief"],
        errors,
    )


def prove_write_prd(text: str, errors: list[str]) -> None:
    require_all(
        "write-prd",
        text,
        ["intent", "requirements", "journeys", "constraints", "open-questions"],
        errors,
        label="#50 section",
    )
    require_all(
        "write-prd",
        text,
        ["job", "actors", "non-goals"],
        errors,
        label="golden section",
    )
    if "docs/prd/{id}.md" not in text:
        fail("write-prd: missing path docs/prd/{id}.md", errors)
    if "docs/prd/{id}/1.md" not in text:
        fail("write-prd: missing candidate path docs/prd/{id}/1.md (candidate 2 is write-prd-red's)", errors)
    if "revise" not in text.lower():
        fail("write-prd: missing revise latest n from answers", errors)
    for mode in ("### Promote", "### Fold", "### Return"):
        if mode not in text:
            fail(f"write-prd: missing the {mode[4:]} mode", errors)
    for code in ("A signed PRD is never rewritten; until the pull request is signed, the owner's answers fold "
                 "into the promoted PRD", "fold-after-major", "returned-live-left", "superseded-candidate",
                 "`refines`", "`knock_on`", "`raised_by`", "kill-drift"):
        if " ".join(code.split()) not in " ".join(text.split()):
            fail(f"write-prd: must carry {code!r}", errors)
    for word in ("unred-teamed-prd", "readiness_recommended", "red_team_skip", "red-team skip", "n+1"):
        if word in text:
            fail(f"write-prd: must not carry {word!r} (the old flow)", errors)
    if "docs/outline/{id}.md" not in text or "drop-at: prd" not in text:
        fail("write-prd: the walk's papers stay until the prd gate drops them (drop-at: prd)", errors)
    if "unanswered-blocking-question" not in text:
        fail("write-prd: missing refuse unanswered-blocking-question", errors)
    if "owner/name" not in text:
        fail("write-prd: stamp repo must be owner/name", errors)
    if "Do **not** write `pr-body.md`" not in text and "do not write `pr-body.md`" not in text.lower():
        fail("write-prd: must not keep a git pr-body.md", errors)
    if "body-from" not in text:
        fail("write-prd: missing forge.body-from live PRD", errors)
    if "handoff.forge" not in text:
        fail("write-prd: missing handoff.forge baton", errors)
    if "includable" not in text:
        fail("write-prd: missing forge.includable allowlist", errors)
    if "never in chat" not in text:
        fail("write-prd: the forge baton lives in the manifest, never in chat", errors)
    # PM-lane depth (v2 candidate-schema ported as prd-schema module)
    require_all(
        "write-prd",
        text,
        ["why-now", "success-measure", "capabilities", "negative-paths",
         "contracts", "nfr", "assumptions", "decisions", "seams"],
        errors,
        label="depth section",
    )
    if "references/prd-schema.md" not in text:
        fail("write-prd: must cite references/prd-schema.md", errors)
    if "compact form" not in text.lower():
        fail("write-prd: must offer the compact form for small initiatives", errors)
    for code in ("outline-content-lost", "promote-unasked", "outline-not-ready",
                 "cross-candidate-reference", "self-contained", "Closing an `OPQ-*`",
                 "never a bare `Q{n}`", "## Sequence", "### Draft", "### Revise", "### Promote",
                 "### Read scope", "## manifest", "manifest-dishonest",
                 "prompt-architecture.md", "prayog check write-outline", "prayog check write-prd", "borrowed-answer",
                 "manifest-drift", "dangling-id", "uncovered-cap", "negative-path-gap",
                 "decision-without-question", "outline-answer-lost",
                 "assumption-open-at-gate", "success-is-output", "data-flow-undecided", "input-undecided",
                 "adjacent-undecided", "exposure-undecided", "missing-challenge",
                 "missing-supersedes", "summary-too-long", "promote-mismatch",
                 "cites-superseded-prd",
                 "promote_decision", "unasked-owner-decision",
                 "bad-stamp-lane", "bad-handoff"):
        if code not in text:
            fail(f"write-prd: must carry {code}", errors)
    prove_reference(
        "write-prd/references/prd-schema.md",
        ["CAP-{nn}", "REQ-{nn}", "JRN-{nn}", "CTR-{nn}", "OPQ-{nn}", "ASM-{nn}", "PDC-{nn}",
         "`nfr`", "`contracts`", "`assumptions`", "`decisions`", "`success-measure`",
         "why it matters", "N/A", "Compact form", "form: compact", "Other areas N/A",
         "## Self-contained", "`summary`", "## Supersede", "**Waiting**", "**handling**",
         "**untrusted input**", "**data flow**", "**basis**", "**outcome**", "**an action of the actor named in this PRD**", "**kill assumption**",
         "**checkable fact**", "## Manifest", "\"counted_by\"", "\"data_flows\"", "\"untrusted_input\"",
         "\"kills_shape\"", "\"outline_questions\"", "\"promote\"", "challenge"],
        errors,
    )


def prove_write_prd_baton(text: str, errors: list[str]) -> None:
    """The baton's outcome is the workflow outcome that reaches prd-pr-action (write-prd's fold stage)."""
    import re as _re
    m = _re.search(r"### Forge baton.*?```json\n(.*?)```", text, _re.S)
    want = next(o for o, t in pm.contract()["nodes"]["write-prd"]["stages"]["fold"].items() if t == "prd-pr-action")
    if not m or not _re.search(rf'"outcome":\s*"{want}"', m.group(1)):
        fail(f"write-prd: the forge baton must say outcome: {want} (workflow write-prd/{want} → prd-pr-action)",
             errors)


ASK_LINE = re.compile(r"(?<![-\w])(?:[Aa]sk|[Aa]sks)\b(?!: always)")
NOT_AN_ASK = re.compile(r"(?i)(if asked|do not ask|must-ask|the ask\b|nothing left to ask|being asked|`/[a-z-]+` asks|"
                        r"hop \*\*asks|^\s*ask; there is no second)")


def prove_asks_cite_the_module(name: str, text: str, errors: list[str]) -> None:
    """A skill that tells the agent to ask for input points at question-message.md (bare-ask)."""
    for n, line in enumerate(text.splitlines(), 1):
        if ASK_LINE.search(line) and not NOT_AN_ASK.search(line) and "question-message.md" not in text:
            fail(f"{name}: line {n} asks for input but the skill never cites question-message.md (bare-ask)", errors)
            return


ASKING = re.compile(r"question-message\.md`?\s*§\s*Asking")
# the asking turn's own phrases (question-message.md § Asking): a skill cites the section, never copies it
ASKING_COPY = ("Never call a question tool", "No tool call in a question turn", "Q2 and every later question",
               "never sees tool output", "the person replies in chat", "with the full body again")


def prove_asks_cite_asking(name: str, text: str, errors: list[str]) -> None:
    """#247 U1/U4: the asking turn is defined once, in question-message.md § Asking. A skill that asks cites the
    section and adds only its own log, kinds and fields; a copy of the procedure drifts (one already lost the
    governed-session rule)."""
    flat = " ".join(text.split())
    if ("question-message.md" in flat or "prayog ask record" in flat) and not ASKING.search(flat):
        fail(f"{name}: asks a person but does not cite `question-message.md` § Asking (the asking turn)", errors)
    for phrase in ASKING_COPY:
        if phrase.lower() in flat.lower():
            fail(f"{name}: copies the asking procedure ({phrase!r}); cite `question-message.md` § Asking and keep "
                 f"only the skill's own log, kinds and fields", errors)


END = re.compile(r"next-step\.md`?\s*§\s*End\b")
# next-step.md § End's own wording: a skill cites the section, never paraphrases it (the paraphrases dropped
# the NOT CHECKED HERE lines and the no-forge-block rule)
END_COPY = ("Never improvise the next step", "The step's ending, verbatim", "one line saying what this run")


def prove_end_cites_next_step(name: str, text: str, errors: list[str]) -> None:
    """#247 U2/U3: every skill on the workflow's side (forge skills end with their own one line) ends its run as
    next-step.md § End defines, and never restates it."""
    flat = " ".join(text.split())
    if not END.search(flat):
        fail(f"{name}: does not end its run by citing `next-step.md` § End", errors)
    for phrase in END_COPY:
        if phrase.lower() in flat.lower():
            fail(f"{name}: restates next-step.md § End ({phrase!r}); cite it", errors)


START = re.compile(r"next-step\.md`?\s*§\s*Start\b")
# next-step.md § Start's own commands: a skill cites the section, never restates them (walk 216: no skill said to
# pass --model or to check its upstream, so every run found the start steps by accident)
START_COPY = ("prayog session --model", "prayog upstream <step>", "Check the step's start")


def prove_thin_brief_discovery(text: str, errors: list[str]) -> None:
    """Walk 216, L16: a thin brief starts with a discovery round on the need-level checks (C2, C4, C7, C11) before
    any shape is listed — still one question per message, never a fixed all-at-once step."""
    if "thin brief starts with discovery" not in text or not all(c in text for c in ("(C2)", "(C4)", "(C7)", "(C11)")):
        fail("write-outline: a thin brief starts with a discovery round on C2, C4, C7 and C11", errors)


OPEN_PR_NEEDLES = {
    "prayog check <gate> {id}": "refuses unless the gate's check passes on the pre-drop commit",
    "sources.md` § Upstream": "refuses unless the upstream is signed and current (the gate's upstream check)",
    "commit the deletion": "commits the drop",
    "`summary`": "writes the decider summary from prayog check --json",
    "--reviewer": "requests the decider team",
    "`item:\n    owner/repo#N`": "names the item ticket on every pull request (a plain mention)",
    "`repo: #N`": "names the repo ticket on a spec, contract or integrate pull request",
    "`wave: #N`": "names the wave ticket on a closeout",
    "`task: owner/repo#N`": "names the task ticket on a task pull request",
    "Never `Closes`, `Fixes` or `Resolves` a ticket": "never closes a ticket (only /sync-board does)",
}

# a pull request that names a ticket with a closing keyword closes it behind /sync-board's back
CLOSING = re.compile(r"\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\b:?\s+`?(?:[\w.<>{}-]+/[\w.<>{}-]+)?#[\w<{]",
                     re.I)


def prove_no_closing_keyword(name: str, text: str, errors: list[str]) -> None:
    """No skill or reference writes a closing keyword: tickets close only through /sync-board."""
    if m := CLOSING.search(text):
        fail(f"{name}: writes a closing keyword ({m.group(0)!r}); mention the ticket (`item:`, `repo:`, `wave:`, "
             f"`task:`), never close it", errors)


def prove_open_pr(text: str, errors: list[str]) -> None:
    """/open-pr is where a gate's pull request is made ready for its decider: the facts before the drop, the
    upstream merged, the drop committed, the decider summary written, the team requested."""
    flat = " ".join(text.split())
    for needle, why in OPEN_PR_NEEDLES.items():
        if " ".join(needle.split()) not in flat:
            fail(f"open-pr: {why} ({needle.split()[0]!r} …)", errors)


def prove_start_cites_next_step(name: str, text: str, errors: list[str]) -> None:
    """Every skill on the workflow's side starts its run as next-step.md § Start defines, and never restates it."""
    flat = " ".join(text.split())
    if not START.search(flat):
        fail(f"{name}: does not start its run by citing `next-step.md` § Start", errors)
    for phrase in START_COPY:
        if phrase.lower() in flat.lower():
            fail(f"{name}: restates next-step.md § Start ({phrase!r}); cite it", errors)


# a loop's caps are the contract's (steps.<judge>.loop) and the way out is escalation.md's: a skill that restates
# a cap goes stale when the contract changes it
CAP_COPY = re.compile(r"max-rounds|at most \d+ questions|plus one (granted )?extension", re.I)


def prove_caps_cited(name: str, text: str, errors: list[str]) -> None:
    """#247 U6: a skill names its loop as contract `steps.<skill>.loop` and cites escalation.md; it never
    restates a cap or the at-cap procedure."""
    m = CAP_COPY.search(" ".join(text.split()))
    if m:
        fail(f"{name}: restates a loop cap ({m.group(0)!r}); cite contract `steps.<judge>.loop` and "
             f"`escalation.md`", errors)


LOOP_ESCALATION = re.compile(r"`([a-z]+-escalation)`")


def prove_escalations_not_listed(name: str, text: str, errors: list[str]) -> None:
    """#247 U8: which kinds are escalations is the contract's (`decision_kinds.<kind>.escalation`); a hand list of
    the lanes' escalation kinds goes stale (one listed two of seven)."""
    for para in re.split(r"\n\s*\n", text):
        kinds = sorted(set(LOOP_ESCALATION.findall(para)))
        if len(kinds) >= 2:
            fail(f"{name}: hand-lists escalation kinds ({', '.join(kinds)}); say every contract `decision_kinds` "
                 f"kind with `escalation: true`", errors)


FORGE_COMMAND = re.compile(r"`gh [a-z]")
CODE_READERS = ("map-impact", "write-solution", "review-solution", "write-contract", "review-contract", "ground-solution")


# every judge and resolve skill turns the paper's unknowns into knowns as one reference defines (A1)
ASSUMPTION_JUDGES = ("run-readiness", "review-solution", "review-spec", "review-contract", "review-plan",
                     "map-impact", "ground-solution", "resolve-solution", "resolve-decisions", "resolve-spec")


def prove_cites_assumptions(name: str, text: str, errors: list[str]) -> None:
    if name in ASSUMPTION_JUDGES and "references/assumptions.md" not in text:
        fail(f"{name}: judges the paper's assumptions without citing `references/assumptions.md`", errors)


def prove_code_access(name: str, text: str, errors: list[str]) -> None:
    """#246 D18 / #245: a skill names forge operations, never a forge command (forge-reads.md holds them); the
    design lanes and grounding read code as code-access.md defines, never with their own copy of it."""
    if FORGE_COMMAND.search(text):
        fail(f"{name}: carries a forge command; name the operation in `forge-reads.md`", errors)
    if name in CODE_READERS and "references/code-access.md" not in text:
        fail(f"{name}: reads the programme's code without citing `references/code-access.md`", errors)


# the governance the minimal model removed: signing is the decider approving the pull request — no attestation,
# no sign-gate, no repair, no gate labels, no shortcut flow, no LEARN rows
FORBIDDEN = {
    "/sign-gate": re.compile(r"/sign-gate\b|`sign-gate`"),
    "attest": re.compile(r"\battest"),
    "--repair": re.compile(r"--repair\b"),
    "{gate}/approved": re.compile(r"\{gate\}/approved|\b(?:prd|spec|wave|integrate|release|rollout|closure|outline|"
                                  r"solution|contract|plan|ux)/approved\b"),
    "shortcut": re.compile(r"\bshortcut", re.I),
    "LEARN": re.compile(r"\bLEARN\b|learnings\.yaml|review-learnings"),
}


# the lanes that design across repos (solution, contract, plan, ux): the signed solution is the only claim on an
# interface's version and the provider's integration branch the only record that it is published — no ledger.
# The review loops' round ledger (references/escalation.md) is another thing and stays.
DESIGN_LANES = ("solution", "contract", "plan", "ux")
LEDGER = re.compile(r"(?<!round )\bledger\b", re.I)


def prove_no_contract_ledger(lock: dict, errors: list[str]) -> None:
    """No design-lane skill (SKILL.md or its references) names a ledger, other than the round ledger."""
    for lane in DESIGN_LANES:
        if lane not in lock["lanes"]:
            fail(f"DESIGN_LANES: {lane!r} is not a lane of the contract", errors)
            continue
        for skill in lock["lanes"][lane].get("skills") or []:
            for f in sorted((ROOT / "skills" / skill).rglob("*.md")):
                text = f.read_text(encoding="utf-8")
                m = LEDGER.search(text)
                if m:
                    fail(f"{f.relative_to(ROOT)}: line {text.count(chr(10), 0, m.start()) + 1} names a ledger — the "
                         f"signed solution claims a version, the provider's integration branch publishes it", errors)


def prove_minimal_governance(name: str, text: str, errors: list[str]) -> None:
    """No skill or reference carries the removed governance words (FORBIDDEN)."""
    for word, rx in FORBIDDEN.items():
        m = rx.search(text)
        if m:
            line = text.count("\n", 0, m.start()) + 1
            fail(f"{name}: line {line} carries {word!r} — signing is the decider approving the pull request", errors)


def own_skill_texts() -> dict[str, str]:
    """Every skill this repo writes (vendored community skills keep their upstream text)."""
    return {p.parent.name: p.read_text(encoding="utf-8") for p in sorted((ROOT / "skills").rglob("SKILL.md"))
            if "community" not in p.parts}


def prove_write_spec(text: str, errors: list[str]) -> None:
    require_all(
        "write-spec",
        text,
        ["behaviour", "interfaces", "data", "decisions", "acceptance-tests", "waves", "manifest"],
        errors,
        label="section",
    )
    require_all(
        "write-spec",
        text,
        ["docs/spec/{id}/spec.md", "docs/spec/{id}/manifest.yaml", "docs/spec/{id}/questions.md",
         "{adr_dir}/adr-{nnnn}-{slug}.md", "docs/grounding/{id}/report.md", "## Sequence", "### Read scope",
         "### Question message", "prayog check write-spec", "checks every ADR", "references/spec-schema.md", "references/adr.md",
         "MADR 4.0", "tech-lead", "ungrounded-solution", "prd-not-from-meta", "untraced-req",
         "missing-interface", "unresolved-item", "unasked-owner-decision", "misrouted", "no-proof",
         "thin-context", "borrowed-answer", "Must-ask triggers", "unasked-disposition", "ADR test",
         "overlapping-adr", "spec-only` by default"],
        errors,
        label="v3 architecture",
    )
    prove_reference("write-spec/references/spec-schema.md",
                    ["{initiative}/{id}", "depends_on", "exit", "proof", "context", "files",
                     "apiVersion", "WorkManifest", "JSON", "traces", "resolves", "adr-required"], errors)
    prove_reference("write-spec/references/adr.md",
                    ["MADR 4.0", "Context and Problem Statement", "Decision Drivers", "Considered Options",
                     "Decision Outcome", "Consequences", "Confirmation", "Pros and Cons of the Options",
                     "More Information", "never edited", "supersedes", "adr-required", "spec-only",
                     "deferred-with-default", "behaviour", "The ADR test", "strawman", "adr_concern",
                     "supersedes", "never shrinks to a pointer"], errors)


def prove_ground_solution(text: str, errors: list[str]) -> None:
    for path in ("docs/grounding/{id}/report.md", "docs/grounding/{id}/questions.md",
                 "docs/grounding/{id}/solution.md"):
        if path not in text:
            fail(f"ground-solution: missing path {path}", errors)
    if "| role | tech-lead |" not in text:
        fail("ground-solution: stamp role must be tech-lead", errors)
    require_all(
        "ground-solution",
        text,
        ["in-or-out", "as-built", "gaps", "impact", "harness", "risks", "questions", "manifest"],
        errors,
        label="section",
    )
    require_all(
        "ground-solution",
        text,
        ["## Sequence", "### Read scope", "### Question message", "prayog check ground-solution",
         "question-message.md", "references/grounding.md", "misrouted", "unasked-product", "uncovered-id",
         "phantom-symbol", "unsearched", "solution-findings", "changes_solution", "prd-not-from-meta",
         "ungrounded-solution", "stale-solution", "ungrounded-contract", "stale-contract", "borrowed-answer",
         "solution_source", "via: pr", "via: clone", "references/assumptions.md", "assumptions",
         "## End of run", "next-step.md", "forge-reads.md", "where the team keeps its tests", "programme_repos"],
        errors,
        label="v3 architecture",
    )
    if "drop-at: spec`" not in text:
        fail("ground-solution: must drop at the spec gate (drop-at: spec)", errors)
    if "/write-spec" not in text:
        fail("ground-solution: must not write the spec (name the refuse)", errors)


def prove_sync_board(errors: list[str]) -> None:
    """The board forge skill: plan first, one-way, key match, adopt the intake, sub-issues, hold."""
    path = ROOT / "skills" / "forge" / "sync-board" / "SKILL.md"
    if not path.is_file():
        fail("sync-board: skills/forge/sync-board/SKILL.md missing", errors)
        return
    text = path.read_text(encoding="utf-8")
    for needle in ("prayog board-plan", "one-way", "prayog-board:", "duplicate-ticket", "unbound-board",
                   "issues-disabled", "Explicit authorization", "issue URL", "closed", "orchestrator",
                   "## Workflow handoff", "disable-model-invocation: true", "adopt: intake", "no-intake",
                   "sub_issues", "held", "Find again", "one key map per repo", "schema_version: 3",
                   "prayog board-links prs", "prayog board-links deps", "ORDER-ONLY", "BODY-ONLY", "`unprovided`",
                   "close_reason",
                   "`Lane`", "`Contract`", "`Order`", "The only closer", "never a closing keyword",
                   "prayog board-bind", "Preflight, before anything else", "§ Setup and binding stops"):
        if needle not in text:
            fail(f"sync-board: must carry {needle!r}", errors)

def prove_build_task(text: str, errors: list[str]) -> None:
    """The build lane's core skill."""
    require_all("build-task", text, [
        "## Sequence", "### Read scope", "prayog check build-task", "prayog lint task plan", "next-step.md` § Start",
        "the task's wave still waiting in the", "a task of an earlier wave", "upstream not signed or changed since on its integration branch",
        "docs/spec/{id}/tasks/{task}.md", "wherever the repo keeps its tests", "assignee", "`hold`",
        "feature/{id}", "task/verified", "not an author of the task pull request", "removes it on every push",
        "/sync-board", "Cut a task branch linked to its task ticket", "who (human or agent) and when", "never refuses because of who",
        "Fix-and-resume", "stop record", "NEXT", "team's handle", "| act | code |", "| actor-type |",
        "| role | software-engineer |", "## End of run",
    ], errors, label="build-task")


def prove_review_change(text: str, errors: list[str]) -> None:
    """The build lane's review helper: findings only, never one's own change."""
    require_all("review-change", text, [
        "not-independent", "Findings only", "never approves", "COMMENT", "REQ", "TCS", "task record",
        "two-axis-review", "Load only the task's context", "task/verified",
        "never refuses because of who", "Fix-and-resume", "act: review",
    ], errors, label="review-change")
    if "APPROVE" in text and "Never submit `APPROVE`" not in text:
        fail("review-change: must never submit an approving review", errors)


def inputs_rows(text: str) -> list[list[str]] | None:
    """The cells of each row of a skill's `## Inputs` table (header and rule left out); None without the section."""
    m = re.search(r"^## Inputs\n(.*?)(?=^## )", text, re.S | re.M)
    if not m:
        return None
    rows = [ln for ln in m.group(1).splitlines() if ln.startswith("|")][2:]
    return [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in rows]


def prove_inputs(name: str, text: str, errors: list[str]) -> None:
    """A step's Inputs table is its contract `consumes`, both ways: one row per consumed artifact (`artifact` first,
    Mandatory yes or no as the contract says), no other row yes or no; each upstream row (another gate signs it,
    pm.step_upstream) is read from its repo's integration branch, each of the lane's own from the lane's branch, and
    the section cites references/sources.md § Upstream."""
    node = pm.contract()["nodes"].get(name)
    if node is None:
        return
    want = {x["artifact"]: bool(x.get("mandatory")) for x in node.get("consumes") or []}
    rows = inputs_rows(text)
    if rows is None:
        if want:
            fail(f"{name}: inputs-mismatch: no ## Inputs table for steps.{name}.consumes ({', '.join(want)})", errors)
        return
    up = {x["artifact"] for x in pm.step_upstream(name)}
    seen = set()
    for cells in rows:
        art = re.match(r"`([a-z][a-z0-9-]*)`", cells[0])
        said = (cells[1].split() or [""])[0].strip(",;—").lower() if len(cells) > 1 else ""
        if not art or art.group(1) not in pm.contract()["artifacts"]:
            if said in ("yes", "no"):
                fail(f"{name}: inputs-mismatch: the row {cells[0]!r} says {said} but names no consumed artifact "
                     f"first — a row that is not in steps.{name}.consumes is context", errors)
            continue
        a = art.group(1)
        seen.add(a)
        if a not in want:
            fail(f"{name}: inputs-mismatch: the Inputs table names `{a}`, which steps.{name}.consumes does not", errors)
            continue
        if said != ("yes" if want[a] else "no"):
            fail(f"{name}: inputs-mismatch: `{a}` is {'mandatory' if want[a] else 'optional'} in "
                 f"steps.{name}.consumes; its row says {said or 'nothing'}", errors)
        where = cells[2] if len(cells) > 2 else ""
        if (a in up) != ("integration branch" in where):
            fail(f"{name}: inputs-mismatch: `{a}` is " + ("an upstream: read from its repo's integration branch"
                 if a in up else "the lane's own input: read from the lane's branch, not an integration branch"),
                 errors)
    for a in sorted(set(want) - seen):
        fail(f"{name}: inputs-mismatch: steps.{name}.consumes has `{a}`, which the Inputs table does not list", errors)
    if want and "sources.md` § Upstream" not in text:
        fail(f"{name}: inputs-mismatch: the Inputs section cites `prayog-skills/references/sources.md` § Upstream",
             errors)


def prove_reference(rel: str, needles: list[str], errors: list[str]) -> None:
    path = Path(__file__).resolve().parent.parent / "skills" / rel
    if not path.is_file():
        fail(f"{rel}: reference module missing", errors)
        return
    body = path.read_text(encoding="utf-8")
    for needle in needles:
        if needle not in body:
            fail(f"{rel}: missing {needle!r}", errors)


def prove_loop_references(errors: list[str]) -> None:
    root = Path(__file__).resolve().parent.parent / "references"
    for name, needles in (("escalation.md", ["accept", "extend", "upstream", "stop", "once", "second key",
                                             "steps.<judge>.loop", "history", "carried", "unescalated-exhaustion"]),
                          ("question-message.md", ["Resume, never re-ask"])):
        body = (root / name).read_text(encoding="utf-8") if (root / name).is_file() else ""
        for n in needles:
            if n not in body:
                fail(f"references/{name}: missing {n!r}", errors)


def prove_lint_rows(checks: str, errors: list[str]) -> None:
    """checks.md rule 9's table says which row each prd-lint finding fails: the validator's map
    (papers.readiness LINT_ROW), row for row (walk 216, C38)."""
    from prayog.rules.papers import readiness
    table = {row: set(re.findall(r"`([a-z-]+)`", found)) for row, found in
             re.findall(r"^\s*\| (R\d+[ab]?|V\d|H\d) \| ([^|\n]*`[^|\n]*) \|$", checks, re.M)}
    want: dict[str, set[str]] = {}
    for finding, row in readiness.LINT_ROW.items():
        want.setdefault(row, set()).add(finding)
    if table != want:
        fail("run-readiness/references/checks.md: rule 9's table is not the validator's lint-to-row map "
             f"(missing {sorted({(r, f) for r, fs in want.items() for f in fs} - {(r, f) for r, fs in table.items() for f in fs})}, "
             f"extra {sorted({(r, f) for r, fs in table.items() for f in fs} - {(r, f) for r, fs in want.items() for f in fs})})",
             errors)


def prove_resolve_decisions(text: str, errors: list[str]) -> None:
    """The PM lane's owner resolves after promote, in one sitting with the review, and never folds."""
    flat = " ".join(text.split())
    for code in ("### The PM lane: after promote", "**never folds**", "resolve-before-promote",
                 "judged-before-resolved", "owner-unfolded", "§ Review the promoted paper"):
        if code not in flat:
            fail(f"resolve-decisions: must carry {code!r}", errors)
    for gone in ("Apply each answered edit to the paper", "A review that edits the promoted paper"):
        if gone in flat:
            fail(f"resolve-decisions: must not carry {gone!r} — it records the answers, the fold applies them",
                 errors)
    packet = " ".join((ROOT / "references" / "decision-packet.md").read_text(encoding="utf-8").split())
    for code in ("## When the owner resolves", "resolve-before-promote", "judged-before-resolved",
                 "owner-unfolded", "after promote"):
        if code not in packet:
            fail(f"decision-packet.md: must carry {code!r} (when the owner resolves is defined there)", errors)


def prove_write_prd_red(text: str, errors: list[str]) -> None:
    """Candidate 2's author: attacks each claim's strongest form, by id; a rival differs in shape, a no-rival
    record shows the failed attacks — and nothing of the judge, the comparison or the promote."""
    flat = " ".join(text.split())
    for code in ("strategy-red-team", "lanes.pm.support", "judge-context.md", "question-message.md",
                 "sources.md` § The brief", "prd-schema.md", "red_team", "strongest form", "Never invent a weakness",
                 "never invent a weakness", "Steelman", "candidate 2's own manifest", "unanchored-attack", "same-shape",
                 "thin-no-rival", "no-rival-min-attacks", "holds", "uncarried-answer", "superseded-candidate"):
        if code not in flat:
            fail(f"write-prd-red: must carry {code!r}", errors)
    for word in ("promote", "evaluation.md", "docs/prd/{id}.md", "handover", "recommend", "E1", "R1",
                 "decision packet"):
        if word in flat:
            fail(f"write-prd-red: must not carry {word!r} — the judge's, the comparison's or write-prd's", errors)


def prove_evaluate_prd(text: str, errors: list[str]) -> None:
    """The comparison: E1–E5 blind, the promote question asked and recorded, never a candidate edited — and
    nothing of the judge's rows, the red team or the promote itself."""
    flat = " ".join(text.split())
    for code in ("E1 job", "E2 cost", "E3 risk", "E4 reversal", "E5 readiness", "## Blind", "judge-context.md",
                 "question-message.md", "promote_decision", "never edit a candidate", "Never promote on your "
                 "recommendation", "bad-candidates", "unready-candidate", "stale-candidate", "missing-row",
                 "superseded-evaluation", "promote-unasked", "borrowed-answer"):
        if code not in flat:
            fail(f"evaluate-prd: must carry {code!r}", errors)
    for word in ("red_team", "strategy-red-team", "Steelman", "### Revise", "docs/prd/{id}.md", "handover yes",
                 "decision packet", "fold"):
        if word in flat.replace("is not folded into it", ""):
            fail(f"evaluate-prd: must not carry {word!r} — readiness's, the red team's or write-prd's", errors)
    if re.search(r"\b[RVH]\d+\b", flat):
        fail("evaluate-prd: must not carry a readiness row (R/V/H): each candidate was judged alone", errors)


# the solution lane's own skills (map-impact, shared with the PM's appetite, aside): the walk by stage, as the pm
# lane's, in its own words — no rival flag, no PM-lane step, paper or id
SOLUTION_SKILLS = ("write-solution", "write-solution-red", "review-solution", "evaluate-solution", "resolve-solution")
NOT_SOLUTION = re.compile(r"--rival\b|\b(?:run-readiness|docs/readiness|readiness report|evaluate-prd|write-prd|"
                          r"resolve-decisions|outline)\b|\bPDC-|\bthe PM\b")


def prove_solution_lane(texts: dict[str, str], errors: list[str]) -> None:
    """The solution lane by stage: each skill carries its rules' codes, and none names the rival flag or a PM-lane
    step, paper or id (its packages included)."""
    need = {
        "write-solution": ("### Draft — candidate 1", "### Revise", "### Promote", "### Fold", "### Return",
                           "promote-mismatch", "promote-unasked", "fold-after-major", "owner-unfolded",
                           "review-unfolded", "returned-live-left", "unordered-repo", "decision-packet.md",
                           "handoff.forge"),
        "write-solution-red": ("strategy-red-team", "lanes.solution.support", "judge-context.md", "red_team",
                               "strongest form", "Never invent a weakness", "candidate 2's own manifest",
                               "unanchored-attack", "same-shape", "thin-no-rival", "no-rival-min-attacks", "holds",
                               "superseded-candidate", "compared by structure"),
        "review-solution": ("**One paper, one stage**", "judge-context.md", "judged-before-resolved",
                            "promoted-packet-cycle", "**never holds a loop**", "bad-stage", "rounds count per stage",
                            PRD_REJECTED),
        "evaluate-solution": ("X1 delivers the PRD", "X2 cost", "X3 risk", "X4 reversibility", "X5 readiness",
                              "## Blind", "judge-context.md", "question-message.md", "promote_decision",
                              "solution-choice", "never edit a candidate", "Never promote on your recommendation",
                              "bad-candidates", "unready-candidate", "stale-candidate", "missing-row",
                              "superseded-evaluation", "promote-unasked", "borrowed-answer"),
        "resolve-solution": ("after promote", "**never folds**", "resolve-before-promote", "judged-before-resolved",
                             "owner-unfolded", "solution-gaps", "decision-packet.md", "review-unrecorded"),
    }
    for name, codes in need.items():
        flat = " ".join(texts.get(name, "").split())
        for code in codes:
            if code not in flat:
                fail(f"{name}: must carry {code!r}", errors)
    judge = " ".join(texts.get("review-solution", "").split())
    for word, rx in (("handoff.forge", r"handoff\.forge"), ("rival", r"(?<!no-)\brival\b"),
                     ("solution-choice", r"solution-choice")):
        if re.search(rx, judge):
            fail(f"review-solution: must not carry {word!r} — the judge scores one paper; the fold hands the pull "
                 f"request, the comparison asks the promote question", errors)
    for name in SOLUTION_SKILLS:
        for f in sorted((ROOT / "skills" / name).rglob("*.md")):
            text = f.read_text(encoding="utf-8")
            m = NOT_SOLUTION.search(text)
            if m:
                fail(f"{f.relative_to(ROOT)}: line {text.count(chr(10), 0, m.start()) + 1} names {m.group(0)!r} — the "
                     f"rival flag is gone, and the PM lane's steps, papers and ids are not the solution lane's", errors)


# the design papers live in the solution-design repo: a design-lane skill, or a skill that reads them, never places
# the impact map, the solution or the plan in the meta repo (the PRD and programme.json are read from meta)
DESIGN_READERS = ("write-contract", "review-contract", "ground-solution", "write-spec", "review-spec", "correct-course")
DESIGN_PAPER = re.compile(r"docs/(?:impact|solution|plan)/|\bimpact map\b|\b(?:the|a signed) (?:solution|plan)\b|"
                          r'"artifact": "(?:impact|solution|plan)"', re.I)
AT_META = re.compile(r"\bthe meta (?:repo|clone)\b|\bmeta clone\b|\bat meta\b|<meta-repo>", re.I)


def design_home_files() -> list[Path]:
    """The skill packages of the solution, plan and ux lanes and of the skills that read design papers, and
    references/sources.md."""
    lanes = pm.contract()["lanes"]
    names = sorted({*DESIGN_READERS, *(n for lane in ("solution", "plan", "ux")
                                       for n in (lanes.get(lane) or {}).get("skills") or [])})
    return [*(f for n in names for f in sorted((ROOT / "skills" / n).rglob("*.md"))),
            ROOT / "references" / "sources.md"]


def prove_design_home(errors: list[str]) -> None:
    """No line places a design paper (the impact map, the solution, the plan) in the meta repo: a line that names one
    names no meta home; a PRD or programme.json read from meta is written on a line of its own."""
    for f in design_home_files():
        if not f.is_file():
            continue
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if DESIGN_PAPER.search(line) and AT_META.search(line):
                fail(f"{f.relative_to(ROOT)}: line {n} places a design paper in the meta repo — the impact map, "
                     f"solution and plan live in the solution-design repo (<design-repo>)", errors)


def prove_run_readiness(text: str, errors: list[str]) -> None:
    # PM-lane depth (v2 prd-quality + validate-requirements ported as checks module)
    if "references/checks.md" not in text:
        fail("run-readiness: must score with references/checks.md", errors)
    if "blind" not in text.lower() or "id + quote" not in text:
        fail("run-readiness: must score blind with id + quote", errors)
    if "zero material FAILs" not in text or "zero Critical" not in text:
        fail("run-readiness: handover yes must be zero material FAILs and zero Critical", errors)
    if "One question per turn overrides any interview skill" not in text:
        fail("run-readiness: one question per turn must override any interview skill", errors)
    for banned in ("grilling", ".harness/skills", "virtual-product-factory"):
        if banned in text:
            fail(f"run-readiness: no compose by path or unvetted upstream ({banned}); support skills come from lanes.pm.support", errors)
    for code in ("references/decision-packet.md", "## Stage", "## The promoted PRD", "bad-stage", "raised_by",
                 "should-fix included", "**list**"):
        if code not in text:
            fail(f"run-readiness: must carry {code!r}", errors)
    for word in ("red team", "red-team", "rival", "promote question"):  # the candidates' own steps, never the judge's
        if word in text.lower():
            fail(f"run-readiness: must not carry {word!r} — the judge scores one paper at its stage", errors)
    prove_lint_rows((ROOT / "skills" / "run-readiness" / "references" / "checks.md").read_text(encoding="utf-8"),
                    errors)
    packet = (ROOT / "references" / "decision-packet.md").read_text(encoding="utf-8")
    for code in ("roots-not-first", "packet-over-cap", "brought-by", "owner-decisions-unpacked"):
        if code not in packet:
            fail(f"decision-packet.md: must carry {code!r} (the packet is defined once, there)", errors)
    if "borrowed-answer" not in text:
        fail("run-readiness: must limit its read scope (borrowed-answer)", errors)
    for code in ("question-message.md", "prayog lint questions",
                 "## Sequence", "### Read scope", "## Next step", "### Manifest", "prayog check run-readiness",
                 "prompt-architecture.md", "H1", "missing-row", "unquoted-verdict", "bad-severity",
                 "lint-overruled", "handover-mismatch", "wrong-next-step", "unnumbered-reasons",
                 "answer-questions", "\"recommend\"", "body-not-shown",
                 "adjacent_checks", "exposure_checks", "data_checks", "input_checks", "pending_decisions",
                 "unasked-owner-decision", "log-before-answer",
                 "**Turn discipline**", "**Fresh context.**", "applies-to", "bad-stamp-lane", "bad-handoff",
                 "manifest-core.md",
                 "unanchored-reason", "honesty-overruled", "thin-check"):
        if code not in text:
            fail(f"run-readiness: must carry {code}", errors)
    prove_reference(
        "run-readiness/references/checks.md",
        [*pm.check_rows("R", "V", "H"), "Material", "Blind first", "Critical",
         "V3 vague list", "immediately", "Either/or", "form: compact",
         "closed `OPQ-*` still cited", "another candidate", "R7a", "R7b",
         "Waiting", "acceptance test", "names a decision",
         "**numbered**", "**The brief is not a reason.**",
         "adjacent-undecided", "cites-superseded-prd", "in-flight candidates",
         "**Manifest honesty.**", "## Pass 3 — manifest honesty (H1)",
         "**services or external systems**", "**duration**",
         "`success.counted_by`", "`adjacent[].effect`", "**item by item**",
         "**A regression is a row that passed.**", "should-fix included"],
        errors,
    )
    if "docs/readiness/{id}/questions.md" not in text:
        fail("run-readiness: missing path docs/readiness/{id}/questions.md", errors)
    if "docs/prd/{id}/{n}.md" not in text:
        fail("run-readiness: missing candidate path docs/prd/{id}/{n}.md", errors)
    if "prd gate" not in text:
        fail("run-readiness: must say readiness drops at the prd gate", errors)
    if "handover" not in text.lower():
        fail("run-readiness: missing handover yes/no", errors)
    if "promote" not in text.lower():
        fail("run-readiness: missing recommend promote", errors)
    if "eval" not in text.lower():
        fail("run-readiness: missing eval section", errors)
    if "do not call" not in text.lower():
        fail("run-readiness: must stop and not call write-prd in the same turn", errors)
    if "with empty answers and stop" in text:
        fail("run-readiness: one question path (chat, one per turn, prayog ask); no questions.md-and-stop branch", errors)
    if "start that interview" not in text.lower():
        fail("run-readiness: must start the interview in this turn", errors)
    if "why" not in text.lower():
        fail("run-readiness: recommendation must include why", errors)
    if "**Why:**" not in text:
        fail("run-readiness: chat template must show Why", errors)
    if "one question per turn" not in text.lower() and "Q1 only" not in text:
        fail("run-readiness: must be one question per turn", errors)
    if "| Choice | Pros | Cons |" not in text and "question-message.md" not in text:
        fail("run-readiness: chat must use a choice table", errors)
    prove_reference(
        "../references/question-message.md",
        ["| Choice | Pros | Cons |", "**Why:**", "**Example to paste:**", "short-question",
         "full body", "One question per message", "picker-call", "tool-in-question-turn", "body-not-shown", "log-before-answer", "applies-to",
         "**Numbering.**", "bad-numbering", "all-or-nothing"],
        errors,
    )
    if "revise" not in text.lower():
        fail("run-readiness: missing recommend revise latest n", errors)
    if "chat-only" not in text.lower() and "empty `answer:`" not in text:
        fail("run-readiness: must refuse chat-only clerking", errors)
    if "user-visible" not in text.lower():
        fail("run-readiness: blocks true must be a user-visible product outcome", errors)
    if "| role | product-manager |" not in text:
        fail("run-readiness: stamp role must be product-manager", errors)
    if "codebase-map-from-meta" not in text:
        fail("run-readiness: must refuse codebase-map-from-meta", errors)
    if "/ground-solution" not in text:
        fail("run-readiness: must leave as-built mapping to the later lanes (/ground-solution)", errors)
    require_all(
        "run-readiness",
        text,
        [
            "question",
            "scenario",
            "example",
            "recommendation",
            "options",
            "raiser",
            "blocks",
            "answer",
            "round",
        ],
        errors,
        label="question field",
    )


def prove_close_wave(text: str, errors: list[str]) -> None:
    """close-wave: the closeout record, its trace and actors, the closeout PR by
    wave_signoff, and the stop that mentions the owning team."""
    require_all(
        "close-wave",
        text,
        ["requirements-met", "leftover-risk", "docs/spec/{id}/closeout/W{wave}.md", "prayog check close-wave {id}",
         "closeout-pr-action", "{kind}/{id}-W{wave}", "feature/{id}", "wave_signoff",
         "wave/accepted", "approves the closeout pull request", "never follows task rules", "coded", "reviewed", "verified", "actor-type", "untraced-req",
         "unverified-task", "open-escalation", "next-step.md`\n   § Start", "records.stop", "mentioning",
         "Fix-and-resume", "hold", "| act | close |", "| skill-version | 3.0.0-rc."],
        errors,
        label="node shape",
    )
    if "mark-ready" in text.lower():
        fail("close-wave: must not require a mark-ready hop", errors)


def prove_write_tests(text: str, errors: list[str]) -> None:
    if not (
        has_ci(text, "implement-production-code")
        or has_ci(text, "production code")
        or has_ci(text, "production-code")
    ):
        fail("write-tests: missing refuse production code", errors)


    require_all(
        "write-tests",
        text,
        ["## Sequence", "### Read scope", "prayog check write-tests", "docs/spec/{id}/test-cases.md", "test cases, not\ntest code",
         "boundary", "internal-detail", "uncovered", "bad-boundary", "bad-cover", "unspecified", "## End of run",
         "borrowed-answer", "| role | quality-engineer |"],
        errors,
        label="v3 architecture",
    )


def prove_claude_frontmatter(name: str, text: str, errors: list[str]) -> None:
    """Claude Code / Agent Skills: name matches folder, description is usable."""
    meta = load_frontmatter(text)
    desc = str(meta.get("description") or "").strip()
    if not desc:
        fail(f"{name}: missing frontmatter description (Claude Code needs it)", errors)
    elif len(desc) > 1024:
        fail(f"{name}: description is {len(desc)} chars, max 1024", errors)
    if "<" in desc and ">" in desc:
        fail(f"{name}: description must not contain XML tags", errors)
    if ".cursor/rules" in text:
        fail(f"{name}: v3 skill must not require .cursor/rules", errors)


OFF_PATH = re.compile(r"answers? (now )?in `?questions\.md|empty answers and stop|edit `questions\.md`|"
                      r"answer, then re-run", re.I)


def prove_one_question_path(name: str, text: str, errors: list[str]) -> None:
    """One question path everywhere: ask in chat, one question per turn, record with prayog ask; a pause
    records the open questions (prayog ask record --open) for the next run to ask in chat."""
    m = OFF_PATH.search(text)
    if m:
        fail(f"{name}: '{m.group(0)}' — the person answers in chat, never in questions.md "
             f"(one question per turn, prayog ask record)", errors)
    if "prayog ask" in text and "record" in text and "One question per turn" in text and "--open" not in text:
        fail(f"{name}: a pause records the open questions with prayog ask record --open", errors)


def outcome_table(text: str) -> list[str]:
    """The outcomes a skill's `## Outcome` table writes (the backticked values of its second column)."""
    m = re.search(r"^## Outcome\b[^\n]*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return []
    return [o for row in re.findall(r"^\|[^|\n]*\|([^|\n]*)\|", m.group(1), re.M)
            for o in re.findall(r"`([a-z-]+)`", row)]


def prove_outcomes_declared(name: str, text: str, outcomes: dict, errors: list[str]) -> None:
    """Every outcome a skill's Outcome table writes is one the workflow declares for its step, and the workflow
    declares no outcome the skill never writes (failed aside: the validator's)."""
    written = outcome_table(text)
    if not written:
        return
    for o in dict.fromkeys(written):
        if o not in outcomes:
            fail(f"{name}: its Outcome table writes `{o}`, which the workflow does not declare for {name} "
                 f"(the handoff would fail: bad-handoff)", errors)
    for o in outcomes:
        if o != "failed" and o not in written:
            fail(f"{name}: the workflow declares `{o}` for {name}, which its Outcome table never writes", errors)


def prove_stamp(name: str, text: str, errors: list[str]) -> None:
    if not has_ci(text, "skill"):
        fail(f"{name}: missing stamp field skill", errors)
    if not (has_ci(text, "contract-version") or has_ci(text, "contract version 3")):
        fail(f"{name}: missing stamp field contract-version", errors)
    table = text.split("\n## Stamp", 1)[1].split("\n## ", 1)[0] if "\n## Stamp" in text else ""
    if not table:
        return
    lock = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))
    rows = dict(re.findall(r"^\| ([a-z-]+) \| (.*?) \|$", table, re.M))
    missing = [f for f in lock["stamp_fields"] if not re.search(rf"^\| {f} \|", table, re.M)]
    if missing:
        fail(f"{name}: § Stamp lists every stamp field; missing {', '.join(missing)}", errors)
    want = lock["stamp_acts"].get(name)
    if rows.get("act") != want or want not in lock["manifest"]["vocab"]["act"]:
        fail(f"{name}: § Stamp act is {rows.get('act')!r}; stamp.acts says {want!r} (a manifest.vocab.act value)",
             errors)



LEAK_ROLE = re.compile(r"\b(product[- ]manager|tech[- ]lead|software[- ]engineer|code[- ]reviewer|quality[- ]engineer|"
                       r"platform[- ]engineer|intent[- ]decider|design[- ]decider|release[- ]decider|"
                       r"housekeeping[- ]decider|security[- ]engineer)s?\b", re.I)
LEAK_NEXT = re.compile(r"(^|\s)Next:\s|→\s*`?/[a-z]|then `?/[a-z][a-z-]+|run `/[a-z][a-z-]+`", re.I)


PRD_REJECTED = "PRD rejected: re-triage"


def prove_prd_rejection(errors: list[str]) -> None:
    """#248: a signed PRD is never revised in place. A lane that finds it wrong stops with the reason the PM
    re-triages on (the next revision of the id); no skill or reference names a live revision."""
    for node in ("review-spec", "review-solution"):
        if PRD_REJECTED not in (ROOT / "skills" / node / "SKILL.md").read_text(encoding="utf-8"):
            fail(f"{node}: a PRD it finds wrong is rejected — say the stop reason \"{PRD_REJECTED}\"", errors)
    for p in sorted([*(ROOT / "skills").rglob("*.md"), *(ROOT / "references").glob("*.md")]):
        if re.search(r"revise[- ]live", p.read_text(encoding="utf-8"), re.I):
            fail(f"{p.relative_to(ROOT)}: names a live PRD revision — a rejected PRD is re-triaged as the next "
                 f"revision of its id (references/ids.md § Revisions)", errors)


def prove_separation(errors: list[str]) -> None:
    """A skill owns its craft, not the workflow: no role names (they are the contract's — the stamp table and
    examples excepted) and no instruction to run another skill next (the step's check names it)."""
    for p in sorted((ROOT / "skills").rglob("SKILL.md")):
        in_stamp = in_code = False
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.startswith("## "):
                in_stamp = line.startswith("## Stamp")
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            if in_stamp or in_code or line.startswith("| role |") or line.startswith("| raiser |"):
                continue
            if LEAK_ROLE.search(line):
                fail(f"{p.parent.name}: line {n} names a role ({LEAK_ROLE.search(line).group(0)}) — roles are the "
                     f"contract's; say the owner (decision_kinds) or the lane's role", errors)
            if LEAK_NEXT.search(line):
                fail(f"{p.parent.name}: line {n} tells what to run next — the step's check (prayog check) "
                     f"names it", errors)


def main() -> int:
    errors: list[str] = []
    texts: dict[str, str] = {}
    for name in sorted(EXPECTED_SKILLS):
        text = prove_present_and_named(name, errors)
        prove_skill_dir(name, errors)
        if text is None:
            continue
        texts[name] = text
        prove_stamp(name, text, errors)
        prove_claude_frontmatter(name, text, errors)

    if "triage-item" in texts:
        prove_triage_item(texts["triage-item"], errors)
    if "write-outline" in texts:
        prove_write_outline(texts["write-outline"], errors)
    if "write-prd" in texts:
        prove_write_prd(texts["write-prd"], errors)
    if "resolve-decisions" in texts:
        prove_resolve_decisions(texts["resolve-decisions"], errors)
    if "write-prd-red" in texts:
        prove_write_prd_red(texts["write-prd-red"], errors)
    if "evaluate-prd" in texts:
        prove_evaluate_prd(texts["evaluate-prd"], errors)
    prove_solution_lane(texts, errors)
    prove_design_home(errors)
    if "review-spec" in texts:
        prove_review_spec(texts["review-spec"], errors)
    prove_loop_references(errors)
    if "escalation.md" not in texts.get("run-readiness", ""):
        fail("run-readiness: the readiness loop escalates at its cap (references/escalation.md)", errors)
    for skill_name, skill_text in own_skill_texts().items():   # every skill, not only the workflow's (U4)
        prove_asks_cite_the_module(skill_name, skill_text, errors)
        prove_asks_cite_asking(skill_name, skill_text, errors)
        prove_caps_cited(skill_name, skill_text, errors)
        if not (ROOT / "skills" / "forge" / skill_name).is_dir():
            prove_code_access(skill_name, skill_text, errors)
        prove_escalations_not_listed(skill_name, skill_text, errors)
        prove_no_closing_keyword(skill_name, skill_text, errors)
        prove_cites_assumptions(skill_name, skill_text, errors)
        prove_inputs(skill_name, skill_text, errors)
        prove_one_question_path(skill_name, skill_text, errors)
        if not (ROOT / "skills" / "forge" / skill_name).is_dir():
            prove_end_cites_next_step(skill_name, skill_text, errors)
            prove_start_cites_next_step(skill_name, skill_text, errors)
    for ref in sorted((ROOT / "references").glob("*.md")):
        prove_one_question_path(f"references/{ref.name}", ref.read_text(encoding="utf-8"), errors)
        prove_escalations_not_listed(f"references/{ref.name}", ref.read_text(encoding="utf-8"), errors)
        prove_no_closing_keyword(f"references/{ref.name}", ref.read_text(encoding="utf-8"), errors)
    prove_separation(errors)
    for f in sorted([*(ROOT / "skills").rglob("*.md"), *(ROOT / "references").glob("*.md")]):
        if "community" not in f.parts or f.parent.name == "two-axis-review":
            prove_minimal_governance(str(f.relative_to(ROOT)), f.read_text(encoding="utf-8"), errors)
    prove_prd_rejection(errors)
    if "write-prd" in texts:
        prove_write_prd_baton(texts["write-prd"], errors)
    if "write-spec" in texts:
        prove_write_spec(texts["write-spec"], errors)
    prove_sync_board(errors)
    lock = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))
    prove_no_contract_ledger(lock, errors)
    for skill_name, skill_text in texts.items():
        n = lock["nodes"].get(skill_name) or {}  # a staged skill's outcomes are its stages' own too
        prove_outcomes_declared(skill_name, skill_text, {**(n.get("outcomes") or {}), **{
            o: t for st in (n.get("stages") or {}).values() for o, t in (st or {}).items()}}, errors)
    for node, n in lock["nodes"].items():
        if n.get("type") == "skill" and n.get("validator") \
                and (ROOT / "skills" / node / "SKILL.md").is_file():
            body = " ".join((ROOT / "skills" / node / "SKILL.md").read_text(encoding="utf-8").split())
            if f"prayog check {node} " not in body:
                fail(f"{node}: validates through `prayog check {node} {{id}}` (the workflow names its validator)", errors)
    for skill_md in sorted((ROOT / "skills").rglob("SKILL.md")):
        body = skill_md.read_text(encoding="utf-8")
        if "disable-model-invocation: true" in body and "Do not invoke it as a tool" not in body:
            fail(f"{skill_md.parent.name}: agents read this skill; it says 'Do not invoke it as a tool'", errors)
    if "build-task" in texts:
        prove_build_task(texts["build-task"], errors)
    if "review-change" in texts:
        prove_review_change(texts["review-change"], errors)
    if "write-tests" in texts:
        prove_write_tests(texts["write-tests"], errors)
    if "run-readiness" in texts:
        prove_run_readiness(texts["run-readiness"], errors)
    if "ground-solution" in texts:
        prove_ground_solution(texts["ground-solution"], errors)
    if "close-wave" in texts:
        prove_close_wave(texts["close-wave"], errors)

    commit_ws = (ROOT / "skills/forge/commit-workspace/SKILL.md").read_text(
        encoding="utf-8"
    )
    if "never a handoff block" not in commit_ws:
        fail("commit-workspace: forge skills never print a handoff block in chat", errors)
    if "includable" not in commit_ws.lower() and "unstaged" not in commit_ws.lower():
        fail("commit-workspace: must leave non-includable files unstaged", errors)
    open_pr_env = (
        ROOT / "skills/forge/open-pr/references/output-template.md"
    ).read_text(encoding="utf-8")
    if "Never print a handoff block in chat" not in open_pr_env:
        fail("open-pr: forge output never prints a handoff block in chat", errors)
    open_pr = (ROOT / "skills/forge/open-pr/SKILL.md").read_text(
        encoding="utf-8"
    )
    if "mark-ready" in open_pr.lower() or "mark_pr_ready" in open_pr:
        fail("open-pr: must not run a mark-ready hop", errors)
    if "ready PR" not in open_pr and "reviewable" not in open_pr.lower():
        fail("open-pr: must open a ready/reviewable PR", errors)
    if "draft: true" in open_pr:
        fail("open-pr: must not instruct draft: true", errors)
    prove_open_pr(open_pr, errors)

    # a test module is named for what it tests, never for a release, ticket or walk that found something
    for f in sorted((ROOT / "tests").glob("*.py")):
        if set(f.stem.split("_")) & {"issue", "ticket", "tickets", "fixes", "minors", "round", "failure", "walk"} \
                or re.search(r"(^|_)(rc|v)\d+(_|$)", f.stem):
            fail(f"tests/{f.name}: name it for what it tests (lane, gate, mechanism), not when it was found", errors)
    # the forge helpers are exactly the contract's forge actions; a profile lists only skills on this tree
    lock = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))
    forge = {a.replace("_", "-") for a in lock.get("forge_actions") or []}
    found = {p.name for p in (ROOT / "skills" / "forge").iterdir() if p.is_dir()}
    for name in sorted(found ^ forge):
        fail(f"skills/forge/{name}/ " + ("is not a contract forge action" if name in found else "is missing"), errors)
    for prof in sorted((ROOT / "profiles").glob("*.yaml")):
        for name in re.findall(r"(?m)^  - ([a-z][a-z0-9-]{0,39})$", prof.read_text(encoding="utf-8")):
            if not (ROOT / "skills" / name / "SKILL.md").is_file() and \
                    not (ROOT / "skills" / "forge" / name / "SKILL.md").is_file():
                fail(f"profiles/{prof.name} lists {name}, which is not a skill on this tree", errors)
    prove_role_profiles(lock, errors)
    app_profile = ROOT / "profiles" / "python-backend.yaml"
    if app_profile.is_file():
        app_text = app_profile.read_text(encoding="utf-8")
        for name in (
            "ground-solution",
            "write-spec",
            "write-tests",
            "review-spec",
            "build-task",
            "review-change",
            "close-wave",
        ):
            if f"- {name}" not in app_text:
                fail(f"profiles/python-backend.yaml missing {name}", errors)
    else:
        fail("missing profiles/python-backend.yaml", errors)

    if errors:
        print("FAIL  skill packages")
        for item in errors:
            print(f"  {item}")
        return 1
    print("PASS  every expected skill has skills/{name}/SKILL.md")
    print("PASS  frontmatter name matches the skill")
    print("PASS  document standards, manifest task fields, and contract paths")
    print("PASS  gate helpers, sync-board safeguards, and stamp fields")
    print("PASS  Claude Code frontmatter (name, description, no .cursor/rules)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
