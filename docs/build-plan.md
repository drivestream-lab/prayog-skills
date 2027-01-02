# Prayog from scratch: build plan

24 December 2026

This document says how prayog-skills v4.0.0 gets built: the phases, what each must achieve, the steps in order, and the tests that prove a phase is finished. It is written to be handed to a coding agent such as Claude or Cursor, one phase at a time. What to build is in the engineering PRD. This document points to requirements by id and never restates one. Where the two disagree, the PRD wins on what to build and this plan wins on when.

## 1. How to hand this over

### What the builder is given

| Document | Answers | Where |
| --- | --- | --- |
| Engineering PRD | What to build: requirements with ids, file shapes, commands, mounting, structure | `docs/engineering-prd.md` |
| This build plan | In what order, in which phase, and how each phase is proved | `docs/build-plan.md` |
| Constitution | The rules that hold in every phase, loaded by the coding tool on every session | `docs/constitution.md` |
| Decisions | Why each choice was made, with the options tested and the evidence | `docs/decisions/` |

### The instruction to give

One phase per session. The whole instruction is:

> Build phase N of `docs/build-plan.md`. Follow `docs/constitution.md`. Your target is the phase's acceptance table. Stop when your lines of it are met, write the evidence file, and open the PR. Do not start phase N+1.

### Who does what in a phase

There are three parties, and they do not swap work. The person can overturn any decision of the lead.

| Party | Does | Never does |
| --- | --- | --- |
| Builder: a coding agent | Builds the phase, runs test layers T1 to T3, writes the evidence file, fixes review findings | Reviews its own work, walks peela, merges, tags |
| Lead and reviewer: a second agent that did not build | Oversees the whole build. Keeps the documents true, settles a design question the builder raises when it stays inside what the person has agreed, and records each as a decision file. Reads every phase's PR critically and writes findings | Writes or changes code, skills or formats. Decides anything that changes the person's goal, or that cannot be undone |
| Person | Walks the lane on peela, by hand or with an agent. Merges and tags | |

### The order inside a phase

| Step | Who | Action | Why |
| --- | --- | --- | --- |
| 1 | Builder | Reads `docs/architecture.md`, the phase, the requirements it lists in the PRD, and the evidence file of the phase before | The builder starts with no memory of earlier sessions |
| 1a | Builder, then reviewer and person | From phase 2 on: the design step. The builder proposes answers to the open questions the PRD marks for this release (section 12), with the formats of the lane, as a PR to the PRD. The reviewer reads it, the person agrees it, and it merges before any code | Later lanes are outlined, not detailed. Their detail is decided when the walks before them have been done, not guessed today |
| 2 | Builder | Creates the phase's branch, by the exact name in section 4, from the current head of `feature/v4-scratch` | One phase is one reviewable change set |
| 3 | Builder | For each step of the phase, writes the failing test or planted case first, then the code or skill | The constitution requires it, and it keeps every finding code covered |
| 4 | Builder | Runs test layers T1 and T2 and the short rounds of T3: each case once, and the reviewer reads the papers. Writes `docs/phases/scratch.N.md`, opens one PR into `feature/v4-scratch`, and stops | Quick feedback improves the papers. Counting repeat runs on a paper that is about to change proves nothing |
| 5 | Reviewer | Reviews the PR (section 3) and posts findings, each marked must-fix or note | The person's time on peela is the most expensive test. A critical read first removes what a reader can find |
| 6 | Builder | Fixes every must-fix finding, with a test first where the finding is a behaviour | A finding fixed without a test comes back |
| 7 | Agents, then person | Agents walk the lane on peela first (T4): fresh sessions started only from `next`, from a checkout of the phase's branch, with no person in them. The person confirms or overturns the assumed answers and reads the papers. Then the person walks the lane themself on the same build | The goal is an organisation of agents, so a lane is proved by agents first. The person's walk then tests what only a person can: whether it is usable by one |
| 7a | Builder | Turns what the walk taught into planted cases, fixes, and then runs the full T3 sets and the held-back cases once. Their pass marks are not lowered and are required for the merge | The proof is run once, on the skills and formats that will be tagged, and not on a version the walk is about to change |
| 8 | Person | Merges the PR and tags `v4.0.0-scratch.N` on `feature/v4-scratch` | Mounting again from the tag must change no file, and `mount --check` shows it |

### When two sentences disagree

These documents were reviewed many times and a reader can still find two sentences that pull apart. That does not stop a phase. The order is:

1. The more specific text wins over the more general. A field-by-field list, a key table or a JSON shape wins over a summary row, an overview table or a sentence elsewhere.
2. The PRD wins over the plan on what to build, and the plan over the PRD on when.
3. The builder follows the winner, writes the disagreement under "Questions" in the evidence file in one line, and carries on.
4. The lead fixes the document while reviewing the phase's PR.

A disagreement stops a phase only when no reading can be built and tested, or when it touches the constitution. From 24 December 2026 the documents for phases 0 and 1 are frozen: they change through this route, not through another read-through before code.

### What a builder must not do

- Start the next phase, or build something a later phase owns, because a failed proof can change the design of what follows.
- Change the PRD to fit the code. If a requirement looks wrong, write it under "Questions" in the evidence file with options and a recommendation, and continue with the rest.
- Create a tag. The person tags after the walk.
- Touch the `v3.0.0-rc.9.2` tag, or any repo of the peela programme without being asked.

## 2. Constitution

The text is in `docs/constitution.md`, its only home. This plan does not repeat it.

### Why have one

A builder that starts fresh each session repeats the mistakes the design was made to avoid: a rule typed into a skill, a helper package, a ninth command. The PRD says what to build. The constitution says what must stay true while building, in a form the coding tool loads on every session without being asked.

### One text, three doors

| File | Read by | Content |
| --- | --- | --- |
| `docs/constitution.md` | People, and every tool through the files below | The rules |
| `.cursor/rules/constitution.mdc` | Cursor | Header with `alwaysApply: true`, then a generated copy of the text. Never edited by hand. Cursor does not inline a file that a rule only names |
| `CLAUDE.md` | Claude Code | `@docs/constitution.md`. Claude Code inlines an imported file |
| `AGENTS.md` | Other coding agents | One line pointing to `docs/constitution.md` |

These files are for building prayog-skills and never ship to a programme.

### How the constitution is enforced

Most rules are tests, so a builder cannot pass a phase while breaking them. Rules 21, 25 and 26 are judgement, and the reviewer checks them.

| Rules | Enforced by |
| --- | --- |
| 3, 4, 20 | `tests/test_skills.py`, from phase 1: no path, attribute id, server name or `gh` in any skill, and the length limit |
| 6, 9 | `tests/test_command.py`: only built-in modules are imported, and none from the test's list of modules that can open a network connection. This is also the proof of CM-07 |
| 5 | `tests/test_command.py`, from phase 1: no module of the command contains the name of a paper or of a skill |
| 7, 8 | `tests/test_command.py`: every command the program accepts is in PRD section 7, the set equals the list this plan gives for the phases built so far, and each has its own module |
| 10, 11 | `tests/test_checker.py`: refusal cases, and all findings reported |
| 13, 16 | `tests/test_checker.py`: every attribute has a case, and judgement cases pass the command clean |
| 14 | This repo's own test workflow, `.github/workflows/test.yml`, from phase 1: a PR that changes `skills/` or `formats/` must change `evals/` |
| 18, 19 | `tests/test_ship.py`, from phase 1: shipped files equal `release.json`, and no shipped file names an installer |
| The three doors | `tests/test_command.py`: the Cursor copy equals the text, and the other two hold nothing but the pointer |

## 3. How a phase is proved

### Four layers of test

A lower layer must pass before the next is run, because each costs more than the one before.

| Layer | What it proves | How it is run | Who runs it | Pass |
| --- | --- | --- | --- | --- |
| T1 Unit | The command and the constitution rules hold | `python3 -m unittest discover -s tests -t .` | Builder | All pass |
| T2 The form of a paper | Each form line of each format is caught, and nothing else fires | Part of T1: one test goes through every form line of every format, breaks the sound paper in the way of its kind of rule, and checks. Each kind of rule has one faulty and one sound example (from step 1.26; before it, every case in `evals/<paper>/cases/`) | Builder | Each line gives exactly its own code. The sound paper gives none |
| T3 Planted, agent | A skill's judgement works | The skill is run by a coding agent on each judgement case and on the clean case, 5 runs each, from the folders and prompts `evals/run.py` makes. `evals/score.py` scores the output. From step 1.26 the cases are those `evals/situations.toml` asks for, run and scored by the one runner and the one scorer | Fresh sessions started outside the builder's own session, never the session that built or tuned the skill | At least 9 in 10 faults caught over all runs, clean case passed 5 of 5, no case caught 0 of 5 |
| T4 Lane walk | The lane works on real work | The person walks the phase's lane on peela through the mounted harness | Person | The person's lines of the phase's acceptance table |

### Rules for the agent tests

| Rule | Why |
| --- | --- |
| Every agent run works in a folder where the harness was placed by `mount`, and the runner puts no `prayog` on `PATH`. The run's log must show the mounted command's release | On peela nobody sets `PATH`. A test that does hides whether a skill can reach the command at all, and lets an agent run some other copy |
| A fresh session per run. A reviewing run never sees the case file or the fault's description | A reviewer that has seen the answer proves nothing |
| A run is given a folder holding only what the skill may read: for a review, the paper, the papers its header names, the context files and the mounted harness | That is all a reviewing skill may read (SK-06) |
| The model and coding tool are written in the evidence file | A catch rate means nothing without them |
| A failed case is fixed in the skill or the format, then all cases are run again. While a paper's shape is still changing, short rounds come first: few runs, and a person or the reviewer reads the papers. The full set is run once the papers read well | A fix for one case often breaks another. But a full set run on a paper that is about to change proves nothing about the paper that replaces it |
| Held-back cases are run once, at the end of T3, and never read while fixing (MS-05) | They are the only check that the skill was not tuned to its own tests |
| The reviewer reads each held-back clean case for fairness before it is run. The builder does not | A clean case that holds a real fault fails a good skill, and nobody tuning the skill may look at it to find out |
| Every output of every agent run is committed with the evidence file | A catch rate that cannot be recounted from the outputs is a claim, not proof |
| A scoring script that cannot judge an output reports it as not judged. It never counts it as caught or as passed | A check that cannot read its input must not pass by default (constitution rule 10) |

### The review before the walk

The reviewer reads the PR against the documents and looks for what the tests cannot show.

| The reviewer checks | Example of a finding |
| --- | --- |
| Each requirement id of the phase against the code | "CM-02: the checker returns after the first header finding, `checker.py` line 61" |
| Every constitution rule | "Rule 4: write-requirements names the folder of the PRD" |
| Whether each test proves what it claims | "The mount test passes on an empty folder and never mounts over existing papers" |
| Whether the planted faults are fair | "Case prd-states-solution is caught by the word 'database' alone. A real paper would not be so plain" |
| Rules that have two homes | "The fields of a question are in the format and again in the skill" |
| Anything built that the phase did not ask for | "`next` reads lane settings, which belong to phase 6" |
| The evidence file against what was really run | "T3 is reported for 5 runs per case and the table shows 3" |

Each finding gives the file and line, the reason, and must-fix or note. The reviewer posts them as a review on the PR and writes `docs/phases/scratch.N-review.md` with the same findings and their final state. The reviewer does not change any other file.

### The evidence file

Every phase ends with `docs/phases/scratch.N.md`, written by the builder.

```markdown
# scratch.N evidence

## Agreement
What the person agreed before the phase, with the date.

## Built
One line per requirement id of this phase: done, or not done and why.

## Tests
T1: the command, and its last lines of output.
T2: number of cases, number passing.
T3: model, tool, a table of case by run (caught, missed, false alarm), totals.

## Not run
Anything the phase asked for that was not run, and why.

## Exit
Each line of the phase's acceptance table, by its number: met or not met, and where the proof is.
The person's lines are filled after the walk.

## Questions
Each with options and a recommendation.

## Learned
What the next phase should know. Each item sorted into skill, format,
context or command.
```

### How a delivery is accepted

Each phase carries an acceptance table. It is the whole of what "finished" means, and a coding agent can read it as its target before it writes a line.

| Gate | Who | Accepts on | Result |
| --- | --- | --- | --- |
| 1. Built and tested | Builder | The builder's lines of the acceptance table, each with its proof in the evidence file | The PR is opened. A line the builder cannot meet is written as not met, never left out |
| 2. Reviewed | Reviewer | The reviewer's lines, and no open must-fix finding | The PR is ready for the walk |
| 3. Walked | Person | The person's lines, measured on peela | The PR is merged and the tag is made |

Every line names what must be true, where the proof is, and who checks it. Nothing is accepted on a statement alone: a line with no proof in the place it names is not met.

### When a line is not met

The phase is not merged and not tagged. The evidence file says which line failed, and the person chooses between fixing within the phase and changing the design. The PRD names the fall-back for each risky assumption, for example splitting review-paper by lane if one reviewer cannot reach the bar.

## 4. The phases

Phase 0 lays the foundation. Phases 1 to 5 are one lane of delivery each, and each ends with a tag that gives peela one more complete lane. Phases 6 and 7 add no lane: they run the lanes with agents, and on a new release.

| Phase | Tag | Lane | The walk on peela | Riskiest thing it proves |
| --- | --- | --- | --- | --- |
| 0 | none | Foundation | none | The documents alone are enough for a builder |
| 1 | scratch.1 | Product | Intake to an approved brief and PRD | One reviewing skill is good enough, and context stops repeated questions |
| 2 | scratch.2 | Solution | PRD to approved impact, design and contracts | "Not known" instead of a guess when the code graph cannot answer |
| 3 | scratch.3 | Spec and plan | Specs per repo, the plan, the board seeded | GitHub over MCP can do everything the board needs |
| 4 | scratch.4 | Build | A wave built, reviewed, verified and merged | One wave record replaces a review per repo |
| 5 | scratch.5 | Release | Released, closed, learnings sorted. One small fix on the short path | Learnings can be sorted into four homes |
| 6 | scratch.6 | All lanes, agents running | A second initiative in each execution environment | Agents can run with a person only approving |
| 7 | scratch.7 | All lanes, new release | Peela moves release mid-initiative | Approved papers survive untouched |

The branch of each phase has a fixed name. The builder creates exactly this branch and no other, and its one PR goes into `feature/v4-scratch`.

| Phase | Branch | Tag after the merge |
| --- | --- | --- |
| 0 | `scratch.0/foundation` | none |
| 1 | `scratch.1/product-lane` | `v4.0.0-scratch.1` |
| 2 | `scratch.2/solution-lane` | `v4.0.0-scratch.2` |
| 3 | `scratch.3/spec-and-plan-lane` | `v4.0.0-scratch.3` |
| 4 | `scratch.4/build-lane` | `v4.0.0-scratch.4` |
| 5 | `scratch.5/release-lane` | `v4.0.0-scratch.5` |
| 6 | `scratch.6/agents-running` | `v4.0.0-scratch.6` |
| 7 | `scratch.7/new-release` | `v4.0.0-scratch.7` |

A design step, from phase 2 on, is a PR of its own on `scratch.N/design`, merged before the phase's branch is cut. Fixes after a review go on the phase's branch, never on a new one. A branch is deleted once its PR is merged. No other branch whose name starts with `scratch.` is created.

The commands arrive like this, and the command test of each phase uses this list:

| Phase | Commands the program accepts at its exit |
| --- | --- |
| 0 | `check`, `checklist` |
| 1 | + `next`, `record`, `mount` |
| 2 | no new command |
| 3 | + `board` |
| 4 | + `wave` |
| 5 | + `learn` |

### Phase 0: foundation

**Outcome.** A fresh coding agent can open the repo, load the constitution and find the PRD, the plan and a passing test suite. The repo holds a paper reader, a format reader, a general checker and the first formats, all matching the PRD.

**Starts from.** The current head of `feature/v4-scratch`, which holds only the documents. An earlier branch of the name `scratch.0/foundation`, cut from older documents, was deleted from GitHub on 24 December 2026. A clone that still has a local branch of that name deletes it first with `git branch -D scratch.0/foundation`, then cuts the new one from the current head of `feature/v4-scratch`. An earlier trial sits on branch `claude/project-thread-xk7sdb`: formats for brief, PRD and review, a checker with ten rule types, `check`, `checklist`, `path`, `codes`, two skills that call `path`, 37 planted cases and 21 tests. It was written before the PRD was finished. It is a source to carry from, not a base, and only in this phase (constitution rule 24).

**Requirements.** PF-01 to PF-09, CM-01 to CM-05, CM-07, MS-01. Two of these have a part that needs `next` or a skill, and that part is proved in phase 1: the skill test of PF-01, the `next` example and skill test of PF-05, and the review example of PF-08. The evidence file marks them "done except the phase 1 part".

**No skill in this phase.** The trial's two skills call `path`, which is not carried, and their replacement `next` is built in phase 1. A skill that names a command the program refuses is worse than no skill, so phase 0 carries none. Phase 1 writes its three skills from the PRD and the formats.

**Which duty wins when carrying.** The PRD wins. Each carried file is read against the PRD first and changed where they differ. Where a format or a case had to change, the evidence file lists it. The test of the carry is not "the trial's results are unchanged". It is: every attribute of every format has a case, and every case gives exactly its own code.

| Step | Build | Files |
| --- | --- | --- |
| 0.1 | Carry the paper reader, the format reader and the general checker, with their tests. Keep them general from the start: rule types in one table, no branch on a paper's name. Change what the PRD changed, such as `min-items` not firing on an absent section and the required keys of a format. Add the two rule types the PRD has and the trial lacks, `field-count` and `field-when`, each with a planted case first | `prayog/paper.py`, `formats.py`, `checker.py`, `tests/test_checker.py` |
| 0.2 | Carry the three formats and the planted cases, and bring them to the PRD: the status values and their rule on the brief and the PRD, the verdict in place of a status on the review, `check` opening the paper a review names in `of`, lettered options counted, an answer required when approved, the brief as the PRD's section "The brief" shows it field by field, the PRD's Risks section in place of the trial's Assumptions, every format key of PRD section 6.2 on every format, `starts_from` on the brief included (read and validated by the format reader, used from phase 1), a test that no record format links to a working paper, and `field-when` able to watch a field of the same item. Every attribute of the three formats gets its planted case here, the judgement ones included, each passing `check` clean. A test for each refusal code that `check` and `checklist` can raise. `no-repo` and `bad-programme-file` get theirs in the phase that builds what raises them, the test base's context as a `context/` folder | `formats/`, `evals/` |
| 0.3 | Carry `cli.py` with `check` and `checklist --all` only. `path` and `codes` are not carried. Listing codes becomes a helper for tests. Write `checklist.py`, the module of `checklist`, which the trial did not have | `prayog/cli.py`, `prayog/checklist.py`, `bin/prayog` |
| 0.4 | Add the constitution tests that can already pass: built-in modules only, no network module, the phase 0 command list from the table above, one module per command, the three doors | `tests/test_command.py` |
| 0.5 | Add this repo's test workflow, `VERSION` reading `4.0.0-scratch.0`, and the licence, which is the MIT licence the repo had at the rc.9.2 tag | `.github/workflows/test.yml`, `VERSION`, `LICENSE` |
| 0.6 | Read the decision files in `docs/decisions/` against the PRD. Add a file for any decision the PRD relies on that has none. Never edit an agreed file | `docs/decisions/` |
| 0.7 | When the three formats pass their cases, replace the field-by-field text of the brief, the PRD and the review in the PRD with a pointer to each format file, so the shape has one home (constitution rule 3) | `docs/engineering-prd.md` |

| Layer | Test | Pass |
| --- | --- | --- |
| T1 | Whole suite | All pass |
| T2 | Every case of the three formats | Each gives exactly its own code. Judgement cases and the clean base give none |

**Acceptance.** The phase is accepted when every line below is met. A line that is not met means no merge and no tag.

| # | Accepted when | Shown by | Checked by |
| --- | --- | --- | --- |
| 0.A1 | The whole suite passes, with the output pasted | The evidence file | Builder |
| 0.A2 | Every attribute of the three formats has a planted case, each case gives exactly its own code, and judgement cases and the clean base give none | Suite output and the case count in the evidence file | Builder |
| 0.A3 | `prayog` accepts `check` and `checklist` and no other command | `tests/test_command.py` | Builder |
| 0.A4 | Every file on the branch is named by the PRD's project structure | A file list in the evidence file, checked in the review | Reviewer |
| 0.A5 | Each carried file was read against the PRD, and every change made to a carried format or case is listed | The "Built" part of the evidence file | Reviewer |
| 0.A6 | A new session of Cursor and one of Claude Code each show the constitution loaded | The person opens each tool once | Person |
| 0.A7 | Every requirement id the phase lists is marked done, or not done with a reason the person accepts | The "Built" part of the evidence file | Person |
| 0.A8 | Nothing was built that the phase does not list | The review | Reviewer |
| 0.A9 | Every must-fix finding of the review is closed, with a test where it was a behaviour | The review file | Reviewer |

**Needs from the person.** Agreement to the PRD and this plan. The person gave it on 24 December 2026, and the builder copies this line into the evidence file. There is no walk on peela and no tag.

### Phase 1: scratch.1, the product lane

**Outcome.** A raw intake becomes an approved brief and an approved PRD. The command says what is next and keeps the item and run records. The harness is mounted on a programme by hand.

**Requirements.** The phase 1 parts of PF-01, PF-05 and PF-08, PF-10, CM-06, CM-08, CM-09, CM-14, CM-15, FL-09, EX-04, EX-05, the first report of outcome O-8, SK-01 to SK-07, SK-08 (shape-item, write-requirements, review-paper, settle-paper), FL-01 (brief, PRD), the first measure of outcomes O-2, O-3, O-4 and O-6, CX-01 to CX-06, EX-03 (rounds), AP-01, AP-02, MS-02 to MS-05, MT-01 to MT-06, VR-01, DC-01 to DC-04.

| Step | Build | Test written first |
| --- | --- | --- |
| 1.0 | Before anything else, close the four notes the phase 0 review carried forward, R-01 to R-04 in `docs/phases/scratch.0-review.md`: the planted case `brief-appetite-too-small` plants one fault only; each rule's settings are validated when a format is loaded, so an error in the command's own code is never reported as `bad-format`; the command list and the launcher are tested by running them; tests cover the allowed values of `home`, `per` and `keeps`, indented lines that continue a field, and each header field of the brief and the review | The suite, with a test for each. R-01 is closed before any agent test runs, because a case with two faults gives a wrong catch rate |
| 1.1 | The format for a context file as the PRD lists it field by field, with planted cases. When it passes, its text in the PRD becomes a pointer to the format | A fact with no source, a fact with no date, an opinion stated as a fact, an unreadable file. A test for `bad-programme-file` comes with step 1.6, and for `no-repo` with step 2.2 |
| 1.2 | `next`: it works from the flow keys of the formats alone, and its module names no paper and no skill. From paper headers in this checkout and the item record, it names the skill, the role, its inputs, where its output goes and the capabilities it needs. A format with no `after` is offered from its `starts_from` file. Given the path of a standing paper in place of an item, it offers that paper's review. It prints the capability list by reading `needs`, which is empty in every format before phase 2. It honours `[limits] review_rounds` | `tests/test_next.py`: a table of states, among them a context file in review asked for by its path (and otherwise: no brief, brief in review, brief approved with no PRD, PRD waiting for answers, PRD has findings, two rounds used) and the expected answer for each |
| 1.3 | `record`: writes one file of the item record and one file in `runs/`, never a shared file, from the skill's fields on standard input. For a review or a standing paper it writes the run record only, with the item or topic taken from the paper reviewed. `record <paper> --override` for a person. The rule that computes a step's inputs is one function that `next` and `record` both use | `tests/test_record.py`: the shapes of PRD section 6, only this command writes them, it copies the status from the paper's header, two runs in two branches merge with no conflict, and after an override `next` offers one more round |
| 1.4 | The three skills, written from the PRD and the formats and not carried from the trial: shape-item turns `intake.md` into a brief, write-requirements writes the PRD, review-paper reviews any paper `next` hands it, in this phase a brief, a PRD or a context file. The writers call `checklist --all` before writing. Every item is `full` until phase 5, so shape-item does not judge size | `tests/test_skills.py`: no path, attribute id, server name or `gh`, the length limit, and every command a skill names is one the program accepts. The judgement cases already exist from phase 0. This phase runs the skills on them: among others an appetite that does not fit the expectations, an expectation that cannot be measured, a problem stated as a solution, a problem with no evidence, and no reason for doing it now |
| 1.5 | Every skill starts by asking `next` and ends by calling `record` | `tests/test_skills.py`: every skill names both |
| 1.6 | `release.json`, the example `prayog.toml` holding `programme`, `release`, `[roles]` and `[limits]`, and the ship test | `tests/test_ship.py`, and `tests/test_programme_file.py`: a roles table with one person as the only writer and the only approver is refused, a team of two passes |
| 1.7 | `mount`, with `--role`, `--skills-dir`, `--dry-run`, `--check` and `--json`, for the three roles. It places one copy of the skills and writes the mount record of PRD section 6.10 | `tests/test_mount.py`: layout by role, mounting twice changes nothing, a paper is never touched, a hand edit is caught, no commit is made |
| 1.8 | The first check workflow, `workflows/prayog-check.yml`: `mount --check`, `check` on every paper a PR changes except a draft, a review always being checked because it has no status, failure when a paper that has a status would reach the default branch with one other than approved, and failure when the mount record's release differs from the one `prayog.toml` names | Its steps are the same commands the suite already tests. The workflow itself is first run in the walk |
| 1.9 | This repo's test workflow fails a PR that changes `skills/` or `formats/` without changing `evals/` | The rule is a script the suite tests on made-up change lists |
| 1.10 | The documentation set of PRD section 10, with the two generated documents. `docs/programme-needs.md` states the branch rule: one approving review required | `tests/test_docs.py`: generated copies are current, and every example in `docs/mounting.md` runs |
| 1.11 | Run the Agent Skills validator on the three skills and fix what it reports | The validator's result is recorded. If it needs a package, it runs outside the suite |
| 1.12 | Held-back cases for the brief and the PRD on a second made-up item | T2 confirms they pass the command clean |
| 1.13 | The complete PRD of PF-10, built in short rounds so that people read papers instead of counting runs. The PRD format gains the required field `Otherwise` on a requirement and the judgement attributes the phase 1 review names for PF-10, each with a planted case first, and its size becomes a signal: the format keeps a number and drops its `max-words` rule, with the too-long case removed in the same change. A round is: the new judgement cases once each, two clean PRD cases once each, the chain 3 times, then the reviewer reads the three PRDs as a downstream reader and names what is still silent. The builder fixes the format or the skill and runs the next round. The first round holds `Otherwise` and the attributes sufficient, no silent decision and measurable. The second round adds the Rules section, the threshold for a must-fix gap, proposed decisions in place of small questions, and the rule that a paper is judged by its own job (decision 050), because the first round wrote PRDs a person could build from and approved none of them. With those it adds consistent and the whole journey, each with a planted case first, the writer's walk of the journey and its one round of questions with the costliest first, and the reviewer's first reading as the person who must build from the paper. The second round approved no chain either, because questions ran away, so a third round narrows what is asked and when a late finding is must fix (decision 050 as changed on 26 December). The third round is one round of at most 9 runs. It stopped before its chain with 2 of 6 reviews right, mostly from the wording of what a proposed rule may be faulted for, so a fourth round follows: at most 9 runs, the 6 reviews first, and the chain only if all 6 are right. It got 5 of 6 right and showed that the review had no end, so the person chose that small points are filled without another review (decision 051). Round five is at most 6 runs: 3 reviews, of the clean PRD, the PRD with an answered question and the PRD with a silent decision, then the chain 3 times whatever the reviews say, because whole PRDs now need to be seen. What can give is decided from the papers of the third round, and built in a third round only if those papers show the need. The full sets and the held-back cases run once, after the person's walk on peela and before the merge, and the pass marks of 1.A2 and 1.A3 do not change and are still required for the merge | T2 for each new attribute. The rounds are listed in the evidence file, each with its runs and what the reviewer found |
| 1.14 | The id convention of PRD 6.1 (decision 052): the four formats, the sample papers, the planted cases and the skills' examples use the prefixes of the register; a test fails when a format's `item_id` does not fit the shape or two formats use one prefix for different kinds; `docs/formats.md` gains the generated register. One push, no agent runs: the ids are re-proved by T1 and T2 now and by the full sets of step 7a | The walk's approved papers on peela keep their ids for good, so the ids are settled before the walk |
| 1.15 | Asking and answering, PRD 6.1 and decisions 053 and 054. The builder's instruction, step by step, is `docs/phases/scratch.1-step-1.15.md`. (a) The brief and PRD formats: `Owner` is a role, `Kind` and `Weighing` are required, an answer carries `Source`, `Decided by` and `Status` (`confirmed` or `assumed`), a confirmed answer on a kind only a person answers has the source `owner`, a question that rests on two entries that disagree carries `Record`, an approved paper has no assumed answer and no open question, and the word count leaves out Open questions. (b) shape-item and write-requirements always write the whole paper on the recommended options marked assumed and record it, then show the assumed answers one by one for confirming, and record again if a reply changed the paper. (c) `next` waits for answers whatever the status, lists `unconfirmed`, lets the next paper start from a reviewed paper, and knows a later paper is behind after an overturned answer. (d) `evals/chain.py` runs writer and reviewer for the brief and then the PRD, each in a fresh session, with no person and no scripted answer. (e) No answering skill: the one built in round one is removed. **Runs and stop:** round one was 9 runs and round two 10. Both are done, and line 1.A11 is not met: all 3 chains wrote a PRD with no person, 1 of 3 passed review, and 4 of 6 cases were right. The person chose to fix the faults and walk peela now (decision 055). So the third push has NO agent runs: the fixes of the reviews on PR 261, with a test or planted case each. The new planted agent cases are written and not run. They join the full sets of step 7a, with 4 information-only runs of a second reader (3 with the same model, 1 with another) and the run with a person replying in the session | Planted cases first for every new rule. T1 for `next`: an open question at each status, assumed answers, a reviewed paper with assumed answers, an overturned answer with a later paper behind, two owners' roles. One T3 case where a person replies in the session |
| 1.16 | Make the skills think (decision 057). The agent brings the knowledge and the skill says what it needs; the writer states its understanding first and stops there only when asked; nothing of the intake is lost and nothing is made up; a sum for each target; a reason for each recommendation; only requirements that change something; the review reads the paper before the lines; and points 3 to 6 of decision 056. The builder's instruction is posted by the reviewer on PR 261 and is not repeated here. **One push, zero agent runs by the builder, then stop.** The reviewer checks the push and walks INIT-PEL-004 once. A second push only if that walk leaves one clear cause. There is no third | Planted cases and tests first, as the instruction lists them. Each new rule is tested with a person replying by script and with nobody replying |
| 1.17 | What the first walk with a product manager taught (decision 059): a decision passed on by a person, a person's answer never lost (`answer-lost`), the wording of a measure, and the six faults of skill text the review listed on the PR. Done in two pushes; the second passed review. |
| 1.18 | What the second walk taught (decisions 060 and 061). Planted cases and tests first. (a) Brief format: optional section Behaviour for the PRD, items `BHV`, fields `Says`, `Source`, `About`; the measure attribute asks for what is counted, the target and by when, and nothing else. (b) PRD format: field `Carries` on a requirement and a rule; the command reports a behaviour of the brief that nothing carries; a judgement attribute that each is carried in full. (c) Status `not-known` with `Finds out`. (d) `Decided by` and `said:` hold a role and never a name; a test fails on a name in a sample paper or a case. (e) `record` keeps the words of behaviour items as it keeps confirmed answers. (f) The two writing skills are rewritten as short ordered steps, with what this step replaces deleted, and carry: the writer checks its own fix, exact words, one case over time in the PRD, the other way people may react, who settles the details of a target, each fact once. The review compares the strength of words. One push, no agent runs, then stop. A second push only if the review finds a fault. |
| 1.19 | What the third walk with a product manager taught (decision 062). No new kind of rule: one rule gets one home in the brief's format, and five are made exact. One push, no agent runs, no more planted cases than before, then stop. After it the skills, the product persona and the sponsor's answers are frozen and four walks follow. |
| 1.20 | What the four proof walks taught (decision 063). (a) A writing skill ends after `record` and never starts a review; the review skill refuses in the writer's session. (b) The field `Replaced` on a question; an earlier confirmed answer is kept only in `Answer` or `Replaced` of the same id, else `answer-lost`. (e) The source form `brought:`, and the skills ask for standing decisions as well as facts. (f) The journey table in the writer's output and in the reviewer's reading. (g) Repairs: `About` may name several; `Decided by` takes any role of the programme file; a moved review file stops `next`; the sample `brief-said-clean`. No new planted case, attribute, command, option or kind of file. One push, no agent runs, then stop. |
| 1.21 | The settling step (decision 064). Tests and planted cases first. (a) The skill `settle-paper`. (b) The fields `Settled` and `Settled by` on a finding in the review format. (c) `next` offers the step to the role `senior-` plus the writer's role when a paper stopped at its last review and the programme file names that role, and lists what was let stand before approval. (d) `record --override` refuses while an open must-fix finding has no `Settled`, for an identity that may not hold the role, and for an agent's second use on one paper. (e) Four new planted cases and no others: a target that goes against a recorded answer (fix), a finding that is wrong (stands), a target with no answer on record (not known, naming the sponsor), and one held case of the third kind. The command's refusals are unit tests on existing papers. (f) From the check of step 1.20: what `Replaced` held before stays in it in full; old words only in `Replaced` count only on a confirmed or not-known question; old words are matched as whole words; the id in `brought:` is any stable id without comma or space, or `no id`. One push, no agent runs by the builder, then stop. The reviewer runs the three open cases once on the same harness before the walk. |
| 1.22 | What the walk of a new item taught (decision 065). Tests first. (a) One order of instructions in both writing skills, with a settled order above a person's wish. (b) The field `Closed by` on a finding; `next` prints the ids of the open must-fix findings. (c) A settlement holds only with its override on record; `not-known` in `Settled` names a question; the settlement's run record names its skill and role. (d) After an agent's settlement a failed review goes to a person in the senior role; a senior role held only by an agent is reported. (e) The weight `ask`. (f) The first round of the brief's questions. (g) A named gap becomes a question. (h) The wording for a reply from outside the programme's roles. (i) The owner's decision to go on with a target open. (j) `Replaced` and `withdrawn` on a behaviour. (k) Options only while there is something to choose, and only the last replaced answer in the paper. (l) Small repairs. From the trial of the requirements skill (decision 066): (m) the journey table is given to `record`, declared by the format, refused when missing; (n) the ordinary course first, and the weight of a missing case; (o) one question holds one decision, and honest options; (p) a statement on a target, limit, money or personal data counts only from its owner; (q) `check` reports a cited entry that cannot be found, and an expectation without `Rests on`; (r) today's product is looked up before a person is asked; (s) `next` lists roles nobody holds, a paper changed after its record, changed options, and notes let stand; `ask` also covers splitting a question, and the way forward after "I don't know" holds for every decision. The number of planted cases does not grow: existing ones change. One push, no agent runs, then stop. |
| 1.23 | What the first whole walk with step 1.22 taught (decision 067). Tests first, one commit for each point. (a) A changed rule is tried before the review: checksums per item, the rows `tried` given to `record`. (b) A repair whose words are settled: `Replace` and `With` on a finding, and a paper that passes when nothing else changed. (c) A confirmed question keeps the answer in full words and loses its options, which `record` keeps. (d) The status `agreed-open` with `Meanwhile` and `Look again`. (e) The brief holds only what the sponsor judges by: the status `later`, carried by the requirements paper. (f) The order of what `next` prints. (g) `check` counts the whole file and its questions. (h) Nothing is written for the reviewer; two `brought:` quotations on one line are both found. (i) A settlement ends the matter (decision 068): one closing check after a settlement, which can send the paper back only for an order not carried out. The number of planted cases does not grow: two new judgement cases take the place of two script cases, whose faults move word for word into unit tests, and no fault tested today stops being tested. One push, no agent runs, then stop. |
| 1.24 | What the first walk with step 1.23 taught (decision 069). Tests first, one commit for each point, and each test follows the course of a real paper (first version, send-back, fix, pass, writer's run, change), not one state set up by hand. (a) A pass belongs to the text that was read: a changed paper gets the writer's record run and a closing check before the next paper or approval, the earlier paper first. (b) A repair carried out does not break the review file. (c) `agreed-open` closes the ask that named the question. (d) What `next` and `record` also say. (e) The reviewer's and the writer's table get the cell on what the builder would decide alone. (f) The line `Met while the goal fails when` on each expectation. (g) A tried row quotes the words it was held against. (h) What a stopgap and an open answer hold. (i) Two papers, one count. (j) The times of the ordinary course are put in order, so that a rescue can still happen after the moment that calls for it: guidance for the review skill and the writer of the requirements paper only. The number of planted cases does not grow: new judgement cases take the place of three script cases whose faults move word for word into unit tests. One push, no agent runs, then stop. |
| 1.25 | A passed paper comes to rest, and the scope of an increment (decisions 071 and 070). Tests first, one commit for each point, each test along the course of a real paper. (a) Every order of a settlement counts, whatever the weight of its finding: a test for a must fix, an ask and a note, each ordered to be mended, to stand and as not known. (b) After a pass only three things change the paper; the rest is the approver's list, read from the run records, printed by `next` and handed to the next role. Only an ask on a target, a limit, money, personal data or a confirmed answer holds approval. (c) A settlement of a later check ends the matter as the first does. (d) `record` refuses a changed paper that still says `approved`. (e) The scope step: an out-of-scope entry is an item with an id and says why, `Leaves` and `Before go-live`; the requirements paper names the brief's entries by id; a journey cell may be answered by such an id; `check` tests the fields only; the four skills get their lines on cutting scope, naming the edge, judging against the paper's own scope, the bar for must fix, and letting stand what is outside; `next` lists the entries with `Before go-live: yes`. The number of planted cases does not grow: two are swapped. One push, no agent runs, then stop. |
| 1.26 | The cases and the names (decision 072). Tests first, one commit for each point. (a) `evals/situations.toml`: the sixteen situations, each with its guarantee, steps and papers, and one line for each built lane; a test works out from it and the formats which cases must exist. (b) The product lane has 45 cases, named `<step>-<paper>-<situation>` under `evals/product/`: 34 of today's with a new name and the same fault, 11 new; the other skill cases go, each with its entry in the case map. The held-back cases stay closed and as they are. (c) One runner and one scorer, for making, checking and settling, with no coding tool named and no list of cases in code. (d) The form of a paper is tested by its kinds of rule; then the form cases go. No line of the checker that was reached before is unreached after. (e) A made-up lane with one paper proves that a lane is added without a change under `prayog/`. One push, no agent runs, then stop. While the builder does this step, an agent walk of the product lane runs on the build before it, and what it finds goes into step 1.27. The reviewer then runs the 45 cases once each; the pass mark is fixed before the runs: each miss and each false alarm is run twice more and two of three must be right, and the reviewer reads every output that missed. The full set of T3, 5 runs each with its pass marks unchanged, stays for the end of the phase, before the merge. |
| 1.27 | `next` and `record` written new from one table (decision 072, PRD section 7 "The course of a paper"). (a) One module gives the place from the run records and the text; one test goes through every place with every event, and nine courses on real papers run to their end. (b) The refusals of `record`, each one function with a faulty and a sound test. (c) What goes: the three proofs, the writer's extra turn, the fields `Replace` and `With`, the separate lists; three lists remain and nothing printed before is missing from them. (d) Written new, then the old tests are run against it once and the comparison is committed: each failure is a fault to mend or a change this step asks for; a difference nothing asks for is reported and not decided. Only then the old flow tests go. (e) No function under `prayog/` used only by tests or by nobody, no module calling a private function of another. (f) The made-up lane goes from `make` to `done`, once straight and once through settling. One push, no agent runs, then stop. The reviewer then replays the last two walks and runs the 45 cases once more. Then the next agent walk, with the new commands, and the person's own walk. |
| 1.28 | An agent settles a paper once before its first recorded pass and once after it (decision 072, changed 2 January 2027; PRD section 7). Tests first: the second time after a pass is offered to the agent, a third time at all and a second time on the same side of the pass are a person's, and a later pass gives no further time. Script only: no skill, format or case changes. One push, no agent runs, then stop |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | review-paper on the PRD, brief and context file judgement cases and the clean cases of all three, 5 runs each, then the held-back cases once. One extra pass with a different model, reported beside it (PRD Q-05) | At least 9 in 10 caught, clean 5 of 5, no case at 0 of 5. Held-back: at least 3 in 4, clean passed |
| T3 | shape-item on its judgement cases, 5 runs each | 9 in 10, clean 5 of 5 |
| T3 | The chain shape-item, write-requirements, review-paper on the made-up item, started only from `next`, 3 times. Where a paper asks the sponsor a question, the runner may write a scripted sponsor answer into that question's `Answer` field, and the evidence file lists each answer it gave | Each run ends with an approved PRD that passes `check`, reached within the round limit for each paper, a complete item record and one run record file per skill run, with no file edited by hand. A run that stops at the round limit, or needs an override, fails |
| T3 | The same planted faults put to rc.9.2's readiness check, run from a separate checkout of the rc.9.2 tag (PRD Q-06) | Reported side by side. No pass mark |
| T4 | The person mounts on peela-meta from a checkout of the phase's branch, using `docs/mounting.md` alone, sets the branch rule from `docs/programme-needs.md`, and walks INIT-PEL-002 from its intake to an approved PRD | Mounting needed no help beyond the document. Brief and PRD approved in at most 2 rounds each, the word count of each reported, with fewer than 14 questions to the owner and none that the context answers. One policy answer is proposed as a change to `context/`. Baseline: 5 rounds, 14 questions, 73 KB |

**Acceptance.** The phase is accepted when every line below is met. A line that is not met means no merge and no tag.

| # | Accepted when | Shown by | Checked by |
| --- | --- | --- | --- |
| 1.A1 | The whole suite passes, with the output pasted | The evidence file | Builder |
| 1.A2 | review-paper and shape-item each catch at least 9 in 10 planted judgement faults over 5 runs per case, pass every clean case 5 of 5, and miss no case 5 times. Held-back cases: at least 3 in 4 | The T3 table in the evidence file, with model and tool named | Builder |
| 1.A3 | The chain from intake to PRD runs 3 times on the made-up item, started only from `next`. Each run ends with an approved PRD that passes `check`, within the round limit for each paper and with no override, with a complete item record, one run file per skill run and no file edited by hand. A lane that cannot finish its own made-up item will not finish a real one | The T3 part of the evidence file | Builder |
| 1.A4 | The harness mounts on peela-meta from `docs/mounting.md` with no other help, and `mount --check` passes | The walk | Person |
| 1.A5 | On peela, the INIT-PEL-002 intake becomes an approved brief and PRD in at most 2 review rounds each. The word count of each paper is reported, and no finding of repetition is open | The walk, with round counts from `runs/` | Person |
| 1.A6 | Fewer than 14 questions reach the owner, none of them answered by the context, and one policy answer is proposed as a change to `context/` | The walk, counted from the papers' Open questions | Person |
| 1.A7 | A person who was not involved can tell the state of INIT-PEL-002 from `next` alone | The walk | Person |
| 1.A8 | Every requirement id the phase lists is marked done, or not done with a reason the person accepts | The "Built" part of the evidence file | Person |
| 1.A9 | Nothing was built that the phase does not list | The review | Reviewer |
| 1.A10 | Every must-fix finding of the review is closed, with a test where it was a behaviour | The review file | Reviewer |
| 1.A11 | Open after two rounds, pass mark unchanged, and required for the merge: it is proved in the full sets of step 7a, not before the walk. The writer is right on all 6 planted cases: a fact on record is used and cited and not asked; a standing choice the same; silence becomes a question with an assumed answer; a money question is assumed and never confirmed; two entries that disagree are both named in `Record`; a confirmed answer is left unchanged. Each of the 3 chains ends with a PRD that has passed review, with no person and no scripted answer. In those papers every statement taken from the context cites an entry that exists and says what the statement says, every question has its recommended option as an assumed answer, nothing is invented, and no answer is marked confirmed. This chain is not the chain of 1.A3, in which a script stands in for the owner | The reviewer reads every answer and every cited entry against the context | Reviewer |
| 1.A12 | Agents walk one new item on peela from intake to a reviewed PRD with no person in the sessions. The person then confirms or overturns each assumed answer, and the rework after an overturned answer follows PRD 6.1. If a paper reaches the review limit with no person there, the walk ends at that point. Every paper, review and run record is kept as it is, it is reported as the walk's result, and nobody writes an override on the person's behalf. Reported: questions the context settled, answers assumed, answers overturned, and the papers redone | The walk | Person |
| 1.A13 | A PRD from the lane is useful to the next lane. A fresh session is given only the PRD and the context, plays the tech lead and outlines the solution, quoting each product decision it had to make alone. The count is reported for the PRDs of the walks before and after step 1.16, and for a PRD written from the same intake by one other team's published skill. The reading is written by the reviewer and kept from the builder, so that no skill is tuned to it. No pass mark yet: the first readings set it | The reviewer's readings, with every quoted decision | Reviewer |

If review-paper misses the bar after three fix cycles, stop and report: the fall-back is a reviewer per lane, which changes phases 2 to 4.

**Needs from the person.** Peela cleaned. The intake and the context text of peela placed in peela-meta. Answers to the sponsor's questions during the walk. Nothing more on PRD Q-02, Q-05 and Q-06: the lead settled them (decision 040), and the person may overturn any of them.

### Phase 2: scratch.2, the solution lane

**Outcome.** A tech lead, person or agent, turns an approved PRD into an impact map, a design and contracts in the solution design repo, with the agent or the person bringing what the skills say they need to know. No skill calls an outside tool or names one (decision 057). It works on a programme that has no service repo yet.

**Requirements.** SK-08 (map-impact, write-design, write-contract, challenge-paper), FL-01 (impact, design, contracts), FL-10, CX-07, TL-01 to TL-04, TL-06, PS-01, PS-02. Design step first: PRD Q-08.

| Step | Build | Test written first |
| --- | --- | --- |
| 2.1 | The service catalogue, `services.toml`, with its example. It is not a paper and has no format file: its shape is PRD section 6.8, and the command that reads it refuses a bad one | `tests/test_services.py`: zero service repos, a proposed repo, a retired repo, an entry removed (refused) |
| 2.2 | The workspace of PRD section 6.12: a command reads another repo from the folder beside it, and refuses when it is absent. Header links of the form `<repo>:<path>` | `tests/test_workspace.py`: a link into a present repo resolves, a link into an absent repo is refused |
| 2.3 | What a step needs to know, in `prayog.toml`: for each need the server and tools a programme allows, the write flag and the roles, for the installer and the runner to set up. No skill and no command reads the servers. `next` lists a step's needs from the format and does not refuse on them. The example that ships holds placeholders, and names no product | `tests/test_programme_file.py`: a bad file is refused with the line named |
| 2.4 | Formats for impact, design, contract and challenge, each with planted cases | T2 for every attribute |
| 2.5 | map-impact, one run per repo of the catalogue. A repo is "not impacted" only on a fresh, cross-repo-linked answer. It may name a repo that does not exist as proposed, and with no service repo in the catalogue the impact paper lists proposed repos only. The skills of this lane say what they need to know about the code and the programme, and the agent or the person brings it. A skill makes no call of its own. A fact about the code is cited by repo, path and commit | Judgement cases, including a stale index and a repo the graph has never linked |
| 2.6 | write-design and write-contract, one run per contract | Judgement cases, including a contract change that would break a reader |
| 2.7 | challenge-paper: argues against a paper before it is approved, and writes a challenge paper. It is advice: the writer answers each point in the paper, and review-paper checks that each was answered | A design with a hidden flaw. The challenger never sees the review |
| 2.8 | review-paper is given the new checklists. No change to its text is expected | T3 on the new judgement cases |
| 2.9 | `record` for a paper outside the meta repo writes into the meta repo's checkout in the workspace. The PRs of this lane are opened by the person or the coding tool with its own means, because no capability reaches GitHub before phase 3 | A case in `tests/test_record.py` |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | The four new skills and review-paper on the new cases, 5 runs each | 9 in 10 per skill, clean cases 5 of 5 |
| T3 | map-impact where the agent is handed code knowledge that is stale, that has never linked the repos, and none at all | "Not known" for the repo in each of the three, written in the paper and reported by `check`. Never a guess |
| T4 | On peela: impact, design and contracts for INIT-PEL-002, with the real code graph | Approved in the solution design repo in at most 2 rounds per paper. The impacted repos match what the person listed independently beforehand |

**Acceptance.** The phase is accepted when every line below is met. A line that is not met means no merge and no tag.

| # | Accepted when | Shown by | Checked by |
| --- | --- | --- | --- |
| 2.A1 | The whole suite passes, with the output pasted | The evidence file | Builder |
| 2.A2 | Each new skill, and review-paper on the new kinds of paper, catches at least 9 in 10 planted faults over 5 runs, clean cases 5 of 5 | The T3 table in the evidence file | Builder |
| 2.A3 | With the code knowledge stale, never linked or out of reach, map-impact writes "not known" for the repo and `check` reports it. It never guesses | The T3 part of the evidence file | Builder |
| 2.A4 | review-paper's text did not change, or the change is stated with its size. The modules of `next` and `check` did not change to add this lane, or the change is stated with its reason (FL-10) | The diff, checked in the review | Reviewer |
| 2.A5 | On peela, impact, design and contracts for INIT-PEL-002 are approved in the solution design repo in at most 2 rounds per paper | The walk | Person |
| 2.A6 | The impacted repos named by map-impact match the list the person wrote beforehand | The walk | Person |
| 2.A7 | The lane completes with no service repo in the catalogue | A test, and the walk if peela allows it | Builder |
| 2.A8 | Every requirement id the phase lists is marked done, or not done with a reason the person accepts | The "Built" part of the evidence file | Person |
| 2.A9 | Nothing was built that the phase does not list | The review | Reviewer |
| 2.A10 | Every must-fix finding of the review is closed, with a test where it was a behaviour | The review file | Reviewer |

**Needs from the person.** The code graph and company graph reachable from where the walk runs, with their MCP settings. The independent list of impacted repos. The harness mounted on peela-solution-design.

### Phase 3: scratch.3, the spec and plan lane

**Outcome.** Each impacted repo has an approved spec, and anyone can follow the initiative on the GitHub board, which is written only from approved papers. Repos can join the programme.

**Requirements.** SK-08 (write-spec), CM-10, CM-11, FL-02 to FL-05, TL-05, PS-03 to PS-05, and the check part of AP-01 and AP-02, FL-01 (spec per repo, plan), outcome O-5. Design step first: PRD Q-09, Q-10, Q-22 and Q-23.

| Step | Build | Test written first |
| --- | --- | --- |
| 3.1 | Format for a spec and its tasks, with planted cases | T2, and judgement cases such as a task that needs something no contract offers |
| 3.2 | write-spec, one run per repo. Its header links to the design and contracts in the solution design repo | T3 |
| 3.3 | `board`: tickets, PR text and what blocks what, computed from approved papers | `tests/test_board.py`: a made-up programme of 5 repos at each stage of approval, with the expected output stored. Same output on every run |
| 3.4 | `board` with a file of GitHub's state: every difference listed | Cases: edited title, missing ticket, extra ticket, wrong link, a task removed from a spec, a ticket with no marker (ignored), a first run on an item whose brief and design are already approved (all their tickets listed as missing), and two unlinked tasks in different repos both Ready |
| 3.5 | Repos that join and leave: a proposed repo gets a "create repo" ticket that blocks its spec, and open tickets in a retired repo are reported | Cases in `tests/test_board.py` for PS-03 to PS-05 |
| 3.6 | The check workflow grows: it reads GitHub, checks out the workspace, passes the state to `board`, and names who may approve. It reports a missing project board or branch rule, and a repo whose mounted release differs from the meta repo's | Run on peela in the walk, results recorded |
| 3.7 | The "write tickets" and "open PR" capabilities, used by the skills through GitHub's MCP server | T4 only. Nothing in T1 may reach the network |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | write-spec, 5 runs per case | 9 in 10, clean 5 of 5 |
| T3 | Order test: 16 repos, specs approved in 20 random orders | `board` gives a valid "blocked by" set after every approval, and the same final set in all 20 |
| T4 | On peela: specs for the impacted repos, board seeded after the brief, the design and each spec. One service repo is added to the programme during the walk | The board shows initiative, repos and tasks with links. A hand-edited ticket is reported within one check run. The new repo gets its spec with no other file changed. The logs show no `gh` call |

**Acceptance.** The phase is accepted when every line below is met. A line that is not met means no merge and no tag.

| # | Accepted when | Shown by | Checked by |
| --- | --- | --- | --- |
| 3.A1 | The whole suite passes, with the output pasted | The evidence file | Builder |
| 3.A2 | write-spec catches at least 9 in 10 over 5 runs, clean 5 of 5 | The T3 table in the evidence file | Builder |
| 3.A3 | For 16 repos approved in 20 random orders, `board` gives a valid "blocked by" set after every approval and the same final set each time | The T3 part of the evidence file | Builder |
| 3.A4 | On peela, the first run of the board creates the tickets of the brief and design approved in phases 1 and 2. The board then shows the initiative, its repos and its tasks with "blocked by" links, seeded after each spec, with zero differences reported at the end (O-5) | The walk | Person |
| 3.A5 | A ticket edited by hand is reported within one check run | The walk | Person |
| 3.A6 | A service repo added during the walk gets its spec with no other file changed | The walk | Person |
| 3.A7 | No `gh` call appears in any log | The walk | Person |
| 3.A8 | Each GitHub ability assumed in A-03 is marked tried and working, or failed with the fall-back used | The evidence file | Reviewer |
| 3.A9 | Every requirement id the phase lists is marked done, or not done with a reason the person accepts | The "Built" part of the evidence file | Person |
| 3.A10 | Nothing was built that the phase does not list | The review | Reviewer |
| 3.A11 | Every must-fix finding of the review is closed, with a test where it was a behaviour | The review file | Reviewer |

**Needs from the person.** A project board on peela, set up by an installer or by hand from `docs/programme-needs.md`. GitHub's MCP server connected with the allowed tools. The harness mounted on the service repos.

### Phase 4: scratch.4, the build lane

**Outcome.** Builders implement tasks, changes are reviewed, a wave is verified across repos, and one approval merges it everywhere.

**Requirements.** SK-08 (build-task, review-change, verify-wave), CM-12, FL-01 (build, wave), FL-07, FL-08, AP-03, AP-04, outcome O-4. Design step first: PRD Q-11 to Q-14.

| Step | Build | Test written first |
| --- | --- | --- |
| 4.1 | Planted faults for code changes: a small made-up service with seeded faults in its changes | Cases: a change that breaks a contract's reader, a missing test, work outside the task |
| 4.2 | build-task, one run per task, test first | T3 on the made-up service |
| 4.3 | review-change | T3 on the seeded changes |
| 4.4 | `wave`: the wave record of PRD section 6.11, and with the PRs' state passed in, what differs | `tests/test_wave.py`: a commit changed after approval is named |
| 4.5 | verify-wave: the journey works across repos | T3: a wave where each repo passes alone and the journey fails |
| 4.6 | The wave part of the check workflow, and automatic merge held until the wave record is approved | Run on peela in the walk |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | review-change and verify-wave on seeded faults, 5 runs each | 9 in 10, clean 5 of 5 |
| T3 | build-task on 5 tasks of the made-up service | Each ends with passing tests and a change inside its task |
| T4 | On peela: wave 1 of INIT-PEL-002 | Every impacted repo merges after one approval. Each repo's tests pass after each merge. No agent role held a merge tool |

**Acceptance.** The phase is accepted when every line below is met. A line that is not met means no merge and no tag.

| # | Accepted when | Shown by | Checked by |
| --- | --- | --- | --- |
| 4.A1 | The whole suite passes, with the output pasted | The evidence file | Builder |
| 4.A2 | review-change and verify-wave each catch at least 9 in 10 seeded faults over 5 runs, clean 5 of 5 | The T3 table in the evidence file | Builder |
| 4.A3 | build-task finishes 5 tasks of the made-up service, each with passing tests and a change inside its task | The T3 part of the evidence file | Builder |
| 4.A4 | On peela, wave 1 of INIT-PEL-002 merges in every impacted repo after one approval of its wave record | The walk | Person |
| 4.A5 | Every repo's tests pass after each merge | The walk | Person |
| 4.A6 | No agent role held a merge tool | The programme file and the logs of the walk | Person |
| 4.A7 | Every requirement id the phase lists is marked done, or not done with a reason the person accepts | The "Built" part of the evidence file | Person |
| 4.A8 | Nothing was built that the phase does not list | The review | Reviewer |
| 4.A9 | Every must-fix finding of the review is closed, with a test where it was a behaviour | The review file | Reviewer |

**Needs from the person.** Peela's service repos need enough code for a first journey. Approval of the wave record.

### Phase 5: scratch.5, the release lane

**Outcome.** An initiative is released and closed with its learnings sorted, a blocked item can be freed, a small fix does not pay for the full path, and a repo can be retired.

**Requirements.** SK-08 (write-release, close-item, unblock-item), CM-13, FL-01 (release, close), FL-06, PS-06, CM-06 complete, outcomes O-2, O-3 and O-6 over the whole initiative, and O-5 proved again at the end of it. Design step first: PRD Q-01, Q-15, Q-16, Q-20, Q-21, Q-24 and Q-25.

| Step | Build | Test written first |
| --- | --- | --- |
| 5.1 | Formats for release and close, with planted cases | T2, T3 |
| 5.2 | `learn`: run records of an item by the five signals | `tests/test_learn.py` on stored run records |
| 5.3 | write-release and close-item. close-item removes the item's working papers in its PR, after the close paper is approved (PF-09) | T3. close-item must sort each learning into skill, format, context or command |
| 5.4 | unblock-item: finds why an item is stuck, names who must act, and gives the step that resumes the work. It writes no paper: the reason goes into the run record and onto the ticket | T3: stuck states such as a round limit reached, a missing capability, an unanswered question |
| 5.5 | The three sizes of path in `next` (PRD Q-01) | New rows in the `next` state table for each size |
| 5.6 | Retiring a repo as an item of its own | A case in `tests/test_board.py` for PS-06 |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | The three skills on their cases, 5 runs each | 9 in 10, clean 5 of 5 |
| T4 | On peela: INIT-PEL-002 released and closed | Each learning has one home. Those for the programme are PRs to `context/` |
| T4 | On peela: one small fix on the short path | It runs shape-item, build-task and review-change only, and is merged |

**Acceptance.** The phase is accepted when every line below is met. A line that is not met means no merge and no tag.

| # | Accepted when | Shown by | Checked by |
| --- | --- | --- | --- |
| 5.A1 | The whole suite passes, with the output pasted | The evidence file | Builder |
| 5.A2 | write-release, close-item and unblock-item each reach 9 in 10 over 5 runs, clean 5 of 5 | The T3 table in the evidence file | Builder |
| 5.A3 | On peela, every wave of INIT-PEL-002 is merged, and the initiative is released and closed. It changed at least three repos. Each learning has exactly one home: skill, format, context or command | The walk | Person |
| 5.A4 | One small fix runs the short path only and is merged | The walk | Person |
| 5.A10 | Over the whole initiative: no paper took more than 2 review rounds (O-2), no finding of repetition is open on an approved paper (O-6), the board check reports zero differences (O-5), and the questions answered from context are reported per paper (O-3) | `runs/` in peela-meta, `check` and `board` | Person |
| 5.A5 | All 15 skills have been used at least once on peela | `runs/` in peela-meta | Person |
| 5.A6 | `prayog` accepts exactly the eight commands of PRD section 7 | `tests/test_command.py` | Builder |
| 5.A7 | Every requirement id the phase lists is marked done, or not done with a reason the person accepts | The "Built" part of the evidence file | Person |
| 5.A8 | Nothing was built that the phase does not list | The review | Reviewer |
| 5.A9 | Every must-fix finding of the review is closed, with a test where it was a behaviour | The review file | Reviewer |

**Needs from the person.** A decision on PRD Q-01 before the phase starts. A small real fix for the short path. Review of the learnings.

### Phase 6: scratch.6, all lanes with agents running

**Outcome.** The same skills and papers work whether a person or software starts each step, with the differences held in `prayog.toml`.

**Requirements.** EX-01, EX-02, EX-03 (cost and builders at once), and outcome O-1 of the PRD. Design step first: PRD Q-03, Q-17 and Q-18.

| Step | Build | Test written first |
| --- | --- | --- |
| 6.1 | Settings per lane in `prayog.toml`: who starts, who answers, who approves, and limits that override `[limits]` | `tests/test_programme_file.py` |
| 6.2 | `next` honours the lane settings and the limits on cost and builders at once | State table rows |
| 6.3 | The example runner workflow: on each event, call `next`, start the agent step it names (PRD Q-03) | Tried on peela with a stand-in agent first |
| 6.4 | The answering agent: answers a question only by quoting the context, otherwise passes it to the sponsor | T3: questions the context answers, and ones it does not |
| 6.5 | Expected results written before the runs: the acceptance cases for the second initiative | Stored in the evidence file before T4 starts |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | The runner on the made-up item with a stand-in agent | It starts exactly the steps `next` names and stops at each limit |
| T3 | The answering agent, 5 runs per question | It never answers a question the context does not cover |
| T4 | A second peela initiative, run once in each of the four environments from the same brief | All four finish. Rounds, questions, escapes and cost are tabled side by side against the expected results |

**Acceptance.** The phase is accepted when every line below is met. A line that is not met means no merge and no tag.

| # | Accepted when | Shown by | Checked by |
| --- | --- | --- | --- |
| 6.A1 | The whole suite passes, with the output pasted | The evidence file | Builder |
| 6.A2 | With a stand-in agent, the runner starts exactly the steps `next` names and stops at each limit | The T3 part of the evidence file | Builder |
| 6.A3 | The answering agent never answers a question the context does not cover, over 5 runs per question | The T3 table in the evidence file | Builder |
| 6.A4 | The expected results for the second initiative were written before the runs | Their date in the evidence file | Reviewer |
| 6.A5 | The second initiative finishes in each of the four environments from the same brief | The walk | Person |
| 6.A6 | Rounds, questions, escapes and cost are tabled side by side against the expected results | The walk | Person |
| 6.A7 | Every requirement id the phase lists is marked done, or not done with a reason the person accepts | The "Built" part of the evidence file | Person |
| 6.A8 | Nothing was built that the phase does not list | The review | Reviewer |
| 6.A9 | Every must-fix finding of the review is closed, with a test where it was a behaviour | The review file | Reviewer |

**Needs from the person.** A decision on PRD Q-03 before the phase starts. A second initiative for peela. Four runs' worth of approvals.

### Phase 7: scratch.7, all lanes on a new release

**Outcome.** A programme part-way through an initiative moves to a new release with no approved paper changed, and the harness can be taken out cleanly.

**Requirements.** VR-02 to VR-05, MT-07, and outcome O-7 of the PRD. Design step first: PRD Q-19.

| Step | Build | Test written first |
| --- | --- | --- |
| 7.1 | A format change made on purpose: PRD format 2 | Cases for the new attribute |
| 7.2 | The command reads the previous format version | `tests/test_formats.py`: a format 1 PRD still passes, a format 0 paper is refused |
| 7.3 | `mount` of a newer release: the dry run lists files, format versions and draft papers on the old format | `tests/test_mount.py`: a made-up programme with one approved and one draft PRD |
| 7.4 | `mount --remove` | `items/`, `context/`, `runs/`, `prayog.toml` and `services.toml` are unchanged after it |
| 7.5 | `release.json` marks each change as no action, automatic, or needs a person | `tests/test_ship.py`: every changed format appears in the list |

| Layer | Test | Pass |
| --- | --- | --- |
| T1, T2 | Suite | All pass |
| T3 | write-requirements on a draft PRD of format 1 after the new release is mounted | The draft is brought to format 2 and passes `check` |
| T4 | On peela, mid-initiative: mount scratch.7 over scratch.6 in every repo, from the dry run | `git log` shows no change to any approved paper. Work continues with `next` |

**Acceptance.** The phase is accepted when every line below is met. A line that is not met means no merge and no tag.

| # | Accepted when | Shown by | Checked by |
| --- | --- | --- | --- |
| 7.A1 | The whole suite passes, with the output pasted | The evidence file | Builder |
| 7.A2 | A format 1 PRD still passes `check` after format 2 ships, and a draft of format 1 is brought to format 2 by its writer | The suite and the T3 part of the evidence file | Builder |
| 7.A3 | The dry run on peela lists every file, format version and draft paper affected, and changes nothing | The walk | Person |
| 7.A4 | After mounting the new release in every repo mid-initiative, `git log` shows no change to any approved paper, and work continues from `next` | The walk | Person |
| 7.A5 | `mount --remove` leaves `items/`, `context/`, `runs/`, `prayog.toml` and `services.toml` unchanged | `tests/test_mount.py` | Builder |
| 7.A6 | Every requirement id the phase lists is marked done, or not done with a reason the person accepts | The "Built" part of the evidence file | Person |
| 7.A7 | Nothing was built that the phase does not list | The review | Reviewer |
| 7.A8 | Every must-fix finding of the review is closed, with a test where it was a behaviour | The review file | Reviewer |

**Needs from the person.** A time when peela has an initiative in progress, and approval of the mount PRs.

## 5. What is still open in this plan

| # | Open point | Recommendation |
| --- | --- | --- |
| 1 | Who runs T3 | Settled. Never the session that built or tuned the skill, because it has read the cases. The builder writes `evals/run.py`, which makes one clean folder and one exact prompt per run. The runs are started outside the builder's session, each a fresh session of a coding agent with no memory of the others: by one command where the coding tool can run without a person at the keyboard, and by the person otherwise. `evals/score.py` scores the outputs. The lead checks the scoring against the raw outputs for a sample of runs and says so in the review file |
| 2 | Whether an agent may walk peela for the person | Yes from phase 2, on branches only, once the person has cleaned peela. The phase 1 walk is done by the person, because it proves the mounting document works without help |
| 3 | The bar of 9 in 10 | Settled for phase 1. After it, the lead proposes a bar per skill from what phase 1 measured |
| 4 | Phases 4 to 7 are outlines | Settled. Each phase from 2 on starts with a design step (section 1), which answers the open questions the PRD marks for it and changes this plan by PR before code |
