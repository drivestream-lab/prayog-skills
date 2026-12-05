# Stuck and how to unblock (spec lane; later lanes add their rows)

Every stuck state is detectable from the files, has a named owner, and has a
one-line way out. `walk_check.py --lane spec` names the state and prints the
`Unblock:` line; the run's `Next:` line names the same owner and action.

| State | Detected by | Owner | Unblock |
|---|---|---|---|
| **no approved PRD** | no `docs/grounding/{id}/prd.md`; `ungrounded-prd` | product-manager, tech-lead | merge the PRD on meta, or give `/ground-prd` the merged pull request |
| **waiting on the PM** | `needs-input`; an empty blocking `answer` in `docs/grounding/{id}/questions.md` | product-manager | answer, then re-run `/ground-prd` — it resumes at the first unanswered question |
| **the PRD must change first** | outcome `prd-findings` | product-manager (meta repo) | `/write-prd revise-live`, then `/ground-prd` here |
| **the PRD changed after grounding** | `stale-prd` | tech-lead | re-run `/ground-prd`, then the lane from there |
| **waiting on the tech lead** | an empty blocking `answer` in `docs/spec/{id}/questions.md` | tech-lead | answer, then re-run `/write-spec` — it resumes |
| **the review loop does not converge** | `round` at the cap with findings | tech-lead (accepted risks: + design-decider) | the escalation question (`escalation.md`): accept / extend once / upstream / stop |
| **a product decision in the spec** | review `back-to-pm` | product-manager | `/write-prd revise-live`, then `/ground-prd` |
| **a finding the agent cannot fix** | the same lint finding in two runs | tech-lead | make it an engineering item with a decision, or fix the repo |
| **the gate refuses** | `spec_gate.py` REFUSE lines | design-decider, tech-lead | each refusal names its fix |
| **the other repo is not aligned** | the walk record's counterparts: not grounded, or on a different PRD version | both tech-leads | ground the counterpart on the same PRD version before either spec gate |
| **a session ended mid-interview** | answered questions in the log, some unanswered | whoever re-runs | re-run the skill — it resumes at the first unanswered question, never asking again |
