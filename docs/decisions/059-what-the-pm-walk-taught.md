# 059. A passed-on decision counts, a person's answer is never lost, and wording does not cost a round

Settled 28 December 2026, from the walk of INIT-PEL-004 with the reviewer playing the product manager, which failed at the brief and was stopped. The person asked for the builder's fix instruction. The rules were proposed by the reviewer and agreed by the design lead inside what the person has agreed (decision 040). The person can overturn any point.

## Choice

1. A person may pass on a decision of the holder of a role, on every kind of question. It is confirmed, with the holder as decider and the passer named. An agent never passes one on. A person without the role, speaking for themself, does not settle a heavy question.
2. A person's answer is never lost. `record` keeps the words of every confirmed answer and reports `answer-lost` when a later run has neither those words nor another confirmed answer. `next` then offers only the writer. A fix may correct who decided, never the words. A new must-fix attribute of the brief and the PRD: the paper says what its confirmed answers say, in full.
3. A measure that reads two ways is a note with the exact words when the owner's recorded words settle the reading, taken after the pass. Otherwise it is must fix and becomes a question. The writer tries each measure on two examples first, and asks back once when a person's reply is loose.
4. `docs/programme-needs.md` says, as advice, what a programme's context should hold.

## Evidence

- Point 1: the product manager could not bring back the sponsor's decision on a target. Our own rule said a person's word counts on a target only if they hold the role. The first review then asked for the same two answers again.
- Point 2: confirmed answers were thrown away during a fix, and the third review called the finding fixed when "every rider" had become "8 in 10". The skill already said never to change one. A rule in a skill was broken, so the command now holds it (rule 5).
- Point 3: each fix brought new wording, each review found a fault in the new wording, and the rounds ran out. A one-line wording fault cost a whole round each time.
- Point 4: the context had 31 facts, mostly numbers, and one standing choice. It said nothing of how a request is assigned, what service level the business holds, who decides what, or what comes first when goals clash. Three of the walk's ten faults would have been helped by that.

## Options tested for point 2

- Stronger wording in the skill. Rejected: the wording was there and was not followed.
- The reviewer compares by reading alone. Kept as the attribute, but not alone: the third review missed it.
- The command keeps the words and compares. Chosen.

## Not known

Whether a stronger model would have followed the same text. The same walk on a stronger model, and the same skill with a richer context, would separate the model, the skill and the context. Six of the ten faults are for the skills' text and go into the builder's instruction, not into this decision.
