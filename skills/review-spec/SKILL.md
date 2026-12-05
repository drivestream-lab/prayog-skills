---
name: review-spec
description: >-
  Judge this service's spec package — spec, work-manifest, ADRs and test
  cases — against the grounding and the live PRD, row by row with
  verbatim quotes, in a fresh context. Writes docs/spec/{id}/review.md and
  recommends pass, findings or back-to-pm. Use after write-tests, before the
  spec gate. One skill for a person and an agent.
disable-model-invocation: true
---

# Review spec

## Job

A tech lead **who did not write this spec** judges the spec package **as
written**, not as remembered. Rows S1–S10 in
[references/spec-checks.md](references/spec-checks.md) are scored with a
verbatim quote each; the next step is derived from the rows. The judge does
not fix the spec, does not write tests, and does not decide product
questions: an engineering gap goes back to `/write-spec`; a product item goes
back to the PM.

Output (contract path, walk-time, dropped at the spec gate):

- **spec-review** → `docs/spec/{id}/review.md`, also posted on the spec pull
  request (evidence off-tree)

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Fresh context, not the author.** A judge that drafted the work grades
   its memory, not the files. If this chat wrote the spec or the test cases,
   launch the judge as a **sub-agent** when the runtime can, with exactly this
   brief and nothing else — no summary, no reasons, no view of the package:
   `Run /review-spec {id}. Read only the files your read scope allows; you
   have no other context.` Otherwise end with `Next: /review-spec {id} — in a
   new chat`. Record `judge {mode: new-chat | sub-agent, brief}` in the
   manifest (`leaked-brief`).
2. **Gate.** `spec_lint.py` on `docs/spec/{id}/spec.md` and `tests_lint.py`
   on `docs/spec/{id}/test-cases.md` must pass; otherwise the outcome is
   `findings` with the lint findings as reasons — do not score rows.
3. **Read** only what § Read scope allows: the package, the grounding, the
   live PRD, and the code the package names.
4. **Ledger** (`prayog-skills/references/escalation.md`). The spec, the
   test cases and this review are on the same `round`. From the previous
   `review.md`, copy `history` forward and add last round's entry; **carry**
   every row that failed last round — `resolved` with a quote of the fix, or
   `still-open`.
5. **Score S1–S10.** For each row: `PASS`, `FAIL` or `N/A`, a **verbatim
   quote** from a package file that the verdict rests on, and the severity.
   Check each claim against the code and the grounding, not against the
   spec's own description of itself.
6. **Recommend** the action the rows derive (§ Next step), with numbered
   reasons, each citing its row.
7. **At the cap**, when the rows would send the spec round again
   (`round` ≥ the workflow's `loop.max-rounds`, plus one extension if one
   was granted): do not loop. **Ask** the tech lead the escalation question
   (`prayog-skills/references/question-message.md` § Asking): options accept /
   extend once / upstream / stop from `escalation.md`, recommendation from
   the facts there. Write the full body in your reply (the person never
   sees tool output), pipe the same body to `python3
   prayog-skills/scripts/ask.py check`, call the question tool with the payload it prints —
   the picker lists only the choices and the recommended one (`fat-picker`) — and
   **End your turn**. On
   the answer, record `escalation`; the action follows the choice
   (`unescalated-exhaustion`).
8. **Write** `docs/spec/{id}/review.md` with its `## manifest` (§ Manifest).
9. **Validate.** Run `python3 prayog-skills/scripts/review_lint.py
   docs/spec/{id}/review.md` and fix every finding. Then stop and end the
   run (§ End of run); on `pass` the forge baton follows the NEXT block.

### Read scope

Read only: `docs/spec/{id}/` (spec, work-manifest, test cases), the ADR files the
spec names, `docs/grounding/{id}/` (with the PRD snapshot), and the
files under `source_roots` and `tests/` that the package names. Never other
initiatives' papers, chat or agent transcripts — including the
session that wrote this spec — or the skills repo's `tests/`
(`borrowed-answer`). Declare every file read in the manifest `read` list.

## Next step

`review_lint.py` derives it from the rows; declare the same one.

| Rows | `recommend.action` | Outcome → next |
|---|---|---|
| S10 `FAIL` | `back-to-pm` | `product` → the PM runs `/write-prd` revise-live, then `/ground-prd` again |
| any other `critical` `FAIL` | `findings` | `findings` → `/write-spec` |
| otherwise | `pass` | `pass` → the spec pull request |

## End of run

Follow `prayog-skills/references/next-step.md`: one line saying what this
run produced, then the `Next:` (and any `Also:` / `Notes:`) lines that
`review_lint.py` printed after `PASS`, **verbatim**. Never improvise the next step.

At a pass, the forge baton follows for an orchestrator, every placeholder
filled (the real ADR paths, never a literal `{adr_dir}`).

## Manifest

`review.md` has the sections `summary`, `rows`, `recommendation` and
`manifest`; the manifest is one fenced `json` block:

```json
{
  "spec": "docs/spec/<id>/spec.md",
  "read": ["docs/spec/<id>/spec.md", "docs/spec/<id>/manifest.yaml"],
  "rows": {
    "S1": {"verdict": "PASS", "quote": "<verbatim text from a package file>",
           "source": "docs/spec/<id>/spec.md", "severity": "none"},
    "S4": {"verdict": "PASS", "quote": "<…>", "source": "<…>", "severity": "none",
           "covers": ["SDC-01", "SDC-02"]}
  },
  "recommend": {"action": "pass", "reasons": [{"id": "1", "text": "S1 … (the row it comes from)"}]},
  "judge": {"mode": "new-chat"},
  "round": 2,
  "history": [{"round": 1, "action": "findings", "failed": ["S8"]}],
  "carried": [{"row": "S8", "status": "resolved", "quote": "<the fix, verbatim>"}],
  "escalation": null,
  "handoff": {"stage": "review-spec", "outcome": "pass", "next": "spec-pr-action"}
}
```

| Key | Rule |
|---|---|
| `rows` | S1–S10, each with a contract `row_verdict`, a `quote` that occurs verbatim in its `source` file, and a contract `severity`: `none` for `PASS` / `N/A`, `should-fix` or `critical` for `FAIL`; S1, S7 and S10 `FAIL`s are `critical`. S4 `covers` every decision id (`unscored-decision`) |
| `recommend` | `action` is a contract `review_action`, as derived; numbered `reasons`, each citing a row |
| `round`, `history`, `carried` | the round ledger (`escalation.md`): same round as the spec and test cases (`round-mismatch`); every earlier round kept (`lost-history`); every finding of last round carried (`dropped-finding`) |
| `escalation` | at the cap: `{q, choice, why, accepted?, extra_rounds?}` — `accept` lists every open critical row with its risk (`uncovered-risk`); `extend` once (`second-extension`); the action follows the choice: accept → `pass`, extend → `findings`, upstream → `back-to-pm`, stop → `stop` |
| `judge` | `mode` is a contract `judge_mode`; a `sub-agent` carries exactly the fixed brief of § Sequence step 1 (`leaked-brief`) |
| `handoff` | `outcome` from the contract `handoff.review_outcome`; `next` from the workflow |

### LEARN clerk (walk-time)

When the spec is **revised** after this review, append one row to
`docs/records/{id}/learnings.yaml`. `human-artifact` is required (a review
comment or `spec/revised`). `skill` is `write-spec` (the producer), not this
reviewer. The producing skill does not grade itself.

### Forge baton (pass)

Emit `handoff.forge`. The pull request body is evidence off-tree; post
`review.md` as its first comment.

```yaml
handoff:
  contract: sdd-delivery/v3
  stage: review-spec
  outcome: pass
  artifact:
    path: docs/spec/{id}/spec.md
  next_candidates:
    - spec-pr-action
  human_checkpoint: true
  external_action: true
  forge:
    action: open_draft_pr
    draft: false
    apply_labels: [spec/revised]
    title: "spec: {id}"
    body-from: docs/spec/{id}/spec.md
    comment-from: docs/spec/{id}/review.md
    includable:
      - docs/spec/{id}/
      - "{adr_dir}/adr-{nnnn}-{slug}.md"   # each ADR this spec names, as a real path
```

If this review names reviewers, read **REVIEWERS from the base branch
(`develop`)**, never from the pull request under review. Consume REVIEWERS
and generated CODEOWNERS; do not author them.

## Stamp

Write these fields on `review.md`. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-spec |
| skill-version | 3.0.0-rc.7 |
| profile | mandate or github |
| kind | initiative (or the recorded kind) |
| repo | `owner/name` of this service repo |
| role | tech-lead |
| lane | spec (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |

## NON-NEGOTIABLE

1. Fresh context and not the spec's author; never the session that wrote
   the package.
2. Every row S1–S10 scored with a verbatim quote (`unquoted-verdict`).
3. The next step is derived, not chosen (`wrong-next-step`).
4. Do not implement, edit the spec or tests, or merge.
5. Do not decide product items; S10 sends them to the PM.
6. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md` in a new session in the service repo.
Follow § Sequence.

**Agent.** Same steps, same paths, same stamp — in a fresh context.

## Enforcement profiles

Works in both `mandate` and `github`. The review is a repo file while the
item is open and a pull-request comment after.
