# scratch.0 evidence

## Agreement

The person agreed the PRD and the build plan on 24 December 2026. There is no walk on peela and no tag.

## Built

Each trial file was read against the PRD on `origin/claude/project-thread-xk7sdb` and changed where they differed. The leftover local branch `scratch.0/foundation` was deleted and was not used as a base. rc.9.2 was read only for the MIT licence text.

| Id | State |
| --- | --- |
| PF-01 | Done except the phase 1 part: the three formats exist; the skill test waits for phase 1 |
| PF-02 | Done: a judgement that names a rule is refused when the format is loaded |
| PF-03 | Done: a paper with no header makes `check` exit 2. A review carries a verdict and no status |
| PF-04 | Done: a brief or PRD over its size limit fails with the size attribute's code |
| PF-05 | Done except the phase 1 part: each path is in its format; `next` waits for phase 1 |
| PF-06 | Done: the test bases keep one folder per item |
| PF-07 | Done: a paper with format 7 is refused |
| PF-08 | Done except the phase 1 part: a brief with no appetite gives a finding; the review-paper example waits for phase 1 |
| PF-09 | Done for the key and the test: each format has `keeps`, and no record format links to a working paper |
| CM-01 | Done: one checker, twelve rule types, no branch on a paper's name |
| CM-02 | Done: a PRD with a missing author and an unknown expectation reports both codes, and the dropped expectation as well |
| CM-03 | Done: a missing brief gives 2 |
| CM-04 | Done: the suite passes with the built-in library only |
| CM-05 | Done: every attribute has a planted case, and removing coverage would fail the suite |
| CM-07 | Done: no module of the command imports a network module |
| MS-01 | Done: every judgement case passes `check` clean |

Carried and changed:

- `prayog/paper.py`: refusals now carry the named codes `no-file`, `no-header` and `bad-header`.
- `prayog/formats.py`: required flow keys, `starts_from` read and validated, judgement-with-rule refused, unknown rule refused as `unknown-rule`.
- `prayog/checker.py`: twelve rule types; `min-items` silent on an absent section; `field-count` and `field-when`; `check` opens `<of>.md` and the papers named by link rules.
- `prayog/cli.py`: `check` and `checklist` only. `path` and `codes` were not carried.
- `formats/brief.toml`: Appetite, Hold, optional Risks, flow keys, `starts_from`. Trial cases that named Assumptions or an old brief shape were rewritten.
- `formats/prd.toml`: Risks in place of Assumptions; lettered options; answer when approved; judgement that every brief risk appears as a risk or a question. `PRD-M09` was not reused.
- `formats/review.toml`: no `id`, no `status`, `of` is a stem, path `{of}-review.md`.
- Planted cases: split into `evals/brief`, `evals/prd` and `evals/review`. Trial cases for Assumptions, review `id` and review `status` were dropped. New cases cover every new attribute.
- `evals/plant.py`: finds the target paper by name in the copied base, which now holds a `context/` folder.
- Trial skills, `evals/score.py`, `path` and `codes` were not carried.

## Tests

T1: `python3 -m unittest discover -s tests -t .`

```
test_every_base_paper_passes (tests.test_checker.CleanBase.test_every_base_paper_passes) ... ok
test_codes_helper_lists_every_attribute (tests.test_checker.EveryCodeHasATest.test_codes_helper_lists_every_attribute) ... ok
test_each_attribute_has_a_planted_case (tests.test_checker.EveryCodeHasATest.test_each_attribute_has_a_planted_case) ... ok
test_no_case_names_an_unknown_attribute (tests.test_checker.EveryCodeHasATest.test_no_case_names_an_unknown_attribute) ... ok
test_a_judgement_attribute_that_names_a_rule_is_refused (tests.test_checker.Formats.test_a_judgement_attribute_that_names_a_rule_is_refused) ... ok
test_every_format_has_the_closed_list_keys (tests.test_checker.Formats.test_every_format_has_the_closed_list_keys) ... ok
test_no_record_format_links_to_a_working_paper (tests.test_checker.Formats.test_no_record_format_links_to_a_working_paper) ... ok
test_the_brief_starts_from_intake (tests.test_checker.Formats.test_the_brief_starts_from_intake) ... ok
test_all_findings_are_reported_not_only_the_first (tests.test_checker.PlantedFaults.test_all_findings_are_reported_not_only_the_first) ... ok
test_each_case (tests.test_checker.PlantedFaults.test_each_case) ... ok
test_min_items_does_not_fire_on_an_absent_section (tests.test_checker.PlantedFaults.test_min_items_does_not_fire_on_an_absent_section) ... ok
test_bad_format_missing_required_key (tests.test_checker.RefusesWhenBlind.test_bad_format_missing_required_key) ... ok
test_brief_it_traces_to_is_missing (tests.test_checker.RefusesWhenBlind.test_brief_it_traces_to_is_missing) ... ok
test_broken_header (tests.test_checker.RefusesWhenBlind.test_broken_header) ... ok
test_check_json_shape (tests.test_checker.RefusesWhenBlind.test_check_json_shape) ... ok
test_checklist_json_shape (tests.test_checker.RefusesWhenBlind.test_checklist_json_shape) ... ok
test_checklist_unknown_paper (tests.test_checker.RefusesWhenBlind.test_checklist_unknown_paper) ... ok
test_format_version_without_rules (tests.test_checker.RefusesWhenBlind.test_format_version_without_rules) ... ok
test_missing_file (tests.test_checker.RefusesWhenBlind.test_missing_file) ... ok
test_no_header (tests.test_checker.RefusesWhenBlind.test_no_header) ... ok
test_pass_and_findings_exit_codes (tests.test_checker.RefusesWhenBlind.test_pass_and_findings_exit_codes) ... ok
test_review_opens_the_paper_named_in_of (tests.test_checker.RefusesWhenBlind.test_review_opens_the_paper_named_in_of) ... ok
test_unknown_kind_of_paper (tests.test_checker.RefusesWhenBlind.test_unknown_kind_of_paper) ... ok
test_unknown_rule_type_in_a_format (tests.test_checker.RefusesWhenBlind.test_unknown_rule_type_in_a_format) ... ok
test_no_network_module_is_imported (tests.test_command.BuiltInOnly.test_no_network_module_is_imported) ... ok
test_only_built_in_modules_are_imported (tests.test_command.BuiltInOnly.test_only_built_in_modules_are_imported) ... ok
test_one_module_per_command (tests.test_command.CommandList.test_one_module_per_command) ... ok
test_phase_0_accepts_check_and_checklist_only (tests.test_command.CommandList.test_phase_0_accepts_check_and_checklist_only) ... ok
test_claude_and_agents_hold_the_pointer (tests.test_command.ThreeDoors.test_claude_and_agents_hold_the_pointer) ... ok
test_cursor_copy_equals_the_constitution (tests.test_command.ThreeDoors.test_cursor_copy_equals_the_constitution) ... ok

----------------------------------------------------------------------
Ran 30 tests in 0.413s

OK
```

T2: 63 cases. 30 tests passing, including every case giving exactly its own code, judgement cases and the clean bases giving none.

Also run: `./bin/prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `pass: no findings from the command's checks`. `./bin/prayog checklist brief --all` listed the brief attributes.

## Not run

T3 was not run. Phase 0 has no skill. T4 was not run. Phase 0 has no walk. `no-repo` and `bad-programme-file` have no tests yet: the plan places them in the phase that builds what raises them. Cursor and Claude Code constitution load (0.A6) is the person's line.

## Exit

| Line | State | Proof |
| --- | --- | --- |
| 0.A1 | Met | Suite output above |
| 0.A2 | Met | 63 cases; every attribute has a case; T2 in the suite |
| 0.A3 | Met | `tests/test_command.py` |
| 0.A4 | Met, with the files named under Questions | File list below |
| 0.A5 | Met | Built section above |
| 0.A6 | Not met yet | Person opens Cursor and Claude Code |
| 0.A7 | Met for the builder's lines | Built section above |
| 0.A8 | For the reviewer | |
| 0.A9 | For the reviewer | |

Files on the branch after this phase:

`.cursor/rules/constitution.mdc`, `.github/workflows/test.yml`, `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `LICENSE`, `README.md`, `VERSION`, `bin/prayog`, `docs/architecture.md`, `docs/build-plan.md`, `docs/constitution.md`, `docs/decisions/` (001 to 041 and the index), `docs/engineering-prd.md`, `docs/phases/scratch.0.md`, `evals/`, `formats/brief.toml`, `formats/prd.toml`, `formats/review.toml`, `prayog/__init__.py`, `prayog/__main__.py`, `prayog/paper.py`, `prayog/formats.py`, `prayog/checker.py`, `prayog/checklist.py`, `prayog/cli.py`, `tests/__init__.py`, `tests/codes.py`, `tests/test_checker.py`, `tests/test_command.py`.

## Questions

1. PRD section 9 does not list `prayog/__init__.py`, `prayog/__main__.py`, `tests/__init__.py` or `tests/codes.py`. Options: add them to the structure, or drop them. Recommendation: keep them. `bin/prayog` runs `python3 -m prayog`, unittest discovery with `-t .` needs `tests` to be importable, and plan step 0.3 makes listing codes a test helper.
2. The trial brief used `BRF-M05` for size and `BRF-J01` for the measure judgement. Those ids were kept for the same rules. New brief rules took `BRF-M06` onward and `BRF-J02` onward. `PRD-M09` was left unused after Assumptions left the PRD.

## Learned

- Command: refusal codes need a home on the exception, or tests cannot name them.
- Format: `min-items` on an absent optional section must stay silent, or a missing Expectations section fires two codes.
- Format: a judgement case must keep every mechanical field valid, including a number in an example.
- Context: the test bases hold a `context/` folder of papers. Phase 0 does not check them, because the context format arrives in phase 1.
