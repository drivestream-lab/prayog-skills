# Questions — INIT-EVAL-301

## Q1 — How long a held slot waits · round 1, 1 of 1

- question: How long does a held slot stay held before it is released?
- scenario: A member picks a free slot and does not confirm; other members see it as taken meanwhile.
- example: The slot is held for 10 minutes, then released.
- recommendation: A — 10 minutes covers a confirm and keeps peak slots free.
- rests-on: members confirm within a few minutes [assumed: ASM-01]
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
- targets: R18
