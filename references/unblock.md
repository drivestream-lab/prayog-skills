# Stuck and how to unblock (spec and integrate lanes; later lanes add their rows)

Every stuck state is detectable from the files, has a named owner, and has a
one-line way out. `walk_check.py spec {id}` names the state and prints the
`Unblock:` line; the run's `Next:` line names the same owner and action.

| State | Detected by | Owner | Unblock |
|---|---|---|---|
| **no approved PRD** | no `docs/grounding/{id}/prd.md`; `ungrounded-prd` | product-manager, tech-lead | merge the PRD on meta, or give `/ground-prd` the merged pull request |
| **waiting on the PM** | `needs-input`; an empty blocking `answer` in `docs/grounding/{id}/questions.md` | product-manager | re-run `/ground-prd` — it asks the open questions in chat, one per turn, from the first unanswered |
| **the PRD must change first** | outcome `prd-findings` | product-manager (meta repo) | `/write-prd revise-live`, then `/ground-prd` here |
| **the PRD changed after grounding** | `stale-prd` | tech-lead | re-run `/ground-prd`, then the lane from there |
| **waiting on the tech lead** | an empty blocking `answer` in `docs/spec/{id}/questions.md` | tech-lead | re-run `/write-spec` — it asks the open questions in chat, one per turn |
| **the review loop does not converge** | `round` at the cap with findings | tech-lead (accepted risks: + design-decider) | the escalation question (`escalation.md`): accept / extend once / upstream / stop |
| **a product decision in the spec** | review `back-to-pm` | product-manager | `/write-prd revise-live`, then `/ground-prd` |
| **a finding the agent cannot fix** | the same lint finding in two runs | tech-lead | make it an engineering item with a decision, or fix the repo |
| **the gate refuses** | `spec_gate.py` REFUSE lines | design-decider, tech-lead | each refusal names its fix |
| **the other repo is not aligned** | the walk record's counterparts: not grounded, or on a different PRD version | both tech-leads | ground the counterpart on the same PRD version before either spec gate |
| **a session ended mid-interview** | answered questions in the log, some unanswered | whoever re-runs | re-run the skill — it resumes at the first unanswered question, never asking again |
| **a mid-build discovery waits on its owner** | an unanswered `spec-change`, `blocked` or `reclassify` question in a task record; `open-escalation` | the kind's owner (the stop comment mentions its decider team) | the owner answers in person (`answered-by: owner`); a spec-change reopens the spec lane; then re-run `/close-wave` |
| **a wave task merged unverified** | `unverified-task` in `closeout_lint` | the verifiers team | verify the task (or record who did), then re-run `/close-wave` |
| **a requirement has no task pull request** | `untraced-req` | tech-lead | trace it, or raise a `spec-change` when no task implements it |
| **the integrate pull request is from the feature branch** | `feature-head` | whoever opened the integrate pull request | cut `{kind}/{id}-integrate` from the tip of `feature/{id}`, push it, open the integrate pull request from it (close the old one) |
| **the integrate branch is behind** | `integrate-behind` (integrate gate drift guard) | whoever opened the integrate pull request | merge the integration branch into `{kind}/{id}-integrate` (never into `feature/{id}`, which takes task and closeout pull requests only), push, re-run `check.py integrate {id}` |
| **a later change reached the feature branch** | `feature-not-contained` (`gates.integrate.contains`) | whoever opened the integrate pull request | merge `feature/{id}` into `{kind}/{id}-integrate`, push, re-run `check.py integrate {id}` |
| **a wave has no closeout** | `missing-closeout` | tech-lead | `/close-wave {id}` for that wave |
| **merged without its gate** | `missing-receipt` / `bypassed-receipt` (`receipt.py`) | the gate's decider team | `/sign-gate <gate> {id} --repair` |
