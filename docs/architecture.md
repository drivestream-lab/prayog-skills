# Architecture of Prayog

24 December 2026

This is the one picture of the whole system. Read it before a phase, and before proposing a change to the design. The detail of each part is in `docs/engineering-prd.md`, and this document points there instead of repeating it. Why each choice was made is in `docs/decisions/`.

## 1. What the system is for

A programme of many repos delivers software through the same papers, the same skills and the same board, whether a person or an agent does each step. People and agents are one organisation. The design must hold for one person with a coding tool, for a team of two, and for a fleet of agents with two people approving.

## 2. Five layers

Each layer knows only the layers above it in this table.

| Layer | What it is | Who changes it | Knows nothing about |
| --- | --- | --- | --- |
| Formats | Data. What each paper holds, how it is checked, and where it sits in the flow | A harness release | Skills, commands, programmes |
| Command | Eight focused commands that read formats and papers and decide what a script can decide | A harness release | Any paper, skill or lane by name. GitHub. Who installed it |
| Skills | Judgement guidance for one kind of step | A harness release | Paths, attribute ids, servers, tools |
| Programme | Settings, context, the catalogue of repos, and the papers and records of its items | The programme's people, by PR | How the harness is built |
| Outside | GitHub, the code graph, the company graph, the coding tools, the installer, the deployment pipeline | Their owners | Prayog. Each is reached through one narrow door |

The doors to the outside are four: a capability named in the programme file, the check workflow that alone reads GitHub, the mount command that an installer runs, and the release paper that the deployment pipeline acts on.

## 3. Where truth lives

Every fact has one home, and everything else is computed from it.

| Fact | Home | Computed from it |
| --- | --- | --- |
| What a paper must hold, and what comes after what | Its format | The checklist, the checks, the next step, the generated documents |
| What was decided for an item | Its approved papers on the default branch | The board, the plan, the tickets, the wave record |
| Whether a paper is approved | The merge on GitHub, and the header that was merged | What `next` offers |
| What the programme knows | The context files | The company graph, which is a searchable copy |
| Who may do what | The roles and capabilities in the programme file | Tool settings, the independence checks |
| What happened | One run record per run | The signals, the measures, the learnings |

Nothing is stored that can be computed, because a stored copy can disagree with its source.

## 4. Who writes what

| Writer | May write | May never write |
| --- | --- | --- |
| A person or an agent in a skill | Papers, through a PR | A record, a ticket's content, a status on someone else's paper |
| `record` | One run record, and for a paper that has a status, its one file of the item record | A shared file. Two runs never write the same file |
| `mount` | The harness files in a repo | A paper, the programme file, the catalogue |
| The check workflow | Tickets and links, from what `board` computed | A paper |
| An approver | An approving review | |
| GitHub | The merge, once approval and checks pass | |

## 5. What an agent can never do

- Merge, or push to a protected branch. GitHub merges.
- Approve its own work, or work done for the person it acted for.
- Decide what a ticket says. The command computes it from approved papers.
- Write to the company graph, or to any tool its role is not allowed.
- Pass a check by default. A check that cannot read its input refuses.
- Go past a limit. `next` stops offering work, and only a person's recorded override moves the item on.

## 6. How work moves

A step is: ask `next`, do the one thing it names, run `check`, ask for review, call `record`. `next` is the only scheduler. It reads the flow keys of the formats and the state of the papers, so a person, a coding tool and the runner all get the same answer. The runner is ordinary software that calls `next` and starts what it names. It holds no rule of its own.

An item's papers are the only memory. An agent starts with none, reads the papers its step is given, and leaves a paper and a record behind. That is why papers are small, checked and approved one at a time.

## 7. How a lane is added

A lane is a set of formats, the skills that write them, their planted cases and a block of settings. Adding one changes no command. The first five lanes are product, solution, spec and plan, build, and release. Lanes that are likely later, such as screen design, test design, security review and operations, must fit the same way. If a proposed lane needs a change to a command, the design of that command is what is wrong, and that is fixed first.

## 8. People and agents as one organisation

| | Held by |
| --- | --- |
| A role (sponsor, product, tech lead, builder, reviewer, challenger, approver) | Whoever the programme file lists: people, agents or both |
| Independence | The author of a paper is not its reviewer, and neither is its approver |
| Limits | Rounds, cost and builders at once. Enforced by `next`, not by trust |
| The way out | A person's override, always recorded with its reason |
| Attention | Counted per item: questions put to a person, approvals, overrides. It is the scarce resource of a fleet, so it is measured from the first release |

The four execution environments are four settings of the same table, not four designs.

## 9. What is kept

Papers are of three classes, and each format says which it is.

| Class | What it is | Kept |
| --- | --- | --- |
| Standing | What the programme knows and has agreed between its parts: context, and contracts once designed | For the life of the programme. Changed by PR, earlier versions in git |
| Record | What was decided for one item: intake, brief, PRD, impact, design, spec, release, close, wave record | For ever, frozen when approved |
| Working | What helped reach a decision: reviews and challenges | Until the item closes, then removed by PR |

A record never depends on a working paper. That is what makes it safe to remove working papers, and safe to read an old item years later with nothing missing.

## 10. How things change

Change is part of the design, not an exception to it. Six things change, and each has one way to change.

| What changes | How | What never happens |
| --- | --- | --- |
| The harness | A new release, mounted on every repo of a programme at once. The dry run lists every file and draft affected | An approved paper is rewritten or moved |
| A format | A new version number, with its planted cases changed in the same PR. The command reads the previous version too. A draft moves to the new version by its writer. An approved paper keeps the version it was approved on | A format changes with no version |
| An approved record paper | A reviewed PR that sets it back to in review. Later papers approved before the change are flagged | A silent edit |
| A standing paper | A PR with an approver. For a contract: the new form is added first and the old one removed in a later wave | An entry or an earlier version is deleted |
| The programme's settings and catalogue | A PR in the meta repo. A repo is retired, never removed from the list | A command writes them |
| The design itself | A PR to the PRD, with a new decision file that names the one it replaces. The constitution changes the same way | An agreed decision file is edited |

Every paper carries the version of its format, every mount record the release, and every run record both, so any old paper or run can be read against the rules that held when it was made.

## 11. What the design does not yet cover

These are known and dated in section 12 of the PRD: several items touching one repo, kinds of item beyond an initiative including what comes back from production, amending an approved paper, programmes adding their own formats and skills, the rules for an approving agent, and counting builders at once.
