# Task record

`docs/spec/{id}/tasks/{task}.md`, one per task, on the task branch. It says
what one task built (contract `records.task-record`: task, cases, files,
commits, deviations). It is the task gate's signed artifact and the body of
the task pull request; the integrate gate drops it.

## Shape

Frontmatter: the stamp (`SKILL.md` § Stamp). Sections, in order:

| Section | Content |
|---|---|
| `## built` | what the task built, in a few sentences, naming the BEH and REQ ids it serves |
| `## cases` | each covering case → its test, and that it failed before the code |
| `## deviations` | each answered question that changed the build, or "None." |
| `## manifest` | one fenced `json` block (below) |

## manifest

| Key | Rule |
|---|---|
| `task` | the task id (`TSK-W{wave}-{nn}`), the file's name (`bad-task`) |
| `wave` | the task's wave in the work-manifest |
| `flow` | `feature` or `shortcut`, as `prayog lint task plan` printed (`wrong-flow`) |
| `branch` | the task branch, `{kind}/{id}-{task}` (`bad-branch`) |
| `base` | `feature/{id}`, or the integration branch on the shortcut (`bad-base`) |
| `cases[]` | `{case, test}` for every case that covers the task; `test` names the file where the team keeps it (this repo, or `../<repo>/…` beside it), with `::<name>` if the file holds more than one, and the file names the case id (`untested-case`, `missing-case-test`, `unnamed-case-test`, `bad-case`). A test not seen failing before the code says so: `"failed-first": false` with a `why` — how it is known it can fail (an earlier task's behaviour already meets the case; it runs on a rig or a schedule) (`unexplained-pass-first`); omitted means it was seen failing. `/review-change` checks each such case |
| `files[]` | every file in this repo the task touched, tests included; each in the task's declared files, a case test, or in an answered `task-scope` deviation's `files` (`out-of-scope-file`, `unrecorded-file`) |
| `commits[]` | the task's commits (shas); in a checkout, every file they change is in `files` (`unknown-commit`, `unrecorded-file`) |
| `deviations[]` | `{q, kind, decision, answered_by?, files?}`: `q` the question id, `kind` a build-lane (or product) decision kind; an `ask: always` kind names the owner who answered (`answered_by`, `unasked-owner-decision`); an escalation kind is never a deviation (`escalation-not-deviation`) |
| `read[]` | every file read, within the read scope (`borrowed-answer`) |
| `handoff` | `{stage: build-task, outcome}`; `pass` with `forge {title, head_ref, base_ref, body-from, includable}`; `shortcut` with no forge (the pull request is opened at the wave's close); never `next` (`bad-handoff`) |

The forge `title` ends with `: {id}`; `head_ref` and `base_ref` are the
record's `branch` and `base`; `body-from` is this record; `includable` is the
record, the source files and the case tests.

A kind whose path has no spec (a chore) has no work-manifest: the record names
its task (`TSK-W1-01` for a single task), every case in the test cases (if
any) needs a test, and the files are not checked against a declaration.

## Example

```json
{
  "task": "TSK-W1-01",
  "wave": 1,
  "flow": "feature",
  "branch": "initiative/INIT-XXX-001-TSK-W1-01",
  "base": "feature/INIT-XXX-001",
  "cases": [{"case": "TCS-01", "test": "<where the repo keeps tests>/test_lookup_tcs_01.<ext>::<test name>"}],
  "files": ["<source file>", "<where the repo keeps tests>/test_lookup_tcs_01.<ext>"],
  "commits": ["<sha>"],
  "deviations": [],
  "read": ["docs/spec/INIT-XXX-001/manifest.yaml", "docs/spec/INIT-XXX-001/test-cases.md"],
  "handoff": {"stage": "build-task", "outcome": "pass",
              "forge": {"title": "TSK-W1-01 lookup endpoint: INIT-XXX-001",
                        "head_ref": "initiative/INIT-XXX-001-TSK-W1-01", "base_ref": "feature/INIT-XXX-001",
                        "body-from": "docs/spec/INIT-XXX-001/tasks/TSK-W1-01.md",
                        "includable": ["docs/spec/INIT-XXX-001/tasks/TSK-W1-01.md", "<source file>",
                                       "<where the repo keeps tests>/test_lookup_tcs_01.<ext>"]}}
}
```
