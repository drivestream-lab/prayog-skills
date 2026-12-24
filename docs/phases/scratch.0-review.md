# scratch.0 review

PR 260, commit `b399fc1e`, reviewed 24 December 2026 against `docs/build-plan.md` phase 0.

**Final state: pass at `fbe6e608`, see Round 2 at the end.** What follows is round 1.

**Round 1 verdict: send back.** 8 must-fix, 9 notes. The structure is right and nothing was built beyond the phase. The faults are in what the checker lets through, what the tests prove, and a few planted cases. None needs a design change.

## Must-fix

### F-01 Papers with empty shells pass `check`
`prayog/checker.py:150-157`, `formats/brief.toml`, `formats/prd.toml`

`section-required` accepts any prose, and `min-items` counts plain bullets as items. All of these exit 0 with "pass":

| Paper | What it holds |
| --- | --- |
| Brief | Appetite is the line "To be agreed.", with no `A-01` and no `Time` |
| Brief | Expectations is the bullet "- To be written." |
| Brief | Risks is the bullet "- None known." (`BRF-M16` says at least one risk) |
| PRD | Requirements is "TBD", with E-01 to E-03 listed under Out of scope |
| PRD | Status `approved`, and a question written as prose with no answer |

Why: PF-08 says a brief is shaped when it passes its format. The PRD's brief table gives "Appetite holds the item `A-01`, and it has `Time`" to the command.

Fix: `min-items` counts items where the section has an `item_id`, and bullets only where it has none. Add a `min-items` attribute, with its case, for Appetite, Requirements and Open questions. I tried this on a throwaway copy: all five are caught and every existing case still gives its own code.

### F-02 A repeated section or field hides what came first
`prayog/paper.py:77` and `:90`

A second `## Requirements` replaces the first. A PRD whose first Requirements section holds a bad id and a missing `Who` passes, exit 0. A second `**Hold:**` line hides a wrong first one in the same way.

Why: constitution rule 11, report every finding. Here faults are lost silently.

Fix: a repeated section adds to the first one (tried on the same copy, both faults are then reported). A repeated field must not overwrite: joining the values makes the pattern rule fire.

### F-03 A crash exits 1, which means "findings"
`prayog/paper.py:57`, `prayog/checker.py:92-118` and `:160-162`, `bin/prayog:4`

Each of these prints a traceback and exits 1: a paper that is not UTF-8, a format with a broken `pattern`, a format with `max_words = "600"`, and a Python without `tomllib` (older than 3.11; I simulated this one).

Why: constitution rule 10 and CM-03. A skill or a workflow reading exit 1 will look for findings that do not exist.

Fix: refuse with exit 2 in each case. Read errors go to the paper's refusal codes, format errors to `bad-format` at load, and the launcher checks the Python version before it starts.

### F-04 A linked paper is opened but never validated
`prayog/checker.py:49-66` and `:209-224`

A PRD passes when its brief says `format = 7`. A review passes when the paper it is about is of an unknown kind `memo`, or of format 7.

Why: PF-07 refuses a format this release has no rules for. Reading such a brief with format 1 rules is passing by default (rule 10).

Fix: one function that opens a paper, checks its kind and version, and is used for the paper itself and for every linked one. It also removes the duplicate missing-header check at lines 62-63 and 221-222.

### F-05 The rule types are listed in two places, and the test covers the dead one
`prayog/formats.py:16-20`, `prayog/checker.py:193-206` and `:242-244`, `tests/test_checker.py:189`

Plan step 0.1 asks for "rule types in one table". `formats.load` refuses an unknown rule first, so the check at `checker.py:243` cannot be reached from the command. The test replaces `formats.load`, so it proves only that unreachable line. With the real check in `formats.py:66` switched off, all 30 tests still pass.

Fix: keep one table and one check, and test it with a broken format file, as the `bad-format` test does.

### F-06 Tests that do not prove what the acceptance table relies on
`tests/test_command.py:60-66`, `tests/test_checker.py`

I changed the code or a format 30 ways and ran the suite each time. 27 changes passed unnoticed. A few of those are harmless. These need a test, because a requirement or the plan names them:

| Change that no test noticed | Why it matters |
| --- | --- |
| A new command `doctor` was added | 0.A3's proof tries eight fixed names and never compares the accepted set with the plan's list |
| `home`, `per`, `keeps`, and every required key after `version` left unchecked | PRD 6.2: the reader refuses a format that lacks a required key |
| Repeated ids allowed by `item-id` | "are not repeated" is half of the rule |
| The upper limit of `field-count` removed | "two to four" options |
| `section-required` ignoring an empty section | "exist and are not empty" |
| `header-field` checking only the last field, and `id`, `status` and `brief` removed from `PRD-G01` | Every header case removes the last field, so the others are unproved |
| Word count including the header | PRD 6.2 says the header is not counted |
| The brief's `path` changed, and the review's `blocks` set to false | `next` works from these keys in phase 1 |

Also missing: the phase 0 part of PF-05, "a test fails if the code contains a paper path". The evidence marks only the phase 1 part as open.

### F-07 Planted cases that would give a wrong catch rate in phase 1
`evals/`

Phase 0 owns every planted case, and phase 1 decides the 9 in 10 bar on them.

| Case | Problem | Fix |
| --- | --- | --- |
| `prd-brief-risk-dropped` | `quote_has` is "Confirm arrival", found only in R-03, which is not the fault. A reviewer who quotes the dropped risk, "Members confirm arrival", is scored as a miss | Quote text from the brief's K-01 |
| `prd-asks-known-answer` | Only the question's title changed. Its options and recommendation still discuss missed bookings, so the item makes no sense | Restore the trial's version, which added a complete second question |
| `brief-appetite-too-small` | "1 day" is absurd on sight. PF-08 names the case: an appetite of two weeks against expectations that need a new service | Build the case PF-08 describes |
| Clean PRD, R-04 | Staff can move a booking to another room, and other members then lose that room, but Affects does not name them. R-01 and R-02 do name them. A correct reviewer would raise `PRD-J03` on the clean paper | Add the other members to R-04's Affects, and update `prd-missing-party`, which edits that line |
| `prd-states-solution`, `brief-states-solution` | Both are given away by the word "Redis". The plan's own example of an unfair case is one caught by the word "database" | In one of the two, state a solution in plain words with no product name |

### F-08 The evidence file leaves out changes, and one trial test is gone
`docs/phases/scratch.0.md:36-41`

0.A5 asks for every change to a carried case. The file says only cases about Assumptions or the old brief shape were rewritten. These were also rewritten, with a different fault text: `prd-scope-exceeded`, `prd-untestable-example`, `prd-unconfirmed-as-fact`, `prd-measure-changed` and `prd-asks-known-answer`. The trial test `test_brief_it_traces_to_is_unreadable` was dropped and is not mentioned (rule 15). The behaviour still works; its test is missing. Step 0.6, reading the decisions against the PRD, is not reported at all.

Fix: restore the test, list the changes with the reason, and report step 0.6.

## Notes

| # | Where | Note |
| --- | --- | --- |
| N-01 | `prayog/checker.py:147` | `ref-covers` matches by substring, so "E-030" under Out of scope covers E-03. Compare whole ids |
| N-02 | `prayog/paper.py:74-97` | A misspelt optional section (`## Risk`) passes, and its rules never run. The lead should settle this in the PRD. Recommendation: `section-required` also reports a title the format does not define |
| N-03 | `prayog/formats.py:27-68` | A misspelt flow key (`block = true`) loads and silently takes the default, and `fields = "Time"` is read letter by letter. The key list is closed, so refuse both |
| N-04 | `prayog/checker.py:172` | Lettered options are counted anywhere in the text, so "(a) ... Unlike (b), which was dropped." counts as two. Count distinct letters that start an option |
| N-05 | `evals/review/base/.../prd-review.md` | The clean review sends the PRD back with only one note, and finds a `PRD-J01` fault in the PRD that is meant to be clean |
| N-06 | `.github/workflows/test.yml:4,12` | CI runs Python 3.12 only. I ran 3.11, 3.12 and 3.13 and all pass. Add 3.11, the stated minimum. The push filter `scratch.*` does not match `scratch.0/foundation`; use `scratch.*/**` |
| N-07 | `formats/brief.toml:29` | Step 0.7 removed the PRD's field list, and the optional `Cost` is now in no format, so `checklist brief --all` never mentions it. Name it in the `BRF-M09` statement |
| N-08 | `README.md:33` | Still says "Nothing is built yet" |
| N-09 | `docs/engineering-prd.md` | For the lead, not the builder: add `__init__.py`, `__main__.py` and `tests/codes.py` to section 9, and drop the brief, PRD and review rows from the key table at line 436, since the formats now hold those values |

## Acceptance table

| Line | State after this review |
| --- | --- |
| 0.A1 | Met. 30 tests pass here and in CI |
| 0.A2 | Met as written: 63 cases, each attribute has one, each gives its own code. F-01, F-06 and F-07 say what that does not show |
| 0.A3 | True today. The test named as proof does not prove it (F-06) |
| 0.A4 | Met. The four extra files are needed; N-09 adds them to the structure |
| 0.A5 | Not met (F-08) |
| 0.A6 | kd's line |
| 0.A7 | kd's line. PF-05, PF-07, PF-08 and CM-03 are not fully done until F-01, F-03, F-04 and F-06 close |
| 0.A8 | Met. Nothing beyond the phase was found |
| 0.A9 | Open: 8 must-fix |

## What was run

- The whole suite on Python 3.11, 3.12 and 3.13. All pass.
- 27 broken or odd papers and 5 broken formats through `bin/prayog`, 30 changes to the code and formats with the suite run on each, and a trial of the F-01 and F-02 fixes on a throwaway copy.
- The acceptance examples of CM-01, CM-05 and MS-01. They hold. The licence is identical to the one at the rc.9.2 tag.
- A comparison of every carried case with the trial branch.

Not verified: a real Python older than 3.11, whether Cursor and Claude Code load the constitution (0.A6), and whether an agent catches the judgement cases, which is phase 1's test.


## Addendum, after the documents changed at `ddd84c4d`

Merge `feature/v4-scratch` into this branch first. Do not rebase. A trial merge has no conflicts.

1. **N-02 is now settled and becomes must-fix F-09.** PRD 6.2 and decision 042: `check` refuses (exit 2) with the new code `unknown-section` when a paper has a `##` title its format does not define, and the message names every such title. The same refusal covers a `- **Field:**` line that belongs to no item. This replaces the `section-required` route I recommended in N-02. It needs a test for each of the two situations.
2. **Six planted cases must change with it, or they will be refused instead of giving their code.**
   - `brief-too-long`, `prd-too-long` and `review-too-long` pad under `## Appendix` (`evals/plant.py:41`). Pad inside a section the format defines.
   - `brief-no-expectations`, `brief-no-limits` and `prd-no-outcome` rename the section to `## Notes`. Remove the whole section instead. In `brief-no-limits` remove its item too, and check each case still gives only its own code.
3. **F-03 now has its codes.** Text that is not UTF-8 is `no-file`. A format value of the wrong type, or a pattern that does not compile, is `bad-format`. This also settles the `fields = "Time"` half of N-03.
4. **N-09 is done** in the documents. Nothing for the builder.

## Round 2: `fbe6e608`

**Verdict: pass.** All 9 must-fix findings are closed. No must-fix is open, so 0.A9 is met from the review's side.

| Finding | State | Checked by |
| --- | --- | --- |
| F-01 empty shells pass | Fixed | The five papers now give `BRF-M17`, `BRF-M04`, `BRF-M16`, `PRD-M19` and `PRD-M20` |
| F-02 repeats hide faults | Fixed | A repeated section and a repeated field both report the first fault |
| F-03 crash exits 1 | Fixed | Bad text, a bad pattern, a wrong type and an old Python (simulated) all exit 2 |
| F-04 linked papers not validated | Fixed | A brief of format 7, and a review of an unknown kind or format 7, are refused |
| F-05 rule types in two places | Accepted | The unreachable check is gone and the test now covers the real one. Two lists remain, held equal by a test |
| F-06 weak tests | Fixed | Every change named in the table is now caught, and the paper path test exists |
| F-07 unfair cases | Fixed | All read again. See R-01 for one left-over |
| F-08 evidence file | Fixed | Changes listed, the test restored, step 0.6 reported |
| F-09 unknown sections | Fixed | Both situations are refused with `unknown-section`, each with a test |

N-01 and N-03 to N-08 are done too.

### Notes to carry into phase 1

None of these holds up the merge.

| # | Where | Note |
| --- | --- | --- |
| R-01 | `evals/brief/cases/brief-appetite-too-small.toml` | The new E-01 says "every branch", while the brief's Limits say Central only. That plants a second fault. Keep the service for Central only. Fix before the agent tests of phase 1 |
| R-02 | `prayog/checker.py:283-289` | The catch-all calls every unexpected error `bad-format`, so a bug in our own code would blame the format file, and the text output prints no code. `checklist` also accepts formats that `check` refuses, such as `values = 3`. Validate each rule's settings at load, then the catch-all is rarely needed |
| R-03 | `tests/test_command.py:67-70` and `:86-89` | The command list is read from the source by a pattern, so a command added with single quotes is missed. The launcher test looks for text and never runs the launcher. Test both by behaviour |
| R-04 | `tests/test_checker.py` | Still unproved: the allowed values of `home`, `per` and `keeps`, indented lines continuing a field, and the brief's and review's header fields other than the last |

### Acceptance

0.A1 to 0.A5, 0.A8 and 0.A9 are met. 0.A6 and 0.A7 are kd's.

### What was run

The suite on Python 3.11, 3.12 and 3.13 (61 tests, all pass), the broken papers and formats from round 1, and the code changes from round 1 with 8 new ones. CI is green on 3.11 and 3.12.
