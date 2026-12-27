# 053. Asking and answering work the same for people and for agents

Agreed: 26 December 2026, by the person, in discussion: agents walk the product lane first and the person's walk follows; a question must carry pros, cons, an example and the reason for the recommendation; a decision layer is needed for an organisation of agents. The person then asked for the builder's instruction. It changes decision 018's addendum, adds a fifteenth skill to decision 002's list and a tenth flow key to the closed list.

## Choice

1. A question holds, for each option, what it gives, what it costs and an example (`Weighing`). Its owner is a role.
2. An answer holds its source, who decided, and whether it is provisional or confirmed. Approval stays the PR review.
3. No skill decides an answer or changes one. A writing skill records the reply of an owner who is in the session. The skill answer-questions, for an agent in the owner's role, answers only from the context with a quote, provisionally, and leaves open what the record does not settle and everything that touches a target, a limit, money or personal data.
4. `next` says who answers, from the roles table. An agent answers first, a person sees the rest and confirms.
5. A paper is not approved while an answer is provisional. Whether an agent may ever confirm waits for Q-17.
6. Agents walk each lane on peela before the person does.

## Options tested

- A helper skill a person starts by hand to be asked the questions. Rejected: a second thing to know and type for every paper of every lane, and an agent organisation would need its own rule for when to start it.
- Each writing skill asks in chat, and nothing else changes. Rejected alone: it serves a person and says nothing of who answers when no person is there.
- The answering agent deferred to scratch.6, as planned until today. Rejected: every lane would be designed and tested with a person as the normal case, and the goal is the opposite.

## Evidence

- The person's walk of INIT-PEL-004: shape-item wrote 8 questions into the brief and stopped. The person: "it is not asking", "this skill won't be usable by a human walker". We had designed where an answer is kept and never how an owner is asked.
- The rule "a writing skill never writes an Answer" was made because agents removed answers. It also stopped a skill writing down what the owner had just said. The reworded rule forbids deciding, not recording.
- Every agent test so far had its answers written into the file by a script. So the tests could pass while neither a person nor an agent could answer.
- The agents' walk of INIT-PEL-003 asked one question that the context already answered, and it is not known who wrote the answer signed with a person's name. An answer now names its source, so this can be seen.
- An audit of rc.9.2 by another assistant, shared by the person, separates who supplies information, who decides and who approves. That separation is taken. Its fourteen-section skill specification and its personas written as identity are not: rc.9.2 carried that weight and the person's walks found its rules in two places, about a dozen contradicting each other.
- Not copied from rc.9.2: asking as it goes, which cost 14 stops in walk 2. Questions are still gathered once per paper (decision 049).

## What is left for later

What each role is accountable for and may decide beyond answering, and the owner and freshness of a business fact. Both bear on every lane and are designed with the solution lane. Not tried: whether each coding tool lets a skill wait for a reply in the middle of a run in the same way.

## Added 26 December 2026, 18:36 IST

Agreed by the person ("Yes on both") after testing this decision against the person's own earlier requirements for a skill engineering framework.

7. Every question states its `Kind`. The kinds only a person answers (target, limit, money, personal-data) are listed in the format, and `check` reports an agent's answer on one. Before this, the limit on the answering agent was a sentence in its skill, which is a request and not a control.
8. A question the answering skill leaves open says why in `Record`: not on record, a conflict with both entries named, or for a person. Before this, a conflict found by the agent was lost the moment it stopped.

Also found by that test and not yet decided: five of fifteen skills write no paper and so have no format to hold their place in the flow (Q-26, to settle before the solution lane and not at scratch.4); no planted case tempts a skill to do another skill's work.

## Changed 27 December 2026

Points 3, 4 and 5 are replaced by decision 054: there is no answering skill, and with nobody there the writer goes on with assumed answers. Points 1, 2, 6 and the question's `Kind` stand. `Record` is kept for a conflict only.
