# scratch.0 evidence

## Agreement

The person agreed the PRD and the build plan on 24 December 2026. There is no walk on peela and no tag.

## Built

Each trial file was read against the PRD on `origin/claude/project-thread-xk7sdb` and changed where they differed. The leftover local branch `scratch.0/foundation` was deleted and was not used as a base. rc.9.2 was read only for the MIT licence text.

`feature/v4-scratch` at `ddd84c4d` was merged into this branch before the review fixes. The merge had no conflicts.

| Id | State |
| --- | --- |
| PF-01 | Done except the phase 1 part: the three formats exist; the skill test waits for phase 1 |
| PF-02 | Done: a judgement that names a rule is refused when the format is loaded |
| PF-03 | Done: a paper with no header makes `check` exit 2. A review carries a verdict and no status |
| PF-04 | Done: a brief or PRD over its size limit fails with the size attribute's code |
| PF-05 | Done except the phase 1 part: each path is in its format; a test fails if the command code contains a paper path; `next` waits for phase 1 |
| PF-06 | Done: the test bases keep one folder per item |
| PF-07 | Done: a paper with format 7 is refused, including a linked brief or the paper a review names |
| PF-08 | Done except the phase 1 part: a brief with no appetite item gives a finding; the review-paper example waits for phase 1 |
| PF-09 | Done for the key and the test: each format has `keeps`, and no record format links to a working paper |
| CM-01 | Done: one checker, twelve rule types, no branch on a paper's name |
| CM-02 | Done: a PRD with a missing author and an unknown expectation reports both codes, and the dropped expectation as well |
| CM-03 | Done: a missing brief, a paper that is not UTF-8, and a format that cannot be read give 2 |
| CM-04 | Done: the suite passes with the built-in library only |
| CM-05 | Done: every attribute has a planted case, and removing coverage would fail the suite |
| CM-07 | Done: no module of the command imports a network module |
| MS-01 | Done: every judgement case passes `check` clean |

Carried and changed:

- `prayog/paper.py`: refusals now carry the named codes `no-file`, `no-header` and `bad-header`. Text that is not UTF-8 is `no-file`. A repeated section adds to the first. A repeated field is joined, so the pattern rule still sees the first value. A field that belongs to no item is kept for the refusal `unknown-section`.
- `prayog/formats.py`: required flow keys, `starts_from` read and validated, judgement-with-rule refused, unknown rule refused as `unknown-rule`. A missing required key, a value of the wrong type, an unknown key, and a pattern that does not compile are `bad-format`.
- `prayog/checker.py`: twelve rule types; `min-items` silent on an absent section and counting items where the section has an `item_id`; `field-count` and `field-when`; one open-and-validate path for the paper and every linked paper; `unknown-section` for a title the format does not define.
- `prayog/cli.py`: `check` and `checklist` only. `path` and `codes` were not carried.
- `bin/prayog`: refuses with exit 2 when Python is older than 3.11.
- `formats/brief.toml`: Appetite, Hold, optional Risks, flow keys, `starts_from`. `BRF-M17` requires an Appetite item. `BRF-M09` names optional Cost.
- `formats/prd.toml`: Risks in place of Assumptions; lettered options; answer when approved; judgement that every brief risk appears as a risk or a question. `PRD-M09` was not reused. `PRD-M19` and `PRD-M20` require an item in Requirements and in a present Open questions section.
- `formats/review.toml`: no `id`, no `status`, `of` is a stem, path `{of}-review.md`.
- Planted cases: split into `evals/brief`, `evals/prd` and `evals/review`. Trial cases for Assumptions, review `id` and review `status` were dropped. New cases cover every new attribute.
- `evals/plant.py`: finds the target paper by name in the copied base, which now holds a `context/` folder. Padding is added inside the last defined section.
- Trial skills, `evals/score.py`, `path` and `codes` were not carried.

Every change to a carried case, with the reason:

- Cases about Assumptions or the old brief shape were rewritten, because the PRD replaced Assumptions with Risks and restated the brief.
- `prd-scope-exceeded`, `prd-untestable-example`, `prd-unconfirmed-as-fact` and `prd-measure-changed` were rewritten with a different fault text, so each still plants one judgement fault on the new clean PRD and still passes `check`.
- `prd-asks-known-answer` now adds a complete second question, as the trial did. Changing only the title left the options talking about missed bookings.
- `prd-brief-risk-dropped` quotes `Members confirm arrival`, the brief risk that was dropped.
- `brief-appetite-too-small` now uses two weeks against expectations that need a new service, which is the case PF-08 names.
- `brief-states-solution` states a solution in plain words, with no product name.
- `prd-missing-party` follows the clean R-04 Affects line, which now names the other members who lose the room.
- `brief-no-expectations`, `brief-no-limits` and `prd-no-outcome` remove the whole section. Renaming it to `## Notes` would now be refused as `unknown-section`.
- `brief-too-long`, `prd-too-long` and `review-too-long` pad inside a defined section, for the same reason.
- Review cases that need a finding now insert one. The clean review passes the clean PRD and holds no finding.
- `brief-appetite-no-item`, `prd-requirements-no-item` and `prd-questions-no-item` cover the new `min-items` attributes.

The trial test `test_brief_it_traces_to_is_unreadable` is restored.

Step 0.6: decisions 001 to 042 were read against the PRD. Each decision the phase 0 build relies on has a file, including 042 for `unknown-section`. No new decision file was needed. Agreed files were not edited.

## Tests

T1: `python3 -m unittest discover -s tests -t . -v`

```
test_every_base_paper_passes (tests.test_checker.CleanBase.test_every_base_paper_passes) ... ok
test_codes_helper_lists_every_attribute (tests.test_checker.EveryCodeHasATest.test_codes_helper_lists_every_attribute) ... ok
test_each_attribute_has_a_planted_case (tests.test_checker.EveryCodeHasATest.test_each_attribute_has_a_planted_case) ... ok
test_no_case_names_an_unknown_attribute (tests.test_checker.EveryCodeHasATest.test_no_case_names_an_unknown_attribute) ... ok
test_a_judgement_attribute_that_names_a_rule_is_refused (tests.test_checker.Formats.test_a_judgement_attribute_that_names_a_rule_is_refused) ... ok
test_every_format_has_the_closed_list_keys (tests.test_checker.Formats.test_every_format_has_the_closed_list_keys) ... ok
test_no_record_format_links_to_a_working_paper (tests.test_checker.Formats.test_no_record_format_links_to_a_working_paper) ... ok
test_the_brief_path_and_the_review_blocks_flag (tests.test_checker.Formats.test_the_brief_path_and_the_review_blocks_flag) ... ok
test_the_brief_starts_from_intake (tests.test_checker.Formats.test_the_brief_starts_from_intake) ... ok
test_the_rule_tables_are_the_same_set (tests.test_checker.Formats.test_the_rule_tables_are_the_same_set) ... ok
test_all_findings_are_reported_not_only_the_first (tests.test_checker.PlantedFaults.test_all_findings_are_reported_not_only_the_first) ... ok
test_each_case (tests.test_checker.PlantedFaults.test_each_case) ... ok
test_min_items_does_not_fire_on_an_absent_section (tests.test_checker.PlantedFaults.test_min_items_does_not_fire_on_an_absent_section) ... ok
test_bad_format_missing_required_key (tests.test_checker.RefusesWhenBlind.test_bad_format_missing_required_key) ... ok
test_brief_it_traces_to_is_missing (tests.test_checker.RefusesWhenBlind.test_brief_it_traces_to_is_missing) ... ok
test_brief_it_traces_to_is_unreadable (tests.test_checker.RefusesWhenBlind.test_brief_it_traces_to_is_unreadable) ... ok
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
test_a_field_that_belongs_to_no_item_is_refused (tests.test_checker.ReviewFindings.test_a_field_that_belongs_to_no_item_is_refused) ... ok
test_a_format_with_a_broken_pattern_is_refused (tests.test_checker.ReviewFindings.test_a_format_with_a_broken_pattern_is_refused) ... ok
test_a_format_with_max_words_as_text_is_refused (tests.test_checker.ReviewFindings.test_a_format_with_max_words_as_text_is_refused) ... ok
test_a_linked_brief_of_the_wrong_format_is_refused (tests.test_checker.ReviewFindings.test_a_linked_brief_of_the_wrong_format_is_refused) ... ok
test_a_missing_required_key_after_version_is_refused (tests.test_checker.ReviewFindings.test_a_missing_required_key_after_version_is_refused) ... ok
test_a_paper_that_is_not_utf8_is_refused (tests.test_checker.ReviewFindings.test_a_paper_that_is_not_utf8_is_refused) ... ok
test_a_repeated_field_does_not_hide_the_first (tests.test_checker.ReviewFindings.test_a_repeated_field_does_not_hide_the_first) ... ok
test_a_repeated_section_keeps_the_first_faults (tests.test_checker.ReviewFindings.test_a_repeated_section_keeps_the_first_faults) ... ok
test_a_review_of_a_paper_with_the_wrong_format_is_refused (tests.test_checker.ReviewFindings.test_a_review_of_a_paper_with_the_wrong_format_is_refused) ... ok
test_a_review_of_an_unknown_kind_is_refused (tests.test_checker.ReviewFindings.test_a_review_of_an_unknown_kind_is_refused) ... ok
test_an_empty_required_section_is_a_finding (tests.test_checker.ReviewFindings.test_an_empty_required_section_is_a_finding) ... ok
test_an_option_letter_in_prose_is_not_counted (tests.test_checker.ReviewFindings.test_an_option_letter_in_prose_is_not_counted) ... ok
test_an_unknown_format_key_is_refused (tests.test_checker.ReviewFindings.test_an_unknown_format_key_is_refused) ... ok
test_an_unknown_section_is_refused_and_names_every_title (tests.test_checker.ReviewFindings.test_an_unknown_section_is_refused_and_names_every_title) ... ok
test_appetite_without_an_item_is_a_finding (tests.test_checker.ReviewFindings.test_appetite_without_an_item_is_a_finding) ... ok
test_approved_question_as_prose_is_a_finding (tests.test_checker.ReviewFindings.test_approved_question_as_prose_is_a_finding) ... ok
test_each_prd_header_field_is_required (tests.test_checker.ReviewFindings.test_each_prd_header_field_is_required) ... ok
test_expectations_as_a_plain_bullet_is_a_finding (tests.test_checker.ReviewFindings.test_expectations_as_a_plain_bullet_is_a_finding) ... ok
test_more_than_four_options_is_a_finding (tests.test_checker.ReviewFindings.test_more_than_four_options_is_a_finding) ... ok
test_out_of_scope_matches_whole_ids (tests.test_checker.ReviewFindings.test_out_of_scope_matches_whole_ids) ... ok
test_repeated_item_ids_are_a_finding (tests.test_checker.ReviewFindings.test_repeated_item_ids_are_a_finding) ... ok
test_requirements_as_prose_is_a_finding (tests.test_checker.ReviewFindings.test_requirements_as_prose_is_a_finding) ... ok
test_risks_as_a_plain_bullet_is_a_finding (tests.test_checker.ReviewFindings.test_risks_as_a_plain_bullet_is_a_finding) ... ok
test_section_fields_as_text_are_refused (tests.test_checker.ReviewFindings.test_section_fields_as_text_are_refused) ... ok
test_word_count_does_not_include_the_header (tests.test_checker.ReviewFindings.test_word_count_does_not_include_the_header) ... ok
test_no_network_module_is_imported (tests.test_command.BuiltInOnly.test_no_network_module_is_imported) ... ok
test_only_built_in_modules_are_imported (tests.test_command.BuiltInOnly.test_only_built_in_modules_are_imported) ... ok
test_accepted_commands_are_exactly_the_phase_list (tests.test_command.CommandList.test_accepted_commands_are_exactly_the_phase_list) ... ok
test_code_contains_no_paper_path (tests.test_command.CommandList.test_code_contains_no_paper_path) ... ok
test_one_module_per_command (tests.test_command.CommandList.test_one_module_per_command) ... ok
test_phase_0_accepts_check_and_checklist_only (tests.test_command.CommandList.test_phase_0_accepts_check_and_checklist_only) ... ok
test_the_launcher_refuses_python_older_than_3_11 (tests.test_command.CommandList.test_the_launcher_refuses_python_older_than_3_11) ... ok
test_claude_and_agents_hold_the_pointer (tests.test_command.ThreeDoors.test_claude_and_agents_hold_the_pointer) ... ok
test_cursor_copy_equals_the_constitution (tests.test_command.ThreeDoors.test_cursor_copy_equals_the_constitution) ... ok

----------------------------------------------------------------------
Ran 61 tests in 0.495s

OK
```

The same suite also passed under `python3.12 -m unittest discover -s tests -t .`.

T2: 66 cases. Each case gives exactly its own code. Judgement cases and the clean bases give none.

Also run: `./bin/prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `pass: no findings from the command's checks`. `./bin/prayog checklist brief --all` listed `BRF-M09` with Cost named as optional. A file that is not UTF-8 printed `refused: no-file: cannot read /tmp/prayog-bad.md: not UTF-8 text` and exited 2.

## Not run

T3 was not run. Phase 0 has no skill. T4 was not run. Phase 0 has no walk. `no-repo` and `bad-programme-file` have no tests yet: the plan places them in the phase that builds what raises them. Cursor and Claude Code constitution load (0.A6) is the person's line. Python 3.11 and 3.13 were not on this machine. A real Python older than 3.11 was not run; the launcher test reads the version check in `bin/prayog`.

## Exit

| Line | State | Proof |
| --- | --- | --- |
| 0.A1 | Met | Suite output above |
| 0.A2 | Met | 66 cases; every attribute has a case; T2 in the suite |
| 0.A3 | Met | `tests/test_command.py` compares the accepted set with `check` and `checklist` |
| 0.A4 | Met | File list below. PRD section 9 now names the helper files |
| 0.A5 | Met | Built section above, including every carried case that changed |
| 0.A6 | Not met yet | Person opens Cursor and Claude Code |
| 0.A7 | Met for the builder's lines | Built section above |
| 0.A8 | For the reviewer | |
| 0.A9 | For the reviewer | |

Files on the branch after this phase:

`.cursor/rules/constitution.mdc`, `.github/workflows/test.yml`, `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `LICENSE`, `README.md`, `VERSION`, `bin/prayog`, `docs/architecture.md`, `docs/build-plan.md`, `docs/constitution.md`, `docs/decisions/` (001 to 042 and the index), `docs/engineering-prd.md`, `docs/phases/scratch.0.md`, `evals/`, `formats/brief.toml`, `formats/prd.toml`, `formats/review.toml`, `prayog/__init__.py`, `prayog/__main__.py`, `prayog/paper.py`, `prayog/formats.py`, `prayog/checker.py`, `prayog/checklist.py`, `prayog/cli.py`, `tests/__init__.py`, `tests/codes.py`, `tests/test_checker.py`, `tests/test_command.py`.

## Questions

1. The trial brief used `BRF-M05` for size and `BRF-J01` for the measure judgement. Those ids were kept for the same rules. New brief rules took `BRF-M06` onward and `BRF-J02` onward. `PRD-M09` was left unused after Assumptions left the PRD. The new `min-items` rules are `BRF-M17`, `PRD-M19` and `PRD-M20`.

## Learned

- Command: refusal codes need a home on the exception, or tests cannot name them.
- Format: `min-items` on an absent optional section must stay silent, or a missing Expectations section fires two codes.
- Format: `min-items` counts items when the section has an `item_id`, so a plain bullet cannot stand in for A-01 or a requirement.
- Format: a judgement case must keep every mechanical field valid, including a number in an example.
- Reader: a repeated section or field must not hide the first one, or a finding is lost.
- Context: the test bases hold a `context/` folder of papers. Phase 0 does not check them, because the context format arrives in phase 1.
