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
| `flow` | `feature` or `shortcut`, as `task_lint.py plan` printed (`wrong-flow`) |
| `branch` | the task branch, `{kind}/{id}-{task}` (`bad-branch`) |
| `base` | `feature/{id}`, or the integration branch on the shortcut (`bad-base`) |
| `cases[]` | `{case, test}` for every case that covers the task; `test` is `tests/acceptance/{id}/<file>::<test>` and the file names the case id (`untested-case`, `missing-case-test`, `unnamed-case-test`, `bad-case`). A test that passed before the code (it never failed first, e.g. an earlier task's generic behaviour already meets the case) says so: `"failed-first": false` with a `why` (`unexplained-pass-first`); omitted means it failed first. `/review-change` checks each such case |
| `files[]` | every file the task touched, tests included; each in the task's declared files, under `tests/`, or in an answered `task-scope` deviation's `files` (`out-of-scope-file`, `unrecorded-file`) |
| `commits[]` | the task's commits (shas); in a checkout, every file they change is in `files` (`unknown-commit`, `unrecorded-file`) |
| `deviations[]` | `{q, kind, decision, answered_by?, files?}`: `q` the question id, `kind` a build-lane (or product) decision kind; an `ask: always` kind names the owner who answered (`answered_by`, `unasked-owner-decision`); an escalation kind is never a deviation (`escalation-not-deviation`) |
| `read[]` | every file read, within the read scope (`borrowed-answer`) |
| `handoff` | `{stage: build-task, outcome, next}`; `pass` → `task-pr-action` with `forge {title, head_ref, base_ref, body-from, includable}`; `shortcut` → `close-wave` (no forge: `/close-wave` opens the pull request) |

The forge `title` ends with `: {id}`; `head_ref` and `base_ref` are the
record's `branch` and `base`; `body-from` is this record; `includable` is the
record, the source files and `tests/acceptance/{id}/`.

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
  "cases": [{"case": "TCS-01", "test": "tests/acceptance/INIT-XXX-001/test_lookup.py::test_tcs_01_prefix"}],
  "files": ["src/api/routes.py", "tests/acceptance/INIT-XXX-001/test_lookup.py"],
  "commits": ["<sha>"],
  "deviations": [],
  "read": ["docs/spec/INIT-XXX-001/manifest.yaml", "docs/spec/INIT-XXX-001/test-cases.md"],
  "handoff": {"stage": "build-task", "outcome": "pass", "next": "task-pr-action",
              "forge": {"title": "TSK-W1-01 lookup endpoint: INIT-XXX-001",
                        "head_ref": "initiative/INIT-XXX-001-TSK-W1-01", "base_ref": "feature/INIT-XXX-001",
                        "body-from": "docs/spec/INIT-XXX-001/tasks/TSK-W1-01.md",
                        "includable": ["docs/spec/INIT-XXX-001/tasks/TSK-W1-01.md", "src/api/routes.py",
                                       "tests/acceptance/INIT-XXX-001/"]}}
}
```
