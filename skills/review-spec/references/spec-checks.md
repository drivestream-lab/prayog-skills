# Spec review rows

`/review-spec` scores every row for the spec package: `spec.md`, the
work-manifest, the ADRs and `test-cases.md`, against the grounding
and the live PRD. Each row gets `PASS`, `FAIL` or `N/A`, a **verbatim quote**
from one of those files (copied, not paraphrased — `review_lint.py` checks
it occurs), and a severity. Build every finding from **this** package; this
file states rules only.

| Row | Check | A FAIL looks like |
|---|---|---|
| **S1 Traceability is real** | For each in-scope REQ, the behaviour, the tasks and the tests together do what the REQ says — not just carry its id. | A REQ whose task builds something else, or whose test checks a neighbour |
| **S2 Grounding holds** | Behaviour and interfaces agree with the as-built evidence; nothing assumes code that does not exist; out ids stay out. | A task modifying a function the grounding never found; a REQ quietly widened |
| **S3 Interfaces** | Every provided or consumed contract has operation, request and response shape, errors and versioning, and agrees with the PRD contract and the other side. | An error case missing; a field the consumer cannot get |
| **S4 Decisions and ADR honesty** | **Every** decision is scored (the row's `covers` lists every `SD-nn`). Each `adr-required` decision names a real difference in system behaviour between its options, grounded in the code; nothing local and reversible is dressed up as an ADR; nothing hard to reverse — security, personal data, a contract with another service, store authority — is played down to `tdd-only`; each `deferred-with-default` has an observable trigger. | Options that behave the same at run time; a shared-secret callback or a store of personal data recorded as `tdd-only`; a trigger nobody can observe |
| **S5 Cases assert behaviour** | Each test case, turned into a test, would fail if its behaviour were missing: its `then` is an observable outcome at the boundary; the negative paths the spec names have cases. | A case whose `then` holds whatever the code does; a refusal path with no case |
| **S6 Data** | Ownership, lifetime, migrations and retention match the PRD's data flows; nothing kept longer or wider than the PRD allows. | A new store the PRD did not declare |
| **S7 Waves are buildable** | Dependencies and order let each wave be built and proved on its own; proofs are runnable commands. | A wave-1 task needing wave-2 output |
| **S8 Tasks are self-contained** | A builder loading only a task's context can do it: files complete, sections and paths sufficient. | A task touching a module its context omits |
| **S9 Manifest honesty** | The spec prose, its manifest, the work-manifest and `test-cases.md` agree. | A decision in the prose missing from the manifest |
| **S10 Product boundary** | No decision changes what a user sees beyond the PRD; every product item is the PM's. | An ADR choosing user-visible wording or limits |

## Severity and next step

| Severity | Meaning |
|---|---|
| `critical` | The build would go wrong or a PRD promise would break. Blocks the spec gate. |
| `should-fix` | Worth fixing; the build can proceed. Listed for the builder. |
| `none` | `PASS` or `N/A`. |

`review_lint.py` derives the next step from the rows:

| Rows | `recommend.action` | Outcome → next |
|---|---|---|
| S10 `FAIL` | `back-to-pm` | `product` → `/write-prd` revise-live on meta, then `/ground-prd` again |
| any other `critical` `FAIL` | `findings` | `findings` → `/write-spec` |
| otherwise | `pass` | `pass` → the spec pull request |

S1, S7 and S10 `FAIL`s are always `critical`: S1 and S7 leave a requirement
unbuilt or unprovable (no task, no case, or a proof that never runs it), and
S10 is the product boundary. Every reason in `recommend.reasons` cites the row
it comes from (`S1`…`S10`).
