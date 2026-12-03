# Prompt architecture and evaluation strategy

Every prayog v3 skill is built the same way, so that capable models and
runtimes (Opus in Claude Code or Cursor, grok in Cursor, …) give the person
near-identical behaviour: the same stops, the same questions, the same files,
the same gates. The PM lane is the pilot; every downstream lane follows it.

## Four layers

| Layer | Who | Does | Never does |
|---|---|---|---|
| **Decide** | The authoring agent, guided by the prompt | The thinking: challenge, options, recommendation; asks the person for the decisions that are theirs | Decide what belongs to the person |
| **Declare** | The authoring agent | Writes its decisions into a **manifest** (one fenced `json` block, closed vocabularies) next to the human prose | Leave a decision only in prose |
| **Validate** | A stdlib script the prompt tells the agent to run | Structural checks on the manifest: keys present, values in vocabulary, references resolve, every must-ask trigger has an answered question, gate status | Judge meaning by matching words (no regex over prose; regex is only parsing plumbing) |
| **Judge** | An independent agent with a rubric (e.g. `/run-readiness`; the eval grader) | Whether the manifest is honest against the prose, and whether the content is good (outcome-based success, a real why, …), with id + quote evidence | Re-author the artifact |

## Prompt rules (Decide)

A skill prompt makes behaviour concrete, so model habits have no room:

1. **Fixed sequence**: numbered steps, including where to end the turn.
   "Stop and ask" is a step, not advice.
2. **Must-ask triggers**: which decisions always go to the person, read from
   the manifest's fields, not from the agent's sense of what is obvious.
3. **One message template** for questions (scenario, A/B/C with pros and
   cons, recommendation and why, "I'll wait"), written into the skill.
4. **Read scope**: what the agent may read. Earlier runs, other initiatives'
   working papers and transcripts are out of scope.
5. **Run the validator** before stopping, and fix every finding.

## Manifest rules (Declare)

- One fenced `json` block under `## manifest`, at the end of the artifact.
- Closed vocabularies for every value a rule depends on (e.g. adjacent
  `effect`: `stands` / `reversed` / `reversed-in-part` / `amended` /
  `read-as` / `replaced`).
- Every person-owned decision points to the question that settled it
  (`"q": "Q2"`), and every question carries the person's answer.
- The agent declares what it read (`"read": [...]`); evals compare that with
  the transcript.

## Validator rules (Validate)

- Python stdlib, `json.loads` on the manifest. Exit 1 on any finding.
- Each rule is a lookup over manifest fields, with a named finding code.
- Each rule has a negative fixture in `tests/fixtures/` and a `prove.sh`
  check. Checks only gain.
- Gates (`/sign-gate`, promote, the next skill's input gate) refuse on a
  failing validator.

## Judge rules (Judge)

- A rubric with ids (e.g. R1–R15, V1–V6), every verdict with id + quote.
- **Manifest honesty** is a rubric row: a manifest that says `stands` for a
  line the prose reverses, or an empty `exposures` for a shape that exposes
  data, is a Critical finding.
- Phase 4 evals run the same skill and brief across models and runtimes and
  score both the artifact and the turn trace (stopped at Q1? which questions?
  manifest valid? read scope kept?) as a parity matrix.

## PM lane (pilot, complete)

| Skill | Declares | Validator | Judged by |
|---|---|---|---|
| `/write-outline` | outline manifest: shapes, adjacent, exposures, thresholds, parked, challenge, questions | `outline_lint.py` | `/run-readiness` V2 / H1 (carried into the PRD) |
| `/write-prd` | PRD manifest: id graph, negative paths, success, nfr, adjacent, exposures, assumptions, decisions, promote | `prd_lint.py` | `/run-readiness` R / V / H1 |
| `/run-readiness` | report manifest: rows with quotes, red team, recommend | `readiness_lint.py` (+ `questions_lint.py`) — recomputes handover and the next step | the PM at promote; Phase 4 evals |
| `/sign-gate` prd | — (reads the manifests) | `prd_gate.py` — refusals and drop paths | — |

Shared modules: `references/question-message.md` (every question),
this file. Downstream lanes follow the same four layers.
