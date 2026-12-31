# Formats

Generated from `formats/`. Do not edit by hand.

## Ids

| Prefix | Kind | Lives in |
| --- | --- | --- |
| APP | Appetite | brief |
| BHV | Behaviour for the PRD | brief |
| CHC | Standing choices | context |
| EXP | Expectations | brief |
| FCT | Facts | context |
| FND | Findings | review |
| LIM | Limits | brief |
| OPQ | Open questions | brief, prd |
| OUT | Out of scope | brief, prd |
| REQ | Requirements | prd |
| RSK | Risks | brief, prd |
| RUL | Rules | prd |

## brief

- Version: 1
- Skill: shape-item
- Role: product

- Section: Problem
- Section: Expectations
- Section: Appetite
- Section: Limits
- Section: Risks
- Section: Out of scope
- Section: Open questions
- Section: Behaviour for the PRD

- BRF-G01 (guarantee): The header names the paper, its format version, the item and its status.
- BRF-G02 (guarantee): The status is draft, in-review or approved.
- BRF-M01 (mechanical): The brief has a Problem, Expectations, Appetite, Limits and Out of scope section.
- BRF-M02 (mechanical): Each expectation has its own id, EXP-01, EXP-02 and so on.
- BRF-M03 (mechanical): Each expectation says how it will be measured.
- BRF-M04 (mechanical): The brief states at least one expectation.
- BRF-M06 (mechanical): Each expectation is marked must or may flex.
- BRF-M07 (mechanical): Hold is must or may flex.
- BRF-M08 (mechanical): Appetite holds the item APP-01 and no other item.
- BRF-M09 (mechanical): Appetite states the time the sponsor says the item is worth. Cost is optional.
- BRF-M10 (mechanical): Each limit written as an item has its own id, LIM-01, LIM-02 and so on.
- BRF-M11 (mechanical): A limit written as an item names its guardrail.
- BRF-M12 (mechanical): Each risk has its own id, RSK-01, RSK-02 and so on.
- BRF-M13 (mechanical): Each risk names its kind.
- BRF-M14 (mechanical): A risk kind is fact, code or bet.
- BRF-M15 (mechanical): A risk whose kind is bet names the measure that would show it false.
- BRF-M16 (mechanical): A Risks section that is present holds at least one risk.
- BRF-M17 (mechanical): Appetite holds the item APP-01.
- BRF-M18 (mechanical): Each open question has its own id, OPQ-01, OPQ-02 and so on.
- BRF-M19 (mechanical): Each open question has an owner, a kind, options, a weighing and a recommendation. Options are required while there is something to choose.
- BRF-M20 (mechanical): Each open question has two to four lettered options.
- BRF-M21 (mechanical): A brief whose status is approved has an answer on every question.
- BRF-M22 (mechanical): An Open questions section that is present holds at least one question.
- BRF-J01 (judgement): A measure names what is counted, the target and by when, and nothing else. One window named for the measures holds for all of them. A limit on how long one action takes needs no date.
- BRF-J02 (judgement): The problem states a job and not a solution.
- BRF-J03 (judgement): The problem says why now.
- BRF-J04 (judgement): The problem says how often it happens and at what cost, and gives the source of that evidence.
- BRF-J05 (judgement): The appetite fits the must expectations. Time to read a measure after launch is not part of the appetite.
- BRF-J06 (judgement): Each out of scope entry says why.
- BRF-M23 (mechanical): Each open question's owner is a role named in the programme file.
- BRF-M24 (mechanical): Each open question has a Kind.
- BRF-M25 (mechanical): Kind is fact, choice, target, limit, money or personal-data.
- BRF-M26 (mechanical): Each open question has a Weighing.
- BRF-M27 (mechanical): An answer comes with a Source.
- BRF-M28 (mechanical): An answer comes with Decided by.
- BRF-M29 (mechanical): An answer comes with a Status.
- BRF-M30 (mechanical): Status is assumed, confirmed, not-known, agreed-open or later.
- BRF-M31 (mechanical): A confirmed answer on a target, limit, money or personal-data question has Source owner.
- BRF-M32 (mechanical): An approved brief has no assumed answer.
- BRF-M33 (mechanical): Record, if present, starts with conflict:.
- BRF-J07 (judgement): Each option in a weighing has a gain, a cost and an example.
- BRF-J08 (judgement): The kind of each question is the right one. A question that costs money is not written as choice. A question about a detail inside a target already set is of kind choice and owned by product, unless the context says otherwise. A question has one owner: one that mixes two owners' parts is two questions.
- BRF-M34 (mechanical): Source is owner or recommendation.
- BRF-M35 (mechanical): A confirmed answer has Source owner.
- BRF-M36 (mechanical): An assumed answer has Source recommendation.
- BRF-M37 (mechanical): A Record line that is not a field of a question is a finding.
- BRF-M38 (mechanical): Decided by is a role of the programme file, by a person or by an agent, and the date. It may end with passed on by a role.
- BRF-M39 (mechanical): Each expectation has a Sum and Met while the goal fails when.
- BRF-M40 (mechanical): Each open question has a Reason.
- BRF-M41 (mechanical): Rests on that names a question names a question of this paper.
- BRF-M42 (mechanical): Rests on, if present on a limit, names a question of this paper.
- BRF-J09 (judgement): Every ask of the intake is in the brief as an expectation, a limit, a question, a behaviour for the PRD, or out of scope with the reason.
- BRF-J10 (judgement): The brief states nothing as a fact, a want or a decision that no source gives. A source is the intake, the context, a confirmed answer, a said: line, a brought: line or a code: line. Risks, the options and weighing of a question, and figures worked out from cited facts are the writer's own work.
- BRF-J11 (judgement): A fact that is in neither the intake nor the context is written with said: role, date, brought: "the words, exactly", id or no id, date, or code: repo/path@commit. A said: is taken as given unless the context or the code contradicts it. A brought: is taken as given unless the context contradicts it. A cited source says what the paper takes from it. On a target, limit, money or personal-data question, a person's word is the answer only if they hold the owner's role, or if they passed on that holder's decision and the paper names both. An agent never passes a decision on.
- BRF-J12 (judgement): No Sum shows a target working against a limit without the brief saying so and settling it: a different target, a question to the owner, or a risk with a measure.
- BRF-J13 (judgement): No target makes another target nearly impossible without the brief saying so and settling it.
- BRF-J14 (judgement): Each Sum works out what has to change and by how much, from figures the paper or a cited source gives, and the arithmetic is right. A figure nobody has is said to be not known, with how it will be found.
- BRF-J15 (judgement): The source of a Reason supports that reason. no basis found is honest when there is none.
- BRF-J16 (judgement): What the paper says is what its confirmed answers say, in full. Two confirmed answers that clash are one finding that names both, and does not say which holds.
- BRF-M43 (mechanical): Each behaviour item has its own id, BHV-01, BHV-02 and so on.
- BRF-M44 (mechanical): Each behaviour item has Says, Source and About.
- BRF-M45 (mechanical): A behaviour Source is intake, a question id, said: role, date, or brought: "the words, exactly", id or no id, date. The role is named in the programme file.
- BRF-M46 (mechanical): A not-known answer comes with Finds out.
- BRF-M47 (mechanical): An approved brief has no not-known answer except on a fact.
- BRF-M48 (mechanical): An approved brief with a not-known fact has a risk that names that question.
- BRF-M49 (mechanical): About names one or more expectations or limits of this brief, separated by commas.
- BRF-J17 (judgement): A target or a result the sponsor asks for is never written only as a behaviour item.
- BRF-J18 (judgement): The words in Says are not weaker than the words in the source.
- BRF-J19 (judgement): No expectation repeats the rules of a behaviour item.
- BRF-J20 (judgement): Where reaching a target could make people do the opposite, a bet names that way and its measure.
- BRF-M51 (mechanical): Each expectation has Rests on: intake, a said: line, or a question's id.
- BRF-M52 (mechanical): Rests on is intake, a question's id, or said: role, date.
- BRF-M50 (mechanical): An id of a standing entry is in the folder of those entries, or quoted once as brought: with its words, id and date, in this paper or an earlier paper of the item.
- BRF-M53 (mechanical): A confirmed question holds none of Options, Weighing, Recommendation and Reason.
- BRF-M54 (mechanical): An agreed-open question has Meanwhile, Look again and Decided by.
- BRF-M55 (mechanical): A behaviour comes from the intake, from what was brought, or from an owner other than the role that writes the paper. A question that role owns has status later.
- BRF-M56 (mechanical): A later question is a choice or a fact, with title, owner, kind and status.
- BRF-M57 (mechanical): Each out of scope entry is an item with Why, Leaves and Before go-live.
- BRF-J21 (judgement): The brief asks the sponsor only what could change an expectation, a limit, or whether to do the work.

## context

- Version: 1
- Skill: none
- Role: product

- Section: Facts
- Section: Standing choices

- CTX-G01 (guarantee): The header names the paper, its format version, the topic and the status.
- CTX-G02 (guarantee): The status is draft, in-review or approved.
- CTX-M01 (mechanical): The context file has a Facts section.
- CTX-M02 (mechanical): Each fact has its own id, FCT-01, FCT-02 and so on.
- CTX-M03 (mechanical): Each fact names its source and the date it was confirmed.
- CTX-M04 (mechanical): A fact date is a date.
- CTX-M06 (mechanical): Each standing choice has its own id, CHC-01, CHC-02 and so on.
- CTX-M07 (mechanical): Each standing choice names who decided it and the date.
- CTX-M10 (mechanical): A standing choice is decided by a role named in the programme file.
- CTX-M08 (mechanical): A standing choice date is a date.
- CTX-M09 (mechanical): The Facts section holds at least one fact.
- CTX-J01 (judgement): Each fact is a fact, not an opinion or a wish.
- CTX-J02 (judgement): No fact contradicts another fact in the programme context.

## prd

- Version: 1
- Skill: write-requirements
- Role: product

- Section: Outcome
- Section: Rules
- Section: Requirements
- Section: Risks
- Section: Out of scope
- Section: Open questions

- PRD-G01 (guarantee): The header names the paper, its format version, the item, its status, its brief and its author.
- PRD-G02 (guarantee): The status is draft, in-review or approved.
- PRD-M01 (mechanical): The PRD has an Outcome, Requirements and Out of scope section.
- PRD-M02 (mechanical): Each requirement has its own id, REQ-01, REQ-02 and so on.
- PRD-M03 (mechanical): Each requirement says who can do what, with an example.
- PRD-M04 (mechanical): Each example carries a number, so it can be measured.
- PRD-M05 (mechanical): Each requirement traces to an expectation that exists in the brief.
- PRD-M06 (mechanical): Every expectation in the brief is met by a requirement or named under Out of scope.
- PRD-M07 (mechanical): Each requirement names the parties it affects.
- PRD-M08 (mechanical): The PRD says what is out of scope.
- PRD-M10 (mechanical): Each open question has an owner, a kind, options, a weighing and a recommendation. Options are required while there is something to choose.
- PRD-M12 (mechanical): Each open question has two to four lettered options.
- PRD-M13 (mechanical): A paper whose status is approved has an answer on every question.
- PRD-M14 (mechanical): Each risk has its own id, RSK-01, RSK-02 and so on.
- PRD-M15 (mechanical): Each risk names its kind.
- PRD-M16 (mechanical): A risk kind is fact, code or bet.
- PRD-M17 (mechanical): A risk whose kind is bet names the measure that would show it false.
- PRD-M18 (mechanical): A Risks section that is present holds at least one risk.
- PRD-M19 (mechanical): The PRD states at least one requirement.
- PRD-M20 (mechanical): An Open questions section that is present holds at least one question.
- PRD-M21 (mechanical): Each requirement has an Otherwise field.
- PRD-M22 (mechanical): Each rule has its own id, RUL-01, RUL-02 and so on.
- PRD-M23 (mechanical): Each rule has a Source.
- PRD-M24 (mechanical): A rule Source is brief, context, a question id of this paper, brief and a question id, said: role, date, brought: "the words, exactly", id or no id, date, code: repo/path@commit, or proposed. The role in a said line is named in the programme file.
- PRD-J01 (judgement): Each example can be tested: a person could run it and say pass or fail.
- PRD-J02 (judgement): The PRD states what users can do, not how it is built: no repos, services, tables or technologies.
- PRD-J03 (judgement): Each requirement names every party it affects, including the one on the other side of the action. A party is anyone who gains, loses or must do something because of the action.
- PRD-J04 (judgement): No requirement goes beyond the scope and limits the brief set.
- PRD-J05 (judgement): Nothing unconfirmed is stated as fact: what nobody has confirmed is a rule marked proposed, a risk or an open question. The Answer on a question is its owner's decision, so what it says is confirmed.
- PRD-J06 (judgement): The outcome and its measure are the brief's, with the same numbers.
- PRD-J07 (judgement): No open question asks what the brief or the programme context already answers.
- PRD-J08 (judgement): Every risk of the brief appears as a risk or a question.
- PRD-J09 (judgement): The requirements together are enough to reach each target, and each target names what makes its number move. If one more thing must happen, it is a requirement, a risk or a question.
- PRD-J10 (judgement): Every limit of the brief is kept: a requirement holds it, or the Outcome says how it is counted and at what level.
- PRD-J11 (judgement): Each measure and counted limit says what record it is counted from once the item is live.
- PRD-J12 (judgement): For every requirement it is clear, from its Otherwise or from the Rules, what the person sees when the action does not go as planned: a condition is not met, they are not allowed, it is done twice or by two people at once, something it depends on is missing, or it is undone. A situation that cannot happen is left out. Unless the paper says otherwise, an action that is not allowed changes nothing and the person is told why. A paper need not repeat this.
- PRD-J13 (judgement): Nothing a user would notice is left for a later lane to decide without saying so, including when a thing changes state, who may change it, and who can see whose information. It is decided here, or it is a risk or an open question. A rule marked proposed is a gap only when the rule, as it is written, changes a target or a limit of the brief or a standing choice of the context, costs money, or shows one person's data to another.
- PRD-J14 (judgement): No requirement contradicts another, the programme context, or another approved PRD.
- PRD-J15 (judgement): Every step from a person's first action to the outcome is there, for everyone it affects.
- PRD-M25 (mechanical): Each open question's owner is a role named in the programme file.
- PRD-M26 (mechanical): Each open question has a Kind.
- PRD-M27 (mechanical): Kind is fact, choice, target, limit, money or personal-data.
- PRD-M28 (mechanical): Each open question has a Weighing.
- PRD-M29 (mechanical): An answer comes with a Source.
- PRD-M30 (mechanical): An answer comes with Decided by.
- PRD-M31 (mechanical): An answer comes with a Status.
- PRD-M32 (mechanical): Status is assumed, confirmed, not-known or agreed-open.
- PRD-M33 (mechanical): A confirmed answer on a target, limit, money or personal-data question has Source owner.
- PRD-M34 (mechanical): An approved PRD has no assumed answer.
- PRD-M35 (mechanical): Record, if present, starts with conflict:.
- PRD-J16 (judgement): Each option in a weighing has a gain, a cost and an example.
- PRD-J17 (judgement): The kind of each question is the right one. A question that costs money is not written as choice. A question about a detail inside a target already set is of kind choice and owned by product, unless the context says otherwise. A question has one owner: one that mixes two owners' parts is two questions.
- PRD-M36 (mechanical): Source is owner or recommendation.
- PRD-M37 (mechanical): A confirmed answer has Source owner.
- PRD-M38 (mechanical): An assumed answer has Source recommendation.
- PRD-M39 (mechanical): A Record line that is not a field of a question is a finding.
- PRD-M40 (mechanical): Decided by is a role of the programme file, by a person or by an agent, and the date. It may end with passed on by a role.
- PRD-M41 (mechanical): Each open question has a Reason.
- PRD-J18 (judgement): A requirement changes something for someone. What is already so, or only restates a limit, or only says how something is counted, is not a requirement.
- PRD-J19 (judgement): A cited source says what the paper takes from it. A rule whose source does not say what the rule says is a must-fix finding. On a target, limit, money or personal-data question, a person's word is the answer only if they hold the owner's role, or if they passed on that holder's decision and the paper names both. An agent never passes a decision on.
- PRD-J20 (judgement): What the paper says is what its confirmed answers say, in full. Two confirmed answers that clash are one finding that names both, and does not say which holds.
- PRD-M42 (mechanical): Every behaviour item of the brief is carried by a requirement or a rule.
- PRD-M43 (mechanical): Carries, if present on a requirement, names a behaviour item of the brief.
- PRD-M44 (mechanical): Carries, if present on a rule, names a behaviour item of the brief.
- PRD-M45 (mechanical): A not-known answer comes with Finds out.
- PRD-M46 (mechanical): An approved PRD has no not-known answer except on a fact.
- PRD-M47 (mechanical): An approved PRD with a not-known fact has a risk that names that question.
- PRD-J21 (judgement): Each behaviour of the brief is carried in full: not lost, weakened or narrowed.
- PRD-M48 (mechanical): An id of a standing entry is in the folder of those entries, or quoted once as brought: with its words, id and date, in this paper or an earlier paper of the item.
- PRD-M49 (mechanical): A confirmed question holds none of Options, Weighing, Recommendation and Reason.
- PRD-M50 (mechanical): An agreed-open question has Meanwhile, Look again and Decided by.
- PRD-M51 (mechanical): Every later question of the brief is named in Carries, on a requirement, a rule or a question of its own.
- PRD-M52 (mechanical): Each out of scope entry is whole, and the requirements paper names the brief's entries by id without repeating them.
- PRD-J22 (judgement): An ordinary journey that runs out of scope unnamed is must fix.
- PRD-J23 (judgement): A named edge is finished: the review asks for nothing on what is out.

## review

- Version: 1
- Skill: review-paper
- Role: reviewer

- Section: Findings

- REV-G01 (guarantee): The header names the paper, its format version, the paper reviewed, the round, the verdict and the reviewer.
- REV-G02 (guarantee): The verdict is pass or send-back.
- REV-G03 (guarantee): Each finding names the attribute it breaks, quotes the paper and says why.
- REV-M01 (mechanical): Each finding has its own id, FND-01, FND-02 and so on.
- REV-M02 (mechanical): Each finding is marked must fix, note or ask.
- REV-M03 (mechanical): Each finding is open, fixed or accepted.
- REV-M04 (mechanical): Each finding has a weight and a status.
- REV-M06 (mechanical): A finding of the consistency attribute carries Situation.
- REV-M07 (mechanical): Closed by, when it names a question, names one that is in the paper under review.
- REV-M08 (mechanical): A finding settled not-known and marked fixed names a question that exists and is either not-known for that role, agreed-open by that role, or confirmed by that role.
- REV-M09 (mechanical): Replace and With come together; Replace stands exactly once in the paper; the words are not inside an expectation, a limit, the appetite, a Replaced field, a confirmed answer, the Says of a behaviour, or a question on a target, a limit, money or personal data; and every number in With stands in the paper.
- REV-M10 (mechanical): An ask names an owner and one of the kinds the formats know, in the form Owner <role> and Kind <kind>.
