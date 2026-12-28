# 060. The brief states results, the PRD states behaviour

Settled 28 December 2026. The person chose, on a card, to move detailed behaviour rules from the brief to the PRD. Points 2 to 8 were proposed by the reviewer after the second walk of INIT-PEL-004 with a product manager, and agreed by the design lead inside what the person has agreed (decision 040). The person can overturn any of them.

## Choice

1. A sentence is the brief's if the sponsor would use it after launch to judge whether the work succeeded. It is the PRD's if it says what happens in one situation. A measure in a brief is what is counted, the target and by when, and nothing else.
2. A behaviour the intake or a person gives is kept word for word in the brief's section Behaviour for the PRD (`BHV`, fields `Says`, `Source`, `About`). The brief's review raises nothing for a missing behaviour case. The PRD carries each one (`Carries`), the command reports one that nothing carries, and the PRD's review holds that each is carried in full.
3. "I don't know" is the status `not-known` with `Finds out`. It is not asked again, and a paper is approved with one only on a question of kind `fact`, with a risk.
4. After a fix, the writer names the source of every new number, time and promise. One without becomes a question.
5. A shorter confirming answer does not remove recorded detail. The review compares the strength of words.
6. The PRD's writer follows one case over time.
7. The writer asks, for each expectation, how reaching it could make people do the opposite, and writes a bet where there is one.
8. A detail inside a target already set is a `choice` owned by product, unless the context says otherwise. Each fact is written once, and a sum, risk or question points to a measure by id.

## Why

A brief was made to carry what a requirement is shaped for. The skill asked for "the number or the clock" for every loose word, the review then tested each sentence for every case, and a brief has no example that passes, none that fails and no Otherwise to settle such a case with.

## Evidence

Walks 6 and 7 of INIT-PEL-004, same model. Both ended at the brief's last review on how and when a waiting rider is updated. All 8 findings of walk 7 sat there. In walk 7 no ask of the sponsor was lost, no confirmed answer was thrown away and the passed-on decision was confirmed, so the fixes of decision 059 held, and the brief still failed. The finding that ended it was a promise of one minute that the writer added while fixing. The brief grew from 2,227 to 2,664 words with one rule written in four places.

## Options tested

- Keep the behaviour in the brief and allow more review rounds. Rejected: each fix brought new wording to test, in both walks.
- Drop behaviour from the brief and let the PRD's writer ask again. Rejected: a person's words would be lost and asked twice.
- Keep it as a confirmed answer to a question, as the reviewer proposed. Changed: what the intake states is not an answer to anything, and a question would need options and a weighing that nobody made. A section of its own holds the words and nothing else.
- For point 3 the reviewer proposed that a cost may also be approved as not known. Kept to kind `fact`: what something costs is a fact, and whether to spend it is the owner's and cannot go out undecided.

## What this costs

One more id prefix and one more section in the brief, one field in the PRD, and a third status. The bar moves and is not lowered: the PRD's review must now be shown to catch a behaviour that was weakened, with planted cases, before the next walk.

## Not known

Whether the brief now passes, and whether the PRD skill holds, which no walk has yet reached. Whether a stronger model would have passed the old brief.

## Added the same day, from writing the builder's instruction

- A person may change a behaviour they gave. It is a confirmed answer to a question, the item's `Source` becomes that question's id, and `answer-lost` does not report it. Without this, a person who corrects their own words stops the item for good.
- A cost the sponsor did not give is written as not given in the appetite, where cost is optional, and is not a question. Otherwise a `money` question with the status `not-known` would hold back approval over an optional field.
- A sponsor's target that stands only as a behaviour item is must fix, with a planted case.
