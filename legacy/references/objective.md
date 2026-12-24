# The objective (what the item is for)

The PM states what the item is for once, in the outline; every PRD candidate
carries it word for word, and every rival meets it. It is the PM's: the
outline sets it, a question that settles a line of it targets that line, and
it changes only through the outline (a reshape), never in a candidate
(`objective-changed`).

## In the manifest

```json
"objective": {
  "outcome": "<what changes for the actor once it ships>",
  "measure": "<how that change is counted>",
  "must_hold": [{"id": "OBJ-01", "line": "<what any shape must keep>"}],
  "first_release_must": ["SCP-01"],
  "may_flex": ["SCP-02", "<a later item's what>"],
  "serves": {"programme": "<the programme objective as the intake's context states it, or not stated>",
             "jobs": ["<job-a>"]}
}
```

| Part | Holds |
|---|---|
| `outcome` | what changes for the actor — the job done, never a feature |
| `measure` | how the outcome is counted; the success threshold counts it |
| `must_hold[]` | each line any shape must keep, its id `OBJ-{nn}` (`references/ids.md`) |
| `first_release_must[]` | the in-scope items (`SCP` ids) the first release cannot ship without; the chosen shape covers each (`shape-short-of-objective`) |
| `may_flex[]` | what may move or shrink to keep the appetite: in-scope items by `SCP` id, later items by `what` (`objective-outside-scope`) |
| `serves` | `programme`: the programme objective in the intake's context words, or `not stated` when the context states none (never refused); `jobs`: every job the item serves, by name (`unserved-job`) |

A kind in the intake's `context_kinds` states every part. Any other kind
states `outcome` and `must_hold`; a part it adds is checked the same way
(`missing-objective`).

## must_hold and the guardrail

A **must_hold** line is a property any shape keeps, judged before anything is
built: a rival that breaks one is not a rival. The **guardrail** is a measured
threshold — what must not get worse, a count and a window — watched once the
item ships, while success is chased. A must_hold line may be the reason a
guardrail exists; the guardrail never replaces it, and a must_hold line needs
no number.

## Rivals

A rival meets the **same objective** with a different shape. Its `why` says
how its shape differs; the cost of the first candidate it removes is optional.
A rival that breaks a must_hold line is invalid, whatever else it wins.

## Judged, not linted

The checks refuse structure only. Whether a candidate's outcome or first phase
is narrower than the objective is a judgement: readiness fails it (R1).
