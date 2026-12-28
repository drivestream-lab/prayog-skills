# 063. The knowledge base is the truth wherever it sits, and what the four proof walks taught

Settled 28 December 2026. Four walks of INIT-PEL-004 at 80cbfdeb, with and without a persona and with and without a knowledge agent, all ended without an approved PRD. The person asked for the builder's instruction first, then the persona and the knowledge base, then a walk. Point 1 the person agreed in the project chat ("aligned"). Points 4 and 5 change when a paper stops; the person was asked and did not answer on them separately, so they go in as recommended and the person can strike either. The rest was proposed by the reviewer and agreed by the design lead (decision 040).

## Choice

1. What a programme knows is true where the programme keeps it. This replaces point 2 of decision 057 ("the context files stay the one truth and the company graph a copy"). Three conditions: whatever answers returns the entry word for word with a stable id, source and date, or says not known; what a paper relies on, and every "not known", stands in the paper word for word as `brought: "<words>", <id or no id>, <date>`; a knowledge agent decides nothing and is never a person's word.
2. A writer hands over and stops. The review skill refuses to run in the session that wrote the paper. No field records who started a run, because no script can know it.
3. A confirmed answer is replaced only with the field `Replaced`, which keeps each earlier answer in full with its decider and date. Both ways out of `answer-lost` are closed.
4. A limit nobody can define yet passes the PRD's review as not known, when a question marks it so and names who finds out, and the paper says what is recorded meanwhile. Approval stays held.
5. When every must-fix of the last allowed review is new, one more review is allowed, once, by a separate session. EX-03 says so. A returned finding or a failed fix still ends the paper.
6. The journey leaves a trace: a table of persons against moments in the writer's output, made again by the reviewer from the paper alone.
7. Small repairs: a behaviour may belong to several limits; `Decided by` takes any role of the programme file; a moved review file stops `next`.

## Evidence

- Point 1: walk 4 ended because "the knowledge agent said not known" left no trace. In walk 3 the product manager's own rule clashed with a company rule that no reviewer could see.
- Point 2: in the first pair of walks writers started their own reviewer three times. In the second pair both refused by themselves, so today it is chance.
- Point 3: a new sponsor answer written over the old one ended walk 1, and ended walk 8 in another form.
- Point 4: in walk 2 nobody could say what counts as more work for a dispatcher. `next` let the PRD start, and the review then failed it, so no honest paper could pass.
- Point 5: in three of four walks the last must-fix finding was new in the last review. A published test of 423 planted faults in design documents found that one fresh reviewer caught about half and three together 54%. It was read through a summariser, by one author on one model.
- Point 6: the PRD of walk 2 left a tech lead 20 product decisions. The persona already said "follow one case from start to end", and it was not done.

## What the command cannot do

It cannot prove who started a session, and it holds no field that pretends to. The guards that hold are the orchestrator and the approval of the PR by someone who did not write the paper.

## Options not taken

- A fixed weight for each attribute in the format, proposed by the design lead. Left out: reviewers differed in what they noticed more than in how they weighed it.
- More reviewers per round. The same test shows they add little.
- A new kind of paper, or a context file for each item, for what was fetched. A source form in the paper is enough, writes no second file, and keeps the words where they are used.
- A field `started_by` in the run record, and a date by which a not-known limit is answered. Both were in the first push of this decision and were taken out: the first records a claim nobody can check, the second adds nothing since approval waits anyway.
- A required section Journey in the PRD. It would be a new attribute and new cases, which the person asked not to grow.

## Not known

Whether the persona or the knowledge agent helps: one run per set-up, on an item walked before, and nobody reached an approved PRD. Whether the company graph in use gives a stable id to cite: the page read names none, and this must be checked before peela relies on it.

## Changed by decision 064

Points 4 and 5 are withdrawn. The person wanted to answer them in person and chose a senior role that settles a stopped paper. EX-03 has its old wording again. The line that `next` lists a replaced answer is dropped: the field stands in the paper.
