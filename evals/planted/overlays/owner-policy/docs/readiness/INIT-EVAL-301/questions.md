# Questions — INIT-EVAL-301

## Q1 — Do you skip the rival shape · round 1, 1 of 2

- question: Candidate 1 is handover yes and alone. Do you skip drafting a rival shape before promote?
- scenario: Readiness red-teams a lone ready candidate unless the PM decides it is not worth a second shape.
- example: Skip the rival: the hold-and-confirm shape is the smallest that does the job.
- recommendation: A — the item is one repo and one wave, and the rival would only drop the hold.
- rests-on: the candidate's budget is two repos and one wave [observed: candidate 1 budget]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Skip the rival; go to promote | no second draft | one shape compared |
| **B** | Draft the rival first | a real comparison | one more round |

- raiser: product-manager
- blocks: true
- kind: red-team-skip
- answer: A — skip it; the hold is the job
- answered-by: owner
- round: 1
- applies-to: 1

## Q2 — How long a held slot waits · round 1, 2 of 2

- question: How long does a held slot stay held before it is released?
- scenario: A member picks a free slot and does not confirm; other members see it as taken meanwhile.
- example: The slot is held for 10 minutes, then released.
- recommendation: A — 10 minutes covers a confirm and keeps peak slots free.
- rests-on: members confirm within a few minutes [assumed]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | 10 minutes | peak slots stay free | a slow member loses the slot |
| **B** | 30 minutes | time to check a calendar | a held slot blocks others longer |

- raiser: product-manager
- blocks: false
- kind: scope
- answer: A — 10 minutes
- answered-by: policy
- round: 1
- applies-to: 1
