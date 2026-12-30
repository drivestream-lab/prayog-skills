# Prayog from scratch: engineering PRD

24 December 2026

This document states what to build for prayog-skills v4.0.0. It is detailed enough to build and test scratch.1 to scratch.3. For scratch.4 to scratch.7 it is an outline: the requirements and the shapes are stated, and the points still to design are listed as open questions in section 12 with the release that needs each. Each of those releases starts with a design step that settles them (build plan, section 1). The reason for each choice, with the options tested and the evidence, is in `docs/decisions/`, one file per decision. Where this document and the build plan disagree, this document wins on what to build and the plan wins on when. Where either disagrees with `docs/constitution.md`, stop and report it. One case is settled here: constitution rule 3 gives a paper's shape one home, its format file. The brief, PRD and review shapes live in `formats/brief.toml`, `formats/prd.toml` and `formats/review.toml`. Until phase 1 has written the context format, this document is the source of that shape. The last step of phase 1 replaces the context field-by-field text here with a pointer to the format, and from then on the format files and the generated `docs/formats.md` are the only homes.

## 1. Outcome and measures

A programme of many repos can take an initiative from a brief to released software with the same skills, papers and board, whether a person or an agent does each step.

v4.0.0 is done when all of these hold on the peela programme, for one initiative that changes at least three repos:

| # | Measure | Target |
| --- | --- | --- |
| O-1 | The initiative runs end to end in each of the four execution environments | 4 of 4 |
| O-2 | Review rounds per paper | At most 2 |
| O-3 | Questions answered from the programme context, not by a person | Reported per run. No target until there is a baseline |
| O-4 | Planted faults caught by review-paper, review-change and verify-wave | At least 9 in 10, with every clean case passed |
| O-5 | The board matches the papers at every stage | Zero differences reported by the board check |
| O-6 | No paper repeats itself or pads | No finding of repetition is open on an approved paper. The word count of each paper is reported |
| O-7 | A programme on the previous release upgrades without rewriting an approved paper | Shown once on peela |
| O-8 | What an item asks of people: questions put to a person, approvals, and overrides | Reported per item from the run records. No target until there is a baseline. In a fleet of agents this is the scarce thing |

The comparison baseline is walk 2 of INIT-PEL-002 on rc.9.2: 5 readiness rounds, 14 questions to the owner, a 73 KB PRD, and a stop at the promote step.

## 2. Scope

### In scope

- 15 skills, packaged to the Agent Skills standard.
- A format file for every paper that people or agents write: brief, PRD, impact, design, contract, spec, release, close, review, challenge and context file. The records that the command writes (item record, run record, wave record, mount record) are JSON with a fixed shape in section 6 and have no format file.
- One `prayog` command with eight focused actions (section 7), and a mounting process any installer can use (section 8).
- The flow from brief to release, shown on one GitHub board per programme.
- Programme context as files, and the rules for questions.
- An example runner: a workflow that calls `next` and starts the agent step it names, without a person.
- Moving a programme from one release to the next.
- The documentation set (section 10).

### Out of scope

- Creating repos, the board, branch rules and tool settings. An installer such as launchpad, or a person, does this. Prayog works at arm’s length from any installer: it publishes what it needs and never names who provides it.
- Hosting or building the company graph and the code graph. They exist and are connected by hand.
- Deploying software. A release paper says what to deploy and watch; the programme’s own pipeline does it.
- Any code host other than GitHub.
- A skill for screen design. It can be added when a programme needs it.
- Migrating rc.9.2 papers. Peela starts clean.

### What a programme must have

| Item | Used by |
| --- | --- |
| A meta repo and a solution design repo, each with this harness mounted at one release. Service repos are optional on day one and join or leave later (requirements PS-01 to PS-05) | Every skill |
| One project board for the programme | The board commands |
| Branch rules: the `prayog` check is required, and merging happens by itself once approval and checks pass | Approvals |
| The tools file turned into settings for each coding tool | Skills that use outside tools |
| The service catalogue, `services.toml` in the meta repo (section 6.8), filled by the programme | map-impact, `board` |

## 3. Users and execution environments

| Role | Does | A person or an agent |
| --- | --- | --- |
| Sponsor | Writes or approves the brief, answers what the context does not cover | Always a person |
| Product | shape-item, write-requirements, close-item | Either |
| Tech lead | map-impact, write-design, write-contract, write-spec, write-release | Either |
| Builder | build-task | Either |
| Reviewer | review-paper, review-change, verify-wave | Either, never the author |
| Challenger | challenge-paper | Either, never the reviewer |
| Approver | Approves papers and waves on their PRs | A person, except in environment 2 |

| Environment | Who starts each step | Who answers questions | Who approves |
| --- | --- | --- | --- |
| 1. A person steers a coding agent | The person | The person, from options | A second person |
| 2. Agents only | The runner | An agent, quoting the context | A reviewing agent, under rules the sponsor set |
| 3. Mixed | Set per lane | Set per lane | A person |
| 4. Agents run, a person approves | The runner | An agent, quoting the context. The sponsor fills gaps | A person |

A skill’s text is the same in all four. The differences live in one settings file per programme.

## 4. System parts

| Part | What it is | Lives in | Depends on |
| --- | --- | --- | --- |
| Formats | One TOML file per kind of paper: its sections, attributes and path | `formats/` in the harness | Nothing |
| Papers | Markdown files with a TOML header, one folder per item | The programme’s repos | Formats |
| Command | `prayog`, one Python program using only the built-in library | `prayog/` in the harness | Formats |
| Skills | 14 folders, each a `SKILL.md` | `skills/` in the harness | Command, formats |
| Programme context | Markdown files of known facts and standing choices | `context/` in the meta repo | Nothing |
| Item record | A folder per item with one small JSON file per paper, written by the command | The item’s folder in the meta repo | Papers |
| Run record | One JSON file per skill run, written by the command | `runs/` in the meta repo | Command |
| Tools file | Capability names mapped to MCP servers and allowed tools | `prayog.toml` in the meta repo | Nothing |
| Board | GitHub issues and one project, written from approved papers | GitHub | Command, GitHub’s MCP server |
| Check | A GitHub Actions job that runs the command on each PR | Every repo | Command |
| Runner | An example workflow that calls `next` on each event and starts the agent step it names. All its rules are in `next` | `workflows/` in the harness, run by GitHub Actions | Command, coding agent |
| Planted faults | A clean base and one case per attribute | `evals/` in the harness | Formats |

Three rules hold across all parts:

- **A check that cannot read its input refuses.** It never passes by default.
- **Each rule is written once.** An attribute lives in its format; skills and code point to it.
- **The command decides everything a script can decide.** Skills carry only judgement.

## 5. Requirements

Each requirement has an example that can be run to say pass or fail. “Rel” is the scratch release that delivers it (section 11).

### Papers and formats

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| PF-01 | Every kind of paper has one format file stating its sections, attributes and path | `prayog checklist prd --all` lists every attribute of the PRD format, and a test fails if any attribute id appears in a skill | 1 |
| PF-02 | Each attribute is a guarantee, a mechanical rule or a judgement. Only the first two have a rule in code | A format with a judgement that names a rule is refused when loaded | 1 |
| PF-03 | A paper is Markdown with a TOML header naming its kind, format version, status, and its item. A standing paper, which belongs to no item, names its topic instead. A paper written about another, such as a review, names that paper instead, and carries a verdict in place of a status | A paper with no header makes `prayog check` exit 2 | 1 |
| PF-04 | No word count stops a paper. `check` prints the count of every paper as information, and no shipped format carries a size rule | A PRD of 6,000 words that is otherwise right passes `check`, which prints its count. A paper that says the same thing twice gets a finding from the reviewer | 1 |
| PF-05 | A paper’s path is declared once, in its format | `items/{id}/prd.md` appears in `formats/prd.toml` and a test fails if the code or a skill contains a paper path. From `next` on, with an approved brief, `prayog next INIT-PEL-002` names `items/INIT-PEL-002/prd.md` as where the PRD goes | 1 |
| PF-06 | All papers of one item live in one folder per repo | Listing `items/INIT-PEL-002/` in the meta repo shows the brief, the PRD and its review | 1 |
| PF-07 | A paper carries the version of the format it was written under | A paper with format 7 is refused when the release has rules only for format 1 | 1 |
| PF-08 | An item is shaped when its brief passes its format, and by nothing else. The brief states the problem, the expectations each with a measure, the appetite, the limits, the known risks and what is out of scope | A brief with no appetite gives a finding from `check`. In the planted case where the appetite is two weeks and the expectations need a new service, review-paper raises a finding | 1 |
| PF-09 | Every format says how long its paper is kept: standing, record or working. A record or standing paper never links to a working paper | A test fails if a format of class record names a review in a link rule. After close-item's PR, the item's folder holds no review and every remaining paper still passes `check` | 1 for the key and the test, 5 for the removal |
| PF-10 | A PRD is complete when nobody downstream has to make a product decision: each point where the product must decide how it behaves is decided in the paper, or named in it as a risk or a question with an owner. Every requirement says what happens otherwise | A PRD whose requirement is silent on what a person sees when its condition does not hold fails `check` when the field is absent, and is sent back by review-paper when the field is empty of meaning. The count of product questions that come back from a later lane is reported per item from scratch.3 | 1 |

### Command

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| CM-01 | One general checker applies a fixed list of rule types to any format | Adding an attribute of an existing rule type to a format needs no code change, and its planted case then fails as expected | 1 |
| CM-02 | The checker reports every finding, not only the first | A PRD with a missing author and an unknown expectation reports both codes in one run | 1 |
| CM-03 | Exit codes are 0 pass, 1 findings, 2 refused | A missing brief gives 2, never 0 | 1 |
| CM-04 | The command uses only Python’s built-in library, version 3.11 or newer | `python3 -m unittest` passes on a machine with no packages installed | 1 |
| CM-05 | Every finding code has a test that triggers it | Removing a planted case makes the test suite fail and name the uncovered code | 1 |
| CM-06 | The command accepts only commands of section 7, each added in the release that section 11 names. All eight exist by scratch.5 | A test fails if the command accepts a name that section 7 lacks, or if a command other than `mount` and `record` writes a file | 1, complete at 5 |
| CM-07 | No command opens a network connection | A test fails if any module of the command imports a module that can open a network connection. The list of such modules is in the test | 1 |
| CM-08 | `next` names the one next step for an item in this repo, or for a standing paper given by its path, with its inputs and where its output goes. It reads each paper's header status in this checkout, and the item record for papers kept in other repos | With an approved brief and no PRD, `prayog next INIT-PEL-002` names write-requirements, the brief, the context and `items/INIT-PEL-002/prd.md` | 1 |
| CM-09 | `record` is the only writer of the item record and the run record | After a review, `runs/` has one new file. After write-requirements, the item record lists the PRD with its repo, path and status | 1 |
| CM-10 | `board` computes what blocks what from the approved specs, and the exact content of each ticket and PR | With 3 of 5 specs approved, it lists their tasks and links, marks 2 repos “still specifying”, and prints the same text on two machines | 3 |
| CM-11 | `board`, given a file of GitHub’s state, lists every difference | Editing a ticket title by hand makes it exit 1 and name that ticket. A ticket is known by the marker in its body (section 6.13), never by its title | 3 |
| CM-12 | `wave` lists the PRs and commits of a wave and, given their state, what differs | A PR whose commit changed after approval is named | 4 |
| CM-13 | `learn` reports what an item taught, by the five signals, from its run records | For stored run records of one item, it lists each signal with its count and the papers concerned, and prints the same on every run | 5 |
| CM-14 | No two runs ever write the same file. Every record the command writes is one file per run or per paper | Two runs for the same item in two repos, each in its own branch, merge with no conflict | 1 |
| CM-15 | No command names a paper, a skill or a lane in its code. What comes after what is read from the formats | A test fails if a module of the command contains the name of a paper or of a skill | 1 |

### Skills

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| SK-01 | Each skill is a folder with a `SKILL.md` that passes the Agent Skills validator | The validator reports no error for all skills | 1 |
| SK-02 | A skill never names the path of a paper, an attribute, a server or `gh`. It asks the command or names a capability. It calls the command as `.prayog/bin/prayog`, the one path a skill may hold | A test fails if any `SKILL.md` contains `gh`, an attribute id, a paper path, or the word `prayog` used as a command in any form other than `.prayog/bin/prayog` | 1 |
| SK-03 | A skill is as long as its job needs and no longer. No test counts its words or lines. A skill is judged by its planted cases and by the papers it produces | The suite holds no test of a skill's length. The Agent Skills validator's own result on each skill is recorded | 1 |
| SK-04 | Every skill tells its user to end the run with one line: `outcome:` and pass, findings, needs-input or failed. The skill's own text does not end with a fixed outcome | The runner reads the last line of a run and finds one of the four words | 1 |
| SK-05 | A writing skill runs `prayog check` on its paper before handing over | A PRD handed to review never has a command finding | 1 |
| SK-06 | A reviewing skill reads only the paper, what its writer was given, and the checklist. What the writer was given is the papers the format names in `after`, or the file it names in `starts_from` for a first paper, and the context | `next` names exactly these as the inputs of a review, the run record stores that list, and the test run hands a review a folder holding nothing else. The review of a brief lists the intake. A reviewer may fetch to verify a source the paper cites, and never reads the writer's session | 1 |
| SK-07 | review-paper catches planted judgement faults | On the judgement cases, at least 9 in 10 are caught across 5 runs each, and the clean case passes 5 of 5 | 1 |
| SK-08 | The 15 skills exist: shape-item, write-requirements, settle-paper, map-impact, write-design, write-contract, write-spec, build-task, write-release, close-item, challenge-paper, review-paper, review-change, verify-wave, unblock-item | Each has planted cases, and each is used at least once in the peela run | 1 to 5 |

### Flow and board

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| FL-01 | An item moves brief, PRD, solution (impact, design, contracts), spec per repo, plan, build, wave, release, close | The peela initiative has one approved paper for each stage that applies, and each approved paper has one review paper beside it | 1 to 5 |
| FL-02 | The board is seeded in steps as papers are approved | Approving the brief creates one initiative ticket. Approving the design adds one ticket per impacted repo and contract. Approving a spec adds its task tickets. The first run of `board` on an item whose brief and design were approved before the board existed lists all of their tickets as missing | 3 |
| FL-03 | The plan is recomputed each time a spec is approved, and is never approved itself | Approving the fourth spec adds “blocked by” links for its tasks within one check run, with no PR to approve | 3 |
| FL-04 | The plan states what blocks what. It is not one numbered list | Two tasks in different repos with no link between them are both Ready at once | 3 |
| FL-05 | When a spec changes during build, its tickets follow | Removing a task from an approved spec makes `board` list its ticket as one to close as “not planned”. During build, from scratch.4, the check closes it within one run | 3 |
| FL-06 | Work comes in three sizes, each with its own path | A small fix runs shape-item, build-task and review-change only | 5 |
| FL-07 | Every merge leaves every repo working | A wave that changes a contract adds the new form first and removes the old one in a later wave | 4 |
| FL-08 | A wave is one user journey across repos, and each wave merges when it is ready | Wave 1 of the peela initiative is live before wave 2 starts building | 4 |
| FL-09 | The flow is data. Each format declares what must be approved before its paper, which skill writes it, which role, in which kind of repo, and whether there is one per item, per repo, per contract, per paper or for the programme. A format may name no skill, when its paper is never a step. `next` offers the step whose earlier papers are approved, or reviewed and waiting only for the owner to confirm assumed answers (6.1), and whose own paper is missing or not yet through its review and its writer's turn after it | Changing the PRD format to come after a new paper makes `next` offer that paper first, with no change to the command | 1 |
| FL-10 | A new lane is formats, skills, planted cases and settings. It needs no change to any command | The solution lane of scratch.2 is added without changing the module of `next` or of `check`. The diff of the phase shows it | 2 |

### Context and questions

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| CX-01 | Programme context is a set of Markdown files in `context/` in the meta repo, changed only by PR. A context file is a paper with its own format: each fact carries its source and the date it was confirmed | Adding a fact to the context needs an approved PR, and a fact with no source or no date fails `check` | 1 |
| CX-02 | A skill never asks what the brief or the context answers. This is a judgement, so the reviewing skill raises it, not `check` | In the planted case where the context states the booking limit, review-paper raises a finding on a PRD that asks for it | 1 |
| CX-03 | Every question to a person carries an owner, two to four options and a recommendation | A question with no Recommendation fails `check` by the `item-field` rule, and one with a single option fails by the `field-count` rule (section 6.2) | 1 |
| CX-04 | All questions for one paper are gathered once, before drafting. The writer first states what it understood: each ask, the goal, who is affected, what is not known. It then carries on, and stops at that point only when whoever started it asked to see the understanding first. It always writes the whole paper on its recommended options, marked assumed, and records it. Only then does it put the assumed answers to whoever is there, one by one | One run of write-requirements that nobody answers ends with a recorded PRD that passes `check`, in which every question has an assumed answer, and it gathers no more questions in later runs. `next` lists the assumed answers as unconfirmed. The same run with a person replying ends with those answers confirmed or replaced, and a second run record. A run started with the request to see the understanding first stops after stating it, and a corrected line is in the paper | 1 |
| CX-05 | A wording question is never put to a person | No question in the peela PRD is about wording alone | 1 |
| CX-06 | An answer that holds beyond one item is proposed as a change to the context | After the sponsor answers a policy question, a PR to `context/` exists | 1 |
| CX-07 | What a programme knows is true where the programme keeps it: in its context files, in a company graph, or behind an agent that answers. Agents only read it, and what a paper relies on stands in the paper word for word, as `brought:` (6.1) | The capability “search programme facts” has `write = false`, and no capability in `prayog.toml` allows a write to the company graph. With the capability missing, a writing skill still has the files in `context/`, which are the truth | 2 |

### Tools

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| TL-01 | A skill says what it needs to know and calls nothing. The agent or the person fetches it, with whatever the programme gives them. `prayog.toml` maps each need to an MCP server and the exact tools allowed, for the installer and the runner to set up. No skill reads that map | Pointing “find code impact” at a different server needs one edit to `prayog.toml` and none to any skill. No skill's text names a server, a tool or a call | 2 |
| TL-02 | `next` lists what a step needs to know, from the format's `needs`. It does not refuse on it, because it cannot see what the agent can reach. What the agent could not find is written into the paper as not known, and the format says where that is a finding | With the code graph out of reach, map-impact ends with a paper that says for each repo that its impact is not known, and `check` reports each one | 2 |
| TL-03 | Each capability declares what happens when it is missing: stop, or mark the answer “not known” | With the code graph's capability set to `not-known` and its server unreachable, map-impact writes “not known” for the repo and continues. Set to `stop`, it stops before reading anything | 2 |
| TL-04 | Outside tools are read-only unless `prayog.toml` allows a write for that role | A builder’s connection to GitHub has no merge tool and no direct push | 2 |
| TL-05 | GitHub is reached through GitHub’s MCP server in every environment | A full run on peela makes no call to `gh` | 3 |
| TL-06 | A repo counts as “not impacted” only if the code graph reports it fresh and cross-repo linked | With cross-repo linking never run, map-impact answers “not known” for every repo | 2 |

### Environments, approvals and merging

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| EX-01 | One settings file per programme says, per lane, who starts steps, who answers and who approves | Switching the PM lane from a person to the runner is one edit, with no skill changed | 6 |
| EX-02 | The runner is ordinary software. It starts the next step whose inputs are approved and whose output is missing | Given an approved brief and no PRD, the runner starts write-requirements and nothing else | 6 |
| EX-03 | Limits on rounds, cost and builders at once are enforced by `next`, so they hold with or without a runner. The round limit is `[limits] review_rounds` in `prayog.toml` from scratch.1, and a lane may override it from scratch.6 | A third review round is not offered. The item waits for a person | 1 for rounds, 6 for the rest |
| EX-04 | A person can always get an item moving again, and it is recorded. `record --override "<reason>"` writes a run record that names the person, the paper and the reason, and `next` then offers the stopped step once more | After two review rounds `next` offers nothing. After an override it offers one more round for that paper only: the writer's fix, then the review. Where the programme names a senior role for the paper's writer, the override is given only once every open must-fix finding is settled, and that role's holder may give it (section 7). The override is a run record, so outcome O-8 counts it from scratch.1 and `learn` reports it from scratch.5 | 1 |
| EX-05 | `prayog.toml` says who may hold each role, person or agent. Independence is checked from the table alone, not paper by paper: there must be a way to choose a writer, a reviewer and an approver such that the approver is a person and is not the writer, and the reviewer is not the writer unless both are agents, which run in separate sessions | A table where one person is the only writer and the only approver makes `next` refuse with `bad-programme-file`. Two people with no agent pass: one writes, the other reviews and approves. `next` names the role of the step it offers. A senior role held only by an agent is reported | 1 |
| AP-01 | “Approved” means an approving review by the allowed person on the paper's PR, then a merge. The header's `status = "approved"` is the writer's proposal inside that PR, and is true only once merged (section 6.1) | A PRD whose PR has only comments does not merge. The branch rule "one approving review required", set up from `docs/programme-needs.md`, enforces it. From scratch.3 the check also names who may approve | 1 by branch rule, 3 by the check |
| AP-02 | An author cannot approve their own paper, and a person an agent worked for cannot approve that agent's paper | The branch rule in `docs/programme-needs.md` requires one approving review by someone other than the author and lets nobody bypass it, so a PR with only its author's review cannot merge. From scratch.3 the check also fails a PR approved by the person the agent worked for | 1 by GitHub and the branch rule, 3 by the check |
| AP-03 | A wave is approved once, on its wave record, which lists each repo’s PR and commit | Six PRs of one wave merge after one approval, and a PR whose commit differs from the record does not | 4 |
| AP-04 | GitHub merges a PR by itself once approval and checks pass. Nobody presses merge | No agent role has a merge tool, and the wave still merges | 4 |

### Measurement and improvement

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| MS-01 | Every judgement attribute has at least one planted-fault case that the command passes clean | The test suite fails if a judgement case triggers any command finding | 1 |
| MS-02 | A reviewer’s run on a planted case is scored by a script | `score.py` prints caught, missed, false-alarm or clean-pass | 1 |
| MS-03 | The run record carries the five signals: later-found fault, rejected recommendation, rounds, question the context answered, cost | Each signal has a field in section 6.4. A send-back from build names the paper at fault, and that paper’s record gains an escape | 1 |
| MS-04 | A fix to a skill, format or check starts with a new planted case | In this repo, a PR that changes `skills/` or `formats/` without changing `evals/` fails this repo’s own test workflow, `.github/workflows/test.yml` | 1 |
| MS-05 | Some cases are held back from tuning | Cases under `evals/held/` are run once, at the end of a phase’s agent tests and before its tag, and are never read while a skill is being fixed | 1 |

### Versions and upgrades

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| VR-01 | Releases are tagged `v4.0.0-scratch.N`. The rc.9.2 tag is never moved | After every release, the rc.9.2 tag points at the same commit as today | 1 |
| VR-02 | An approved paper is never rewritten or moved by a new release | After mounting a new release on peela, `git log` shows no change to any approved paper | 7 |
| VR-03 | An item in progress switches release only at its next unapproved paper | A draft PRD is brought to the new format by its writer. An approved PRD of the same item is left alone | 7 |
| VR-04 | `mount --dry-run` with a newer release lists every file, format version and draft paper it affects | The dry run on peela-meta prints the list and changes no file | 7 |
| VR-05 | The command reads papers of the previous format version | A PRD of format 1 still passes `prayog check` after format 2 ships | 7 |

### Mounting and independence

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| MT-01 | `mount` puts one release into one repo as plain files, by role | Mounting on an empty repo with role meta gives the layout of section 8 for that release, and a fresh clone with no submodules can run `.prayog/bin/prayog` | 1 |
| MT-02 | `mount` never commits, pushes, or changes a paper, the context, the records or an existing `prayog.toml` | Mounting twice over a repo with papers leaves `git status` showing only harness files | 1 |
| MT-03 | `mount --check` fails on any mounted file changed by hand, the skills included, and when the release in `.prayog/mount.json` differs from the one in the mounted `release.json` | Editing one line of a mounted skill makes the check exit 1 and name the file. Changing the release in either file makes it exit 1 and name both | 1 |
| MT-04 | What ships is exactly what `release.json` lists | A test fails if a shipped folder holds a file the list lacks, or the list names a file from `tests`, `evals`, `docs` | 1 |
| MT-05 | Prayog works on a programme mounted by hand | The peela run uses only `mount` and the steps of `docs/mounting.md`, typed by a person | 1 |
| MT-06 | Nothing in the command, the skills or the formats names launchpad or any other installer | A test searches the shipped files and fails on the word | 1 |
| MT-07 | `mount --remove` takes the harness out and leaves the papers | After removal, `items/`, `context/`, `runs/`, `prayog.toml` and `services.toml` are unchanged | 7 |

### Programme shape

A programme can start with only its meta and solution design repos. Service repos are added and retired through its life.

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| PS-01 | A programme with no service repo is complete. Everything up to an approved solution works in it | On a programme of two repos, an initiative reaches approved impact, design and contracts, and `next` then says which repos it is waiting for | 2 |
| PS-02 | `services.toml` is the one list of the programme's repos. A repo joins by a PR that adds it, and by mounting the harness on it | After the PR merges and the repo is mounted, map-impact reads the repo as part of the programme and `mount --check` passes in it, with no other file changed. From scratch.3, `next` offers write-spec for it | 2 |
| PS-03 | map-impact may conclude that an initiative needs a repo that does not exist. It names the repo as proposed, and never creates it | The impact paper lists a proposed repo. `board` gives it a ticket "create repo", and the spec for it is blocked by that ticket | 3 |
| PS-04 | A repo is retired, never deleted from the catalogue. Its entry gets `status = "retired"` and its approved papers stay where they are | After retiring a repo, every approved paper that names it still passes `check`, and `next` offers no new work in it | 3 |
| PS-05 | A repo with open work cannot be retired silently. `board` reports every open ticket in a retired repo, and each affected item returns to map-impact | Retiring a repo that holds an open task makes `board` exit 1 and name the item and the task | 3 |
| PS-06 | Retiring a repo that others depend on is delivered as an item of its own, and the last wave of that item sets the status | The catalogue PR that retires a repo names the item that removed its last reader | 5 |

### Documentation

| Id | Requirement | Acceptance example | Rel |
| --- | --- | --- | --- |
| DC-01 | The documents of section 10 exist, each with one reader | A new contributor adds an attribute and its planted case using `docs/extending.md` alone | 1 |
| DC-02 | `docs/commands.md` and `docs/formats.md` are generated | Changing a format without regenerating makes a test fail | 1 |
| DC-03 | Every example in `docs/mounting.md` is run by the tests | Renaming a `mount` option without updating the document fails the suite | 1 |
| DC-04 | Every agreed decision has one file in `docs/decisions/` stating the choice, the options tested and the evidence | The decision on TOML and JSON names the fact that Python’s built-in library reads no YAML | 1 |

## 6. Specifications

Files that people write are TOML or Markdown. Files that the command writes are JSON. A skill’s header is YAML, because the Agent Skills standard requires it, and the command never reads it.

### 6.1 A paper

The command reads only these shapes and never interprets wording.

```markdown
+++
paper = "prd"
format = 1
id = "INIT-PEL-002"
status = "in-review"      # draft | in-review | approved
brief = "brief.md"        # the paper this one traces to, relative to this file
author = "Product manager"
+++

## Requirements

### REQ-01 Allocate a driver
- **Who:** A rider who has requested a ride.
- **Can:** Get a driver allocated without a dispatcher.
- **Example:** At peak, a request made at 18:05:00 has a driver by 18:05:30.
- **Otherwise:** With no driver free nearby, the rider is told so and may wait or cancel. With allocation down, a dispatcher assigns by hand.
- **Expectation:** EXP-01
- **Affects:** The rider; the allocated driver; drivers not chosen.

## Risks

### RSK-01 Drivers accept automatic offers
- **Kind:** bet
- **Measure:** Fewer than 7 in 10 offers accepted in the first month shows it false.

## Out of scope

- Fares, pricing and surge.
```

A PRD has no Assumptions section. What is not yet known is a risk, with one of the three kinds of the brief, or a question in Open questions. Every risk of the brief appears in the PRD as a risk or as a question, and review-paper checks that.

| Shape | Meaning |
| --- | --- |
| `+++` block | The header, in TOML |
| `## Title` | A section. Titles are fixed by the format |
| `### ID title` | An item. The first word is its id |
| `- **Field:** value` | A field of the item above. Indented lines continue it |
| `- text` outside an item | A plain entry of the section |

**Ids.** An item id is three capital letters, a hyphen and a number of at least two digits that may grow past 99: `REQ-01`, `REQ-100`. One prefix means one kind of thing in every paper, and no two formats use a prefix for different things. A test fails if they do, or if a format's `item_id` does not fit this shape. The pattern of an id is written only in its format file, and the register in `docs/formats.md` is generated from the formats.

| Prefix | Kind | Lives in |
| --- | --- | --- |
| EXP | expectation | brief |
| APP | appetite | brief |
| LIM | limit | brief |
| RSK | risk | brief, PRD |
| OPQ | open question | brief, PRD |
| REQ | requirement | PRD |
| RUL | rule | PRD |
| FND | finding | review |
| FCT | fact | context file |
| CHC | standing choice | context file |
| BHV | behaviour given | brief |

A risk the PRD carries over from the brief keeps the brief's id, and a new risk takes the next free number. An approved paper keeps the ids it was written with, so a later format with new prefixes applies to new papers only. The ids of this document's own requirements, assumptions and questions (`PF-10`, `A-03`, `Q-08`) are not paper ids and do not change.

A question to its owner is an item of the paper’s Open questions section. Its answer is written into the same item, so the record is the same whether a person or an agent holds the owner's role, and however the question reached them.

```markdown
## Open questions

### OPQ-01 Release an unused room
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) after 15 minutes; (b) after 30 minutes; (c) never.
- **Weighing:**
  (a) Gives: most unused rooms come back within the hour. Costs: someone 16 minutes late loses the room. Example: booked for 10:00, free again at 10:15.
  (b) Gives: almost nobody loses a room they meant to use. Costs: half of each unused hour is still lost. Example: free again at 10:30.
  (c) Gives: nothing changes for anyone. Costs: one room in five stays empty, against EXP-01.
- **Recommendation:** (a)
- **Reason:** One room in five is booked and never used (FCT-07), and 15 minutes is the wait staff already allow at the desk (FCT-11).
- **Answer:** (a).
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-24
- **Status:** assumed
```

`Owner` and `Kind` are always required by the format. `Options`, `Weighing`, `Recommendation` and `Reason` are required while there is something to choose: while the question has no answer, while its answer is `assumed`, and while it is `not-known` on another kind than `fact`. They are not required on a point its owner settled before anyone wrote options, nor on a fact nobody knows, so that a plain statement of the owner does not have to carry invented alternatives. Once a question is `confirmed` the writer takes these four fields out and writes the answer in full words, never as a letter alone: `check` reports a confirmed question that still holds one of them, and a confirmed answer that is only a letter. `record` keeps the four fields as they stood when the answer was given, so nothing is lost. A question that is `agreed-open`, `not-known` or `assumed` keeps them, because its decision is still ahead (decision 067). `Owner` is a role of `prayog.toml`, never a person's name, so that `next` can tell who answers. Options are lettered, `(a)`, `(b)`, and there are two to four.

**What the agent brings.** A skill fetches nothing. It says in plain words what it needs to know, and the agent or the person who runs it brings that, beside the inputs `next` lists: an agent from the company graph, the code graph and whatever else its programme gives it, a person from what they know. So the same skill serves both, and no skill knows a server. A writer of requirements lists first which facts about today's product it needs, apart from other facts, says that they may be brought as `code:`, and asks a person only for what was not brought. What is brought is written into the paper where it is used, with one of five kinds of source, so that a reviewer can check it:

- An entry of the context, by its id.
- What was brought from the programme's knowledge base, as `brought:` with its words, its id and its date, as the next paragraph says (CX-07).
- A fact about the code, as `code: <repo>/<path>@<commit>`, which a reviewer can open.
- What a person in the session says, as `said: <role>, <date>`. It is used as a fact. A product manager carries much of the context in their head, and a paper written with one must not list what its author knows as doubts; the context's own facts rest on a person's word and a date too. The reviewer cannot see the session, so it takes it as given unless the context or the code contradicts it, and it lists as one note for the approver every `said:` that a target, a limit or money rests on. The approver is the check on those. What a person said is proposed to the context by PR when it will last beyond the item. An agent never writes `said:` for itself. A reply from someone outside the programme's roles, such as counsel, is written by the role that asked, with no new form: `said: <role who asked>, <date>. I asked <role> "<the question>". <Role> replied "<the reply>".` Without it, reviews took such replies for invented. On a question of kind target, limit, money or personal-data a person's word is the answer only if they hold the owner's role. From anyone else, a statement that sets one of these becomes a question to its owner, with those words as the recommended option. A reviewer's `Rule` on one of these is written as an `ask`, never as a rule to adopt: in a trial a charge began as a reviewer's suggested rule and nobody asked the sponsor.
- Anything else an agent found, which is neither context nor code nor a person's word, is not yet a fact of the programme. It stands in the paper as a risk of kind `fact` with its `Source` and `Date`, or is proposed to the context by PR. It never settles a question of kind target, limit, money or personal-data.

What nobody could find is written as not known, and becomes a risk or a question. A person's "I don't know" is an answer of its own: the question gets the status `not-known` and the field `Finds out` with the role that can find out, and the paper goes on with the recommended option as it does on an assumed answer. It is not asked again in the item until something changes, and it is shown once, in a list, to whoever confirms. `next` treats it as it treats an assumed answer: the next paper may start, the open point is listed with its role at every step, and the wait is reported only when nothing else is left to do. `next` also names, in the same list, an answer that went from confirmed back to assumed. A paper can be approved with a `not-known` only on a question of kind `fact`, and then a risk names it. A not-known answer, like an assumed one, is not a finding in itself, and it holds approval, never the next paper. A limit that nobody can define yet stops a PRD at its review, and is then settled as section 7 says. On any other kind it holds approval back as an assumed answer does, so a `must` expectation never goes out with a target nobody set. In a walk on peela the same three "I don't know" replies were asked again in every turn.

**"I don't know" has a way forward.** The rule above stays as it is. After an "I don't know" on any decision the writer asks the owner one more thing, once: do we go on with this open, until when, and what holds or is counted meanwhile. The owner's yes gives the question the status `agreed-open`, which is a status of its own and never `confirmed`, with two required fields beside `Decided by`: `Meanwhile`, what holds or is counted until the decision, and `Look again`, when it is taken up. It lets the next paper start and does not hold approval. A later answer of the owner makes the question confirmed. A paper that states such a point as settled is must fix. After a second "I don't know" on a `choice` the product role may decide to go on, in its own name; on a target, a limit, money or personal data only the owner may, and until then the question stays `not-known` and holds approval. An earlier version saved the yes as a confirmed answer, and sixteen open decisions of one paper then looked settled to the reviewer and to `next` (decision 067). On a target, a limit, money or personal data the yes is a person's. On a `choice` whoever holds the owner's role may give it, an agent too. What holds meanwhile must be something the next role can build from, or the point is still a gap. The goal is then not an expectation, the paper says what is counted meanwhile, and a risk names the question. Without that yes the answer stays `not-known` and holds approval. So an open target passes only as a decision with an owner on it, never as a gap, and the brief must still hold what the sponsor can judge the work by after launch: the reviewer reads whether it does. A target that can only be set from a count made after launch would otherwise make an honest brief impossible to approve. Whether a source really says what the paper takes from it is the reviewer's judgement, and a reviewer may fetch to verify a cited source. A reviewer never reads the writer's session.

**A question that can be decided.** `Weighing` says for each option what it gives, what it costs, measured against the targets and limits of the brief, and one example of what a user would see. A person cannot choose well from bare options, and an agent in the owner's role cannot match bare options to anything on record. Writing it also removes weak questions: when every option costs the same, it is a proposed rule and not a question, and an option that breaks a limit is not an option. The command checks that the field is there. The reviewer judges whether each option has its gain, its cost and its example.

**A recommendation has a reason.** With nobody there the whole lane rests on the recommended options, so each one says in `Reason` why, and where that comes from: an entry of the context, a fact about the code, or a sum. Where there is none it says `no basis found`, which tells the owner that this answer is a guess. The command checks that the field is there. Whether the source supports the reason is the reviewer's judgement. On peela three targets were recommended as "(b) 12%" and the like, each the second option of its list, with nothing to judge them by.

**The knowledge base, and the copy beside the paper.** Where a programme keeps what it knows is its own business (rule 18): a few context files, a company graph, or an agent that answers. Wherever it sits, it is the truth, and it holds two kinds of thing side by side, facts about today and decisions the company has already made. Three conditions make a paper checkable whatever stands behind it. One: whatever answers returns the entry itself, word for word, with a stable id, its source and its date, or says that it is not known. It returns no summary, and it decides nothing. Two: every entry a paper relies on stands in the paper where it is used, as `brought: "<the words, exactly>", <id or no id>, <date>`, where the id is whatever stable id the knowledge base gave, without a comma or a space in it, and not only an id of our own shape, and an answer of "not known" is brought the same way, so that the reviewer reads the same words the writer had and can look the entry up by its id. The form is allowed wherever `said:` is, and the reviewer takes it as given unless the context contradicts it. This is the form only: where the knowledge lives and who keeps it current is the programme's. A cited entry can be found: `check` reports the id of a context entry that is neither in the context folder nor quoted once as `brought:`, with its words, id and date, in this paper or an earlier paper of the item. Three: an answer from a knowledge agent is never a person's word and never a decision. When two entries clash, the agent settles nothing: both are shown to the owner of the meaning. The writing skills and the review skill ask for the organisation's standing decisions that bear on each limit, target and proposed rule, not only for facts, and a proposed rule that goes against one is a finding. In four walks on peela one ended because "the knowledge agent said not known" could not be traced, and in another a rule the product manager set clashed with a company rule that no reviewer could see.

**Which answers weigh most is data.** `Kind` is one of `fact`, `choice`, `target`, `limit`, `money` and `personal-data`. A `fact` asks what is so. A `choice` asks for a preference inside the targets and limits already given. The other four change a target or a limit of the brief, cost money, or show one person's data to another. Only their owner in person answers those four: `check` reports a `confirmed` answer on one whose `Source` is not `owner`, and `next` lists them first among what waits for the person. The writer sets the kind, and the reviewer judges whether it is the right one: a `money` question written as a `choice` is a must-fix finding. The list lives in the format today because no programme differs yet. Q-17 decides whether a programme may change it.

**An answer shows where it came from.** `Answer` is absent until the question is answered, and it comes with three more fields. `Source` is `owner` when the owner decided in person, and `recommendation` when the writer went on with its own recommended option. `Decided by` is the role, whether a person or an agent held it, and the date, in that order: `product, by an agent, 2026-12-27` or `sponsor, by a person, 2026-12-27`. The format checks the shape, because the person who confirms later must see whose answer it is and how old.

**Roles, not names.** No paper and no context file holds a person's name. The rules need two things only, the role and whether a person or an agent held it. Who the person was is in the programme's settings, in git and in the PR, and the run record keeps the identity of the checkout. A name in a paper goes stale when the holder changes, is personal data in a file many will read, and means nothing when an agent holds the role. A person's name in a paper is a finding for the reviewer, also inside words brought from elsewhere: in a quotation the writer puts the role in square brackets in its place. So the brief's header has no key `sponsor` either: the programme's settings already say who holds that role.

**A decision may be passed on by a person.** The holder of a role is often not in the session: a product manager goes to the sponsor, gets the decision and brings it back. That counts, on every kind of question, the four heavy kinds included. It is written `Decided by: sponsor, by a person, 2026-12-28, passed on by product`, with `Source: owner` and `Status: confirmed`. The decider is the holder of the role, and the role that passed it on stands beside it, so nobody has to take it on trust later: the sponsor approves the brief's PR and sees their own role against the words. An agent never passes a decision on. A person who speaks for themself without holding the role still does not settle a heavy question: their word is the recommended option, assumed. `Status` is `confirmed` with the source `owner`, `assumed` with the source `recommendation`, and `not-known` when the owner said they do not know. Who approved is not a field: it is the approving review of the paper's PR, as everywhere else. An assumption is never called an answer of the owner, in a paper or in a count.

**Who may write an answer.** No skill ever decides for the owner, and none changes or removes a confirmed answer.

- First, always, the writer's assumption. A writing skill cannot know whether a person is there, so it does not try to. It writes its recommended option as the answer, `Source: recommendation`, `Status: assumed`, writes the whole paper on it, and records the run. This holds for every kind of question, the four heavy kinds included: an agent may assume them and may never confirm them.
- Then, the owner's word. As its last act the skill shows the assumed answers one by one, the heavy kinds first, each with its weighing and recommendation, and asks for confirmation. If a person replies, it writes the reply as given, `Source: owner`, `Status: confirmed`, changes what rested on a replaced answer, and records again. If nobody replies, the work is already saved and the run ends clean. Recording what the owner said is not deciding for them.
- Two entries of the context that disagree always become a question, never a silent choice and never a dropped limit. That question carries the field `Record`, which starts with `conflict:` and gives the ids and quoted words of both, because a conflict is a fault in the context that someone must repair. `check` reports a `Record` line that is not a field of a question.

**A person's answer is never lost.** A skill is told never to change or remove a confirmed answer, and in a walk on peela it did so anyway while fixing a finding, and the review called the finding fixed. So a script decides. `record` keeps in each run record the words of every confirmed answer of the paper, with its question and its decider. When a later run of the paper has, for one of those questions, neither the same words nor another confirmed answer, `record` reports `answer-lost` with the question and the lost words, and `next` offers the paper's writer with that named and nothing else until it is restored. A fix may correct who decided, never the words. If an answer turns out not to count as confirmed, its words stay as the recommended option with the status `assumed`. Only the owner replaces their own answer. The answer then holds the new words, and the field `Replaced` keeps the last confirmed answer that was replaced, in full, with its decider and its date. Earlier ones stay in the run records, where `record` has kept every confirmed answer's words, and an `assumed` answer that changes leaves no trace in the paper. The paper is for the next reader, who must find what was decided without digging through what was decided before. An earlier confirmed answer counts as kept only when its words stand in full, as whole words, in the `Answer` or in the `Replaced` of the question with the same id: "(a) 3" is not found inside "(a) 30". And old words that stand only in `Replaced` count as kept only when the question's status is `confirmed` or `not-known`, so that nobody moves an owner's answer aside and puts an assumed one in its place. Anything else is `answer-lost`: new confirmed words alone do not excuse it, and neither do the old words spread over other questions. The field stands in the paper, where the approver sees it. The same holds in a fix after a review. A judgement attribute of the brief and of the PRD goes with it, must fix: what the paper says is what its confirmed answers say, in full, so a reviewer who confirms a fix also reads whether "every rider" has become "8 in 10".

**Work goes on, approval waits.** An assumed answer stands for the work that follows. The paper is drafted, handed over and reviewed with it, and the next paper may be written from a paper that has passed its review and lacks only the owner's confirmation. No paper is set to `approved` while it holds an assumed answer or an open question, and `check` enforces both with the `field-when` rule. So with no person the lane ends at its last paper reviewed, and `next` then waits for the person and lists every assumed answer, the heavy kinds first. At scratch.1 that is a reviewed PRD.

**Confirming, and what an overturned answer costs.** The owner confirms in one place: the writing skill of the earliest paper that holds assumed answers shows them, and on the person's word sets each to `confirmed` with the source `owner`, or replaces it. When all are confirmed and nothing was replaced, the writer sets the paper to `approved` and `next` moves to the following paper. It does so only when the paper's latest review has passed and is newer than the last overturn. A person may well confirm at the end of the writer's first run, before any review: the paper then stays `in-review` and goes to its reviewer as usual. `next` does not trust the status here either: for any paper of an item marked `approved` that has no such review, it offers the reviewer. A replaced answer is rework, and the rule is fixed so that nobody decides it case by case: the paper goes back to `draft`, its writer changes what rested on that answer and nothing else, hands it over as `in-review`, and it is reviewed again. A paper is never set to `approved` in the run that replaced an answer, and `next` offers its reviewer whenever the last overturn is newer than the last review, whatever the status says, so that text rewritten after the person's change is always read by someone. The reviews after an overturned answer count as a new first round, because the owner changed the ground and the writer did not fail. Every later paper written from it is then offered to its own writer again, with the changed answer named, and reviewed again.

`next` sees an overturn in the run records and nowhere else. `recommendations_rejected` is the total for the paper, counted afresh by `record` on every run. A writer's run overturned an answer when its total is higher than the total of the paper's previous writer run. Only such a run starts a new first round and puts behind every later paper whose last review is older than it. A later paper is behind until its writer has a run after the overturn, and then its reviewer is next. The order of events is read from the `at` of the run records only, never from the times of files, which git does not keep: the same papers in a fresh clone must give the same step. A run that only confirms leaves the total as it was, so confirming a brief redoes nothing. For the count to be right, the skill writes the option's letter in brackets first whenever the reply picks an option, and a confirmed answer with no letter counts as not the recommended option, because an owner who answers in words of their own has chosen something the writer did not offer.

This design was reached the hard way. For one day an agent in the owner's role answered from the context. In three runs of the lane it answered none of five questions, because a writer may not ask what the context settles, so every question that reached it was one the context could not answer. That skill is removed. It may return with Q-17, when an agent in the sponsor's role holds standing rules the writer does not.

All questions of a paper are still gathered once, before drafting (CX-04). One by one is only how that one batch is put to a person. An answer the owner says holds from now on is proposed as a standing choice in the context, by PR, so that the next item does not ask it again.

**Status.** The header's `status` is written by the writer of the paper, never by a command.

| Status | Set by | Means |
| --- | --- | --- |
| `draft` | The writer | Being written |
| `in-review` | The writer, when handing over | Passes `check` and is ready for review-paper. It stays so after a passing review while an answer in it is still assumed |
| `approved` | The writer, after a review that passes, in the same PR | Proposed for approval. It is true once the PR is approved and merged |

Only approved papers reach the default branch: the check fails a PR that would merge a paper whose header has a status other than `approved`. A paper with no status, which is a review or a challenge, is outside this rule: it carries a verdict, is checked every time it changes, and merges with the paper it is about. So on the default branch, the header and GitHub cannot disagree. `next` trusts the header of the checkout it runs in.

A header field that a `ref-resolves` or `ref-covers` rule names holds the path of another paper. `check` reads that paper too, and refuses if it is missing. A field may hold a list of paths, for a paper that traces to several. A paper in the same repo is named by a path relative to this file. A paper in another repo is named as `<repo>:<path>`, such as `peela-solution-design:items/INIT-PEL-002/design.md`, and is found through the workspace (section 6.12).

### The brief: what "shaped" means

"Shaped" is not a state a skill declares. An item is shaped when its brief passes its format, and the format is the only place that lists what a brief holds. In plain words a brief answers six things:

| Part | Answers | Checked by |
| --- | --- | --- |
| Problem | What is wrong today, for whom, how often and at what cost, with the source of that evidence, and why now. It states the job to be done, not a solution | Reviewer: three judgement attributes, job not solution, why now, problem evidence |
| Expectations | What must be true afterwards, each with how it is measured, and each marked `must` or `may flex`. A may-flex expectation is one that can shrink or wait to keep the appetite | Command for the measure being present, reviewer for whether it can be measured. A measure in a brief needs what is counted, the target and by when, and nothing else. The step that produces the number, and what happens in each situation, belong to the PRD |
| Appetite | How much the sponsor says this is worth: a length of time, and a cost if they wish. A cost the sponsor did not give is written as not given, and is not a question. It is the sponsor's statement of worth, not an estimate of the work | Command for presence, reviewer for whether it fits the expectations |
| Limits | What the work must not break or exceed. A limit set against today, such as "not longer than today", carries today's figure when the context has it. A limit that can be counted is a guardrail: it names what is counted and the level it must not pass, and it is watched after release | Reviewer |
| Risks | What is already known to be uncertain. Each is one of three kinds: a `fact` a person can check now, `code` that only the programme's code can show, or a `bet` that only real use settles. A bet names the measure that would show it false. Each becomes a question or an accepted risk in the PRD | Command for the kind and for a bet's measure, reviewer for the rest |
| Out of scope | What will not be done, with why | Command for presence |

A brief may also hold an Open questions section, shaped as in the PRD: what the sponsor must still answer before the brief can be approved. It is optional, and the format lists its fields.

**What the brief holds and what the PRD holds.** One test for one sentence. Would the sponsor use it after launch to judge whether this worked? Then it is the brief's. Does it say what happens in one situation, when, measured from what, what if? Then it is the PRD's. An expectation is one result for a person, one thing counted and one target. The number that defines the result stays, as in "told within 1 minute" when the sponsor judges by it. The rules around it do not.

Nothing is dropped by this. A behaviour that the intake or a person gives is kept in the brief's optional section Behaviour for the PRD, as an item `BHV-01` with three fields: `Says`, the words as they were given; `Source`, which is `intake`, a `said:` line or a question's id; and `About`, the expectations or limits it belongs to, one or several. No expectation repeats it. The brief's writer does not hunt for behaviour cases, and the brief's review raises no finding for a missing one, nor for a case that a given behaviour leaves open: that is a note for the PRD's writer. A missing result, target or limit is must fix as before. The words of a behaviour item are kept by `record` as a confirmed answer's are, and `answer-lost` covers them. A behaviour can be changed and withdrawn. A changed one carries `Replaced`, with the old words, their source and the date, under the same rule as an answer. A withdrawn one keeps its id and has `Says: withdrawn`, with the source of the withdrawal, and the PRD need not carry it. A change with neither is lost words, as before. The earlier rule accepted changed words only when the source was a confirmed question, and a writer then named a false source to satisfy the command. A check must never push a writer into a false source. An ask that is a result, such as "kept up to date", is an expectation, and so a question on how the sponsor would judge it, never only a behaviour item. A target of the sponsor is never written as a behaviour item either: one that stands only there is must fix, so the section cannot be used to keep a target from being tested.

The PRD then carries each one in full. A requirement or a rule that carries a behaviour names it in the field `Carries`, as `Carries: BHV-01`, and the command reports a behaviour item of the brief that nothing in the PRD carries. The PRD's reviewer compares them one by one, and a behaviour that is lost, weakened or narrowed is must fix. Each becomes a requirement with an example that passes, one that fails and an Otherwise, or a rule. So the bar is not lower: the same words are tested as hard, in the paper that has the shape for it. Two walks of one item on peela ended at the brief's last review on the same few sentences, how and when a waiting rider is updated. All 8 findings of the second walk sat there, and the PRD skill was never reached.

**Each fact once.** A sum, a risk and a question point to a measure by the id of its expectation and do not write it again. In the second walk the same rule stood in the measure, the sum, a risk and a question, the brief grew from 2,227 to 2,664 words, and each copy had to be fixed.

**Nothing of the intake is lost, and nothing is added.** Two judgement attributes of the brief, both must fix. Every ask of the intake is in the brief as an expectation, a limit, a question, a behaviour for the PRD, or out of scope with the reason. And the brief states nothing as a fact, a want or a decision that has none of five sources: the intake, the context, a confirmed answer, a `said:` line or a `code:` line. A fact from the intake needs no mark. Risks, the options and weighing of a question, and figures worked out from cited facts are the writer's own work and are not findings. The reviewer can judge both only because it is given the intake (SK-06). On peela the intake asked that riders be "kept up to date while they wait", the brief dropped it, the PRD followed the brief, and both reviews passed, because neither reviewer had the intake. The same brief said "every weekday", which nobody had said.

**The sum for each target.** An expectation carries the field `Sum`: today's number, the target, what has to change and by how much, and what reaching it does to each limit. A sum, because a sentence can be filled in without thinking and a sum cannot, and because a reviewer can redo it. The command checks that the field is there, and the reviewer redoes the sum. Almost every target pushes on something, so the pushing is not the fault. It is must fix when a target pushes against a limit, or another target makes it nearly impossible, and the brief does not say so and settle it: with a different target, a question to the owner, or a risk with a measure. A wrong sum is must fix too. On peela a target of 12% cancelled rides, down from 19%, put about 600 rides an hour on a desk that manages 630 instead of about 550, while a limit said the wait may not grow. Nobody had done the sum, and the PRD's line for this was filled with "the share falls when fewer peak riders cancel".

**The writer checks its own fix.** After every fix the writer goes through each number, time and promise that is new in the paper and names the answer or the source it comes from. One that has none is taken out and becomes a question. This holds only for what the writer added itself. What a person gave is never deleted: where a finding asks for its source, the writer gives it its `said:` line. Until now only the reviewer was told to compare. In the second walk the writer, fixing a finding, added a promise of one minute that nobody had given, and that one finding ended the walk.

**Exact words.** A shorter answer that confirms does not remove detail already on record: the writer keeps the detail and asks whether it stands. And the reviewer compares the strength of words, not only their subject. "I know of none" is not "there is none", and not known is never none. When two confirmed answers clash, the writer shows both to their owner, word for word, and asks which holds. The measure stays as it is until the reply. The question's options are the two answers and, where there is one, a wording that keeps both, and only that wording may be recommended. The clash is said in what the writer hands back, first, and not only written into the paper as a question.

**The other way people may react.** For each expectation the writer asks how reaching it could make the person it is for do the opposite. Where there is such a way, it is a risk of kind `bet` with its measure. Where there is none, nothing is written. In the second walk the main danger, that a rider told "9 minutes" leaves sooner, stood only inside a sum.

**Who settles the details of a target.** The sponsor sets a target. A question about a detail inside a target already set is of kind `choice`, and its owner is product, unless the programme's context says otherwise. The writer takes the owner from that and does not pick one question by question. The rule stands in the statement of the attribute on questions in the brief's format and in the PRD's, in the same words, so that each paper's writer and reviewer read it, and no skill repeats it. A question has one owner: one that mixes a sponsor's part and a product's part is split in two. It also holds one decision or one fact, and the writer splits it when writing. "Who does it" is a choice, never a fact. An option that goes against a rule or a requirement of the same paper names the one that would change, and an option that breaks a limit stays forbidden. That holds for a confirmed answer too: splitting it into two questions, each keeping its own words and its own decider, changes no answer and is allowed. The question that keeps the id carries the old words in `Replaced`, so `answer-lost` needs no exception and still reports any word that is dropped.

**A target says who gave it.** Every expectation carries the field `Rests on` for its measure: `intake`, a `said:` line, or a question's id, and the command reports one without it. The intake is named here although other intake facts need no mark, because a script cannot tell an unmarked intake target from an invented one. A limit whose content comes from a question carries the field too. The command checks that a question named so exists in the paper. Without it a target that nobody has decided stands in the brief as `must` and looks settled. In the PRD a rule does the same through its `Source`, as `brief OPQ-01`.

The brief's sections, attributes, path and place in the flow are in `formats/brief.toml`. Phase 0 wrote that format with a planted case for every attribute, including the reviewer's ones, which must pass `check` clean. Phase 1 proves that review-paper catches them.

### The PRD and the review

**A PRD is one increment (decision 070).** No PRD is complete in one go, and the lane does not try to make it so. A requirements paper says which journeys and capabilities it builds and which it does not, and it is judged against that scope and nothing wider. It may build paying for a booking and leave giving money back to a later paper. The test of PF-10 below is read inside the scope: what must be decided is what this increment builds.

*The edge is named.* Each entry under Out of scope is an item with an id and says three things: why it is out; `Leaves`, what the person is left with where an ordinary journey meets it, or "nothing"; and `Before go-live`, yes or no, as its owner said it, or "not said". The requirements paper names the brief's entries by id and does not repeat them. A cell of the journey table may be answered by such an id, and is then full. An ordinary journey that runs out of scope with no entry is must fix. An entry that is there is finished: the reviewer asks for no rule, flow or decision on what the paper says it does not build.

*Out of scope is not a hiding place.* What a target, a limit, a given behaviour or a confirmed answer needs goes out only on its owner's word. The reviewer checks that the targets still hold and that the main journey still runs from start to end. `later` and out are different things: a `later` item is decided by the next paper, and an out-of-scope entry is not done by this increment.

*Fit to build and fit to go live are two judgements.* The product role may build an increment that the business would not launch alone. Whether to go live is decided at release, by the business. `Before go-live` records what the owner said and decides nothing. Conditions for launching what is built are not out-of-scope entries and are not written there. They belong to the release lane.

*What is fixed before going on.* A point is must fix when it breaks the goal, a target, a limit, money or personal data inside the scope, and would show only after people were harmed, money moved, data was kept or much was built. A journey that runs out of scope unnamed, and a missing step of the ordinary course, are must fix as said above. So are a confirmed answer that is lost, weakened or contradicted, and a fact, a number or a promise that nobody gave: they are cheap to see and dear later, whatever the bar says. Everything else goes on as a note. The builder takes the simplest answer and records it with its reason, so that no choice is silent.

*What comes back.* A gap found later comes back as a change request against one requirement, or as the next PRD when it is a new capability. Only the change is checked, by the rule "A pass belongs to the text that was read" (section 7). The command carries change requests from the solution lane on. Until then `next` hands the notes and the entries with `Before go-live: yes` to the next role and to the approver as a list, so that what comes back later is not lost. The measure of the product skills is then the change requests that touch the goal or a target, which are misses of the review. The others are normal. A count of missing decisions from a reading stands in until the solution lane exists, and counts only points that meet the bar above.

**A well written PRD (PF-10).** One test decides it: can the next person design, build and test from this PRD without making a product decision alone? Every point where the product must decide how it behaves is decided in the paper, or named in it as a risk or an open question with an owner. That is not the same as knowing everything. It means there is no silent gap, and what turns up later comes back as a question against one requirement or becomes a follow-up item.

The test is met through these attributes. The list says what each one is and who needs it. The format file says how each is checked, and is the only place that does.

| # | Attribute | Who needs it |
| --- | --- | --- |
| 1 | Traceable: every requirement serves an expectation, and every expectation is served or put out of scope with why | Sponsor |
| 2 | Sufficient: the requirements together reach each target, and each target names what makes its number move, by the sum the brief gives | Sponsor |
| 3 | Bounded: every limit of the brief is kept, and nothing goes beyond its scope | Sponsor |
| 4 | Testable: each requirement has an example a person can call pass or fail | Spec writer, tester |
| 5 | Decided when it goes wrong: each requirement says what happens otherwise | Spec writer, builder |
| 6 | No silent decision a user would notice: the states a thing can be in and who moves it, who may see what, what is kept and for how long | Tech lead, builder |
| 7 | Consistent: no requirement contradicts another, the programme context, or another approved PRD | Everyone |
| 8 | The whole journey: every step from a person's first action to the outcome, for everyone it affects | Tech lead, tester |
| 9 | Honest: nothing unconfirmed is stated as fact. What nobody confirmed is a rule marked proposed, a risk with its kind, or an open question with its owner | Everyone |
| 10 | Measurable: each outcome says what record it is counted from | Whoever closes the item |
| 11 | About what, not how: no repos, services, tables or technologies | Tech lead |
| 12 | One meaning per term | Everyone |
| 13 | Says what can give when the appetite runs out | Whoever plans the work |
| 14 | Each fact once: a reader finds an answer in one place | Everyone |

These add to what the formats already check, and nothing is taken away. Every attribute of the brief stays, with its appetite of time and cost, its expectations marked must or may flex, its limits and guardrails and its risks, and so does every attribute of the PRD. One changes its weight and none is removed: the PRD's size, as said below.

Attributes 12 and 14 and the states of attribute 6 are carried by the Rules section described below. Attribute 13 is not yet in the format, and is decided from the PRDs that the rounds of plan step 1.13 produce.

| A PRD must not hold | It belongs to |
| --- | --- |
| Repos, services, tables, technologies, contracts between services | The impact, design and contract papers of the solution lane |
| How the work is split, ordered or estimated | The specs and the plan |
| The exact wording of a screen or message, unless the sponsor decided it | The spec |
| A number only the code can give, such as a response time budget | A risk of kind `code`, settled in a later lane |
| The history of how each decision was reached, or a copy of itself in another form | Nowhere. The answers stay in Open questions, and git holds the history |
| A decision nobody can see was made: a default written into a requirement as if it were given | Nowhere. It is asked, named as a risk, or written as a rule marked `proposed` |

**Where each fact comes from.** Every fact in a PRD has one of four sources: the brief and the context; the sponsor, through a question with options; the writer, as a decision marked `proposed`; or nobody yet, in which case it is a named risk. The writer sorts every gap into one of the four and never fills one quietly.

**What is asked and what is proposed.** The writer asks a person only when an option would do one of four things: change a target or a limit of the brief, change a standing choice of the context, cost money, or show one person's data to another. Any other decision the writer makes itself, writes as a rule with `Source: proposed`, and the approver accepts or changes it when approving the PRD. So every decision the writer made stands in one list in the paper, and approving the paper is accepting that list.

The writer asks once per PRD, all questions together. It asks again only when a review raises a must-fix finding that is on that list of four. Whatever is still open after that becomes a proposed rule or a named risk, never another stop. Every option of a question is complete, so that its letter alone settles the matter, and no option breaks a limit of the brief or a standing choice. The recommended option is the simplest rule that reaches the targets.

A proposed rule is judged as it is written. It is a finding only when the rule itself does one of those four things. That some other option, which the writer did not take, would have done one of them is no fault of the rule: some rejected option always breaks a limit.

The list is short on purpose. Its first form also named time and what a person loses, and those fit almost any decision: the second round of plan step 1.13 asked 14, 19 and 16 questions per PRD in up to six stops, and every proposed rule was sent back as something that should have been asked.

**What need not be written.** Unless the paper says otherwise, an action that is not allowed changes nothing, and the person is told why. A PRD does not repeat this in every requirement, and its absence is not a gap. The facts and the standing choices of the programme context hold for every paper without being repeated, so a paper that does not restate one has no gap. A brief that names one window for its measures means it for all of them, and a limit on how long one action takes needs no date.

**Rules.** What holds for more than one requirement is written once, in an optional section Rules: who may act, limits, the states of a thing and what moves them, who sees what. Each rule is an item with a `Source`: the brief, the context, the id of a question, `proposed`, or what was brought, as `said: <role>, <date>` or `code: <repo>/<path>@<commit>` (6.1). A source that rests on a question names the paper and the question, such as `brief OPQ-01`, so that the person can see in the PRD what would change if that answer were overturned. A rule whose source does not say what the rule says is a must-fix finding: a limit nobody gave must not pass as the brief's. A requirement points to a rule and does not repeat it. This is where states, the meaning of a term and "each fact once" are settled: the PRDs of the first round reached 4,982 and 4,002 words because the same rules were repeated in every requirement.

**A requirement changes something.** `write-requirements` starts from what must become different, for whom, to reach each target. What is already so today, or only restates a limit, or only says how something is counted, is not a requirement: it belongs in a rule, a limit or nowhere. A requirement that changes nothing for anyone is a must-fix finding. In the PRD of the agents' walk on peela 4 of 8 requirements gave the rider nothing new.

**The review reads the paper before the lines.** `review-paper` first reads what the paper was written from, and answers three things in this order: is anything lost, would it work, could the next person build from it. Only then does it go through the checklist. A reviewer that only checks lines passes a paper whose every line is fine and whose whole is not: on peela it raised no finding on a brief with four faults. A rule that a note suggests is judged by the writer against the expectations before it is taken, and may be left open with the reason (decision 051).

**A missing question does not send a paper back.** A finding has a third weight beside must fix and note: `ask`. The reviewer uses it when nothing the paper states is wrong and the only repair is to put a question to its owner, or to split or relabel a question while no rule, requirement, target or limit changes in substance. Its `Rule` holds the question, the owner and the kind. It does not stop a pass. In the step after the pass the writer adds the question, with a recommended option as for any question, and marks the finding `accepted`. While an `ask` finding is open, `next` does not offer the next paper and the paper cannot be approved. Approval is not made easier by this: an unanswered or assumed question holds approval back already, and an answer against the recommendation already calls for a new review. A statement that is wrong, lost, invented or contradicted stays must fix, and so does a measure without a target. In one walk two of the last three must-fix findings only said that a question was missing; each cost a round, each fix brought new text, and the next review found something new in it.

**A gap that is named becomes a question.** A gap the writer names, or a person names in the session, is written as a question with its owner before the paper is handed over, never only in what the writer hands back, in a risk, or inside an answered question. A condition that one role sets on another role's target, limit, money or date is such a gap. `next` can only see questions. A risk or a reason that says "until someone confirms" with no question behind it is an `ask` finding.

**The first round finds the size of the thing.** Unless the intake or the context answers them, the brief's writer always asks in its first round: how large the problem is today, whether a smaller version would do, whether it is worth doing at all, and what the person affected gets when it fails. It works out the gain from the answer and shows it with the next question to the owner. The skill does this with no persona beside it.

**A finding closed in another way says how.** A writer that sets a finding to `fixed` without doing what its `Rule` or `Settled` says writes the field `Closed by`, in one of two uses only: the owner answered otherwise, with the question's id, or the order rests on a wrong fact, with the fact and its source. The reviewer reads it and confirms or reopens. In both writing skills one order of instructions holds, in one place: a later answer of the point's owner, a settled order, a person's words, the limits, the open findings, the skill's own recommendation. When `next` names a writer because of findings, it prints the ids of the open must-fix findings.

**The wording of a measure.** A measure that can be read two ways is a fault. When the owner's recorded words settle which reading is meant, it is a note that gives the exact words to use, and the writer takes them after the pass, as it does a suggested rule (decision 051). When they do not settle it, it is must fix and becomes a question to the owner. Before handing over, the writer tries each measure on two example cases and holds a person's reply to the same test as its own text: a reply such as "at once" is asked back once for a number. In the same walk each fix of a measure brought new wording, each review found a fault in the new wording, and the rounds ran out on a paper whose content was agreed.

**A contradiction is proved, not claimed.** A finding that two statements contradict quotes both and gives one concrete situation in which they demand different results, in the finding's field `Situation`. A reviewer who cannot give one writes a note. This holds in every review round and for every paper. In the second round of plan step 1.15 three such findings arrived late, on text the first review had read, and stopped two of three runs. One was real: only a member may book, and staff book too. Two were not, and neither could have named a situation. The format checks that the field is there on a finding of the consistency attribute. Whether the situation is real is the reader's judgement, with a planted case on each side.

**What counts as a gap.** A paper is judged by its own job. What the next paper exists to decide is not a gap in this one: in a brief, what happens in one situation is the PRD's to decide, and its absence is never a finding there. And a gap is must fix only in two cases. One: it is a decision the writer would have had to ask, because it changes a target or limit of the brief or a standing choice, costs money, or shows one person's data to another. Two: it is a fault under another must-fix attribute, which is a contradiction, a missed target or limit, a missing step or party, or an example that cannot be tested.

Every other undecided point is a note, and the note carries the rule the reviewer suggests. After a passing review the writer adds each suggested rule to Rules with `Source: proposed`, word for word or shorter, and sets the note's `Status` to `accepted`. It adds no rule of its own at that step, so nothing enters the paper that the reviewer did not write. A note the writer disagrees with stays `open` for the approver to see. No note is deleted. No second review reads the added rules: the approver is their check, which is right, because they are the sponsor's to accept. So every gap is still filled and stays in sight, and it no longer costs a round.

The earlier threshold, "anything a user would notice", had no end: a careful reader always finds one more. In the fourth round of plan step 1.13 five of six reviews were right and a paper almost equal to the clean one still drew four must-fix findings. From the second review round on, a new finding on text that has not changed is must fix only for a missed target, limit or privacy rule, or for a contradiction. Anything else found late is a note: the reviewer had its chance at that text in round one. Without this threshold a review does not end: in the first round, after every finding was fixed, the second review raised 8 and 7 new findings, 10 of the 15 on text that had not changed.

**How the writer works.** It walks the journey from the first action to the outcome. At each step it asks what moves the target, what can go wrong, what changes state, and who sees it. Then it follows one case over time: what happens first, when something changes, when it is late, when it is not known, and when it ends. What is undecided there is settled in the PRD, by a behaviour of the brief, a rule or a question. The walk goes on record. The writer hands a table to `record` with its run: one row for each person affected and for each member of staff whose work a target rests on, one column for each moment, and in each cell the ids of the requirements, rules or questions of the paper that settle it, or `design`. The format declares that its paper needs the table and names the moments, so no code names the paper and no skill lists them. `record` refuses the writer's first run without it, and any run after the paper's requirement ids changed. It refuses an empty cell and an id the paper lacks. The reviewer makes its own table from the paper alone, before the checklist, and compares it with the recorded one only afterwards. What someone can know or do, when, and through which channel is product's. How it looks, sounds or is worded is design's. In a trial the writer was asked for the table in its output, never printed it in six turns and ended each as passed, while the reviewers' own tables led to three of the seven must-fix findings. A step that no command looks at can be skipped.

**The ordinary course first, and a sense of proportion.** Writer and reviewer first settle the ordinary course for each person: what they are told, in what order, what they pay or are paid, and when it is over. Then the rare cases. For a missing case the reviewer says how often it happens and how bad it is. It is must fix when it is part of the ordinary course, or when it breaks a target, a limit, a rule on money or privacy, however rare. Otherwise it is a note, and `design` or "accepted as a risk" is a right answer to it. The writer prefers one simple rule to one rule for each case. After a settlement only what was ordered changes, and after any fix the writer checks what rested on the changed text. The bar is not lower: a gap in the ordinary course is must fix, and in the same trial three such gaps were missed three times while eight rules covered one rare slip, and the paper grew from 5,525 to 9,104 words. Before it asks a person anything it goes through a fixed list of areas, the attributes above, and marks each as clear, partial or missing. Questions come only from what is partial or missing. They are asked in one round, the costliest first, aiming for five or fewer and never hiding one to stay under five.

**How the reviewer works.** It reads the paper first as the person who must build from it, and notes every place it would have to guess. Only then does it go through the checklist. A checklist alone finds what the list names: in the first rounds of scratch.1 the reviewer caught every planted fault and passed three weak PRDs, one of which lets a member confirm arrival until 10:15 and releases the room at 10:15. A place where the reader must guess is a finding under the attribute it belongs to.

`Otherwise` carries attribute 5. The reviewer reads it against a fixed list of situations: the condition is not met, the person is not allowed, it is done twice or by two people at once, something it depends on is not there, it is undone. Each is decided in `Otherwise` or by a rule, does not apply, or is named as a risk.

**The brief holds only what the sponsor judges by.** A question is asked in the brief only if its answer could change an expectation, a limit, or whether to do the work. Everything else that comes up while shaping, the product role's own rules included, is written as a question with the status `later`: its title, owner, kind and status on one line, and a `Recommendation` if someone proposed an answer. `later` is allowed on kind `choice` or `fact`, never on a target, a limit, money or personal data. It holds neither the next paper nor approval. A behaviour in the brief comes from the intake, from what was brought, or from an owner other than the role that writes the paper: `check` reports a behaviour whose source is the writing role, and a question that role owns whose status is not `later`. The requirements paper names each `later` item in `Carries`, on a requirement, a rule or a question of its own, and the command reports one that is missing, as it does for a behaviour. The brief's review raises nothing on a `later` item, except that it does change what the sponsor judges by, in which case it is asked now. In one brief 46 of 69 questions could not change what the sponsor judges by and 22 of 32 behaviours were the product role's own rules, so requirements were written and reviewed one paper too early (decision 067).

**A changed rule is tried before the review.** `record` keeps a checksum of each limit, behaviour, requirement and rule. From the first review on, a writer's run gives `record`, for each such item that is new or changed since the last recorded run, one row under `tried`: the item's id; `case`, one concrete situation where something changes on the way; `result`, what the paper makes happen in it; and `against`, the ids of the expectations, limits and answers it was read against. `record` refuses the run when a row is missing, a cell is empty or an id in `against` does not stand in the paper, and names every one at once. An unchanged item needs no row, a first version needs none, and words put in as a reviewer's exact repair need none. `checklist` prints the shape of the row. The command sees which items changed and that each was tried. Whether the trial is honest is the reviewer's judgement. A rule that a person gives is tried in the same way, and a clash goes back to that person. Naming the ids a new rule touches was not enough: four of five must-fix findings of one walk were a new rule that went against a confirmed answer (decision 067).

**A repair whose words are settled needs no further review.** A must-fix finding may carry `Replace`, words that stand exactly once in the paper, and `With`, the words that take their place, or a lone hyphen when the words are taken out. The reviewer writes the pair only when the recorded answers already settle the repair, and `Why` names those answers by id. `check` on the review reports one field without the other, `Replace` not found exactly once, a number in `With` that the paper does not hold, and words that lie inside an expectation, a limit, the appetite, a `Replaced` field, a confirmed answer, the `Says` of a behaviour, or a question on a target, a limit, money or personal data. When every open must-fix finding carries the pair, `next` names the writer. After the writer's run the command undoes the replacements in memory and compares the checksum with the one the review's run record kept of the paper it read. When they are equal the paper counts as passed, in the last allowed round too, and `next` lists these findings with their new words for the approver. When they differ, or one open finding has no pair, the paper needs a review as before. The bar does not move: the fault is repaired and the command proves that nothing else changed. In three runs one small fault brought in by a fix stopped a whole paper, because the last review is the first to see the last fix (decision 067).

**The reviewer reads as the builder does.** The table of persons and moments asks which rule settles each cell, and a cell with a rule looks full. So the table has one more cell for each moment: what the builder would have to decide alone here, such as a threshold, until when something is possible, who can reach whom, and what is kept. The writer fills it before handing over, the reviewer fills it in its own reading, and `record` demands it of both; "nothing" is a right answer. An entry on the ordinary course is a finding: a note with a suggested rule, and must fix where a step of the ordinary course is missing. Where what is on record settles it, the reviewer writes the rule from the record, with its id. A rare case is a note. How something is built or looks is neither. "Reads as the builder first" had been a line in the review skill since decision 049 and did not happen, and two readings of a passed paper still found about twelve ordinary product decisions missing (decision 069).

**The person the work is for is served.** Each expectation of the brief carries one line, `Met while the goal fails when`: how the target could be met while the person in the Problem is not served, and what guards against that. A brief that does not say it, or names no guard, is must fix, because the writer can mend it. A guard that needs a new target or limit is an `ask` to the sponsor, which holds the next paper and approval. The review of the requirements paper reads each case against that line. In two walks a reviewer saw that the very person the work was for might not be served and weighed it as a note, because every target was met.

**What a stopgap and an open answer hold.** `Meanwhile` says who does what, from when. If it goes against another owner's recorded words, that owner says yes too. `not-known` holds the owner's own reply, and a question nobody has put yet is asked, never written as not known in its owner's name. When several questions hang on one fact, that fact is asked first. Before the first answer is written the writer asks once who replies, a person or an agent. An answer holds only the owner's words, and the writer's reading of it stands beside it, marked as such.

**Two papers, one count.** A measure that the brief and the requirements paper count differently is must fix. For each target the reviewer asks what is recorded to count it and whether that may be recorded; if nobody has said so, it is an `ask`.

**Nothing is written for the reviewer.** A writer writes no message for the reviewer, and neither does the product role. What a reviewer must know stands in the paper, because a reviewer judges the paper alone.

**Size stops nothing.** The goal is a paper that does its job, and a count of words does not measure that. `check` prints the word count of the whole file as information, and beside it the number of questions and their words, no shipped format has a size rule or keeps a number, and no reviewer has to explain a length. This holds for every paper: brief, PRD, review and context file. What stays a fault is about content: saying the same thing twice, and filler, which the reviewer finds by reading (attribute 14 of the PRD). The limits were tried and each one cost more than it saved: a PRD limit of 4,000 words was dropped for completeness (decision 049), the brief's 600 would have squeezed out its sums and reasons (decision 057), and a cap of 550 words on the reviewing skill made the builder cut rules the reviewer needed (decision 058). The real fault in rc.9.2 was never length: 28% of its PRD for peela was a manifest repeating the paper.

The PRD's sections, attributes, path and place in the flow are in `formats/prd.toml`. A draft PRD need not pass `check`. A writer whose run ends before every question has an answer leaves a draft, and `next` reports it as waiting for answers. `check` must pass before the status becomes `in-review`.

The review's sections, attributes, path and place in the flow are in `formats/review.toml`. `check` opens the paper a review is about as `<of>.md` in the review's own folder, and refuses with `no-file` if it is not there. A review is not drafted, approved or merged on its own: its `verdict` is its state, it is checked by `check` whenever it changes, and it reaches the default branch in the PR of the paper it is about. The rule that only approved papers merge applies to papers that have a status. A review has no judgement attribute, because nobody reviews a review. `next` does not trust the verdict alone: a review with an open must-fix finding counts as a send-back whatever its header says.

**Context file.** One file per topic, at `context/{name}.md` in the meta repo. Header: `paper`, `format`, `topic`, `status`, where status takes the same three values as any paper. It has no `id`, because it is a standing paper: it belongs to the programme and not to an item, and it changes by PR for as long as the programme lives.

| Section | Required | Holds | Checked by the command |
| --- | --- | --- | --- |
| Facts | Yes | Items `FCT-01`. A one-line statement as the title, fields `Source` and `Date` | Both fields present. `Date` is a date |
| Standing choices | No | Items `CHC-01`. Fields `Decided by`, any role of the programme file, and `Date` | Both fields present |

The reviewer judges two things: each fact is a fact and not an opinion or a wish, and no fact contradicts another context file.

### What is kept, and what is working paper

Every format says how long its paper is kept, in `keeps`. There are three classes.

| Class | Papers | Rule |
| --- | --- | --- |
| Standing | Context files. Proposed for contracts in Q-08 | Belongs to the programme. Changed by PR through the programme's life. Git holds every earlier version. Never removed, only superseded |
| Record | Intake, brief, PRD, impact, design, spec, release, close, and the wave record | Belongs to an item. Frozen when approved. Never rewritten or moved by a release, never removed. Amended only by a reviewed PR (Q-22) |
| Working | Review, challenge | Needed while the item is open. close-item removes them in its PR, after the close paper is approved. Git still holds them |

Three rules keep this safe. A record or standing paper never links to a working paper, so removing one breaks nothing, and a test on the formats enforces it. A working paper is removed only through a PR, never by a command. And the run records are not papers: they are kept, because the measures are computed from them (Q-04).

Appetite and size are different things. Size is how large the work is, and the command will decide it. Appetite is what the sponsor will spend. At scratch.1 the appetite is recorded and reviewed only. What happens when work outgrows it is Q-21.

### 6.2 A format

```toml
paper = "prd"
version = 1
path = "items/{id}/prd.md"

[[section]]
key = "requirements"
title = "Requirements"
item_id = "REQ-\\d{2,}"
fields = ["Who", "Can", "Example", "Expectation", "Affects"]

[[attribute]]
id = "PRD-M05"
kind = "mechanical"            # guarantee | mechanical | judgement
rule = "ref-resolves"          # absent for a judgement
section = "requirements"
field = "Expectation"
target = "brief:expectations"
statement = "Each requirement traces to an expectation that exists in the brief."

[[attribute]]
id = "PRD-J03"
kind = "judgement"
must_fix = true                # false makes a finding a note
statement = "Each requirement names every party it affects."
```

A format also says where its paper sits in the flow. The keys below are a closed list. There is no other list of steps anywhere, and the format reader refuses a format that lacks a required one (`bad-format`).

| Key | Required | Default | Says |
| --- | --- | --- | --- |
| `after` | No | none | The papers that must be approved before this one is written |
| `starts_from` | No | absent | For a first paper: the raw input it is written from |
| `skill` | Yes | | The skill that writes it. `"none"` when writing it is never a step |
| `role` | Yes | | The role that writes it |
| `home` | Yes | | `meta`, `solution-design`, `service`, or `same` for the folder of the paper it is about |
| `per` | Yes | | One per `item`, `repo`, `contract`, `paper` or `programme` |
| `keeps` | Yes | | `record`, `working` or `standing` |
| `needs` | No | none | The capabilities the step needs. Empty in every format until scratch.2 |
| `blocks` | No | `false` | For a paper written about another paper: whether an open must-fix finding in it sends that paper back. True for a review, false for a challenge |

`needs` and `blocks` are named now, before any code, because without them the solution lane would have to teach `next` which skill wants the code graph and that a challenge is not a review, by name. That would break FL-10. Any later lane that seems to need a new key gets it by a change to this table first.

Besides these, a format requires `paper`, `version` and `path`, at least one `[[section]]` unless the paper has none, and its `[[attribute]]` entries. A judgement attribute that names a `rule` is refused when the format is loaded.

```toml
after = ["brief"]
skill = "write-requirements"
role = "product"
home = "meta"
per = "item"
keeps = "record"
```

The review and the challenge formats carry `per = "paper"`, `home = "same"` and no `after`. `same` means the repo and folder of the paper they are about, so a PRD's review is in the meta repo and a spec's review is in its service repo. A review is written for a paper that is `in-review`, by the skill and role its format names. `next` works from these keys alone.

The values of the brief, the PRD and the review are in `formats/brief.toml`, `formats/prd.toml` and `formats/review.toml`, and are not repeated here (constitution rule 3). A format's values are listed below only until its file exists, and the row is deleted in the phase that writes the file:

| Format | after | starts_from | skill | role | home | keeps | per | blocks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| context, from scratch.1 | none | absent | none | product | meta | standing | programme | false |
| challenge, from scratch.2 | none | absent | challenge-paper | challenger | same | working | paper | false |

`needs` is empty in every format until scratch.2. `next` prints the capability list by reading `needs`, never as a fixed empty list.

The brief comes after nothing: it is the first paper. Its format carries one more key, `starts_from = "items/{id}/intake.md"`, the raw input it is written from. A format with no `after` is offered when its `starts_from` file is there and its paper is not. So `next` learns where the intake is from the brief's format, and its own code names neither. Its writer's role is product, and the sponsor is its approver. A context file has no skill, because `next` never offers writing it as a step: a person, or a skill that has learnt a fact, proposes a change to it by PR. Its review is a step like any other: a context file that is `in-review` gets review-paper, asked for with `prayog next <path of the file>` because there is no item to ask about. The review sits beside it, as `home = "same"` says. Whoever changes an approved context file deletes its old review in the same PR, so one context file never has more than one review and never one of an earlier text. `per = "programme"` means the paper belongs to no item. It offers the step whose `after` papers are approved and whose own paper is missing or not approved, and the review of a paper that is in review. A lane is a set of formats, and adding one changes no command (FL-09, FL-10).

A path may use these placeholders, and no others: `{id}` the item, `{of}` the name, without `.md`, of the paper a review or a challenge is about, `{name}` the name of a paper that has one of its own: a contract, or the topic of a context file. So one review format serves every paper. Its path is `{of}-review.md` in the folder of the paper it is about, which in an item's folder gives `prd-review.md` and `spec-review.md`.

A guarantee is written like a mechanical rule. The kind says what breaking it means: a guarantee protects honesty and provenance, a mechanical rule protects form.

```toml
[[attribute]]
id = "PRD-G01"
kind = "guarantee"
rule = "header-field"
fields = ["paper", "format", "id", "status", "brief", "author"]
statement = "The header names the paper, its format version, the item, its status, its brief and its author."
```

The rule types are fixed: eleven. A rule that none can express is a judgement. There were twelve until the size rule was removed (decision 058): `check` still prints a paper's word count, and `--json` gives it as `words`.

| Rule type | Checks |
| --- | --- |
| `header-field` | Named header fields are present, and the header holds no key the format does not define. A key is defined when the format's `header-field` attribute lists it, and by nothing else: a rule such as `field-when` may name a field of an item, which says nothing about the header. Each extra key is one finding of this rule's attribute, so a review that carries a `status` or an `id` is reported (decision 045) |
| `header-vocab` | A header field holds one of the listed values |
| `section-required` | Named sections exist and are not empty. A section the rule does not name is optional |
| `item-id` | Item ids match the section’s pattern and are not repeated |
| `item-field` | Every item has the named fields |
| `field-pattern` | A field’s value has a required form |
| `ref-resolves` | Ids in a field exist in a section of another paper |
| `ref-covers` | Every item of another paper’s section is referred to, or named in a given section |
| `min-items` | A section that is present has at least a number of entries. If the section is absent the rule does not fire: whether it must be present is `section-required`'s business |
| `field-count` | A field holds between a least and a most number of lettered entries |
| `field-when` | A field is present whenever another field has a given value. The other field is a header field, or a field of the same item |

A refusal means the command could not do its work, and it exits 2. The refusal codes are fixed, and each has a test:

| Code | When |
| --- | --- |
| `no-file` | The paper, or a paper its header names, is not there or cannot be read as UTF-8 text |
| `no-header` | The file has no `+++` block |
| `bad-header` | The header is not valid TOML |
| `unknown-paper` | The header's `paper` has no format file |
| `wrong-format` | The header's `format` is not a version this release reads |
| `bad-format` | A format file cannot be read, lacks a required key, or holds a value of the wrong type or a pattern that does not compile |
| `unknown-rule` | A format names a rule type the checker does not have |
| `unknown-section` | The paper has a `##` title its format does not define. The message names every such title. Without this a misspelt optional section passes and its rules never run (decision 042) |
| `no-repo` | A link names a repo that is not in the workspace. From scratch.2 |
| `bad-programme-file` | `prayog.toml` cannot be read, lacks a required key, or its roles break an independence rule |

Attribute ids are `<PAPER>-<G, M or J><two digits>`. An id is never reused for a different rule.

A finding code is the id of the attribute that failed, so the two words name the same thing: `check` prints the id, a planted case names the id it must trigger, and `checklist` lists ids. A refusal has its own fixed list of codes, in the table above.

### 6.3 The item record

A folder, `items/<id>/record/` in the meta repo, written only by `record`. It says where every paper of the item is, so a paper is found even after a later release changes a path.

| File | Written | Holds |
| --- | --- | --- |
| `item.json` | Once, when the brief is first recorded. No later run changes it | `{"id": "INIT-PEL-002", "size": "full", "release": "4.0.0-scratch.1"}` |
| `<repo>.<paper file>.json`, such as `peela-rides.spec.json` | By the run that wrote or changed that paper | `{"paper": "spec", "format": 1, "repo": "peela-rides", "path": "items/INIT-PEL-002/spec.md", "status": "in-review"}` |

One file per paper, because many runs work on one item at once, in different repos and different PRs. Two runs that edit one shared file collide every time. Two runs that each write their own file never do. A command that wants the whole record reads the folder.

The commit and the approver are not copied here. Git and GitHub hold them, and a copy could only disagree. `record` is run by the skill at the end of its run, and its file travels in the same PR as the paper when both are in the meta repo. For a paper in another repo, `record` writes into the meta repo's checkout in the workspace, and that one file goes in its own PR there.

### 6.4 A run record

One JSON file per run, written by the command at `runs/<yyyy-mm>/<item>.<time>.<skill>.json` in the meta repo. For a run on a standing paper, which has no item, the topic stands in the file name, and the record's `item` is null with `topic` set. The agent never writes it. It is a file per run for the same reason as above: no two runs ever write the same file.

```json
{"at": "2026-12-24T09:30:00Z", "skill": "review-paper", "release": "4.0.0-scratch.1",
 "model": "<model id>", "actor": "<git identity of the checkout>", "environment": null,
 "item": "INIT-PEL-002", "repo": "peela-meta", "paper": "prd", "round": 1,
 "inputs": ["items/INIT-PEL-002/prd.md", "items/INIT-PEL-002/brief.md", "context/"],
 "outcome": "findings", "must_fix": 2, "notes": 1,
 "questions": 0, "answered_from_context": 3, "recommendations_rejected": 0,
 "answers_assumed": 0, "answers_confirmed": 0,
 "seconds": null, "cost": null, "caused_by": null, "role": "reviewer", "override": null}
```

`inputs` is the list `next` named for the step. The command cannot see what an agent opens, so the record states what the step was given, and the planted tests give a run a folder holding nothing else.

The five signals and their fields:

| Signal | Field | Filled by |
| --- | --- | --- |
| Later-found fault | `caused_by`: the paper at fault when work is sent back from a later stage | The skill that sends the work back |
| Rejected recommendation | `recommendations_rejected`: questions of the paper whose answer is not the recommended option | The command, from the paper |
| Rounds | `round` | The command. See below |
| Question the context answered | `answered_from_context`: the number of different context entries the paper cites by id. A writer may not ask what the context settles, so each cited entry is a question that was not put to a person | The command, from the paper |
| What the paper was | `paper_sha`: a checksum of the paper as recorded; on a review's record, of the paper it read. `journey`: the table a format asks for, as given by the writer. `tried`: the writer's rows for new and changed items. A checksum of each limit, behaviour, requirement and rule. The options, weighing, recommendation and reason of each question as they stood when it was answered | The command, and the writer for the table and the rows |
| What was asked of a person | `answers_assumed` and `answers_confirmed`: the paper's totals of each. `confirmed`: for each confirmed answer its question, words and decider, which is what `answer-lost` is checked against. A person took part in a run when `answers_confirmed` is higher than in the paper's previous run, or when the record holds an override | The command, from the paper |
| Findings and questions | `must_fix`, `notes`, `questions` | The command. See below |
| Cost | `seconds` and `cost`, each only where the coding tool reports it | The skill |

**What `round` means.** It counts reviews of one paper, not runs. On a review's run it is the `round` in the review's header. When the run records hold a review of the paper and the review file is gone, `next` stops and says to put it back, because moving one file would otherwise reset the limit. On a writer's run it is the round of the review that run leads to: 1 for the first draft, 2 for the fix after a first send-back. On the run that only sets `status = "approved"` it is the round that passed. So a paper approved after one passing review has the rounds 1, 1, 1 on its three runs, and never 3. Counting every run would make O-2, rounds per paper, read higher than what happened.

**The counts.** `record` counts them from the files and ignores any value a skill sends. On a review's run, `must_fix` is the number of findings in the review with weight must fix and status open, and `asks` the number with weight ask and status open, and `notes` the number with weight note. On a writer's run both are null: a writer has findings to fix, not findings of its own. `questions` is the number of items in the Open questions section of the paper the run wrote, and null on a review's run. In the first chain runs of scratch.1 the writers recorded 0 in some runs and 6 in others for the same waiting draft, having counted the findings of `check`.

**`seconds` and `cost` are never estimated.** Both are null unless the coding tool reports the figure to the skill. A skill does not guess how long it ran. In the first chain runs of scratch.1, 16 of 17 records that could be checked claimed more time than had passed on the clock, and a made-up number is worse than none because `learn` would report cost drift from it.

### 6.5 The programme file

`prayog.toml` in the meta repo holds the tools and the execution settings. Whoever sets the programme up turns the tools part into each coding tool’s own MCP settings. Prayog only reads the file.

The example that ships holds only what its release reads. At scratch.1 that is `programme`, `release`, `[roles]` and `[limits]`. The `[capability]` tables arrive at scratch.2 and the `[lane]` tables, which can override a limit per lane, at scratch.6. The file below is the finished shape.

```toml
programme = "PEL"
release = "4.0.0-scratch.1"

[roles]                        # who may hold each role: GitHub logins, or "agent"
sponsor = ["login-1"]
product = ["login-1", "agent"]
tech-lead = ["login-2", "agent"]
builder = ["agent"]
reviewer = ["agent", "login-2"]
approver = ["login-2", "login-1"]
senior-product = ["login-2", "agent"]   # may settle a brief or a PRD that stopped at its last review

[limits]
review_rounds = 2              # a third round is never offered. The item waits for a person

[capability."find code impact"]
server = "code-graph"
tools = ["search_graph", "trace_path", "index_status", "check_index_coverage"]
write = false
if_missing = "not-known"       # or "stop"

[capability."search programme facts"]
server = "company-graph"
tools = ["search"]
write = false
if_missing = "not-known"       # the skill reads the files in context/ either way

[capability."open PR"]
server = "github"
tools = ["create_pull_request"]
write = true
roles = ["product", "tech-lead", "builder"]
if_missing = "stop"

[lane.requirements]
starts = "person"              # person | runner
answers = "person"             # person | agent
approves = "person"            # person | agent
max_rounds = 2
```

### 6.6 A skill

```markdown
---
name: review-paper
description: Review one paper against the checklist in its format. Never use it on a paper you wrote.
---

# Review a paper
...
End the run with one line: `outcome:` and one of pass, findings, needs-input, failed.
```

The folder name equals `name`. The skill's text tells its user how to end, and holds no fixed outcome of its own. The last line of every run is `outcome:` followed by `pass`, `findings`, `needs-input` or `failed`.

### 6.7 A planted-fault case

```toml
id = "prd-missing-party"
attribute = "PRD-J03"          # "none" for a clean case
target = "prd.md"
fault = "Staff move a member's booking, and the member is not named as affected."
quote_has = "Staff."

[[edit]]
old = "- **Affects:** Staff; the member whose booking changes, who is told by email."
new = "- **Affects:** Staff."
```

A fault counts as caught when a finding names the case’s attribute and its quote contains `quote_has`.

### 6.8 The service catalogue

`services.toml` in the meta repo lists the programme's repos. People write it. map-impact reads it to know which repos exist, and `board` reads it to know where tickets go. It arrives at scratch.2. On day one it may list only the meta and the solution design repo. An entry is never removed: a repo that leaves is marked retired, because approved papers still name it.

```toml
[[repo]]
name = "peela-rides"
role = "service"               # meta | solution-design | service
status = "active"              # proposed | active | retired
owner = "<GitHub team or login>"
provides = "Ride requests and driver allocation."
```

### 6.9 What is not a paper

| Thing | What it is | Where |
| --- | --- | --- |
| Intake | Raw input from the sponsor, in any wording. It has no format and is never checked. shape-item turns it into a brief | `intake.md` in the item's folder, so the brief can be traced to it |
| Output of unblock-item | No paper. The reason the item is stuck and who must act go into the run record through `record`, and onto the item's ticket from scratch.3 | `runs/` |
| Output of challenge-paper | A paper of kind `challenge`, shaped like a review, with its own format. It is advice: nobody approves it and it blocks nothing by itself. The writer answers each of its points in the paper, and review-paper checks that each was answered | `items/{id}/{of}-challenge.md` |
| Review of a review | Does not exist. Every paper that gets approved has one review paper. A review and a challenge are not reviewed | |
| Close | A paper of kind `close`, written by close-item | `items/{id}/close.md` |
| The company graph's load script and the code graph's indexing | The programme's own. Prayog gives them no shape and never runs them | Outside this repo |

### 6.10 The mount record

`.prayog/mount.json`, written by `mount`. It holds no time, so mounting the same release twice changes nothing.

```json
{
  "release": "4.0.0-scratch.1",
  "role": "meta",
  "skills_dir": ".claude/skills",
  "files": [
    {"path": ".prayog/prayog/cli.py", "sha256": "<checksum>"},
    {"path": ".claude/skills/review-paper/SKILL.md", "sha256": "<checksum>"}
  ]
}
```

### 6.11 The wave record

`items/<id>/wave-<n>.json` in the solution design repo. `wave` prints its content, verify-wave commits it in a PR, and the approver approves that PR once for the whole wave. It arrives at scratch.4.

```json
{
  "item": "INIT-PEL-002",
  "wave": 1,
  "journey": "A rider is allocated a driver without a dispatcher.",
  "prs": [
    {"repo": "peela-rides", "pr": 12, "commit": "<commit>", "tasks": ["T-01", "T-02"]},
    {"repo": "peela-drivers", "pr": 7, "commit": "<commit>", "tasks": ["T-01"]}
  ]
}
```

A PR of the wave merges only while its head commit equals the one recorded here.

### 6.12 The workspace

Papers of one item live in several repos, and a command never calls the network. So a command that needs another repo reads it from disk: the programme's repos checked out side by side in one folder, each under the name `services.toml` gives it.

```
peela/
  peela-meta/
  peela-solution-design/
  peela-rides/
```

A command finds the folder as the parent of the repo it runs in, or from the environment variable `PRAYOG_WORKSPACE`. If a repo it must read is not there, it refuses. In the GitHub check, the workflow checks out the repos it needs side by side first. Phase 1 needs only the meta repo, so the workspace first matters at scratch.2.

### 6.13 A ticket's identity

`board` puts one marker line at the end of every ticket body it computes, as an HTML comment so that people do not see it:

```
<!-- prayog: item=INIT-PEL-002 paper=spec repo=peela-rides task=T-01 -->
```

A ticket on GitHub is matched to a computed ticket by this marker and by nothing else. So a title edited by hand is a difference in the title, a computed ticket with no match is missing, and a ticket carrying a marker that matches nothing computed is extra. Tickets with no marker are not Prayog's and are ignored. It arrives at scratch.3.

`board` always computes the full set from the approved papers. It keeps no memory of what was created before, so on its first run for an item that already has approved papers, every ticket of those papers is listed as missing and gets created.

## 7. Commands

### Why a command exists at all

A command exists only for a question whose answer must be identical whoever asks, on every run. “Where does the PRD live” and “what should this ticket say” are such questions. When rc.9.2 left them to skill text, 44 paper paths ended up typed in many skills and four validators disagreed. Everything that needs judgement stays in a skill.

### Rules that keep commands focused

| Rule | Why |
| --- | --- |
| One command answers one question | Two commands that answer the same question drift apart, and then nobody knows which is right |
| Only `mount` and `record` write files. Every other command reads and prints | A command that both decides and writes cannot be re-run safely, and its writes hide inside another action |
| No command calls the network | The same command then works on a laptop, in a cloud agent and in a GitHub check. Where GitHub’s state is needed, the caller fetches it and passes it in as a file |
| No command knows who called it or who set the programme up | A person, an agent, launchpad or a script get the same answer. This keeps Prayog at arm’s length from any installer |
| A new command is admitted only if no existing command answers its question | A test lists the commands and the file each may write, and fails on a command that is not in this section |

### The eight commands

| Command | The one question | Reads | Writes | Never does |
| --- | --- | --- | --- | --- |
| `mount` | Is the harness in this repo, at which release, and intact? | A harness release, the target repo | Harness files in the repo, `.prayog/mount.json` | Commit, push, touch a paper, the context or `prayog.toml` once it exists |
| `next` | Given an item id, or the path of a standing paper: what is the next step for it here: which skill, which inputs, where does the output go, which capabilities does it need? | Paper headers in this checkout and the findings of its reviews, the item record, the run records for rounds and overrides, formats, `prayog.toml` | Nothing | Start the step, or judge a paper |
| `check` | Is this paper well formed under its format? | One paper and the papers its header names | Nothing | Judge meaning, or fix the paper |
| `checklist` | What must a reviewer judge for this kind of paper? With `--all`, what must the paper have altogether, for its writer | One format | Nothing | Check a paper |
| `record` | What just happened? | The paper it is told about, and one JSON object on standard input with what only the skill knows | One file in `runs/`, and for a paper that has a status, its file of the item record | Decide a status. It copies the one in the paper's header |
| `board` | What should the tickets and PRs for this item say, and what blocks what? | Approved papers, and a file of GitHub’s current state when comparing | Nothing | Create or edit a ticket. The caller sends the content through the GitHub capability |
| `wave` | Which PRs and commits make up this wave? | Approved specs, and a file of the PRs’ state | Nothing | Approve or merge |
| `learn` | What did this item teach us, by the five signals? | Run records of one item | Nothing | Change a skill or a format |

Every command exits 0 for pass, 1 for findings and 2 for refused, and takes `--json`. The only other options are the ones this document names: `checklist --all`, `record --override`, and for `mount` the options of section 8.

From scratch.1 every skill starts by asking `next` and ends by calling `record`.

Until scratch.2 no step needs a capability, and `prayog.toml` has no place to declare one. `next` then prints an empty list for capabilities and refuses nothing on their account. From scratch.2 it refuses a step whose capability is not declared (TL-02).

Until scratch.3 no capability reaches GitHub. In the product and solution lanes the PR that carries a paper, and the one-file PR that carries the item record to the meta repo, are opened by the person or by the coding tool with its own means. From scratch.3 a skill opens them through the “open PR” capability.

`prayog record <paper> --override "<reason>"` is the way out when a limit has stopped an item. It reads nothing from standard input. A person runs it, or the holder of a senior role as section 7 says. It writes a run record whose `override` holds the reason, with the person as `actor`, and decides nothing itself: `next` reads it and offers the stopped step once more. Every override is counted by `learn`, because an override is a sign that a skill, a format or a limit is wrong.

The command does not know who runs it, nor whether a person is there. `record` fills `actor` from the name git is set up with in that checkout, and takes no word for it beyond that. So `actor` is the identity of the checkout and not proof that a person acted: an agent working alone in a person's checkout carries that person's name. What a person really did is read from what only a person does: answers confirmed, overrides, and approving reviews. A record must not state what the command cannot know, which is why `environment` stays null until a runner sets it. So "only a person overrides" is not enforced by the command: an override is a file in a PR, where its author is visible, and from scratch.3 the GitHub check fails a PR whose override was not authored by a person the roles table lists.

Outcome O-8 is computed from the records alone: questions put to a person and overrides from the run records, and approvals as the number of papers that reached `approved`, since each needed one.

**What `next` prints.** With `--json`, one object, and the same facts as text without it:

```json
{"skill": "write-requirements", "role": "product", "paper": "prd",
 "inputs": ["items/INIT-PEL-002/brief.md", "context/"],
 "output": "items/INIT-PEL-002/prd.md",
 "capabilities": [], "waiting_for_answers": false, "unconfirmed": [], "stopped": null}
```

`waiting_for_answers` is true when a paper of the item holds a question with no answer, whatever the paper's status, and then `next` offers that paper's writer and never a later paper. `unconfirmed` lists what waits for a person, one entry for each paper and owner's role: `{"paper": "brief", "role": "sponsor", "assumed": ["OPQ-01"], "heavy": ["OPQ-02"], "was_confirmed": []}`, where `heavy` holds the assumed answers of the four kinds only a person answers, and `was_confirmed` those that had been confirmed and were reopened. The text output prints, for each, the question's title and the answer that was assumed, so that a person can read what waits for them without opening the paper. Assumed answers do not hold back the next step, so the text output prints the step first and the unconfirmed answers below it. For a writer's step the text also prints one line saying how to start it so that it stops after stating its understanding. That is words to the skill, not an option of the command. When no step is left but confirming, `next` offers no step, so that agents stop, and says the item waits for the person. It names the skill and the paper to open with the person there, which is the writer of the earliest paper that holds an assumed answer: `"confirm": {"skill": "shape-item", "paper": "brief"}`. A paper whose status is `approved` while it holds an open question or an assumed answer stops the item: `"stopped": "unconfirmed"`. A paper whose last run record reports a lost answer stops it too, with `"stopped": "answer-lost"`, and the writer is the step offered.

`skill` is null when there is nothing to do. `stopped` names the limit that stopped the item, such as `review_rounds`. The inputs are computed from the format keys alone. For a writer: the `after` papers, and the context folder. When the writer's own paper already exists, the inputs also hold that paper and its review, so a send-back is fixed from the findings and not rewritten from nothing. The writer sets `Status` to `fixed` on each finding it dealt with, and the reviewer's next round confirms it or sets it back to `open`. For a paper written about another, such as a review: that paper and everything its writer was given, which is its `after` papers, or its `starts_from` file for a first paper, and the context folder. A reviewer who cannot see what a paper was written from cannot see what it dropped: on peela the reviewer of a brief was not given the intake, and an ask the sponsor made was lost with nobody able to notice. The checklist is not an input file: the skill asks `checklist` for it. An argument that contains `/` names a standing paper by its path, and anything else is an item id. Whether the file exists does not decide it.

**Rounds.** The round of a review is the `round` in its header, and each round overwrites the one review file. `next` does not trust the verdict alone. When the round limit is reached it offers nothing until a run record with an override exists, and then offers one more round. One more round means the writer's fix and then the review of it. An override counts for the one paper it names and for no other paper of the item.

**Who starts a review.** A writer hands its paper over and stops, whatever it is asked: another session starts the review. The review skill, started by the session that wrote the paper or by a helper of it, says so, ends as failed, writes no review and records nothing. The command sees files and not sessions, so no script can prove who started what, and it holds no field that pretends to. The guards that hold are outside it: whoever orchestrates starts each step, and the paper's PR is approved by someone who did not write it. In three sessions of the walks a writer started its own reviewer, and the run record called it a fresh session.

**Settling a paper that stopped.** When a paper stops at its last allowed review with must-fix findings open, a senior role looks and settles it, as a senior product manager would. The role is `senior-` and the role of the paper's writer, so `senior-product` for a brief and a PRD, and it is granted in `[roles]` of the programme file like any role: a person, an agent, or both may hold it. The grant is there and nowhere else, because the command can check it. A persona may say how to use the authority, and never gives it. A programme that names no such role keeps EX-04 as it was: a person overrides.

`next` offers the skill `settle-paper` to that role, in a session of its own, never the writer's or the reviewer's. For each open must-fix finding the holder writes two fields on the finding in the review. `Settled` is one of `fix: <what must change>`, `stands: <a reason another person could check>` or `not-known: <the role that finds out>, <the id of the question>`. The id may be new, and the writer then creates the question. A finding settled so may be `fixed` only when that question exists and is `not-known` with that role in `Finds out`, or confirmed by that role. `Settled by` is the role, `by a person` or `by an agent`, and the date. The holder never decides a target, a limit, money or who sees whose data. It may order a fix that brings the paper back to what the owner has already said. Where the owner has said nothing, it marks the point not known and names the owner: the next paper may start, approval stays held, and a later review does not fail the paper for that point.

Then the holder runs `record --override "<reason>"`. It refuses while an open must-fix finding has no `Settled`, refuses an identity that may not hold the role, and refuses an agent's second use for one paper: after that only a person can. `next` then offers the writer's fix and one review by a separate session, which checks the fixes and reads the reasons of what was let stand. If that review does not pass, the paper stops and waits for a person. A settlement holds only with its record: `next` treats `stands` and `not-known` as closed only when an override on record holds the same words for that finding, so two typed lines in a review settle nothing. The run record of a settlement names the skill `settle-paper` and the senior role, so that O-8 counts each use and frequent use shows as a fault of the skills. Everything that was let stand is listed by `next` for the approver before approval, read from the override's run record, because the next review overwrites the review file.

**A settlement ends the matter.** Every order of a settlement counts, whatever the weight of the finding it is given on: an order to mend a note or an ask is kept by `record --override`, shown to the writer by `next`, covers the writer's change, and is checked by the closing check, exactly as an order on a must-fix finding is. After a settlement on record no full review follows. `next` names one closing check by the reviewer, in a session of its own, whose inputs are the paper, the review and the run record of the settlement. The check confirms each order as carried out or not, reads the changed text against the confirmed answers, the targets, the limits, the money rules and privacy, and reads the reason of each point let stand. Every fault it finds is one of three. Where the recorded answers settle it, it is a must-fix finding with `Replace` and `With`, and the paper passes when the command has proven the words (section 6). Where only an owner can settle it, it is an `ask`, which becomes a question with that owner and does not hold the next paper. It holds approval only when it is about a target, a limit, money, personal data or a confirmed answer, and a fault on one of these is such an ask wherever it stands, in unchanged text too. Every other ask goes on the approver's list ("A passed paper comes to rest", below). Everything else, unchanged text and a missing case included, is a note, listed for the approver and carried to the next paper as a `later` item. `check` reports a review after a settlement that holds a new must-fix finding without the pair, or a reopened finding that no order covers. There is one way back: an order that was not carried out goes to the writer, for that order alone, and the same check follows. When the same order is still not carried out after that, `next` stops and names a person in the senior role. Once the closing check has passed, `next` starts the next paper and lists for the approver what was let stand, what holds approval and what was carried on. A finding the senior role lets stand is closed, whatever its weight: an ask let stand no longer holds the paper or its approval, and `next` lists it for the approver beside the notes let stand. This does not hold for an ask on a target, a limit, money, personal data or a confirmed answer: there the senior role may only write `not-known` with the owner, `check` reports `stands`, and the question keeps holding approval. After a settlement the writer changes what the orders name and nothing else. Whatever anyone adds in that round is written as a `later` item, or as a question to its owner when it is about a target, a limit, money or personal data. The row in `tried` for each changed item names the order it carries out, and `record` refuses a changed item that no order covers. The same holds for the writer's turn after any passing review: each changed item names the finding it closes, and `record` refuses one that no finding covers. Nothing is dropped by this and approval still waits for the owners. What changes is that one new fault no longer costs the whole paper: in every run that used the senior role a full review followed the settlement, sent the paper back on something new, and the next paper never started (decision 068). The override is still printed by `next` and counted, and an agent still settles a paper once: if a paper stops again at a later review of a later version, a person in the senior role settles it. `next` prints the override command only when `record` would accept it, and otherwise says what is missing. A programme therefore names a person beside an agent in a senior role, and the check of the roles table reports one that does not (EX-05).

What the command cannot do is said plainly: it sees files and not sessions, and it cannot judge whether a finding is about a target. The review after the settlement is the check on both.

**A pass belongs to the text that was read.** A pass, and an approval after it, belong to a checksum: that of the paper's text as the last check read it, taken without the header's status so that approving changes nothing, together with the checksum of every earlier paper of the lane that the check read. While any of these differs, `next` offers neither the next paper nor the approval, and an approved paper counts as not approved until it is approved again: `record` refuses a changed paper whose header still says `approved`, for every kind of change, the proven ones too, and says that the status goes back to `in-review` first, so that the second approval can be seen. This closes the hole that decision 066 left when it only listed such a paper: two passed papers were changed in a target, limits, rules and answers, `next` said there was nothing to do, and fresh reviewers found two must-fix faults in each, all in the changed text (decision 069).

What `next` offers instead is the writer's record run and then the closing check of "A settlement ends the matter", unchanged: the changed text only, the same three kinds of fault, one return. Every changed, new or removed item needs its row under `tried` and something that covers it: a finding or note it closes, an order, a question whose owner answered, or the word of a role, written as a `said:` line. On a target, a limit, money or personal data only the owner's word covers. `record` refuses what nothing covers, and the writer then takes the change back or brings the cover. Text outside any item needs no row and is read by the check as changed text. The check does not count as a review round.

No check is needed where the command can prove the change itself: a reviewer's exact repair; a note's rule copied word for word; and an assumed answer that its owner confirmed in the same words, where only the status and `Decided by` changed; and a new question that holds the words of an ask's `Rule` word for word, with its owner and kind, and the status open or `not-known`. The last of these keeps the check that raised the ask the last one: without it, writing the ask down as a question would change the text and call for a check, which could find the next ask, and in one walk one ask bred five that way. Only the owner's answer, in other words, asks for a look again. The pass then moves to the proven text. An owner's answer in other words is a change like any other, covered by its question.

What the check finds goes on as after a settlement: exact words, a question to an owner, or a note carried as a `later` item. The last paper of a lane has no next paper for its notes, so `next` lists them for the approver. So after a pass with notes there is one writer's run, one check, and an end. If the one return still leaves an order open, the senior role settles, an agent where no agent has settled this paper before, otherwise a person.

Where two papers are concerned the earlier paper comes first, whoever changed it and whatever state the later one is in. A review of the later paper that was running is recorded with the checksums it read, and its verdict holds for those only. A check of one paper never passes another: that a review of the requirements paper read the changed brief gives the brief nothing, and the brief gets its own check. Once the earlier paper has its pass again, a later paper that was read against the old text gets one closing check, whose changed text is the earlier paper's changed items together with its own changes, whether or not its own text changed. A paper that changes while its own review is running is in the same state: the verdict belongs to the text that was read.

**A passed paper comes to rest (decision 071).** After a pass three things change a paper, and nothing else does. A must-fix fault, which comes with exact words that the command proves, or else goes to settling. A decision on a target, a limit, money or personal data that only its owner can give. And an owner's answer that differs from what the paper assumed, on a question that already stood in the paper that passed. An answer to a question that a later check newly raised for the writing role itself does not count, because that role would answer at once, the text would change, and the next check would be due. A rule a note suggests, taken word for word, stays as it is: the command proves it and no check follows.

Everything else that a check sees after a pass goes on one list: every note, and every ask that is not about a target, a limit, money, personal data or a confirmed answer, a newly raised question for another owner included. The list is read from the run records, because a later review overwrites the review file. `next` prints it for the approver, who signs it by approving, and hands it to the next role. From the solution lane on, a point of the list that still matters comes back as a change request.

A settlement of a later check ends the matter in the same way as the first settlement does, and `next` asks for no person once it is on record. Who may settle is unchanged: an agent where no agent has settled this paper before, otherwise a person.

In one walk a passed paper did not come to rest: successive checks found 28, 13, 9 and 7 new points, and six of the last seven were about words the mend before had just put in. No count ended it and the senior role was never called, because none was a must fix.

**What a finding and a tried row may hold after the repair.** `check` tests the place of `Replace`, the protected words and the numbers only while the finding is open, so that a repair carried out as ordered does not make the review file fail; that both fields come together holds for every finding. An `ask` is closed when the question it names is `not-known`, `agreed-open` or confirmed by that question's owner, and stays open when another role agreed. Under `tried`, `against` holds each id with the words it was held against, and `record` refuses words that do not stand in that item; a changed Measure of an expectation needs a row too.

**What `next` and `record` also say.** That an agent may settle a paper once, naming a person only for the second time. That the next paper may start although the last is not approved, in one line. A `later` item that the next paper settles is no longer listed as waiting. When `questions` or `notes` is missing or empty, the message names the key and gives an example.

**The order of what `next` prints.** First the answers still missing, by owner, under "ask first". Then the step. Then what holds approval, by id with the reason, from the first version on. Then the approving role. An open finding is printed with its weight and the first words of its `Why`. Every `agreed-open` question is listed with its owner, `Meanwhile` and `Look again`, under the words "open, the owner agreed to go on". The `later` items are listed for the writer of the requirements paper. The line about a role held only by an agent is printed only when that role is next, and says what follows from it. The line with the run record says that it holds the writer's journey table. In one walk `next` named the review while an answer on personal data was only assumed, and nobody could find out who approves.

**What `next` tells and stops nothing for.** Three lists are information only. Each role named in an `Owner` or a `Finds out` that the programme file does not have, once, so that a question for a role nobody holds is not silently somebody else's. A paper that changed after its last recorded run is no longer among them: it stops the lane, as the paragraph below says. A question whose options changed after its owner answered `not-known`, for that owner. And, for the approver, the notes that the senior role let stand, beside the must-fix findings. A fix works in the notes that serve the expectations and touch nothing another role owns, and leaves the rest open.

**After a passing review.** `next` offers the paper's writer once more. The writer adds the rule each note suggests, as section 6 says under "What counts as a gap", sets those notes to `accepted` and runs `check`. If the paper holds no assumed answer it sets `status = "approved"` in the header. If it holds one, the status stays `in-review` until the owner has confirmed (6.1), and the lane goes on to the next paper meanwhile. It changes nothing else. The writer is offered once after a pass: it has had its turn when a writer's run is recorded after that review, and `next` then moves on, whatever notes stay open. Nothing new is needed for this: the paper is still not approved, so by its format keys its own step is still the next one (FL-09), and the writer is the one who sets the status (6.1). A context file is different because its format's skill is `none`: after a pass `next` offers nothing, and the person who proposed the change sets the status. Whoever later changes an approved context file deletes its old review in the same PR, so the file is never beside a review of an earlier text.

**What `record` is given.** `prayog record <paper>` reads one JSON object on standard input with the fields only the skill can know: `skill`, `model`, `outcome`, `seconds`, `cost`, `caused_by`. The counts `must_fix`, `notes` and `questions` are not among them: a script can count them, so the command does (constitution rule 5). A skill of scratch.1 still sends the three, and `record` ignores the values it is given. Standard input is not an option, so the list of options stays as it is. `record` itself fills `at`, `release`, `actor` from git, `role` and `inputs` from the formats, `item`, `repo`, `paper`, `round`, `recommendations_rejected`, `answered_from_context`, `answers_assumed` and `answers_confirmed` from the paper, and `environment`, which is null until scratch.6, when the runner states it. `record` ignores a value of `answered_from_context` that a skill still sends. A skill never writes a record file. For a paper written about another, `record` follows `of` to that paper and takes the item or the topic from it. For a review, a challenge or a standing paper it writes only the run record: the item record lists the papers of an item that have a status. `record` decides this from the format and never from the paper in front of it: it writes an item-record file only when the paper's format defines `status` and the paper belongs to an item. A status that an agent added to a review therefore creates no item-record file.

**What `check` and `checklist` print with `--json`.** `check`: `{"findings": [{"code", "kind", "where", "detail", "statement"}]}`, or on a refusal `{"refused": {"code", "message"}}`. `checklist`: `{"attributes": [{"code", "kind", "must_fix", "statement"}]}`.

### What was folded, and why

| Earlier idea | Now | Why |
| --- | --- | --- |
| `path`, `item show` | Part of `next` | Nobody needs a path except to do the next step. A separate command would give a second route to the same fact |
| `tools check` | `next` lists the capabilities the step needs and whether `prayog.toml` declares them | Whether a server answers can only be known by calling it, and a command never calls the network. The skill’s first call finds that out |
| `context check` | `check` | A context file is one more kind of paper with a format, from scratch.1 |
| `plan`, `ticket`, `pr`, `board check` | `board` | They are one answer seen four ways: what GitHub should hold for this item |
| `wave record`, `wave check` | `wave` | Same pattern as `board`: what should be, and with the current state passed in, what differs |
| `item record`, `run start`, `run end` | `record` | One writer for the two files that tools write |
| `upgrade` | `mount` with a newer release | Putting a release into a repo is one action, the first time or the tenth. Draft papers move to the new format when their writer next runs, which was already agreed |
| `codes` | A test helper, not a command | Only the harness’s own tests need it |

### Who uses which

| Command | A person | An agent in a skill | The GitHub check | An installer |
| --- | --- | --- | --- | --- |
| `mount` |  |  | on every PR, to confirm the harness is intact | at set-up and at each release |
| `next` | sometimes | at the start of every skill |  |  |
| `check` |  | before handing over | on every PR |  |
| `checklist` |  | the writer with `--all`, before writing. The reviewer without it, before judging |  |  |
| `record` |  | at the end of every skill | when a paper’s PR merges |  |
| `board` |  | when seeding tickets | after every merge |  |
| `wave` |  | once per wave | before a wave merges |  |
| `learn` | at close | in close-item |  |  |

A person steering a coding tool normally types none of them. The check that runs in GitHub Actions is the one place allowed to read GitHub directly, with the workflow’s own token, and it passes what it read to the same commands.

## 8. Mounting the harness

Mounting puts one release of the harness into one repo. Any installer can do it: launchpad, a script or a person. Prayog does not know which.

### Why plain files and not a submodule

Peela today mounts rc.9.2 as a git submodule plus three hand-kept copies of the skills in every repo. A clone without submodules has no harness, which is the normal case for a cloud agent, and three copies can drift with nothing to notice. So a mount is ordinary files committed in the repo, placed by one command and checked by the same command.

### The process

| Step | Who | Action | Why |
| --- | --- | --- | --- |
| 1 | Installer | Gets a release: a checkout of prayog-skills at tag `v4.0.0-scratch.N` | The tag is the only version there is. Nothing is installed on the machine |
| 2 | Installer | Runs `bin/prayog mount <repo> --role meta\|solution-design\|service --dry-run` from that checkout. `--skills-dir <folder>` says where the skills go, and defaults to `.claude/skills` | The dry run prints every file it would add, change or remove, as JSON on request, so an installer can show it before acting |
| 3 | Installer | Runs the same without `--dry-run` | The command copies the files that `release.json` lists and writes `.prayog/mount.json` |
| 4 | Installer | Commits and opens a PR by its own rules | The command never commits, so the installer’s process and approvals stay its own |
| 5 | The GitHub check | Runs `prayog mount --check` on every PR | Fails if a mounted file was edited by hand |
| 6 | Installer | For a new release, repeats steps 1 to 4 in every repo of the programme | The dry run also lists format versions that changed and draft papers in this repo still on the old format. Approved papers are never touched |
| 7 | Installer | `mount --remove` takes the harness out | Papers, context and records stay |

### What mount writes, by role

```
<repo>/
  .prayog/
    mount.json            # release, role, skills folder, files placed with checksums
    bin/prayog
    prayog/               # the command
    formats/
  .claude/skills/         # the one copy of the skills, or the folder given with --skills-dir
  .github/workflows/prayog-check.yml
  items/                  # created empty if absent

  # meta repo only
  prayog.toml             # written from the example only if absent
  services.toml           # from scratch.2, written from the example only if absent. Never a paper: its shape is section 6.8, and the command that reads it refuses a bad one
  context/                # created empty if absent
  runs/                   # created empty if absent
```

**How a skill reaches the command.** Every skill calls the command by its mounted path from the root of the repo, `.prayog/bin/prayog next`, never by the plain name `prayog`. `mount` places it at that path in every repo and for every role, so the line is true wherever a skill runs: a person's shell, a coding tool's shell, a cloud agent and GitHub Actions. Nothing is put on `PATH`, nothing is installed on the machine, and `mount` writes no line into a file the programme owns. The plain name is unsafe, not only missing: in the agent tests of scratch.1 the agents found an older `prayog` and reported that `check` passed on reviews the mounted command rejects. This document and the other documents still write `prayog next` for short when they describe a command. A skill, a workflow and the mounting guide write the full path (decision 046).

There is one copy of the skills, not one per tool. Claude Code reads `.claude/skills/`, and Cursor’s documentation says it reads that folder too, beside its own. A programme on another tool passes `--skills-dir`.

The check workflow grows with the releases. At scratch.1 `prayog-check.yml` runs `prayog mount --check` and `prayog check` on every paper a PR changes, except a paper whose status is `draft`. A review or a challenge has no status and is always checked. It fails a PR that would bring a paper to the default branch with a status other than `approved`, which by the same reading never fails a review. That is all that exists then. The board and wave parts are added at scratch.3 and scratch.4. `mount` always places the workflow of the release it mounts.

The checksums in `mount.json` are ordinary file integrity, so a hand edit is noticed. They have nothing to do with approval, which stays a GitHub review.

`mount` never writes `prayog.toml` or `services.toml` once they exist, and `--remove` leaves both. When a newer release reads a key the programme's `prayog.toml` lacks, the dry run lists the key with its default, the command uses the default until a person adds it, and the mount PR says so.

### What mount cannot set up

These live outside the repo’s files, so an installer or a person sets them up, and Prayog only lists them in `docs/programme-needs.md`. That document also says what a programme's context should hold for the skills to work well, as advice and not as a check: how the main work is done and in what order, the service levels the business already holds itself to, who decides what, who settles the details of a target once it is set and who may pass a decision on, what comes first when goals clash, and what its users do and say today. The list of what lives outside: the project board, branch rules with the required check and automatic merge, each coding tool’s MCP settings made from `prayog.toml`, and credentials. From scratch.3, when the GitHub check first reads GitHub, it reports a missing project board and a missing branch rule. MCP settings and credentials sit on people's machines and no check can see them: what the agent could not reach shows in the paper as not known. The check also confirms the release: at scratch.1 that the meta repo's mount record names the release in its `prayog.toml`, and from scratch.3, when the check has the workspace, the same for every repo of the programme.

### The published interface

An installer depends on three things only, and each is versioned with the release.

| File or command | Holds |
| --- | --- |
| `release.json` | The files that ship, each format’s version, and every change since the last release marked no action, automatic, or needs a person |
| `bin/prayog mount`, with `--role`, `--skills-dir`, `--dry-run`, `--check`, `--remove` and `--json` | The whole of mounting |
| `docs/programme-needs.md` | What a programme must have that files cannot provide |

## 9. Project structure

### This repo

```
prayog-skills/              # branch feature/v4-scratch, started empty
  README.md   VERSION   CHANGELOG.md
  LICENSE                   # MIT, as the repo already had
  CLAUDE.md   AGENTS.md   .cursor/rules/constitution.mdc   # lead to docs/constitution.md
  .github/workflows/test.yml  # this repo's own tests. Build only, never ships
  release.json              # ships: the interface for installers
  bin/prayog                # ships
  prayog/                   # ships: the command
    paper.py                #   reads a paper
    formats.py              #   reads a format
    checker.py              #   the module of `check`: the general checker and its rule types
    checklist.py            #   the module of `checklist`
    cli.py                  #   arguments and exit codes only
    __init__.py  __main__.py  #   make `python3 -m prayog` work; no logic
    mount.py  next.py  record.py  board.py  wave.py  learn.py
    programme.py            #   reads `prayog.toml`; shared, not a command
    steps.py                #   works out steps from the format keys; shared by `next` and `record`, not a command
  formats/<paper>.toml      # ships: one file per kind of paper
  skills/<name>/SKILL.md    # ships: one folder per skill, flat
  workflows/                # ships: prayog-check.yml, and prayog-run.yml as an example runner
  examples/                 # ships: prayog.toml and services.toml, the commented examples mount writes into a meta repo
  evals/<paper>/base/       # a clean made-up item
  evals/<paper>/cases/      # one planted fault per file
  evals/held/               # cases kept out of tuning
  evals/plant.py  run.py  score.py  score_shape.py   # helpers for the agent tests, the chain runner among them; none ships
  tests/                    # test files, with __init__.py and codes.py, a helper that lists every finding code
  docs/                     # constitution, architecture, engineering PRD, build plan, phases/, decisions/
```

rc.9.2 is not in this branch. It stays readable at its tag, which is never moved.

| Rule | Why |
| --- | --- |
| One module per command, and `cli.py` holds no logic. `paper.py` and `formats.py` are readers that every command shares | A reader finds everything about a command in one file, and two commands cannot quietly share half a rule |
| What ships is exactly what `release.json` lists, and a test fails on any difference | An installer never guesses, and a test file can never reach a programme |
| `evals`, `tests` and `docs` never ship | rc.9.2 ships 914 files where about 189 are needed |
| Skills are flat under `skills/` | The Agent Skills standard and coding tools expect one folder per skill |

### A mounted programme

```
peela-meta/               items/<id>/intake.md  brief.md  brief-review.md  prd.md  prd-review.md
                                     close.md  close-review.md  record/
                          context/   runs/   prayog.toml   services.toml   .prayog/
peela-solution-design/    items/<id>/impact.md  impact-review.md
                                     design.md  design-challenge.md  design-review.md
                                     contract-<name>.md  contract-<name>-review.md
                                     release.md  release-review.md  wave-<n>.json   .prayog/
peela-rides/ (a service)  items/<id>/spec.md  spec-review.md   src/ ...   .prayog/
```

Every paper that gets approved has its review beside it, named from the paper's own file name. A challenge is written only where it is asked for, and the design is the example here.

One folder per item in every repo, so everything about an initiative in a repo is in one place, and removing an old item is removing one folder.

## 10. Documentation

Each fact has one home. A document that repeats a format or a command is generated from it, and a test fails when the generated copy is stale.

| Document | Reader | Holds | Kept by |
| --- | --- | --- | --- |
| `README.md` | Anyone | What Prayog is, and a ten minute try on the made-up item in `evals` | Hand |
| `docs/engineering-prd.md` | Builders of Prayog | This document. A changed requirement is a PR | Hand |
| `docs/architecture.md` | Anyone changing the design, and every builder before a phase | The layers, who writes each file, what an agent can never do, how a lane is added, how people and agents share the work | Hand |
| `docs/flow.md` | People and agents who deliver | The flow from brief to close, each paper, who approves | Hand |
| `docs/mounting.md` | Installers | Section 8 with worked examples. The examples are run by the tests | Hand, tested |
| `docs/programme-needs.md` | Installers | Board, branch rules, tool settings, credentials | Hand |
| `docs/commands.md` | Skill authors, installers | Each command’s question, inputs, output and exit codes | Generated from the command |
| `docs/formats.md` | Writers and reviewers | Each paper’s sections and attributes | Generated from `formats/` |
| `docs/extending.md` | Contributors | How to add an attribute, a format, a skill and its planted cases | Hand |
| `docs/decisions/NNN-title.md` | Anyone asking why | One decision per file: the choice, the options tested, the evidence | Hand. Never edited once agreed, only superseded |
| `CHANGELOG.md` and `release.json` | Adopting programmes | What changed, and what each change asks of them | Hand, checked against the diff |
| `skills/<name>/SKILL.md` | The agent | The skill itself. There is no second description of a skill anywhere | Hand |

## 11. Release plan

All work is on the branch `feature/v4-scratch`, cut from the rc.9.2 tag with a first commit that removes every file. A builder reads whatever is in a repo, so an empty start keeps old patterns out, and the tag keeps the old line readable. Releases are tags on that branch, marked as pre-releases. A programme pins a tag, never the branch.

Each release is one lane of delivery that can be walked on peela, and a tag `v4.0.0-scratch.N` on the prayog-skills repo. Phase 0 of the build plan lays the foundation and has no tag. The last two releases add no lane: they run the lanes with agents, and on a new release. A release is tagged only when its proof is met. If a proof fails, the design changes before the next release starts.

| Release | Lane walked on peela | Delivers | Proof needed before the tag |
| --- | --- | --- | --- |
| scratch.1 | Product: intake to an approved brief and PRD | Formats for brief, PRD, review and context file. The general checker. `check`, `checklist`, `next`, `record`, `mount`. shape-item, write-requirements, review-paper. Planted faults with held-back cases. `release.json`, the first check workflow, the documentation set | review-paper and shape-item each catch at least 9 in 10 planted judgement faults across 5 runs, clean cases 5 of 5. On peela, mounted by hand from `docs/mounting.md`, the INIT-PEL-002 intake becomes an approved brief and PRD in at most 2 rounds per paper, with fewer than 14 questions to the owner and none that the context answers. The item and run records are complete with no file edited by hand |
| scratch.2 | Solution: PRD to approved impact, design and contracts | map-impact, write-design, write-contract, challenge-paper. Their formats. `services.toml`. Capabilities in `prayog.toml`. The workspace of repos side by side | The solution for INIT-PEL-002 is approved in the solution design repo. With the code graph switched off, map-impact answers "not known" and does not guess. The lane works with no service repo in the catalogue |
| scratch.3 | Spec and plan: specs per repo, the plan, the board | write-spec. `board`. The check workflow reads GitHub. Board seeded in steps through GitHub's MCP server. Repos that join | Peela's board shows the initiative, its repos and its tasks with "blocked by" links. A ticket edited by hand is reported. No `gh` call is made |
| scratch.4 | Build: a wave built, reviewed, verified and merged | build-task, review-change, verify-wave. `wave`. Automatic merge | Wave 1 of INIT-PEL-002 merges in every impacted repo after one approval, and every repo's tests pass after each merge |
| scratch.5 | Release: released, closed, learnings sorted | write-release, close-item, unblock-item. The three sizes of path. `learn`. Repos that retire | INIT-PEL-002 is closed with its learnings sorted into skill, format, context or command. One small fix runs the short path end to end |
| scratch.6 | All lanes, with agents running | The example runner workflow, which only calls `next`. Settings per lane. The pressure test | The same second initiative runs in each of the four environments, and the results are compared on rounds, questions, escapes and cost |
| scratch.7 | All lanes, on a new release | Reading the previous format. `mount` of a newer release with its dry run. `mount --remove` | Peela moves from scratch.6 to scratch.7 mid-initiative with no approved paper changed. Then the first release candidate is cut |

How each release is accepted, line by line and by whom, is in the acceptance table of its phase in `docs/build-plan.md`.

### Why this order

The order follows the flow of an item, so each release can be proved on real work from the release before. The riskiest idea, one reviewing skill for every paper, is tested first, because several later releases depend on it. The runner comes late on purpose: it automates steps that must first work when a person starts them.

## 12. Assumptions and open questions

### Assumptions

| Id | Assumption | If wrong |
| --- | --- | --- |
| A-01 | One reviewing skill with a checklist per format reviews every kind of paper well enough | Split review-paper by lane. Found at scratch.1 |
| A-02 | Eleven rule types can express every guarantee and mechanical attribute of all formats | Add a rule type with its own tests. The list stays short and fixed per release |
| A-03 | GitHub’s MCP server can create tickets, sub-tickets, “blocked by” links, board items and PRs across repos | The check in GitHub Actions makes the missing calls from the command’s output. Found at scratch.3 |
| A-04 | GitHub’s automatic merge and branch rules can hold a PR until its wave record is approved | A required check that reads the wave record blocks the merge instead |
| A-05 | The code graph reports freshness and cross-repo linking per repo | map-impact treats every repo as “not known” until a person confirms |
| A-06 | Claude Code and Cursor both read skills from `.claude/skills/`, so one copy serves both. Read from their documentation, not yet tried | `mount` takes `--skills-dir` more than once, places a copy in each, and `mount --check` compares them. Found at phase 1 |
| A-07 | Peela is clean of rc.9.2 papers and skills before scratch.1 is tried on it | Use a separate branch in each peela repo |
| A-08 | Eight commands are enough through scratch.7 | A ninth is added only by changing section 7 first, with its one question and its why |

### Open questions

| Id | Question | Options | Recommendation |
| --- | --- | --- | --- |
| Q-01 | What are the three sizes of path, and what decides the size? Needed at scratch.5 | (a) fix, change, initiative, decided by repos touched and whether a contract changes. (b) decided by estimated effort. (c) chosen by the person | (a), because the command can decide it from the impact map and a person can only raise the size |
| Q-03 | What is the runner built on? Needed at scratch.6 | (a) a GitHub Actions workflow that starts a coding agent. (b) a small service of our own. (c) an agent product's own scheduler | (a), because it needs no hosting and already has the events |

### To design at the start of a later release

These are known gaps, left open on purpose. Each is settled in the design step of the release that needs it, from what the earlier walks showed, and by a PR to this document before any code.

| Id | To design | Needed at |
| --- | --- | --- |
| Q-08 | The sections and attributes of the impact, design, contract and challenge formats. A contract change that breaks a reader, and how a contract reaches users, are one-way doors: the contract format must require an answered question from its owner for each. Also to decide: a contract outlives the item that wrote it, so it should be a standing paper with its own version, kept at one place in the solution design repo and changed by each item's PR, not a file in one item's folder | scratch.2 |
| Q-09 | The sections of a spec and the shape of a task. Two sections to include: acceptance cases written by the spec's writer, which build-task turns into tests, so the coder does not define done. And what the code does today, with evidence, so a spec is not written from the design alone | scratch.3 |
| Q-10 | What a skill does on the walk when GitHub's MCP server cannot make a link across repos, beyond the fall-back of A-03 | scratch.3 |
| Q-22 | How an approved paper is amended when later work shows it wrong: a repo the impact missed, a contract that must change, a spec that cannot be built as written. Who may reopen it, what status it takes, and which later papers must be looked at again. Starting point: an approved paper changes only by a reviewed PR that sets it back to `in-review`, and `next` flags every later paper that was approved before the change, using the `after` keys | scratch.3 |
| Q-23 | Two items in progress that touch the same repo or the same contract: how the clash is seen, and which goes first | scratch.3 |
| Q-11 | Who draws the boundary of a wave, and where that is written before `wave` prints the record | scratch.4 |
| Q-12 | The home of the rule "add the new form of a contract first, remove the old one in a later wave", and whether `wave` refuses a wave that breaks it | scratch.4 |
| Q-13 | Whether one task is one PR | scratch.4 |
| Q-14 | The shape of a planted case for a code change and for a journey, where such cases live, and how `score.py` scores them | scratch.4 |
| Q-26 | Where the step of a skill that writes no paper is declared: build-task, review-change, verify-wave and unblock-item have no format to carry their flow keys. It will be data under `formats/` or in the wave record, never a file beside the skill (decision 044) | scratch.4 |
| Q-27 | Where a service repo says how its code is built, tested and checked, so that build-task and review-change need not guess. rc.9.2 kept this in a profile per technology (13 files). It will be data the repo owns, in TOML, and is designed with Q-26 | scratch.4 |
| Q-20 | The sections and attributes of the release and close formats. To include: the guardrails of the brief as what the release watches, each bet with what real use showed, and in the close paper a trace from every requirement to its merged PRs, computed by the command | scratch.5 |
| Q-21 | What `next` does when an item outgrows its appetite, designed together with the three sizes of Q-01 | scratch.5 |
| Q-24 | Kinds of item beyond an initiative: a fix, an incident, a breached guardrail coming back from production, a retirement. Designed with the three sizes of Q-01 | scratch.5 |
| Q-25 | How a programme adds a format or a skill of its own, or a community skill, without changing the harness | scratch.5 |
| Q-15 | Whether close waits for the programme's deployment, or only for the approved release paper | scratch.5 |
| Q-16 | How the catalogue names the item that removed a retired repo's last reader | scratch.5 |
| Q-17 | The rules an approving agent works under, and their shape in `prayog.toml`. Starting point: answers a writer assumed stand for the work that follows and are confirmed by the owner in one place before approval | scratch.6 |
| Q-18 | The field names of the limits on cost and on builders at once, and how `next` learns how many builders are running without reading GitHub | scratch.6 |
| Q-19 | Proof of reading the previous format, and of bringing a draft forward, for papers other than the PRD | scratch.7 |

### Settled for scratch.1

These were settled on 24 December 2026 by the lead who oversees the build, at the person's direction (decision 040). Each is tried by the phase 1 evidence and changed by PR if the evidence says otherwise.

| Id | Question | Answer |
| --- | --- | --- |
| Q-02 | How does a question reach a person? | Through the coding tool's chat when a person steers, and on the paper's PR otherwise. Either way the answer is written into the paper (section 6.1) |
| Q-05 | Does review-paper run on a different model from the writer? | The same model in a fresh session, and phase 1 also measures a different model once and reports both |
| Q-01 | What size is an item before the three sizes exist? | Every item is `full` until scratch.5. shape-item does not judge size before then, and `record` writes `full` |
| Q-06 | What is the bar for review-paper? | 9 in 10 planted judgement faults, and a comparison with rc.9.2's readiness check on equivalent faults |

### Settled since the first draft

| Id | Question | Settled as |
| --- | --- | --- |
| Q-04 | Where do run records live? | `runs/` in the meta repo (section 6.4), until the volume is a problem |
| Q-07 | Where does this PRD live? | `docs/engineering-prd.md` in the repo. A changed requirement is a PR |
