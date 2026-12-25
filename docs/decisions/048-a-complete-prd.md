# 048. When a PRD is complete

Agreed: 25 December 2026, by the lead. The person asked for the gaps of the PRD to be fixed before the walk on peela, in short rounds, and framed the question: what must a PRD hold, what must it not hold, and what can a later lane fill in.

## Choice

A PRD is complete when nobody downstream has to make a product decision. Each such point is decided in the paper or named in it as a risk or a question with an owner. Section 6 of the engineering PRD lists what a PRD must hold and for which reader, and what it must not hold and where that belongs. A requirement gains the required field `Otherwise`. The size limit of a PRD is 4,000 words. Separate States and Qualities sections are not added in this round: one judgement attribute asks that no decision a user would notice is left silent, and the next papers show whether that is enough.

## Options tested

- Copy the sections of the rc.9.2 PRD.
- Add fields one at a time as each miss is found.
- Define completeness by the readers of the paper and derive the fields from it.
- Wait for the walk on peela.

## Evidence

The rc.9.2 PRD of peela's first initiative has 11,600 words in 21 sections. 28% is a manifest that repeats the paper and 20% a log of decisions. It also holds what the new sample PRDs lacked: what happens when no driver is free or allocation is down, the states of a request and who moves them, who may read a driver's history and for how long. The person's walk of the build lane on rc.9.2 met a failing test whose cause was a PRD that was not clear enough, which is the cost of such a silence. Copying the old sections would bring back the overhead and the contracts and repo names that belong to the solution lane. Deriving from the readers keeps what each of them needs and gives a reason to leave the rest out.

The limit: the parts of the old PRD that correspond to this shape hold about 3,400 words, and an example with a pass and a fail on every requirement adds to that. The sample PRDs are 773 to 1,660 words, so 4,000 costs the sample nothing and keeps a real item from dropping content to fit. The walk corrects the number.

Not known: whether one judgement attribute is enough to bring states and data rules into a PRD without their own sections. That is what the rounds are for.
