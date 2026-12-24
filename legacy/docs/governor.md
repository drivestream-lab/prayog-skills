# Session modes and the governor interface

A skill is always run by a coding agent. What differs is who steers the run
and who reads its output. A session declares its mode and never guesses it.

| | attended | governed |
|---|---|---|
| Who steers | a person in the session (Cursor, Claude Code), or a walker agent standing in for one | a governor (for example Mandate) that launched the run; nobody steers mid-run |
| Declared by | `PRAYOG_GOVERNOR` unset | `PRAYOG_GOVERNOR=<governor name>` |
| The person | the session's GitHub login (`gh api user`), else git `user.name` | named by the governor (`PRAYOG_ON_BEHALF_OF`) |
| The forge | the session's `gh` | `none` unless the governor declares it (`PRAYOG_FORGE=gh`) |
| A question | asked in chat, answered in the next turn | recorded open (`prayog ask record --open`); the run pauses and the governor routes it |
| A hold, an approval, a receipt the session cannot read | — | `NOT CHECKED HERE`; the governor checks it |

`prayog session` prints the mode, the person, the actor and what this session
can read, with `--json`.

## What a governor sets

On every run it launches:

| Variable | Required | Purpose (one each) |
|---|---|---|
| `PRAYOG_GOVERNOR` | yes | declares the run governed (its value names the governor, for `prayog session`) |
| `PRAYOG_ON_BEHALF_OF` | yes | the person accountable for the run: the stamp's `on-behalf-of`, which independence reads, so that person never approves the agent's work |
| `PRAYOG_MODEL` | yes | the model the agent runs as: the stamp's `model` |
| `PRAYOG_FORGE` | no | `gh` when the run holds a forge credential (for example to read a gate's receipt); absent means `none` |

A governed run without `PRAYOG_ON_BEHALF_OF` or `PRAYOG_MODEL` stops at the
first stamp and names the missing variable. Prayog never reads a credential;
it only asks `gh`, and only when the forge is declared.

## What prayog gives back

- **Exit codes:** 0 pass, 1 refused, 2 usage, 3 held, 4 unchecked (the command's
  whole answer is a read this session cannot make, for example `prayog receipt`
  with no forge). They are the same in both modes; 4 is never a pass.
- **`--json`** on every command, with a `schema_version`.
- **`NOT CHECKED HERE <what>`** lines (`unchecked` in JSON): what the
  session could not read. This is never a pass. The governor checks each one
  before it acts on the result.
- **Open questions** in the paper's question log (`answer:` empty). The
  governor brings each answer back and re-runs the step; the step fills the
  question in place.
- **The decider summary** of `prayog check <gate> <id> --json` (`summary`:
  what the gate signs, callouts, accepted risks, open items), which `/open-pr`
  writes into the gate's pull request, and `policy.json` (`autonomy`,
  `deciders`): the interfaces a governor consumes. A governor signs a gate
  only by approving its pull request, like a person.

## What prayog never does in a governed run

- It never calls `gh` unless `PRAYOG_FORGE=gh`.
- It never waits for a chat reply.
- It never infers the person from git config.
