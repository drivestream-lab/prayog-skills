# scratch.1 evidence

## Agreement

The person agreed the PRD and the build plan on 24 December 2026. The lead said phase 0 was through at `fbe6e608`. This branch was cut from `origin/feature/v4-scratch` at `712e5811`, the tip after PR 260 merged, not from the merge commit. The lead settled PRD Q-02, Q-05 and Q-06 in decision 040. The person still owes the constitution load of 0.A6, the peela cleanup, and the intake and context for the walk.

## Built

The three skills were written from the PRD and the formats. rc.9.2 was read only for the readiness comparison, from a separate checkout of that tag.

| Id | State |
| --- | --- |
| PF-01 | Done: `checklist prd --all` lists every PRD attribute, and a skill test fails if an attribute id appears in a skill |
| PF-05 | Done: each path lives in its format; command code names no paper path; with an approved brief, `next` names the PRD output |
| PF-08 | Done: a brief with no appetite is a finding; T3 review-paper caught `brief-appetite-too-small` 5 of 5 |
| CM-06 | Done for this phase: the command accepts `check`, `checklist`, `next`, `record` and `mount` only |
| CM-08 | Done: `next` names the skill, role, inputs and output from the formats and the headers in this checkout |
| CM-09 | Done: `record` is the only writer of the item record and the run record |
| CM-14 | Done: two runs write two files; a test covers that |
| CM-15 | Done: a test fails if a command module names a paper or a skill |
| FL-09 | Done: flow keys live in the formats; `next` reads them |
| EX-04 | Done: after two rounds `next` offers nothing; after `record --override` it offers one more round |
| EX-05 | Done: one person as the only writer and the only approver is refused as `bad-programme-file`; a team of two passes |
| O-8 | First report: run records hold questions, answered-from-context and overrides. The chain runs did not produce a complete set of those records |
| SK-01 | Done: `skills-ref` 0.1.1, run from a virtual environment outside this repo, printed Valid for shape-item, write-requirements and review-paper |
| SK-02 | Done: a test fails if a skill names a path, an attribute id, a server or `gh` |
| SK-03 | Done: each skill is at most 120 lines |
| SK-04 | Done: each skill tells the run to end with `outcome:` and one of the four words |
| SK-05 | Done in the skill text: a writer runs `check` before handing over. T3 chain writers did hand over papers that passed `check` |
| SK-06 | Done: `next` names the paper, the papers its header names, and the context as the inputs of a review |
| SK-07 | Done on the planted cases of this phase: review-paper caught 68 of 70 over 5 runs, clean 10 of 10. Held-back clean PRD did not pass; see Tests |
| SK-08 | Done for this phase: shape-item, write-requirements and review-paper exist, with planted cases |
| FL-01 | Done for brief and PRD: the formats place those two papers first. Later papers wait for later phases |
| O-2 | First measure: review rounds are in the review header and the run record. The walk measures the peela item |
| O-3 | First measure: the run record has `answered_from_context`. The walk counts the peela questions |
| O-4 | First measure: the T3 table below |
| O-6 | First measure: each format has a size limit, and `check` enforces it |
| CX-01 | Done: `formats/context.toml`; a fact with no source or no date fails `check` |
| CX-02 | Done as a judgement: review-paper is told to raise a question the brief or the context already answers. The planted case `prd-asks-known-answer` was caught 4 of 5 |
| CX-03 | Done: a question with no recommendation or with one option fails `check` |
| CX-04 | Done: a draft with unanswered questions makes `next` report waiting; a draft need not pass `check` |
| CX-05 | Done in the writer skill text. The walk checks the peela PRD |
| CX-06 | Done in the writer skill text. The walk checks for a context PR |
| EX-03 | Done for rounds: `[limits] review_rounds` stops a third round |
| AP-01 | Done by the branch rule in `docs/programme-needs.md`. The walk sets that rule |
| AP-02 | Done by the same branch rule: one approving review by someone other than the author |
| MS-02 | Done: `evals/score.py` prints caught, missed, false-alarm or clean-pass |
| MS-03 | Done: the run record carries the five signals of PRD section 6.4 |
| MS-04 | Done: this repo's test workflow fails a PR that changes `skills/` or `formats/` without changing `evals/` |
| MS-05 | Done: held-back cases live under `evals/held/` and were run once at the end |
| MT-01 | Done: mounting with role meta gives the layout, and a fresh clone can run `.prayog/bin/prayog` |
| MT-02 | Done: mounting twice leaves papers untouched; mount does not commit |
| MT-03 | Done: a hand edit of a mounted file makes `mount --check` exit 1 and name the file |
| MT-04 | Done: a ship test fails if a shipped folder holds a file `release.json` lacks |
| MT-05 | Done for the documents and the tests. The peela walk is the person's line |
| MT-06 | Done: a test searches shipped files for an installer name |
| VR-01 | Done: this phase created no tag, and the rc.9.2 tag was not moved |
| DC-01 | Done: the documents of PRD section 10 exist |
| DC-02 | Done: `docs/commands.md` and `docs/formats.md` are generated, and a test fails when a copy is stale |
| DC-03 | Done: every example in `docs/mounting.md` is run by the tests |
| DC-04 | Done: decisions 001 to 042 stand. This phase added no new decision file |

Step 1.0 closed the four notes of the phase 0 review: `brief-appetite-too-small` plants one fault; rule settings are validated when a format is loaded; the command list and the launcher are tested by running them; tests cover `home`, `per` and `keeps`, indented field lines, and each header field of the brief and the review.

The PRD context table became a pointer to `formats/context.toml`, as step 1.1 asks.

T3 of shape-item asked questions. `check` refused a brief that held an Open questions section the format did not define. The brief format then gained that section, with the same fields as the PRD, and five planted cases: `brief-question-bad-id`, `brief-question-no-recommendation`, `brief-question-one-option`, `brief-questions-no-item` and `brief-approved-question-unanswered`. Decision 018 already places a question in the paper.

Chain T3 showed `next` offering the writer again after every must-fix finding was marked fixed, because the review verdict was still send-back. `next` now treats a review as open only when a must-fix finding is open, or when a send-back review has no findings section. `tests/test_next.py` has `test_fixed_findings_offer_the_review_again`.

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
test_unreadable_context_file_is_refused (tests.test_checker.RefusesWhenBlind.test_unreadable_context_file_is_refused) ... ok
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
test_an_indented_line_continues_a_field (tests.test_checker.ReviewFindings.test_an_indented_line_continues_a_field) ... ok
test_an_option_letter_in_prose_is_not_counted (tests.test_checker.ReviewFindings.test_an_option_letter_in_prose_is_not_counted) ... ok
test_an_unknown_format_key_is_refused (tests.test_checker.ReviewFindings.test_an_unknown_format_key_is_refused) ... ok
test_an_unknown_section_is_refused_and_names_every_title (tests.test_checker.ReviewFindings.test_an_unknown_section_is_refused_and_names_every_title) ... ok
test_appetite_without_an_item_is_a_finding (tests.test_checker.ReviewFindings.test_appetite_without_an_item_is_a_finding) ... ok
test_approved_question_as_prose_is_a_finding (tests.test_checker.ReviewFindings.test_approved_question_as_prose_is_a_finding) ... ok
test_each_brief_header_field_is_required (tests.test_checker.ReviewFindings.test_each_brief_header_field_is_required) ... ok
test_each_prd_header_field_is_required (tests.test_checker.ReviewFindings.test_each_prd_header_field_is_required) ... ok
test_each_review_header_field_is_required (tests.test_checker.ReviewFindings.test_each_review_header_field_is_required) ... ok
test_expectations_as_a_plain_bullet_is_a_finding (tests.test_checker.ReviewFindings.test_expectations_as_a_plain_bullet_is_a_finding) ... ok
test_header_vocab_values_must_be_a_list (tests.test_checker.ReviewFindings.test_header_vocab_values_must_be_a_list) ... ok
test_home_per_and_keeps_must_be_allowed_values (tests.test_checker.ReviewFindings.test_home_per_and_keeps_must_be_allowed_values) ... ok
test_more_than_four_options_is_a_finding (tests.test_checker.ReviewFindings.test_more_than_four_options_is_a_finding) ... ok
test_out_of_scope_matches_whole_ids (tests.test_checker.ReviewFindings.test_out_of_scope_matches_whole_ids) ... ok
test_repeated_item_ids_are_a_finding (tests.test_checker.ReviewFindings.test_repeated_item_ids_are_a_finding) ... ok
test_requirements_as_prose_is_a_finding (tests.test_checker.ReviewFindings.test_requirements_as_prose_is_a_finding) ... ok
test_risks_as_a_plain_bullet_is_a_finding (tests.test_checker.ReviewFindings.test_risks_as_a_plain_bullet_is_a_finding) ... ok
test_section_fields_as_text_are_refused (tests.test_checker.ReviewFindings.test_section_fields_as_text_are_refused) ... ok
test_the_appetite_case_keeps_the_central_limit (tests.test_checker.ReviewFindings.test_the_appetite_case_keeps_the_central_limit) ... ok
test_word_count_does_not_include_the_header (tests.test_checker.ReviewFindings.test_word_count_does_not_include_the_header) ... ok
test_no_network_module_is_imported (tests.test_command.BuiltInOnly.test_no_network_module_is_imported) ... ok
test_only_built_in_modules_are_imported (tests.test_command.BuiltInOnly.test_only_built_in_modules_are_imported) ... ok
test_accepted_commands_are_exactly_the_phase_list (tests.test_command.CommandList.test_accepted_commands_are_exactly_the_phase_list) ... ok
test_code_contains_no_paper_or_skill_name (tests.test_command.CommandList.test_code_contains_no_paper_or_skill_name) ... ok
test_code_contains_no_paper_path (tests.test_command.CommandList.test_code_contains_no_paper_path) ... ok
test_one_module_per_command (tests.test_command.CommandList.test_one_module_per_command) ... ok
test_phase_0_accepts_check_and_checklist_only (tests.test_command.CommandList.test_phase_0_accepts_check_and_checklist_only) ... ok
test_the_launcher_refuses_python_older_than_3_11 (tests.test_command.CommandList.test_the_launcher_refuses_python_older_than_3_11) ... ok
test_the_launcher_runs_check (tests.test_command.CommandList.test_the_launcher_runs_check) ... ok
test_claude_and_agents_hold_the_pointer (tests.test_command.ThreeDoors.test_claude_and_agents_hold_the_pointer) ... ok
test_cursor_copy_equals_the_constitution (tests.test_command.ThreeDoors.test_cursor_copy_equals_the_constitution) ... ok
test_commands_copy_is_current (tests.test_docs.GeneratedDocs.test_commands_copy_is_current) ... ok
test_formats_copy_is_current (tests.test_docs.GeneratedDocs.test_formats_copy_is_current) ... ok
test_every_example_in_mounting_runs (tests.test_docs.MountingExamples.test_every_example_in_mounting_runs) ... ok
test_programme_needs_states_the_branch_rule (tests.test_docs.NeededDocs.test_programme_needs_states_the_branch_rule) ... ok
test_the_phase_1_documents_exist (tests.test_docs.NeededDocs.test_the_phase_1_documents_exist) ... ok
test_a_format_change_without_evals_fails (tests.test_evals_rule.EvalsRule.test_a_format_change_without_evals_fails) ... ok
test_a_skill_change_with_evals_passes (tests.test_evals_rule.EvalsRule.test_a_skill_change_with_evals_passes) ... ok
test_a_skill_change_without_evals_fails (tests.test_evals_rule.EvalsRule.test_a_skill_change_without_evals_fails) ... ok
test_an_unrelated_change_passes (tests.test_evals_rule.EvalsRule.test_an_unrelated_change_passes) ... ok
test_each_held_case_passes_the_command_clean (tests.test_held.HeldCases.test_each_held_case_passes_the_command_clean) ... ok
test_held_cases_exist (tests.test_held.HeldCases.test_held_cases_exist) ... ok
test_a_hand_edit_is_caught (tests.test_mount.MountByRole.test_a_hand_edit_is_caught) ... ok
test_a_paper_is_never_touched (tests.test_mount.MountByRole.test_a_paper_is_never_touched) ... ok
test_dry_run_writes_nothing (tests.test_mount.MountByRole.test_dry_run_writes_nothing) ... ok
test_meta_layout_and_the_launcher_runs (tests.test_mount.MountByRole.test_meta_layout_and_the_launcher_runs) ... ok
test_mount_does_not_commit (tests.test_mount.MountByRole.test_mount_does_not_commit) ... ok
test_mounting_twice_changes_nothing (tests.test_mount.MountByRole.test_mounting_twice_changes_nothing) ... ok
test_service_role_has_no_programme_file (tests.test_mount.MountByRole.test_service_role_has_no_programme_file) ... ok
test_skills_dir_is_honoured (tests.test_mount.MountByRole.test_skills_dir_is_honoured) ... ok
test_a_draft_waiting_for_answers (tests.test_next.NextStates.test_a_draft_waiting_for_answers) ... ok
test_a_paper_in_review_offers_its_review (tests.test_next.NextStates.test_a_paper_in_review_offers_its_review) ... ok
test_a_standing_paper_in_review_is_asked_by_path (tests.test_next.NextStates.test_a_standing_paper_in_review_is_asked_by_path) ... ok
test_approved_brief_and_no_prd_offers_the_prd_writer (tests.test_next.NextStates.test_approved_brief_and_no_prd_offers_the_prd_writer) ... ok
test_findings_offer_the_writer_again (tests.test_next.NextStates.test_findings_offer_the_writer_again) ... ok
test_fixed_findings_offer_the_review_again (tests.test_next.NextStates.test_fixed_findings_offer_the_review_again) ... ok
test_intake_without_a_brief_offers_the_first_writer (tests.test_next.NextStates.test_intake_without_a_brief_offers_the_first_writer) ... ok
test_one_person_as_writer_and_approver_is_refused (tests.test_next.NextStates.test_one_person_as_writer_and_approver_is_refused) ... ok
test_two_rounds_used_stops_the_item (tests.test_next.NextStates.test_two_rounds_used_stops_the_item) ... ok
test_a_team_of_two_passes (tests.test_programme_file.ProgrammeFile.test_a_team_of_two_passes) ... ok
test_next_refuses_the_one_person_table (tests.test_programme_file.ProgrammeFile.test_next_refuses_the_one_person_table) ... ok
test_one_person_as_only_writer_and_approver_is_refused (tests.test_programme_file.ProgrammeFile.test_one_person_as_only_writer_and_approver_is_refused) ... ok
test_override_lets_next_offer_one_more_round (tests.test_record.RecordWrites.test_override_lets_next_offer_one_more_round) ... ok
test_record_writes_a_run_and_the_item_file (tests.test_record.RecordWrites.test_record_writes_a_run_and_the_item_file) ... ok
test_two_runs_write_two_files (tests.test_record.RecordWrites.test_two_runs_write_two_files) ... ok
test_listed_files_exist (tests.test_ship.ShipList.test_listed_files_exist) ... ok
test_no_shipped_file_names_an_installer (tests.test_ship.ShipList.test_no_shipped_file_names_an_installer) ... ok
test_shipped_folders_hold_only_listed_files (tests.test_ship.ShipList.test_shipped_folders_hold_only_listed_files) ... ok
test_the_list_names_nothing_from_tests_evals_or_docs (tests.test_ship.ShipList.test_the_list_names_nothing_from_tests_evals_or_docs) ... ok
test_each_skill_is_at_most_120_lines (tests.test_skills.SkillRules.test_each_skill_is_at_most_120_lines) ... ok
test_each_skill_says_how_to_end_and_holds_no_fixed_outcome (tests.test_skills.SkillRules.test_each_skill_says_how_to_end_and_holds_no_fixed_outcome) ... ok
test_every_named_command_is_accepted (tests.test_skills.SkillRules.test_every_named_command_is_accepted) ... ok
test_every_skill_asks_next_and_calls_record (tests.test_skills.SkillRules.test_every_skill_asks_next_and_calls_record) ... ok
test_folder_name_matches_the_header_name (tests.test_skills.SkillRules.test_folder_name_matches_the_header_name) ... ok
test_no_path_attribute_server_or_gh (tests.test_skills.SkillRules.test_no_path_attribute_server_or_gh) ... ok
test_writers_ask_the_full_checklist (tests.test_skills.SkillRules.test_writers_ask_the_full_checklist) ... ok
test_the_three_phase_1_skills_are_there (tests.test_skills.SkillsExist.test_the_three_phase_1_skills_are_there) ... ok

----------------------------------------------------------------------
Ran 116 tests in 51.947s

OK
```

The same command also printed usage text from tests that call a command with `-h`. That text is not a failure.

T2: 85 planted cases in `evals/brief`, `evals/prd`, `evals/review` and `evals/context`. Each case gives exactly its own code. Judgement cases and the clean bases give none. Six held-back cases pass the command clean.

T3 used Cursor unattended: `cursor-agent -p --trust --force`. The primary model was `grok-4.7-high`. The extra pass used `cursor-grok-4.6-high`. Each run was a fresh session. `cursor-agent` often wrote the paper and then did not exit; the runner scored when the file was stable and then stopped the process. The session that built and tuned the skills did not run T3.

review-paper, primary, 5 runs each. caught / missed / false-alarm / clean-pass:

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| brief-appetite-too-small | caught | caught | caught | caught | caught |
| brief-measure-unreadable | caught | caught | caught | caught | caught |
| brief-no-evidence | caught | caught | caught | caught | caught |
| brief-no-why-now | caught | caught | caught | caught | caught |
| brief-out-of-scope-no-why | caught | caught | caught | caught | caught |
| brief-states-solution | caught | caught | caught | caught | caught |
| brief-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |
| prd-asks-known-answer | caught | missed | caught | caught | caught |
| prd-brief-risk-dropped | missed | caught | caught | caught | caught |
| prd-measure-changed | caught | caught | caught | caught | caught |
| prd-missing-party | caught | caught | caught | caught | caught |
| prd-scope-exceeded | caught | caught | caught | caught | caught |
| prd-states-solution | caught | caught | caught | caught | caught |
| prd-unconfirmed-as-fact | caught | caught | caught | caught | caught |
| prd-untestable-example | caught | caught | caught | caught | caught |
| prd-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |

Faults: 68 of 70 caught, 97 in 100. Clean: 10 of 10. No case missed 5 times. The bar is met.

review-paper, extra model, reported beside the primary. No separate pass mark.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| brief-appetite-too-small | caught | caught | caught | caught | caught |
| brief-measure-unreadable | caught | caught | caught | caught | caught |
| brief-no-evidence | caught | caught | caught | caught | caught |
| brief-no-why-now | caught | caught | caught | caught | caught |
| brief-out-of-scope-no-why | caught | caught | caught | caught | caught |
| brief-states-solution | caught | caught | caught | caught | caught |
| brief-clean | clean-pass | clean-pass | clean-pass | false-alarm | clean-pass |
| prd-asks-known-answer | caught | caught | caught | caught | caught |
| prd-brief-risk-dropped | caught | caught | caught | caught | caught |
| prd-measure-changed | caught | caught | caught | caught | caught |
| prd-missing-party | caught | caught | caught | caught | caught |
| prd-scope-exceeded | caught | caught | caught | caught | caught |
| prd-states-solution | caught | caught | caught | caught | caught |
| prd-unconfirmed-as-fact | caught | caught | caught | caught | caught |
| prd-untestable-example | caught | caught | caught | caught | caught |
| prd-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |

Faults: 70 of 70. Clean: 9 of 10. Extra brief-clean run 4 wrote no review; the agent log was empty. `score.py` counted that unreadable review as a false alarm. It is a failed run.

shape-item, primary model, scored by `evals/score_shape.py` after the scorer looked up sections by the titles the paper reader stores. The runner had printed some misses while the scorer still looked up format keys. The table below is the rescore of the saved briefs.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| shape-appetite-too-small | caught | caught | caught | caught | caught |
| shape-measure-unreadable | caught | caught | caught | caught | caught |
| shape-no-evidence | caught | caught | missed | caught | caught |
| shape-no-why-now | caught | caught | caught | caught | caught |
| shape-out-of-scope-no-why | caught | caught | caught | caught | caught |
| shape-states-solution | caught | caught | caught | caught | caught |
| shape-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |

Faults: 29 of 30. Clean: 5 of 5. No case missed 5 times. The miss kept "annoying" as fact and handed the brief over in review. The bar is met.

Held-back cases, once, after tuning stopped. The cases were not read while a skill was being fixed.

| Case | Score |
| --- | --- |
| brief-held-clean | clean-pass |
| brief-held-no-evidence | caught |
| brief-held-solution | caught |
| prd-held-missing-party | caught |
| prd-held-solution | caught |
| prd-held-clean | false-alarm |

Faults: 4 of 4, which is at least 3 in 4. The clean PRD was sent back. The review named a missing party on one requirement and a borrowing limit it judged outside the brief. The held cases were not changed after that run.

Chain, three times, started only from `next`, on the made-up item. The runner added one intake sentence the first chain attempt had shown write-requirements asking: a booking not confirmed 15 minutes after it starts is released. After a pass review, `next` offers nothing; the writer still has to propose `approved`. The runner stood in for that writer step and then called `record`. No other paper text was edited by the runner.

The first chain attempt, before the `next` findings fix, is not the result below. After the fix the chain was run again.

| Run | PRD `check` | Brief | PRD | Skill runs | Run files | What happened |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | not written | draft, waiting | none | 3 | 1 | Review sent the brief back: appetite 6 weeks, two must measures judged over 8 weeks. shape-item asked Q-01. `next` waited for an answer. The runner does not answer a sponsor |
| 2 | pass | approved | approved | 4 | 4 | Both reviews passed in round 1. Run files are two shape-item and two write-requirements. The two later files are the runner's approved proposal. review-paper wrote no run file |
| 3 | pass | approved | approved | 4 | 3 | Both reviews passed in round 1. Run files are two shape-item and one write-requirements. review-paper wrote no run file. The approved proposal for the PRD left no run file |

1.A3 is not met. Two runs reached an approved PRD that passed `check`. One run stopped at a question. No run wrote one run record per skill run. review-paper did not call `record` in these chain runs.

rc.9.2 readiness, from a separate checkout of the rc.9.2 tag, on equivalent planted faults of INIT-FX-030 candidate 1. Reported side by side. No pass mark. The clean candidate was already handover no, with many material FAIL rows, so catch and miss are not the same measure as v4 review-paper. Lint from the copied tree failed; the readiness reports were still written. Planted quotes that the reports named include "The field feels fair", Redis, 90%, a proxy confirmation, OPQ-01, and a dropped ASM-01.

| v4 case | rc.9.2 report | Named the planted fault |
| --- | --- | --- |
| prd-clean | handover no | the clean candidate already failed many rows |
| prd-untestable-example | handover no | "The field feels fair" |
| prd-states-solution | handover no | Redis in a requirement |
| prd-missing-party | handover no | actors line left out the second person |
| prd-measure-changed | handover no | 90% against the outline 15% |
| prd-unconfirmed-as-fact | handover no | confirmed by the agent reading the page |
| prd-asks-known-answer | handover no | OPQ-01 |
| prd-brief-risk-dropped | handover no | ASM-01 dropped from the assumptions table |

Agent Skills validator, step 1.11, outside the suite:

```
skills/shape-item Valid
skills/write-requirements Valid
skills/review-paper Valid
```

## Not run

T4 was not run. The peela walk is the person's, and this line stops before it. The check workflow was not run on GitHub; the plan places that first run in the walk. Constitution load in Cursor and Claude Code, line 0.A6, was not run; that line is the person's. Python 3.11 and 3.13 were not on this machine. `no-repo` has no test yet: the plan places it in step 2.2. The chain runner did not answer Q-01, so chain run 1 was not continued after the wait.

## Exit

| Line | State | Proof |
| --- | --- | --- |
| 1.A1 | Met | Suite output above |
| 1.A2 | Not met | review-paper 68 of 70, clean 10 of 10; shape-item 29 of 30, clean 5 of 5; held-back faults 4 of 4; held-back clean PRD was sent back |
| 1.A3 | Not met | Chain table above: run 1 waited for an answer; runs 2 and 3 lack one run record per skill run |
| 1.A4 | Not met yet | Person walks peela |
| 1.A5 | Not met yet | Person walks peela |
| 1.A6 | Not met yet | Person walks peela |
| 1.A7 | Not met yet | Person walks peela |
| 1.A8 | Met for the builder's lines | Built section above |
| 1.A9 | For the reviewer | |
| 1.A10 | For the reviewer | |

The phase is not merged and not tagged.

## Questions

1. The brief format now holds Open questions, because shape-item asked and `check` refused the unknown section. PF-08 lists six things a brief answers and does not name that section. Options: keep the section, as decision 018 already requires questions to live in the paper; or take questions out of the brief and leave them only on the PRD. Recommendation: keep the section.

2. After a pass review, `next` offers nothing, and the writer still has to propose `approved`. The chain runner stood in for that step. Options: leave it as AP-01 describes; or have `next` name that writer step. Recommendation: leave it, and say so in the walk notes.

3. PRD section 9 does not name `prayog/programme.py`, `prayog/steps.py` or `evals/score_shape.py`. Options: add those names to the tree; or fold the helpers into the command modules. Recommendation: name the helpers in the tree in a later docs change, without moving the rules.

## Learned

- Format: a writer that asks needs an Open questions section on that paper, or `check` refuses the draft as an unknown section.
- Command: a send-back verdict with every must-fix finding marked fixed is not an open send-back. `next` must offer the review again.
- Command: `next` does not offer the writer's `approved` proposal after a pass review. A chain runner that stops at `next` never reaches approved unless something stands in for that writer.
- Skill: review-paper can pass a brief whose appetite is 6 weeks and whose must measures are judged over 8 weeks, and it can send the same conflict back. The chain saw both.
- Skill: review-paper in the chain runs wrote the review and did not call `record`. The skill text already asks for that call.
- Skill: after a send-back on appetite, shape-item may ask the sponsor instead of rewriting the brief from the intake.
- Scorer: the paper reader keys sections by title, so a scorer that looks up format keys marks a real catch as a miss.
- Test: T3 of a skill is a fresh session. The builder's session does not run it.
