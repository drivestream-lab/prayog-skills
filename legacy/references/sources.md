# Sources and callouts (every step that consumes upstream artifacts)

A skill's job is the most solid artifact it can make from what is upstream. It
starts only from a signed upstream (§ Upstream), records **what it used**
(`sources`) and **what was not as it should be** (`callouts`). Its check refuses
when a **mandatory** input is missing: without it the artifact has no basis to
trace to. Everything else is best effort, said out loud, and carried to the
gate.

The contract declares each step's inputs: `steps.<step>.consumes` —
`[{artifact, mandatory: true|false}]`. Each skill's Inputs table lists exactly
these, and says where each is read from.

## Upstream

**An upstream artifact is read from its repo's integration branch, at the
commit its gate merged — never from a working tree, a lane or work branch,
`origin/HEAD`, `main` or `HEAD`.** Every handover to a later lane starts there.

- A step's upstream is each artifact it consumes that another gate signs (the
  gate is derived from the contract, never declared). An input its own gate
  signs or drops — a candidate, a question log, a report on the lane's own
  branch — is not a handover: read it from the lane's branch.
- The integration branch is the one `.prayog/programme.json` names
  (`branches.integration`): `origin/<name>` when the repo has a remote
  (fetched first), else `<name>`. Read a file there with
  `git -C <repo> show <branch>:<path>`.
- `prayog upstream <step> <id> [--contract CTR]` checks it, and prints one
  `source:` line per paper read (artifact, repo, path, the branch's commit):
  the rows to record. Every step's start runs it (`next-step.md` § Start), so a
  step never starts without its upstream; every gate runs it again. It refuses `unsigned-upstream` (not
  on the integration branch) and `stale-upstream` (the commit you recorded no
  longer matches what the branch holds: re-read, revise, record the new commit).

## In the manifest

```json
"sources": [
  {"artifact": "prd", "repo": "<meta-repo>", "path": "docs/prd/INIT-XXX-001.md", "commit": "<full sha>", "status": "signed"},
  {"artifact": "impact", "repo": "<design-repo>", "path": "docs/impact/INIT-XXX-001.md", "commit": "<full sha>", "status": "unsigned"}
],
"callouts": [
  {"source": "impact", "what": "the impact map is not signed yet", "effect": "the solution may change if the impact does"}
]
```

- `repo` is the `owner/name` of the repo the artifact lives in: the PRD's is
  the meta repo (`<meta-repo>`);
  the impact map, the solution and the plan are the solution-design repo's
  (`<design-repo>`); a service repo's papers are its own.
- One `sources` row per artifact the step consumes — several for an
  artifact read from several repos (a work manifest per repo). `commit` is the
  commit the file was read at: for an upstream, the integration branch's
  commit `prayog upstream` prints; for the lane's own input, its branch's.
- An optional upstream is listed when it was used; when it was looked for and
  is not there, list it with `status: missing` and a callout.
- `status` is one of:

| Status | Means | The check computes it |
|---|---|---|
| `signed` | the file is on its repo's integration branch exactly as read | the file at `commit` equals the integration branch's |
| `unsigned` | it exists, but not on the integration branch yet | absent from the integration branch |
| `stale` | the integration branch has a newer version than the one read | present, different |
| `partial` | read, but not all of it could be (a repo unreadable, a section missing) | the skill's judgment, never computed |
| `missing` | an optional upstream that is not there | no such file |

- Every source that is not `signed` has a **callout**: what is wrong and what
  it means for this artifact.

## What the check does

- **Refuses** (`missing-source`) when a mandatory upstream has no `sources`
  row, or its row says `missing`.
- **Checks the statuses are true**: it recomputes them from git
  (`wrong-source-status`), and that the file is where the artifact lives
  (`wrong-source-path`) and exists at `commit` (`unread-source`).
- **Checks every non-signed source is called out** (`uncalled-out`).
- Never refuses because a callout exists: a callout is honest work.

## What the gate does

- Prints each callout of the papers it signs as `ACCEPTED RISK`: signing the
  gate accepts them.
- Runs the upstream check (§ Upstream) for every step it signs the work of:
  an upstream not on its integration branch (`unsigned-upstream`), or changed
  there since the step read it (`stale-upstream`), is refused.

## The brief

The brief is the item's intake, `docs/intake/{id}.md` (contract `intake`), and nothing else: the person's text
as triage stored it — the ask and, for a kind that brings it, the context (the programme objective, the actors,
business facts with their sources, policies, a glossary) under `## context`. Context arrives as text at triage,
never as a file to read: no file reference is part of the brief. Declare it in the manifest `read` as `brief`;
cite a context line as `[observed: intake § Context, <line>]` — a fact the person stated, not an assumption. The
intake never changes once committed: a new fact arrives as an answer to a question, and a re-triage is a new
revision. The PM lane reads it (the outline, the PRD, readiness); later lanes never do — the context travels
only through the signed PRD, its policies and sizing facts written as requirements and constraints.
