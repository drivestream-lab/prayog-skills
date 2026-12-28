# 058. No count of words or lines stops a paper or a skill

Agreed: 28 December 2026, by the person: "we are operating with word count guardrails.. i think we should be relaxing or removing it.. the goal is achieving our objective." It replaces decision 048's limit, the size parts of decision 049, PF-04 and SK-03 as they stood, and constitution rule 20.

## Choice

1. No word count stops, fails or sends back any paper: brief, PRD, review or context file. No shipped format has a size rule or keeps a number, and no reviewer has to explain a length.
2. `check` still prints the word count, as information.
3. A skill has no limit of lines or words, and no test counts them. The Agent Skills validator's own result is recorded.
4. Repetition and filler stay faults, because they are about content. A reviewer finds them by reading.
5. The rule type `max-words` is removed, so there are eleven rule types. Nothing that ships would use it, its code read the format key that is now gone, and a programme adding formats of its own is not designed yet (Q-25). Rule 21 says to delete it. Its tests and the size attributes' planted cases go with it, and those are the only tests this decision deletes.

## Options tested

- Keep the limits. Each was a number chosen before any paper existed.
- Limits as signals the reviewer must answer, which is where the brief and the PRD already stood. Rejected now: it still made a reviewer spend a finding on length, and the builder still wrote to the number.
- No limits, with the count printed. Chosen.

## Evidence

- A cap of 550 words on the reviewing skill, set in the instruction for plan step 1.16, made the builder cut rules the reviewer needed, such as when a verdict is a send-back. The reviewer had to restore them with a patch.
- The brief's 600 words could not hold a sum for each target and a reason for each recommendation, which decision 057 asks for because their absence was the main fault of the agents' walk.
- The PRD's 4,000 words was dropped within a day, when the first complete PRDs came to 4,002 and 4,982 (decision 049).
- What the limits were meant to stop was rc.9.2's weight: a 73 KB PRD and 15,000 words in six skills. Its real fault was repetition, 28% of that PRD being a manifest that restated it, and rules held in two places. Rule 3, rule 21 and the reviewer's reading for repetition act on that cause directly.
- The measure of a skill is now whether the next lane can build from its paper (plan line 1.A13), which a word count never showed.

## What it costs

Nothing mechanical now stops papers and skills from growing. If the counts that `check` prints rise from item to item with no gain in the tech-lead reading, that is the signal to cut, and it is looked at when each item closes.
