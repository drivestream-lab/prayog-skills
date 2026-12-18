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

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Read** only what § Read scope allows, plus
   `prayog-skills/references/question-message.md`.
2. **Challenge.** Run C1–C12. List every check whose must-ask trigger fires,
   and quote the brief for every check it settles. Order the questions by the
   rounds in `references/challenge.md` (problem truth, the candidate shapes
   priced in repos, budget and scope; then the shape choice; then states,
   lifecycle and outcome), so the budget is set before the shape is chosen
   and the shape is chosen inside it. Group checks that one
   question can settle (e.g. C6 + C7 thresholds), within a round.
3. **Ask Q1 only** (`question-message.md` § Asking). In one turn:
   (a) **write the full body in your reply** as chat text (§ Body: heading
   `Q{id} — {title} · round {r}, {i} of {k}`, the question, When, the table with every
   option's pros and cons, the example, the recommendation and why) — the
   person never sees tool output, only your reply (`body-not-shown`);
   (b) **End your turn** — the person replies in chat with a letter or their own words.
   **Never call a question tool** (no picker) (`picker-call`) and **No tool call in a question turn** after
   the body (`tool-in-question-turn`). Never call a write tool in the same turn as a question
   (`outline-before-answers`).
4. **On each answer:** recap it in one sentence; then ask the next
   question **with the full body again**, exactly like Q1 — body in your
   reply, **End your turn**. Q2 and every later question carry the same full
   body as Q1 (`short-question`). **One question per turn**: never two questions in one message.
5. **Write** `docs/outline/{id}.md` only when every listed question has the
   PM's answer. Each `asked` row in `challenge` names its question; the
   `questions` section quotes the answer; the `manifest` declares it all.
6. **Gate.** Run `python3 prayog-skills/bin/prayog check write-outline {id}` and fix every finding. Then stop and end the run (§ End of run).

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

Read only: the brief, live PRDs `docs/prd/*.md`, and
`.prayog/service-catalog*.yaml`, `.prayog/programme.json`, plus this skill's references; on a reshape, also this item's
`docs/readiness/{id}/questions.md`. Never the
skills repo's `tests/`; run `prayog lint outline`, do not read its source to
learn the format — the shape is in § Manifest. You may open another initiative's in-flight
candidate (`docs/prd/{other}/*.md`) **only** to name a conflict in
`adjacent`. Never read other initiatives' outlines, readiness papers,
chat or agent transcripts, or earlier runs of this brief: an
earlier answer is not this PM's answer (`borrowed-answer`).

### Question message

Use `prayog-skills/references/question-message.md`
for **every** question — read it before Q1. Q2 and every later question
carry the same full body as Q1 (table with pros and cons, example,
recommendation and why); a shorter follow-up is a failed run
(`short-question`). **Never call a question tool** (no picker): the person replies in chat (`picker-call`).

## End of run

Follow `prayog-skills/references/next-step.md`: **one line** (never a
paragraph) saying what this run produced, then the next steps `prayog check`
printed after `PASS` (the lines from `Next for …`), **verbatim**. Never
improvise the next step, and never print a handoff or forge block in chat.

## Inputs

1. Initiative id (`{id}`). If missing, ask (`question-message.md` § Asking):
   options from what exists (the next free id in `docs/prd/` and
   `docs/outline/`, an id the brief names), with your recommendation. Do not
   invent a programme prefix.
2. Brief — notes, spoken ask, or a file the user points at.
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
| `outcome` | — | what changes for the actor |
| `non-goals` | `out-of-scope` | load-bearing exclusions |
| `success-measure` | — | what is counted, and the guardrail |

**The manifest is the checked copy.** `prayog lint outline` reads the
manifest, never the prose; the prose says it for people and cites the ids
(`SCP-01`, a state's name, `Q5`) rather than restating every field. No field
is required twice: the `scope` section names the intent and cites the `SCP`
ids, the fit and the question; the `states` section names each state, its
meaning and mover in a sentence, and the stage verdicts — the fields
(`scope.in[].what`, `states[].settled_by`, `lifecycle.stages`) live in the
manifest.

**Challenge sections** (must all appear; from C1–C12):

| Section | Content |
|---|---|
| `why-now` | Date/trigger and what happens if nothing ships (C2) |
| `kill-assumption` | `Fails if ___` with a threshold and the wrong behaviour of the shape; evidence status of the brief's main claim (C6) |
| `states` | Each state of the primary entity: what it means, who moves it, quoted from the brief or with the question that settled it (C8); then the lifecycle stages, each in / out / n/a with a reason (C9) |
| `budget` | Repos and waves the PM allows (C10) |
| `scope` | The intent; in scope (`SCP-{nn}`, one line each); out of scope, each with why; later, each with why; the fit (fits / phased / budget-raised) and the question that settled it (C12) |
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
  "shapes": [
    {"name": "<shape-a>", "jobs": ["<job-a>"], "repos": ["<repo-a>", "<repo-b>"], "verdict": "not-chosen"},
    {"name": "<shape-b>", "jobs": ["<job-a>"], "repos": ["<repo-a>"], "verdict": "chosen", "q": "Q2", "scope": ["SCP-01"]},
    {"name": "no-build", "jobs": [], "repos": [], "verdict": "not-chosen"}
  ],
  "adjacent": [
    {"prd": "<other-id>", "line": "quoted line", "effect": "reversed-in-part", "q": "Q3"}
  ],
  "exposures": [
    {"what": "<what someone sees or receives>", "who": "<who did not enter it>", "q": "Q4"}
  ],
  "data_flows": [
    {"data": "<what>", "to": "server-store", "who_can_see": "<who>", "q": "Q4"}
  ],
  "problem": {"frequency": "<how often>", "cost": "<what each costs, to whom>", "source": "<where the numbers come from>",
              "evidence": "observed", "workaround": "<what people do today>", "settled_by": "brief"},
  "why_now": {"trigger": "<event or date, or empty when there is none>", "settled_by": "Q1"},
  "budget": {"repos": 2, "waves": 1, "q": "Q1"},
  "scope": {"intent": "<one line>", "fit": "phased", "q": "Q1",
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
    {"id": "Q2", "checks": ["C3"], "question": "…", "scenario": "…", "example": "…",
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
| `handoff` | `{stage: write-outline, outcome, next}`: `pass` → `outline` when complete; `needs-input` → `stop` on a pause (`bad-handoff`) |
| `read` | every file you read: `brief`, `docs/prd/*.md`, `docs/prd/<other-id>/{n}.md` (conflicts only), `.prayog/service-catalog*.yaml`, `.prayog/programme.json` |
| `jobs[]` | every job the brief asks for, each with the **actor** it serves. Two or more is a **bundle**: C1 is `asked` (the PM decides split or keep together) and at least one shape covers a strict subset of the jobs (`bundle-undecided`, `bundle-unsplit`) |
| `shapes[].jobs` | the job names the shape does; `[]` for no-build |
| `shapes[].repos` | the programme's service repos (`.prayog/programme.json`) the shape touches, listed in round 1 to price the budget (`unpriced-shape`; `[]` only for no-build). The chosen shape fits the budget unless the fit is `budget-raised` (`shape-over-budget`). A repo the setup has not created yet may be named (build waits on the setup); the chosen shape never names an archived repo (`archived-repo`) or an external one (`external-repo`). |
| `shapes[].verdict` | `chosen` / `not-chosen`; the chosen one names its `q` |
| `adjacent[].effect` | `stands` / `reversed` / `reversed-in-part` / `amended` / `read-as` / `replaced`; anything but `stands` names its `q` |
| `exposures[]` | anything the shape lets someone see or send that they did not enter; each names its `q`. `[]` when none |
| `data_flows[]` | data the shape keeps or sends beyond the request; `to` is `client-storage` / `server-store` / `log` / `url` / `message` / `third-party` / `other-repo`; each names its `q` (C4). `[]` when none |
| `thresholds[].for` | `success` (C7) / `kill` (C6); each names its `q` |
| `challenge.C*.verdict` | `settled` / `asked` / `parked`; `asked` names its `q` |
| `questions[].checks` | the C-checks this question settles |
| `questions[]` fields | `question`, `scenario`, `example` (the **Example to paste**), `options[]` (≥2, each `id`/`text`/`pros`/`cons`), `recommendation` (letter **and** why), `rests_on` (`<fact> [<status>]; …`, `question-message.md`), `answer`, `carried_from` (a reshape: `readiness Q<n>`, the readiness question it carries), `answered_by` — `owner`, or `acting` when the reply says it answers for the PM (`question-message.md` § Who answers; readiness then puts it to the PM in the decision packet); never `policy` (`unrecorded-policy`) |
| `problem` | C11: `frequency`, `cost`, `source`, `evidence` (`assumption_evidence`), `workaround`, `settled_by` (`brief`, a question id, or `parked`). Not `brief` → C11 asked. Evidence not `observed` → an `assumptions` entry with `of: problem` |
| `why_now` | C2: `trigger` (empty when there is none) and `settled_by`. No trigger → C2 asked; never `brief` (`unasked-owner-decision`) |
| `budget` | C10: `repos` and `waves` (each ≥ 1) and the `q` that set them (`missing-budget`); with one service repo in `.prayog/programme.json`, `repos: 1, waves: 1, settled_by: catalogue` and no question |
| `scope` | C12: `intent`; `in[]` (`id` `SCP-{nn}`, `what`, `settled_by`); `out[]` and `later[]` (`what`, `why`, `settled_by`); `fit` (`scope_fit`) and its `q` — asked, unless the brief names every item and the job fits (`settled_by: brief`, `fit: fits`, no `q`). `out` names at least one item; `phased` defers at least one `later` item (`missing-scope`). `budget-raised` is decided in a question that also lists C10 (`budget-grown-unasked`) |
| `shapes[].scope`, `states[].scope`, `lifecycle.stages.*.scp` | the `SCP` ids the chosen shape, each state and each stage `in` serve (`out-of-scope-item`) |
| `states[]` | C8: `name`, `meaning`, `mover`, `settled_by`. Not `brief` → C8 asked, or `parked` with C8 parked |
| `lifecycle` | C9: `entity` and every `lifecycle_stage` with `scope` (`stage_scope`); `in` / `out` names its `q`; `n/a` and `out` say `why`. A shape that keeps no durable entity writes `{"entity": null, "why": "…"}`: no stages, `states` is `[]`, C8 and C9 are `settled` (`state-without-entity`) |
| `thresholds[]` | `for` is `success` / `kill` / `guardrail` (`missing-guardrail`); the kill one names its `behaviour` (`kill-without-behaviour`) |
| `assumptions[]` | `fact`, `evidence` (`assumed` / `none`), optional `of`. Every `rests_on` fact that is not observed is here or in `parked` (`unrecorded-assumption`) |

Declare honestly: `stands` for a line you changed, or `[]` exposures for a
shape that exposes something, is the same failure as answering for the PM.

## Stamp

Write these fields on the outline (`delivery-contract.yaml` stamp.fields).
`skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-outline |
| skill-version | 3.0.0-rc.9.1 |
| kind | the item's kind, as triage recorded it (contract `kind_graphs`) |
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
