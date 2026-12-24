# Prompt architecture

Every prayog v3 skill is built the same way, so that capable models and
runtimes (Opus in Claude Code or Cursor, grok in Cursor, …) give the person
near-identical behaviour: the same stops, the same questions, the same files,
the same gates.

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
3. **One way to ask**: every question is asked as
   [question-message.md](question-message.md) § Asking defines; the skill
   cites it and adds only its own log, kinds and fields.
4. **Read scope**: what the agent may read. Earlier runs, other initiatives'
   working papers and transcripts are out of scope.
5. **Run the validator** before stopping, and fix every finding.

## Manifest rules (Declare)

- One fenced `json` block under `## manifest`, at the end of the artifact.
- Closed vocabularies for every value a rule depends on (e.g. adjacent
  `effect`: `stands` / `reversed` / `reversed-in-part` / `amended` /
  `read-as` / `replaced`).
- **The manifest is the checked copy.** Validators read the manifest only;
  the prose says it for people and cites the ids (`SCP-01`, `STA-02`, `Q5`).
  No field is required in prose and manifest both, and a section is required
  under one heading (an alias is accepted in its place, never demanded too).
- Every person-owned decision points to the question that settled it
  (`"q": "Q2"`), and every question carries the person's answer.
- The agent declares what it read (`"read": [...]`); evals compare that with
  the transcript.

## Validator rules (Validate)

- Python stdlib, `json.loads` on the manifest. Exit 1 on any finding.
- Each rule is a lookup over manifest fields, with a named finding code.
- Each rule has a negative fixture in `tests/fixtures/` and a test that
  proves it fails (`tests/test_cli_cases.py`). Checks only gain.
- Gates (`prayog check <gate>`, promote, the next skill's input gate) refuse on a
  failing validator.

## Judge rules (Judge)

- A rubric with ids (e.g. R1–R18, V1–V5), every verdict with id + quote.
- **Independent context.** The judge runs in a fresh chat, session or
  sub-agent with only the artifacts — never in the conversation that
  authored them. Same-context judging grades the author's memory, not the
  document.
- **One paper, one stage.** A judge judges one paper at the workflow stage it
  is in (`workflow.yaml` `stage`), and each stage is its own loop with its own
  round cap. A judge never compares papers and never writes a rival: a rival
  is its own author's, attacking in another context
  ([judge-context.md](judge-context.md)), and a comparison is a step of its
  own. In the PM lane: `/write-prd` → `/write-prd-red` → `/evaluate-prd` →
  promote → `/resolve-decisions` → readiness on the promoted PRD → fold → the
  pull request; a major judgement of the promoted PRD returns it to
  candidate 1. The solution lane is the same walk: `/write-solution` →
  `/write-solution-red` → `/evaluate-solution` → promote → `/resolve-solution`
  → `/review-solution` on the promoted solution → fold → the pull request.
  The spec lane ends at `/review-spec` → `/resolve-spec` (the owner closes
  everything still open, [assumptions.md](assumptions.md)) → the pull request.
- **Turn discipline** ([question-message.md](question-message.md) § Asking)
  is visible only in the transcript; validators
  cannot check it. Evals score it from the turn trace.
- **Manifest honesty** is a rubric row: a manifest that says `stands` for a
  line the prose reverses, or an empty `exposures` for a shape that exposes
  data, is a Critical finding.
- Evals (`evals/`, harness `tools/eval/`) run the same skill and brief across models and runtimes and
  score both the artifact and the turn trace (stopped at Q1? which questions?
  manifest valid? read scope kept?) as a parity matrix.

## Lanes and ownership

A **lane** is a persona-scoped set of skills — `pm`, `solution`, `contract`, `spec`,
`plan`, `ux` (provisioned), `build`, `integrate` — plus the cross-lane `ops` and `forge`
skills. Personas are the contract's existing `roles`.
`delivery-contract.yaml` is the single source for:

- `lanes` — personas, skills and the judge of each lane;
- `decision_kinds` — which persona owns each kind of decision and whether the
  owner must always be asked (`ask: always`) or only when the judge finds the
  lane's proposal wrong (`ask: on-fail`);
- `manifest` — the shared manifest vocabularies;
- `handoff` — the envelope every manifest ends with;
- `steps` — every step's lane, validator, what it consumes and produces, and its outcomes.

`workflow.yaml` holds only the order of the steps. Validators read all of it
from `delivery-contract.lock.json` (generated by `tools/gen_contract_lock.py`;
prove fails on a stale lock), through `prayog/manifest/` (`pm`). A decision
made by a persona that does not own it is `unasked-owner-decision` in every
lane. Shared manifest fields: [manifest-core.md](manifest-core.md).

## Product-free prompts

**Generic prompts, contextual artifacts.** Four rules:
(1) prompts hold rules, contract vocabulary, structure and placeholders —
never a scenario from a product or a walk; (2) everything a person reads —
a question's scenario, example, options and recommendation, an ADR's context
and options, a review finding, a test case — is built from **this**
initiative's PRD, grounding and spec, and **cites** them (PRD or spec ids,
repo paths), so the engineer can answer it without guessing
(`uncontextual-question`, `uncontextual-adr`); (3) prompts assume no stack and
no forge — the interface kind comes from the spec, the stack from the repo's
profile and build manifest, forge commands from
`references/forge-reads.md` (`tests/tech-terms.txt`); (4) the judge fails
what does not cite this initiative.

Skill prompts describe **the lane**, never a product — and carry **no
hardcoded examples**. Allowed in a prompt: rules, the contract's vocabulary
(decision kinds, data destinations, negative-path categories), structural
examples (ids, checks), and placeholders (`<actor>`, `<item>`, `<role>`). Not
allowed: any scenario, actor, behaviour or value taken from a product or a
walk, however generic it sounds. Where an example helps, the prompt tells the
model to **build it from this initiative's brief, outline or PRD**; examples
belong in the generated artifacts, not in the prompts.
`tests/walk-flavour-terms.txt` lists walk-derived scenario terms the guard
refuses in prompts; it grows after every walk.

Product facts — names,
shapes, ids, repos, organisations, domain nouns — live only in the
programme's repos (`docs/`, `.prayog/`). Examples in prompts use placeholders
(`<shape-a>`, `<service-a>`, `INIT-XXX-001`) and, where a concrete example
helps, more than one domain, so no single product anchors the model.
`tools/prove_product_free.py` fails any prompt that contains a term from
`tests/product-terms.txt` or a real initiative id; each lane adds the product
nouns its walks used to that list.

Domain concerns are modelled generically: `data_flows` (where data goes,
who can see it, retention, basis) and `untrusted_input` (what is rendered,
stored or forwarded, and its handling) cover a web page, an API, a job or a
pipeline alike.

## Lanes in the contract

Which skills each lane runs, who runs them and which skill judges them are the
contract's `lanes` (`delivery-contract.yaml`); each step's validator is its
`steps.<step>.validator` in the contract, and each gate's script is `gates.<g>.script`
([gate-script.md](gate-script.md)). `bin/prayog check <step-or-gate> <id>` runs
exactly that validator, so a person and an agent get the same verdict.

Shared modules, cited by path from every lane:
[ids.md](ids.md) (every id prefix, generated from the contract's `ids`; ids
carry their name on first mention), [question-message.md](question-message.md)
(every request for input, and resuming at the first unanswered question),
[next-step.md](next-step.md) (how every run ends),
[decision-packet.md](decision-packet.md) (the owner's decisions answered for them, in one place before the gate),
[escalation.md](escalation.md) (round ledger, loop caps and the way out of an
exhausted loop, the gate's cap, and accepted rows as the gate's second key),
[sources.md](sources.md) (what a step records about its upstream, and its callouts),
[stop.md](stop.md) (the stop comment, record and resume),
[code-access.md](code-access.md) (how a skill reads the programme's code, and records the source),
[judge-context.md](judge-context.md) (a judge runs in another context than the author's),
[forge-reads.md](forge-reads.md) (forge commands), and this file.

**Ending a run.** Every skill ends as [next-step.md](next-step.md) § End
defines, and cites it.

**Service lanes read a snapshot.** On each impacted service repo once its contracts are signed,
`/ground-solution` takes the signed solution from a solution-design clone beside the repo **or**
from the merged solution pull request and writes a read-only snapshot,
`docs/grounding/{id}/solution.md`; every later step grounds on that snapshot, and reads the PRD
on meta. The repo's
ADR folder (`adr_dir`) comes from its profile through the lock; its tests live where the team keeps them; its code is read
anywhere in the repo, never another item's papers or the harness (`borrowed-answer`).
Engineering decisions stay in the lane: only items routed `product` or
`domain` go to the PM. ADRs follow MADR 4.0
(`skills/write-spec/references/adr.md`).
