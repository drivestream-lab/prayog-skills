---
name: triage-item
description: >-
  Record kind and attributes for a work item and mark its intake issue with
  the board key; the kind's graph is then the item's path. The first step of
  every kind with an intake issue (initiative included). Does not write a PRD.
disable-model-invocation: true
---

# Triage item

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Record **kind** and **attributes**; the kind's graph in `workflow.yaml` is
then the item's path.

Intake lives on the repo that owns the item: an **initiative** on meta,
a daily kind on the service it was filed on. The stamp's role is the
kind's, from the contract — whoever runs this skill.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Inputs

1. Enough of the ask to choose a kind. Do not invent a kind to skip a gate.
   The ask is an intake issue, or text (notes, a pasted brief) with no issue
   yet — see § An ask given as text.
2. Work item id (`{id}`), minted from the kind's **id format** (§ Item id)
   once the kind is chosen. An id already on the intake issue (its
   `prayog-board:` marker) is kept; check it against the format.

## Item id

Each kind has an id format: governance `item_ids` over the contract's
`item_id.formats` (a kind without its own takes `*`), written by the setup
into `.github/prayog/policy.json`. The defaults:

| Kind | Format | Example |
|---|---|---|
| initiative | `INIT-{prog}-{nnn}` | INIT-XXX-012 |
| enhancement | `ENH-{prog}-{nnn}` | ENH-XXX-004 |
| bug | `BUG-{repo}-{issue}` | BUG-API-31 |
| chore | `CHR-{repo}-{issue}` | CHR-WEB-58 |
| incident-fix | `INC-{repo}-{issue}` | INC-API-77 |
| any other kind (`*`) | `{KIND}-{prog}-{nnn}` | SPIKE-XXX-002 |

`{prog}` is governance `programme_code`, `{repo}` the code of the repo that
holds the intake issue (`repos.<repo>.code`), `{issue}` the intake issue
number, `{nnn}` the next free number for the kind (zero-padded), `{KIND}`
the kind upper-cased.

1. Propose the id from the format. Run it in the repo that holds the intake
   issue (or pass `--policy DIR`):
   `python3 prayog-skills/bin/prayog ids propose --kind {kind} --repo {repo} --issue {n} --existing-text -`
   with the ids already in use across the whole programme on stdin, so
   `{nnn}` is the next free number programme-wide (contract
   `item_id.nnn_sources`): the intake issue bodies of every programme repo
   ("Every intake issue body" in `prayog-skills/references/forge-reads.md`), plus every
   repo's branch names (`git ls-remote --heads origin`), the head branch of
   every pull request in any state, so an id an abandoned pull request used is
   not issued again ("The head branch of every pull request" in
   `prayog-skills/references/forge-reads.md`), and its integration branch's
   merge subjects (`git log --merges --format=%s origin/<integration>`).
   A refusal names its fix (a missing code is set in governance, then
   the setup; the refusal recommends one from the programme's name); stop
   there and say it.
2. **Ask the triage question** (`prayog-skills/references/question-message.md` § Asking): the
   kind, its attributes and the id together, decision kind `triage`, the proposed id in the
   **recommended** option. The person may name another id **within the format** (for example
   INIT-XXX-020 to keep a number from an older tracker). Record the answer in the triage question
   log `docs/intake/{id}/questions.md` (contract `triage-questions`) with `prayog ask record`: the
   record of why the item is the kind it is, forge or local. An agent running without a person takes
   the proposed id and records the question answered `acting`.
3. Check the chosen id before you write the marker:
   `python3 prayog-skills/bin/prayog ids check {id} --kind {kind} --repo {repo} --issue {n}`. A refusal
   names the format and an example (an id of another repo or issue is refused too); pick an id inside it. The gates (`prayog check`)
   refuse an id outside its kind's format the same way.

### An ask given as text

When the person gives the ask as text and no intake issue exists, the text
becomes the intake — never triage an ask that lives only in chat:

- **The repo has a forge remote:** the triage question also names the repo
  the intake issue goes on (the one that owns the kind, § Job). After the
  answer, file the intake issue there before the marker and the stamp: the
  title and sections of that repo's intake form for the kind, the person's
  text in them as given, and the `kind/*` and `attr/*` labels. A daily kind's
  `{issue}` is the number of the issue just filed (the recommended id names
  it so: "the number of the issue this run files"); propose and check the
  id against that number. Then go on as for any intake issue.
- **No forge remote:** the local intake (§ Local programme), with the text as
  its body.

### Re-triage: a rejected PRD

When a later lane rejected the item's signed PRD (it stopped with "PRD
rejected: re-triage", `prayog-skills/references/stop.md`), the item is
triaged again as the **next revision of its id**
(`prayog-skills/references/ids.md` § Revisions): propose it with
`python3 prayog-skills/bin/prayog ids propose --kind {kind} --revision-of {old id} --existing-text -`
(the same ids in use on stdin). The revision is a new item with a new intake
issue that links the old one; the old item's ticket closes as stopped. Its
PRD supersedes the old one (`supersedes: {old id}`). The downstream findings
reach it through the person: they bring them into the intake as their own
input, naming the role that raised them (`question-message.md` § Who
answers) — this skill reads no other lane's papers.

## Kinds and attributes

For **spike**, also write the finding:

- **finding** → `docs/spike/{id}.md`

Kinds (exactly one):

`initiative`, `enhancement`, `bug`, `incident-fix`, `chore`, `spike`,
`rollout`, `data-migration`, `deprecation`.

Attributes (zero or more): `security`, `performance`, `infrastructure`,
`docs`.

Each kind's path is its graph in `workflow.yaml`; this skill names no step
after it (the next steps do, `next-step.md` § End). A spike writes
`docs/spike/{id}.md` and has **no merge**.

A kind with no prd gate on its path grounds its spec on this issue: the issue
body (with the marker) and the stamp comment are what `/ground-prd`
snapshots, so state the problem, the expected behaviour and how to see it in
the issue body.

## Outputs

A recorded triage on the intake issue (the item's GitHub issue in the repo
that owns the item: meta for an initiative, the service repo a daily kind was
filed on — the board adopts it there as the item ticket):

1. Labels `kind/{kind}` and `attr/{attr}`.
2. The item key marker (contract `board.marker`: `<!-- prayog-board: {id} -->`) appended to the issue
   body (once; keep the rest of the body as it is). The board adopts the
   issue by this marker as the item ticket; without it the board sync stops
   `no-intake`.
3. The stamp (§ Stamp) as a comment on the issue: one line naming the kind,
   attributes and why, then the stamp as a `| Field | Value |` table.
4. The triage question log, `docs/intake/{id}/questions.md` (§ Item id).

The item ticket shows `planned` from triage on.

## Check

`python3 prayog-skills/bin/prayog check triage-item {id}` reads the record where it lives — the intake
issue's labels, marker and stamp comment (or the local intake), and the question log — and fixes
nothing: fix every finding it names and run it again.

## Local programme (the repo has no forge remote)

When `git remote` in the repo that holds the item is empty, there is no intake issue to label or comment on —
never advise provisioning one. Write the **local intake** instead (contract `intake-local`,
`docs/intake/{id}.md` in that repo): the stamp (§ Stamp) as its frontmatter; `## issue` with `**Title:**`,
`**Labels:**` (`kind/{kind}`, `attr/{attr}`), the ask as the body, and the board marker; `## triage` with the
kind, attributes and id and why. Validate it with `python3 prayog-skills/bin/prayog lint intake
docs/intake/{id}.md` and fix every finding. The ids in use (`{nnn}`) are read from every programme repo's
`docs/intake/*.md` markers and local branch names; a daily kind's `{issue}` is the next free number among that
repo's local intakes. Report "recorded locally"; a local programme has no board.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Stamp

Write these fields on the triage record (finding for spike, otherwise the
stamp comment on the intake issue).
`skill` is this skill. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | triage-item |
| skill-version | 3.0.0-rc.9.2 |
| kind | the recorded kind |
| repo | the repo that holds the intake issue, as owner/name (`wrong-repo`) |
| role | product-manager on **initiative** (meta). **tech-lead** on daily
kinds in a service repo (enhancement, bug, chore, spike, …) |
| lane | ops (from `delivery-contract.yaml` lanes) |
| act | triage |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins, or `none`; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Choose exactly one kind from the list above. Name attributes from the
   list or none.
2. The item id matches its kind's id format (§ Item id). Never mint one
   outside it, and never give a second id to an intake issue that has one.
3. Spike never merges. Do not open a merge gate for a spike.
4. Do not write a PRD from this skill.
5. Labels: `kind/*`, `attr/*`, `hold`, and gate labels already on the work.
6. Same skill for a person and an agent.
7. Check the item's `hold` label at the start and again before applying labels; a held item is paused: say so and end the run (no stop comment; `prayog-skills/references/stop.md`).

## How to run

**Person.** Open this `SKILL.md`. Answer the triage question (kind,
attributes, the proposed id or one within the format); the labels, the board
marker, the stamp and the question log are written; for a spike, also
`docs/spike/{id}.md`. Then `prayog check triage-item {id}`.

**Agent.** Read this `SKILL.md` and do the same steps.
