# 057. The skills must make an agent think, and the agent brings the knowledge

Agreed: 28 December 2026. The person decided point 1 in their own words: "a agent should fetch and not the skills, agent should provide these information or use these additional information and then leverage the skills", and asked for the builder's instruction after seeing the rest as a table. Two points went ahead on the reviewer's recommendation without the person's explicit yes, and the person can overturn them: point 2, and the change to decision 055 in point 3.

## Why now

The person, on being asked to confirm the assumed answers of the agents' walk: "what is the point of answering the waiting items when the prd is still not good.. idea is to evaluate skills and not the prd". Two real walks on peela gave two PRDs a tech lead should not build from, while the planted-fault tests stood at 84 or 85 of 85. The flow worked: steps, records, rounds and stops. The thinking did not. The skills got every section filled and every line passed, and nobody in the lane was made to ask whether the item would work or whether the paper still said what the sponsor asked.

## Choice

1. A skill says what it needs to know and fetches nothing. The agent or the person brings it. Constitution rule 4, TL-01 and TL-02 change.
2. The context files stay the one truth and the company graph a copy. What is brought is written in the paper with its source: a context id; a code fact by repo, path and commit; what a person in the session says, as `said:` with role, name and date, which is used as a fact and which an agent never writes for itself; or else, for what an agent found elsewhere, a risk of kind fact, which never settles a target, limit, money or personal-data question.
3. The writer states what it understood before it writes, and stops there only when whoever started it asked for that. It never guesses whether someone is there. This adds a step before the single path of decision 055 and does not bring back its branch.
4. Each expectation carries its `Sum`. Each recommendation carries its `Reason`, or says `no basis found`.
5. A requirement changes something for someone.
6. The review answers three things before the checklist: is anything lost, would it work, could the next person build from it.
7. The size of a brief is a signal, as for the PRD.
8. The score of the product lane's skills is the tech-lead reading of plan line 1.A13. The planted cases stay, as a guard against going backwards.

9. Nothing that ships names a source of knowledge, by product or by kind: not the skills, the formats, the command or the text of `next`. The person: "why a skills should know about graphiti or arth ?" It should not. That the context files are the truth and the company graph a copy is a fact about a programme, written in the architecture and in the programme's own guide. Constitution rule 18 carries it, and a test fails if what ships names one. Checked at the builder's commit 44ad74d1: nothing that ships does today.

## Evidence

- Point 1: "read only the inputs it lists" shut out everything the agent could have known, and the earlier design had the skill make the first call to a capability, which ties a skill to how a programme is wired.
- Point 3: none of the 7 questions of the walk was about the ask that got lost. The person was only ever asked what the agent had thought of, after the paper was written.
- Point 4: a target of 12% cancelled rides against a desk that manages 630 an hour and a limit that the wait may not grow; an 80% target that needs about 91% of the uncancelled rides right. The PRD's line for this was filled with a sentence that says nothing, so a sum is asked and not prose. All three assumed targets were the second option of their list with no reason.
- Point 5: 4 of 8 requirements in the walk's PRD gave the rider nothing new.
- Point 6: no finding on a brief with four faults; both must-fix findings on the PRD were about one phrase. The reviewing skill had grown from 350 to 925 words in three days, mostly telling it what not to report.
- Point 8: the planted cases ask whether one known fault on one known line is found. They never asked whether the paper is of use to the next person, which is the PRD's own test (PF-10).

## Options tested

- More planted cases and tighter wording. Rejected: seven rounds of that moved the reviewer between too strict and too loose and did not change the papers.
- Two readers in every first review. Rejected in decision 055.
- Stopping the lane at a reviewed brief while a target is only assumed. Not taken: it reverses the person's choice of 27 December, and the faults came from a sum nobody did, which a sponsor confirming the number would have missed too. To be looked at again with the new papers.

## Not known

Both walks ran on one model, so how much is the model and how much the skills is not known. One walk on a stronger model with the skills unchanged is planned to find out. Two walks are a small sample.

## Changed by decision 063

Point 2 no longer holds as written. What a programme knows is true where the programme keeps it, and what a paper relies on is copied into a context file for the item.
