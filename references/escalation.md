# Rounds and escalation (every author ↔ judge loop)

A loop is an author and its judge going round on the same artifacts; every
contract step that declares a `loop` is a judge, and its loop is one of:

| Lane | Author ↔ judge |
|---|---|
| pm | `/write-prd` ↔ `/run-readiness` |
| solution | `/write-solution` ↔ `/review-solution` |
| contract | `/write-contract` ↔ `/review-contract` |
| spec | `/write-spec` (and `/write-tests`) ↔ `/review-spec` |
| plan | `/plan-build` ↔ `/review-plan` |
| integrate | `/close-wave` ↔ `/review-wave` |

Loops are good — each round
improves the work — but they must end, and a person must always be able to
see where a loop stands and get it out.

## The round ledger

Every artifact in a loop carries `round` (1, 2, …); a revision after the
judge's findings bumps it. The judge's report keeps the ledger:

| Field | Rule |
|---|---|
| `round` | the round being judged; the judged artifacts are on the same round (`round-mismatch`) |
| `history` | one entry per earlier round, in order — `{round, action, failed, candidate?, consistency?, choice?, extra_rounds?}` (`candidate`: readiness, the candidate that round judged; `failed`: every row that failed in it; rounds count per stage — each workflow stage the judge runs at has its own loop and cap, `steps.<judge>.loop`) — copied forward from the previous report, so nothing is lost when the report is rewritten (`lost-history`) |
| `carried` | (spec, solution and contract lanes) every finding that failed last round: `resolved` with a quote of the fix, or `still-open` (`dropped-finding`) |

| `consistency` | (readiness) `true` when the round's only failures are lint-fixable consistency — a summary that disagrees with its table, a dangling id, carried words that drifted (`references/checks.md` of run-readiness, rule 11); such a round is not spent against the cap, which counts rounds spent on unknowns (`bad-consistency-round` when the mark differs from the facts) |

Versions of the artifacts are git's job; the ledger records the loop, not
copies.

## The cap and the way out

Each loop's caps are the contract's `steps.<judge>.loop` (`max-rounds`,
`max-questions` where set, `on-exhausted: escalate`, `kind`). When the judge's facts would send the loop round
again at the cap, the judge does **not** loop: it asks the loop's owner the
**escalation question** — asked like every question (`question-message.md`
§ Asking: the full body in the reply, the reply in chat, no question tool; the
four choices below are its options; the kind is the loop node's
`loop.kind`, whose owner the contract's `decision_kinds` names). The escalation question (the one the report's
`escalation.q` names, and any question past the cap plus the rounds granted) is an escalation of that kind
whatever kind its record names (`bad-escalation-kind`); the round's routine questions stay routine. Only its owner
answers it, in person — never an answer policy or whoever is acting
(`answered-by: owner`; `policy-answered-escalation`). When the owner is not
in the conversation, it is a stop (`stop.md`): the comment that asks it
mentions the team of the kind's `mention` decider.

| Choice | When it fits | What follows |
|---|---|---|
| **accept** | what fails is understood and bounded | each failing row is listed with the risk the owner accepts and why; the work goes on to its pull request; the gate's decider sees every accepted risk and signs knowing them — the second key (`uncovered-risk`) |
| **extend** | the loop is converging (fewer findings each round) | extra rounds with a reason — **once**, so the loop stays bounded (`second-extension`) |
| **upstream** | the same finding keeps coming back: the cause is before this loop | the judge's upstream outcome (contract `steps.<judge>.outcomes`): pm lane `reshape` (`/write-outline`); contract lane `solution` (`/write-solution`); the round count restarts on the new input. Where the cause is the signed PRD (solution and spec lanes), the lane rejects it: the stop "PRD rejected: re-triage" (`stop.md`), and the PM re-triages the item as the next revision of its id (`ids.md` § Revisions). Where it is another signed paper (plan and integrate lanes: the solution, a spec or the plan), the lane does not reopen it: `failed`, a stop naming that paper |
| **stop** | it cannot be done as scoped | stop with the reason; the PM may split the item |

**The recommendation comes from facts**: the same row failing in three or
more rounds → `upstream`; only should-fix left → `accept`; the count falling
round by round → `extend`; nothing converging and no upstream cause → `stop`.

**Circuit breaker.** A loop whose `steps.<judge>.loop` sets `max-questions`
has one cap of each kind: `max-rounds`, and `max-questions` for one round
(`over-question-cap`). At either, the escalation question's recommendation is
**accept with the scope cut to what is ready**, and the cut is the risk the
owner accepts: in the pm lane the CAPs whose rows pass are this phase and every
other CAP moves to the PRD's Later list as a `scope-change` decision; in a
design lane the contracts and repos whose rows pass go on, and the rest is out
of this item: the PM triages it as a new item. Extend and upstream are the
options the owner may take instead.

A loop that reaches its cap without the escalation is `unescalated-exhaustion`.

## The gate's cap (`gate_rounds`)

A gate that signs papers may refuse a version and send it back (its `revise`
outcome, recorded by `bin/prayog send-back --at gate`; a pull request hold,
`--at pr`, counts against the review loop above instead). It refuses at most
the lock's `gate_rounds` times. The next refusal is the gate's `escalation`
kind (`gates.<gate>.escalation`, the lane's escalation kind), asked and
answered as above in the lane's question log, with three choices: **extend**
(one more round, once), **accept** (the decider signs; each finding becomes a
callout of the signed paper) or **stop**. The answer is recorded with
`prayog send-back <gate> {id} --escalated <choice> --question Q<n>`, which refuses
a question that is not an answered question of that kind.

## Accepting one failing row (`ACCEPTED`)

A judge may find a row that fails and that its owner knowingly accepts (for example a
switch-on order the plan gets wrong on paper, while a switch the team owns — a flag, a configuration value, a
build option — keeps it off where it runs).
That is recorded as **accepted**, never as a pass and never as an override:

1. The judge puts the row to its owner as one question in the lane's question log
   (accept · fix · stop), and the owner answers it in person (`answered-by: owner`).
2. The row's verdict is `ACCEPTED` with `question: Q<n>` and the owner's `reason`.
3. The judge copies it into the **signed paper's** `callouts` — the paper the gate
   signs, not the review the gate drops — as
   `{source: <judge skill>, ref: <row>, what, effect, accepted_by}`. The gate prints
   it as `ACCEPTED RISK`; signing accepts it.
4. An accepted row does not count as failing when the outcome is derived.

The lint refuses an `ACCEPTED` row with no answered question
(`unanswered-acceptance`), one answered by a policy or by whoever is acting
(`policy-answered-acceptance`), or one missing from the paper's callouts
(`uncopied-acceptance`). The same copy holds for an escalation answered `accept`:
the rows it accepts go into the signed paper's callouts (the spec for `/review-spec`;
the live PRD at promote for `/run-readiness`).

