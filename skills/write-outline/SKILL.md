---
name: write-outline
description: >-
  Write an outline against the outline standard at docs/outline/{id}.md.
  Use when starting an initiative, before write-prd. One skill for a person
  and an agent.
disable-model-invocation: true
---

# Write outline

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Write an outline against the outline standard. Challenge the brief; do not
copy it into headings.

**Challenge procedure:** run C1–C12 in
[references/challenge.md](references/challenge.md) before writing any section
(problem evidence, why now, budget, scope and phases; domain states, job not solution,
solution-vs-job fork, lifecycle, actors, adjacent PRDs and non-goals; kill
assumption, measurable success and its guardrail), in its three rounds. Its **must-ask triggers**
decide which checks become questions — not your judgment of whether the
answer is obvious. Product choices belong to the PM: you recommend, the PM
decides (`unasked-owner-decision`; ownership is the contract's
`decision_kinds`, see `prayog-skills/references/manifest-core.md`).

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **The intake first.** On a forge, the intake is the triage comment on the
   item's intake issue ("An issue's number, title, body and comments",
   `prayog-skills/references/forge-reads.md`): copy its stored text — the
   stamp table as frontmatter, everything from `## intake` on verbatim — to
   `docs/intake/{id}.md` (contract `intake`) and commit it alone, as the first
   commit on the item's work branch. With no forge remote it is already there.
   Never edit it; `prayog check write-outline` refuses an intake that is not
   the triage record (`intake-changed`) or has none (`missing-intake`).
2. **Read** only what § Read scope allows, plus
   `prayog-skills/references/question-message.md`.
3. **Challenge.** Run C1–C12. List every check whose must-ask trigger fires,
   and quote the brief for every check it settles. Order the questions by the
   rounds in `references/challenge.md` (problem truth, the candidate shapes,
   the appetite and scope; then the shape choice; then states, lifecycle and
   outcome), so the appetite is set before the shape is chosen. Group checks that one
   question can settle (e.g. C6 + C7 thresholds), within a round.
   **A thin brief starts with discovery.** When the brief cannot settle the
   need-level checks — why now (C2), who is affected and what they would see
   (C4), what success is counted as (C7), the problem's evidence (C11) — ask
   those first, as a short discovery round, before any shape is listed: the
   shapes rest on the answers. Still one question per message;
   a rich brief that settles them skips the round.
4. **Ask** (`prayog-skills/references/question-message.md` § Asking): one question per turn, Q1 first. Never call a write tool in the same turn as a question
   (`outline-before-answers`).
5. **On each answer:** recap it in one sentence.
6. **Write** `docs/outline/{id}.md` only when every listed question has the
   PM's answer. Each `asked` row in `challenge` names its question; the
   `questions` section quotes the answer; the `manifest` declares it all.
7. **Gate.** Run `python3 prayog-skills/bin/prayog check write-outline {id}` and fix every finding. Then stop and end the run (§ End of run).

**Pausing.** If the PM must leave before all answers are in, you may write
the outline with `status: questions-open` in its frontmatter, the open
questions with empty `answer`, and stop. The next `/write-outline` run asks
the open questions in chat, one per turn, fills each answer and removes the
status line; `write-prd` refuses the outline until then.

**Reshaping.** When `/run-readiness` sends the item back (`reshape`), read this item's
`docs/readiness/{id}/questions.md` and carry each answered readiness question as an outline question with its
answer, never asked again, and `carried_from: "readiness Q<n>"` on its `questions[]` entry; ask only what the
reshape newly raises. `/write-prd` copies `carried_from` onto the decision, so readiness counts the answer as
recorded once (`bad-carried-from` when it names no answered readiness question).

### Read scope

Read only: the brief (`prayog-skills/references/sources.md` § The brief), live PRDs `docs/prd/*.md`, and
`.prayog/service-catalog*.yaml`, `.prayog/programme.json`, plus this skill's references; on a reshape, also this item's
`docs/readiness/{id}/questions.md`. Never the
skills repo's `tests/`; run `prayog lint outline`, do not read its source to
learn the format — the shape is in § Manifest. You may open another initiative's in-flight
candidate (`docs/prd/{other}/*.md`) **only** to name a conflict in
`adjacent`. Never read other initiatives' outlines, readiness papers,
chat or agent transcripts, or earlier runs of this brief: an
earlier answer is not this PM's answer (`borrowed-answer`).

### Question message

Every question is asked as `prayog-skills/references/question-message.md`
§ Asking defines — read it before Q1.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Inputs

1. Initiative id (`{id}`). If missing, ask (`question-message.md` § Asking):
   options from what exists (the next free id in `docs/prd/` and
   `docs/outline/`, an id the brief names), with your recommendation. Do not
   invent a programme prefix.
2. The brief: the intake, `docs/intake/{id}.md` — the ask and, for an
   initiative, the context the PM gave at triage (`prayog-skills/references/sources.md`
   § The brief). Nothing else is the brief: a file someone points at is not
   read; ask for what it would have said.
3. Live PRDs in `docs/prd/*.md` — read for C5 (adjacent constraints,
   requirements, and non-goals this initiative may change). Nothing outside
   § Read scope.

## Outputs

Exactly one repo file at the contract path:

- **outline** → `docs/outline/{id}.md`

Do not keep a copy anywhere else: other tools may link here, never hold the
only copy.

### Required sections

One heading set. Removing a section fails **with the section named**
(`missing-section`). Write each once, under its heading or its alias (the
#50 standard's name), never both:

| Heading | Alias | Holds |
|---|---|---|
| `job` | `problem` | the job to be done, who hurts and the problem's evidence |
| `actors` | `users` | who can actually act |
| `outcome` | — | what changes for the actor: the objective in words (`prayog-skills/references/objective.md`) |
| `non-goals` | `out-of-scope` | load-bearing exclusions |
| `success-measure` | — | what is counted, and the guardrail |

**The manifest is the checked copy.** `prayog lint outline` reads the
manifest, never the prose; the prose says it for people and cites the ids
(`SCP-01`, a state's name, `Q5`) rather than restating every field. No field
is required twice: the `scope` section names the intent and cites the `SCP`
ids and the question; the `states` section names each state, its
meaning and mover in a sentence, and the stage verdicts — the fields
(`scope.in[].what`, `states[].settled_by`, `lifecycle.stages`) live in the
manifest.

**Challenge sections** (must all appear; from C1–C12):

| Section | Content |
|---|---|
| `why-now` | Date/trigger and what happens if nothing ships (C2) |
| `kill-assumption` | `Fails if ___` with a threshold and the wrong behaviour of the shape; evidence status of the brief's main claim (C6) |
| `states` | Each state of the primary entity: what it means, who moves it, quoted from the brief or with the question that settled it (C8); then the lifecycle stages, each in / out / n/a with a reason (C9) |
| `budget` | The appetite: the total weeks the PM says the item is worth, and by when if the PM gives one (C10) |
| `scope` | The intent; in scope (`SCP-{nn}`, one line each); out of scope, each with why; later, each with why; the question that settled it (C12) |
| `assumptions` | Every fact a recommendation rested on that is `assumed` or unchecked, and the problem's evidence when it is not observed — carried into the PRD as assumptions |
| `adjacent` | Live PRD lines this initiative touches, quoted, with what happens to each (C5). "None" when no line is touched |
| `challenge` | Table C1–C12: verdict (settled / asked / parked), `Q{n}`, one line of evidence |
| `questions` | Each question asked, the options, the recommendation, and the PM's answer quoted |
| `manifest` | **Last section.** One fenced `json` block declaring every decision (§ Manifest). The prose above is for people; the manifest is what `prayog lint outline` validates. They must agree: `/run-readiness` judges a manifest that contradicts the prose |

`problem` carries the problem's evidence — how often, what it costs, the source
and its status — and what people do today (C11). `success-measure` names what
is counted, threshold, window, and where the count lands, and a guardrail (C7). Never invent a threshold: the PM gives it, or says "use your
number" in answer to a question.

### Manifest

Architecture: `prayog-skills/references/prompt-architecture.md` (decide →
declare → validate → judge); shared fields: `prayog-skills/references/manifest-core.md`;
vocabularies: `delivery-contract.yaml`. Shape:

```json
{
  "id": "<id>",
  "status": "complete",
  "read": ["brief", "docs/prd/<other-id>.md", ".prayog/programme.json"],
  "jobs": [
    {"name": "<job-a>", "actor": "<actor who benefits>"}
  ],
  "objective": {"outcome": "<what changes for the actor>", "measure": "<how it is counted>",
                "must_hold": [{"id": "OBJ-01", "line": "<what any shape must keep>"}],
                "first_release_must": ["SCP-01"], "may_flex": [],
                "serves": {"programme": "<as the intake's context states it, or not stated>", "jobs": ["<job-a>"]}},
  "shapes": [
    {"name": "<shape-a>", "jobs": ["<job-a>"], "verdict": "not-chosen"},
    {"name": "<shape-b>", "jobs": ["<job-a>"], "verdict": "chosen", "q": "Q2", "scope": ["SCP-01"]},
    {"name": "no-build", "jobs": [], "verdict": "not-chosen"}
  ],
  "adjacent": [
    {"prd": "<other-id>", "line": "quoted line", "effect": "reversed-in-part", "q": "Q3"}
  ],
  "exposures": [
    {"what": "<what someone sees or receives>", "who": "<who did not enter it>", "q": "Q4"}
  ],
  "data_flows": [
    {"data": "<what>", "to": "<where it goes>", "who_can_see": "<who>", "q": "Q4"}
  ],
  "problem": {"frequency": "<how often>", "cost": "<what each costs, to whom>", "source": "<where the numbers come from>",
              "evidence": "observed", "workaround": "<what people do today>", "settled_by": "brief"},
  "why_now": {"trigger": "<event or date, or empty when there is none>", "settled_by": "Q1"},
  "budget": {"weeks": 6, "by": "<optional: a date or event>", "q": "Q1"},
  "scope": {"intent": "<one line>", "q": "Q1",
            "in": [{"id": "SCP-01", "what": "<item>", "settled_by": "brief"}],
            "out": [{"what": "<item>", "why": "<why not this item>", "settled_by": "Q1"}],
            "later": [{"what": "<item>", "why": "<why it waits>", "settled_by": "Q1"}]},
  "states": [
    {"name": "<state>", "meaning": "<what is true in it>", "mover": "<who moves it in and out>", "settled_by": "Q5", "scope": ["SCP-01"]}
  ],
  "lifecycle": {"entity": "<primary entity>", "stages": {
    "create": {"scope": "in", "q": "Q5", "scp": ["SCP-01"]}, "change": {"scope": "out", "why": "<why>", "q": "Q5"},
    "retire": {"scope": "n/a", "why": "<why>"}, "dependency-lost": {"scope": "in", "q": "Q5", "scp": ["SCP-01"]}}},
  "thresholds": [
    {"for": "success", "value": "<count, threshold, window>", "q": "Q6"},
    {"for": "kill", "value": "<threshold, window>", "behaviour": "<what the shape does wrong if it fails>", "q": "Q6"},
    {"for": "guardrail", "value": "<what must not get worse, threshold, window>", "q": "Q6"}
  ],
  "assumptions": [
    {"fact": "<a fact a recommendation rested on>", "evidence": "assumed"}
  ],
  "parked": [
    {"check": "C6", "fact": "<a fact the PM cannot answer>", "who": "<role or party>", "by": "prd gate", "if_no": "<what happens>"}
  ],
  "challenge": {
    "C1": {"verdict": "settled"}, "C2": {"verdict": "settled"},
    "C3": {"verdict": "asked", "q": "Q2"}, "C4": {"verdict": "asked", "q": "Q4"},
    "C5": {"verdict": "asked", "q": "Q3"}, "C6": {"verdict": "asked", "q": "Q6"},
    "C7": {"verdict": "asked", "q": "Q6"}, "C8": {"verdict": "asked", "q": "Q5"},
    "C9": {"verdict": "asked", "q": "Q5"}, "C10": {"verdict": "asked", "q": "Q1"},
    "C11": {"verdict": "settled"}, "C12": {"verdict": "asked", "q": "Q1"}
  },
  "questions": [
    {"id": "Q2", "targets": ["C3"], "question": "…", "scenario": "…", "example": "…",
     "options": [
       {"id": "A", "text": "…", "pros": "…", "cons": "…"},
       {"id": "B", "text": "…", "pros": "…", "cons": "…"}
     ],
     "recommendation": "B — why", "rests_on": "<fact> [observed: <where>]; <fact> [assumed]",
     "answer": "B — the PM's words, or option B's full text", "answered_by": "owner"}
  ],
  "handoff": {"stage": "write-outline", "outcome": "pass"}
}
```

| Key | Values |
|---|---|
| `status` | `complete` / `questions-open` (pause only) |
| `handoff` | `{stage: write-outline, outcome}`: `pass` when complete; `needs-input` on a pause; never `next` (`bad-handoff`) |
| `read` | every file you read: `brief`, `docs/prd/*.md`, `docs/prd/<other-id>/{n}.md` (conflicts only), `.prayog/service-catalog*.yaml`, `.prayog/programme.json` |
| `jobs[]` | every job the brief asks for, each with the **actor** it serves. Two or more is a **bundle**: C1 is `asked` (the PM decides split or keep together) and at least one shape covers a strict subset of the jobs (`bundle-undecided`, `bundle-unsplit`) |
| `shapes[].jobs` | the job names the shape does; `[]` for no-build |
| `shapes[].verdict` | `chosen` / `not-chosen`; the chosen one names its `q`. A shape says what the actor gets, never the repos it touches (`repos-in-pm-lane`) |
| `adjacent[].effect` | `stands` / `reversed` / `reversed-in-part` / `amended` / `read-as` / `replaced`; anything but `stands` names its `q` |
| `exposures[]` | anything the shape lets someone see or send that they did not enter; each names its `q`. `[]` when none |
| `data_flows[]` | data the shape keeps or sends beyond the request; `to` is where it goes, in the team's words; each names its `q` (C4). `[]` when none |
| `thresholds[].for` | `success` (C7) / `kill` (C6); each names its `q` |
| `challenge.C*.verdict` | `settled` / `asked` / `parked`; `asked` names its `q` |
| `objective` | what the item is for, as `prayog-skills/references/objective.md` defines it: the parts it needs for the item's kind (`missing-objective`), every job served (`unserved-job`), its items in the scope (`objective-outside-scope`), the chosen shape covering `first_release_must` (`shape-short-of-objective`). From the intake's context, or the PM's answers; never yours |
| `questions[].targets` | what the question settles: check rows (`C1`–`C12`) and objective lines (`OBJ-{nn}`) (`bad-target`) |
| `questions[]` fields | `question`, `scenario`, `example` (the **Example to paste**), `options[]` (≥2, each `id`/`text`/`pros`/`cons`), `recommendation` (letter **and** why), `rests_on` (`<fact> [<status>]; …`, `question-message.md`), `answer`, `carried_from` (a reshape: `readiness Q<n>`, the readiness question it carries), `answered_by` — `owner`, or `acting` when the reply says it answers for the PM (`question-message.md` § Who answers; readiness then puts it to the PM in the decision packet); never `policy` (`unrecorded-policy`) |
| `questions[].context_gap`, `questions[].round`, `context_gaps` | a question the intake's context would have answered names the `context_gap` part and its challenge `round`; `context_gaps` counts them per round (`prayog-skills/references/question-message.md` § Context gaps; `bad-context-gap`, `bad-intake-cite`) |
| `problem` | C11: `frequency`, `cost`, `source`, `evidence` (`assumption_evidence`), `workaround`, `settled_by` (`brief`, a question id, or `parked`). Not `brief` → C11 asked. Evidence not `observed` → an `assumptions` entry with `of: problem` |
| `why_now` | C2: `trigger` (empty when there is none) and `settled_by`. No trigger → C2 asked; never `brief` (`unasked-owner-decision`) |
| `budget` | C10: the appetite — `weeks`, the total whole weeks the item is worth (`missing-budget`, `malformed-weeks`; never repos, `repos-in-pm-lane`); `calendar`, the ISO week range the PM gives it, and `by`, a date or event, only when the PM gives them (information only) — and the `q` that set it; always the PM's answer. No estimate is ever checked against it |
| `scope` | C12: `intent`; `in[]` (`id` `SCP-{nn}`, `what`, `settled_by`); `out[]` and `later[]` (`what`, `why`, `settled_by`); its `q` — asked, unless the brief names every item (`settled_by: brief`, no `q`). `out` names at least one item (`missing-scope`); a non-empty `later` is a phased scope |
| `shapes[].scope`, `states[].scope`, `lifecycle.stages.*.scp` | the `SCP` ids the chosen shape, each state and each stage `in` serve (`out-of-scope-item`) |
| `states[]` | C8: `name`, `meaning`, `mover`, `settled_by`. Not `brief` → C8 asked, or `parked` with C8 parked |
| `lifecycle` | C9: `entity` and every `lifecycle_stage` with `scope` (`stage_scope`); `in` / `out` names its `q`; `n/a` and `out` say `why`. A shape that keeps no durable entity writes `{"entity": null, "why": "…"}`: no stages, `states` is `[]`, C8 and C9 are `settled` (`state-without-entity`) |
| `thresholds[]` | `for` is `success` / `kill` / `guardrail` (`missing-guardrail`); the kill one names its `behaviour` (`kill-without-behaviour`) |
| `assumptions[]` | `fact`, `evidence` (`assumed` / `none`), optional `of`; no id (the PRD gives each its `ASM` id). Every `rests_on` fact that is not observed is here or in `parked` (`unrecorded-assumption`) |

Declare honestly: `stands` for a line you changed, or `[]` exposures for a
shape that exposes something, is the same failure as answering for the PM.

## Stamp

Write these fields on the outline (`delivery-contract.yaml` stamp.fields).
`skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-outline |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind, as triage recorded it (`workflow.yaml` `kinds`) |
| repo | the meta repo that holds the outline |
| role | product-manager |
| lane | pm (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Produce `docs/outline/{id}.md` only. Do not write the PRD.
2. Include every required section above. A missing section is a failed run;
   name the gap.
2a. Run C1–C12. A silently skipped check is a failed run. Copying the brief's
    solution into `job` without naming another shape is a failed run.
2b. Never put more than one question in a message.
2c. A parked check names who confirms, by when, and what happens if the
    answer is no (`parked-without-owner`).
2d. A must-ask trigger answered by you instead of the PM is a failed run
    (`unasked-owner-decision`). An `asked` row with no quoted PM answer is a failed
    run (`asked-without-answer`).
2e. Writing the outline before every question is answered (other than the
    `status: questions-open` pause) is a failed run
    (`outline-before-answers`).
2f. Reading outside § Read scope is a failed run (`borrowed-answer`).
2g. `prayog lint outline` must pass before you stop.
2h. **Turn discipline** (2b, 2e, the body in chat, no picker) is judged
    from the transcript by evals; `prayog lint outline` cannot see it. The
    manifest proves what was decided, not that it was asked one question
    per turn.
3. Labels later in the graph are only
   (`prd/*`, `spec/*`, `wave/*`, `release/*`, `rollout/*`, `closure/*`,
   `kind/*`, `attr/*`, `hold`).
4. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Collect Inputs. Follow § Sequence: run
C1–C12 from `references/challenge.md`, ask every must-ask question one per
turn, then write `docs/outline/{id}.md` with every required section and
Stamp, and run `prayog lint outline`. Stop; end the run (§ End of run).

**Agent.** Read this `SKILL.md` and do the same steps, same path, same stamp.
Do not invent a second outline path.
