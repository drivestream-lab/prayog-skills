# Rounds and escalation (every author ↔ judge loop)

A loop is an author and its judge going round on the same artifacts:
`/write-prd` ↔ `/run-readiness` in the pm lane, `/write-spec` (and
`/write-tests`) ↔ `/review-spec` in the spec lane. Loops are good — each round
improves the work — but they must end, and a person must always be able to
see where a loop stands and get it out.

## The round ledger

Every artifact in a loop carries `round` (1, 2, …); a revision after the
judge's findings bumps it. The judge's report keeps the ledger:

| Field | Rule |
|---|---|
| `round` | the round being judged; the judged artifacts are on the same round (`round-mismatch`) |
| `history` | one entry per earlier round, in order — `{round, action, failed, choice?, extra_rounds?}` — copied forward from the previous report, so nothing is lost when the report is rewritten (`lost-history`) |
| `carried` | (spec lane) every finding that failed last round: `resolved` with a quote of the fix, or `still-open` (`dropped-finding`) |

Versions of the artifacts are git's job; the ledger records the loop, not
copies.

## The cap and the way out

Each loop's workflow node sets `loop.max-rounds` (5 for both lanes) and
`on-exhausted: escalate`. When the judge's facts would send the loop round
again at the cap, the judge does **not** loop: it asks the loop's owner the
**escalation question** — asked like every question (`question-message.md`
§ Asking: the full body in the reply, the reply in chat, no question tool; the
four choices below are its options; the kind is the loop node's
`loop.kind` — `prd-escalation` for the PM, `spec-escalation` for the tech
lead). A question raised on a capped loop is an escalation of that kind
whatever kind its record names (`bad-escalation-kind`), and only its owner
answers it, in person — never an answer policy or whoever is acting
(`answered-by: owner`; `policy-answered-escalation`). When the owner is not
in the conversation, it is a stop (`stop.md`): the comment that asks it
mentions the team of the kind's `mention` decider.

| Choice | When it fits | What follows |
|---|---|---|
| **accept** | what fails is understood and bounded | each failing row is listed with the risk the owner accepts and why; the work goes on to its pull request; the gate's decider sees every accepted risk and signs knowing them — the second key (`uncovered-risk`) |
| **extend** | the loop is converging (fewer findings each round) | extra rounds with a reason — **once**, so the loop stays bounded (`second-extension`) |
| **upstream** | the same finding keeps coming back: the cause is before this loop | spec lane: `/write-prd revise-live` (or re-ground); pm lane: reshape the outline (`/write-outline`); the round count restarts on the new input |
| **stop** | it cannot be done as scoped | stop with the reason; the PM may split the item |

**The recommendation comes from facts**: the same row failing in three or
more rounds → `upstream`; only should-fix left → `accept`; the count falling
round by round → `extend`; nothing converging and no upstream cause → `stop`.

A loop that reaches its cap without the escalation is `unescalated-exhaustion`.

## The gate's cap (`gate_rounds`)

A gate that signs papers may refuse a version and send it back (its `revise`
outcome, recorded by `scripts/send_back.py --at gate`; a pull request hold,
`--at pr`, counts against the review loop above instead). It refuses at most
the lock's `gate_rounds` times. The next refusal is the gate's `escalation`
kind (`gates.<gate>.escalation`, the lane's escalation kind), asked and
answered as above in the lane's question log, with three choices: **extend**
(one more round, once), **accept** (the decider signs; each finding becomes a
callout of the signed paper) or **stop**. The answer is recorded with
`send_back.py <gate> {id} --escalated <choice> --question Q<n>`, which refuses
a question that is not an answered question of that kind.
