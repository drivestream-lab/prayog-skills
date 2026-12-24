# Prayog from scratch: build plan

24 December 2026

This document says how prayog-skills v4.0.0 gets built: the phases, what each must achieve, the steps in order, and the tests that prove a phase is finished. It is written to be handed to a coding agent such as Claude or Cursor, one phase at a time. What to build is in the engineering PRD. This document never restates a requirement, it points to its id.

## 1. How to hand this over

### What the builder is given

| Document | Answers | Where |
| --- | --- | --- |
| Engineering PRD | What to build: requirements with ids, file shapes, commands, mounting, structure | `docs/engineering-prd.md` |
| This build plan | In what order, in which phase, and how each phase is proved | `docs/build-plan.md` |
| Constitution | The rules that hold in every phase, loaded by the coding tool on every session | `docs/constitution.md`, section 2 here |

### The instruction to give

One phase per session. The whole instruction is:

> Build phase N of `docs/build-plan.md`. Follow `docs/constitution.md`. Stop at the phase’s exit and write its evidence file. Do not start phase N+1.

### How a builder works a phase

| Step | Action | Why |
| --- | --- | --- |
| 1 | Read the phase, the requirements it lists in the PRD, and the evidence file of the phase before | The builder starts with no memory of earlier sessions |
| 2 | Create branch `scratch.N/<short-name>` from feature/v4-scratch, and open the phase’s PR back into it | One phase is one reviewable change set |
| 3 | For each step of the phase, write the failing test or planted case first, then the code or skill | The constitution requires it, and it keeps every finding code covered |
| 4 | Run the test layers the phase names (section 3) | A phase is proved by its tests, not by the builder’s opinion |
| 5 | Write `docs/phases/scratch.N.md`, the evidence file | The next builder and the person approving read this, not the chat |
| 6 | Open one PR for the phase and stop | A person approves the exit and creates the tag |

### What a builder must not do

- Start the next phase, or build something a later phase owns, because a failed proof can change the design of what follows.
- Change the PRD to fit the code. If a requirement looks wrong, write it under “Questions” in the evidence file with options and a recommendation, and continue with the rest.
- Create a tag. The person tags after reading the evidence.
- Touch the `v3.0.0-rc.9.2` tag, or any repo of the peela programme without being asked.

## 2. Constitution

### Why have one

A builder that starts fresh each session repeats the mistakes the design was made to avoid: a rule typed into a skill, a helper package, a ninth command. The PRD says what to build. The constitution says what must stay true while building, in a form the coding tool loads on every session without being asked.

### One text, three doors

The rules are written once, in `docs/constitution.md`. Each coding tool gets a small file that leads to it, so the rules cannot drift between tools. Claude Code inlines an imported file, so its file is a pointer. Cursor treats a file named in a rule as a place to look and does not inline it, so its rule file carries a generated copy of the text.

| File | Read by | Content |
| --- | --- | --- |
| `docs/constitution.md` | People, and every tool through the files below | The rules |
| `.cursor/rules/constitution.mdc` | Cursor | Header with `alwaysApply: true`, then a generated copy of the text. Never edited by hand |
| `CLAUDE.md` | Claude Code | `@docs/constitution.md` |
| `AGENTS.md` | Other coding agents | One line pointing to `docs/constitution.md` |

These four files are for building prayog-skills. They never ship to a programme, and a test checks that the Cursor copy equals the text and that the other two hold nothing but the pointer.

### The text

The text is in `docs/constitution.md`, its only home. This plan does not repeat it.

### How the constitution is enforced

Most rules are tests, so a builder cannot pass a phase while breaking them. Rules 21, 25 and 26 are judgement and are checked by the person who approves the phase’s PR.

| Rules | Enforced by |
| --- | --- |
| 3, 4, 20 | `tests/test_skills.py`: no path, attribute id, server name or `gh` in any skill, and the length limit |
| 6, 9 | `tests/test_command.py`: only built-in modules are imported, and the suite passes with the network off |
| 7, 8 | `tests/test_command.py`: the list of commands and modules equals PRD section 7 |
| 10, 11 | `tests/test_checker.py`: refusal cases, and all findings reported |
| 13, 16 | `tests/test_checker.py`: every attribute has a case, and judgement cases pass the command clean |
| 14 | The GitHub check: a PR that changes `skills/` or `formats/` must change `evals/` |
| 18, 19 | `tests/test_ship.py`: shipped files equal `release.json`, and no shipped file names an installer |

## 3. How a phase is proved

### Four layers of test

Each phase’s test plan names which layers it needs. A lower layer must pass before the next is run, because each costs more than the one before.

| Layer | What it proves | How it is run | Who can run it | Pass |
| --- | --- | --- | --- | --- |
| T1 Unit | The command and the constitution rules hold | `python3 -m unittest discover -s tests -t .` | The builder | All pass, network off |
| T2 Planted, command | Each guarantee and mechanical attribute is caught, and nothing else fires | Part of T1: every case in `evals/<paper>/cases/` is applied to the clean base and checked | The builder | Each case gives exactly its own code. The clean base gives none |
| T3 Planted, agent | A skill’s judgement works | The skill is run by a coding agent on each judgement case and on the clean case, 5 runs each, in a fresh session with only the files the skill may read. `evals/score.py` scores the output | The builder, if it can start fresh agent sessions. Otherwise the person | At least 9 in 10 faults caught over all runs, clean case passed 5 of 5, no case caught 0 of 5 |
| T4 Programme trial | The phase works on real work | The phase’s skills are used on peela’s INIT-PEL-002 through the mounted harness | The person, or a builder the person gives access to peela | The phase’s own numbers, stated in its exit |

### Rules for running the tests

| Rule | Why |
| --- | --- |
| T3 runs use a fresh session per run, and the reviewing run never sees the case file or the fault’s description | A reviewer that has seen the answer proves nothing |
| A review run is given a folder holding only the paper, the papers its header names, the context files, and the mounted harness | That is all a reviewing skill may read (SK-06). Until `record` exists, the set-up enforces it |
| The model and coding tool used for T3 are written in the evidence file | A catch rate means nothing without them |
| A failed T3 is fixed in the skill or the format, then all cases are run again, not only the failed one | A fix for one case often breaks another |
| Held-back cases are run once, at the end of T3, and never looked at while fixing | They are the only check that the skill was not tuned to its own tests |
| T4 results are compared with the baseline in the PRD, walk 2 on rc.9.2 | A number with no comparison says little |

### The evidence file

Every phase ends with `docs/phases/scratch.N.md`. The person reads this to approve the exit.

```markdown
# scratch.N evidence

## Built
One line per requirement id of this phase: done, or not done and why.

## Tests
T1: the command, and its last lines of output.
T2: number of cases, number passing.
T3: model, tool, a table of case by run (caught, missed, false alarm), totals.
T4: what was run on peela, the numbers, and the baseline beside them.

## Not run
Anything the phase asked for that was not run, and why.

## Exit
Each exit line of the phase: met or not met.

## Questions
Each with options and a recommendation.

## Learned
What the next phase should know. Each item sorted into skill, format,
context or command.
```

### When an exit is not met

The phase is not tagged. The evidence file says which line failed, and the person chooses between fixing within the phase and changing the design. The PRD names the fall-back for each risky assumption, for example splitting review-paper by lane if one reviewer cannot reach the bar.

## 4. The phases

A phase is one release, `v4.0.0-scratch.N`. The order follows the flow of an item, so each phase is proved on the real output of the one before. Requirement ids refer to section 5 of the PRD.

| Phase | Outcome in one line | Riskiest thing it proves |
| --- | --- | --- |
| 0 | The repo is ready to be built by a fresh agent | Nothing new. It removes drift before building |
| 1 | A PRD can be written, checked and reviewed, on a programme mounted by hand | One reviewing skill is good enough |
| 2 | A brief and PRD come from an intake with records kept by the command | Context files stop repeated questions |
| 3 | An initiative is solutionised across repos | “Not known” instead of a guess when the code graph cannot answer |
| 4 | The board shows the initiative from approved papers | GitHub over MCP can do everything the board needs |
| 5 | A wave builds and merges after one approval | One wave record replaces a review per repo |
| 6 | An item closes and a small fix takes a short path | Learnings can be sorted into four homes |
| 7 | The same initiative runs in all four environments | Agents can run with a person only approving |
| 8 | A programme moves to a new release mid-initiative | Approved papers survive untouched |

### Phase 0: make the repo ready

**Outcome.** A fresh coding agent can open the repo, load the constitution and find the PRD, the plan and a passing test suite. The branch holds only what matches the PRD, and nothing of rc.9.2.

**Starts from.** Branch `feature/v4-scratch`, cut from the rc.9.2 tag. Its first commit removes every file, so a builder cannot copy old patterns, and the tag keeps the old line readable. Its second commit holds only the instructions: the constitution, the PRD, this plan and the three door files. An earlier trial slice sits on branch `claude/project-thread-xk7sdb`: formats for brief, PRD and review, the checker, `check`, `checklist`, two skills, 37 planted cases and 21 passing tests. It is a source to carry across, not a base.

| Step | Build | Files |
| --- | --- | --- |
| 0.1 | Carry across the paper reader, the format reader and the general checker, each with its tests, reading every file against the PRD first | `prayog/paper.py`, `formats.py`, `checker.py`, `tests/test_checker.py` |
| 0.2 | Carry across the three formats and the planted cases. Move the test base’s context from one file to a `context/` folder | `formats/`, `evals/` |
| 0.3 | Carry across `cli.py` with `check` and `checklist` only. `path` and `codes` are not carried. Listing codes becomes a helper for tests | `prayog/cli.py`, `bin/prayog` |
| 0.4 | Carry across the two skills and their tests, and add the tests for no paper path and no server name | `skills/`, `tests/test_skills.py` |
| 0.5 | Add the constitution tests that can already pass: built-in modules only, network off, the command list, and the Cursor rule equal to the constitution | `tests/test_command.py` |
| 0.6 | Add the test workflow, `VERSION`, a short `README.md` and the licence, which is the MIT licence the repo already had | `.github/workflows/test.yml` |
| 0.7 | Read the decision files already in `docs/decisions/` against the PRD. Add a file for any decision the PRD relies on that has none. Never edit an agreed file | `docs/decisions/` |

| Layer | Test | Pass |
| --- | --- | --- |
| T1 | Whole suite | All pass with the network off |
| T2 | The 37 existing cases | Unchanged results |

**Exit.** The suite passes. `prayog` accepts only `check` and `checklist`. Every file on the branch is named by the PRD’s project structure. A new session of Cursor and of Claude Code each shows the constitution loaded. The command does nothing the trial slice did not do. Tests, documents and the layout of the test base did change.

**Needs from the person.** Agreement to the PRD and this plan. The person gave it on 24 December 2026, and the builder copies this line into the evidence file. Nothing else.

### Phase 1: scratch.1, a reviewed PRD on a hand-mounted programme

**Outcome.** A product manager, person or agent, turns an approved brief into a PRD that passes the command and one independent review in at most two rounds.

**Requirements.** PF-01 to PF-07, CM-01 to CM-08 (first form), SK-01 to SK-05, SK-07, CX-02, CX-03, MS-01, MS-02, MT-01 to MT-06, VR-01.

| Step | Build | Test written first |
| --- | --- | --- |
| 1.1 | `release.json` and the ship test | `tests/test_ship.py`: shipped files equal the list, no installer named |
| 1.2 | `next` in its first form: from the papers present in this repo it names the skill, its inputs and where its output goes. The two skills already ask it for the output path | `tests/test_next.py`: no brief, brief in review, brief approved with no PRD, PRD in review with no review |
| 1.2a | `mount`, with `--role`, `--skills-dir`, `--dry-run`, `--check` and `--json`, for the three roles. It places one copy of the skills. The first `prayog.toml` example holds only `programme` and `release` | `tests/test_mount.py`: layout by role, mounting twice changes nothing, a paper is never touched, a hand edit is caught, no commit is made |
| 1.2b | The first check workflow, `workflows/prayog-check.yml`: runs `mount --check`, and `check` on every paper a PR changes. Nothing about the board yet | Run on a test repo, result recorded |
| 1.2c | This repo’s test workflow fails a PR that changes `skills/` or `formats/` without changing `evals/` | Tried with one such PR, result recorded |
| 1.3 | `docs/mounting.md` and `docs/programme-needs.md` | The examples in the document are run by `tests/test_docs.py` |
| 1.4 | Run the Agent Skills validator on both skills and fix what it reports | The validator’s result is recorded. If it needs a package, it runs outside the suite |
| 1.5 | Add held-back PRD cases: 4 judgement, 1 clean, on a second made-up item | T2 confirms they pass the command clean |
| 1.6 | Run T3 on review-paper. Fix the skill or the PRD format until the bar is met | The 8 judgement cases and the clean case, 5 runs each |
| 1.7 | Run T3 on write-requirements: from the base brief and context, 5 runs | Each PRD passes `check`, is within the size limit, and asks nothing the context answers |
| 1.8 | Compare review-paper with rc.9.2’s readiness check on the same faults | The old check is run from a separate checkout of the rc.9.2 tag, outside this branch. It reads equivalent papers, and the results are put side by side |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite, including mount and ship tests | All pass |
| T3 | review-paper on 8 judgement cases and 1 clean, 5 runs each, then the held-back cases once | At least 36 of 40 caught, clean 5 of 5, no case at 0 of 5. Held-back: at least 3 of 4, clean passed |
| T3 | write-requirements, 5 runs | 5 of 5 pass `check` with no question the context answers |
| T4 | The person mounts from a checkout of the phase’s branch, at the commit named in the evidence file, on peela-meta, using `docs/mounting.md` alone, writes a brief for INIT-PEL-002 by hand, runs write-requirements then review-paper | PRD approved in at most 2 rounds, within the size limit of its format, fewer than 14 questions to the owner. Baseline: 5 rounds, 14 questions, 73 KB |

**Exit.** All four rows pass, and the mounting document needed no help beyond its own text. If review-paper misses the bar after three fix cycles, stop and report: the fall-back is a reviewer per lane, which changes phases 3 to 5.

**After the proof.** The person merges the phase’s PR and puts the tag on `feature/v4-scratch`. Mounting again from the tag must change no file, and `mount --check` shows it.

**Needs from the person.** Peela cleaned, about an hour for T4, a decision on which model reviews (PRD Q-05), and a decision on how a question reaches a person (PRD Q-02). Until Q-02 is decided the builder uses the PRD’s recommendation: the coding tool’s chat when a person steers, with the answer written into the paper.

### Phase 2: scratch.2, from intake to PRD with records

**Outcome.** A raw intake becomes an approved brief and PRD. The command says what is next and keeps the item and run records, so nobody maintains state by hand.

**Requirements.** CM-08, CM-09, SK-06, SK-08 (shape-item), FL-01 (brief, PRD), CX-01, CX-04 to CX-06, AP-01, AP-02, MS-03 to MS-05, DC-01 to DC-04.

| Step | Build | Test written first |
| --- | --- | --- |
| 2.1 | Format for a context file, and planted cases for it | Cases: a fact with no source, an unreadable file |
| 2.2 | `record`: writes `item.json` and a line in `runs/` | `tests/test_record.py`: shapes of PRD section 6, only this command writes them, a status it is not given is refused |
| 2.3 | `next` reads the item record and the round limit | `tests/test_next.py`: a table of states (no brief, brief in review, brief approved, PRD has findings, two rounds used) and the expected answer for each |
| 2.4 | shape-item: turns an intake into a brief and sizes the item | Planted cases for the brief’s judgement attributes, then T3 |
| 2.5 | Both existing skills start with `next` and end with `record` | `tests/test_skills.py`: every skill names both |
| 2.6 | The approval check for paper PRs: approving review by an allowed person, not the author | `tests/test_approval.py` on recorded PR states passed in as files |
| 2.7 | The documentation set, with the two generated documents | `tests/test_docs.py`: generated copies are current |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | shape-item on its judgement cases, 5 runs each | 9 in 10, clean 5 of 5 |
| T3 | The chain shape-item, write-requirements, review-paper on the made-up item, started only from `next`, 3 times | Each run ends with an approved-ready PRD, a complete `item.json` and one run line per skill run, with no file edited by hand |
| T4 | On peela: the INIT-PEL-002 intake through to an approved PRD. One policy answer from the sponsor is proposed as a context change | No question that the context answers. At most 2 rounds. A PR to `context/` exists |

**Exit.** All rows pass, and a person who was not involved can tell the state of INIT-PEL-002 from `next` alone.

**Needs from the person.** The intake and context text for peela placed in peela-meta, and answers to the sponsor’s questions during T4.

### Phase 3: scratch.3, the solution across repos

**Outcome.** A tech lead, person or agent, turns an approved PRD into an impact map, a design and contracts in the solution design repo, using outside tools only through named capabilities.

**Requirements.** SK-08 (map-impact, write-design, write-contract), FL-01 (solution), CX-07, TL-01 to TL-04, TL-06.

| Step | Build | Test written first |
| --- | --- | --- |
| 3.0 | The service catalogue, `services.toml`, with its example and its format of three statuses. A programme of only a meta and a solution design repo is valid | `tests/test_services.py`: zero service repos, a proposed repo, a retired repo, an entry removed (refused) |
| 3.1 | Capabilities in `prayog.toml`: shape, allowed tools, write flag, roles, what to do when missing | `tests/test_programme_file.py`: a bad file is refused with the line named |
| 3.2 | `next` lists the capabilities a step needs and refuses an undeclared one | New rows in the `next` state table |
| 3.3 | Formats for impact, design and contract, each with planted cases | T2 for every attribute |
| 3.4 | map-impact, one run per repo. A repo is “not impacted” only on a fresh, cross-repo-linked answer | Judgement cases, including a stale index and a repo the graph has never linked |
| 3.5 | write-design and write-contract, one run per contract | Judgement cases, including a contract change that would break a reader |
| 3.6 | review-paper is given the three new checklists. No change to its text is expected | T3 on the new judgement cases |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | The three new skills and review-paper on the new cases, 5 runs each | 9 in 10 per skill, clean cases 5 of 5 |
| T3 | map-impact with a stand-in code graph that reports “stale”, “never linked” and “down” | “Not known” in the first two, a stop in the third, never a guess |
| T4 | On peela: impact, design and contracts for INIT-PEL-002, with the real code graph | Approved in the solution design repo in at most 2 rounds per paper. The impacted repos match what a person lists independently beforehand |

**Exit.** All rows pass, and review-paper needed no new text to review three more kinds of paper. If it did, record how much, because that tests assumption A-01 again.

**Needs from the person.** The code graph and company graph reachable from where T4 runs, and their MCP settings. The independent list of impacted repos.

### Phase 4: scratch.4, specs, the plan and the board

**Outcome.** Each impacted repo has an approved spec, and anyone can follow the initiative on the GitHub board, which is written only from approved papers.

**Requirements.** SK-08 (write-spec), CM-10, CM-11, FL-02 to FL-05, TL-05.

| Step | Build | Test written first |
| --- | --- | --- |
| 4.1 | Format for a spec and its tasks, with planted cases | T2, and judgement cases such as a task that needs something no contract offers |
| 4.2 | write-spec, one run per repo | T3 |
| 4.3 | `board`: tickets, PR text and what blocks what, computed from approved papers | `tests/test_board.py`: a made-up programme of 5 repos at each stage of approval, with the expected output stored. Same output on every run |
| 4.4 | `board` with a file of GitHub’s state: every difference listed | Cases: edited title, missing ticket, extra ticket, wrong link, a task removed from a spec |
| 4.4a | Repos that join and leave: a proposed repo gets a "create repo" ticket that blocks its spec, and open tickets in a retired repo are reported | Cases in `tests/test_board.py` for PS-03 to PS-05 |
| 4.5 | The check workflow grows: reads GitHub, passes the state to `board`, `check` and `mount --check` | Run on a test repo, results recorded |
| 4.6 | The “write tickets” and “open PR” capabilities, used by the skills through GitHub’s MCP server | T4 only. Nothing in T1 may reach the network |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | write-spec, 5 runs per case | 9 in 10, clean 5 of 5 |
| T3 | Order test: 16 repos, specs approved in 20 random orders | `board` gives a valid “blocked by” set after every approval, and the same final set in all 20 |
| T4 | On peela: specs for the impacted repos, board seeded after the brief, the design and each spec | The board shows initiative, repos and tasks with links. A hand-edited ticket is reported within one check run. The logs show no `gh` call |

**Exit.** All rows pass. Every claim in assumption A-03 is now tried for real: tickets, sub-tickets, “blocked by” links across repos and board items, all over MCP. Each one that failed is listed with the fall-back used.

**Needs from the person.** A project board and branch rules on peela, set up by an installer or by hand from `docs/programme-needs.md`. GitHub’s MCP server connected with the allowed tools.

### Phase 5: scratch.5, build and merge a wave

**Outcome.** Builders implement tasks, changes are reviewed, a wave is verified across repos, and one approval merges it everywhere.

**Requirements.** SK-08 (build-task, review-change, verify-wave), CM-12, FL-07, FL-08, AP-03, AP-04.

| Step | Build | Test written first |
| --- | --- | --- |
| 5.1 | Planted faults for code changes: a small made-up service with seeded faults in its changes | Cases: a change that breaks a contract’s reader, a missing test, work outside the task |
| 5.2 | build-task, one run per task, test first | T3 on the made-up service |
| 5.3 | review-change | T3 on the seeded changes |
| 5.4 | `wave`: the PRs and commits of a wave, and with their state passed in, what differs | `tests/test_wave.py`: a commit changed after approval is named |
| 5.5 | verify-wave: the journey works across repos | T3: a wave where each repo passes alone and the journey fails |
| 5.6 | The wave check in the workflow, and automatic merge held until the wave record is approved | Tried on test repos |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | review-change and verify-wave on seeded faults, 5 runs each | 9 in 10, clean 5 of 5 |
| T3 | build-task on 5 tasks of the made-up service | Each ends with passing tests and a change inside its task |
| T4 | On peela: wave 1 of INIT-PEL-002 | Every impacted repo merges after one approval. Each repo’s tests pass after each merge. No agent role held a merge tool |

**Exit.** All rows pass, and assumption A-04 is tried for real.

**Needs from the person.** Peela’s service repos need enough code for a first journey, and approval of the wave record.

### Phase 6: scratch.6, release, close and the short paths

**Outcome.** An initiative is released and closed with its learnings sorted, a blocked item can be freed, a risky paper can be challenged, and a small fix does not pay for the full path.

**Requirements.** SK-08 (write-release, close-item, unblock-item, challenge-paper), FL-06, and `learn` in PRD section 7.

| Step | Build | Test written first |
| --- | --- | --- |
| 6.1 | Formats for release and close, with planted cases | T2, T3 |
| 6.2 | `learn`: run records of an item by the five signals | `tests/test_learn.py` on stored run records |
| 6.3 | write-release and close-item | T3. close-item must sort each learning into skill, format, context or command |
| 6.4 | challenge-paper: argues against a paper before it is approved | T3: a design with a hidden flaw. The challenger never sees the review |
| 6.5 | unblock-item: finds why an item is stuck and names who must act | T3: stuck states such as a round limit reached, a missing capability, an unanswered question |
| 6.6 | The three sizes of path in `next` | New rows in the `next` state table for each size |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | The four skills on their cases, 5 runs each | 9 in 10, clean 5 of 5 |
| T4 | On peela: INIT-PEL-002 released and closed | Each learning has one home. Those for the programme are PRs to `context/` |
| T4 | On peela: one small fix on the short path | It runs shape-item, build-task and review-change only, and is merged |

**Exit.** All rows pass, and all 14 skills have been used at least once on peela.

**Needs from the person.** A small real fix for the short path, and review of the learnings.

### Phase 7: scratch.7, the four environments

**Outcome.** The same skills and papers work whether a person or software starts each step, with the differences held in `prayog.toml`.

**Requirements.** EX-01 to EX-03, and outcome O-1 of the PRD.

| Step | Build | Test written first |
| --- | --- | --- |
| 7.1 | Settings per lane in `prayog.toml`: who starts, who answers, who approves, limits | `tests/test_programme_file.py` |
| 7.2 | `next` honours the limits on rounds, cost and builders at once | State table rows: a third round is never offered |
| 7.3 | The example runner workflow: on each event, call `next`, start the agent step it names | Tried on test repos with a stand-in agent |
| 7.4 | The answering agent: answers a question only by quoting the context, otherwise passes it to the sponsor | T3: questions the context answers, and ones it does not |
| 7.5 | Expected results written before the runs: the acceptance cases for the second initiative | Stored in the evidence file before T4 starts |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | The runner on the made-up item with a stand-in agent | It starts exactly the steps `next` names and stops at each limit |
| T3 | The answering agent, 5 runs per question | It never answers a question the context does not cover |
| T4 | A second peela initiative, run once in each of the four environments from the same brief | All four finish. Rounds, questions, escapes and cost are tabled side by side against the expected results |

**Exit.** All rows pass. The comparison table is the input to the person’s decision on which environments may be used for real work.

**Needs from the person.** A second initiative for peela, the choice of what the runner starts agents with, and four runs’ worth of approvals.

### Phase 8: scratch.8, moving to a new release

**Outcome.** A programme part-way through an initiative moves to a new release with no approved paper changed, and the harness can be taken out cleanly.

**Requirements.** VR-02 to VR-05, MT-07, and outcome O-7 of the PRD.

| Step | Build | Test written first |
| --- | --- | --- |
| 8.1 | A format change made on purpose: PRD format 2 | Cases for the new attribute |
| 8.2 | The command reads the previous format version | `tests/test_formats.py`: a format 1 PRD still passes, a format 0 paper is refused |
| 8.3 | `mount` of a newer release: the dry run lists files, format versions and draft papers on the old format | `tests/test_mount.py`: a made-up programme with one approved and one draft PRD |
| 8.4 | `mount --remove` | Papers, context and records are unchanged after it |
| 8.5 | `release.json` marks each change as no action, automatic, or needs a person | `tests/test_ship.py`: every changed format appears in the list |
| 8.6 | `Write the release candidate's change list` | The suite still passes |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | write-requirements on a draft PRD of format 1 after the new release is mounted | The draft is brought to format 2 and passes `check` |
| T4 | On peela, mid-initiative: mount scratch.8 over scratch.7 in every repo, from the dry run | `git log` shows no change to any approved paper. Work continues with `next` |

**Exit.** All rows pass. The first release candidate can then be cut from this state.

**Needs from the person.** A time when peela has an initiative in progress, and approval of the mount PRs.

## 5. What is still open in this plan

| # | Open point | Recommendation |
| --- | --- | --- |
| 1 | Who runs T3 when the builder cannot start fresh agent sessions | The builder writes a script that prints the exact prompt per run, and the person or a second agent runs them. Results go in the evidence file either way |
| 2 | Whether the builder may work on peela for T4 | Yes from phase 2, on branches only, once the person has cleaned peela. Phase 1’s T4 is done by the person, because it proves the mounting document works without help |
| 3 | The bar of 9 in 10 | Keep it through phase 2, then set it per skill from what phases 1 and 2 measured |
| 4 | Phases 5 to 8 are less certain than 1 to 4 | Re-read each phase against the evidence of the one before, and change the plan by PR before starting it |
