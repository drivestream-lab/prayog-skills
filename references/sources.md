# Sources and callouts (every step that consumes upstream artifacts)

A skill's job is the most solid artifact it can make from what is upstream. It
records **what it used** (`sources`) and **what was not as it should be**
(`callouts`). It refuses only when a **mandatory** upstream is missing: without
it the artifact has no basis to trace to. Everything else is best effort, said
out loud, and carried to the gate.

The contract declares each step's upstream: `steps.<step>.consumes` —
`[{artifact, mandatory: true|false}]`.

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
- One `sources` row per upstream artifact the step consumes — several for an
  artifact read from several repos (a work manifest per repo). `commit` is the
  commit the file was read at (`git -C <repo> rev-parse HEAD` of the checkout).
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
- Refuses (`unsigned-upstream`) when a mandatory upstream is still not signed
  at signing time: work may start early; it may not be signed early.

## The brief

The brief is the item's intake, `docs/intake/{id}.md` (contract `intake`), and nothing else: the person's text
as triage stored it — the ask and, for a kind that brings it, the context (the programme objective, the actors,
business facts with their sources, policies, a glossary) under `## context`. Context arrives as text at triage,
never as a file to read: no file reference is part of the brief. Declare it in the manifest `read` as `brief`;
cite a context line as `[observed: intake § Context, <line>]` — a fact the person stated, not an assumption. The
intake never changes once committed: a new fact arrives as an answer to a question, and a re-triage is a new
revision. The PM lane reads it (the outline, the PRD, readiness); later lanes never do — the context travels
only through the signed PRD, its policies and sizing facts written as requirements and constraints.
