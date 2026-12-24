# 040. The lead settles the open points for the first release

Agreed: 24 December 2026. The person asked the lead to decide these as the one overseeing the whole build. It confirms decision 039, which was written as awaiting confirmation.

## Choice

1. The format keys `needs` and `blocks`, and `record` reading the skill's fields from standard input, are confirmed.
2. A question reaches a person through the coding tool's chat when a person steers, and on the paper's PR otherwise. The answer is always written into the paper.
3. review-paper runs on the same model as the writer, in a fresh session. Phase 1 also measures a different model once and reports both.
4. The bar for review-paper is 9 in 10 planted judgement faults with every clean case passed, reported beside rc.9.2's readiness check on equivalent faults.
5. Every item is `full` until scratch.5.
6. The agent tests are never run by the session that built or tuned the skill. The builder writes the script that prepares each run, the runs are fresh sessions started outside the builder's session, and the lead checks the scoring on a sample.
7. A contract is to be designed as a standing paper. The detail is settled in the design step of scratch.2.

The lead may settle a design question that stays inside what the person has agreed, and records it as a decision. The person can overturn any of them. The lead does not decide what changes the person's goal or cannot be undone.

## Options tested

- Wait for the person to answer each point.
- Let the builder choose and note it in the evidence file.
- The lead decides, in writing, and the evidence tests it.

## Evidence

Each point had a recommendation that two outside reviews and the builder's own review left standing through ten passes of the documents on 24 December 2026. On point 6: a session that has read the planted cases while tuning a skill can pass them without the skill being any good, which is the same reason held-back cases exist. On point 3: a different model as the only reviewer would hide whether the checklist or the model is doing the work, so both are measured. Waiting cost a day of passes with no code written.
