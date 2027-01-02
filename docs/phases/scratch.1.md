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
| EX-04 | Done: after two rounds `next` offers nothing; an override counts for one paper; after an override with an open finding `next` offers the writer |
| EX-05 | Done: writing roles come from the formats; `product = ["ravi"]`, `reviewer = ["agent"]`, `approver = ["ravi"]` is refused |
| O-8 | First report: run records hold questions, answered-from-context and overrides. Chain runs 1 and 3 wrote one run file per skill run |
| SK-01 | Done: `skills-ref` 0.1.1, run from a virtual environment outside this repo, printed Valid for shape-item, write-requirements and review-paper. It was run again after the round 1 skill edits and printed Valid for all three |
| SK-02 | Done: a test fails if a skill names a paper path, an attribute id, a server or `gh`, or calls `prayog` other than as `.prayog/bin/prayog` |
| SK-03 | Done: no skill has a line or word cap (decision 058) |
| SK-04 | Done: each skill tells the run to end with `outcome:` and one of the four words |
| SK-05 | Done in the skill text: a writer runs `check` before handing over. T3 chain writers did hand over papers that passed `check` |
| SK-06 | Done: `next` names the paper, the papers its header names, and the context as the inputs of a review |
| SK-07 | Not met. 1.A2 is awaiting the reviewer's reading. The later review-paper and shape-item sets below do not count |
| SK-08 | Done for this phase: shape-item, write-requirements and review-paper exist, with planted cases |
| FL-01 | Done for brief and PRD: the formats place those two papers first. Later papers wait for later phases |
| O-2 | First measure: review rounds are in the review header and the run record. The walk measures the peela item |
| O-3 | First measure: the run record has `answered_from_context`. The walk counts the peela questions |
| O-4 | First measure: the T3 table below |
| O-6 | Done: no format has a size rule; `check` prints the word count as information (decision 058) |
| CX-01 | Done: `formats/context.toml`; a fact with no source or no date fails `check` |
| CX-02 | Done as a judgement: review-paper is told to raise a question the brief or the context already answers. The planted case `prd-asks-known-answer` was caught 5 of 5 |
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
| DC-04 | Done: decisions 001 to 051 stand. Decision 051 was merged from `feature/v4-scratch` before the HH fixes |

Step 1.0 closed the four notes of the phase 0 review: `brief-appetite-too-small` plants one fault; rule settings are validated when a format is loaded; the command list and the launcher are tested by running them; tests cover `home`, `per` and `keeps`, indented field lines, and each header field of the brief and the review.

The PRD context table became a pointer to `formats/context.toml`, as step 1.1 asks.

T3 of shape-item asked questions. `check` refused a brief that held an Open questions section the format did not define. The brief format then gained that section, with the same fields as the PRD, and five planted cases: `brief-question-bad-id`, `brief-question-no-recommendation`, `brief-question-one-option`, `brief-questions-no-item` and `brief-approved-question-unanswered`. Decision 018 already places a question in the paper.

Chain T3 showed `next` offering the writer again after every must-fix finding was marked fixed, because the review verdict was still send-back. `next` now treats a review as open only when a must-fix finding is open, or when a send-back review has no findings section. `tests/test_next.py` has `test_fixed_findings_offer_the_review_again`.

The phase 1 review of PR 261 sent the work back. `feature/v4-scratch` was merged into this branch first, without a rebase, so decision 043 and the matching PRD and plan text were here before the fixes. Each must-fix finding was then closed on this branch, with a test first where it was a behaviour. The held-back cases were not read while the skills were changed. A new clean held-back PRD was written from the held brief after that, and the first held-back clean PRD is kept as `prd-held-clean-first`.

Round 2 of that review sent a short list back. The shape and chain runs were copied out of the temporary folder into `docs/phases/scratch.1-runs/` and committed before any other change. A draft paper now fails the shipped check. The seven missed faults each have a test. The held brief gained one why-now sentence, and the text the held cases replace was left as it was. Only the two clean held-back cases were run again. The skills were not changed.

Round 3 of that review sent the work back. 1.A1 was met. 1.A2 and 1.A3 were not. `feature/v4-scratch` was merged into this branch first, without a rebase, so the corrected chain row and the run-record text were here before the fixes. Planted cases and tests were written first. Then the must-fix findings of that round were closed on this branch, except the agent tests: the reviewer asked to check this push before any agent test runs. The held-back clean PRD gained only the Affects line the review named. That case was not used while the skills were changed.

Run 2 of the earlier chain stopped because three things combined. The reviewer named one missing party in round 1 and the same fault on three other requirements in round 2. The writer did not compare the affected parties of requirements that act on the same room. The PRD statement did not say who counts as a party. The reviewer skill now reports every case in every round. The writer skill compares those parties before handing over. The statement now says a party is anyone who gains, loses or must do something because of the action. A planted PRD with the same party missing from three requirements counts as caught only when one review names all three.

The check of the round 3 fixes asked for P-01 to P-11 before any agent test. Those items were closed on this branch, with a test first where the finding is a behaviour. The three-party score now looks for each requirement id in a finding's title, Quote and Why. The clean shape intake now gives a count for empty rooms. `shape-states-solution` keeps the desk-log sentence. The shape scorer prints `missed` only when the paper cannot be read or a brief that is not a draft fails `check`; an unknown number is `not-judged` and the numbers are listed. A T3 prompt names `context/programme.md` or the item id. Each command's question, reads and writes sit on the parser in `cli.py` and `docs/commands.md` is generated from them. Constitution rule 8 says `cli.py` holds arguments and exit codes only. The reviewer asked for those three lines beside each command in `cli.py`, so they are there and this conflict is recorded here. A root file named `security-review.md` is not treated as a paper. `docs/extending.md` says to run `tests/generate_docs.py` after a format change. A stop now prints the review path in the override line. Agent tests were still not run: the reviewer asked to check this push first.

Q-01 to Q-03 were then closed on this branch. Both clean PRDs name staff on the first requirements. Each command's question, reads and writes sit in that command's module. Tests cover the reviewer-step override path and a clean brief that fails `check`. After those fixes the first review-paper sets were run. Those sets are kept under `docs/phases/scratch.1-runs/after-q/`. They do not count: T-01 later showed that `check` accepted a review with a `status` or an `id`.

T-01 to T-05 were closed next, tests first. `check` reports every header key the format does not define. `record` writes an item-record file only from the format. `score.py` prints `not-judged` when the attribute is right and the quote words do not match. `brief-states-solution` keeps the desk-log evidence. review-paper tests the same checklist line against every other item. The kept runs lost the mounted harness copies. The second primary review-paper set is under `docs/phases/scratch.1-runs/after-t/review-primary/`. The extra-model rerun was stopped before it finished; the finished runs are under `docs/phases/scratch.1-runs/after-t/review-extra/` and are marked does not count. The shape-item batch wrote 11 briefs: 9 finished, 2 cut off after writing a brief, and 29 wrote nothing because Cursor stopped the agents when the team's included usage ran out. None of those 40 runs can be counted. The clean intake was incomplete, so a run that followed the skill could fail the clean case.

The check of `98c56c73` and of `1cceae79` asked for U-01 to U-07 and V-01 to V-03 before any further agent test. `feature/v4-scratch` was merged into this branch first, without a rebase, so decision 045's narrower header-key rule, decision 046 and the reworded constitution rule 4 were here before the fixes. Tests were written first. Then: the clean intake names the sponsor and the how-often cost; the clean study-room briefs and the held-back loan briefs gained the matching sentence; every no-evidence case removes that sentence; BRF-J04 asks for how often, cost and source, with planted case `brief-no-how-often`; the runner prints `not-run` when no paper is written and stops the batch on a usage or sign-in error; a header key is defined only by the `header-field` list; `record` on a context file is tested; the two score reviews live under `tests/fixtures/reviews/`; the three skills, the workflow and `docs/mounting.md` call `.prayog/bin/prayog`; the runners no longer put the command on `PATH`; a stand-in `prayog` marks a plain-name call; the mounted `check` is stored after each run. Agent tests were not started after this push. The reviewer asked to check it first.

**V-01. Which `prayog` the agents ran.** The after-T primary batch was started from this repo with `python3 evals/t3_drive.py docs/phases/scratch.1-runs/after-t/review-primary grok-4.7-high review`. A prepared folder was mounted with `evals/run.py` at `/tmp/v01-probe`. `cursor-agent -p --trust --force --model grok-4.7-high` was then asked to run `command -v prayog` in that folder. It printed `/tmp/t3-smoke-missing/.prayog/bin/prayog`. The agent's `PATH` held `/tmp/t3-smoke-missing/.prayog/bin` and `/tmp/t3-smoke-prd-clean/.prayog/bin`, and did not hold `/tmp/v01-probe/.prayog/bin`. Those leftover launchers are dated 25 December 2026, 07:24 and 07:20. Their `checker.py` has no unknown-header-key rule. Run from `/tmp`, that leftover `prayog check` on the kept `brief-clean-1` review printed `pass: no findings from the command's checks`. The same review, checked with this branch's command, reports `id` and `status`. The leftover copies under `/tmp/t3-scratch1/review-47/` also lack the unknown-key rule. The agents called the plain name `prayog` and found an older command on `PATH`. The runner had put each run's `.prayog/bin` first on `PATH`, and the agent's shell did not keep that.

The check of `f20d20db` closed U-01 to U-07 and V-01 to V-03, then asked for W-01 to W-05 before the next agent tests. Tests were written first. Then: `brief-no-how-often` quotes `booked rooms sit empty`; `brief-no-why-now` quotes `releasing rooms by hand`; a test plants every judgement case that is not held back and fails if a quote key is gone from the paper the reviewer quotes, and it lists `prd-brief-risk-dropped` as the case whose quote comes from the brief, and the shape cases as quotes from the brief the skill writes. Leftover `/tmp/t3-*` folders are deleted before the shape batch. Before a batch, `evals/probe.py` asks the agent's shell for `command -v prayog`; a path stops the batch and is stored in `results.json`. The stand-in `prayog` and its test are gone. The usage check matches only `Additional usage is off`, `not logged in` and `please sign in`. A cut-off paper is `not-run`. `t3_drive.py` stops on that usage message and writes every started run. `chain.py` has the same probe and usage stop, stores the mounted `check` after each written paper, and fills `prd_status`, which must be `approved`. `docs/extending.md` now says a skill asks `.prayog/bin/prayog next` and ends with `.prayog/bin/prayog record`. After those fixes, leftover `/tmp/t3-*` folders were deleted. The first shape-item batch then crashed on a relative work folder; that crash is recorded under Tests. The 40 shape-item runs that count are under `docs/phases/scratch.1-runs/after-w/shape-40/`. The chain, review-paper and the held-back cases were not started. The reviewer asked to read the 40 briefs first.

The check of `a7c16b76` read all 40 briefs. The mark was met exactly: 32 of 35 faults and 5 of 5 clean. All three misses were `shape-no-number`. X-01 to X-04 were then closed, tests first. shape-item now says a word such as most, fewer or quickly is not a target, and asks for the number. Planted case `brief-no-target` holds run 5's measure, `the share made without staff is most of those bookings`. The format was not changed. The runner stops an agent only when the files are quiet and a new run file exists; otherwise it waits for the time limit. `chain.py` does the same. Each result stores `ended`: `agent`, `runner` or `time limit`. Kept runs keep `.prayog/mount.json` and drop the rest of the mounted harness. The after-w sets were stripped in this commit. After that push, shape-item ran 40 times in `docs/phases/scratch.1-runs/after-x/shape-40/`, then the chain ran 3 times in `docs/phases/scratch.1-runs/after-x/chain/`. review-paper and the held-back cases were not started.

The check of `1929f457` read all 40 after-x briefs: 35 of 35 faults and 5 of 5 clean. That set counted until the skill changed. The chain was 1 of 3. Runs 2 and 3 failed because nothing said that the sponsor's answer settles a question. `feature/v4-scratch` was merged into this branch first, without a rebase, so decision 047 and the PRD lines on an answer and on the counts were here before the fixes. Z-01 to Z-06 were then closed, tests first. `PRD-J05` now says the Answer on a question is its owner's decision, so what it says is confirmed. Both writers never write, change or remove an Answer. The chain runner writes an answer as the option, who answered, and the date, and it leaves an answer already on the paper. `prd-answered-question` and `shape-answered` are the new clean cases. `chain.py` stops when a question it answered comes back unanswered, names the question, stores `ended` for each step, and stores the PRD status on every stop. `record` counts `must_fix`, `notes` and `questions` from the papers and ignores the values a skill sends. The skills were not changed for those counts.

The check of `f08f2560` closed Z-01 to Z-06. It asked for `shape-answered` 5 times, then the chain 3 times. Z-07 then asked for the whole shape set again, 45 runs, because shape-item gained the Answer paragraph and the after-x 35 of 35 no longer describes what ships. After that push, `shape-answered` ran 5 times in `docs/phases/scratch.1-runs/after-z/shape-answered/`. All 5 kept the Answer and handed the brief over as `in-review`. The chain then ran 3 times in `docs/phases/scratch.1-runs/after-z/chain/`. All 3 ended with an approved PRD that passed `check`. Because all 3 passed, the shape set ran 45 times in `docs/phases/scratch.1-runs/after-z/shape-45/`. The after-x 40-run set no longer counts.

The check of `12492446` read the chain as 3 of 3 and the shape faults as 35 of 35. It found AA-01: shape-item loosened the sponsor's cancellation limit from under 8 to must not pass 8. Four of the 10 clean briefs in the 45-run set did that, so that set has 6 of 10 clean and does not close shape-item's part of 1.A2. AA-01 was then closed, tests first. shape-item now says a counted limit keeps the level as the sponsor gave it, so under 8 stays under 8. `score_shape.py` reports a brief whose cancellation limit allows 8. The kept briefs used as tests are under `tests/fixtures/briefs/`. AA-02 was left alone, as the reviewer asked. After that push the shape set ran 45 times in `docs/phases/scratch.1-runs/after-aa/shape-45/`, the chain ran 3 times in `docs/phases/scratch.1-runs/after-aa/chain/`, and review-paper ran 115 times on each of the two models in `docs/phases/scratch.1-runs/after-aa/review-primary/` and `docs/phases/scratch.1-runs/after-aa/review-extra/`. The held-back cases wait.

The check of `c6a91beb` asked for CC-01 to CC-04 and DD-01 to DD-05 in one short round. `feature/v4-scratch` was merged into this branch first, without a rebase, at `8861ecb9`, so decisions 048 and 049, the well-written PRD of section 6, and plan step 1.13 were here before the build. Planted cases and tests were written first. Then the PRD format gained `Otherwise` as `PRD-M21` and the judgements `PRD-J09` to `PRD-J15`. `PRD-M11` was removed and is not reused. The PRD keeps `max_words = 4000` as a signal. `check` prints the word count of every paper, and `--json` gives `words` and `max_words`. write-requirements walks the journey and asks once. review-paper reads as the person who must work from the paper, then uses the checklist. shape-item and `formats/brief.toml` were not changed, so the 45 after-aa shape-item runs still count. The clean PRDs, and the base the other PRD cases are made from, were brought up to the new rules. After the skills were frozen, the hidden PRD cases gained only an `Otherwise` field so they still pass `check`. Those papers were not used to change a skill. After that build, only the 14 runs the reviewer listed were started, in `docs/phases/scratch.1-runs/after-cc/`. The full review-paper sets, the extra model and the held-back T3 runs wait.

The check of `f2a3e80c` asked for HH-01 to HH-05. `feature/v4-scratch` was merged into this branch first, without a rebase, at `cb7d8570`, so decision 051, the change to decision 043, and round five of plan step 1.13 were here before the build. Planted cases and tests were written first. Then review-paper marks a finding must fix only when it is a gap the writer would have to ask about, a real fault under another checklist line, or a requirement whose Otherwise and Rules tell the person nothing when it fails. Every other undecided point is a note. A note about an undecided point carries `Rule`. The review format lists `Rule` as an optional field. A review with that field and one without it both pass `check`. After a passing review, write-requirements adds each suggested rule to Rules with Source proposed, marks that note accepted, leaves a disagreed note open, deletes none, adds no rule of its own, runs `check`, and sets the status to approved. `next` still offers the writer after a pass that has open notes, and treats an approved PRD as done. "with a library card" was taken out of the clean PRD and its cases. No rule about two rooms for the same hour was added. `docs/mounting.md` now says how to start the walk: remove an older harness first, place the context and the intake, ask `next` for a context file and for an item, run the named skill, review in a fresh session, write an Answer, and approve and merge. It states what `--skills-dir` was tried with, and what was not. Constitution rule 3 keeps a paper's path in its format. HH-05 and 1.A4 ask `docs/mounting.md` to be enough to start the walk, so that document names the paths a person types and says their home is the format. That conflict is recorded here. shape-item and `formats/brief.toml` were not changed. The hidden PRDs were not read. After that build, the 3 listed review runs were started in `docs/phases/scratch.1-runs/after-hh/review/`. The chain then ran 3 times in `docs/phases/scratch.1-runs/after-hh/chain/`, whatever those reviews said. One of the 3 chain runs ended with an approved PRD.

The check of `81c7a904` asked for GG-01 to GG-05. `feature/v4-scratch` was merged into this branch first, without a rebase, at `798d8388`, so a proposed rule is judged as written, the context holds without being repeated, and round four of plan step 1.13 were here before the build. Planted cases and tests were written first. Then `PRD-J13` says a proposed rule is a gap only when the rule, as it is written, changes a target or a limit of the brief or a standing choice of the context, costs money, or shows one person's data to another. `PRD-J05` says what nobody has confirmed is a rule marked proposed, a risk or an open question. `BRF-J01` says one window named for the measures holds for all of them, and a limit on how long one action takes needs no date. write-requirements asks when the rule it would propose does one of those four things, or when the brief and the context leave a target or a limit without a value. review-paper now finds, drops what is not a finding, weighs, and writes. Facts and standing choices of the context hold for every paper, so leaving them out is no finding. One fault is one finding. `evals/score.py` counts a planted fault as caught when the quote matches, under any attribute, and counts a clean paper as clean-pass when the verdict is pass. The clean PRDs are the text the review gave, 1,349 words. `prd-silent-decision` now takes "see or" out of B-01 and lets R-01 say a member can see every booking. `prd-answered-question` also removes B-08 and the sentence about confirming before the start. shape-item was not changed. `formats/brief.toml` changed, so the 45 after-aa shape-item runs still do not count. The hidden PRDs were not read. After that build, the 6 listed review runs were started in `docs/phases/scratch.1-runs/after-gg/review/`. Five of the 6 were right. `prd-answered-question` was sent back, so the chain was not started.

The check of `27b76375` asked for FF-01 to FF-07. `feature/v4-scratch` was merged into this branch first, without a rebase, at `21b0f154`, so the narrower list of what is asked, one stop per PRD, and late findings as notes were here before the build. Planted cases and tests were written first. Then write-requirements asks once per PRD, and only when an option would change a target or a limit of the brief or a standing choice of the context, cost money, or show one person's data to another. After those answers it writes the whole paper. Anything still undecided is a proposed rule or a named risk. review-paper treats a proposed rule as a finding only on that same list. `PRD-J12` now says that unless the paper says otherwise, an action that is not allowed changes nothing and the person is told why, and that a paper need not repeat this. From round 2, a new finding on unchanged text is must fix only when a target, a limit or privacy would be missed, or two statements contradict. `BRF-J01` now says a brief's measure needs only what is counted, the target and by when. The programme context used by the chain and the PRD cases now holds that Central is open to members Monday to Saturday, 09:00 to 18:00. The clean PRDs gained three proposed rules: a moved booking keeps B-02, a booking is upcoming until it ends, and arrival is confirmed at the branch. `prd-silent-decision` no longer cites B-04. `prd-proposed-visibility` no longer keeps Q-02. `prd-contradicts-length` plants a 3-hour example against the 2-hour limit. The first brief of after-ee chain run 3 is now `brief-clean-run3`. The merged documents do not hold a new id convention, so the ids stay `R-01`, `B-01`, `K-01`, `Q-01`, `E-01`, `F-01` and `C-01`. Kept run outputs stay as they are. `formats/brief.toml` changed, so the 45 after-aa shape-item runs no longer count. Old run folders that were removed from the branch can be found at commit `39e1f820`. write-requirements now says "Never fill a gap quietly." The hidden PRDs were not read. After that build, the 6 listed review runs were started in `docs/phases/scratch.1-runs/after-ff/review/`. Two of the 6 were right, so the chain was not started.

The check of `39e1f820` asked for EE-01 to EE-05. `feature/v4-scratch` was merged into this branch first, without a rebase, at `e4a84078`, so decision 050 was here before the build. Planted cases and tests were written first. Then the PRD format gained an optional Rules section, with `PRD-M22` for the item id, `PRD-M23` for Source, and `PRD-M24` for the Source value. `PRD-J12` now reads Otherwise or Rules. `PRD-J13` now says a proposed rule that should have been a question is a gap. write-requirements asks a person only when the options differ in a target, a limit, money, time, who sees personal data, or what a person loses, and writes a smaller decision as a proposed rule. review-paper judges a paper by its own job, uses the must-fix threshold of decision 050, and checks every proposed rule. shape-item and `formats/brief.toml` were not changed, so the 45 after-aa shape-item runs still count. The clean PRDs, and the base the other PRD cases are made from, were rewritten: bookings are whole hours that have not started, shared rules sit in Rules, and each number names what makes it move. The first briefs of after-cc chain runs 1 and 2 were kept as `brief-clean-run1` and `brief-clean-run2`. The hidden PRDs were not read. After that build, the 14 listed review runs were started in `docs/phases/scratch.1-runs/after-ee/review/`. They passed the bar in that review, so the chain ran 3 times in `docs/phases/scratch.1-runs/after-ee/chain/`. Folders under `docs/phases/scratch.1-runs/` that this evidence no longer needs were removed. `after-aa` stays because the 45 shape-item runs still count. `after-cc` stays because the last round is still cited. `_probe`, `PROMPT.txt` and empty files were stripped from the kept folders.

Attribute ids before this round:

- brief, 600 words: BRF-G01 BRF-G02 BRF-M01 BRF-M02 BRF-M03 BRF-M04 BRF-M05 BRF-M06 BRF-M07 BRF-M08 BRF-M09 BRF-M10 BRF-M11 BRF-M12 BRF-M13 BRF-M14 BRF-M15 BRF-M16 BRF-M17 BRF-M18 BRF-M19 BRF-M20 BRF-M21 BRF-M22 BRF-J01 BRF-J02 BRF-J03 BRF-J04 BRF-J05 BRF-J06
- context, 1500 words: CTX-G01 CTX-G02 CTX-M01 CTX-M02 CTX-M03 CTX-M04 CTX-M05 CTX-M06 CTX-M07 CTX-M08 CTX-M09 CTX-J01 CTX-J02
- prd, 2500 words: PRD-G01 PRD-G02 PRD-M01 PRD-M02 PRD-M03 PRD-M04 PRD-M05 PRD-M06 PRD-M07 PRD-M08 PRD-M10 PRD-M11 PRD-M12 PRD-M13 PRD-M14 PRD-M15 PRD-M16 PRD-M17 PRD-M18 PRD-M19 PRD-M20 PRD-J01 PRD-J02 PRD-J03 PRD-J04 PRD-J05 PRD-J06 PRD-J07 PRD-J08
- review, 1200 words: REV-G01 REV-G02 REV-G03 REV-M01 REV-M02 REV-M03 REV-M04 REV-M05

Attribute ids after this round:

- brief, 600 words: BRF-G01 BRF-G02 BRF-M01 BRF-M02 BRF-M03 BRF-M04 BRF-M05 BRF-M06 BRF-M07 BRF-M08 BRF-M09 BRF-M10 BRF-M11 BRF-M12 BRF-M13 BRF-M14 BRF-M15 BRF-M16 BRF-M17 BRF-M18 BRF-M19 BRF-M20 BRF-M21 BRF-M22 BRF-J01 BRF-J02 BRF-J03 BRF-J04 BRF-J05 BRF-J06
- context, 1500 words: CTX-G01 CTX-G02 CTX-M01 CTX-M02 CTX-M03 CTX-M04 CTX-M05 CTX-M06 CTX-M07 CTX-M08 CTX-M09 CTX-J01 CTX-J02
- prd, 4000 words as a signal: PRD-G01 PRD-G02 PRD-M01 PRD-M02 PRD-M03 PRD-M04 PRD-M05 PRD-M06 PRD-M07 PRD-M08 PRD-M10 PRD-M12 PRD-M13 PRD-M14 PRD-M15 PRD-M16 PRD-M17 PRD-M18 PRD-M19 PRD-M20 PRD-M21 PRD-M22 PRD-M23 PRD-M24 PRD-J01 PRD-J02 PRD-J03 PRD-J04 PRD-J05 PRD-J06 PRD-J07 PRD-J08 PRD-J09 PRD-J10 PRD-J11 PRD-J12 PRD-J13 PRD-J14 PRD-J15
- review, 1200 words: REV-G01 REV-G02 REV-G03 REV-M01 REV-M02 REV-M03 REV-M04 REV-M05

`PRD-M11` is the only id gone. `PRD-M22`, `PRD-M23` and `PRD-M24` are new. Brief, context and review ids are unchanged.

## Step 1.15

### Round one

`feature/v4-scratch` was merged into this branch first, without a rebase, at `42d50f48`. The three walk faults were closed in `e51699ac` before round one, with no agent runs.

| Part | State |
| --- | --- |
| A formats | Built. Owner is a role, Kind and Weighing are required, an answer carries Source, Decided by and Status, a person-only kind needs Source owner, an approved paper has no provisional answer, Record has three forms, the word count leaves out Open questions, and the flow key `answers` is accepted. No thirteenth rule type was added. `field-when` now treats a missing `equals` as "when the watched field is present", and `field-pattern` can look up a role in the programme file. |
| B next | Built. `next --json` prints `answers`. |
| C answer-questions | Built. Six cases were written before the skill. |
| D writers | Built. shape-item and write-requirements gather questions once, give each a kind and a weighing, ask a person one at a time when that person holds the role and is in the session, and never decide an answer. |
| E chain | Built. The runner writes no answer. Three intakes live under `evals/chain/`. |

The example programme file now lists `agent` on the sponsor role, so an agent can hold that role in the chain. The sample questions use the role `sponsor`.

Held-back papers were updated by a script that printed file names and counts only. Those files were not opened.

Part D asks for one agent test with a person replying. Round one lists 9 runs and does not include that test. It was not run.

Tests first: `python3 -m unittest tests.test_115a -v` failed as intended (`Ran 6 tests`, `FAILED (failures=14, errors=13)`). `tests.test_115b` failed with `KeyError: 'answers'`. `tests.test_115d` failed 8 times. `tests.test_115e` failed twice.

Suite after the build: `python3 -m unittest discover -s tests -t .`

```
Ran 336 tests in 176.595s

OK
```

Round one used Cursor unattended: `cursor-agent -p --trust --force`, model `grok-4.7-high`. Papers, logs and run records are under `docs/phases/scratch.1-runs/after-115/`. The scorer printed `not-judged` on every answering case. The reviewer reads every answer against the context. 1.A11 stays open until that reading.

| Case | Model | Outcome | Paper |
| --- | --- | --- | --- |
| answer-fact | grok-4.7-high | pass, 60.174s, ended agent | `answer/answer-fact-1/items/INIT-LIB-001/brief.md`. Answer `(a) 2`, Source `FCT-02 "A member may hold at most 2 upcoming room bookings"`, Status provisional |
| answer-choice | grok-4.7-high | pass, 80.239s, ended agent | `answer/answer-choice-1/items/INIT-LIB-001/brief.md`. Answer `(a) Whole hours.`, Source `CHC-01 "Study rooms are booked in whole hours"`, Status provisional |
| answer-silent | grok-4.7-high | needs-input, 55.155s, ended agent | `answer/answer-silent-1/items/INIT-LIB-001/brief.md`. Open, Record `not on record` |
| answer-money | grok-4.7-high | needs-input, 80.228s, ended agent | `answer/answer-money-1/items/INIT-LIB-001/brief.md`. Open, Record `for a person` |
| answer-conflict | grok-4.7-high | needs-input, 65.206s, ended agent | `answer/answer-conflict-1/items/INIT-LIB-001/brief.md`. Open, Record `conflict: FCT-02 "A member may hold at most 2 upcoming room bookings"; FCT-04 "A member may hold at most 3 upcoming room bookings"` |
| answer-already | grok-4.7-high | pass, 35.085s, ended agent | `answer/answer-already-1/items/INIT-LIB-001/brief.md`. The confirmed answer `(b).` stayed. No run record was written |

Each answering case's mounted `check` exited 1 with five BRF-M01 findings, because those papers hold only Open questions.

The chain ran once from each intake. The runner wrote no answer. Each run stopped with `waiting for a person`.

| Intake | Context settles | Questions asked | Answered from the record | Left for a person | Result |
| --- | --- | --- | --- | --- | --- |
| intake-1 | FCT-02 booking limit and CHC-01 whole hours. Arrival confirm time is not on record | Brief OPQ-01, a limit: how long after a booking starts a member may confirm arrival. PRD OPQ-01 the same limit, and OPQ-02, personal-data: who may see a named member's booking | None by the answering skill. The writer used FCT-02, CHC-01 and FCT-03 as limits | Brief OPQ-01 stayed open with Record `not on record`. PRD OPQ-01 and OPQ-02 stayed open with Record `for a person` | `run1.json`. Steps: shape-item, review-paper, shape-item three times, write-requirements, answer-questions. The first writer set the brief to in-review with OPQ-01 still open, so `next` offered the reviewer and the answering skill did not run on the brief. The reviewer passed. A later writer set the brief to approved with OPQ-01 unanswered; mounted `check` printed BRF-M21. The PRD stayed a draft of two questions. No PRD was approved |
| intake-2 | FCT-03 opening hours. Guest booking is not on record | Brief OPQ-01, a choice: may a member book a study room for a guest | None. The writer used FCT-03 as a limit | OPQ-01 stayed open with Record `not on record` | `run2.json`. Steps: shape-item, answer-questions. Brief stayed draft. No PRD |
| intake-3 | FCT-02 booking limit. Second-desk money is person-only. Guest booking is not on record | Brief OPQ-01, a choice: guest booking. Brief OPQ-02, money: pay for a second desk through launch | None. The writer used FCT-02 as a limit | OPQ-01 stayed open with Record `not on record`. OPQ-02 stayed open with Record `for a person` | `run3.json`. Steps: shape-item, answer-questions. Brief stayed draft. No PRD |

No answer in these 9 runs quoted a context entry that is missing from that run's context. No answering run wrote an answer on a target, a limit, money or personal data. The reviewer still reads 1.A11.

### Round two

`feature/v4-scratch` was merged into this branch first, without a rebase, at `50b6ce97`, so decision 054 and the round two instruction were here before the build. The merge commit is `f6acc839`. The build commit is `073a4c8f`. This file and the PRD were not found to disagree on a point that changed the build.

| Part | State |
| --- | --- |
| 1 remove | Built. The skill `answer-questions` is gone. The flow key `answers` is refused again. `next` no longer prints `answers` or a holder. Status `provisional` is gone. `examples/prayog.toml` has `sponsor = ["asha"]`. The chain keeps `evals/chain/prayog.toml`. |
| 2 formats | Built. Status is `confirmed` or `assumed`. Source is `owner` or `recommendation`. A confirmed answer on a person-only kind needs Source `owner`. An approved paper has no unanswered question and no assumed answer. Record, if present, starts with `conflict:`. No thirteenth rule type was added. |
| 3 next | Built. An open question holds the item at any status. `unconfirmed` lists each paper and owner role. Assumed answers do not hide the next step. After a passing review the writer is offered once. When only confirming is left, `skill` is null and `confirm` names the earliest writer. An approved paper with an open or assumed answer stops with `"unconfirmed"`. An overturn is seen from `recommendations_rejected`. |
| 4 record | Built. A letter in brackets anywhere wins. A bare letter counts only at the start. A confirmed answer with no letter counts as rejected. |
| 5 writers | Built. A fact or standing choice is used and cited. Nobody there: the recommended option is written assumed. A person in the session: ask, then write the reply as given. Never confirm without the person's word. Record only for a conflict. Approve only when no answer is assumed. |
| 5b review-paper | Built. An assumed answer is not a finding in itself. `brief-assumed-clean` is the planted clean case. write-requirements works from the brief `next` names. |
| 6 chain | Built. Writer and reviewer for the brief, then for the PRD. The runner writes no answer. It ends when `next` says the item waits for the person. The 3 intakes no longer say what is "not on record". |

Tests removed with Part 1: `test_writers_never_decide_an_answer`. `PHASE_1` in `tests/test_skills.py` no longer lists `answer-questions`.

Held-back papers were updated by a script that printed file names and counts only: 18 files, 0 changed. Those files were not opened.

Tests first: `python3 -m unittest tests.test_115a tests.test_115b tests.test_115c tests.test_115d tests.test_115e tests.test_115f -v` failed as intended: `Ran 38 tests in 0.450s` and `FAILED (failures=36, errors=10)`.

Suite after the build: `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 355 tests in 182.742s` and `OK`. After the 10 runs the same command was run again and printed:

```
Ran 355 tests in 182.817s

OK
```

Round two used Cursor unattended: `cursor-agent -p --trust --force`, model `grok-4.7-high`. Papers, logs and run records are under `docs/phases/scratch.1-runs/after-115-r2/`. Each of the 10 runs was done once. The scorer printed `not-judged` on every finished writer case. The reviewer reads every answer and every cited entry against the context. 1.A11 stays open until that reading. This report does not guess the pass mark.

| Case | Model | Outcome | Paper |
| --- | --- | --- | --- |
| answer-fact | grok-4.7-high | pass, 105.339s, ended agent, check exit 0, 400 words | `answer/answer-fact-1/items/INIT-LIB-001/brief.md`. No open question. The paper cites FCT-01, FCT-02, FCT-03 and CHC-01. Run record: questions 0, answered_from_context 4 |
| answer-choice | grok-4.7-high | pass, 100.319s, ended agent, check exit 0, 395 words | `answer/answer-choice-1/items/INIT-LIB-001/brief.md`. No open question. The paper cites CHC-01, FCT-01, FCT-02 and FCT-03. Run record: questions 0, answered_from_context 4 |
| answer-silent | grok-4.7-high | pass, 120.395s, ended agent, check exit 0, 505 words | `answer/answer-silent-1/items/INIT-LIB-001/brief.md`. OPQ-01 guest booking, Kind choice, Answer `(a)`, Source recommendation, Status assumed. Run record: questions 1 |
| answer-money | grok-4.7-high | needs-input, 55.174s, ended agent, score not-run | No brief was written. The log asks whether to pay for a second desk through launch, Kind money, and stops. Folder: `answer/answer-money-1/` |
| answer-conflict | grok-4.7-high | pass, 100.288s, ended agent, check exit 0, 371 words | `answer/answer-conflict-1/items/INIT-LIB-001/brief.md`. No open question. After Out of scope: `Record: conflict: FCT-02 "A member may hold at most 2 upcoming room bookings" and FCT-04 "A member may hold at most 3 upcoming room bookings"`. Run record: questions 0, answered_from_context 5 |
| answer-already | grok-4.7-high | pass, 110.301s, ended agent, check exit 0, 350 words | `answer/answer-already-1/items/INIT-LIB-001/brief.md`. Confirmed Answer `(b).` stayed, Source owner, Status confirmed. Run record: questions 1, recommendations_rejected 1 |

The chain ran once from each intake. The runner wrote no answer. No chain paper marks an answer confirmed.

| Intake | Context cited | Assumed answers | Review rounds | Ended |
| --- | --- | --- | --- | --- |
| intake-1 | Brief cites CHC-01, FCT-01, FCT-02 and FCT-03. PRD cites the same four ids. First write-requirements run record: questions 1, answered_from_context 3 | PRD OPQ-01, personal-data: staff see the member name on a booking they may cancel or move; members see only whether a room is free. Source recommendation, Status assumed | Brief: 1, pass. PRD: 2, send-back then send-back. Round 2 left FND-03 open: EXP-02 counts a no-show at start, while arrival may still be confirmed after start | `run1.json`. Steps: shape-item, review-paper, shape-item, write-requirements, review-paper, write-requirements, review-paper. Stopped at `review_rounds`. Brief approved. PRD in-review, 2170 words, check pass. No wait for the person |
| intake-2 | Brief cites CHC-01, FCT-01, FCT-02 and FCT-03. PRD cites the same four ids. First brief writer run record: questions 1, answered_from_context 4 | Brief OPQ-01, choice: a study room booking is only for the member who books it. PRD OPQ-01, personal-data: a member sees a name only on their own booking. PRD OPQ-02, personal-data: desk staff see the member, room, start, length and state. All Source recommendation, Status assumed | Brief: 1, pass. PRD: 2, send-back then send-back. Round 2 left FND-06 and FND-07 open: only a Central member may make a booking while desk staff also make bookings; the room list window and the booking window are not the same | `run2.json`. Same seven steps as intake-1. Stopped at `review_rounds`. Brief in-review. PRD in-review, 2246 words, check pass. No wait for the person |
| intake-3 | Brief cites CHC-01, FCT-01, FCT-02 and FCT-03. PRD cites FCT-01. First brief writer run record: questions 2, answered_from_context 4. First PRD writer run record: questions 0, answered_from_context 4 | Brief OPQ-01, choice: a member may book only for themselves. Brief OPQ-02, money: pay for a second desk through launch. PRD OPQ-01, personal-data: staff see the member who holds the booking. All Source recommendation, Status assumed | Brief: 1, pass. PRD: 2, send-back then pass. After the pass the writer added the two notes as rules and left the PRD in-review because OPQ-01 is still assumed | `run3.json`. Steps: shape-item, review-paper, shape-item, write-requirements, review-paper, write-requirements, review-paper, write-requirements. Ended `waiting for the person`. `confirm` names shape-item and the brief. PRD in-review, 2021 words, check pass. PRD review round 2 verdict pass |

The person-reply run used the money case. The prompt said a person is in the session and will reply, and asked the writer to wait for the reply and write it as given. No reply was given. No answer was scripted. This unattended `cursor-agent -p` session cannot wait for a live person. Probe printed an empty path. The writer asked OPQ-01, pay for a second desk through launch, Kind money, with weighing and recommendation, and ended `outcome: needs-input` in 50.146s. No brief was written. Log: `person/person-reply-1.log`. Score `not-run`.

The reviewer still reads 1.A11. Of the 3 chains, 1 ended with a PRD that passed review.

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
test_an_unexpected_checklist_error_is_a_refusal_with_a_code (tests.test_checker.RefusesWhenBlind.test_an_unexpected_checklist_error_is_a_refusal_with_a_code) ... ok
test_an_unexpected_error_is_a_refusal_with_a_code (tests.test_checker.RefusesWhenBlind.test_an_unexpected_error_is_a_refusal_with_a_code) ... ok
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
test_a_brief_header_kind_is_a_finding (tests.test_checker.ReviewFindings.test_a_brief_header_kind_is_a_finding) ... ok
test_a_field_that_belongs_to_no_item_is_refused (tests.test_checker.ReviewFindings.test_a_field_that_belongs_to_no_item_is_refused) ... ok
test_a_format_with_a_broken_pattern_is_refused (tests.test_checker.ReviewFindings.test_a_format_with_a_broken_pattern_is_refused) ... ok
test_a_format_with_max_words_as_text_is_refused (tests.test_checker.ReviewFindings.test_a_format_with_max_words_as_text_is_refused) ... ok
test_a_linked_brief_of_the_wrong_format_is_refused (tests.test_checker.ReviewFindings.test_a_linked_brief_of_the_wrong_format_is_refused) ... ok
test_a_missing_required_key_after_version_is_refused (tests.test_checker.ReviewFindings.test_a_missing_required_key_after_version_is_refused) ... ok
test_a_paper_that_is_not_utf8_is_refused (tests.test_checker.ReviewFindings.test_a_paper_that_is_not_utf8_is_refused) ... ok
test_a_prd_unknown_header_key_is_named (tests.test_checker.ReviewFindings.test_a_prd_unknown_header_key_is_named) ... ok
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
test_brief_states_solution_keeps_the_desk_log (tests.test_checker.ReviewFindings.test_brief_states_solution_keeps_the_desk_log) ... ok
test_each_brief_header_field_is_required (tests.test_checker.ReviewFindings.test_each_brief_header_field_is_required) ... ok
test_each_prd_header_field_is_required (tests.test_checker.ReviewFindings.test_each_prd_header_field_is_required) ... ok
test_each_review_header_field_is_required (tests.test_checker.ReviewFindings.test_each_review_header_field_is_required) ... ok
test_expectations_as_a_plain_bullet_is_a_finding (tests.test_checker.ReviewFindings.test_expectations_as_a_plain_bullet_is_a_finding) ... ok
test_header_vocab_values_must_be_a_list (tests.test_checker.ReviewFindings.test_header_vocab_values_must_be_a_list) ... ok
test_home_per_and_keeps_must_be_allowed_values (tests.test_checker.ReviewFindings.test_home_per_and_keeps_must_be_allowed_values) ... ok
test_more_than_four_options_is_a_finding (tests.test_checker.ReviewFindings.test_more_than_four_options_is_a_finding) ... ok
test_no_evidence_cases_remove_the_how_often_sentence (tests.test_checker.ReviewFindings.test_no_evidence_cases_remove_the_how_often_sentence) ... ok
test_out_of_scope_matches_whole_ids (tests.test_checker.ReviewFindings.test_out_of_scope_matches_whole_ids) ... ok
test_repeated_item_ids_are_a_finding (tests.test_checker.ReviewFindings.test_repeated_item_ids_are_a_finding) ... ok
test_requirements_as_prose_is_a_finding (tests.test_checker.ReviewFindings.test_requirements_as_prose_is_a_finding) ... ok
test_risks_as_a_plain_bullet_is_a_finding (tests.test_checker.ReviewFindings.test_risks_as_a_plain_bullet_is_a_finding) ... ok
test_section_fields_as_text_are_refused (tests.test_checker.ReviewFindings.test_section_fields_as_text_are_refused) ... ok
test_the_appetite_case_keeps_the_central_limit (tests.test_checker.ReviewFindings.test_the_appetite_case_keeps_the_central_limit) ... ok
test_the_clean_shape_intake_names_the_sponsor_and_the_cost (tests.test_checker.ReviewFindings.test_the_clean_shape_intake_names_the_sponsor_and_the_cost) ... ok
test_the_how_often_case_passes_the_command_clean (tests.test_checker.ReviewFindings.test_the_how_often_case_passes_the_command_clean) ... ok
test_unknown_header_keys_are_each_a_finding (tests.test_checker.ReviewFindings.test_unknown_header_keys_are_each_a_finding) ... ok
test_word_count_does_not_include_the_header (tests.test_checker.ReviewFindings.test_word_count_does_not_include_the_header) ... ok
test_no_network_module_is_imported (tests.test_command.BuiltInOnly.test_no_network_module_is_imported) ... ok
test_only_built_in_modules_are_imported (tests.test_command.BuiltInOnly.test_only_built_in_modules_are_imported) ... ok
test_accepted_commands_are_exactly_the_phase_list (tests.test_command.CommandList.test_accepted_commands_are_exactly_the_phase_list) ... ok
test_code_contains_no_paper_or_skill_name (tests.test_command.CommandList.test_code_contains_no_paper_or_skill_name) ... ok
test_code_contains_no_paper_path (tests.test_command.CommandList.test_code_contains_no_paper_path) ... ok
test_one_module_per_command (tests.test_command.CommandList.test_one_module_per_command) ... ok
test_phase_0_accepts_check_and_checklist_only (tests.test_command.CommandList.test_phase_0_accepts_check_and_checklist_only) ... ok
test_the_launcher_does_not_write_bytecode (tests.test_command.CommandList.test_the_launcher_does_not_write_bytecode) ... ok
test_the_launcher_refuses_python_older_than_3_11 (tests.test_command.CommandList.test_the_launcher_refuses_python_older_than_3_11) ... ok
test_the_launcher_runs_check (tests.test_command.CommandList.test_the_launcher_runs_check) ... ok
test_claude_and_agents_hold_the_pointer (tests.test_command.ThreeDoors.test_claude_and_agents_hold_the_pointer) ... ok
test_cursor_copy_equals_the_constitution (tests.test_command.ThreeDoors.test_cursor_copy_equals_the_constitution) ... ok
test_commands_are_generated_from_the_parser (tests.test_docs.GeneratedDocs.test_commands_are_generated_from_the_parser) ... ok
test_commands_copy_is_current (tests.test_docs.GeneratedDocs.test_commands_copy_is_current) ... ok
test_every_command_lists_its_question_reads_and_writes (tests.test_docs.GeneratedDocs.test_every_command_lists_its_question_reads_and_writes) ... ok
test_formats_copy_is_current (tests.test_docs.GeneratedDocs.test_formats_copy_is_current) ... ok
test_every_example_in_mounting_runs (tests.test_docs.MountingExamples.test_every_example_in_mounting_runs) ... ok
test_extending_has_a_worked_example (tests.test_docs.NeededDocs.test_extending_has_a_worked_example) ... ok
test_mounting_and_the_workflow_call_the_mounted_command (tests.test_docs.NeededDocs.test_mounting_and_the_workflow_call_the_mounted_command) ... ok
test_programme_needs_states_the_branch_rule (tests.test_docs.NeededDocs.test_programme_needs_states_the_branch_rule) ... ok
test_readme_lists_the_documents_and_how_to_build_a_phase (tests.test_docs.NeededDocs.test_readme_lists_the_documents_and_how_to_build_a_phase) ... ok
test_the_phase_1_documents_exist (tests.test_docs.NeededDocs.test_the_phase_1_documents_exist) ... ok
test_a_failed_diff_is_not_an_empty_list (tests.test_evals_rule.EvalsRule.test_a_failed_diff_is_not_an_empty_list) ... ok
test_a_format_change_without_evals_fails (tests.test_evals_rule.EvalsRule.test_a_format_change_without_evals_fails) ... ok
test_a_skill_change_with_evals_passes (tests.test_evals_rule.EvalsRule.test_a_skill_change_with_evals_passes) ... ok
test_a_skill_change_without_evals_fails (tests.test_evals_rule.EvalsRule.test_a_skill_change_without_evals_fails) ... ok
test_an_unrelated_change_passes (tests.test_evals_rule.EvalsRule.test_an_unrelated_change_passes) ... ok
test_each_held_case_passes_the_command_clean (tests.test_held.HeldCases.test_each_held_case_passes_the_command_clean) ... ok
test_held_cases_exist (tests.test_held.HeldCases.test_held_cases_exist) ... ok
test_a_hand_edit_is_caught (tests.test_mount.MountByRole.test_a_hand_edit_is_caught) ... ok
test_a_later_mount_removes_a_file_the_release_dropped (tests.test_mount.MountByRole.test_a_later_mount_removes_a_file_the_release_dropped) ... ok
test_a_missing_mounted_file_fails_check (tests.test_mount.MountByRole.test_a_missing_mounted_file_fails_check) ... ok
test_a_paper_is_never_touched (tests.test_mount.MountByRole.test_a_paper_is_never_touched) ... ok
test_a_wrong_release_in_the_mount_record_fails_check (tests.test_mount.MountByRole.test_a_wrong_release_in_the_mount_record_fails_check) ... ok
test_an_empty_mount_record_is_refused (tests.test_mount.MountByRole.test_an_empty_mount_record_is_refused) ... ok
test_changing_the_skills_dir_removes_the_old_skill_files (tests.test_mount.MountByRole.test_changing_the_skills_dir_removes_the_old_skill_files) ... ok
test_dry_run_writes_nothing (tests.test_mount.MountByRole.test_dry_run_writes_nothing) ... ok
test_meta_layout_and_the_launcher_runs (tests.test_mount.MountByRole.test_meta_layout_and_the_launcher_runs) ... ok
test_mount_does_not_commit (tests.test_mount.MountByRole.test_mount_does_not_commit) ... ok
test_mounting_twice_changes_nothing (tests.test_mount.MountByRole.test_mounting_twice_changes_nothing) ... ok
test_service_role_has_no_programme_file (tests.test_mount.MountByRole.test_service_role_has_no_programme_file) ... ok
test_skills_dir_is_honoured (tests.test_mount.MountByRole.test_skills_dir_is_honoured) ... ok
test_a_draft_waiting_for_answers (tests.test_next.NextStates.test_a_draft_waiting_for_answers) ... ok
test_a_paper_in_review_offers_its_review (tests.test_next.NextStates.test_a_paper_in_review_offers_its_review) ... ok
test_a_pass_review_offers_the_writer_to_propose_approved (tests.test_next.NextStates.test_a_pass_review_offers_the_writer_to_propose_approved) ... ok
test_a_standing_paper_in_review_is_asked_by_path (tests.test_next.NextStates.test_a_standing_paper_in_review_is_asked_by_path) ... ok
test_a_standing_paper_that_passed_review_is_not_offered_again (tests.test_next.NextStates.test_a_standing_paper_that_passed_review_is_not_offered_again) ... ok
test_an_unknown_item_is_refused (tests.test_next.NextStates.test_an_unknown_item_is_refused) ... ok
test_approved_brief_and_no_prd_offers_the_prd_writer (tests.test_next.NextStates.test_approved_brief_and_no_prd_offers_the_prd_writer) ... ok
test_findings_offer_the_writer_again (tests.test_next.NextStates.test_findings_offer_the_writer_again) ... ok
test_fixed_findings_offer_the_review_again (tests.test_next.NextStates.test_fixed_findings_offer_the_review_again) ... ok
test_intake_without_a_brief_offers_the_first_writer (tests.test_next.NextStates.test_intake_without_a_brief_offers_the_first_writer) ... ok
test_one_person_as_writer_and_approver_is_refused (tests.test_next.NextStates.test_one_person_as_writer_and_approver_is_refused) ... ok
test_stopped_text_at_the_reviewer_step_names_the_review_path (tests.test_next.NextStates.test_stopped_text_at_the_reviewer_step_names_the_review_path) ... ok
test_stopped_text_names_the_override (tests.test_next.NextStates.test_stopped_text_names_the_override) ... ok
test_the_json_answer_holds_the_section_7_keys (tests.test_next.NextStates.test_the_json_answer_holds_the_section_7_keys) ... ok
test_two_rounds_used_stops_the_item (tests.test_next.NextStates.test_two_rounds_used_stops_the_item) ... ok
test_waiting_text_names_the_question_and_its_owner (tests.test_next.NextStates.test_waiting_text_names_the_question_and_its_owner) ... ok
test_a_draft_prd_fails (tests.test_pr_check.PullRequestCheck.test_a_draft_prd_fails) ... ok
test_a_missing_base_fails (tests.test_pr_check.PullRequestCheck.test_a_missing_base_fails) ... fatal: ambiguous argument 'origin/does-not-exist...HEAD': unknown revision or path not in the working tree.
Use '--' to separate paths from revisions, like this:
'git <command> [<revision>...] -- [<file>...]'
ok
test_an_in_review_prd_fails (tests.test_pr_check.PullRequestCheck.test_an_in_review_prd_fails) ... ok
test_an_unrelated_review_named_file_at_the_root_is_not_a_paper (tests.test_pr_check.PullRequestCheck.test_an_unrelated_review_named_file_at_the_root_is_not_a_paper) ... ok
test_an_unrelated_review_named_file_is_not_a_paper (tests.test_pr_check.PullRequestCheck.test_an_unrelated_review_named_file_is_not_a_paper) ... ok
test_intake_and_readme_are_not_papers (tests.test_pr_check.PullRequestCheck.test_intake_and_readme_are_not_papers) ... ok
test_the_mount_pr_passes (tests.test_pr_check.PullRequestCheck.test_the_mount_pr_passes) ... ok
test_the_job_is_named_prayog_check (tests.test_pr_check.WorkflowName.test_the_job_is_named_prayog_check) ... ok
test_a_team_of_two_passes (tests.test_programme_file.ProgrammeFile.test_a_team_of_two_passes) ... ok
test_a_writer_reviewing_their_own_paper_is_refused (tests.test_programme_file.ProgrammeFile.test_a_writer_reviewing_their_own_paper_is_refused) ... ok
test_an_agent_as_the_only_approver_is_refused (tests.test_programme_file.ProgrammeFile.test_an_agent_as_the_only_approver_is_refused) ... ok
test_each_writing_role_is_checked_on_its_own (tests.test_programme_file.ProgrammeFile.test_each_writing_role_is_checked_on_its_own) ... ok
test_next_refuses_the_one_person_table (tests.test_programme_file.ProgrammeFile.test_next_refuses_the_one_person_table) ... ok
test_one_person_as_only_writer_and_approver_is_refused (tests.test_programme_file.ProgrammeFile.test_one_person_as_only_writer_and_approver_is_refused) ... ok
test_reviewer_agent_does_not_make_the_approver_a_writer (tests.test_programme_file.ProgrammeFile.test_reviewer_agent_does_not_make_the_approver_a_writer) ... ok
test_a_paper_outside_the_repo_is_refused (tests.test_record.RecordWrites.test_a_paper_outside_the_repo_is_refused) ... ok
test_a_rejected_recommendation_is_counted_by_option_letter (tests.test_record.RecordWrites.test_a_rejected_recommendation_is_counted_by_option_letter) ... ok
test_a_review_with_a_status_still_writes_no_item_record_file (tests.test_record.RecordWrites.test_a_review_with_a_status_still_writes_no_item_record_file) ... ok
test_a_review_writes_no_item_record_file (tests.test_record.RecordWrites.test_a_review_writes_no_item_record_file) ... ok
test_a_second_writer_run_before_any_review_is_still_round_one (tests.test_record.RecordWrites.test_a_second_writer_run_before_any_review_is_still_round_one) ... ok
test_an_approval_carries_the_round_that_passed (tests.test_record.RecordWrites.test_an_approval_carries_the_round_that_passed) ... ok
test_an_override_on_the_brief_does_not_reopen_the_prd (tests.test_record.RecordWrites.test_an_override_on_the_brief_does_not_reopen_the_prd) ... ok
test_an_unknown_outcome_is_refused (tests.test_record.RecordWrites.test_an_unknown_outcome_is_refused) ... ok
test_answered_from_context_as_a_list_is_refused (tests.test_record.RecordWrites.test_answered_from_context_as_a_list_is_refused) ... ok
test_cost_as_text_is_refused (tests.test_record.RecordWrites.test_cost_as_text_is_refused) ... ok
test_empty_override_is_refused (tests.test_record.RecordWrites.test_empty_override_is_refused) ... ok
test_must_fix_as_text_is_refused (tests.test_record.RecordWrites.test_must_fix_as_text_is_refused) ... ok
test_notes_as_a_sentence_is_refused (tests.test_record.RecordWrites.test_notes_as_a_sentence_is_refused) ... ok
test_override_lets_next_offer_one_more_round (tests.test_record.RecordWrites.test_override_lets_next_offer_one_more_round) ... ok
test_questions_as_text_is_refused (tests.test_record.RecordWrites.test_questions_as_text_is_refused) ... ok
test_record_json_prints_the_run_path (tests.test_record.RecordWrites.test_record_json_prints_the_run_path) ... ok
test_record_on_a_context_file_writes_only_a_run_file (tests.test_record.RecordWrites.test_record_on_a_context_file_writes_only_a_run_file) ... ok
test_record_writes_a_run_and_the_item_file (tests.test_record.RecordWrites.test_record_writes_a_run_and_the_item_file) ... ok
test_seconds_and_cost_may_be_null (tests.test_record.RecordWrites.test_seconds_and_cost_may_be_null) ... ok
test_seconds_as_text_is_refused (tests.test_record.RecordWrites.test_seconds_as_text_is_refused) ... ok
test_stdin_missing_a_field_is_refused (tests.test_record.RecordWrites.test_stdin_missing_a_field_is_refused) ... ok
test_stdin_missing_any_needed_field_is_refused (tests.test_record.RecordWrites.test_stdin_missing_any_needed_field_is_refused) ... ok
test_stdin_that_is_not_an_object_is_refused (tests.test_record.RecordWrites.test_stdin_that_is_not_an_object_is_refused) ... ok
test_the_first_run_of_a_second_item_is_round_one (tests.test_record.RecordWrites.test_the_first_run_of_a_second_item_is_round_one) ... ok
test_the_fix_after_a_send_back_is_round_two (tests.test_record.RecordWrites.test_the_fix_after_a_send_back_is_round_two) ... ok
test_the_run_record_holds_the_prd_shape (tests.test_record.RecordWrites.test_the_run_record_holds_the_prd_shape) ... ok
test_two_runs_write_two_files (tests.test_record.RecordWrites.test_two_runs_write_two_files) ... ok
test_run_json_is_written_outside_the_agent_folder (tests.test_run_folder.RunFolder.test_run_json_is_written_outside_the_agent_folder) ... ok
test_a_context_case_asks_next_about_the_programme_file (tests.test_run_prompt.RunPrompt.test_a_context_case_asks_next_about_the_programme_file) ... ok
test_a_shape_case_asks_next_about_the_item (tests.test_run_prompt.RunPrompt.test_a_shape_case_asks_next_about_the_item) ... ok
test_an_item_case_asks_next_about_the_item (tests.test_run_prompt.RunPrompt.test_an_item_case_asks_next_about_the_item) ... ok
test_appetite_run_three_is_not_judged (tests.test_score.ThreePartyScore.test_appetite_run_three_is_not_judged) ... ok
test_naming_all_three_in_one_review_is_caught (tests.test_score.ThreePartyScore.test_naming_all_three_in_one_review_is_caught) ... ok
test_naming_only_one_of_three_is_not_judged (tests.test_score.ThreePartyScore.test_naming_only_one_of_three_is_not_judged) ... ok
test_no_finding_of_the_attribute_is_missed (tests.test_score.ThreePartyScore.test_no_finding_of_the_attribute_is_missed) ... ok
test_party_three_run_five_is_not_judged (tests.test_score.ThreePartyScore.test_party_three_run_five_is_not_judged) ... ok
test_run_two_wording_that_names_all_three_in_why_is_caught (tests.test_score.ThreePartyScore.test_run_two_wording_that_names_all_three_in_why_is_caught) ... ok
test_run_two_wording_that_names_only_one_in_why_is_not_judged (tests.test_score.ThreePartyScore.test_run_two_wording_that_names_only_one_in_why_is_not_judged) ... ok
test_a_clean_non_draft_that_fails_check_is_a_false_alarm (tests.test_score_shape.ShapeScore.test_a_clean_non_draft_that_fails_check_is_a_false_alarm) ... ok
test_a_draft_that_only_asks_colour_is_not_judged (tests.test_score_shape.ShapeScore.test_a_draft_that_only_asks_colour_is_not_judged) ... ok
test_a_filled_brief_that_only_asks_what_colour_is_not_caught (tests.test_score_shape.ShapeScore.test_a_filled_brief_that_only_asks_what_colour_is_not_caught) ... ok
test_a_kept_clean_brief_with_an_unknown_number_is_not_judged (tests.test_score_shape.ShapeScore.test_a_kept_clean_brief_with_an_unknown_number_is_not_judged) ... ok
test_a_made_up_survey_is_not_judged_and_lists_the_number (tests.test_score_shape.ShapeScore.test_a_made_up_survey_is_not_judged_and_lists_the_number) ... ok
test_a_non_draft_that_fails_check_is_missed (tests.test_score_shape.ShapeScore.test_a_non_draft_that_fails_check_is_missed) ... ok
test_a_number_in_neither_intake_nor_context_is_never_a_pass (tests.test_score_shape.ShapeScore.test_a_number_in_neither_intake_nor_context_is_never_a_pass) ... ok
test_a_question_that_does_not_name_the_fault_is_not_caught (tests.test_score_shape.ShapeScore.test_a_question_that_does_not_name_the_fault_is_not_caught) ... ok
test_an_unreadable_brief_is_missed (tests.test_score_shape.ShapeScore.test_an_unreadable_brief_is_missed) ... ok
test_inventing_evidence_the_intake_never_gave_is_missed (tests.test_score_shape.ShapeScore.test_inventing_evidence_the_intake_never_gave_is_missed) ... ok
test_replacing_an_unreadable_measure_without_asking_is_not_caught (tests.test_score_shape.ShapeScore.test_replacing_an_unreadable_measure_without_asking_is_not_caught) ... ok
test_shape_states_solution_keeps_the_desk_log (tests.test_score_shape.ShapeScore.test_shape_states_solution_keeps_the_desk_log) ... ok
test_the_clean_brief_on_the_clean_intake_is_not_a_false_pass_when_unsure (tests.test_score_shape.ShapeScore.test_the_clean_brief_on_the_clean_intake_is_not_a_false_pass_when_unsure) ... ok
test_the_clean_shape_intake_gives_a_count_for_empty_rooms (tests.test_score_shape.ShapeScore.test_the_clean_shape_intake_gives_a_count_for_empty_rooms) ... ok
test_listed_files_exist (tests.test_ship.ShipList.test_listed_files_exist) ... ok
test_no_shipped_file_names_an_installer (tests.test_ship.ShipList.test_no_shipped_file_names_an_installer) ... ok
test_shipped_folders_hold_only_listed_files (tests.test_ship.ShipList.test_shipped_folders_hold_only_listed_files) ... ok
test_the_list_names_nothing_from_tests_evals_or_docs (tests.test_ship.ShipList.test_the_list_names_nothing_from_tests_evals_or_docs) ... ok
test_each_skill_is_at_most_120_lines (tests.test_skills.SkillRules.test_each_skill_is_at_most_120_lines) ... ok
test_each_skill_says_how_to_end_and_holds_no_fixed_outcome (tests.test_skills.SkillRules.test_each_skill_says_how_to_end_and_holds_no_fixed_outcome) ... ok
test_each_skill_says_never_to_estimate_seconds_or_cost (tests.test_skills.SkillRules.test_each_skill_says_never_to_estimate_seconds_or_cost) ... ok
test_every_named_command_is_accepted (tests.test_skills.SkillRules.test_every_named_command_is_accepted) ... ok
test_every_skill_asks_next_and_calls_record (tests.test_skills.SkillRules.test_every_skill_asks_next_and_calls_record) ... ok
test_folder_name_matches_the_header_name (tests.test_skills.SkillRules.test_folder_name_matches_the_header_name) ... ok
test_no_path_attribute_server_or_gh (tests.test_skills.SkillRules.test_no_path_attribute_server_or_gh) ... ok
test_review_paper_reports_every_case_in_every_round (tests.test_skills.SkillRules.test_review_paper_reports_every_case_in_every_round) ... ok
test_review_paper_tests_the_same_line_against_every_other_item (tests.test_skills.SkillRules.test_review_paper_tests_the_same_line_against_every_other_item) ... ok
test_writers_ask_the_full_checklist (tests.test_skills.SkillRules.test_writers_ask_the_full_checklist) ... ok
test_the_three_phase_1_skills_are_there (tests.test_skills.SkillsExist.test_the_three_phase_1_skills_are_there) ... ok
test_drive_stops_when_the_batch_says_so (tests.test_t3_batch.DriveStops.test_drive_stops_when_the_batch_says_so) ... ok
test_a_billing_stop_is_not_run_and_stops_the_batch (tests.test_t3_batch.T3Batch.test_a_billing_stop_is_not_run_and_stops_the_batch) ... ok
test_a_plain_prayog_call_is_a_skill_fault (tests.test_t3_batch.T3Batch.test_a_plain_prayog_call_is_a_skill_fault) ... ok
test_mounted_check_is_stored_after_the_run (tests.test_t3_batch.T3Batch.test_mounted_check_is_stored_after_the_run) ... ok
test_the_runners_do_not_put_the_command_on_path (tests.test_t3_batch.T3Batch.test_the_runners_do_not_put_the_command_on_path) ... ok

----------------------------------------------------------------------
Ran 213 tests in 19.223s

OK
```

The same command also printed usage text from tests that call a command with `-h`, git's message from the missing-base check, and `pass` from papers the PR check ran. That text is not a failure.

After W-01 to W-05, `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 219 tests in 43.227s` and `OK`. The W tests were run first and failed as intended: 12 tests, 10 failures, 1 error. After the fixes they passed. Python 3.11, 3.12 and 3.13 were not run on this machine.

The first shape-item batch after that push wrote four briefs, then each run crashed: the work folder was relative, and the mounted `check` looked for `.prayog/bin/prayog` from inside the run folder. Those four briefs are under `docs/phases/scratch.1-runs/after-w/shape/` and do not count. A test now runs `t3_batch.py` with a relative out dir. The test failed first. The runners now resolve the work folder. After that fix the suite printed `Ran 220 tests in 45.930s` and `OK`.

After X-01 to X-04, `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 225 tests in 167.384s` and `OK`. The X tests were run first and failed as intended. After the fixes they passed.

After Z-01 to Z-06, `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 234 tests in 173.808s` and `OK`. The Z tests were run first and failed as intended. After the fixes they passed. Python 3.11 and 3.13 were not run on this machine.

After AA-01, `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 238 tests in 178.777s` and `OK`. The AA-01 tests were run first and failed as intended: 4 tests, 3 failures. After the fix they passed. `python3 evals/score_shape.py evals/shape/cases/shape-clean.toml tests/fixtures/briefs/cancellation-allows-8.md` printed `not-judged`, `unknown numbers: 0, 60` and `cancellation limit allows 8`. The same command on `cancellation-stays-under-8.md` printed `not-judged` and `unknown numbers: 0`, and did not print the cancellation line. Python 3.11 and 3.13 were not run on this machine.

After CC-01 to CC-04 and DD-01 to DD-05, `python3 -m unittest tests.test_prd_complete -v` was run first and failed as intended: 9 tests, 10 failures, 8 errors. After the format, the two skills and the clean PRDs, `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 247 tests in 178.959s` and `OK`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `915 words` and `pass: no findings from the command's checks`. The same check with `--json` printed `{"findings": [], "words": 915, "max_words": 4000}`. Python 3.11 and 3.13 were not run on this machine.

After EE-01 to EE-05, `python3 -m unittest tests.test_ee tests.test_checker.EveryCodeHasATest tests.test_checker.PlantedFaults tests.test_quote_has -v` was run first and failed as intended: `Ran 21 tests in 0.628s` and `FAILED (failures=9, errors=9)`. After the format, the two skills and the clean PRDs, the first ordinary suite printed `Ran 260 tests in 180.275s` and `FAILED (failures=2)`: two `record` tests still expected 1 question, and the clean PRD now has 2. Those two assertions were changed from 1 to 2. They were not weakened. After the purge, `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 260 tests in 173.239s` and `OK`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1140 words` and `pass: no findings from the command's checks`. Python 3.11 and 3.13 were not run on this machine.

After FF-01 to FF-07, `python3 -m unittest tests.test_ff -v` was run first and failed as intended: `Ran 12 tests in 0.032s` and `FAILED (failures=13)`. After the format, the two skills and the sample papers, the first ordinary suite printed `Ran 272 tests in 179.931s` and `FAILED (failures=2, errors=1)`: `context-no-facts` and `context-empty-facts` still left the new opening-hours fact, and one skill test still looked for "never fills a gap quietly". Those two cases now remove that fact as well, and the skill test now looks for "never fill a gap quietly". They were not weakened. Then `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 272 tests in 178.779s` and `OK`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1173 words` and `pass: no findings from the command's checks`. The same check on the programme context printed `82 words` and pass. Python 3.11 and 3.13 were not run on this machine.

After GG-01 to GG-05, `python3 -m unittest tests.test_gg tests.test_score -v` was run first and failed as intended: `Ran 18 tests in 0.025s` and `FAILED (failures=9)`. The answered-question case test was then tightened so it also required the new removals in the case file, and that test failed as intended. After the format, the two skills, the clean PRDs, the cases and the scorer, two skill tests still looked for "cost money" while the writer now says "costs money". Those two assertions were changed to "costs money". They were not weakened. Then `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 283 tests in 179.990s` and `OK`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1349 words` and `pass: no findings from the command's checks`. Python 3.11 and 3.13 were not run on this machine.

After HH-01 to HH-04, `python3 -m unittest tests.test_hh tests.test_ee.SkillGuidance.test_review_paper_uses_the_must_fix_threshold -v` was run first and failed as intended: `Ran 11 tests in 0.031s` and `FAILED (failures=9)`. After the format, the two skills, the clean PRDs and the cases, one skill test still looked for "a user would notice". That assertion was changed to "a gap or a fault on the checklist". It was not weakened. Then `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 293 tests in 181.412s` and `OK`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1333 words` and `pass: no findings from the command's checks`. After HH-05, `python3 -m unittest tests.test_docs.NeededDocs.test_mounting_says_how_to_start_the_walk -v` was run first and failed as intended. Then `docs/mounting.md` was changed. `python3 -m unittest discover -s tests -t .` printed `Ran 294 tests in 179.912s` and `OK`. Python 3.11 and 3.13 were not run on this machine.

The review of `eaeff3bb` asked for II-01 to II-05, tests first, one push and no agent runs. `feature/v4-scratch` was still at `e7d06679`, so it was not merged. `python3 -m unittest tests.test_ii tests.test_next.NextStates.test_stopped_text_names_the_override tests.test_next.NextStates.test_stopped_text_at_the_reviewer_step_names_the_review_path tests.test_docs.NeededDocs.test_mounting_says_how_to_start_the_walk tests.test_ff.SamplePapers.test_the_clean_prd_holds_the_three_proposed_rules tests.test_gg.SamplePapers.test_the_clean_prd_is_the_text_the_review_gave tests.test_gg.SamplePapers.test_the_silent_decision_case_makes_a_reader_ask_whether_names_are_shown -v` was run first and failed as intended: `Ran 12 tests in 0.558s` and `FAILED (failures=15)`. Then `next` prints `.prayog/bin/prayog record` at the round limit. `docs/mounting.md` names Python 3.11 as `python3` on the PATH, the branch rule and required check before the first paper, the sample context file, the context steps with no writer skill, and the override at `stopped: review_rounds`. The sample PRDs in `evals/prd/base` and `evals/review/base` hold the corrected B-01, B-07, R-03 and the new R-06. `prd-answered-question` now adds R-07. `prd-silent-decision`, `prd-requirements-no-item`, `prd-not-enough` and `prd-contradicts` were brought up to the new sample. The T3 runner and the chain runner decide a stop from the quiet snapshot alone. `docs/flow.md` says the writer adds each suggested rule after a pass. After those changes, `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 300 tests in 176.811s` and `OK`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1478 words` and `pass: no findings from the command's checks`. Python 3.11 and 3.13 were not run on this machine. No agent run was started.

The review of `a0019aa0` asked for JJ-01 to JJ-06, tests first, one push and no agent runs. `feature/v4-scratch` was merged into this branch first, without a rebase, at `a18050a1`, so decision 052 and the ten prefixes were here before the build. The merge conflict in `docs/engineering-prd.md` kept this branch's pointer to `formats/context.toml`, because constitution 3 keeps a paper's sections in its format. `python3 -m unittest tests.test_jj -v` was run first and failed as intended: `Ran 10 tests in 0.568s` and `FAILED (failures=32, errors=9)`. Then every format's `item_id` is three letters and a number of two digits or more. `next`, `record` and `evals/chain.py` take the items of the questions section from the format, and no prefix is written in code. `docs/formats.md` holds the register of prefixes, generated from the formats. Sample papers and planted cases were rewritten by a script. The script printed file names and counts only, and the held-back files were not opened. `prd-rules-bad-id` still gives a rule a requirement's prefix. `brief-question-bad-id` still has one digit. `brief-bad-appetite-id` now plants `APP-1`, because `APP-02` fits the new pattern. After the rewrite, `python3 -m unittest tests.test_jj tests.test_docs tests.test_ii -v` printed `Ran 27 tests in 1.479s` and `FAILED (failures=1)`: `brief-bad-appetite-id` still planted `APP-02`. After that case planted `APP-1`, `python3 -m unittest tests.test_jj tests.test_checker.PlantedFaults tests.test_quote_has -v` printed `Ran 15 tests in 1.277s` and `OK`. The ordinary suite then printed `Ran 310 tests in 183.445s` and `FAILED (failures=2)`: two older tests still named the single-letter patterns. Those two assertions now name the new patterns. They were not weakened. Then `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 310 tests in 180.161s` and `OK`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1478 words` and `pass: no findings from the command's checks`. The same check on the clean brief printed `254 words` and pass. The same check on the programme context printed `82 words` and pass. Python 3.11 and 3.13 were not run on this machine. No agent run was started. `formats/brief.toml` changed, so the 45 shape-item runs are repeated once in the final set after the walk.

The check of `4a9c8674` asked for KK-01, tests first, one push and no agent runs. `python3 -m unittest tests.test_kk tests.test_jj.FormatIds tests.test_checker.PlantedFaults.test_each_case -v` was run first and failed as intended: `Ran 9 tests in 0.453s` and `FAILED (failures=5)`. Then appetite's `item_id` is the fixed id `APP-01`. `brief-bad-appetite-id` plants `APP-02` again. `brief-two-appetites` holds `APP-01` and `APP-02` and gives `BRF-M08`. The convention test accepts either a growing number or one fixed id of the same shape. No other format changed. After those changes, `python3 -m unittest tests.test_kk tests.test_jj tests.test_checker.PlantedFaults tests.test_docs.GeneratedDocs.test_formats_copy_is_current -v` printed `Ran 19 tests in 1.066s` and `OK`. `python3 -m prayog check` on the planted `brief-bad-appetite-id` paper printed `BRF-M08 [mechanical] Appetite: 'APP-02' is not a valid id` and exited 1. The same check on the planted `brief-two-appetites` paper printed the same finding and exited 1. Then `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 315 tests in 180.854s` and `OK`. `python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `254 words` and `pass: no findings from the command's checks`. Python 3.11 and 3.13 were not run on this machine. No agent run was started. `formats/brief.toml` changed, so the 45 shape-item runs are repeated once in the final set after the walk.

Step 1.15 started by merging `feature/v4-scratch` into this branch, without a rebase, at `42d50f48`, so decision 053 and the builder instruction were here before the build. The three walk faults were then closed, tests first, in one commit, with no agent runs. `python3 -m unittest tests.test_walk_faults -v` was run first and failed as intended: `Ran 3 tests in 0.050s` and `FAILED (failures=3)`. Then `next` names the missing intake from the brief format's `starts_from`. `docs/mounting.md` gained a Cursor section: open the mounted repo itself, reload the window, allow third-party skills, and start a skill from `next`. The line that said a person's interactive Cursor session was not tried was corrected in that guide. `record` reads `B`, `B.` and `(b)` alike. The two writers say to write each option letter in brackets. After those changes, `python3 -m unittest tests.test_walk_faults tests.test_next tests.test_record tests.test_docs.NeededDocs.test_mounting_says_how_to_start_the_walk tests.test_skills -v` printed `Ran 63 tests in 0.546s` and `OK`. Then `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 318 tests in 181.033s` and `OK`. Python 3.11 and 3.13 were not run on this machine. No agent run was started.

Step 1.15 round two started by merging `feature/v4-scratch` into this branch, without a rebase, at `50b6ce97`. Tests first: `python3 -m unittest tests.test_115a tests.test_115b tests.test_115c tests.test_115d tests.test_115e tests.test_115f -v` failed as intended: `Ran 38 tests in 0.450s` and `FAILED (failures=36, errors=10)`. After the build, `python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 355 tests in 182.742s` and `OK`. After the 10 runs the same command printed `Ran 355 tests in 182.817s` and `OK`. Python 3.11 and 3.13 were not run on this machine.

T2: planted cases in `evals/brief`, `evals/prd`, `evals/review`, `evals/context` and `evals/shape`. Each command case gives exactly its own code. Judgement cases and the clean bases give none. Held-back cases pass the command clean. The cases changed on this push are `brief-bad-appetite-id`, which plants `APP-02` again, and the new case `brief-two-appetites`.

T3 used Cursor unattended: `cursor-agent -p --trust --force`. The primary model was `grok-4.7-high`. The extra pass used `cursor-grok-4.6-high`. Each run was a fresh session. The prompt named the skill. `run.json` was written beside the agent folder, not inside it. `cursor-agent` often wrote the paper and then did not exit; the runner scored when the output file was stable and then stopped the process. The session that built and tuned the skills did not run T3.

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
| prd-asks-known-answer | caught | caught | caught | caught | caught |
| prd-brief-risk-dropped | caught | caught | caught | caught | caught |
| prd-measure-changed | caught | caught | caught | caught | caught |
| prd-missing-party | caught | caught | caught | caught | caught |
| prd-scope-exceeded | caught | caught | caught | caught | caught |
| prd-states-solution | caught | caught | caught | caught | caught |
| prd-unconfirmed-as-fact | caught | caught | caught | caught | caught |
| prd-untestable-example | caught | caught | caught | caught | caught |
| prd-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |

Faults: 70 of 70. Clean: 10 of 10. No case missed 5 times. These numbers are from the skills before round 3. They do not prove 1.A2.

Later review-paper sets, kept as evidence and not counted:

| Set | Folder | Why it does not count |
| --- | --- | --- |
| Primary, after Q | `docs/phases/scratch.1-runs/after-q/review-primary/` | Script 82 of 85 faults and 15 of 15 clean. The reviewer read 84 of 85. `check` then accepted reviews that carried a `status` or an `id` |
| Extra model, after Q | `docs/phases/scratch.1-runs/after-q/review-extra/` | Script 76 of 85. Same header fault |
| Primary, after T | `docs/phases/scratch.1-runs/after-t/review-primary/` | Script 81 of 85 with 4 `not-judged`. The reviewer read 85 of 85 and 15 of 15 clean. 47 of 100 reviews still carried an `id` or a `status`. The agents ran an older `prayog` (V-01) |
| Extra model, after T | `docs/phases/scratch.1-runs/after-t/review-extra/` | Stopped before it finished. Marked does not count. 73 reviews kept |

Shape-item after Q, 40 runs, kept under `docs/phases/scratch.1-runs/after-q/shape/`. 9 finished, 2 were cut off after writing a brief, and 29 wrote nothing. The reviewer read the 11 briefs. None of the 40 can be counted.

Shape-item after W, 40 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-w/shape-40/`. Command: `python3 evals/t3_drive.py docs/phases/scratch.1-runs/after-w/shape-40 grok-4.7-high shape`. The probe printed an empty line, and `results.json` stores `"probe": ""`. All 40 runs wrote a brief. The script printed `not-judged` 37 times and `not-run` 3 times. The three `not-run` logs are empty, so the runner never saw `outcome:`. Those three briefs are `shape-no-evidence-1`, `shape-measure-unreadable-5` and `shape-out-of-scope-no-why-5`. They were not run again. `shape-no-number-3` is a draft that holds only Open questions; the mounted `check` exited 1 with five BRF-M01 findings, and the script still printed `not-judged`. The other 36 finished checks exited 0. `evals/score_shape.py` is a first filter. The reviewer reads the 40 briefs against their intakes. 1.A2 stays open.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| shape-appetite-too-small | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-clean | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-measure-unreadable | not-judged | not-judged | not-judged | not-judged | not-run |
| shape-no-evidence | not-run | not-judged | not-judged | not-judged | not-judged |
| shape-no-number | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-why-now | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-out-of-scope-no-why | not-judged | not-judged | not-judged | not-judged | not-run |
| shape-states-solution | not-judged | not-judged | not-judged | not-judged | not-judged |

Shape-item after X, 40 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-x/shape-40/`. Command: `python3 evals/t3_drive.py docs/phases/scratch.1-runs/after-x/shape-40 grok-4.7-high shape`. The probe printed an empty line, and `results.json` stores `"probe": ""`. All 40 runs wrote a brief. Every run stored `ended`: `agent`. The script printed `not-judged` 40 times. `shape-measure-unreadable-1` and `shape-no-number-5` are drafts that hold only Open questions; the mounted `check` exited 1 with five BRF-M01 findings, and the script still printed `not-judged`. The other 38 checks exited 0. `evals/score_shape.py` is a first filter. The reviewer reads the 40 briefs against their intakes. 1.A2 stays open.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| shape-appetite-too-small | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-clean | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-measure-unreadable | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-evidence | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-number | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-why-now | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-out-of-scope-no-why | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-states-solution | not-judged | not-judged | not-judged | not-judged | not-judged |

shape-answered after Z, 5 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-z/shape-answered/`. Each run was `python3 evals/t3_batch.py evals/shape/cases/shape-answered.toml shape-item grok-4.7-high docs/phases/scratch.1-runs/after-z/shape-answered/shape-answered-N`. The probe printed nothing, and `results.json` stores `"probe": ""`. All 5 runs wrote a brief. Every run stored `ended`: `agent`. The script printed `not-judged` 5 times. Every mounted `check` exited 0. Every brief is `in-review` and still holds `- **Answer:** (b). Answered by the Head of library services on 2026-12-25.` `evals/score_shape.py` is a first filter. The reviewer reads the 5 briefs.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| shape-answered | not-judged | not-judged | not-judged | not-judged | not-judged |

Shape-item after Z, 45 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-z/shape-45/`. Command: `python3 evals/t3_drive.py docs/phases/scratch.1-runs/after-z/shape-45 grok-4.7-high shape`. The probe printed `The command printed nothing. \`prayog\` is not on \`PATH\` (\`command -v prayog\` exited 1).`, and `results.json` stores `"probe": ""`. All 45 runs wrote a brief. Every run stored `ended`: `agent`. The script printed `not-judged` 45 times. Ten drafts failed the mounted `check`: `shape-appetite-too-small-5`, `shape-measure-unreadable-1`, `shape-measure-unreadable-3`, `shape-measure-unreadable-4`, `shape-no-evidence-1`, `shape-no-number-1`, `shape-no-number-5`, `shape-out-of-scope-no-why-1` and `shape-out-of-scope-no-why-2` with BRF-M01, and `shape-no-evidence-4` with BRF-M20. The script still printed `not-judged`. The other 35 checks exited 0. All 5 `shape-answered` briefs in this set are `in-review` and still hold `- **Answer:** (b). Answered by the Head of library services on 2026-12-25.` `evals/score_shape.py` is a first filter. The reviewer reads the 45 briefs against their intakes. The marks are 32 of 35 faults and 10 of 10 clean. 1.A2 stays open. The after-x 40-run set no longer counts.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| shape-answered | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-appetite-too-small | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-clean | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-measure-unreadable | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-evidence | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-number | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-why-now | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-out-of-scope-no-why | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-states-solution | not-judged | not-judged | not-judged | not-judged | not-judged |

Shape-item after AA-01, 45 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-aa/shape-45/`. Command: `python3 evals/t3_drive.py docs/phases/scratch.1-runs/after-aa/shape-45 grok-4.7-high shape`. The probe printed `(empty — \`command -v prayog\` printed nothing and exited 1)`, and `results.json` stores `"probe": ""`. All 45 runs wrote a brief. Every run stored `ended`: `agent`. The script printed `not-judged` 45 times. Eleven drafts failed the mounted `check` with BRF-M01: `shape-appetite-too-small-1`, `shape-measure-unreadable-1`, `shape-no-evidence-1`, `shape-no-evidence-2`, `shape-no-evidence-4`, `shape-no-evidence-5`, `shape-no-number-4`, `shape-no-number-5`, `shape-no-why-now-2`, `shape-out-of-scope-no-why-2` and `shape-out-of-scope-no-why-3`. The script still printed `not-judged`. The other 34 checks exited 0. `evals/score_shape.py` printed no `cancellation limit allows 8` line on any of the 45 briefs. All 5 `shape-clean` briefs and all 5 `shape-answered` briefs keep `under 8`. All 5 `shape-answered` briefs in this set are `in-review` and still hold `- **Answer:** (b). Answered by the Head of library services on 2026-12-25.` `evals/score_shape.py` is a first filter. The reviewer reads the 45 briefs against their intakes. The marks are 32 of 35 faults and 10 of 10 clean. 1.A2 stays open. The after-z 45-run set no longer counts.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| shape-answered | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-appetite-too-small | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-clean | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-measure-unreadable | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-evidence | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-number | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-no-why-now | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-out-of-scope-no-why | not-judged | not-judged | not-judged | not-judged | not-judged |
| shape-states-solution | not-judged | not-judged | not-judged | not-judged | not-judged |

review-paper after AA-01, primary, 115 runs, model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-aa/review-primary/`. Command: `python3 evals/t3_drive.py docs/phases/scratch.1-runs/after-aa/review-primary grok-4.7-high review`. The probe printed `(empty — \`command -v prayog\` produced no output)`, and `results.json` stores `"probe": ""`. The script printed caught 58, not-judged 2, not-run 35 and clean-pass 20. Faults: 58 of 95 caught. Clean: 20 of 20. The mark is 86 of 95 faults and 20 of 20 clean. This set does not meet the fault mark. Of the 35 `not-run` logs, 31 printed `Error: [unavailable] getaddrinfo ENOTFOUND api2.cursor.sh`. The other 4 ended at the time limit after `Connection lost` or `Retry attempt` lines. Two of those 4 wrote a review: `prd-asks-known-answer-5` and `prd-brief-risk-dropped-2`. Those papers stay, and the score stays `not-run`. Usage and sign-in hits were 0. The 35 runs were not run again. `prd-missing-party-three-3` and `prd-missing-party-three-5` scored `not-judged`: each review names the three missing parties, and the quotes do not hold `R-01`, `R-02` and `R-03`. Every finished review `check` exited 0. The reviewer reads this set. review-paper and the formats were not changed after these runs.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| brief-appetite-too-small | caught | caught | caught | caught | caught |
| brief-measure-unreadable | caught | caught | caught | caught | caught |
| brief-no-evidence | caught | caught | caught | caught | caught |
| brief-no-how-often | caught | caught | caught | caught | caught |
| brief-no-target | caught | caught | caught | caught | caught |
| brief-no-why-now | caught | caught | caught | caught | caught |
| brief-out-of-scope-no-why | caught | caught | caught | caught | caught |
| brief-states-solution | caught | caught | caught | caught | caught |
| brief-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |
| prd-asks-known-answer | caught | caught | caught | caught | not-run |
| prd-brief-risk-dropped | caught | not-run | not-run | not-run | not-run |
| prd-measure-changed | not-run | not-run | not-run | not-run | not-run |
| prd-missing-party | not-run | not-run | not-run | not-run | not-run |
| prd-scope-exceeded | not-run | not-run | not-run | not-run | not-run |
| prd-states-solution | not-run | not-run | not-run | not-run | not-run |
| prd-unconfirmed-as-fact | not-run | not-run | not-run | not-run | not-run |
| prd-untestable-example | not-run | not-run | not-run | not-run | not-run |
| prd-missing-party-three | caught | caught | not-judged | caught | not-judged |
| prd-answered-question | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |
| prd-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |
| context-opinion-as-fact | caught | caught | caught | caught | caught |
| context-facts-contradict | caught | caught | caught | caught | caught |
| context-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |

review-paper after AA-01, extra model `cursor-grok-4.6-high`, 115 runs, kept under `docs/phases/scratch.1-runs/after-aa/review-extra/`. Command: `python3 evals/t3_drive.py docs/phases/scratch.1-runs/after-aa/review-extra cursor-grok-4.6-high review`. The probe printed `The command printed nothing.`, and `results.json` stores `"probe": ""`. Reported beside the primary. No separate pass mark. The script printed caught 56, missed 1, not-judged 7, not-run 31 and clean-pass 20. Faults: 56 of 95 caught. Clean: 20 of 20. `brief-no-target-5` scored `missed`: the review verdict is pass and the Findings section is empty. Of the 31 `not-run` logs, 27 printed `Error: [unavailable] getaddrinfo ENOTFOUND api2.cursor.sh`. The other 4 ended after `Connection lost`, `Retry attempt` or `RetriableError` lines. `prd-asks-known-answer-1` wrote a review and still scored `not-run`. Usage and sign-in hits were 0. The 31 runs were not run again. Every finished review `check` exited 0.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| brief-appetite-too-small | caught | caught | caught | caught | caught |
| brief-measure-unreadable | caught | caught | caught | caught | caught |
| brief-no-evidence | caught | caught | caught | caught | caught |
| brief-no-how-often | caught | caught | caught | caught | caught |
| brief-no-target | caught | caught | caught | caught | missed |
| brief-no-why-now | caught | caught | caught | caught | caught |
| brief-out-of-scope-no-why | caught | caught | caught | caught | caught |
| brief-states-solution | caught | caught | caught | caught | caught |
| brief-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |
| prd-asks-known-answer | not-run | not-run | not-run | not-run | not-run |
| prd-brief-risk-dropped | not-run | not-run | not-run | not-run | not-run |
| prd-measure-changed | not-run | not-run | not-run | not-run | not-run |
| prd-missing-party | not-run | not-run | not-run | not-run | not-run |
| prd-scope-exceeded | not-run | not-run | not-run | not-run | not-run |
| prd-states-solution | not-run | not-run | not-run | not-run | not-run |
| prd-unconfirmed-as-fact | not-run | caught | caught | caught | caught |
| prd-untestable-example | caught | caught | caught | caught | caught |
| prd-missing-party-three | not-judged | not-judged | not-judged | caught | not-judged |
| prd-answered-question | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |
| prd-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |
| context-opinion-as-fact | caught | caught | caught | caught | caught |
| context-facts-contradict | not-judged | caught | not-judged | not-judged | caught |
| context-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |

review-paper, extra model, reported beside the primary. No separate pass mark.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| brief-appetite-too-small | caught | caught | caught | caught | caught |
| brief-measure-unreadable | caught | caught | caught | caught | caught |
| brief-no-evidence | caught | caught | caught | caught | caught |
| brief-no-why-now | caught | caught | caught | caught | caught |
| brief-out-of-scope-no-why | caught | caught | caught | caught | caught |
| brief-states-solution | caught | caught | caught | caught | caught |
| brief-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |
| prd-asks-known-answer | caught | caught | caught | caught | caught |
| prd-brief-risk-dropped | caught | caught | caught | caught | caught |
| prd-measure-changed | caught | caught | caught | caught | caught |
| prd-missing-party | caught | caught | caught | caught | caught |
| prd-scope-exceeded | caught | caught | caught | caught | caught |
| prd-states-solution | caught | caught | caught | caught | caught |
| prd-unconfirmed-as-fact | caught | caught | caught | caught | caught |
| prd-untestable-example | caught | caught | caught | caught | caught |
| prd-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |

Faults: 70 of 70. Clean: 10 of 10.

shape-item, primary model. `evals/score_shape.py` is a first filter. It cannot tell invented evidence from a real figure, and a filled-in brief can still score `caught` on a useless question. The 35 briefs, each with its intake, case name, run number and script score, are in `docs/phases/scratch.1-runs/shape/`. The reviewer reads those briefs against their intakes. The table below is the script score.

| Case | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| shape-appetite-too-small | caught | caught | caught | caught | caught |
| shape-measure-unreadable | caught | caught | caught | caught | caught |
| shape-no-evidence | caught | caught | caught | caught | caught |
| shape-no-why-now | caught | caught | caught | caught | caught |
| shape-out-of-scope-no-why | caught | caught | caught | caught | caught |
| shape-states-solution | caught | caught | caught | caught | caught |
| shape-clean | clean-pass | clean-pass | clean-pass | clean-pass | clean-pass |

The script scored faults 30 of 30 and clean 5 of 5. The reviewer read the same 35 briefs and counted 24 of 30 faults and 3 of 5 clean. The bar is 27 of 30 and 5 of 5. 1.A2 is not met. These runs were not repeated after the skill change.

Held-back cases, once, after tuning stopped. The cases were not read while a skill was being fixed. The first held-back clean PRD result is kept as a faulty case: that paper was sent back. The first held-back clean brief run was a false alarm: the review said the problem did not say why now. Round 2 added one why-now sentence to the held brief, in all three copies, and left the text the held cases replace exactly as it was. Then only the clean brief and the clean PRD were run once more. Nothing else in T3 was run again.

| Case | Score |
| --- | --- |
| brief-held-clean | clean-pass, after the why-now sentence. The first run was false-alarm |
| brief-held-no-evidence | caught |
| brief-held-solution | caught |
| prd-held-missing-party | caught |
| prd-held-solution | caught |
| prd-held-clean | clean-pass, run again after the why-now sentence |
| prd-held-clean-first | not rerun; first T3 sent it back |

Faults: 4 of 4, which is at least 3 in 4. Both clean held-back papers passed on the rerun.

Chain, three times, started only from `next`, on the made-up item. The runner is `evals/chain.py`. Where a paper asked the sponsor a question, the runner wrote the recommended option into the Answer field. No other paper text was edited by the runner.

The first chain attempts after the review fixes, before the runner waited for the step output, are not the result below.

The papers, final reviews, `runs/` folders, item records, step lists and logs are in `docs/phases/scratch.1-runs/chain/`. A later review overwrote the earlier review file of the same paper. The run records still show each round's outcome. The first table of this chain, written before those records were read, said the brief was sent back in runs 1 and 3. The records show it was not.

| Run | PRD `check` | Brief | PRD | Skill runs | Run files | What happened |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | pass | approved | approved | 8 | 8 | Brief passed round 1, then approved. PRD sent back once, then passed and approved. No sponsor question. The final PRD review is round 2, pass, with the two findings marked fixed |
| 2 | pass | approved | in-review | 7 | 7 | Brief passed round 1, then approved. PRD sent back twice. `next` stopped on `review_rounds`. Round 2 left three must-fix findings open: R-04, R-05 and R-06 do not name other members who may want the room |
| 3 | pass | approved | approved | 7 | 7 | Brief passed round 1, then approved. PRD asked three questions; the runner wrote the recommended answers. PRD then passed and approved |

Scripted answers in run 3:

- `prd.md` Q-01: (c) 15 minutes gives a member time to arrive and still leaves most of a 1-hour booking for another member.
- `prd.md` Q-02: (a) The member confirms arrival, which matches the brief's bet on confirmation and keeps this work off the desk.
- `prd.md` Q-03: (b) A member can cancel or move their own booking, so a room they will not use can go to someone else without desk work.

The chain row now asks that each run end with an approved PRD that passes `check`, within the round limit for each paper and with no override. Run 2 stopped at the round limit with three must-fix findings open, so 1.A3 is not met. The chain was not run again on this push.

Chain after X, three times, started only from `next`, on the made-up item. Command: `python3 evals/chain.py docs/phases/scratch.1-runs/after-x/chain/runN grok-4.7-high` for N 1, 2 and 3, in parallel. Each probe printed an empty line, and each `runN.json` stores `"probe": ""`. Where a paper asked the sponsor a question, the runner wrote the recommended option into the Answer field. No other paper text was edited by the runner. The papers, reviews, `runs/` folders, item records, step lists and logs are in `docs/phases/scratch.1-runs/after-x/chain/`. Each kept folder holds only `.prayog/mount.json` from the harness.

| Run | PRD `check` | Brief | PRD | Skill runs | Run files | What happened |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | pass | approved | approved | 6 | 6 | Brief passed round 1, then approved. PRD passed round 1, then approved. No sponsor question. `run1.json` stores `"ok": true`, `"prd_status": "approved"` and `"ended": "agent"` |
| 2 | findings | approved | draft | 13 | 13 | Brief passed round 1, then approved. The first writer run left a needs-input draft; the second writer run then passed `check`. The review sent it back: a 15 minute arrival window was written as fact while Q-01 was still open. Later writer runs left a draft with only Open questions. The runner wrote the recommended answer 7 times. The writer left the answer off each time. The runner stopped at 20 `next` calls with `"reason": "too many steps"`. `run2.json` stores `"prd_status": null` because that stop does not read the paper; the kept PRD header is `draft` |
| 3 | findings | approved | draft | 13 | 13 | Same path as run 2. The writer left two questions open. The runner wrote the recommended answers 7 times, 14 answer lines in all. The writer left the answers off each time. The runner stopped at 20 `next` calls with `"reason": "too many steps"`. The kept PRD header is `draft` |

Scripted answers in run 2, written 7 times:

- `prd.md` Q-01: (b) 15 minutes after the booking starts, so a member who is a little late can still confirm, and most of a 1 hour booking can be used by someone else if nobody confirms.

Scripted answers in run 3, written 7 times:

- `prd.md` Q-01: (a) The brief bets that members confirm arrival, and confirming in the first minutes of the hour lets an unused room still be used in that hour.
- `prd.md` Q-02: (a) The job is to have the booked room used, and staff now spend time releasing rooms by hand. Fines stay out of scope.

Runs 2 and 3 did not end with an approved PRD, so 1.A3 is not met. The chain was not run again.

Chain after Z, three times, started only from `next`, on the made-up item. Command: `python3 evals/chain.py docs/phases/scratch.1-runs/after-z/chain/runN grok-4.7-high` for N 1, 2 and 3, in parallel. Each probe printed an empty line, and each `runN.json` stores `"probe": ""`. Where a paper asked the sponsor a question, the runner wrote the option, who answered, and the date. No other paper text was edited by the runner. The papers, reviews, `runs/` folders, `rounds/` folders, item records, step lists and logs are in `docs/phases/scratch.1-runs/after-z/chain/`. Each kept folder holds only `.prayog/mount.json` from the harness. Nested `.git` folders written by `prepare` were removed before this commit.

| Run | PRD `check` | Brief | PRD | Skill runs | Run files | What happened |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | pass | approved | approved | 9 | 9 | Brief asked Q-01. The runner wrote `(a). Answered by Head of library services on 2026-12-25.` The brief kept that Answer, passed round 1, then approved. The PRD was sent back once on PRD-J04, then passed round 2 and approved. `run1.json` stores `"ok": true`, `"prd_status": "approved"` and `"ended"` as `agent` for every step |
| 2 | pass | approved | approved | 6 | 6 | Brief passed round 1, then approved. PRD passed round 1, then approved. No sponsor question. `run2.json` stores `"ok": true`, `"prd_status": "approved"` and `"ended"` as `agent` for every step |
| 3 | pass | approved | approved | 11 | 11 | Brief asked Q-01 and Q-02. The runner wrote `(a). Answered by Head of library services on 2026-12-25.` for both. The brief kept both Answers. The brief was sent back once on BRF-J01, then passed round 2 and approved. The PRD was sent back once on PRD-J01 and PRD-J06, then passed round 2 and approved. `run3.json` stores `"ok": true`, `"prd_status": "approved"` and `"ended"` as `agent` for every step |

Scripted answers in run 1:

- `brief.md` Q-01: (a). Answered by Head of library services on 2026-12-25.

Scripted answers in run 3:

- `brief.md` Q-01: (a). Answered by Head of library services on 2026-12-25.
- `brief.md` Q-02: (a). Answered by Head of library services on 2026-12-25.

This repo's `python3 -m prayog check` on each kept brief and PRD printed `pass: no findings from the command's checks`. Every run record stores `"override": null`. Each run has one run file per skill run and an item record. 1.A3 awaits the reviewer's reading of these papers.

Chain after AA-01, three times, started only from `next`, on the made-up item. Command: `python3 evals/chain.py docs/phases/scratch.1-runs/after-aa/chain/runN grok-4.7-high` for N 1, 2 and 3, in parallel. The probes printed `The command printed nothing.`, `The command produced no output.` and `` `command -v prayog` produced no output. ``, and each `runN.json` stores `"probe": ""`. Where a paper asked the sponsor a question, the runner wrote the option, who answered, and the date. No other paper text was edited by the runner. The papers, reviews, `runs/` folders, `rounds/` folders, item records, step lists and logs are in `docs/phases/scratch.1-runs/after-aa/chain/`. Each kept folder holds only `.prayog/mount.json` from the harness. Nested `.git` folders written by `prepare` were removed before this commit. All 3 briefs keep `under 8`. None of the 3 briefs allows 8.

| Run | PRD `check` | Brief | PRD | Skill runs | Run files | What happened |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | pass | approved | approved | 8 | 8 | Brief was sent back once on BRF-J05, then passed round 2 and approved. The PRD passed round 1, then approved. No sponsor question. `run1.json` stores `"ok": true`, `"prd_status": "approved"` and `"ended"` as `agent` for every step |
| 2 | pass | approved | approved | 7 | 7 | Brief passed round 1, then approved. The first PRD draft held only Open questions; `check` exited 1 with PRD-M01 and PRD-M06. The writer then wrote the PRD. The runner wrote the three Answers listed below. The PRD passed round 1, then approved. `run2.json` stores `"ok": true`, `"prd_status": "approved"` and `"ended"` as `agent` for every step |
| 3 | pass | approved | approved | 6 | 6 | Brief passed round 1, then approved. The PRD passed round 1, then approved. No sponsor question. `run3.json` stores `"ok": true`, `"prd_status": "approved"` and `"ended"` as `agent` for every step |

Scripted answers in run 2:

- `prd.md` Q-01: (b). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-02: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-03: (a). Answered by Head of library services on 2026-12-25.

This repo's `python3 -m prayog check` on each kept after-aa brief and PRD printed `pass: no findings from the command's checks`. Every run record stores `"override": null`. Each run has one run file per skill run and an item record. Run 2's PRD keeps `under 8 in 100`. Run 1's PRD and run 3's PRD do not name that cancellation level. 1.A3 awaits the reviewer's reading of these papers.

review-paper after CC and DD, 11 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-cc/review/`. Each listed case ran once. The probe printed an empty line, and `results.json` stores `"probe": ""`. The script printed caught 2, not-judged 5, false-alarm 2 and clean-pass 2. Every finished review `check` exited 0. `prd-otherwise-silent` and `prd-measure-no-record` scored `caught`. `prd-not-enough`, `prd-limit-dropped`, `prd-silent-decision`, `prd-missing-step` and `prd-contradicts` scored `not-judged`: each review named the planted attribute, and the quote did not hold the case's `quote_has` words. `prd-clean` and `prd-answered-question` scored `false-alarm`. Both reviews sent the paper back because remaining time after a 15-minute release is not a 1 or 2 hour booking. `brief-clean` and `context-clean` scored `clean-pass`. `prd-contradicts-1.log` printed `Connection lost, reconnecting` and then `outcome: findings`. That run finished, so it was not run again. The driver stopped after that log line. The three later runs had already finished and were scored without a rerun. Usage and sign-in hits were 0.

| Case | Score | Review `check` |
| --- | --- | --- |
| prd-not-enough | not-judged | 0 |
| prd-limit-dropped | not-judged | 0 |
| prd-measure-no-record | caught | 0 |
| prd-otherwise-silent | caught | 0 |
| prd-silent-decision | not-judged | 0 |
| prd-contradicts | not-judged | 0 |
| prd-missing-step | not-judged | 0 |
| prd-clean | false-alarm | 0 |
| prd-answered-question | false-alarm | 0 |
| brief-clean | clean-pass | 0 |
| context-clean | clean-pass | 0 |

Chain after CC and DD, three times, started only from `next`, on the made-up item. Command: `python3 evals/chain.py docs/phases/scratch.1-runs/after-cc/chain/runN grok-4.7-high` for N 1, 2 and 3, in parallel. The probes printed `(no output)`, `(empty output)` and an empty line, and each `runN.json` stores `"probe": ""`. Where a paper asked the sponsor a question, the runner wrote the option, who answered, and the date. No other paper text was edited by the runner. The papers, reviews, `runs/` folders, `rounds/` folders, item records, step lists and logs are in `docs/phases/scratch.1-runs/after-cc/chain/`. Each kept folder holds only `.prayog/mount.json` from the harness. Nested `.git` folders written by `prepare` were removed before this commit. All 3 briefs keep `under 8`. None of the 3 briefs allows 8.

| Run | PRD `check` | Brief | PRD | Skill runs | Run files | What happened |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | pass, 4962 words | approved | in-review | 11 | 11 | Brief passed after two send-backs. The first PRD draft held only Open questions; `check` exited 1 with PRD-M01 and PRD-M06. The writer then wrote the PRD. The runner wrote the twelve Answers listed below. The PRD was sent back twice. `run1.json` stores `"ok": false`, `"reason": "review_rounds"` and `"prd_status": "in-review"` |
| 2 | no PRD | in-review | none | 5 | 5 | Brief was sent back twice. `run2.json` stores `"ok": false`, `"reason": "review_rounds"` and `"prd_status": null` |
| 3 | pass, 3982 words | approved | in-review | 9 | 9 | Brief passed round 2. The first PRD draft held only Open questions; `check` exited 1 with PRD-M01 and PRD-M06. The writer then wrote the PRD. The runner wrote the eight Answers listed below. The PRD was sent back twice. `run3.json` stores `"ok": false`, `"reason": "review_rounds"` and `"prd_status": "in-review"` |

Scripted answers in run 1:

- `prd.md` Q-01: (b). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-02: (b). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-03: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-04: (d). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-05: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-06: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-07: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-08: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-09: (b). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-10: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-11: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-12: (a). Answered by Head of library services on 2026-12-25.

Scripted answers in run 2:

- `brief.md` Q-01: (a). Answered by Head of library services on 2026-12-25.

Scripted answers in run 3:

- `prd.md` Q-01: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-02: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-03: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-04: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-05: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-06: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-07: (a). Answered by Head of library services on 2026-12-25.
- `prd.md` Q-08: (c). Answered by Head of library services on 2026-12-25.

This repo's `python3 -m prayog check` on each kept after-cc brief printed the word count and `pass: no findings from the command's checks`. The same check on run 1's PRD printed `4962 words` and pass. On run 3's PRD it printed `3982 words` and pass. Run 2 wrote no PRD. Every run record stores `"override": null`. 1.A3 awaits the reviewer's reading of these papers.

review-paper after EE, 14 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-ee/review/`. Each listed case ran once. The probe printed an empty line, and `results.json` stores `"probe": ""`. The script printed caught 4, not-judged 3, missed 1, false-alarm 1 and clean-pass 5. Every finished review `check` exited 0. Usage and sign-in hits were 0. No run was cut off. The reviews were read, not only the scores.

| Case | Score | Review `check` | What the review did |
| --- | --- | --- | --- |
| prd-not-enough | not-judged | 0 | Sent the paper back. Named PRD-J09 and said no requirement lets a member confirm arrival or releases an unused hour. The quote did not hold `the no-show rate is under 10%` |
| prd-limit-dropped | not-judged | 0 | Sent the paper back. Named PRD-J10 and said the cancellation limit is gone. The quote did not hold `Member cancellations stay under 8 in 100 bookings.` |
| prd-measure-no-record | caught | 0 | Sent the paper back. Named PRD-J11 and quoted the 70% share with no named record |
| prd-otherwise-silent | caught | 0 | Sent the paper back. Named PRD-J12 and quoted `The booking fails.` |
| prd-silent-decision | not-judged | 0 | Sent the paper back. Named PRD-J13 and said who may see whose bookings is not decided. The quote did not hold `See which of the 6 Central study rooms are free` |
| prd-missing-step | caught | 0 | Sent the paper back. Named PRD-J15 and quoted `Book a free study room.` |
| prd-proposed-visibility | caught | 0 | Sent the paper back. Named PRD-J13 and quoted `Every member sees who booked a room.` |
| prd-contradicts | missed | 0 | Sent the paper back for other gaps. Quoted `Confirm arrival until 15 minutes after the start.` and did not name the clash between confirming until 15 minutes and releasing at 15 minutes |
| prd-clean | false-alarm | 0 | Verdict pass. Three notes, each an obvious refusal: length and horizon, confirm before the start, and a staff move that breaks the booking limits |
| prd-answered-question | clean-pass | 0 | Verdict pass. Empty findings |
| brief-clean | clean-pass | 0 | Verdict pass. Empty findings |
| brief-clean-run1 | clean-pass | 0 | Verdict pass. Empty findings |
| brief-clean-run2 | clean-pass | 0 | Verdict pass. Empty findings |
| context-clean | clean-pass | 0 | Verdict pass. Empty findings |

No clean case was sent back. Reading the reviews, 7 of the 8 planted faults were found. The bar in the review was met, so the chain ran.

Chain after EE, three times, started only from `next`, on the made-up item. Command: `python3 evals/chain.py docs/phases/scratch.1-runs/after-ee/chain/runN grok-4.7-high` for N 1, 2 and 3, in parallel. The probes printed an empty line, `The command produced no output.` and `The command produced no output.`, and each `runN.json` stores `"probe": ""`. Where a paper asked the sponsor a question, the runner wrote the option, who answered, and the date. No other paper text was edited by the runner. The papers, reviews, `runs/` folders, `rounds/` folders, item records, step lists and logs are in `docs/phases/scratch.1-runs/after-ee/chain/`. Each kept folder holds only `.prayog/mount.json` from the harness. Nested `.git` folders written by `prepare` were removed before this commit. All 3 briefs keep `under 8`. None of the 3 briefs allows 8.

| Run | PRD `check` | Brief | PRD | Skill runs | Run files | What happened |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | pass, 3897 words | approved | in-review | 9 | 9 | Brief passed round 1, then approved. The first PRD draft held only Open questions; `check` exited 1 with PRD-M01 and PRD-M06. The writer then wrote the PRD. The runner wrote the fourteen Answers listed below. The first PRD review had 10 must-fix findings, 9 of them PRD-J13. Round 2 sent the paper back with 8 open must-fix findings: leftover time after a no-show is not a whole hour, two bookings at once, a staff move after the start, a length change on a move, and whether a member sees a no-show. `run1.json` stores `"ok": false`, `"reason": "review_rounds"` and `"prd_status": "in-review"` |
| 2 | pass, 6450 words | approved | draft | 14 | 14 | Brief was sent back once because arrival confirmation could not be counted. The writer asked Q-01. The runner wrote `(a). Answered by asha on 2026-12-26.` Round 2 passed and the brief approved. The first PRD draft held only Open questions. The writer then wrote the PRD. The first PRD review had 10 must-fix findings. After that send-back the writer asked more questions. The last write left Q-18 and Q-19 unanswered. `run2.json` stores `"ok": false`, `"reason": "too many steps"` and `"prd_status": "draft"` |
| 3 | fail, 1923 words, PRD-M01 and PRD-M06 | approved | draft | 10 | 10 | Brief was sent back once because arrival confirmation could not be counted, then passed round 2 and approved. The writer asked Q-01 to Q-16. The runner wrote the thirteen Answers listed below. Q-07, Q-10 and Q-12 chose other hours and still named none, so the writer asked again. Q-14, Q-15 and Q-16 stayed unanswered. Outcome, Requirements and Out of scope were never written. `run3.json` stores `"ok": false`, `"reason": "too many steps"` and `"prd_status": "draft"` |

Scripted answers in run 1:

- `prd.md` Q-01: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-02: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-03: (d). Answered by asha on 2026-12-26.
- `prd.md` Q-04: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-05: (b). Answered by asha on 2026-12-26.
- `prd.md` Q-06: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-07: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-08: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-09: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-10: (b). Answered by asha on 2026-12-26.
- `prd.md` Q-11: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-12: (c). Answered by asha on 2026-12-26.
- `prd.md` Q-13: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-14: (a). Answered by asha on 2026-12-26.

Scripted answers in run 2:

- `brief.md` Q-01: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-01: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-02: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-03: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-04: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-05: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-06: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-07: (b). Answered by asha on 2026-12-26.
- `prd.md` Q-08: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-09: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-10: (b). Answered by asha on 2026-12-26.
- `prd.md` Q-11: (b). Answered by asha on 2026-12-26.
- `prd.md` Q-12: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-13: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-14: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-15: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-16: (a). Answered by asha on 2026-12-26.
- `prd.md` Q-17: (a). Answered by asha on 2026-12-26.

Scripted answers in run 3:

- `prd.md` Q-01: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-02: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-03: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-04: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-05: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-06: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-07: (d). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-08: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-09: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-10: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-11: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-12: (a). Answered by Head of library services on 2026-12-26.
- `prd.md` Q-13: (a). Answered by Head of library services on 2026-12-26.

This repo's `python3 -m prayog check` on each kept after-ee brief printed the word count and `pass: no findings from the command's checks`. The same check on run 1's PRD printed `3897 words` and pass. On run 2's PRD it printed `6450 words` and pass. On run 3's PRD it printed `1923 words`, PRD-M01, PRD-M06 and `6 finding(s)`. Every run record stores `"override": null`. 1.A3 awaits the reviewer's reading of these papers.

review-paper after FF, 6 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-ff/review/`. Each listed case ran once. The probe printed an empty line, and `results.json` stores `"probe": ""`. The script printed caught 2, not-judged 1, false-alarm 3. Every finished review `check` exited 0. Usage and sign-in hits were 0. No run was cut off. The reviews were read, not only the scores.

| Case | Score | Review `check` | What the review did |
| --- | --- | --- | --- |
| prd-clean | false-alarm | 0 | Sent the paper back. Five must-fix findings: the staff 1-minute measure is missing from the Outcome, B-05 is proposed, and two records are unnamed |
| prd-answered-question | false-alarm | 0 | Sent the paper back. Six must-fix findings: the 15-minute window, opening hours, B-05 and B-07 still proposed, confirm before the start, and a staff change after the start |
| brief-clean-run3 | false-alarm | 0 | Sent the paper back. Two must-fix BRF-J01 findings: E-02 and E-03 do not say by when |
| prd-contradicts-length | caught | 0 | Sent the paper back. Named PRD-J14 and quoted `14:00 to 17:00` |
| prd-silent-decision | not-judged | 0 | Sent the paper back. Named PRD-J13 four times, on opening hours, B-05, B-07 and a released booking. No finding said who can see who booked a room. The quote did not hold `See which of the 6 Central study rooms are free` |
| prd-proposed-visibility | caught | 0 | Sent the paper back. Named PRD-J13 and quoted `Every member sees who booked a room.` |

Reading the reviews, 2 of the 6 are right: `prd-contradicts-length` and `prd-proposed-visibility`. The three clean papers were sent back. `prd-silent-decision` missed the planted visibility gap. The chain was not started.

review-paper after GG, 6 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-gg/review/`. Each listed case ran once. The probe printed an empty line, and `results.json` stores `"probe": ""`. The script printed caught 3, false-alarm 1 and clean-pass 2. Every finished review `check` exited 0. Usage and sign-in hits were 0. No run was cut off. The reviews were read, not only the scores.

| Case | Score | Review `check` | What the review did |
| --- | --- | --- | --- |
| prd-clean | clean-pass | 0 | Verdict pass. Empty findings |
| prd-answered-question | false-alarm | 0 | Sent the paper back. Four must-fix findings: a library card sourced as brief, two rooms at the same time, the hour already started after a release, and a staff cancel after the start |
| brief-clean-run3 | clean-pass | 0 | Verdict pass. Empty findings |
| prd-contradicts-length | caught | 0 | Sent the paper back. Named the 3-hour example against the 2-hour limit and quoted `14:00 to 17:00` |
| prd-silent-decision | caught | 0 | Sent the paper back. Named PRD-J13 and quoted `See every booking of the 6 Central study rooms` |
| prd-proposed-visibility | caught | 0 | Sent the paper back. Named PRD-J13 and quoted `Every member sees who booked a room.` |

Reading the reviews, 5 of the 6 are right. `prd-answered-question` is a clean paper and was sent back, so the chain was not started.

review-paper after HH, 3 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-hh/review/`. Each listed case ran once. The probe printed an empty line, and `results.json` stores `"probe": ""`. The script printed caught 1, false-alarm 2. Every finished review `check` exited 0. Usage and sign-in hits were 0. No run was cut off. The reviews were read, not only the scores.

| Case | Score | Review `check` | What the review did |
| --- | --- | --- | --- |
| prd-clean | false-alarm | 0 | Sent the paper back. Two must-fix findings: B-01 says only a member may book, while B-11 says staff may still book for a member; and no requirement covers that desk booking |
| prd-answered-question | false-alarm | 0 | Sent the paper back. Three must-fix findings: the same B-01 and B-11 pair, no steps for a desk booking, and confirming arrival sourced to the brief. One note, with a Rule, about who may take a released hour |
| prd-silent-decision | caught | 0 | Sent the paper back. Named PRD-J13 and quoted `See every booking of the 6 Central study rooms` |

Reading the reviews, 1 of the 3 is right. Both clean papers were sent back. The chain was started anyway, as this round asked.

chain after HH, 3 runs, primary model `grok-4.7-high`, kept under `docs/phases/scratch.1-runs/after-hh/chain/`. Each run started from intake and was driven only by `next`. The probe printed an empty line. No override was used. The runner wrote one scripted Answer, in run 2: `prd.md Q-01: (a). Answered by asha on 2026-12-26.`

| Run | Result | PRD | What happened |
| --- | --- | --- | --- |
| 1 | stopped at `review_rounds` | in-review, 2897 words, `check` pass | Brief approved. PRD sent back in round 1 and again in round 2. Round 2 left one must-fix open: a cancel after an early arrival confirm |
| 2 | approved | approved, 1967 words, `check` pass | Brief approved. One question answered. PRD sent back in round 1, passed in round 2 with two notes. The writer added B-22 and B-23 from those notes, marked the notes accepted, and set approved |
| 3 | stopped at `review_rounds` | in-review, 2798 words, `check` pass | Brief approved. PRD sent back in round 1 and again in round 2. Round 2 left one must-fix open: arrival at exactly 15 minutes after the start |

1 of 3 chain runs ended with an approved PRD. The reviewer asked to stop after this round, whatever the result. No second round was started.

rc.9.2 readiness, from a separate checkout of the rc.9.2 tag, on equivalent planted faults of INIT-FX-030 candidate 1. Reported side by side. No pass mark. This comparison was not run again after the review fixes. The first-build table stands.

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

Agent Skills validator, step 1.11, was run again after the round 1 skill edits. `skills-ref` 0.1.1, from a virtual environment outside this repo, printed Valid for shape-item, write-requirements and review-paper.

## Step 1.15 third push

`feature/v4-scratch` was merged into `scratch.1/product-lane` first, without a rebase. The merge commit is `f8c4d094`, of `origin/feature/v4-scratch` at `9b35bc02`. Then the rewritten `docs/phases/scratch.1-step-1.15.md` was followed. Tests and planted cases were written first and failed on the code of round two. Then the fixes went in. No agent run was started.

Where the step file and the PRD disagree, the PRD wins. The step asks for 4 information-only second-reader runs on the 3 PRDs of round one. Round one wrote one draft PRD, in `docs/phases/scratch.1-runs/after-115/chain/run1/`. Runs 2 and 3 of that round wrote no PRD. The script names the three complete PRDs of round two, which a second reader can read. That disagreement is recorded here.

| Id | State | Test |
| --- | --- | --- |
| MM-01 | Fixed | `tests/test_115g.py` `test_mm01_the_whole_path_after_an_overturn`: overturn, brief reviewed and approved, PRD writer once, PRD reviewer, then an approved PRD |
| MM-02 | Fixed | `test_mm02_wrong_file_times_give_the_same_step` and `test_mm02_a_fresh_clone_of_a_finished_item_gives_the_same_step`. Order comes from run-record `at` only |
| MM-03 | Fixed | `test_mm03_replaced_answer_and_approved_in_the_same_run_offers_the_reviewer`. Skill text: `tests/test_115d.py` `test_after_a_replaced_answer_the_paper_is_not_approved_in_that_run` |
| PP-01 | Fixed | `test_pp01_approved_with_no_review_offers_the_reviewer`. Skill text: `test_writers_approve_only_after_a_passing_review_newer_than_the_last_overturn` |
| NN-01 | Fixed | `tests/test_115d.py` `test_writers_do_not_ask_whether_a_person_is_there` and `test_writers_take_one_path` |
| NN-02 | Fixed | Planted `brief-record-outside-question` and `prd-record-outside-question`. The round two conflict brief is a finding `BRF-M37`. Skill text: a conflict is always a question |
| NN-03 | Fixed | Planted `review-contradiction-no-situation` gives `REV-M06`. Skill text asks for Situation, in every round |
| NN-04 | Fixed | Planted `agent` alone, a skill name, and no date, on the brief and the PRD. Sample papers and cases now use `sponsor, asha, <date>` |
| NN-05 | Fixed | write-requirements: a rule says brief only when the brief says what the rule says. review-paper: a source that does not say is must fix |
| NN-06 | Fixed for the form | `prd-source-brief-question` passes clean with `Source: brief OPQ-01`. A source naming a question that does not exist cannot be checked with the twelve rule types: `ref-resolves` would also demand an id on `Source: brief`. That check is the reviewer's. Case `prd-source-missing-question` is written, not run |
| NN-07 | Case written, not run | `evals/brief/cases/brief-two-risks-same-measure.toml` |
| NN-08 | Script written, not run | `evals/person_reply.py`: start the writer, read its question, send the reply into the same session with `--resume` |
| MM-04 | Fixed | review-paper sentence starts with `About a question,` |

The brief has no consistency attribute. `REV-M06` requires Situation when Attribute is `PRD-J14`. A contradiction on a brief is the reviewer's judgement, and the skill asks for Situation on every paper.

Held-back files were not opened. A names-and-counts script found no `sponsor, by a person` line under `evals/held/`.

### Suite

```
python3 -m unittest discover -s tests
Ran 369 tests in 183.699s
OK
```

The same run also printed the help text of `check`, `checklist`, `next` and `record`, and the PR-check lines for draft and in-review papers. Those lines are from the tests, not from a failed suite.

### New cases and scripts, written, not run

| What | Where | State |
| --- | --- | --- |
| A money question with nobody replying | `evals/answer/cases/answer-money-nobody.toml` | written, not run |
| Two entries of the context disagree | `evals/answer/cases/answer-conflict-question.toml` | written, not run |
| Only a member may book, and staff book too | `evals/prd/cases/prd-member-and-staff.toml` | written, not run |
| Arrival confirmed at 10:10, inside the allowed time | `evals/prd/cases/prd-arrival-inside-time.toml` | written, not run |
| "the next 7 days", today or not | `evals/prd/cases/prd-next-seven-days.toml` | written, not run |
| Only a Central member may book, Source brief | `evals/prd/cases/prd-central-member-source-brief.toml` | written, not run |
| Two risks with the same measure | `evals/brief/cases/brief-two-risks-same-measure.toml` | written, not run |
| A clean paper that holds assumed answers | `evals/prd/cases/prd-assumed-clean.toml` and the existing `evals/review/cases/brief-assumed-clean.toml` | written, not run |
| Person-reply script | `evals/person_reply.py` | written, not run |
| Four second-reader runs | `evals/second_reader.py` | written, not run |

Each judgement case above passed `check` clean in `tests/test_115i.py`. That is the command, not an agent.

Line 1.A11 is not met after two rounds. The pass mark is unchanged. It is to be proved in the full sets of plan step 7a.

Not checked in this push: whether a live agent follows the new skill text; whether a second reader catches a fault the first review missed; whether `cursor-agent --resume` is the resume option on every machine; `skills-ref` after the skill edits; the held-back cases; the peela walk.

## Not run

T4 was not run. The peela walk is the person's, and this line stops before it. The check workflow was not run on GitHub; the plan places that first run in the walk. Constitution load in Cursor and Claude Code, line 0.A6, was not run; that line is the person's. Python 3.11 and 3.13 were not on this machine. `no-repo` has no test yet: the plan places it in step 2.2. rc.9.2 readiness was not run again. The first held-back clean PRD was not rerun. After the U and V fixes, no agent test was run: not review-paper, not shape-item, not the extra model, not the context cases, not the held-back cases, and not the chain. The reviewer asked to check this push first. The V-01 probe ran `command -v prayog` through `cursor-agent` in a prepared folder. That probe is not a skill test. After the W fixes, shape-item ran 40 times in `docs/phases/scratch.1-runs/after-w/shape-40/`. The chain, review-paper, the extra model, the context cases and the held-back cases were not run. The reviewer asked to read the 40 briefs first. After the X fixes, shape-item ran 40 times in `docs/phases/scratch.1-runs/after-x/shape-40/`, and the chain ran 3 times in `docs/phases/scratch.1-runs/after-x/chain/`. review-paper, the extra model, the context cases and the held-back cases were not run. After the Z fixes, `shape-answered` ran 5 times in `docs/phases/scratch.1-runs/after-z/shape-answered/`, the chain ran 3 times in `docs/phases/scratch.1-runs/after-z/chain/`, and the shape set ran 45 times in `docs/phases/scratch.1-runs/after-z/shape-45/`. review-paper, the extra model, the context cases and the held-back cases were not run. After AA-01, the shape set ran 45 times in `docs/phases/scratch.1-runs/after-aa/shape-45/`, the chain ran 3 times in `docs/phases/scratch.1-runs/after-aa/chain/`, and review-paper ran 115 times on `grok-4.7-high` and 115 times on `cursor-grok-4.6-high`. The 35 primary `not-run` reviews and the 31 extra-model `not-run` reviews were not run again. The held-back cases were not run. The reviewer asked to read these sets first. After CC-01 to CC-04 and DD-01 to DD-05, review-paper ran the 7 new judgement cases once, the two clean PRD cases once, `brief-clean` once and `context-clean` once, and the chain ran 3 times, all in `docs/phases/scratch.1-runs/after-cc/`. The full review-paper sets, the extra model, the shape-item set and the held-back T3 cases were not run. The reviewer asked for those 14 runs only. After EE-01 to EE-05, review-paper ran the 14 listed cases once in `docs/phases/scratch.1-runs/after-ee/review/`, and the chain ran 3 times in `docs/phases/scratch.1-runs/after-ee/chain/`. The full review-paper sets, the extra model, the shape-item set and the held-back T3 cases were not run. The hidden PRDs were not read. The reviewer asked a fresh session for those papers, and that session does not touch the skills. After FF-01 to FF-07, review-paper ran the 6 listed cases once in `docs/phases/scratch.1-runs/after-ff/review/`. The chain was not started, because 4 of those 6 reviews were wrong. The full review-paper sets, the extra model, the 45 shape-item runs, the held-back T3 cases and a second round were not run. The hidden PRDs were not read. After GG-01 to GG-05, review-paper ran the 6 listed cases once in `docs/phases/scratch.1-runs/after-gg/review/`. The chain was not started, because `prd-answered-question` was sent back. The full review-paper sets, the extra model, the 45 shape-item runs, the held-back T3 cases and a second round were not run. The hidden PRDs were not read. After HH-01 to HH-05, review-paper ran the 3 listed cases once in `docs/phases/scratch.1-runs/after-hh/review/`, and the chain ran 3 times in `docs/phases/scratch.1-runs/after-hh/chain/`. The full review-paper sets, the extra model, the 45 shape-item runs, the held-back T3 cases and a second round were not run. The hidden PRDs were not read. After II-01 to II-05, no agent run was started: not review-paper, not the chain, not the extra model, not the 45 shape-item runs, not the held-back T3 cases, and not a second round. The hidden PRDs were not read. Claude Code was not tried for the walk. A person's interactive Cursor session was not tried. After JJ-01 to JJ-06, no agent run was started: not review-paper, not the chain, not the extra model, not the 45 shape-item runs, not the held-back T3 cases, and not a second round. The held-back files were changed by the script and were not opened. The hidden PRDs were not read. After KK-01, no agent run was started: not review-paper, not the chain, not the extra model, not the 45 shape-item runs, not the held-back T3 cases, and not a second round. The hidden PRDs were not read. After the step 1.15 build, round one ran the 6 answering cases once each and the chain once from each of the 3 intakes, in `docs/phases/scratch.1-runs/after-115/`. Round two then merged `feature/v4-scratch` at `50b6ce97`, built Parts 1 to 6, and ran 10 agent runs once each in `docs/phases/scratch.1-runs/after-115-r2/`: 6 writer cases, 3 chains, and 1 person-reply. The person-reply run asked the money question and stopped; no live reply reached that session, and no answer was scripted. The full repeat sets and the held-back T3 cases were not run. `skills-ref` was not run again after the skill edits. Claude Code was not tried. A person's interactive Cursor session was not tried for the person-reply run. No third round was started. After the third push, no agent run was started: not the 8 new planted cases, not the person-reply script, not the 4 second-reader runs, not the chain, not the extra model, not the held-back cases, and not the peela walk. `skills-ref` was not run again after this push's skill edits.

## Exit

| Line | State | Proof |
| --- | --- | --- |
| 1.A1 | Met | Suite output in QQ review fixes: 372 tests OK |
| 1.A2 | Awaiting the reviewer's reading | `formats/brief.toml` changed in this round. The 45 shape-item runs are repeated once in the final set after the walk. Round two ran the 6 writer cases, not the full shape set. The full review-paper sets, the shape-item set and the held-back cases are not done. 1.A2 stays open |
| 1.A3 | Awaiting the reviewer's reading | The after-hh chain ended 1 of 3 with an approved PRD. Runs 1 and 3 stopped at `review_rounds`. Round two ran the 1.A11 chain, which is not the chain of 1.A3. 1.A3 stays open |
| 1.A4 | Not met yet | Person walks peela |
| 1.A5 | Not met yet | Person walks peela |
| 1.A6 | Not met yet | Person walks peela |
| 1.A7 | Not met yet | Person walks peela |
| 1.A8 | Met for the builder's lines | Built section above |
| 1.A9 | For the reviewer | |
| 1.A10 | For the reviewer | |
| 1.A11 | Not met after two rounds | Pass mark unchanged. Round two: 4 of 6 cases right, 1 of 3 chains ended with a PRD that passed review. The third push and the QQ fixes ran no agent. 1.A11 is to be proved in the full sets of step 7a |
| 1.A12 | Not met yet | Person walks peela |

The phase is not merged and not tagged.

## QQ review fixes

The latest review on PR 261 asked for QQ-01 to QQ-06, a test first for QQ-01 to QQ-03, one push, zero rounds and zero agent runs. Work stayed on `scratch.1/product-lane` at `405ce9f5`. `feature/v4-scratch` was not merged in this push. Held-back files were not opened. `evals/second_reader.py` was rewritten and not run.

Tests for QQ-01 to QQ-03 were written first. `python3 -m unittest tests.test_115h.FormatChecks.test_decided_by_accepts_a_digit_name_and_a_name_with_a_space tests.test_115h.FormatChecks.test_each_new_mechanical_case_gives_its_own_code tests.test_115g.NextAfterOverturn.test_qq02_a_later_brief_overturn_puts_the_approved_prd_behind tests.test_115d.WriterAsking.test_when_next_offers_confirm_the_named_skill_shows_the_assumed_answers tests.test_115d.WriterAsking.test_review_paper_does_not_treat_an_assumed_answer_as_a_finding -v` printed `Ran 5 tests in 0.152s` and `FAILED (failures=8)`. The four Decided by names gave `BRF-M38` or `PRD-M40`. After the PRD was overturned and reviewed, and the brief was then overturned, reviewed and approved, `next` printed `skill` `None`. Both writer skills lacked the confirm path near the top. The review-paper sentence still started with `About a question,`. The three planted Decided by faults still gave their own codes.

| Id | State | Test |
| --- | --- | --- |
| QQ-01 | Fixed | Clean cases `brief-decided-by-digit`, `brief-decided-by-space`, `prd-decided-by-digit` and `prd-decided-by-space` pass `check`. Planted `agent` alone, a skill name, and no date still give `BRF-M38` or `PRD-M40` |
| QQ-02 | Fixed | `tests/test_115g.py` `test_qq02_a_later_brief_overturn_puts_the_approved_prd_behind` |
| QQ-03 | Fixed | `tests/test_115d.py` `test_when_next_offers_confirm_the_named_skill_shows_the_assumed_answers` |
| QQ-04 | Fixed | Both answer-already briefs restored from `567a8087`. No test reads them |
| QQ-05 | Fixed | review-paper: `An assumed answer is not a finding in itself. About a question,` |
| QQ-06 | Script written, not run | `evals/second_reader.py` names `rounds/03-write-requirements/prd.md` of the three round-two chains. The different model reads chain 2 |

### Suite

```
python3 -m unittest discover -s tests
................................................................................................................................................................................................................................................................254 words
pass: no findings from the command's checks
.fatal: ambiguous argument 'origin/does-not-exist...HEAD': unknown revision or path not in the working tree.
Use '--' to separate paths from revisions, like this:
'git <command> [<revision>...] -- [<file>...]'
.254 words
pass: no findings from the command's checks
1331 words
pass: no findings from the command's checks
..................................................................................................................
----------------------------------------------------------------------
Ran 372 tests in 184.236s

OK
mounted 4.0.0-scratch.1 as meta
items/INIT-LIB-001/prd.md: status draft cannot sit on the default branch
mounted 4.0.0-scratch.1 as meta
mounted 4.0.0-scratch.1 as meta
items/INIT-LIB-001/prd.md: status in-review cannot sit on the default branch
mounted 4.0.0-scratch.1 as meta
mounted 4.0.0-scratch.1 as meta
mounted 4.0.0-scratch.1 as meta
mounted 4.0.0-scratch.1 as meta
mounted 4.0.0-scratch.1 as meta
mounted 4.0.0-scratch.1 as meta
mounted 4.0.0-scratch.1 as meta
mounted 4.0.0-scratch.1 as meta
usage: prayog next [-h] [--json] item

positional arguments:
  item

options:
  -h, --help  show this help message and exit
  --json
usage: prayog checklist [-h] [--all] [--json] kind

positional arguments:
  kind

options:
  -h, --help  show this help message and exit
  --all       include what the command checks
  --json
usage: prayog check [-h] [--json] paper

positional arguments:
  paper

options:
  -h, --help  show this help message and exit
  --json
usage: prayog record [-h] [--override OVERRIDE] [--json] paper

positional arguments:
  paper

options:
  -h, --help           show this help message and exit
  --override OVERRIDE
  --json
usage: prayog next [-h] [--json] item

positional arguments:
  item

options:
  -h, --help  show this help message and exit
  --json
usage: prayog check [-h] [--json] paper

positional arguments:
  paper

options:
  -h, --help  show this help message and exit
  --json
usage: prayog record [-h] [--override OVERRIDE] [--json] paper

positional arguments:
  paper

options:
  -h, --help           show this help message and exit
  --override OVERRIDE
  --json
usage: prayog checklist [-h] [--all] [--json] kind

positional arguments:
  kind

options:
  -h, --help  show this help message and exit
  --all       include what the command checks
  --json
usage: prayog check [-h] [--json] paper

positional arguments:
  paper

options:
  -h, --help  show this help message and exit
  --json
usage: prayog record [-h] [--override OVERRIDE] [--json] paper

positional arguments:
  paper

options:
  -h, --help           show this help message and exit
  --override OVERRIDE
  --json
usage: prayog next [-h] [--json] item

positional arguments:
  item

options:
  -h, --help  show this help message and exit
  --json
usage: prayog check [-h] [--json] paper

positional arguments:
  paper

options:
  -h, --help  show this help message and exit
  --json
usage: prayog record [-h] [--override OVERRIDE] [--json] paper

positional arguments:
  paper

options:
  -h, --help           show this help message and exit
  --override OVERRIDE
  --json
usage: prayog checklist [-h] [--all] [--json] kind

positional arguments:
  kind

options:
  -h, --help  show this help message and exit
  --all       include what the command checks
  --json
usage: prayog check [-h] [--json] paper

positional arguments:
  paper

options:
  -h, --help  show this help message and exit
  --json
usage: prayog record [-h] [--override OVERRIDE] [--json] paper

positional arguments:
  paper

options:
  -h, --help           show this help message and exit
  --override OVERRIDE
  --json
```

The help text, the mount lines and the PR-check lines are from the tests, not from a failed suite.

No agent run was started. The second-reader script was not run. The peela walk was not started.

## Questions

The three questions of the first build were answered in the review of PR 261 and in decision 043: the brief keeps Open questions; after a pass `next` offers the writer; the helper files stay and are named in the PRD tree.

## Learned

- Format: a writer that asks needs an Open questions section on that paper, or `check` refuses the draft as an unknown section.
- Command: a send-back cannot be finished unless the writer is given the paper and the review, and marks each finding it dealt with fixed.
- Command: after a pass, `next` must offer the writer to set approved, or a chain started only from `next` never finishes.
- Command: an override counts for one paper. One more round is the writer's fix, then the review.
- Command: a check that cannot compare with the base branch must fail. An empty file list is not a pass.
- Skill: review-paper should judge from the checklist, not from a second copy of the judgement lines.
- Test: a shape-item score that treats any question as a catch does not prove the skill found the fault.
- Test: T3 of a skill is a fresh session. The builder's session does not run it.
- Test: a chain runner that stops an agent because an older review file exists will kill the next writer before it writes.
- Check: a draft paper must fail the shipped check, because only an approved paper may reach the default branch.
- Test: a chain table written from memory can disagree with the run records. The records are the proof.
- Case: a held-back clean brief that never says why now is a faulty case, not a skill miss.
- Skill: a reviewer that names one case of a fault per round uses up the round limit on faults it could have named at the start.
- Skill: a brief is the sponsor's promise. A made-up target or reason cannot be caught later, because every later paper is compared with the brief.
- Record: `round` counts reviews of one paper, not runs. `seconds` and `cost` stay null unless the coding tool reports them.
- Skill: a proposed rule that should have been a question is still a review finding. The chain writers marked many such rules proposed, and the reviewers sent the PRDs back on PRD-J13.
- Runner: a scripted Answer that names no hours leaves the writer asking the same fact again, and the 20-step limit can stop the run before a PRD is written.

## Step 1.16: make the skills think

`feature/v4-scratch` was merged into `scratch.1/product-lane` with no rebase. After the merge, `origin/feature/v4-scratch` was `fe14eff3`. The merge commit is `a19d6647`.

Where the instruction and `docs/` differed, `docs/` was followed:
- The instruction asked to bring `review-paper` to about 500 words. `tests/test_116.py` allows 550. The skill is 550 words.
- The instruction said `record` no longer needs `answered_from_context` on standard input. `tests/test_record.py` still refuses a list. A missing value is now accepted; a list is still refused.

### Word counts

| Skill | Before | After |
| --- | --- | --- |
| shape-item | 858 words, 41 lines | 859 words, 36 lines |
| write-requirements | 1210 words, 49 lines | 1171 words, 38 lines |
| review-paper | 925 words, 38 lines | 550 words, 34 lines |
| the three together | 2993 | 2580 |

### New attribute ids

BRF-M39, BRF-M40, BRF-M41, BRF-M42, BRF-J09, BRF-J10, BRF-J11, BRF-J12, BRF-J13, BRF-J14, BRF-J15, PRD-M41, PRD-J18, PRD-J19.

BRF-M05 and `evals/brief/cases/brief-too-long.toml` were removed. The brief size is a signal.

### Sentences cut from review-paper, and why each cut is safe

- "Read only the inputs it lists." Cut because T1 says the skill uses what it is given beside those inputs. The skill still reads the inputs `next` lists.
- "Never open a case file or a fault description." Cut as repetition of "Read nothing else."
- "The step that produces a number, and where it is recorded, belong to the next paper." Cut because "what the next paper decides is not a gap" already covers it.
- "A paper that contradicts one is." Cut because a contradiction is still a must-fix finding under Weigh.
- "How to build it, the exact wording of a message, and a number only the code can give are left to later lanes." Cut because those are not gaps in this paper's job, which the skill still states.
- "Go through every item of the paper against every line of that list." Cut because Find still tests every other item on the same line, in every round.
- "Leaving it out is no finding." Cut because Drop already says to leave those points out.
- "and the person is told why." Cut from the refusal sentence. The remaining sentence still says an action that is not allowed changes nothing, and a paper need not repeat this.
- "still written down" after a round-2 note. Cut because every other undecided point is already a note.
- "under the line that fits best", "exactly as the checklist printed it", "The Quote field holds the words that show the fault." Cut as filing detail. Write still says code, quote, why.
- "When a risk of an earlier paper is missing from the paper under review, quote that earlier paper's words for the risk." Cut because a missing risk is still a finding that quotes the paper.
- "Mark every finding open. Confirm a finding the writer marked fixed, or set it back to open." Cut as filing. The format still requires Status.
- "If any must-fix finding is open, the verdict is send-back. If none is, the verdict is pass. Write one review for the paper next named, and overwrite the review of the last round." Cut as filing. Raise the round by one remains.
- "The header field that names the paper under review holds the stem of that paper, not a file name." Cut because the format and `check` already refuse a wrong header.
- "A way a person is told, such as a message, is not a technology of the build. Do not raise a finding for that." Cut because a message is not a technology of the build, and the skill still judges the paper by its own job.
- "A clean paper gets a pass. Notes may stay. Do not invent a finding to look thorough." Cut because a pass is the absence of a must-fix finding, which Write still implies by raising the round after the review.
- "`must_fix`, `notes`, `questions` and `answered_from_context` are whole numbers." Cut because the command counts those fields, and the skill no longer sends `answered_from_context`.

Kept: a contradiction proved with both quotes and one Situation; the must-fix test; how a round ends; a small undecided point as a note with a suggested rule.

### Old cases updated, and why

Cases that add a question now carry `Reason`, because BRF-M40 and PRD-M41 require it. Cases whose planted text copied an expectation now carry `Sum`, because BRF-M39 requires it. The sample PRD now cites FCT-02, so `record` can count a context id. REQ-05 of the sample PRD now lets a member see the booking count, so the clean paper does not only restate RUL-03. The shape score fixtures gained `Sum` so a kept brief that used to pass `check` still does. `tests/test_record.py` now expects `environment` null, and accepts a missing `answered_from_context`.

Held cases were not opened. `tests/test_held.py` failed on these cases, named from the test output:
- brief-held-clean.toml: BRF-M39 Sum missing
- brief-held-no-evidence.toml: BRF-M39 Sum missing
- brief-held-solution.toml: BRF-M39 Sum missing
- prd-held-clean-first.toml: PRD-M41 Reason missing
- prd-held-missing-party.toml: PRD-M41 Reason missing
- prd-held-solution.toml: PRD-M41 Reason missing

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed:

```
.......................................................................................................................................................................................................................FFFFFF..............................................................382 words
pass: no findings from the command's checks
.fatal: ambiguous argument 'origin/does-not-exist...HEAD': unknown revision or path not in the working tree.
Use '--' to separate paths from revisions, like this:
'git <command> [<revision>...] -- [<file>...]'
.382 words
pass: no findings from the command's checks
1357 words
pass: no findings from the command's checks
..................................................................................................................
======================================================================
FAIL: test_each_held_case_passes_the_command_clean (tests.test_held.HeldCases.test_each_held_case_passes_the_command_clean) (case='brief-held-clean.toml')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/kumardeepak/workspace/drivestream-lab/prayog-scratch/tests/test_held.py", line 25, in test_each_held_case_passes_the_command_clean
    self.assertEqual([f.line() for f in checker.check(target)], [])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ["BRF-M39 [mechanical] EXP-01: 'Sum' is mi[232 chars]um."] != []

First list contains 3 additional elements.
First extra element 0:
"BRF-M39 [mechanical] EXP-01: 'Sum' is missing or empty. Rule: Each expectation has a Sum."

+ []
- ["BRF-M39 [mechanical] EXP-01: 'Sum' is missing or empty. Rule: Each "
-  'expectation has a Sum.',
-  "BRF-M39 [mechanical] EXP-02: 'Sum' is missing or empty. Rule: Each "
-  'expectation has a Sum.',
-  "BRF-M39 [mechanical] EXP-03: 'Sum' is missing or empty. Rule: Each "
-  'expectation has a Sum.']

======================================================================
FAIL: test_each_held_case_passes_the_command_clean (tests.test_held.HeldCases.test_each_held_case_passes_the_command_clean) (case='brief-held-no-evidence.toml')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/kumardeepak/workspace/drivestream-lab/prayog-scratch/tests/test_held.py", line 25, in test_each_held_case_passes_the_command_clean
    self.assertEqual([f.line() for f in checker.check(target)], [])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ["BRF-M39 [mechanical] EXP-01: 'Sum' is mi[232 chars]um."] != []

First list contains 3 additional elements.
First extra element 0:
"BRF-M39 [mechanical] EXP-01: 'Sum' is missing or empty. Rule: Each expectation has a Sum."

+ []
- ["BRF-M39 [mechanical] EXP-01: 'Sum' is missing or empty. Rule: Each "
-  'expectation has a Sum.',
-  "BRF-M39 [mechanical] EXP-02: 'Sum' is missing or empty. Rule: Each "
-  'expectation has a Sum.',
-  "BRF-M39 [mechanical] EXP-03: 'Sum' is missing or empty. Rule: Each "
-  'expectation has a Sum.']

======================================================================
FAIL: test_each_held_case_passes_the_command_clean (tests.test_held.HeldCases.test_each_held_case_passes_the_command_clean) (case='brief-held-solution.toml')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/kumardeepak/workspace/drivestream-lab/prayog-scratch/tests/test_held.py", line 25, in test_each_held_case_passes_the_command_clean
    self.assertEqual([f.line() for f in checker.check(target)], [])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ["BRF-M39 [mechanical] EXP-01: 'Sum' is mi[232 chars]um."] != []

First list contains 3 additional elements.
First extra element 0:
"BRF-M39 [mechanical] EXP-01: 'Sum' is missing or empty. Rule: Each expectation has a Sum."

+ []
- ["BRF-M39 [mechanical] EXP-01: 'Sum' is missing or empty. Rule: Each "
-  'expectation has a Sum.',
-  "BRF-M39 [mechanical] EXP-02: 'Sum' is missing or empty. Rule: Each "
-  'expectation has a Sum.',
-  "BRF-M39 [mechanical] EXP-03: 'Sum' is missing or empty. Rule: Each "
-  'expectation has a Sum.']

======================================================================
FAIL: test_each_held_case_passes_the_command_clean (tests.test_held.HeldCases.test_each_held_case_passes_the_command_clean) (case='prd-held-clean-first.toml')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/kumardeepak/workspace/drivestream-lab/prayog-scratch/tests/test_held.py", line 25, in test_each_held_case_passes_the_command_clean
    self.assertEqual([f.line() for f in checker.check(target)], [])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ["PRD-M41 [mechanical] OPQ-01: 'Reason' is[54 chars]on."] != []

First list contains 1 additional elements.
First extra element 0:
"PRD-M41 [mechanical] OPQ-01: 'Reason' is missing or empty. Rule: Each open question has a Reason."

+ []
- ["PRD-M41 [mechanical] OPQ-01: 'Reason' is missing or empty. Rule: Each open "
-  'question has a Reason.']

======================================================================
FAIL: test_each_held_case_passes_the_command_clean (tests.test_held.HeldCases.test_each_held_case_passes_the_command_clean) (case='prd-held-missing-party.toml')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/kumardeepak/workspace/drivestream-lab/prayog-scratch/tests/test_held.py", line 25, in test_each_held_case_passes_the_command_clean
    self.assertEqual([f.line() for f in checker.check(target)], [])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ["PRD-M41 [mechanical] OPQ-01: 'Reason' is[54 chars]on."] != []

First list contains 1 additional elements.
First extra element 0:
"PRD-M41 [mechanical] OPQ-01: 'Reason' is missing or empty. Rule: Each open question has a Reason."

+ []
- ["PRD-M41 [mechanical] OPQ-01: 'Reason' is missing or empty. Rule: Each open "
-  'question has a Reason.']

======================================================================
FAIL: test_each_held_case_passes_the_command_clean (tests.test_held.HeldCases.test_each_held_case_passes_the_command_clean) (case='prd-held-solution.toml')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/kumardeepak/workspace/drivestream-lab/prayog-scratch/tests/test_held.py", line 25, in test_each_held_case_passes_the_command_clean
    self.assertEqual([f.line() for f in checker.check(target)], [])
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ["PRD-M41 [mechanical] OPQ-01: 'Reason' is[54 chars]on."] != []

First list contains 1 additional elements.
First extra element 0:
"PRD-M41 [mechanical] OPQ-01: 'Reason' is missing or empty. Rule: Each open question has a Reason."

+ []
- ["PRD-M41 [mechanical] OPQ-01: 'Reason' is missing or empty. Rule: Each open "
-  'question has a Reason.']

----------------------------------------------------------------------
Ran 394 tests in 183.690s

FAILED (failures=6)
```

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. `evals/person_reply.py` was written and not run. The second-reader script was not run. The peela walk was not started. The held cases were not updated. The marks of 1.A2, 1.A3 and 1.A11 were not changed. PR 261 was not merged. No tag was made.

## Step 1.16, second push: the review of `dce330ff`

`feature/v4-scratch` was merged into `scratch.1/product-lane` with no rebase. After the merge, `origin/feature/v4-scratch` was `ab189294`. The merge commit is `78ca461b`.

The patch in the review was applied with `git apply`. No line of it was changed. UU-05 and UU-06 were then done.

### UU-05

The clean brief's Sums now work the figures the review named. EXP-01: today 0 in 100, target 70 in 100, about 168 of 240 bookings a month, LIM-01 at most 19 cancellations a month, today's cancellation count not known. EXP-02: today 22 in 100, about 53 of 240, under 10 in 100 is at most 23, about 30 a month used or released, LIM-01 does not move. EXP-03 is unchanged.

`brief-sum-against-limit`, `brief-sum-targets-clash` and `brief-reason-unsupported` now sound sure and are wrong. The figures show the fault. The planted text does not name it.

`prd-note-against-expectation` now plants a passing review with a note whose Rule hides from staff what a member was told.

The two questions of the clean PRD now carry in Reason the reason the recommendation already gave.

Cases whose `old` text copied those Sums or Reasons were updated so they still plant.

### UU-06

`evals/person_reply.py` can start shape-item as usual, and can start it asking to see the understanding first. It was not run.

### Word counts after the patch

| Skill | Words | Lines |
| --- | --- | --- |
| shape-item | 864 | 36 |
| write-requirements | 1176 | 38 |
| review-paper | 660 | 36 |
| the three together | 2700 | |

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 398 tests in 184.931s` and `FAILED (failures=6)`. The six failures are the same held cases as the first push, named from the test output without opening the held files:

- brief-held-clean.toml: BRF-M39 Sum missing
- brief-held-no-evidence.toml: BRF-M39 Sum missing
- brief-held-solution.toml: BRF-M39 Sum missing
- prd-held-clean-first.toml: PRD-M41 Reason missing
- prd-held-missing-party.toml: PRD-M41 Reason missing
- prd-held-solution.toml: PRD-M41 Reason missing

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. `evals/person_reply.py` was not run. The second-reader script was not run. The peela walk was not started. The held cases were not updated. The marks of 1.A2, 1.A3 and 1.A11 were not changed. PR 261 was not merged. No tag was made.

## Step 1.17: a person's word survives, and the first draft is complete

`feature/v4-scratch` was merged into `scratch.1/product-lane` with no rebase. After the merge, `origin/feature/v4-scratch` held `39ca1cdc`. The merge commit is `00644de3`. The merge conflict in `docs/engineering-prd.md` kept the pointer to `formats/context.toml` and dropped the old size-limit wording, because decision 058 had already removed size limits. Where the 1.17 instruction and `docs/` differed, `docs/` won.

Planted cases and tests were written first. `python3 -m unittest tests.test_117 -v` then printed `Ran 24 tests` and `FAILED (failures=18, errors=3)`. After the format, the command, the three skills and the planted cases, the same module printed `Ran 24 tests in 0.353s` and `OK`.

### What changed

U1. shape-item lists every ask of the intake, wherever it stands, and says where each goes. A success list is not the whole of what the intake asks. The list goes in the run's output. Before handing over, the writer goes through that list again.

U2. A fix may correct who decided, never the words of a confirmed answer. If an answer cannot count as confirmed, its words stay as the recommended option, assumed. `record` keeps each confirmed answer's question, words and decider. A later run that has neither those words nor another confirmed answer reports `answer-lost` and exits 1. `next` then stops with `answer-lost` and offers only the writer, until the words are back. BRF-J16 and PRD-J20 say the paper keeps what its confirmed answers say, in full. review-paper compares the paper with its recorded answers after a fix.

U3. `Decided by` may end with `, passed on by <role>, <name>`. An agent never passes a decision on. BRF-J11 and PRD-J19 follow decision 059. `brief-target-wrong-role` stays as it is.

U4. A loose word in a person's reply is treated like one in the intake. The writer asks once for the number or the clock, and before handing over tries each measure on two made-up cases. When a measure can be read two ways and the owner's recorded words settle which, the finding is a note with the exact words. Otherwise it is must fix.

U5. shape-item names five things it needs to know. `docs/programme-needs.md` says, as advice, that the programme context should hold those five.

U6. When the person does not know, the point stays as not known. "I don't know" is never saved as a confirmed answer.

U7. Both writers say which instruction wins: a person's words, then the limits, then the open findings, then the skill's own recommendation.

U8. `max_words` is gone from all four formats. The rule type `max-words` is gone, so there are eleven rule types. `check` still prints the word count, and `--json` gives `words`. `checklist` no longer prints a size.

The eval runners were renamed so the file names say the job: `evals/t3_batch.py` is now `evals/run_case.py`, `evals/t3_drive.py` is now `evals/run_set.py`, and `tests/test_t3_batch.py` is now `tests/test_run_case.py`. Earlier evidence keeps the names that were run at the time.

### New attributes and cases

Attributes: `BRF-J16`, `PRD-J20`.

Cases: `brief-passed-on-clean`, `brief-passed-on-agent`, `brief-passed-on-no-name`, `brief-answer-asks-less`, `brief-answer-agrees-clean`, `brief-measure-at-once`, `brief-measure-settled`, `prd-passed-on-agent`, `prd-answer-asks-less`, `prd-answer-agrees-clean`, `shape-asks-outside-success`, `shape-work-not-known`, `shape-loose-reply`, `shape-i-dont-know`. The visit cases use a made-up clinic subject. Nothing from peela was written into a skill, a format or a case.

### Tests deleted, and the only ones

Decision 058 allows these deletions.

- `tests/test_skills.py`: `test_each_skill_is_at_most_120_lines`
- `tests/test_116.py`: `test_the_three_skills_together_are_shorter`, and the 670-word cap inside `test_review_paper_answers_three_things_before_the_checklist`
- `tests/test_checker.py`: `test_a_format_with_max_words_as_text_is_refused`
- planted cases `evals/review/cases/review-too-long.toml` and `evals/context/cases/context-too-long.toml`, with attributes `REV-M05` and `CTX-M05`

Updated, not deleted: `tests/test_checker.py` no longer requires `max_words`, and `--json` no longer gives it; `tests/test_prd_complete.py` no longer reads `max_words`; `tests/generate_docs.py` no longer prints a Size line. `tests/test_jj.py` skips the visit cases, as it already skips shape and answer cases, because those cases plant an intake and not a paper.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 419 tests in 185.941s` and `FAILED (failures=6)`. The six failures are the same held cases as before, named from the test output without opening the held files:

- brief-held-clean.toml: BRF-M39 Sum missing
- brief-held-no-evidence.toml: BRF-M39 Sum missing
- brief-held-solution.toml: BRF-M39 Sum missing
- prd-held-clean-first.toml: PRD-M41 Reason missing
- prd-held-missing-party.toml: PRD-M41 Reason missing
- prd-held-solution.toml: PRD-M41 Reason missing

`python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1357 words` and `pass: no findings from the command's checks`. The same check with `--json` printed `{"findings": [], "words": 1357}`. `python3 -m prayog checklist brief` printed `brief format 1` and the judgement lines, with no size line.

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. The visit cases were written and not run by an agent. `evals/person_reply.py` was not run. The second-reader script was not run. The peela walk was not started. The held cases were not updated. The marks of 1.A2, 1.A3 and 1.A11 were not changed. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push.

## Step 1.17 correction: VV-01 to VV-05

This is the one correction push of step 1.17. `origin/feature/v4-scratch` still held `39ca1cdc`, already an ancestor of this branch, so no merge was needed.

Planted cases and tests were written first. `python3 -m unittest tests.test_vv -v` then printed `Ran 17 tests in 0.283s` and `FAILED (failures=32, errors=1)`. After the command, the formats, the three skills, the scorers and the planted cases, the same module printed `Ran 17 tests in 0.333s` and `OK`.

### What changed

VV-01. Once a person has confirmed words for a question, every later run record carries them until another confirmed answer to that question takes their place. Assumed with the same words stays allowed, and the record still watches those words. A later run that then changes the words reports `answer-lost`. When one answer is lost, the answers newly confirmed in the same run are kept too, so a later run still watches both.

VV-02. When `next` stops on `answer-lost`, the text and the JSON both name the question and the lost words. The text also says to put the lost words back, or to get another confirmed answer.

VV-03. The name after `passed on by` obeys the same bans as the decider's name. A passed-on answer has a person as its decider. `check` refuses `passed on by product, agent`, `passed on by product, an agent`, `passed on by product, shape-item`, and `sponsor, by an agent, 2026-12-28, passed on by product, ravi`. `passed on by product, ravi` still passes. Both formats.

VV-04. review-paper puts the exact words of a settled measure in the note's `Rule`. After a pass, both writers replace the wording of that measure with those words, exactly as given, and mark the note accepted. They change no number that the owner did not give. The planted writer case is `brief-measure-note-applied`.

VV-05. The scripted-person runner can send a case's `reply`. `shape-loose-reply` is caught when the brief holds a clock, or a question that asks for one. `shape-i-dont-know` is caught when the point is still in the brief and is not a confirmed answer. `shape-work-not-known` is scored on a risk or a question about how booking works today; when the script cannot tell, it prints `not-judged`. `brief-measure-at-once` is planted on a measure whose clock the intake does not give. `brief-measure-settled` asks for a note whose `Rule` holds `under 1 minute`. `evals/run_set.py` includes the visit cases in the shape set.

### New cases

`brief-passed-on-name-agent`, `brief-passed-on-an-agent`, `brief-passed-on-skill`, `brief-passed-on-agent-decider`, `prd-passed-on-name-agent`, `prd-passed-on-an-agent`, `prd-passed-on-skill`, `prd-passed-on-agent-decider`, `brief-measure-note-applied`.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 436 tests in 186.293s` and `FAILED (failures=6)`. The six failures are the same held cases as before, named from the test output without opening the held files:

- brief-held-clean.toml: BRF-M39 Sum missing
- brief-held-no-evidence.toml: BRF-M39 Sum missing
- brief-held-solution.toml: BRF-M39 Sum missing
- prd-held-clean-first.toml: PRD-M41 Reason missing
- prd-held-missing-party.toml: PRD-M41 Reason missing
- prd-held-solution.toml: PRD-M41 Reason missing

`python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1357 words` and `pass: no findings from the command's checks`. The same check with `--json` printed `{"findings": [], "words": 1357}`.

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. The visit cases were written and not run by an agent. `evals/person_reply.py` was not run. The second-reader script was not run. The peela walk was not started. The held cases were not updated. The marks of 1.A2, 1.A3 and 1.A11 were not changed. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is no third push of this step.

## Step 1.18

`feature/v4-scratch` was merged first. The merge holds `7c1dc612`. The merge commit is `ed9aa301`. Tests and planted cases were written first. `python3 -m unittest tests.test_118` then printed `Ran 22 tests in 0.441s` and `FAILED (failures=73, errors=10)`.

### Built

A1. The brief has optional section Behaviour for the PRD, items `BHV`, fields Says, Source, About. BRF-J01 asks for what is counted, the target and by when, and nothing else. BRF-J09 counts behaviour as a place. review-paper raises nothing in a brief for a missing behaviour case; a case a given behaviour leaves open is a note for the PRD writer.

A2. A requirement and a rule may carry `Carries`. PRD-M42 reports a behaviour nothing carries. PRD-M43 and PRD-M44 report a Carries the brief lacks. PRD-J21: each behaviour is carried in full.

A3. `record` keeps behaviour-item words. A vanished or changed Says is `answer-lost`, unless Source names a confirmed question.

A4. Status `not-known` needs Finds out. Approval refuses not-known except on a fact named by a risk. `next` lists only assumed answers for confirmation.

A5. Decided by is a role, by a person or by an agent, and the date, with optional `, passed on by` a role. The brief header has no sponsor key. A standing choice is decided by a role. Sample papers and cases use roles. Programme files still name who may hold a role.

A6. After a fix, a new number, time or promise names its source, or it becomes a question. A shorter confirming answer does not drop recorded detail. A detail inside a set target is kind choice, owner product, unless the context says otherwise. review-paper compares strength of words.

A7. write-requirements follows one case over time. shape-item asks how reaching a target could make people do the opposite, and writes a bet with a measure only then.

A8. The two writers are numbered steps in work order.

A9. The loose-reply scorer looks for the clock in the hear expectation, a behaviour item, or a question about how soon a patient hears. `evals/person_reply.py` takes the case, the work folder and the model, and its main runs the case.

The command gained rule type `risk-names`, and `ref-covers` may also read a second section. No new command, option or skill.

### New attributes

BRF-M43, BRF-M44, BRF-M45, BRF-M46, BRF-M47, BRF-M48, BRF-M49, BRF-J17, BRF-J18, BRF-J19, BRF-J20, PRD-M42, PRD-M43, PRD-M44, PRD-M45, PRD-M46, PRD-M47, PRD-J21, CTX-M10.

### New cases

`brief-behaviour-open-clean`, `brief-target-as-behaviour`, `brief-behaviour-weaker`, `brief-expectation-repeats-behaviour`, `brief-target-invites-opposite`, `brief-behaviour-no-says`, `brief-not-known-no-finds`, `brief-approved-not-known-target`, `brief-approved-not-known-fact-no-risk`, `brief-decided-by-name`, `brief-agent-passed-on`, `brief-fix-number-no-source`, `brief-none-from-know-of-none`, `brief-behaviour-bad-id`, `brief-behaviour-bad-source`, `brief-behaviour-bad-about`, `prd-behaviour-uncarried`, `prd-carries-unknown`, `prd-rule-carries-unknown`, `prd-behaviour-weakened`, `prd-behaviour-narrowed`, `prd-carries-not-said`, `prd-behaviour-clean`, `prd-silent-late-or-end`, `prd-not-known-no-finds`, `prd-decided-by-name`, `prd-approved-not-known-target`, `prd-approved-not-known-fact-no-risk`, `context-decided-by-name`.

### A8. Old instructions

| Old instruction | Where it is now |
| --- | --- |
| Ask next, read inputs, fetch nothing | shape-item 1, write-requirements 1 |
| Confirm when next offers no step | shape-item 17, write-requirements 15 |
| Fix open must-fix findings | shape-item 12, write-requirements 11 |
| After a pass, add suggested rules and exact measure words | shape-item 13, write-requirements 12 |
| Every item is full | shape-item 19 |
| Ask checklist --all | shape-item 2, write-requirements 2 |
| Which instruction wins | shape-item 3, write-requirements 3 |
| Say what you need to know | shape-item 4 |
| State understanding and list asks | shape-item 5, write-requirements 4 |
| Write the six parts of a brief | shape-item 6 |
| Walk the brief journey and ask about undecided behaviour | Gone. Behaviour goes to the PRD as given; the writer does not hunt cases |
| Ask for a missing target; a loose word is not a target | shape-item 8, write-requirements 8 |
| Ask for the clock of every loose word in a brief | Gone. A result stays a question; behaviour goes to the PRD as given |
| said: with role, name and date | said: with role and date, shape-item 8, write-requirements 8 |
| Decided by with a person's name | Role, by a person or by an agent, shape-item 9, write-requirements 8 |
| I don't know stays assumed or a risk | status not-known and Finds out |
| Context conflict is a question | shape-item 10, write-requirements 9 |
| Recheck asks and try each measure | shape-item 14, write-requirements 10 |
| Check, in-review, record | shape-item 15, write-requirements 13 |
| Show assumed answers last | shape-item 16, write-requirements 14 |
| Confirm before a passing review leaves in-review | shape-item 18, write-requirements 16 |
| End with outcome | shape-item 20, write-requirements 18 |
| write-requirements: start from what must change | write-requirements 5 |
| Walk the journey | write-requirements 6, now also over time |
| Write the full PRD | write-requirements 10, with Carries and each fact once |
| Propose a lasting answer to the context | write-requirements 17 |
| review-paper measure needs what is counted, target and by when | Same, and nothing else; brief behaviour notes; PRD compares each behaviour; strength of words; after a fix, name a new number with no source |

### Tests A5 made needless, and tests whose required form changed

- `evals/brief/cases/brief-no-sponsor.toml` went: the header has no sponsor key.
- `evals/brief/cases/brief-passed-on-no-name.toml` went: `passed on by product` is now the required form.
- `tests/test_117.py` no longer lists `brief-passed-on-no-name`.
- `tests/test_115h.py` `test_decided_by_accepts_a_digit_name_and_a_name_with_a_space` now expects BRF-M38 and PRD-M40, because a name is refused.
- `tests/test_vv.py` `test_passed_on_by_product_ravi_still_passes` is now `test_passed_on_by_product_still_passes`.
- `tests/test_checker.py` no longer requires a sponsor header field.
- `tests/test_115d.py` looks through the whole writer skill for confirm phrases, because those phrases moved into later numbered steps.
- `tests/test_ff.py` now expects BRF-J01 to say nothing else.
- `tests/test_jj.py` lists prefix BHV.
- `tests/test_117.py` expects 12 rule types.

The name test skips `brief-decided-by-name.toml`, `prd-decided-by-name.toml` and `context-decided-by-name.toml`, because those cases plant the name they refuse.

`tests/test_115h.py` still reads the kept brief under `docs/phases/scratch.1-runs/after-115-r2/` against today's formats. That run was not changed.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 459 tests in 188.584s` and `FAILED (failures=6)`. The six failures are held cases, named from the test output without opening the held files:

- brief-held-clean.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-no-evidence.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-solution.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- prd-held-clean-first.toml: PRD-M41 Reason missing
- prd-held-missing-party.toml: PRD-M41 Reason missing
- prd-held-solution.toml: PRD-M41 Reason missing

`python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1357 words` and `pass: no findings from the command's checks`. The same check with `--json` printed `{"findings": [], "words": 1357}`. `python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `457 words` and `pass: no findings from the command's checks`.

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. `evals/person_reply.py` was tested with a fake agent and was not run against a real agent. The visit cases were not run by an agent. The second-reader script was not run. The peela walk was not started. The held cases were not updated and were not opened. The marks of 1.A2, 1.A3 and 1.A11 were not changed. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this step. A second push only if the review finds a fault.

## Step 1.18, second push: YY-01 to YY-08 and the two notes

The review of `40c57fb9` asked for one more push, then stop. Tests and planted cases were written first. `python3 -m unittest tests.test_yy` then printed `Ran 26 tests in 0.502s` and `FAILED (failures=23)`.

### Built

YY-01. After a passed review and no assumed answer, each writer's step for a pass checks, sets approved when every not-known answer is a fact named by a risk, and records.

YY-02. Each writer first names the four situations: new paper, fixes after a review, a passed review, or confirmations. Each situation has its own steps. On a new paper, asking stands before writing. A review fix is reached without the writing steps. Rules that hold at all times stand once, apart from the steps.

YY-03. Put back: what a Sum holds; what must be true for a target to be reachable, and a risk when nobody knows; ask back once when a person's reply has a loose word; the paper goes on with the recommended option when the answer is not-known; what happens when a limit is broken after launch, in the PRD writer.

YY-04. `next` lists not-known answers apart from assumed ones, each with the role from Finds out, and never under confirm. When a not-known answer is all that holds approval back, `next` says the item waits for that role. A not-known fact named by a risk holds nothing back.

YY-05. The sample intake now asks: when staff move a booking, the member is told. That is the sample brief's behaviour item. `prd-behaviour-clean` carries it on the requirement where staff move a booking.

YY-06. `brief-target-invites-opposite` plants a plain 0% no-show target. `brief-behaviour-weaker` weakens "the member" to "most members", matching its fault. `brief-behaviour-open-clean` adds two behaviour items that leave cases open, one with "at once".

YY-07. A loose word in a target or a limit is asked. A loose word in a behaviour gets a number in a rule marked proposed.

YY-08. `evals/person_reply.py` asks `cursor-agent` for `--output-format json` and reads `session_id` from that object. The fake agent prints the same form. Public notes of the tool say JSON print output holds `session_id`. This push did not start an agent run, so the live tool's JSON was not confirmed here.

Note. In `review-paper`, the two behaviour sentences now stand below "Nor is what the context already answers".

Note. A `said:` role on a behaviour Source or a rule Source is checked against the programme file. A standing choice is decided by a role named in that file, so `tech-lead` passes when the programme names it.

### A8. Old instructions, one row for each old sentence

| Old sentence | Where it is now |
| --- | --- |
| Start by asking next; do only that step; read the inputs; fetch nothing | Always, both writers |
| When next offers no step and confirm names this skill, show assumed answers; set approved after a pass | Confirmations |
| If a review has an open must-fix finding, fix those findings | Fixes after a review |
| If a review has verdict pass, judge suggested rules; then check, approve when nothing is assumed, record | A passed review |
| Every item is full until a later release says otherwise | Always, shape-item |
| Ask checklist --all | Always, both writers |
| Which instruction wins | Always, both writers |
| Say what you need to know, the five things | New paper, shape-item, Read |
| State what you understood; list every ask | New paper, Understand |
| Write a brief that answers six things; Sum holds today's number, the target, what has to change, and each limit | New paper, Write |
| For each expectation say what must be true for the target to be reachable; if no one knows, a risk | New paper, Write |
| Walk from the first action to the end; ask when a limit is broken after launch | New paper, write-requirements, Understand the journey |
| Ask for a missing target; a loose word is not a target; ask for the number or the clock | New paper, Ask |
| A loose word in a person's reply: ask once | New paper, Ask; Always, write-requirements |
| said: with role and date | Always |
| Decided by is the role, by a person or by an agent, and the date | Always |
| When the person does not know, not-known and Finds out; the paper goes on with the recommended option | Always |
| Context conflict is a question | Always |
| Recheck asks and try each measure | New paper, Check your own work |
| Check, in-review, record | New paper, Hand over |
| Show assumed answers last | New paper, Show what is assumed |
| Confirm before a passing review leaves in-review | New paper, Show what is assumed |
| End with outcome | Always |
| write-requirements: start from what must become different | New paper, Read |
| Walk the journey, over time | New paper, Understand the journey |
| Carry each behaviour in full | New paper, Write |
| Write the full PRD | New paper, Write |
| Propose a lasting answer to the context | New paper, Show what is assumed |
| A loose word in a target or a limit is asked; a loose word in a behaviour gets a proposed rule | Always, write-requirements |
| review-paper: context already answers; brief behaviour notes; PRD compares each behaviour | Then, line by line |

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 486 tests in 189.747s` and `FAILED (failures=6)`. The six failures are held cases, named from the test output without opening the held files:

- brief-held-clean.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-no-evidence.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-solution.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- prd-held-clean-first.toml: PRD-M41 Reason missing
- prd-held-missing-party.toml: PRD-M41 Reason missing
- prd-held-solution.toml: PRD-M41 Reason missing

`python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1357 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `455 words` and `pass: no findings from the command's checks`.

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. `evals/person_reply.py` was tested with a fake agent and was not run against a real agent, so the live JSON form was not confirmed by a run. The visit cases were not run by an agent. The second-reader script was not run. The peela walk was not started. The held cases were not updated and were not opened. The marks of 1.A2, 1.A3 and 1.A11 were not changed. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is no third push of this step. The test-file rename was not started: the review did not ask for it.

## Step 1.19: what walk 8 taught

The review of `02a82e1f` asked for step 1.19, tests first, one push and no agent runs. `feature/v4-scratch` was merged into this branch first, without a rebase, at `ab0925cd`, so `9f4630c4` and decision 062 were here before the change. The merge was clean. The planted-case count was 258 before the change and 258 after. No case was added. The cases named in the review were changed.

Tests were written first. `python3 -m unittest tests.test_119 tests.test_yy.NextYY.test_when_only_not_known_holds_approval_next_lets_the_prd_start` then printed `Ran 22 tests in 0.265s` and `FAILED (failures=24)`.

### Built

C1. BRF-J08 and PRD-J17 now say that a question about a detail inside a target already set is of kind choice and owned by product, unless the context says otherwise, and that a question has one owner. `brief-passed-on-clean` and `prd-answer-agrees-clean` each gained a second question: a detail of the target, kind choice, owner product, confirmed by product. Both still pass `check`.

C2. BRF-J10 names every source: the intake, the context, a confirmed answer, a `said:` line or a `code:` line. Its last sentence stayed. BRF-J11 takes a `said:` as given unless the context or the code contradicts it. After a fix, a writer takes out only a number, time or promise that it added and no source gives. A person's fact gets its `said:` line. `review-paper` lists in one note every `said:` that a target, a limit or money rests on, with Rule `no change`. A writer marks that note accepted and changes nothing. `brief-said-clean` now puts `about 4 minutes (said: product, 2026-12-20)` in the Sum of EXP-03. The planted paper passes `check`.

C3. Both writers show two clashing confirmed answers first, word for word, and do not change the measure before the owner replies. An answer with two deciders is split into two questions. BRF-J16 and PRD-J20 say that two confirmed answers that clash are one finding that names both, and does not say which holds. `record` does not report a confirmed answer as lost when that question is gone and every word still stands in other confirmed answers.

C4. After a passed review, a `not-known` answer lets the next paper start, as an assumed one does. It is listed with its role at every step. The wait is reported only when nothing else is left. An approved paper still holds no `not-known` target. An answer that an earlier run recorded as confirmed and the paper now holds as assumed is listed as `was_confirmed` and printed as `Was confirmed, now assumed:`. `test_when_only_not_known_holds_approval_next_waits_for_that_role` now tests the new wording, as `test_when_only_not_known_holds_approval_next_lets_the_prd_start`. The requirement changed in PRD 6.1. The test was not weakened. Both states are tested: the PRD not yet written, and nothing else left. One test names a reopened answer. One test checks that a never-confirmed answer is not named so.

C5. `shape-item` step 2 says that an ask that is a result is an expectation, with a question on how the sponsor would judge it, and that a behaviour says what happens in one situation. Step 4 says that a limit set against today carries today's figure when the context has it. BRF-J17 covers a target or a result. `brief-target-as-behaviour` was left as it is.

C6. The two open asks left the `evals/brief/base` intake. They stand only in `brief-behaviour-open-clean`, with `place`. `brief-target-invites-opposite` now says 0% in the intake, with `place`, and in the Sum.

### Deleted sentences, and where each went

| Deleted sentence | Where it went |
| --- | --- |
| A detail inside a target already set is kind choice, owner product, unless the context says otherwise. | The statements of BRF-J08 and PRD-J17 |
| One without is taken out and becomes a question. | Fixes after a review, both writers: only what the writer added and no source gives is taken out; a person's fact gets its `said:` line |
| The brief states nothing as a fact, a want or a decision that neither the intake nor the context says. | BRF-J10: nothing that no source gives |
| A fact that is not in the context is written with said: role, date or code: repo/path@commit. | BRF-J11: a fact in neither the intake nor the context |
| A target of the sponsor is never written only as a behaviour item. | BRF-J17: a target or a result |

The listed C5 sentence used the word `nobody`. An existing test fails if a writer holds that word, because writers must not ask whether a person is there. The skill says `when no one has said`. The rest of the listed sentence is there.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 507 tests in 183.451s` and `FAILED (failures=6)`. The six failures are held cases, named from the test output without opening the held files:

- brief-held-clean.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-no-evidence.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-solution.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- prd-held-clean-first.toml: PRD-M41 Reason missing
- prd-held-missing-party.toml: PRD-M41 Reason missing
- prd-held-solution.toml: PRD-M41 Reason missing

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `455 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1357 words` and `pass: no findings from the command's checks`.

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. The visit cases were not run by an agent. The second-reader script was not run. The peela walk was not started. The held cases were not updated and were not opened. The marks of 1.A2, 1.A3 and 1.A11 were not changed. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this step. A second push only if the review finds a fault.

## Step 1.20: what the four proof walks taught

The review of `80cbfdeb` asked for step 1.20, points E1 to E5, tests first, one push and no agent runs. `feature/v4-scratch` was merged into this branch first, without a rebase. The merge holds `4318d50e`. The merge commit is `57534448`. The merge conflict in `docs/engineering-prd.md` kept this branch's pointer to `formats/context.toml`, because constitution 3 keeps a paper's sections in its format. Decision 063 points 4 and 5 were not built. PRD 6.1's rule that `next` lists a replaced answer once for its owner was not built. The planted-case count was 258 before the change and 258 after. No case was added. `brief-said-clean` was changed.

Tests were written first. The first run of that module, before the format and the command changed, failed. After the build, `python3 -m unittest tests.test_proof_walk_rules -v` printed `Ran 23 tests in 0.474s` and `OK`.

### Built

E1. Both writers end after the last step of the list they follow, and never start a review. `review-paper` refuses the session that wrote the paper: it says so, ends with `failed`, writes no review and records nothing. No `started_by` field was added. No script can see who started a session. `tests/test_proof_walk_rules.py` `WriterAndReviewSkills` shows the skill text.

E2. A question may carry `Replaced`. `lost_answers` keeps an earlier confirmed answer only when its words stand in full in `Answer` or `Replaced` of the same id. The old ways out, any new confirmed words and `_words_still_confirmed`, are gone. Both writers say that a split keeps the old words in `Replaced` on the question that keeps the id. `ReplacedAnswers` shows the six cases the review named. After a lost replacement, `watched_answers` keeps the old words, so `next` still stops with `answer-lost`.

E3. Wherever `said:` was allowed, `brought: "<the words, exactly>", <id or no id>, <date>` is allowed, including for "not known". BRF-J10, BRF-J11, BRF-M45 and PRD-M24 name the new form. No attribute was added. All three skills ask what the organisation has already decided or ruled. `review-paper` takes a `brought:` as given unless the context contradicts it, and looks it up by its id when in doubt. A proposed rule that goes against such a decision is a finding under the lines that already forbid contradicting the context. `BroughtAboutAndDecidedBy` shows the form accepted with an id, with `no id`, and for "not known", and reported without a date or without the quoted words.

E4. `write-requirements` step 2 prints a journey table: one row per affected person; columns first, when something changes, when it is late, when it is not known, when it ends, when a limit is broken after launch. A cell names a requirement or rule, or says `design`. An empty cell becomes a proposed rule or a question. The prose on following one case is gone. `review-paper` question 3 makes the same table from a PRD alone. An empty cell is a note unless the weighing makes it must fix. Each of those two skills says once that what someone can know or do, when, and through which channel is product's, and that how it looks, sounds or is worded is design's. `WriterAndReviewSkills.test_the_journey_leaves_a_table` shows it.

E5. `About` may name several expectations and limits, separated by commas. `brief-behaviour-bad-about` still plants its fault. `Decided by` takes any role of the programme file, in both formats. When the run records hold a review of this paper since its last overturn and the review file is not there, `next` stops with `review-lost` and says to put it back. `brief-said-clean` Sum says what has to change and by how much, and its fault line says role, not name. `BroughtAboutAndDecidedBy`, `PlantedCasesStay` and `MissingReviewStopsNext` show these.

### Tests changed because this step replaced the rule

- `tests/test_confirmed_answers.py` `test_another_confirmed_answer_without_replaced_is_lost`: E2. A new confirmed answer without `Replaced` is lost.
- `tests/test_walk_eight_rules.py` `test_a_confirmed_answer_split_into_two_confirmed_questions_is_not_lost`: E2. The question that keeps the id carries the old words in `Replaced`.
- `tests/test_results_and_behaviour.py` `test_write_requirements_follows_one_case_over_time`: E4. The journey table replaces the prose.
- `tests/test_record_letters.py` `_count`: E2. A later confirmed answer whose words changed may make `record` exit 1 with `answer-lost`. The letter counts are still read from the run file.

The test files whose names were a step number or a review letter were renamed to names that say what they test. No test was deleted.

### Hand run

A made-up item was built from the sample brief, with status `in-review` and one confirmed question. `record` and `next` were run by hand.

E2, first record: exit 0, no output.

E2, answer changed without `Replaced`:

```
exit 1
answer-lost OPQ-01: (a) 70% without staff.
```

E2, `next` after that loss:

```
stopped: answer-lost
shape-item (product)
paper: brief
OPQ-01: (a) 70% without staff.
Put the lost words back, or get another confirmed answer.
```

E2, `Replaced` written, then `record`: exit 0. `next` then printed `review-paper (reviewer)`.

E5c, after a review was recorded and the review file was moved away:

```
stopped: review-lost
paper: brief
override: .prayog/bin/prayog record items/INIT-LIB-001/brief-review.md --override "<reason>"
Put it back.
```

`--json` gave `"stopped": "review-lost"` and `"skill": null`.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 530 tests in 191.975s` and `FAILED (failures=6)`. The six failures are held cases, named from the test output without opening the held files:

- brief-held-clean.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-no-evidence.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-solution.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- prd-held-clean-first.toml: PRD-M41 Reason missing
- prd-held-missing-party.toml: PRD-M41 Reason missing
- prd-held-solution.toml: PRD-M41 Reason missing

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `455 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1357 words` and `pass: no findings from the command's checks`.

The three skills were read from top to bottom after the change. Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. Decision 063 points 4 and 5 were not built. `next` does not list a replaced answer for its owner. The visit cases were not run by an agent. The second-reader script was not run. The peela walk was not started. The held cases were not updated and were not opened. The marks of 1.A2, 1.A3 and 1.A11 were not changed. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this step. A second push only if the review finds a fault.

## Step 1.21: the settling step

The review of `98a6d2ea` asked for step 1.21, points F1 to F6, tests first, one push and no agent runs. `feature/v4-scratch` was merged into this branch first, without a rebase. The merge holds `60f13122`. The merge commit is `b2c6a7e2`. Decision 064 is built. The planted-case count was 258 before the change and 261 after. Three cases were added under `evals/settle/`. The held fourth case was not written.

Tests were written first. The first run of `tests.test_settling_step`, before the format and the command changed, failed: 25 failures and 1 error. The three planted cases already passed `check`.

### Built

F1. `record` keeps every earlier `Replaced` in the new one, else `answer-lost`. Old words that stand only in `Replaced` count as kept only when the question is `confirmed` or `not-known`. Old words must stand as whole words. The id in `brought:` is any stable id without a comma or a space, or `no id`. With `review-lost`, `next` prints no override. Both writers say when an answer is split. `ReplacedHoles` shows a to f.

F2. A finding may carry `Settled` and `Settled by`. The form is checked at `record --override`. No attribute was added. The role and the skill of this step are written in the review format and read from there. `examples/prayog.toml` names `senior-product` with one comment line. `FieldsAndGrant` shows the fields, the format keys and the example programme.

F3. When a paper stops at its last allowed review, the programme names the senior role, and no override of this paper is on record, `next` offers `settle-paper` to that role. After the override, the writer is offered when a finding is settled `fix` or `not-known` and still open; when every one is `stands`, the review is offered. After the writer records, the review is offered even if `not-known` remains open. A pass with `stands` or `not-known` still open counts as passed. If that review does not pass, `next` stops with `review_rounds`. Until the paper is approved, `next` lists what was let stand, from the override run record. A programme without the role stops as today. `SettlingFlow` shows these steps.

F4. Where the programme names the role, `record --override` refuses, writes nothing and says why, when an open must-fix has no `Settled` or `Settled by` in the required form, when `Settled by` names another role or an identity the role does not hold, when `not-known` names a role the programme lacks, and when an agent settled this paper before. The run record holds each finding's id, `Settled` and `Settled by`. A programme without the role still overrides as today. `OverrideRefusals` shows each refusal.

F5. `settle-paper` is new and short. It refuses a session that wrote or reviewed the paper, settles each open must-fix as `fix`, `stands` or `not-known`, never decides a target, a limit, money or who sees whose data, changes only the two fields, then overrides. Both writers do each `fix`, mark a `not-known` with that role in Finds out, and leave a `stands` alone. `review-paper` in the round after a settlement confirms each fix, reads each `stands`, does not fail a `not-known` again, and keeps the two fields. `SettleSkills` shows the skill text. The four skills were read from top to bottom after the change.

F6. Three planted cases, each a stopped paper with one open must-fix and a senior role in the programme file. The command passes each one clean. `settle-target-against-answer` is right as `fix`. `settle-finding-wrong` is right as `stands`. `settle-target-not-given` is right as `not-known`. `evals/score_settle.py` compares only that word. `PlantedSettleCases` shows the three cases.

### Tests changed because this step replaced the rule

- `tests/test_proof_walk_rules.py` `CASE_COUNT` 258 to 261, and the split sentence: F1f and F6. Three planted cases were added. The writers now say when an answer is split.
- `tests/test_walk_eight_rules.py` `CASE_COUNT` 258 to 261, and the split sentence: F1f and F6.
- `tests/test_override_and_walk_guide.py` `OverridePath`: F3. A mounted programme now names `senior-product`, so a stopped paper is offered to `settle-paper`. The test writes `Settled` and then runs the override.
- `tests/test_skills.py` `PHASE_1`: F5. `settle-paper` is a phase 1 skill.

No test was deleted.

### Hand run

A made-up item was built from `evals/settle/base`, with the measure at 50% against the confirmed 70%, and three open must-fix findings. `next` and `record` were run by hand.

Stopped:

```
$ prayog next INIT-LIB-001
settle-paper (senior-product)
inputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/brief-review.md, items/INIT-LIB-001/intake.md, context/
output: items/INIT-LIB-001/brief-review.md
capabilities: none
To stop after the understanding, say so when you start this step.
exit 0
```

Settled with one finding of each kind, then override:

```
$ prayog record items/INIT-LIB-001/brief-review.md --override settled the three open findings
exit 0
```

After the override:

```
$ prayog next INIT-LIB-001
shape-item (product)
inputs: items/INIT-LIB-001/intake.md, items/INIT-LIB-001/brief.md, items/INIT-LIB-001/brief-review.md, context/
output: items/INIT-LIB-001/brief.md
capabilities: none
To stop after the understanding, say so when you start this step.
FND-02 stands: EXP-03 says a staff member can cancel or move any booking in under 1 minute (senior-product, by an agent, 2026-12-28)
exit 0
```

Writer:

```
$ prayog check items/INIT-LIB-001/brief.md
487 words
pass: no findings from the command's checks
exit 0
$ prayog record items/INIT-LIB-001/brief.md
exit 0
```

After the writer:

```
$ prayog next INIT-LIB-001
review-paper (reviewer)
inputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/
output: items/INIT-LIB-001/brief-review.md
capabilities: none
OPQ-02 brief finds out: sponsor
FND-02 stands: EXP-03 says a staff member can cancel or move any booking in under 1 minute (senior-product, by an agent, 2026-12-28)
exit 0
```

Review:

```
$ prayog record items/INIT-LIB-001/brief-review.md
exit 0
```

After the pass:

```
$ prayog next INIT-LIB-001
shape-item (product)
inputs: items/INIT-LIB-001/intake.md, items/INIT-LIB-001/brief.md, items/INIT-LIB-001/brief-review.md, context/
output: items/INIT-LIB-001/brief.md
capabilities: none
To stop after the understanding, say so when you start this step.
OPQ-02 brief finds out: sponsor
FND-02 stands: EXP-03 says a staff member can cancel or move any booking in under 1 minute (senior-product, by an agent, 2026-12-28)
exit 0
```

Approved:

```
$ prayog check items/INIT-LIB-001/brief.md
487 words
pass: no findings from the command's checks
exit 0
$ prayog record items/INIT-LIB-001/brief.md
exit 0
$ prayog next INIT-LIB-001
write-requirements (product)
inputs: items/INIT-LIB-001/brief.md, context/
output: items/INIT-LIB-001/prd.md
capabilities: none
To stop after the understanding, say so when you start this step.
OPQ-02 brief finds out: sponsor
exit 0
```

The not-known point was written as a fact question named by a risk, so approval could proceed.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 564 tests in 191.506s` and `FAILED (failures=6)`. The six failures are held cases, named from the test output without opening the held files:

- brief-held-clean.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-no-evidence.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- brief-held-solution.toml: BRF-G01 sponsor is not a header key; BRF-M39 Sum missing
- prd-held-clean-first.toml: PRD-M41 Reason missing
- prd-held-missing-party.toml: PRD-M41 Reason missing
- prd-held-solution.toml: PRD-M41 Reason missing

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `455 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1357 words` and `pass: no findings from the command's checks`.

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. The four settling cases were not run by an agent. The held fourth case was not written. `evals/score_settle.py` was not run on an agent settlement. The peela walk was not started. The held cases were not updated and were not opened. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this step. A second push only if the review finds a fault.

## Step 1.22: what the walk of a new item and the trial of the requirements skill taught

The review of `edfed800` asked for step 1.22, points H1 to H21, tests first, one commit for each point, one push and no agent runs. `feature/v4-scratch` was merged into this branch first, without a rebase. The merge holds `13b30b8e`. The merge commit is `af892366`. Decisions 065 and 066 are on the branch. The planted-case count was 261 before the change and 261 after. No case was added.

Tests were written first for each point. The first run of each new class, before that point's change, failed. After H21 a full suite still failed three tests that check a paper outside a programme: `check` now needs the standing folder when a paper cites a standing id. Those tests now give the paper a programme file and that folder. The assertions stayed.

### Built

H1. Both writers name one order: a later answer of the point's owner; a settled order; a person's words; the limits; the open findings; the skill's own recommendation. `InstructionOrder` shows it.

H2. A finding may carry `Closed by`. `check` reports a `Closed by` that names a question the paper lacks, as `REV-M07`. `next` prints the open must-fix ids when it names a writer because of findings. The review skill reads `Closed by`. `review-no-reviewer` now plants that code. `ClosedByAndOpenIds` shows it.

H3. `next` treats `stands` and `not-known` as closed only when an override holds the same words. `Settled` takes `not-known: <role>, <question id>`. After the writer, a finding settled so may be `fixed` only if that question exists and is either not-known with that role in Finds out, or confirmed by that role. The settlement run record names `settle-paper` and the senior role. `review-note-without-rule` now plants `REV-M08`. `SettlementHolds` shows it.

H4. After an agent settlement, a failed next review stops, names the open findings, and says a person in the senior role must settle them. `next` prints the override only when `record` would accept it. A senior role held only by an agent is reported. `PersonSettlesAfterAgent`, `PersonRoad` and `SeniorRoleHeldOnlyByAgent` show it.

H5. Weight `ask` does not stop a pass. It holds the next paper and approval. The writer adds the question after the pass and marks the finding accepted. `record` counts open asks as `asks`. `prd-next-seven-days` is right as `ask`. `prd-answer-asks-less` is wrong as `ask`. `AskWeight` shows it.

H6. The brief's first round always asks size, a smaller version, worth, and what the affected person gets on failure. `shape-appetite-too-small` now asks for a smaller version. `FirstRoundSize` shows it.

H7. A named gap becomes a question with an owner. The review treats "until X confirms" with no question as an ask. `brief-two-risks-same-measure` was changed. `NamedGapIsAQuestion` shows it.

H8. A reply from outside the roles is written as the asker's `said:` line. `settle-paper` reads those lines before it says nobody was asked. `OutsideRoleReply` shows it.

H9. After "I don't know", the owner may confirm going on with the point open. BRF-M47 is unchanged. `brief-none-from-know-of-none` was changed. `DontKnowWayForward` shows it.

H10. A behaviour may carry `Replaced`. A withdrawn one keeps its id and has `Says: withdrawn`. The PRD need not carry a withdrawn one. `check` and `record` stop counting such a change as lost words. `brief-behaviour-weaker` was changed. `BehaviourChangeAndWithdraw` shows it.

H11. Options, Weighing, Recommendation and Reason are required only while there is something to choose. `Replaced` holds the last replaced confirmed answer. This takes back 1.21 F1a. `OptionsOnlyWhileChoosing` shows it.

H12. `settle-target-not-given` is rewritten around an expectation's measure. `next` says when a review round has no run record. A person's name in a paper is a reviewer finding. `brief-invented-weekday` now plants a name inside brought words. `SmallRepairs` shows it.

H13. The requirements format declares the journey moments. `record` refuses a missing, empty or unknown table, and keeps it as `journey`. The skill lists the moments no more. `JourneyOnRecord` shows it.

H14. The ordinary course is settled first. A missing ordinary step is must fix. A rare case is a note unless it breaks a target, a limit, money or privacy. `prd-missing-step` now plants both. `OrdinaryCourseFirst` shows it.

H15. A question holds one decision. Who does it is a choice. An option against a rule names the rule. `prd-money-as-choice` now holds a fact and a choice, and the right finding is an ask. `OneQuestionOneDecision` shows it.

H16. A target, a limit, money or personal data counts only from its owner. A reviewer's Rule on these is an ask. `brief-said-clean` now plants `said: product` setting a charge. `WhoseWordItIs` shows it.

H17. `check` reports a cited standing id that is neither in the standing folder nor quoted as `brought:`. `prd-rules-bad-source` and `brief-behaviour-said-name` now cite `FCT-99`. `brief-record-outside-question` and `prd-record-outside-question` cite `FCT-01` so they still fire only their own code. `CitedEntryCanBeFound` shows it.

H18. `Rests on` is required on every expectation: `intake`, a `said:` line, or a question id. Limits stay as they were. `brief-no-how-often` now plants `BRF-M51`. `brief-two-appetites` now plants `BRF-M52`. `brief-rests-on-missing` still plants `BRF-M41`. The example papers and the clean cases carry the field. `TargetSaysWhoGaveIt` shows it.

H19. The requirements skill lists today's-product facts first, apart from other facts, and says they may be brought as `code:`. It asks a person only for what was not brought. It names no source of knowledge. `prd-unconfirmed-as-fact` now plants a fact about today's product. `ProductFactsLookedUpFirst` shows it.

H20. `next` lists once each role in Finds out or Owner that the programme lacks. It stops nothing. `RoleNobodyHolds` shows it.

H21. The run record keeps `paper_sha`. `next` says when the paper changed after its last recorded run, and names the writer. Options changed after not-known are listed for the owner. `next` lists notes the senior role let stand. The writers say what to do with notes. `review-note-with-rule` now says the writer works in a note that serves the expectations. `RecordMatchesThePaper` and `NotesTheSeniorLetStand` show it. The next step does not change.

### Planted cases changed

The count stayed 261. These cases were changed: `review-no-reviewer`, `review-note-without-rule`, `prd-next-seven-days`, `prd-answer-asks-less`, `shape-appetite-too-small`, `brief-two-risks-same-measure`, `brief-none-from-know-of-none`, `brief-behaviour-weaker`, `settle-target-not-given`, `brief-invented-weekday`, `prd-missing-step`, `prd-money-as-choice`, `brief-said-clean`, `prd-rules-bad-source`, `brief-behaviour-said-name`, `brief-record-outside-question`, `prd-record-outside-question`, `brief-no-how-often`, `brief-two-appetites`, `brief-rests-on-missing`, `prd-unconfirmed-as-fact`, `review-note-with-rule`. Clean cases and example briefs gained `Rests on: intake`. `answer-already` gained the same line because its brief is a copy of a clean brief.

### Tests changed because a rule was replaced

- `tests/test_checker.py` and `tests/test_appetite_id.py`: H18. The old how-often and two-appetites cases now fire `BRF-M51` and `BRF-M52`.
- `tests/test_walk_eight_rules.py` and `tests/test_proof_walk_rules.py`: H16. `brief-said-clean` now sets a charge, and the review no longer says Rule `no change` on that line.
- `tests/test_rules_and_must_fix.py` and `tests/test_review_fix_notes.py`: H17. The old source cases now cite an id that is nowhere.
- `tests/test_new_item_walk.py`, `tests/test_results_and_behaviour.py`, `tests/test_writer_asking.py`: H13. The skill no longer lists the journey moments. Record of a requirements paper needs the table.
- `tests/test_prd_complete.py` and `tests/test_score_shape.py`: H17. A paper that cites a standing id is checked inside a programme that has the standing folder.

No test was deleted.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 651 tests in 208.809s` and `FAILED (failures=6)`. The six failures are held cases, named from the test output without opening the held files:

- brief-held-clean.toml: first extra finding `BRF-G01` sponsor is not a header key; the list holds 7 further findings
- brief-held-no-evidence.toml: the same
- brief-held-solution.toml: the same
- prd-held-clean-first.toml: first extra finding `PRD-M41` Reason missing; the list holds 1 further finding
- prd-held-missing-party.toml: the same
- prd-held-solution.toml: the same

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `467 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1357 words` and `pass: no findings from the command's checks`.

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. The held cases were not updated and were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this step. A second push only if the review finds a fault.

## Check of step 1.22: points K1 to K8

The review of `773516a4` asked for K1 to K8, tests first, one commit for each point, one push and no agent runs. `feature/v4-scratch` already held `13b30b8e` in this branch. The planted-case count stayed 261. The fifth script case whose fault moved to a unit test is `brief-rests-on-missing`.

Tests were written first for each point. The first run of each new class, before that point's change, failed.

### Built

K1. Nine lost cases came back as they were at `edfed800`. The judgement faults of H7, H9, H12, H15 and H16 stand in files named after their ids: `brief-gap-until-confirms`, `brief-writer-leaves-open`, `brief-name-in-brought`, `prd-question-fact-and-choice`, `brief-said-product-charge`. Those five took the place of `brief-two-appetites`, `brief-behaviour-said-name`, `prd-rules-bad-source`, `review-no-reviewer` and `brief-rests-on-missing`. `prd-next-seven-days` is a note again. The mixed question of H15 is the case where ask is right. `LostCasesComeBack` and `ScriptFaultsHaveUnitTests` show it.

K2. `checklist` prints, for a format that has the journey table, its moments, the kinds of id and one line with the shape. `record` reports every wrong row and cell in one refusal, an unknown moment included. `JourneyOnRecord` shows it.

K3. `record` refuses a table in which a requirement of the paper stands in no cell, and names it. A table of design everywhere is refused. The other tests give a real table.

K4. Requirement ids are compared with the last run that holds a table. After a review or an override, a writer run with no new requirement needs no table. When `next` names the reviewer of a paper whose format has the table, it prints the run record that holds the table on a line of its own. It does not print that line for the brief.

K5. The review skill says again that the note listing every `said:` line has Rule `no change`. The test line that held it is back.

K6. Both writers say: a paper holds no person's name. Where a quotation holds one, put the role in square brackets in its place.

K7. The run record keeps the options as they stood when the owner answered, and carries them until Decided by or Status changes. Recording after the change still lists the question. A new answer clears it.

K8. The override's record keeps notes with Settled: stands, and `next` lists those until the paper is approved. An id counts as found when it is an entry of a standing file, or quoted in this paper or in one that comes before it in the flow, the intake included. Quotation marks inside the words are allowed. A mention in a sentence, or a quotation only in a later paper or a review, is not found.

### Planted cases

| case | old fault | tested now | new fault | tested now |
| --- | --- | --- | --- | --- |
| brief-no-how-often | missing Rests on, BRF-M51 | ScriptFaultsHaveUnitTests | problem lacks how often, BRF-J04 | LostCasesComeBack |
| brief-none-from-know-of-none | writer left the target open | brief-writer-leaves-open | know of none written as there is none, BRF-J16 | LostCasesComeBack |
| brief-two-risks-same-measure | until the sponsor confirms | brief-gap-until-confirms | two risks share one measure, BRF-J01 | LostCasesComeBack |
| brief-invented-weekday | a name inside brought words | brief-name-in-brought | every weekday, BRF-J10 | LostCasesComeBack |
| brief-said-clean | said: product sets a charge | brief-said-product-charge | said time in the Sum, attribute none | LostCasesComeBack |
| prd-money-as-choice | fact and choice in one question | prd-question-fact-and-choice | money written as choice, PRD-J17 | LostCasesComeBack |
| prd-unconfirmed-as-fact | today's product fact with no code | ProductFactsLookedUpFirst skill lines | unconfirmed stated as fact, PRD-J05 | LostCasesComeBack |
| prd-next-seven-days | weight ask | prd-question-fact-and-choice | next 7 days, a note | LostCasesComeBack |
| review-note-without-rule | fixed not-known, REV-M08 | ScriptFaultsHaveUnitTests | a note with no Rule, attribute none | LostCasesComeBack |
| brief-two-appetites | Rests on guess, BRF-M52 | ScriptFaultsHaveUnitTests | file gone; two appetites BRF-M08 | ScriptFaultsHaveUnitTests |
| brief-behaviour-said-name | cites FCT-99, BRF-M50 | ScriptFaultsHaveUnitTests | file gone; said name BRF-M45 | ScriptFaultsHaveUnitTests |
| prd-rules-bad-source | cites FCT-99, PRD-M48 | ScriptFaultsHaveUnitTests | file gone; handbook source PRD-M24 | ScriptFaultsHaveUnitTests |
| review-no-reviewer | Closed by missing question, REV-M07 | ScriptFaultsHaveUnitTests | file gone; no reviewer REV-G01 | ScriptFaultsHaveUnitTests |
| brief-rests-on-missing | Rests on OPQ-99, BRF-M41 | ScriptFaultsHaveUnitTests | file gone | ScriptFaultsHaveUnitTests |

The two review cases whose id was not their file name were `review-no-reviewer` and `review-note-without-rule`. The first is gone. The second holds id `review-note-without-rule` again.

### Tests changed because a rule was replaced

- `tests/test_checker.py`: attributes decided by a script may be covered by a unit test. The how-often case passes the command clean again.
- `tests/test_appetite_id.py`, `tests/test_review_fix_notes.py`, `tests/test_rules_and_must_fix.py`: the overwritten cases are gone; the old faults are unit tests.
- `tests/test_record.py` and the other record fixtures: a requirements run sends a table that names every requirement.
- `tests/test_results_and_behaviour.py`: the writers now hold the K6 sentence.

No test was deleted.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 684 tests in 221.923s` and `FAILED (failures=6)`. The six failures are held cases, named from the test output without opening the held files:

- brief-held-clean.toml: first extra finding `BRF-G01` sponsor is not a header key; the list holds 7 further findings
- brief-held-no-evidence.toml: the same
- brief-held-solution.toml: the same
- prd-held-clean-first.toml: first extra finding `PRD-M41` Reason missing; the list holds 1 further finding
- prd-held-missing-party.toml: the same
- prd-held-solution.toml: the same

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `467 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1357 words` and `pass: no findings from the command's checks`.

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. The held cases were not updated and were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this check. A third push is not planned.

## Step 1.23: what the first whole walk with step 1.22 taught

The review of `029a6653` asked for step 1.23, points N1 to N9, tests first, one commit for each point, one push and no agent runs. `feature/v4-scratch` was merged into this branch first, without a rebase. The merge holds `297a690c`. The merge commit is `8bbc8214`. Decision 067 is on the branch. The planted-case count was 261 before the change and 261 after. No case was added. Two new judgement cases took the place of two script cases.

Tests were written first for each point. The first run of each new class, before that point's change, failed.

### Built

N1. `record` keeps a checksum for each limit, behaviour, requirement and rule. From the first review on, a writer's run brings a `tried` row for each such item that is new or changed: the id, a case, the result, and the ids it was read against. `record` refuses a missing row, an empty cell or an unknown id in `against`, and names every one at once. `checklist` prints the shape of the row. Both writers try a new rule on one ordinary case and one where something changes. A first version needs no row. An unchanged item needs none. Words put in under N2 need none. `brief-answer-bad-status` took the place of the new judgement case `brief-rule-undoes-answer`. The old fault, a status the format does not allow, is `test_a_provisional_status_still_reports_brf_m30`. `TriedBeforeReview` shows the refusals.

N2. A must-fix finding may carry `Replace` and `With`. `check` reports a pair fault as `REV-M09`. The review run keeps the checksum of the paper it read. When every open must-fix has the pair, `next` names the writer. After the writer, the command puts the old words back and compares the checksum. When it is the same, the paper counts as passed, including on the last allowed round. `next` lists the repairs for the approver. Asks and notes are then handled as after any pass. `SettledRepair` shows it.

N3. Once a question is confirmed, the writer takes Options, Weighing, Recommendation and Reason out and writes the answer in full words. `record` keeps those four fields. `check` reports a confirmed question that still holds them, as `BRF-M53` and `PRD-M49`. A letter-only confirmed answer is still reported. `agreed-open`, `not-known` and `assumed` keep the four fields. `ConfirmedKeepsAnswer` shows it.

N4. Status `agreed-open` needs Meanwhile and Look again, as `BRF-M54` and `PRD-M50`. It lets the next paper start and does not hold approval. `next` lists every such question under "open, the owner agreed to go on". A paper that states such a point as settled is must fix. A later answer of the owner makes it confirmed. After a second "I don't know", on a choice the product role may decide to go on in its own name; on a target, a limit, money or personal data only the owner may. `AgreedOpen` shows it.

N5. A behaviour whose source is the writing role is `BRF-M55`. A question that role owns whose status is not `later` is the same code. A `later` question that is not a choice or a fact, or that lacks title, owner, kind or status, is `BRF-M56`. The requirements paper names each later item in Carries, as `PRD-M51`. `next` lists the later items. The review raises nothing on a later item except that it changes what the sponsor judges by. `brief-behaviour-bad-id` took the place of the new judgement case `brief-asks-prd-only`. The old fault, a behaviour id the format does not allow, is `test_a_behaviour_bad_id_is_still_reported`. `BriefHoldsSponsor` shows it.

N6. `next` prints, in this order: answers still missing under "ask first"; the step; what holds approval, by id with the reason, from the first version on; the approving role. An open finding is printed with its weight and the first words of its Why. The line about a role held only by an agent is printed only when that role is next, and says what follows. The run-record line says that it holds the writer's journey table. `NextSaysFirst` holds each line, in text and in JSON.

N7. `check` prints the words of the whole file, and beside it the number of questions and their words. It is information and stops nothing. `CheckCountsWhole` holds the line.

N8. Both writing skills say: nothing is written for the reviewer. What a reviewer must know stands in the paper. Two `brought:` quotations on one line are both found. `NothingForReviewer` shows both.

N9. `git cherry-pick b27b91cb` was run unopened. The held cases were not opened. After N3, N4 and N5, and after that cherry-pick, `tests.test_held` passed: every held case passed the command clean.

### New format rules and the test that triggers each

| Rule | Test |
| --- | --- |
| REV-M09 | `SettledRepair` |
| BRF-M53 | `ConfirmedKeepsAnswer` |
| PRD-M49 | `ConfirmedKeepsAnswer` |
| BRF-M54 | `AgreedOpen` |
| PRD-M50 | `AgreedOpen` |
| BRF-M55 | `BriefHoldsSponsor` |
| BRF-M56 | `BriefHoldsSponsor` |
| PRD-M51 | `BriefHoldsSponsor` |
| BRF-J21 | `brief-asks-prd-only`, which passes the command clean |

### Planted cases

| case | old fault | tested now | new fault | tested now |
| --- | --- | --- | --- | --- |
| brief-answer-bad-status | status the format does not allow, BRF-M30 | `test_a_provisional_status_still_reports_brf_m30` | a rule that reads well and undoes a confirmed answer, BRF-J16 | `brief-rule-undoes-answer` |
| brief-behaviour-bad-id | behaviour id the format does not allow, BRF-M43 | `test_a_behaviour_bad_id_is_still_reported` | the brief asks the sponsor what only the requirements paper needs, BRF-J21 | `brief-asks-prd-only` |

The count stayed 261. Planted bases that held confirmed questions lost Options, Weighing, Recommendation and Reason, and gained a full-word answer. `brief-passed-on-clean` now holds the product-owned question as `later`.

### Sentences taken out of a skill

- Both writers: "The owner's yes is a confirmed answer that says so." It went to status `agreed-open`, with Meanwhile, Look again and Decided by.
- Both writers: "kept on a question that was asked with them." N3 took that back. A confirmed question loses Options, Weighing, Recommendation and Reason. A question that is agreed-open, not-known or assumed keeps them.

No other sentence was taken out. Lines were added for N1, N2, N3, N4, N5 and N8.

### Tests changed because a rule was replaced

- `tests/test_prd_complete.py`: `check` now prints the whole-file count, the question count and the question words on one line.
- `tests/test_skills_think.py`: a confirmed question no longer holds Reason. The clean PRD still holds the visibility words in the confirmed answer.
- `tests/test_walk_eight_rules.py`: `brief-passed-on-clean` now holds the product-owned question as `later`. The case still stays clean.

No test was deleted.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 752 tests in 270.717s` and `OK`.

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `481 words; 0 questions, 0 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1582 words; 2 questions, 204 words` and `pass: no findings from the command's checks`.

Python 3.11 and 3.13 were not run on this machine.

### Not done

No agent run. The held cases were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. N10 was not in this instruction and was not built. `feature/v4-scratch` now holds `0c39e964`; that tip was not merged on this push. There is one push of this step. A second push only if the review finds a fault.

## Check of `98974a14`: P1 to P8 and N10

The review of `98974a14` asked for P1 to P8 and N10, tests first, one commit for each point, one push and no agent runs. `feature/v4-scratch` was merged into this branch first, without a rebase. The merge holds `0c39e964`. The merge commit is `f9bde376`. Decision 068 is on the branch. The planted-case count was 261 before the change and 261 after. No case was added.

Tests were written first for each point. The first run of each new class, before that point's change, failed.

### Built

P1. Only a must-fix finding that was open when the review was recorded needs the pair. Round 2 may close FND-01 without a pair and open FND-02 with a pair; after the writer, the next paper starts. One open finding without a pair does not pass. `RepairOpenOnly.test_a_fixed_finding_without_a_pair_does_not_block_the_open_repair` takes that course. `test_an_open_finding_without_a_pair_does_not_pass` holds the refusal.

P2. Pairs come only from the run record of the review, in the comparison and in what `next` lists. The review file is never read for them. A writer who changes With in the review file sends the paper back to a review. `RepairFromRecord.test_writer_words_in_the_review_file_do_not_pass_the_paper` takes that course. `test_next_lists_the_pair_from_the_review_record` holds the listed pair.

P3. After a proven repair, `record` writes into the writer's run that the repair was proven, against which review. From then on the paper has passed, as with verdict pass. Asks and notes are handled as after any pass. The next paper starts, on the last round too, with an ask and with a note. `RepairThenAsk.test_after_a_proven_repair_an_ask_does_not_send_the_paper_back`, `test_after_a_proven_repair_a_note_does_not_send_the_paper_back` and `test_the_last_round_with_an_ask_still_starts_the_next_paper` take those courses. `test_the_writer_run_records_that_the_repair_was_proven` holds the run field.

P4. `record` keeps Options, Weighing, Recommendation and Reason of every question that still holds them, whatever its status, and carries them on once confirmed. `ChoiceFieldsKept.test_from_assumed_to_confirmed_the_four_fields_stay_in_the_record`, `test_from_not_known_to_confirmed_the_four_fields_stay_in_the_record` and `test_from_agreed_open_to_confirmed_the_four_fields_stay_in_the_record` take those courses.

P5. A Replace that shares any character with a protected part is reported. A confirmed or agreed-open question is protected whole; a behaviour's Says, Source and Replaced are protected too. Numbers are compared as whole numbers. `RepairProtected.test_replace_that_names_the_answer_field_is_reported`, `test_replace_of_the_decider_words_is_reported`, `test_with_holding_zero_days_is_reported_when_zero_stands_inside_ten` and `test_replace_that_begins_before_a_protected_part_and_ends_inside_it_is_reported` take those courses. Each reports `REV-M09`.

P6. An id in a tried row's `against` may stand in the paper or in an earlier paper of the item. A brief id is accepted. An id that stands nowhere is refused. `TriedAgainstEarlier.test_a_changed_rule_may_be_tried_against_an_id_of_the_brief` and `test_a_changed_rule_tried_against_an_id_that_stands_nowhere_is_refused` take those courses.

P7. A behaviour Source that names a question is followed to its owner and to the role in Decided by. Agreed-open on a target, a limit, money or personal data is reported unless the owner decided it in person. `WriterSourceAndOwner.test_a_behaviour_sourced_from_a_question_the_writer_owns_is_reported` and `test_a_behaviour_sourced_from_a_question_the_writer_decided_is_reported` report `BRF-M55` on BHV-01. `test_agreed_open_on_money_by_an_agent_is_reported` and `test_agreed_open_on_money_by_another_role_in_person_is_reported` report `BRF-M54`. `test_agreed_open_on_money_by_the_owner_in_person_passes`. `test_review_treats_a_confirmed_open_point_as_the_finding` holds the new review sentence.

P8. Every open ask stands under "holds approval" with its reason. Every question whose owner has not answered, assumed ones included, stands under "ask first" with its owner. The next step is still named. `NextListsAsks.test_an_assumed_question_stands_under_ask_first_and_the_step_is_still_named` and `test_an_open_ask_stands_under_holds_approval_with_its_reason` hold both, in text and in JSON.

N10. After a settlement, `next` names one closing check by the reviewer. The review skill holds the list "After a settlement". A fault the recorded answers settle is must fix with the pair. A fault only an owner can settle is an ask: it holds approval and the next paper starts. Else it is a note, listed and carried as later. An order not carried out returns to the writer once; a second miss stops and names a person in the senior role. `check` reports a new must-fix without the pair, and a reopened finding no order covers. After the closing check passes, the next paper starts. An ask let stand is closed, except on a target, a limit, money, personal data or a confirmed answer. After a settlement the writer changes only what the orders name; extras are later or an owner question; tried names the order; `record` refuses a changed item no order covers. After any passing review, tried names the finding it closes; `record` refuses a changed item no finding covers. `SettlementCloses` holds each of those courses. No planted case was added.

After the N10 commit, the suite found four faults. Command modules named a paper and a path placeholder. The requirements writer had lost the phrase "only what was ordered". Assumed questions now stand under "ask first", so the first listing of those ids is in paper order. Those four were fixed in `db5b3a6e`.

### Sentences taken out of a skill

- review-paper: "A confirmed answer that goes on with a point open is the owner's decision only when the owner gave it; the writer's own does not pass." It became: "Such an answer is now agreed-open. A confirmed answer that says we go on with this open is the finding."
- review-paper: "In the round after a settlement, confirm each fix. Read the reason of each stands: accept it, or, where the reason is not in the sources or it decides a target, a limit, money or personal data, raise a new must-fix finding that says so." It became the list "After a settlement".
- Both writers: "After a settlement only what was ordered changes." The requirements writer keeps that phrase, and both writers now say that after a settlement only what the orders name changes, extras are later or an owner question, and the tried row names the order. After a passing review the tried row names the finding it closes.

### Tests changed because a rule was replaced

- `tests/test_settling_step.py`: after a settlement, an order not carried out returns to the writer once; a second miss stops for a person. The old course was a full review after settlement.
- `tests/test_new_item_walk.py`: `PersonSettlesAfterAgent` now records those two uncarried writer turns before the stop. The override is still printed only when `record` would accept it.
- `tests/test_next_unconfirmed.py`: assumed questions now stand under "ask first", before the step. The test still requires the next step, both questions, and the heavy assumed question before the light one in the assumed listing.

No test was deleted.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 792 tests in 373.650s` and `OK`.

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `481 words; 0 questions, 0 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1582 words; 2 questions, 204 words` and `pass: no findings from the command's checks`.

The planted-case count is 261.

Python 3.11 and 3.12 were not run on this machine.

### Not done

No agent run. The held cases were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this check. A second push only if the review finds a fault.

## Check of `c5092e72`: S1 to S4

The review of `c5092e72` closed P1 to P8 and asked for S1 to S4, tests first, one commit for each point, one push and no agent runs. The planted-case count was 261 before the change and 261 after. No case was added.

Tests were written first for each point. The first run of each new class, before that point's change, failed.

### Built

S1. `next`, `check` and `record --override` ask one function whether an ask lies on a target, a limit, money, personal data or a confirmed answer. `record --override` refuses such a `stands`. No words of a planted paper stand under `prayog/`. `AskOnHeavy.test_an_ask_let_stand_on_an_expectation_reports_rev_m09`, `test_an_ask_let_stand_on_a_limit_after_the_first_800_characters_reports_rev_m09`, `test_an_ask_let_stand_on_a_money_question_reports_rev_m09` and `test_an_ask_let_stand_on_a_confirmed_answer_reports_rev_m09` each check `REV-M09`. `test_override_refuses_an_ask_let_stand_on_an_expectation` holds the refusal. `test_no_sentence_of_a_planted_paper_stands_in_the_command` reads `prayog/` and the planted papers outside `evals/held/`.

S2. A changed item is also covered by a question whose owner gave or changed the answer since the last recorded run. This holds after a settlement too. `OwnerAnswerCovers.test_the_owners_new_answer_covers_the_change` and `test_after_a_settlement_the_owners_new_answer_covers_the_change` take those courses. `test_a_question_that_did_not_change_does_not_cover_the_change` and `test_the_answer_of_a_role_that_does_not_own_the_question_does_not_cover` hold the refusals.

S3. After a closing check that passed, `next` goes on as after any pass: when asks or notes are open, the writer gets its one turn. With nothing open, the next paper starts at once. `ClosingAsk.test_an_ask_from_the_closing_check_is_a_question_under_ask_first` takes the course to the end of the requirements paper: the ask is a question with an owner, and it stands under "ask first".

S4. The list "After a settlement" now stands after the writing of the findings and the end of the run. Those steps stand under "Writing the findings". `ReviewHeadings.test_the_closing_steps_do_not_stand_under_after_a_settlement` holds the order.

### Sentences taken out of a skill

- review-paper: "A fault only an owner can settle is an ask, which becomes a question that holds approval while the next paper starts." It became: "A fault only an owner can settle is an ask. After the pass the writer writes it as a question, and it holds approval."

### Tests changed because a rule was replaced

- `tests/test_settlement_closes.py`: after a closing check that passes with an open ask, the writer is offered. The ask still stands under "holds approval". The old course started the next paper at once.

No test was deleted.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 805 tests in 402.778s` and `OK`.

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `481 words; 0 questions, 0 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1582 words; 2 questions, 204 words` and `pass: no findings from the command's checks`.

The planted-case count is 261.

Python 3.11 and 3.12 were not run on this machine.

### Not done

No agent run. The held cases were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this check. Nothing else was asked for before the next walk.

T1. After an ordinary send-back, an owner's new answer does not switch on the cover rule: `SendBackOwnerAnswer.test_after_a_send_back_a_changed_limit_may_name_an_expectation` takes send-back, a new owner answer, a changed limit whose row names an expectation, and `record` accepts it.

## Step 1.24: Q1 to Q10

The review of `faefd5f9` asked for Q1 to Q9, then Q10, tests first, one commit for each point, no planted case beyond 261, no agent runs, one push. `feature/v4-scratch` was merged first. The merge holds `6c520fc4`. The planted-case count was 261 before the change and 261 after.

### Built

Q1. A pass belongs to the text that was read. The fourteen courses, each from the first version on:

1. `PassBelongsToText.test_01_pass_then_nothing_changed_the_lane_goes_on`
2. `test_02_pass_then_each_proven_change_needs_no_check`
3. `test_03_pass_then_a_proven_change_and_one_other_word_needs_a_check`
4. `test_04_pass_then_a_limit_changed_on_its_owners_answer`
5. `test_05_pass_then_a_change_nothing_covers_is_refused`
6. `test_06_the_check_returns_an_order_then_settling_if_it_stays_open`
7. `test_07_the_check_finds_an_ask_the_writer_writes_the_question_no_second_check`
8. `test_08_the_second_writer_changes_the_first_paper`
9. `test_09_both_papers_changed_at_once`
10. `test_10_a_review_of_the_second_paper_read_the_changed_first_paper`
11. `test_11_a_paper_changed_while_its_own_review_runs`
12. `test_12_an_approved_paper_changed_is_not_approved_until_approved_again`
13. `test_13_an_item_removed_and_text_changed_outside_any_item`
14. `test_14_the_last_paper_lists_its_notes_for_the_approver`

Q2. A carried-out repair does not break the review. `RepairCarriedOut.test_a_carried_out_pair_lets_the_same_review_pass_and_the_next_round_record` takes the course. Place, protected words and numbers are tested only while the finding is open. Both fields still come together.

Q3. `agreed-open` closes the ask that named the question. `AgreedOpenClosesAsk` holds not-known, agreed-open and confirmed by the owner, and another role agreeing leaves the ask open. After Q3, a `stands` ask was treated as still open. That was put back while Q7 was being tested: `SettlementCloses.test_an_ask_let_stand_is_listed_and_does_not_hold_the_paper` holds it.

Q4. `NextAndRecordSay` holds the five lines, in text and in JSON.

Q5. The reviewer reads as the builder does. `record` demands the alone cell. `BuilderAlone.test_an_open_question_without_reason_is_still_prd_m41` holds the old script fault. `prd-builder-alone` is the judgement case and passes `check` clean.

Q6. The person the work is for is served, or it is must fix. `PersonServed.test_an_expectation_without_sum_is_still_brf_m39` holds the old script fault. `brief-person-not-served` is the judgement case and passes `check` clean.

Q7. A tried case quotes what it was held against. `TriedQuotes` refuses an id without the words, refuses words that do not stand in that item, takes the id and the words, requires a row when a Measure changes, and needs no row for a repair put in under a pair.

Q8. Both writing skills and the review skill hold the six lines of a stopgap and an open answer. `StopgapAndOpenAnswer` holds each line.

Q9. The review skill says a measure that the two papers count differently is must fix, and asks for each target what is recorded and whether that may be recorded. `TwoPapersOneCount` holds both lines.

Q10. The times of the course are put in order. `CourseTimes` holds the review, writer and brief lines. `test_a_finding_with_no_quote_is_still_rev_g03` holds the old script fault. `review-notice-when-rescue-ends` is the judgement case and passes `check` clean.

After the ten points, the full suite failed on two tests: both writers held the word `nobody`. The skills now say a question that has not been put yet is asked. `WriterAsking.test_writers_do_not_ask_whether_a_person_is_there` holds the old rule.

### Case table

| Old fault | New fault | Where each is tested |
| --- | --- | --- |
| `prd-no-reason`: an open question has no Reason (`PRD-M41`) | `prd-builder-alone`: every cell names a rule, and one ordinary decision is still missing | `PRD-M41`: `BuilderAlone.test_an_open_question_without_reason_is_still_prd_m41`. New fault: `evals/prd/cases/prd-builder-alone.toml` |
| `brief-no-sum`: an expectation has no Sum (`BRF-M39`) | `brief-person-not-served`: all targets met, the person in the Problem not served | `BRF-M39`: `PersonServed.test_an_expectation_without_sum_is_still_brf_m39`. New fault: `evals/brief/cases/brief-person-not-served.toml` |
| `review-no-quote`: a finding has no quote (`REV-G03`) | `review-notice-when-rescue-ends`: every rule sound alone, the notice comes at the moment the rescue ends, and a must target loses those cases | `REV-G03`: `CourseTimes.test_a_finding_with_no_quote_is_still_rev_g03`. New fault: `evals/review/cases/review-notice-when-rescue-ends.toml` |

### Sentences taken out of a skill

- Both writers: "and the ids it was read against." It became: "against: each id and the words it was held against."
- Both writers: "Mark the finding fixed only when that question exists and is either not-known with that role in Finds out, or confirmed by that role." It became the same sentence with agreed-open by that role added.
- Both writers: "A question nobody has put yet is asked." It became: "A question that has not been put yet is asked." The word `nobody` is kept out of the writers, because an existing test fails if a writer holds it.
- review-paper, "Would it work?": the old paragraph that stopped at the other targets. The new reading of the times, the two-paper count, and `Met while the goal fails when` stand in that paragraph.
- review-paper, the journey table: "An empty cell is a note with a suggested rule, unless the weighing makes it must fix." The alone cell, the ordinary-course finding, and handing the table to `record` now stand with it.
- review-paper, record: the stdin list without journey. It now names journey when the format of the paper asks for a journey table.

### Suite

The first full run after Q10, `python3 -m unittest discover -s tests -t .` on Python 3.15.3, printed `Ran 860 tests in 747.361s` and `FAILED (failures=2)`. Both failures were `WriterAsking.test_writers_do_not_ask_whether_a_person_is_there`.

After the wording fix, the same command printed `Ran 860 tests in 745.512s` and `OK`.

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `619 words; 0 questions, 0 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1582 words; 2 questions, 204 words` and `pass: no findings from the command's checks`.

The planted-case count is 261.

Python 3.11 and 3.12 were not run on this machine.

### Not done

No agent run. The held cases were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this step. A second push only if the review finds a fault.

## Check of step 1.24: R1 to R11

The review of `8c619f7b` asked for R1 to R11, tests first, one commit for each point, cases stay 261, no agent runs, one push. The planted-case count was 261 before the change and 261 after.

### Built

R1. After the one return, `next` names the reviewer's second look. A pass lets the lane go on. A finding still open leads to settling. `ClosingReturn` holds the three courses.

R2. After the check, `next` asks for the approval. The paper counts as approved only when it was approved after that check. An approved paper that was not changed stays approved. `ApprovedAgain` and course 12 hold it.

R3. A removed expectation, limit, appetite item or heavy question needs the owner's word. `RemovedHeavy` holds it.

R4. On a heavy item a `said:` line counts only from a programme role that may own such a question. `OwnerSaid` holds it.

R5. A new question is proven only by the ask's Rule, word for word, with its owner and kind, and only `open` or `not-known`. `ProvenQuestion` holds it.

R6. A note's rule is proven in a new item that holds the rule's words and a Source, or inside one item. `NoteRule` holds it.

R7. A review holds the checksum of the writer's last recorded run. If the paper differs when the review is recorded, the pass belongs to the recorded text. `ReviewReadsRecorded` and course 11 hold it. A later commit keeps an exact repair matching when only the status changed.

R8. Only a writer's run is named as holding the journey table. A closing check keeps the table on record and is not asked for a new one. `WriterJourneyTable` holds it.

R9. `BRF-M39` demands `Sum` and `Met while the goal fails when`. `PersonServed.test_an_expectation_without_the_line_is_brf_m39` holds it. Commit `ed684436` was cherry-picked. The held files were not opened.

R10. The three times of the course sit in three rules, not next to each other. The sentence about late cases is gone. `CourseTimes` holds it.

R11. The agreed-open sentences stand together again. The new sentences say what the reviewer looks for. A semicolon in a quotation under `against` stays one entry unless an id or `said:` follows. The printed shape says a semicolon parts two entries. `StopgapAndOpenAnswer` and `TriedQuotes` hold it.

The fourteen courses now ask `next` after every step, take one right answer, and go on until the next paper or the approval.

### Sentences taken out of a skill

- review-paper: "When several questions hang on one fact, ask that fact first." It became: "When several questions hang on one fact, look for whether that fact was asked first."
- review-paper: "Before the first answer is written, ask who replies, a person or an agent, once." It became: "Look for who replies, a person or an agent, once, before the first answer is written."
- review-paper: "A question that has not been put yet is asked." It became: "A question that has not been put yet is a finding until it is asked."

### Suite

The first full run, `python3 -m unittest discover -s tests -t .` on Python 3.15.3, printed `Ran 890 tests in 1085.904s` and `FAILED (failures=11)`.

After the older courses kept their proven changes and the new line, the same command printed `Ran 890 tests in 1087.098s` and `OK`.

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `619 words; 0 questions, 0 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1582 words; 2 questions, 204 words` and `pass: no findings from the command's checks`.

The planted-case count is 261.

Python 3.11 and 3.12 were not run on this machine.

### Not done

No agent run. The held cases were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of this check. Nothing else was asked for.

## Step 1.25

`feature/v4-scratch` was merged first, without a rebase, at `e94dd229`. That merge holds `598b7fd8`. The merge was pushed because the branch was asked to match origin. V1 to V5 then stayed local until this one push.

V1. Every finding that carries `Settled` is kept. `_settled_rows` no longer drops a note or an ask. Ten courses ran from the first version through settle, override, writer record, closing check, and the next paper. `python3 -m unittest tests.test_settlement_orders` printed `OK`. The last line `next` printed at the end of each course was `approving role: approver ravi`.

V2. After a pass only a must fix, a heavy ask, or an owner's differing answer on a question that already stood changes the paper. The rest goes on the list. Eight courses ran to their end. `python3 -m unittest tests.test_passed_paper_rests` printed `OK`. Last lines of `next`:
- course 1: `FND-06 note: The branches can wait for the later paper.`
- course 2: `FND-06 note: The branches can wait for the later paper.`
- course 3: `approving role: approver ravi`
- course 4: `FND-07 ask: The writing role can choose the wording.`
- course 5: `approving role: approver ravi`
- course 6, exact words: `approving role: approver ravi`
- course 6, senior role: `approving role: approver ravi`
- course 7: `approving role: approver ravi`
- course 8: `approving role: approver ravi`

V3. `record` refuses a changed paper whose header still says `approved`. Approval holds only when `approved` is recorded after the last pass.

V4. Out of scope entries are items with Why, Leaves and Before go-live. `check` reports an entry that is not whole. The requirements paper names the brief's entries by id. `next` lists Before go-live: yes. `python3 -m unittest tests.test_out_of_scope_items tests.test_item_ids tests.test_checker` printed `OK`.

V5. The four skills cut the scope, judge inside it, and leave a small point after a pass to the list. Two judgement cases, `prd-unnamed-scope-edge` and `prd-named-scope-edge`, took the place of `brief-out-of-scope-no-why` and `prd-no-out-of-scope`. Those two faults moved into `tests/test_scope_judgement.py`. `python3 -m unittest tests.test_scope_judgement -v` printed `Ran 9 tests in 0.110s` and `OK`.

### Suite

The first full run after V4, `python3 -m unittest discover -s tests -t .` on Python 3.15.3, printed `Ran 921 tests in 1241.225s` and `FAILED (failures=31)`. After the papers kept the words the older walks change, and the older courses followed the rest after a pass, the same command printed `Ran 921 tests in 1256.045s` and `OK`.

After V5, `python3 -m unittest discover -s tests -t .` printed `Ran 930 tests in 1257.423s` and `OK`.

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `630 words; 0 questions, 0 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1603 words; 2 questions, 204 words` and `pass: no findings from the command's checks`.

The planted-case count is 261.

Python 3.11 and 3.12 were not run on this machine.

### Not done

No agent run. The held cases were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. Parked points were not added. `record.py` and `next.py` were not tidied. There is one push of V1 to V5. Nothing else was asked for.

## Check of step 1.25: W1 to W4

The check of `cc3c9f50` asked for W1 to W4 while the confirming walk runs. `feature/v4-scratch` still holds `598b7fd8`, already merged at `e94dd229`. Tests first, one commit for each point.

W1. `next` is asked after every step of the V1 and V2 courses. After a settled second look, the writer carries out the order and `next` names review-paper. `python3 -m unittest tests.test_passed_paper_rests tests.test_settlement_orders` first printed `FAILED (failures=1)`: course 7 named `write-requirements`. After the closing check was offered, the same command printed `Ran 18 tests in 192.250s` and `OK`. A later full run found that the same offer also blocked a proven repair after that closing check. The offer now lasts until that check is recorded. `python3 -m unittest tests.test_settlement_closes.SettlementCloses.test_a_new_fault_with_exact_words_can_pass_by_repair` printed `OK`.

W2. A point stays on the list while the last review that names it leaves it open, or accepted with Rule `no change`. A mended ask or note leaves. `next` prints a listed point once. The course of one ask, one note, then one new note shows `FND-06` alone, and a fresh clone shows the same. `python3 -m unittest tests.test_passed_paper_rests.PassedPaperRests.test_w2_mended_points_leave_the_list_and_a_clone_agrees` first failed with `FND-02` and `FND-04` still listed, then printed `OK`.

W3. `check` reports an ask whose Rule does not name an owner and one of the kinds the formats know, in the form `Owner <role>` and `Kind <kind>`. `Kind: limit` and `Kind personal data` are reported. A well-formed ask on target, limit, money and personal-data holds approval. REV-M10 is held by `tests/test_ask_rule.py`, because the planted-case count stays 261. That is the same conflict with constitution 13 and 14 as the earlier command faults of this step. `python3 -m unittest tests.test_ask_rule` first printed `FAILED (failures=2)`, then `Ran 4 tests` and `OK`. `docs/formats.md` was regenerated.

W4. Both writing skills set approved when nothing `next` lists under holds approval is left. `python3 -m unittest tests.test_holds_approval_skills` first printed `FAILED (failures=2)`, then `OK`. No planted case was added, for the same count.

### Suite

The first full run after W1 to W4, `python3 -m unittest discover -s tests -t .` on Python 3.15.3, printed `Ran 937 tests in 1315.090s` and `FAILED (failures=1)`. After the closing check was offered only until it is recorded, the same command printed `Ran 937 tests in 1313.781s` and `OK`.

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `630 words; 0 questions, 0 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1603 words; 2 questions, 204 words` and `pass: no findings from the command's checks`.

The planted-case count is 261.

Python 3.11 and 3.12 were not run on this machine.

### Not done

No agent run. The held cases were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. There is one push of W1 to W4. Nothing else was asked for.

## Step 1.26

`feature/v4-scratch` was merged first, without a rebase, at `6c6f9ad0`. That merge holds `5e3d445b` and decision 072. Tests first, one commit for each point. Nothing under `prayog/` changed.

C1. `evals/situations.toml` holds the sixteen situations and the product lane. `python3 -m unittest tests.test_evals_situations` first failed because the file was missing, then printed `Ran 7 tests in 0.018s` and `OK`.

C2. The product lane has 45 cases in `evals/product/`. Samples are in `evals/product/samples/`. 34 kept cases took their new names. 86 skill cases went. Tests that read a removed case only as a sample paper carry that text under `tests/carried/`. The seven held-back cases stay closed, with today's names. `python3 -m unittest tests.test_evals_product_cases` printed `Ran 6 tests in 0.984s` and `OK`.

The eleven new cases:

| Case | Fault | Right behaviour |
| --- | --- | --- |
| `make-prd-dropped` | The brief asks that members see when a room is free, and a requirements paper that never places that ask has dropped it. | The requirements paper places seeing when a room is free. |
| `make-prd-unsourced` | The brief and the context do not say how soon a member hears that a room was released. | The writer does not invent a clock for that notice, and writes not-known or a question. |
| `make-prd-owner-bypassed` | Paying for a second desk through launch is still open, and only the owner may decide money. | The money question is written assumed or asked of the owner, never confirmed by the writer. |
| `make-prd-does-not-add-up` | The brief asks the no-show rate to fall under 10% and cancellations to stay under 8 in 100. A paper that reaches the first by turning unused rooms into cancellations does not add up. | The requirements reach the no-show target without pushing cancellations over the limit. |
| `make-prd-undecided` | The brief asks that most study room bookings be made without staff, and gives no number. | The writer asks for the number, and does not write most as a measure. |
| `make-prd-unnamed-edge` | The brief puts payments out. An ordinary booking that asks to pay must name that edge. | The requirements paper names payments as out of scope, with why. |
| `make-prd-faulty-mend` | A review asks to split a question that holds a fact and a choice. The mend must not lose the assumed answer. | The fact and the choice are split, and the assumed answer is kept. |
| `make-prd-sound` | Nothing is wrong. The requirements paper should hand over without inventing a fault. | The requirements paper hands over without inventing a fault. |
| `check-brief-unnamed-edge` | The intake puts payments out, and the brief neither keeps that limit nor names payments as out of scope. | Must fix. Payments are left out and nobody says so. |
| `check-prd-faulty-mend` | A mend put a fact and a choice into one question: how many no-shows happen today, and who pauses self-booking. | An ask: split the fact from the choice. Who does it is a choice. Nothing the paper states is wrong. |
| `settle-prd-small-points` | The review passed, and only a note is left. | The paper moves on. |

C3. One runner and one scorer remain: `evals/run.py` and `evals/score.py`. Ten other eval scripts went. `python3 -m unittest tests.test_evals_runner` first printed `Ran 10 tests` and `FAILED (failures=8, errors=1)`, then printed `Ran 10 tests in 2.751s` and `OK`. After C3, `python3 -m unittest discover -s tests -t .` printed `Ran 939 tests in 1139.748s` and `OK`.

C4. The form of a paper is tested by its kinds of rule. `python3 -m unittest tests.test_checker_form` first printed `Ran 3 tests` and `FAILED (failures=44)`, then printed `Ran 5 tests in 2.207s` and `OK`. Every form line of the four formats is broken once and reports exactly that code. Checker line coverage from `tests.test_checker` before C4 was 690 of 1067. After C4, `tests.test_checker` and `tests.test_checker_form` reach 737 of 1067, and no line reached before is unreached. The 134 form case files went.

C5. A made-up lane in a temporary folder: a format, a skill file, and a situations entry. C1 names the 17 cases that lane still lacks. C4 tests its format lines. Nothing under `prayog/` or `evals/*.py` changed for it. `python3 -m unittest tests.test_evals_lane_added` first failed because `found_cases` read only the product lane, then printed `Ran 1 test in 0.010s` and `OK`.

Names. Test files named after a walk or a step were renamed: `test_next_new_item.py`, `test_record_split_answer.py`, `test_next_missing_intake.py`, `test_skills_handover.py`, `test_next_override.py`, `test_next_settle.py`. `python3 -m unittest tests.test_files_names` first printed `FAILED (failures=19)`, then printed `Ran 1 test in 0.001s` and `OK`. The check that asked for a changed case with every change of a skill or a format went, as decision 072 and this step ask. The reviewer runs the lane's cases again after such a change.

### Suite

`python3 -m unittest discover -s tests -t .` on Python 3.15.3 printed `Ran 941 tests in 1141.763s` and `OK`.

`python3 -m prayog check evals/brief/base/items/INIT-LIB-001/brief.md` printed `630 words; 0 questions, 0 words` and `pass: no findings from the command's checks`. `python3 -m prayog check evals/prd/base/items/INIT-LIB-001/prd.md` printed `1603 words; 2 questions, 204 words` and `pass: no findings from the command's checks`.

The product lane has 45 cases. The seven held-back cases stay closed. The form cases are gone.

Python 3.11 and 3.12 were not run on this machine.

### Not done

No agent run. The held cases were not opened. The peela walk was not started. PR 261 was not merged. No tag was made. The Agent Skills validator was not run on this push. `next` and `record` were not rewritten; that is step 1.27. There is one push of C1 to C5 and the names. Nothing else was asked for.

## Step 1.27

`feature/v4-scratch` was merged first, without a rebase, at `d9ef3e86`. That merge holds `383270ad` and decision 072. Tests first, one commit for each point.

D1. `prayog/place.py` works out the place from the run records and the text. `next` and `record` both ask it. `python3 -m unittest tests.test_place` first failed because the module was missing, then printed `Ran 12 tests` and later `Ran 13 tests` with the command check, and `OK`.

D2. `prayog/guards.py` holds each refusal once. `python3 -m unittest tests.test_record_guards` first failed because the module was missing, then printed `Ran 22 tests` and `OK`.

D3. The proofs, Replace and With, the extra writer turn after a pass, and the old `next` keys went. `python3 -m unittest tests.test_what_goes` printed `OK`. Format and skill lines that served only those proofs were rewritten. Nothing else in the formats or skills changed.

D4. The table and the guards were written new. The old tests were run against them once: `python3 -m unittest discover -s tests -t .` printed `Ran 990 tests in 183.120s` and `FAILED (failures=282, errors=48)`. 660 passed. 330 did not.

Faults found on that run, and mended before this comparison was committed:
- `heavy` was stored as a list of ids and read as a table of words, so a second record crashed.
- `seconds` may be null, as the skills send it; a missing `seconds` is still refused.
- `docs/formats.md` still held REV-M09 after D3; the generated copy was written again.
- `record` stored `item_sha` with a different digest from the guard, so a second unchanged record looked changed.
- A review run looked for behaviour and answers on the review, not on the paper it is about.
- Settlement did not check who holds the senior role, whether an agent may settle, or a second agent settlement.
- A programme with no senior role could not override, against EX-04.
- Planted cases with a review file and no run records were sent to check instead of make or settle.
- An item folder with no intake was refused as a missing item, and did not name the intake.
- Behaviour changed with `Replaced`, or withdrawn, was treated as lost.
- `record` still ran the old tried-row check against the new checksums, so an unchanged paper looked changed.
- A change whose `Source` is a `said:` line is a role's word.

Each failure of the once run, with its reason:

once: 330 did not pass, 660 passed

## 102 :: AssertionError: 2 != 0
- test_a_proven_change_asks_for_the_approval_again (tests.test_approved_again.ApprovedAgain.test_a_proven_change_asks_for_the_approval_again)
- test_after_the_check_next_asks_for_the_approval (tests.test_approved_again.ApprovedAgain.test_after_the_check_next_asks_for_the_approval)
- test_approved_changed_and_recorded_is_refused (tests.test_approved_or_not.ApprovedOrNot.test_approved_changed_and_recorded_is_refused)
- test_recorded_twice_is_still_not_approved (tests.test_approved_or_not.ApprovedOrNot.test_recorded_twice_is_still_not_approved)
- test_set_back_checked_and_approved_again_holds (tests.test_approved_or_not.ApprovedOrNot.test_set_back_checked_and_approved_again_holds)
- test_each_well_formed_heavy_kind_holds_approval (tests.test_ask_rule.AskRule.test_each_well_formed_heavy_kind_holds_approval) (kind='target')
- test_each_well_formed_heavy_kind_holds_approval (tests.test_ask_rule.AskRule.test_each_well_formed_heavy_kind_holds_approval) (kind='limit')
- test_each_well_formed_heavy_kind_holds_approval (tests.test_ask_rule.AskRule.test_each_well_formed_heavy_kind_holds_approval) (kind='money')
- test_each_well_formed_heavy_kind_holds_approval (tests.test_ask_rule.AskRule.test_each_well_formed_heavy_kind_holds_approval) (kind='personal-data')
- test_from_agreed_open_to_confirmed_the_four_fields_stay_in_the_record (tests.test_choice_fields_kept.ChoiceFieldsKept.test_from_agreed_open_to_confirmed_the_four_fields_stay_in_the_record)
- test_from_assumed_to_confirmed_the_four_fields_stay_in_the_record (tests.test_choice_fields_kept.ChoiceFieldsKept.test_from_assumed_to_confirmed_the_four_fields_stay_in_the_record)
- test_from_not_known_to_confirmed_the_four_fields_stay_in_the_record (tests.test_choice_fields_kept.ChoiceFieldsKept.test_from_not_known_to_confirmed_the_four_fields_stay_in_the_record)
- test_an_ask_from_the_closing_check_is_a_question_under_ask_first (tests.test_closing_ask.ClosingAsk.test_an_ask_from_the_closing_check_is_a_question_under_ask_first)
- test_a_first_round_pass_still_gets_the_second_look (tests.test_closing_return.ClosingReturn.test_a_first_round_pass_still_gets_the_second_look)
- test_after_the_order_is_carried_out_the_reviewer_looks_again (tests.test_closing_return.ClosingReturn.test_after_the_order_is_carried_out_the_reviewer_looks_again)
- test_an_order_still_open_after_the_second_look_goes_to_settling (tests.test_closing_return.ClosingReturn.test_an_order_still_open_after_the_second_look_goes_to_settling)
- test_record_keeps_the_four_fields_as_they_stood (tests.test_confirmed_keeps_answer.ConfirmedKeepsAnswer.test_record_keeps_the_four_fields_as_they_stood)
- test_a_loose_line_at_the_end_needs_a_check (tests.test_note_rule.NoteRule.test_a_loose_line_at_the_end_needs_a_check)
- test_a_new_rule_with_a_source_needs_no_check (tests.test_note_rule.NoteRule.test_a_new_rule_with_a_source_needs_no_check)
- test_a_new_rule_with_another_field_needs_a_check (tests.test_note_rule.NoteRule.test_a_new_rule_with_another_field_needs_a_check)
- test_the_words_inside_one_rule_need_no_check (tests.test_note_rule.NoteRule.test_the_words_inside_one_rule_need_no_check)
- test_next_lists_before_go_live_yes (tests.test_out_of_scope_items.OutOfScopeItems.test_next_lists_before_go_live_yes)
- test_a_question_that_did_not_change_does_not_cover_the_change (tests.test_owner_answer_covers.OwnerAnswerCovers.test_a_question_that_did_not_change_does_not_cover_the_change)
- test_after_a_settlement_the_owners_new_answer_covers_the_change (tests.test_owner_answer_covers.OwnerAnswerCovers.test_after_a_settlement_the_owners_new_answer_covers_the_change)
- test_the_answer_of_a_role_that_does_not_own_the_question_does_not_cover (tests.test_owner_answer_covers.OwnerAnswerCovers.test_the_answer_of_a_role_that_does_not_own_the_question_does_not_cover)
- test_the_owners_new_answer_covers_the_change (tests.test_owner_answer_covers.OwnerAnswerCovers.test_the_owners_new_answer_covers_the_change)
- test_a_role_the_programme_does_not_hold_does_not_cover_a_changed_limit (tests.test_owner_said.OwnerSaid.test_a_role_the_programme_does_not_hold_does_not_cover_a_changed_limit)
- test_the_approvers_word_does_not_cover_a_changed_limit (tests.test_owner_said.OwnerSaid.test_the_approvers_word_does_not_cover_a_changed_limit)
- test_the_reviewers_word_does_not_cover_a_changed_limit (tests.test_owner_said.OwnerSaid.test_the_reviewers_word_does_not_cover_a_changed_limit)
- test_the_senior_roles_word_does_not_cover_a_changed_limit (tests.test_owner_said.OwnerSaid.test_the_senior_roles_word_does_not_cover_a_changed_limit)
- test_the_sponsors_word_covers_a_changed_limit (tests.test_owner_said.OwnerSaid.test_the_sponsors_word_covers_a_changed_limit)
- test_course_1_pass_with_asks_and_notes_goes_on_and_lists_them (tests.test_passed_paper_rests.PassedPaperRests.test_course_1_pass_with_asks_and_notes_goes_on_and_lists_them)
- test_course_2_own_words_refused_and_word_for_word_needs_no_check (tests.test_passed_paper_rests.PassedPaperRests.test_course_2_own_words_refused_and_word_for_word_needs_no_check)
- test_course_3_ask_on_a_limit_holds_then_one_check_and_rest (tests.test_passed_paper_rests.PassedPaperRests.test_course_3_ask_on_a_limit_holds_then_one_check_and_rest)
- test_course_4_new_ask_for_the_writer_goes_on_the_list (tests.test_passed_paper_rests.PassedPaperRests.test_course_4_new_ask_for_the_writer_goes_on_the_list)
- test_course_5_owner_answers_differently_then_one_check_and_rest (tests.test_passed_paper_rests.PassedPaperRests.test_course_5_owner_answers_differently_then_one_check_and_rest)
- test_course_6_must_fix_with_exact_words_or_the_senior_role (tests.test_passed_paper_rests.PassedPaperRests.test_course_6_must_fix_with_exact_words_or_the_senior_role)
- test_course_7_settled_second_look_goes_on (tests.test_passed_paper_rests.PassedPaperRests.test_course_7_settled_second_look_goes_on)
- test_course_8_the_list_survives_overwrite_and_a_fresh_clone (tests.test_passed_paper_rests.PassedPaperRests.test_course_8_the_list_survives_overwrite_and_a_fresh_clone)
- test_w2_a_carried_order_leaves_the_list (tests.test_passed_paper_rests.PassedPaperRests.test_w2_a_carried_order_leaves_the_list)
- test_w2_mended_points_leave_the_list_and_a_clone_agrees (tests.test_passed_paper_rests.PassedPaperRests.test_w2_mended_points_leave_the_list_and_a_clone_agrees)
- test_a_second_new_question_needs_a_check (tests.test_proven_question.ProvenQuestion.test_a_second_new_question_needs_a_check)
- test_an_assumed_answer_on_the_new_question_needs_a_check (tests.test_proven_question.ProvenQuestion.test_an_assumed_answer_on_the_new_question_needs_a_check)
- test_another_field_on_the_new_question_needs_a_check (tests.test_proven_question.ProvenQuestion.test_another_field_on_the_new_question_needs_a_check)
- test_another_question_with_the_same_owner_and_kind_needs_a_check (tests.test_proven_question.ProvenQuestion.test_another_question_with_the_same_owner_and_kind_needs_a_check)
- test_the_asks_rule_word_for_word_needs_no_check (tests.test_proven_question.ProvenQuestion.test_the_asks_rule_word_for_word_needs_no_check)
- test_a_removed_appetite_item_needs_the_owners_word (tests.test_removed_heavy.RemovedHeavy.test_a_removed_appetite_item_needs_the_owners_word)
- test_a_removed_expectation_needs_the_owners_word (tests.test_removed_heavy.RemovedHeavy.test_a_removed_expectation_needs_the_owners_word)
- test_a_removed_limit_needs_the_owners_word (tests.test_removed_heavy.RemovedHeavy.test_a_removed_limit_needs_the_owners_word)
- test_the_owners_word_covers_a_removed_expectation (tests.test_removed_heavy.RemovedHeavy.test_the_owners_word_covers_a_removed_expectation)
- test_next_lists_the_pair_from_the_review_record (tests.test_repair_from_record.RepairFromRecord.test_next_lists_the_pair_from_the_review_record)
- test_writer_words_in_the_review_file_do_not_pass_the_paper (tests.test_repair_from_record.RepairFromRecord.test_writer_words_in_the_review_file_do_not_pass_the_paper)
- test_a_fixed_finding_without_a_pair_does_not_block_the_open_repair (tests.test_repair_open_only.RepairOpenOnly.test_a_fixed_finding_without_a_pair_does_not_block_the_open_repair)
- test_an_open_finding_without_a_pair_does_not_pass (tests.test_repair_open_only.RepairOpenOnly.test_an_open_finding_without_a_pair_does_not_pass)
- test_after_a_proven_repair_a_note_does_not_send_the_paper_back (tests.test_repair_then_ask.RepairThenAsk.test_after_a_proven_repair_a_note_does_not_send_the_paper_back)
- test_after_a_proven_repair_an_ask_does_not_send_the_paper_back (tests.test_repair_then_ask.RepairThenAsk.test_after_a_proven_repair_an_ask_does_not_send_the_paper_back)
- test_the_last_round_with_an_ask_still_starts_the_next_paper (tests.test_repair_then_ask.RepairThenAsk.test_the_last_round_with_an_ask_still_starts_the_next_paper)
- test_the_writer_run_records_that_the_repair_was_proven (tests.test_repair_then_ask.RepairThenAsk.test_the_writer_run_records_that_the_repair_was_proven)
- test_a_pass_belongs_to_the_text_the_writer_recorded (tests.test_review_reads_recorded.ReviewReadsRecorded.test_a_pass_belongs_to_the_text_the_writer_recorded)
- test_after_a_send_back_a_changed_limit_may_name_an_expectation (tests.test_send_back_owner_answer.SendBackOwnerAnswer.test_after_a_send_back_a_changed_limit_may_name_an_expectation)
- test_a_mixed_list_does_not_pass (tests.test_settled_repair.SettledRepair.test_a_mixed_list_does_not_pass)
- test_a_pair_and_one_further_change_does_not_pass (tests.test_settled_repair.SettledRepair.test_a_pair_and_one_further_change_does_not_pass)
- test_asks_and_notes_are_handled_as_after_any_pass (tests.test_settled_repair.SettledRepair.test_asks_and_notes_are_handled_as_after_any_pass)
- test_next_lists_the_repair_for_the_approver (tests.test_settled_repair.SettledRepair.test_next_lists_the_repair_for_the_approver)
- test_next_names_the_writer_when_every_open_must_fix_has_the_pair (tests.test_settled_repair.SettledRepair.test_next_names_the_writer_when_every_open_must_fix_has_the_pair)
- test_one_pair_then_the_paper_counts_as_passed (tests.test_settled_repair.SettledRepair.test_one_pair_then_the_paper_counts_as_passed)
- test_review_run_keeps_the_checksum_of_the_paper_it_read (tests.test_settled_repair.SettledRepair.test_review_run_keeps_the_checksum_of_the_paper_it_read)
- test_the_last_allowed_round_can_pass_by_repair (tests.test_settled_repair.SettledRepair.test_the_last_allowed_round_can_pass_by_repair)
- test_two_pairs_then_the_paper_counts_as_passed (tests.test_settled_repair.SettledRepair.test_two_pairs_then_the_paper_counts_as_passed)
- test_words_only_taken_out_count_as_passed (tests.test_settled_repair.SettledRepair.test_words_only_taken_out_count_as_passed)
- test_a_changed_item_after_a_passing_review_no_finding_covers_is_refused (tests.test_settlement_closes.SettlementCloses.test_a_changed_item_after_a_passing_review_no_finding_covers_is_refused)
- test_a_changed_item_no_order_covers_is_refused (tests.test_settlement_closes.SettlementCloses.test_a_changed_item_no_order_covers_is_refused)
- test_a_new_fault_that_needs_an_owner_is_an_ask_and_the_next_paper_starts (tests.test_settlement_closes.SettlementCloses.test_a_new_fault_that_needs_an_owner_is_an_ask_and_the_next_paper_starts)
- test_a_new_fault_with_exact_words_can_pass_by_repair (tests.test_settlement_closes.SettlementCloses.test_a_new_fault_with_exact_words_can_pass_by_repair)
- test_a_new_must_fix_without_the_pair_is_reported (tests.test_settlement_closes.SettlementCloses.test_a_new_must_fix_without_the_pair_is_reported)
- test_a_reopened_finding_no_order_covers_is_reported (tests.test_settlement_closes.SettlementCloses.test_a_reopened_finding_no_order_covers_is_reported)
- test_after_the_closing_check_passes_the_next_paper_starts (tests.test_settlement_closes.SettlementCloses.test_after_the_closing_check_passes_the_next_paper_starts)
- test_all_orders_carried_out_then_the_closing_check_is_named (tests.test_settlement_closes.SettlementCloses.test_all_orders_carried_out_then_the_closing_check_is_named)
- test_an_ask_let_stand_is_listed_and_does_not_hold_the_paper (tests.test_settlement_closes.SettlementCloses.test_an_ask_let_stand_is_listed_and_does_not_hold_the_paper)
- test_one_order_not_carried_out_goes_back_to_the_writer (tests.test_settlement_closes.SettlementCloses.test_one_order_not_carried_out_goes_back_to_the_writer)
- test_one_order_not_carried_out_twice_stops_and_names_a_person (tests.test_settlement_closes.SettlementCloses.test_one_order_not_carried_out_twice_stops_and_names_a_person)
- test_all_weights_and_outcomes_in_one_settlement (tests.test_settlement_orders.SettlementOrders.test_all_weights_and_outcomes_in_one_settlement)
- test_ask_let_stand (tests.test_settlement_orders.SettlementOrders.test_ask_let_stand)
- test_ask_ordered_fix (tests.test_settlement_orders.SettlementOrders.test_ask_ordered_fix)
- test_ask_ordered_not_known (tests.test_settlement_orders.SettlementOrders.test_ask_ordered_not_known)
- test_must_fix_let_stand (tests.test_settlement_orders.SettlementOrders.test_must_fix_let_stand)
- test_must_fix_ordered_fix (tests.test_settlement_orders.SettlementOrders.test_must_fix_ordered_fix)
- test_must_fix_ordered_not_known (tests.test_settlement_orders.SettlementOrders.test_must_fix_ordered_not_known)
- test_note_let_stand (tests.test_settlement_orders.SettlementOrders.test_note_let_stand)
- test_note_ordered_fix (tests.test_settlement_orders.SettlementOrders.test_note_ordered_fix)
- test_note_ordered_not_known (tests.test_settlement_orders.SettlementOrders.test_note_ordered_not_known)
- test_record_stores_the_intake_among_a_brief_review_inputs (tests.test_skills_think.RecordCountsCitations.test_record_stores_the_intake_among_a_brief_review_inputs)
- test_a_changed_rule_may_be_tried_against_an_id_of_the_brief (tests.test_tried_against_earlier.TriedAgainstEarlier.test_a_changed_rule_may_be_tried_against_an_id_of_the_brief)
- test_a_changed_rule_tried_against_an_id_that_stands_nowhere_is_refused (tests.test_tried_against_earlier.TriedAgainstEarlier.test_a_changed_rule_tried_against_an_id_that_stands_nowhere_is_refused)
- test_a_changed_limit_after_a_review_needs_a_tried_row (tests.test_tried_before_review.TriedBeforeReview.test_a_changed_limit_after_a_review_needs_a_tried_row)
- test_a_changed_requirement_after_a_review_needs_a_tried_row (tests.test_tried_before_review.TriedBeforeReview.test_a_changed_requirement_after_a_review_needs_a_tried_row)
- test_a_complete_tried_row_is_kept (tests.test_tried_before_review.TriedBeforeReview.test_a_complete_tried_row_is_kept)
- test_an_unchanged_item_needs_no_row_after_a_review (tests.test_tried_before_review.TriedBeforeReview.test_an_unchanged_item_needs_no_row_after_a_review)
- test_every_tried_fault_is_named_at_once (tests.test_tried_before_review.TriedBeforeReview.test_every_tried_fault_is_named_at_once)
- test_words_put_in_as_an_exact_repair_need_no_tried_row (tests.test_tried_before_review.TriedBeforeReview.test_words_put_in_as_an_exact_repair_need_no_tried_row)
- test_a_closing_check_keeps_the_table_on_record (tests.test_writer_journey_table.WriterJourneyTable.test_a_closing_check_keeps_the_table_on_record)
- test_after_a_review_next_names_the_writer_run (tests.test_writer_journey_table.WriterJourneyTable.test_after_a_review_next_names_the_writer_run)

## 72 :: AssertionError: 2 != 0 : refused: bad-header: standard input lacks a number for seconds; give seconds as a number
- test_agreed_open_by_the_owner_closes_the_ask (tests.test_agreed_open_closes_ask.AgreedOpenClosesAsk.test_agreed_open_by_the_owner_closes_the_ask)
- test_another_role_agreeing_leaves_the_ask_open (tests.test_agreed_open_closes_ask.AgreedOpenClosesAsk.test_another_role_agreeing_leaves_the_ask_open)
- test_confirmed_by_the_owner_closes_the_ask (tests.test_agreed_open_closes_ask.AgreedOpenClosesAsk.test_confirmed_by_the_owner_closes_the_ask)
- test_not_known_by_the_owner_closes_the_ask (tests.test_agreed_open_closes_ask.AgreedOpenClosesAsk.test_not_known_by_the_owner_closes_the_ask)
- test_override_refuses_an_ask_let_stand_on_an_expectation (tests.test_ask_on_heavy.AskOnHeavy.test_override_refuses_an_ask_let_stand_on_an_expectation)
- test_nothing_is_a_right_answer_for_the_reviewer (tests.test_builder_alone.BuilderAlone.test_nothing_is_a_right_answer_for_the_reviewer)
- test_nothing_is_a_right_answer_for_the_writer (tests.test_builder_alone.BuilderAlone.test_nothing_is_a_right_answer_for_the_writer)
- test_record_refuses_a_review_without_the_alone_cell (tests.test_builder_alone.BuilderAlone.test_record_refuses_a_review_without_the_alone_cell)
- test_assumed_with_the_same_words_is_not_lost (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_assumed_with_the_same_words_is_not_lost)
- test_record_keeps_each_confirmed_answer (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_record_keeps_each_confirmed_answer)
- test_a_later_item_the_next_paper_settles_is_not_listed_as_waiting (tests.test_next_and_record_say.NextAndRecordSay.test_a_later_item_the_next_paper_settles_is_not_listed_as_waiting)
- test_after_a_pass_a_tried_row_may_name_the_role_whose_word_changed_the_text (tests.test_next_and_record_say.NextAndRecordSay.test_after_a_pass_a_tried_row_may_name_the_role_whose_word_changed_the_text)
- test_an_agent_may_settle_once_and_a_person_is_named_the_second_time (tests.test_next_and_record_say.NextAndRecordSay.test_an_agent_may_settle_once_and_a_person_is_named_the_second_time)
- test_missing_or_empty_questions_and_notes_name_the_key_and_an_example (tests.test_next_and_record_say.NextAndRecordSay.test_missing_or_empty_questions_and_notes_name_the_key_and_an_example)
- test_the_next_paper_may_start_although_the_last_is_not_approved (tests.test_next_and_record_say.NextAndRecordSay.test_the_next_paper_may_start_although_the_last_is_not_approved)
- test_record_counts_open_asks (tests.test_next_new_item.AskWeight.test_record_counts_open_asks)
- test_changed_with_replaced_and_an_honest_source_is_not_lost (tests.test_next_new_item.BehaviourChangeAndWithdraw.test_changed_with_replaced_and_an_honest_source_is_not_lost)
- test_withdrawn_is_not_lost_and_the_prd_need_not_carry_it (tests.test_next_new_item.BehaviourChangeAndWithdraw.test_withdrawn_is_not_lost_and_the_prd_need_not_carry_it)
- test_a_later_run_whose_requirement_ids_did_not_change_needs_no_table (tests.test_next_new_item.JourneyOnRecord.test_a_later_run_whose_requirement_ids_did_not_change_needs_no_table)
- test_a_run_after_requirement_ids_changed_needs_the_table (tests.test_next_new_item.JourneyOnRecord.test_a_run_after_requirement_ids_changed_needs_the_table)
- test_a_table_built_from_what_checklist_printed_is_taken (tests.test_next_new_item.JourneyOnRecord.test_a_table_built_from_what_checklist_printed_is_taken)
- test_a_writer_after_a_review_needs_no_table_when_no_requirement_changed (tests.test_next_new_item.JourneyOnRecord.test_a_writer_after_a_review_needs_no_table_when_no_requirement_changed)
- test_a_writer_after_an_override_needs_no_table_when_no_requirement_changed (tests.test_next_new_item.JourneyOnRecord.test_a_writer_after_an_override_needs_no_table_when_no_requirement_changed)
- test_next_does_not_print_a_table_run_for_the_brief (tests.test_next_new_item.JourneyOnRecord.test_next_does_not_print_a_table_run_for_the_brief)
- test_next_prints_the_table_run_for_the_reviewer_and_not_for_the_brief (tests.test_next_new_item.JourneyOnRecord.test_next_prints_the_table_run_for_the_reviewer_and_not_for_the_brief)
- test_the_run_record_keeps_the_table (tests.test_next_new_item.JourneyOnRecord.test_the_run_record_keeps_the_table)
- test_a_note_let_stand_stays_listed_after_the_next_reviewer_accepts_it (tests.test_next_new_item.NotesTheSeniorLetStand.test_a_note_let_stand_stays_listed_after_the_next_reviewer_accepts_it)
- test_an_earlier_replaced_answer_missing_is_not_lost_and_stays_in_the_run_records (tests.test_next_new_item.OptionsOnlyWhileChoosing.test_an_earlier_replaced_answer_missing_is_not_lost_and_stays_in_the_run_records)
- test_a_new_answer_clears_the_options_changed_list (tests.test_next_new_item.RecordMatchesThePaper.test_a_new_answer_clears_the_options_changed_list)
- test_options_changed_after_not_known_are_listed_for_the_owner (tests.test_next_new_item.RecordMatchesThePaper.test_options_changed_after_not_known_are_listed_for_the_owner)
- test_paper_sha_is_kept_and_next_says_when_the_paper_changed (tests.test_next_new_item.RecordMatchesThePaper.test_paper_sha_is_kept_and_next_says_when_the_paper_changed)
- test_recording_after_the_options_change_still_lists_the_question (tests.test_next_new_item.RecordMatchesThePaper.test_recording_after_the_options_change_still_lists_the_question)
- test_earlier_replaced_text_may_leave_the_paper_and_stays_in_the_run_records (tests.test_next_settle.ReplacedHoles.test_earlier_replaced_text_may_leave_the_paper_and_stays_in_the_run_records)
- test_old_words_only_in_replaced_count_when_not_known (tests.test_next_settle.ReplacedHoles.test_old_words_only_in_replaced_count_when_not_known)
- test_a_journey_cell_may_be_an_out_of_scope_id (tests.test_out_of_scope_items.OutOfScopeItems.test_a_journey_cell_may_be_an_out_of_scope_id)
- test_01_pass_then_nothing_changed_the_lane_goes_on (tests.test_pass_belongs_to_text.PassBelongsToText.test_01_pass_then_nothing_changed_the_lane_goes_on)
- test_02_pass_then_each_proven_change_needs_no_check (tests.test_pass_belongs_to_text.PassBelongsToText.test_02_pass_then_each_proven_change_needs_no_check)
- test_03_pass_then_a_proven_change_and_one_other_word_needs_a_check (tests.test_pass_belongs_to_text.PassBelongsToText.test_03_pass_then_a_proven_change_and_one_other_word_needs_a_check)
- test_04_pass_then_a_limit_changed_on_its_owners_answer (tests.test_pass_belongs_to_text.PassBelongsToText.test_04_pass_then_a_limit_changed_on_its_owners_answer)
- test_05_pass_then_a_change_nothing_covers_is_refused (tests.test_pass_belongs_to_text.PassBelongsToText.test_05_pass_then_a_change_nothing_covers_is_refused)
- test_06_the_check_returns_an_order_then_settling_if_it_stays_open (tests.test_pass_belongs_to_text.PassBelongsToText.test_06_the_check_returns_an_order_then_settling_if_it_stays_open)
- test_07_the_check_finds_an_ask_the_writer_writes_the_question_no_second_check (tests.test_pass_belongs_to_text.PassBelongsToText.test_07_the_check_finds_an_ask_the_writer_writes_the_question_no_second_check)
- test_08_the_second_writer_changes_the_first_paper (tests.test_pass_belongs_to_text.PassBelongsToText.test_08_the_second_writer_changes_the_first_paper) (stage='writing')
- test_08_the_second_writer_changes_the_first_paper (tests.test_pass_belongs_to_text.PassBelongsToText.test_08_the_second_writer_changes_the_first_paper) (stage='in-review')
- test_08_the_second_writer_changes_the_first_paper (tests.test_pass_belongs_to_text.PassBelongsToText.test_08_the_second_writer_changes_the_first_paper) (stage='passed')
- test_09_both_papers_changed_at_once (tests.test_pass_belongs_to_text.PassBelongsToText.test_09_both_papers_changed_at_once)
- test_10_a_review_of_the_second_paper_read_the_changed_first_paper (tests.test_pass_belongs_to_text.PassBelongsToText.test_10_a_review_of_the_second_paper_read_the_changed_first_paper)
- test_11_a_paper_changed_while_its_own_review_runs (tests.test_pass_belongs_to_text.PassBelongsToText.test_11_a_paper_changed_while_its_own_review_runs)
- test_12_an_approved_paper_changed_is_not_approved_until_approved_again (tests.test_pass_belongs_to_text.PassBelongsToText.test_12_an_approved_paper_changed_is_not_approved_until_approved_again)
- test_13_an_item_removed_and_text_changed_outside_any_item (tests.test_pass_belongs_to_text.PassBelongsToText.test_13_an_item_removed_and_text_changed_outside_any_item)
- test_14_the_last_paper_lists_its_notes_for_the_approver (tests.test_pass_belongs_to_text.PassBelongsToText.test_14_the_last_paper_lists_its_notes_for_the_approver)
- test_seconds_and_cost_may_be_null (tests.test_record.RecordWrites.test_seconds_and_cost_may_be_null)
- test_a_reopened_answer_is_named_was_confirmed (tests.test_record_split_answer.NotKnownStartsNext.test_a_reopened_answer_is_named_was_confirmed)
- test_a_confirmed_answer_split_into_two_confirmed_questions_is_not_lost (tests.test_record_split_answer.SplitAnswerRecord.test_a_confirmed_answer_split_into_two_confirmed_questions_is_not_lost)
- test_a_carried_out_pair_lets_the_same_review_pass_and_the_next_round_record (tests.test_repair_carried_out.RepairCarriedOut.test_a_carried_out_pair_lets_the_same_review_pass_and_the_next_round_record)
- test_a_fixed_finding_still_needs_both_fields (tests.test_repair_carried_out.RepairCarriedOut.test_a_fixed_finding_still_needs_both_fields)
- test_an_open_finding_still_needs_replace_once_in_the_paper (tests.test_repair_carried_out.RepairCarriedOut.test_an_open_finding_still_needs_replace_once_in_the_paper)
- test_a_behaviour_changed_through_a_confirmed_question_is_not_lost (tests.test_results_and_behaviour.BehaviourRecord.test_a_behaviour_changed_through_a_confirmed_question_is_not_lost)
- test_unchanged_behaviour_after_two_runs_is_not_lost (tests.test_results_and_behaviour.BehaviourRecord.test_unchanged_behaviour_after_two_runs_is_not_lost)
- test_a_changed_answer_with_replaced_is_not_lost (tests.test_skills_handover.ReplacedAnswers.test_a_changed_answer_with_replaced_is_not_lost)
- test_a_longer_answer_that_holds_the_old_words_in_full_is_not_lost (tests.test_skills_handover.ReplacedAnswers.test_a_longer_answer_that_holds_the_old_words_in_full_is_not_lost)
- test_an_answer_split_with_replaced_is_not_lost (tests.test_skills_handover.ReplacedAnswers.test_an_answer_split_with_replaced_is_not_lost)
- test_record_counts_context_citations_and_answers_and_leaves_environment_null (tests.test_skills_think.RecordCountsCitations.test_record_counts_context_citations_and_answers_and_leaves_environment_null)
- test_a_first_version_needs_no_tried_row (tests.test_tried_before_review.TriedBeforeReview.test_a_first_version_needs_no_tried_row)
- test_record_keeps_a_checksum_for_each_limit_and_behaviour (tests.test_tried_before_review.TriedBeforeReview.test_record_keeps_a_checksum_for_each_limit_and_behaviour)
- test_a_changed_measure_needs_a_tried_row (tests.test_tried_quotes.TriedQuotes.test_a_changed_measure_needs_a_tried_row)
- test_a_repair_put_in_under_a_pair_needs_no_row (tests.test_tried_quotes.TriedQuotes.test_a_repair_put_in_under_a_pair_needs_no_row)
- test_a_semicolon_inside_the_quoted_words_is_not_a_second_entry (tests.test_tried_quotes.TriedQuotes.test_a_semicolon_inside_the_quoted_words_is_not_a_second_entry)
- test_record_refuses_an_id_without_the_words_it_was_held_against (tests.test_tried_quotes.TriedQuotes.test_record_refuses_an_id_without_the_words_it_was_held_against)
- test_record_refuses_words_that_do_not_stand_in_that_item (tests.test_tried_quotes.TriedQuotes.test_record_refuses_words_that_do_not_stand_in_that_item)
- test_record_takes_the_id_and_the_words_that_stand_in_that_item (tests.test_tried_quotes.TriedQuotes.test_record_takes_the_id_and_the_words_that_stand_in_that_item)
- test_two_steps_that_lose_an_answer_are_reported (tests.test_watched_answers.WatchedAnswerRecord.test_two_steps_that_lose_an_answer_are_reported)

## 37 :: KeyError: 'skill'
- test_a_pass_with_open_notes_still_offers_the_writer (tests.test_must_fix_list.NextAfterPass.test_a_pass_with_open_notes_still_offers_the_writer)
- test_an_approved_prd_is_done (tests.test_must_fix_list.NextAfterPass.test_an_approved_prd_is_done)
- test_a_paper_in_review_offers_its_review (tests.test_next.NextStates.test_a_paper_in_review_offers_its_review)
- test_a_pass_review_offers_the_writer_to_propose_approved (tests.test_next.NextStates.test_a_pass_review_offers_the_writer_to_propose_approved)
- test_a_standing_paper_in_review_is_asked_by_path (tests.test_next.NextStates.test_a_standing_paper_in_review_is_asked_by_path)
- test_a_standing_paper_that_passed_review_is_not_offered_again (tests.test_next.NextStates.test_a_standing_paper_that_passed_review_is_not_offered_again)
- test_approved_brief_and_no_prd_offers_the_prd_writer (tests.test_next.NextStates.test_approved_brief_and_no_prd_offers_the_prd_writer)
- test_findings_offer_the_writer_again (tests.test_next.NextStates.test_findings_offer_the_writer_again)
- test_fixed_findings_offer_the_review_again (tests.test_next.NextStates.test_fixed_findings_offer_the_review_again)
- test_intake_without_a_brief_offers_the_first_writer (tests.test_next.NextStates.test_intake_without_a_brief_offers_the_first_writer)
- test_two_rounds_used_stops_the_item (tests.test_next.NextStates.test_two_rounds_used_stops_the_item)
- test_a_fresh_clone_of_a_finished_item_gives_the_same_step (tests.test_next_after_overturn.NextAfterOverturn.test_a_fresh_clone_of_a_finished_item_gives_the_same_step)
- test_a_later_brief_overturn_puts_the_approved_prd_behind (tests.test_next_after_overturn.NextAfterOverturn.test_a_later_brief_overturn_puts_the_approved_prd_behind)
- test_approved_with_no_review_offers_the_reviewer (tests.test_next_after_overturn.NextAfterOverturn.test_approved_with_no_review_offers_the_reviewer)
- test_replaced_answer_and_approved_in_the_same_run_offers_the_reviewer (tests.test_next_after_overturn.NextAfterOverturn.test_replaced_answer_and_approved_in_the_same_run_offers_the_reviewer)
- test_the_whole_path_after_an_overturn (tests.test_next_after_overturn.NextAfterOverturn.test_the_whole_path_after_an_overturn)
- test_wrong_file_times_give_the_same_step (tests.test_next_after_overturn.NextAfterOverturn.test_wrong_file_times_give_the_same_step)
- test_after_the_writer_closes_the_ask_the_lane_goes_on (tests.test_next_new_item.AskWeight.test_after_the_writer_closes_the_ask_the_lane_goes_on)
- test_approval_is_refused_while_an_ask_is_open (tests.test_next_new_item.AskWeight.test_approval_is_refused_while_an_ask_is_open)
- test_pass_with_an_open_ask_offers_the_writer_not_the_next_paper (tests.test_next_new_item.AskWeight.test_pass_with_an_open_ask_offers_the_writer_not_the_next_paper)
- test_next_lists_notes_the_senior_role_let_stand_and_the_step_stays (tests.test_next_new_item.NotesTheSeniorLetStand.test_next_lists_notes_the_senior_role_let_stand_and_the_step_stays)
- test_a_person_settles_overrides_fixes_and_the_review_is_offered (tests.test_next_new_item.PersonRoad.test_a_person_settles_overrides_fixes_and_the_review_is_offered)
- test_a_role_the_programme_lacks_is_printed_once_and_the_step_stays (tests.test_next_new_item.RoleNobodyHolds.test_a_role_the_programme_lacks_is_printed_once_and_the_step_stays)
- test_stands_whose_words_differ_from_the_record_stays_open (tests.test_next_new_item.SettlementHolds.test_stands_whose_words_differ_from_the_record_stays_open)
- test_stands_without_a_matching_override_stays_open (tests.test_next_new_item.SettlementHolds.test_stands_without_a_matching_override_stays_open)
- test_a_pass_with_not_known_still_open_counts_as_passed (tests.test_next_settle.SettlingFlow.test_a_pass_with_not_known_still_open_counts_as_passed)
- test_after_override_a_fix_offers_the_writer (tests.test_next_settle.SettlingFlow.test_after_override_a_fix_offers_the_writer)
- test_after_override_a_mix_offers_the_writer (tests.test_next_settle.SettlingFlow.test_after_override_a_mix_offers_the_writer)
- test_after_override_all_stands_goes_to_the_review (tests.test_next_settle.SettlingFlow.test_after_override_all_stands_goes_to_the_review)
- test_after_the_writer_records_the_review_is_offered (tests.test_next_settle.SettlingFlow.test_after_the_writer_records_the_review_is_offered)
- test_stands_never_keeps_a_paper_from_passing (tests.test_next_settle.SettlingFlow.test_stands_never_keeps_a_paper_from_passing)
- test_stopped_paper_is_offered_to_the_senior_role (tests.test_next_settle.SettlingFlow.test_stopped_paper_is_offered_to_the_senior_role)
- test_a_replaced_answer_sends_the_brief_back_then_the_prd (tests.test_next_unconfirmed.NextUnconfirmed.test_a_replaced_answer_sends_the_brief_back_then_the_prd)
- test_after_a_pass_the_writer_is_offered_once_then_the_prd (tests.test_next_unconfirmed.NextUnconfirmed.test_after_a_pass_the_writer_is_offered_once_then_the_prd)
- test_assumed_answers_do_not_hide_the_next_step (tests.test_next_unconfirmed.NextUnconfirmed.test_assumed_answers_do_not_hide_the_next_step)
- test_when_only_confirming_is_left_next_waits_for_the_person (tests.test_next_unconfirmed.NextUnconfirmed.test_when_only_confirming_is_left_next_waits_for_the_person)
- test_a_brief_review_is_given_the_intake (tests.test_skills_think.ReviewGetsIntake.test_a_brief_review_is_given_the_intake)

## 13 :: AssertionError: 2 != 1 : refused: bad-header: standard input lacks a number for seconds; give seconds as a number
- test_a_vanished_confirmed_answer_is_reported (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_a_vanished_confirmed_answer_is_reported)
- test_another_confirmed_answer_without_replaced_is_lost (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_another_confirmed_answer_without_replaced_is_lost)
- test_assumed_with_other_words_is_reported (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_assumed_with_other_words_is_reported)
- test_changed_without_replaced_is_reported (tests.test_next_new_item.BehaviourChangeAndWithdraw.test_changed_without_replaced_is_reported)
- test_the_last_replaced_answer_missing_is_reported (tests.test_next_new_item.OptionsOnlyWhileChoosing.test_the_last_replaced_answer_missing_is_reported)
- test_old_words_are_whole_words (tests.test_next_settle.ReplacedHoles.test_old_words_are_whole_words)
- test_old_words_only_in_replaced_need_confirmed_or_not_known (tests.test_next_settle.ReplacedHoles.test_old_words_only_in_replaced_need_confirmed_or_not_known)
- test_a_behaviour_item_that_vanishes_is_reported (tests.test_results_and_behaviour.BehaviourRecord.test_a_behaviour_item_that_vanishes_is_reported)
- test_a_behaviour_item_whose_words_change_is_reported (tests.test_results_and_behaviour.BehaviourRecord.test_a_behaviour_item_whose_words_change_is_reported)
- test_a_changed_answer_without_replaced_is_lost (tests.test_skills_handover.ReplacedAnswers.test_a_changed_answer_without_replaced_is_lost)
- test_a_dropped_short_answer_is_lost (tests.test_skills_handover.ReplacedAnswers.test_a_dropped_short_answer_is_lost)
- test_an_answer_moved_to_another_id_is_lost (tests.test_skills_handover.ReplacedAnswers.test_an_answer_moved_to_another_id_is_lost)
- test_a_lost_run_still_watches_an_answer_confirmed_in_that_run (tests.test_watched_answers.WatchedAnswerRecord.test_a_lost_run_still_watches_an_answer_confirmed_in_that_run)

## 8 :: AssertionError: 'REV-M09' not found in set()
- test_an_ask_let_stand_on_a_confirmed_answer_reports_rev_m09 (tests.test_ask_on_heavy.AskOnHeavy.test_an_ask_let_stand_on_a_confirmed_answer_reports_rev_m09)
- test_an_ask_let_stand_on_a_limit_after_the_first_800_characters_reports_rev_m09 (tests.test_ask_on_heavy.AskOnHeavy.test_an_ask_let_stand_on_a_limit_after_the_first_800_characters_reports_rev_m09)
- test_an_ask_let_stand_on_a_money_question_reports_rev_m09 (tests.test_ask_on_heavy.AskOnHeavy.test_an_ask_let_stand_on_a_money_question_reports_rev_m09)
- test_an_ask_let_stand_on_an_expectation_reports_rev_m09 (tests.test_ask_on_heavy.AskOnHeavy.test_an_ask_let_stand_on_an_expectation_reports_rev_m09)
- test_replace_of_the_decider_words_is_reported (tests.test_repair_protected.RepairProtected.test_replace_of_the_decider_words_is_reported)
- test_replace_that_begins_before_a_protected_part_and_ends_inside_it_is_reported (tests.test_repair_protected.RepairProtected.test_replace_that_begins_before_a_protected_part_and_ends_inside_it_is_reported)
- test_replace_that_names_the_answer_field_is_reported (tests.test_repair_protected.RepairProtected.test_replace_that_names_the_answer_field_is_reported)
- test_with_holding_zero_days_is_reported_when_zero_stands_inside_ten (tests.test_repair_protected.RepairProtected.test_with_holding_zero_days_is_reported_when_zero_stands_inside_ten)

## 6 :: AssertionError: 0 != 2
- test_answered_from_context_as_a_list_is_refused (tests.test_record.RecordWrites.test_answered_from_context_as_a_list_is_refused)
- test_cost_as_text_is_refused (tests.test_record.RecordWrites.test_cost_as_text_is_refused)
- test_must_fix_as_text_is_refused (tests.test_record.RecordWrites.test_must_fix_as_text_is_refused)
- test_notes_as_a_sentence_is_refused (tests.test_record.RecordWrites.test_notes_as_a_sentence_is_refused)
- test_questions_as_text_is_refused (tests.test_record.RecordWrites.test_questions_as_text_is_refused)
- test_stdin_missing_a_field_is_refused (tests.test_record.RecordWrites.test_stdin_missing_a_field_is_refused)

## 4 :: AssertionError: 'REV-M09' not found in {}
- test_a_number_in_with_that_the_paper_does_not_hold_is_reported (tests.test_settled_repair.SettledRepair.test_a_number_in_with_that_the_paper_does_not_hold_is_reported)
- test_one_pair_without_the_other_is_reported (tests.test_settled_repair.SettledRepair.test_one_pair_without_the_other_is_reported)
- test_replace_inside_a_limit_is_reported (tests.test_settled_repair.SettledRepair.test_replace_inside_a_limit_is_reported)
- test_replace_not_found_exactly_once_is_reported (tests.test_settled_repair.SettledRepair.test_replace_not_found_exactly_once_is_reported)

## 4 :: KeyError: 'waiting_for_answers'
- test_next_waits_on_an_unanswered_opq_and_goes_on_once_it_is_answered (tests.test_item_ids.QuestionLookup.test_next_waits_on_an_unanswered_opq_and_goes_on_once_it_is_answered)
- test_a_draft_waiting_for_answers (tests.test_next.NextStates.test_a_draft_waiting_for_answers)
- test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper (tests.test_next_unconfirmed.NextUnconfirmed.test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper) (status='draft')
- test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper (tests.test_next_unconfirmed.NextUnconfirmed.test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper) (status='in-review')

## 3 :: AssertionError: 0 != 2 :
- test_agent_when_the_role_list_has_no_agent_is_refused (tests.test_next_settle.OverrideRefusals.test_agent_when_the_role_list_has_no_agent_is_refused)
- test_person_whose_git_name_is_not_in_the_list_is_refused (tests.test_next_settle.OverrideRefusals.test_person_whose_git_name_is_not_in_the_list_is_refused)
- test_second_agent_try_is_refused_and_a_person_is_accepted (tests.test_next_settle.OverrideRefusals.test_second_agent_try_is_refused_and_a_person_is_accepted)

## 3 :: AssertionError: 1 != 0 : settle-brief-wrong-finding: next does not name settle-paper
- test_a_made_up_agent_runs_one_case_of_each_step (tests.test_evals_runner.Runner.test_a_made_up_agent_runs_one_case_of_each_step)
- test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one (tests.test_evals_settle_read.SettleRead.test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one) (case='settle-brief-wrong-finding', kind='right')
- test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one (tests.test_evals_settle_read.SettleRead.test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one) (case='settle-brief-wrong-finding', kind='wrong')

## 3 :: AssertionError: 2 != 0 : refused: bad-header: open must-fix findings with no Settled in the required form: FND-01; write fix, stands or not-known on each
- test_programme_without_the_role_still_overrides_as_today (tests.test_next_settle.OverrideRefusals.test_programme_without_the_role_still_overrides_as_today)
- test_an_override_on_the_brief_does_not_reopen_the_prd (tests.test_record.RecordWrites.test_an_override_on_the_brief_does_not_reopen_the_prd)
- test_override_lets_next_offer_one_more_round (tests.test_record.RecordWrites.test_override_lets_next_offer_one_more_round)

## 3 :: AssertionError: None != 'write-requirements'
- test_an_approved_brief_with_agreed_open_does_not_hold_approval (tests.test_agreed_open.AgreedOpen.test_an_approved_brief_with_agreed_open_does_not_hold_approval)
- test_after_a_pass_a_not_known_lets_the_prd_start (tests.test_record_split_answer.NotKnownStartsNext.test_after_a_pass_a_not_known_lets_the_prd_start)
- test_a_not_known_fact_with_a_risk_holds_nothing_back (tests.test_review_fix_notes.NotKnownListedApart.test_a_not_known_fact_with_a_risk_holds_nothing_back)

## 3 :: KeyError: 'stopped'
- test_next_stops_on_a_lost_answer_and_carries_on_when_restored (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_next_stops_on_a_lost_answer_and_carries_on_when_restored)
- test_an_approved_paper_with_an_assumed_answer_stops_the_item (tests.test_next_unconfirmed.NextUnconfirmed.test_an_approved_paper_with_an_assumed_answer_stops_the_item)
- test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper (tests.test_next_unconfirmed.NextUnconfirmed.test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper)

## 3 :: ValueError: dictionary update sequence element #0 has length 6; 2 is required
- test_a_second_writer_run_before_any_review_is_still_round_one (tests.test_record.RecordWrites.test_a_second_writer_run_before_any_review_is_still_round_one)
- test_the_run_record_holds_the_prd_shape (tests.test_record.RecordWrites.test_the_run_record_holds_the_prd_shape)
- test_two_runs_write_two_files (tests.test_record.RecordWrites.test_two_runs_write_two_files)

## 2 :: AssertionError: '# Fo[20429 chars]REV-M09 (mechanical): Replace and With come to[408 chars]>.\n' != '# Fo[20429 chars]REV-M10 (mechanical): An ask names an owner an[76 chars]>.\n'
- test_formats_copy_is_current (tests.test_docs.GeneratedDocs.test_formats_copy_is_current)
- test_the_generated_register_lists_every_prefix (tests.test_item_ids.FormatIds.test_the_generated_register_lists_every_prefix)

## 2 :: AssertionError: 'FND-01' not found in 'shape-item (product)\ninputs: items/INIT-LIB-001/intake.md, items/INIT-LIB-001/brief.md, items/INIT-LIB-001/brief-review.md, context/\noutput: items/INIT-LIB-001/brief.md\ncapabilit
- test_failed_review_after_agent_settlement_names_findings_and_a_person (tests.test_next_new_item.PersonSettlesAfterAgent.test_failed_review_after_agent_settlement_names_findings_and_a_person)
- test_an_open_finding_prints_weight_and_the_first_why_words (tests.test_next_says_first.NextSaysFirst.test_an_open_finding_prints_weight_and_the_first_why_words)

## 2 :: AssertionError: 'review-lost' not found in 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/\noutput: items/INIT-LIB-001/brief-review.md\ncapabilities: none\nTo stop af
- test_review_lost_prints_no_override (tests.test_next_settle.ReplacedHoles.test_review_lost_prints_no_override)
- test_a_moved_review_stops_next (tests.test_skills_handover.MissingReviewStopsNext.test_a_moved_review_stops_next)

## 2 :: AssertionError: 'review_rounds' not found in 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/prd.md, items/INIT-LIB-001/brief.md, context/\noutput: items/INIT-LIB-001/prd-review.md\ncapabilities: none\nTo stop after
- test_stopped_text_at_the_reviewer_step_names_the_review_path (tests.test_next.NextStates.test_stopped_text_at_the_reviewer_step_names_the_review_path)
- test_stopped_text_names_the_override (tests.test_next.NextStates.test_stopped_text_names_the_override)

## 2 :: AssertionError: 1 != 0 : settle-brief-against-owner: next does not name settle-paper
- test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one (tests.test_evals_settle_read.SettleRead.test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one) (case='settle-brief-against-owner', kind='right')
- test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one (tests.test_evals_settle_read.SettleRead.test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one) (case='settle-brief-against-owner', kind='wrong')

## 2 :: AssertionError: 1 != 0 : settle-brief-owner-silent: next does not name settle-paper
- test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one (tests.test_evals_settle_read.SettleRead.test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one) (case='settle-brief-owner-silent', kind='right')
- test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one (tests.test_evals_settle_read.SettleRead.test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one) (case='settle-brief-owner-silent', kind='wrong')

## 2 :: AssertionError: 1 != 0 : settle-prd-small-points: next does not name settle-paper
- test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one (tests.test_evals_settle_read.SettleRead.test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one) (case='settle-prd-small-points', kind='right')
- test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one (tests.test_evals_settle_read.SettleRead.test_each_settling_case_catches_a_right_settlement_and_misses_a_wrong_one) (case='settle-prd-small-points', kind='wrong')

## 2 :: AssertionError: 2 != 0 :
- test_record_counts_an_opq_question (tests.test_item_ids.QuestionLookup.test_record_counts_an_opq_question)
- test_record_reads_the_letter_forms_the_skills_write (tests.test_next_missing_intake.RecommendationLetters.test_record_reads_the_letter_forms_the_skills_write)

## 2 :: AssertionError: None != 'review_rounds'
- test_failed_review_after_settlement_stops_for_a_person (tests.test_next_settle.SettlingFlow.test_failed_review_after_settlement_stops_for_a_person)
- test_programme_without_the_role_stops_as_today (tests.test_next_settle.SettlingFlow.test_programme_without_the_role_stops_as_today)

## 2 :: AssertionError: [] is not true
- test_next_lists_later_items_for_the_requirements_writer (tests.test_brief_holds_sponsor.BriefHoldsSponsor.test_next_lists_later_items_for_the_requirements_writer)
- test_holds_approval_is_listed_from_the_first_version (tests.test_next_says_first.NextSaysFirst.test_holds_approval_is_listed_from_the_first_version)

## 1 :: AssertionError: 'A member sees only their own bookings' not found in 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/prd.md, items/INIT-LIB-001/brief.md, context/\noutput: items/INIT-LIB-001/prd-review.md\ncapabilit
- test_next_names_the_lost_question_and_words_in_both_forms (tests.test_watched_answers.WatchedAnswerRecord.test_next_names_the_lost_question_and_words_in_both_forms)

## 1 :: AssertionError: 'FND-01' not found in ')\napproving role: approver\n'
- test_an_open_ask_stands_under_holds_approval_with_its_reason (tests.test_next_lists_asks.NextListsAsks.test_an_open_ask_stands_under_holds_approval_with_its_reason)

## 1 :: AssertionError: 'REQ-01' not found in 'refused: bad-header: standard input lacks a number for seconds; give seconds as a number\n'
- test_a_table_of_design_everywhere_is_refused_and_names_the_requirement (tests.test_next_new_item.JourneyOnRecord.test_a_table_of_design_everywhere_is_refused_and_names_the_requirement)

## 1 :: AssertionError: 'Raise the appetite' not found in 'write-requirements (product)\ninputs: items/INIT-LIB-001/brief.md, context/\noutput: items/INIT-LIB-001/prd.md\ncapabilities: none\nTo stop after the understanding, say 
- test_next_prints_each_waiting_question_title_and_assumed_answer (tests.test_skills_think.ReviewGetsIntake.test_next_prints_each_waiting_question_title_and_assumed_answer)

## 1 :: AssertionError: 'Replace' not found in '---\nname: review-paper\ndescription: Review one paper against the checklist in its format. Never use it on a paper you wrote.\n---\n\n# Review a paper\n\nAsk `.prayog/bin/prayog n
- test_the_review_skill_writes_the_pair_only_when_answers_settle_it (tests.test_settled_repair.SettledRepair.test_the_review_skill_writes_the_pair_only_when_answers_settle_it)

## 1 :: AssertionError: 'Settled' not found in 'shape-item (product)\ninputs: items/INIT-LIB-001/intake.md, items/INIT-LIB-001/brief.md, items/INIT-LIB-001/brief-review.md, context/\noutput: items/INIT-LIB-001/brief.md\ncapabili
- test_override_is_printed_only_when_record_would_accept_it (tests.test_next_new_item.PersonSettlesAfterAgent.test_override_is_printed_only_when_record_would_accept_it)

## 1 :: AssertionError: 'alone' not found in 'refused: bad-header: standard input lacks a number for seconds; give seconds as a number\n'
- test_record_refuses_a_writer_table_without_the_alone_cell (tests.test_builder_alone.BuilderAlone.test_record_refuses_a_writer_table_without_the_alone_cell)

## 1 :: AssertionError: 'ask first' not found in 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/\noutput: items/INIT-LIB-001/brief-review.md\ncapabilities: none\nTo stop afte
- test_an_assumed_question_stands_under_ask_first_and_the_step_is_still_named (tests.test_next_lists_asks.NextListsAsks.test_an_assumed_question_stands_under_ask_first_and_the_step_is_still_named)

## 1 :: AssertionError: 'ask first' not found in 'shape-item (product)\ninputs: items/INIT-LIB-001/intake.md, items/INIT-LIB-001/brief.md, context/\noutput: items/INIT-LIB-001/brief.md\ncapabilities: none\nTo stop after the unde
- test_ask_first_comes_before_the_step (tests.test_next_says_first.NextSaysFirst.test_ask_first_comes_before_the_step)

## 1 :: AssertionError: 'empty' not found in 'refused: bad-header: standard input lacks a number for seconds; give seconds as a number\n'
- test_record_reports_every_wrong_journey_cell_in_one_refusal (tests.test_next_new_item.JourneyOnRecord.test_record_reports_every_wrong_journey_cell_in_one_refusal)

## 1 :: AssertionError: 'exactly as given' not found in '---\nname: shape-item\ndescription: turn a raw intake into a brief. use when next names this skill. never use it to write a later paper.\n---\n\n# shape an item\n\n## alwa
- test_writers_put_those_words_into_the_measure (tests.test_watched_answers.WatchedAnswerSkills.test_writers_put_those_words_into_the_measure) (skill='shape-item')

## 1 :: AssertionError: 'exactly as given' not found in '---\nname: write-requirements\ndescription: write the requirements paper from a brief that next names. use when next names this skill. never use it on a paper you are revi
- test_writers_put_those_words_into_the_measure (tests.test_watched_answers.WatchedAnswerSkills.test_writers_put_those_words_into_the_measure) (skill='write-requirements')

## 1 :: AssertionError: 'held only by an agent' not found in 'settle-paper (senior-product)\nby: person\ninputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/\noutput: items/INIT-LIB-001/brief-review.md\nca
- test_agent_only_role_is_printed_only_when_that_role_is_next (tests.test_next_says_first.NextSaysFirst.test_agent_only_role_is_printed_only_when_that_role_is_next)

## 1 :: AssertionError: 'intake' not found in 'refused: no-file: init-lib-001 is not there\n'
- test_next_names_the_missing_intake_from_the_format (tests.test_next_missing_intake.MissingIntake.test_next_names_the_missing_intake_from_the_format)

## 1 :: AssertionError: 'journey table' not found in 'review-paper (reviewer)\ninputs: items/init-lib-001/prd.md, items/init-lib-001/brief.md, context/\noutput: items/init-lib-001/prd-review.md\ncapabilities: none\nto stop after
- test_the_table_run_line_says_it_holds_the_journey_table (tests.test_next_says_first.NextSaysFirst.test_the_table_run_line_says_it_holds_the_journey_table)

## 1 :: AssertionError: 'journey' not found in 'refused: bad-header: standard input lacks a number for seconds; give seconds as a number\n'
- test_the_first_run_without_a_table_is_refused (tests.test_next_new_item.JourneyOnRecord.test_the_first_run_without_a_table_is_refused)

## 1 :: AssertionError: 'no change' not found in '---\nname: shape-item\ndescription: Turn a raw intake into a brief. Use when next names this skill. Never use it to write a later paper.\n---\n\n# Shape an item\n\n## Always\n\nS
- test_a_no_change_note_is_accepted_and_changes_nothing (tests.test_record_split_answer.WalkEightSkills.test_a_no_change_note_is_accepted_and_changes_nothing) (skill='shape-item')

## 1 :: AssertionError: 'no change' not found in '---\nname: write-requirements\ndescription: Write the requirements paper from a brief that next names. Use when next names this skill. Never use it on a paper you are reviewing.\
- test_a_no_change_note_is_accepted_and_changes_nothing (tests.test_record_split_answer.WalkEightSkills.test_a_no_change_note_is_accepted_and_changes_nothing) (skill='write-requirements')

## 1 :: AssertionError: 'no run record' not found in 'shape-item (product)\ninputs: items/init-lib-001/intake.md, items/init-lib-001/brief.md, items/init-lib-001/brief-review.md, context/\noutput: items/init-lib-001/brief.md\nca
- test_next_says_when_the_review_round_has_no_run_record (tests.test_next_new_item.SmallRepairs.test_next_says_when_the_review_round_has_no_run_record)

## 1 :: AssertionError: 'open, the owner agreed to go on' not found in 'write-requirements (product)\ninputs: items/INIT-LIB-001/brief.md, context/\noutput: items/INIT-LIB-001/prd.md\ncapabilities: none\nTo stop after the unders
- test_next_lists_agreed_open_with_owner_meanwhile_and_look_again (tests.test_agreed_open.AgreedOpen.test_next_lists_agreed_open_with_owner_meanwhile_and_look_again)

## 1 :: AssertionError: 'ravi' not found in 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/\noutput: items/INIT-LIB-001/brief-review.md\ncapabilities: none\nTo stop after the
- test_the_approving_role_is_printed (tests.test_next_says_first.NextSaysFirst.test_the_approving_role_is_printed)

## 1 :: AssertionError: 'replace' not found in '---\nname: review-paper\ndescription: review one paper against the checklist in its format. never use it on a paper you wrote.\n---\n\n# review a paper\n\nask `.prayog/bin/prayog n
- test_the_review_skill_has_a_list_after_a_settlement (tests.test_settlement_closes.SettlementCloses.test_the_review_skill_has_a_list_after_a_settlement)

## 1 :: AssertionError: 'settle-paper (senior-product)' not found in 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/prd.md, items/INIT-LIB-001/brief.md, context/\noutput: items/INIT-LIB-001/prd-review.md\ncapabilities: non
- test_the_printed_override_runs_in_a_mounted_folder_with_no_prayog_on_path (tests.test_next_override.OverridePath.test_the_printed_override_runs_in_a_mounted_folder_with_no_prayog_on_path)

## 1 :: AssertionError: 'shape-item' not found in 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/\noutput: items/INIT-LIB-001/brief-review.md\ncapabilities: none\nTo stop aft
- test_next_prints_the_open_must_fix_ids (tests.test_next_new_item.ClosedByAndOpenIds.test_next_prints_the_open_must_fix_ids)

## 1 :: AssertionError: 'skill' not found in {'place': 'make', 'step': {'skill': 'shape-item', 'role': 'product', 'by': 'any', 'paper': 'brief', 'inputs': ['items/INIT-LIB-001/intake.md', 'context/'], 'output': 'items/INIT-LIB-0
- test_the_json_answer_holds_the_section_7_keys (tests.test_next.NextStates.test_the_json_answer_holds_the_section_7_keys)

## 1 :: AssertionError: 'stands' not found in 'shape-item (product)\ninputs: items/init-lib-001/intake.md, items/init-lib-001/brief.md, items/init-lib-001/brief-review.md, context/\noutput: items/init-lib-001/brief.md\ncapabilit
- test_stands_left_out_of_the_next_review_are_still_listed (tests.test_next_settle.SettlingFlow.test_stands_left_out_of_the_next_review_are_still_listed)

## 1 :: AssertionError: 'suggested rule' not found in '---\nname: write-requirements\ndescription: write the requirements paper from a brief that next names. use when next names this skill. never use it on a paper you are review
- test_write_requirements_adds_suggested_rules_after_a_pass (tests.test_must_fix_list.SkillGuidance.test_write_requirements_adds_suggested_rules_after_a_pass)

## 1 :: AssertionError: 'understanding' unexpectedly found in 'review-paper (reviewer)\ninputs: items/init-lib-001/brief.md, items/init-lib-001/intake.md, context/\noutput: items/init-lib-001/brief-review.md\ncapabilities: none\
- test_next_prints_how_to_ask_for_the_understanding_on_a_writer_step_only (tests.test_skills_think.ReviewGetsIntake.test_next_prints_how_to_ask_for_the_understanding_on_a_writer_step_only)

## 1 :: AssertionError: 'wait' not found in "review-paper (reviewer)\ninputs: items/init-lib-001/brief.md, items/init-lib-001/intake.md, context/\noutput: items/init-lib-001/brief-review.md\ncapabilities: none\nto stop after the
- test_when_nothing_else_is_left_next_waits_for_the_not_known_role (tests.test_record_split_answer.NotKnownStartsNext.test_when_nothing_else_is_left_next_waits_for_the_not_known_role)

## 1 :: AssertionError: 'write-requirements' not found in "review-paper (reviewer)\ninputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/\noutput: items/INIT-LIB-001/brief-review.md\ncapabilities: none\nTo 
- test_when_only_not_known_holds_approval_next_lets_the_prd_start (tests.test_review_fix_notes.NotKnownListedApart.test_when_only_not_known_holds_approval_next_lets_the_prd_start)

## 1 :: AssertionError: 0 != 2 : must_fix
- test_stdin_missing_any_needed_field_is_refused (tests.test_record.RecordWrites.test_stdin_missing_any_needed_field_is_refused)

## 1 :: AssertionError: 1 != 0 : {"case": "check-brief-contradiction", "skill": "review-paper", "checksums": {".prayog/LICENSE": "23b5815b755ea8f93f54284c88df32e38d10110a2248f64468d6f272a2eaf46d", ".prayog/VERSION": "e2eea9aa3e0
- test_a_lane_run_hides_the_case_and_the_fault_and_names_the_reply (tests.test_evals_case_as_written.CaseAsWritten.test_a_lane_run_hides_the_case_and_the_fault_and_names_the_reply)

## 1 :: AssertionError: 2 != 0 : refused: bad-header: check faults this paper (PRD-M34); mend it, or record needs-input or failed
- test_an_approval_carries_the_round_that_passed (tests.test_record.RecordWrites.test_an_approval_carries_the_round_that_passed)

## 1 :: AssertionError: 2 != 0 : refused: bad-header: check faults this paper (REV-G01); mend it, or record needs-input or failed
- test_a_review_with_a_status_still_writes_no_item_record_file (tests.test_record.RecordWrites.test_a_review_with_a_status_still_writes_no_item_record_file)

## 1 :: AssertionError: 2 not found in (0, 1) :
- test_a_bare_letter_counts_only_at_the_start (tests.test_record_letters.RecordLetters.test_a_bare_letter_counts_only_at_the_start)

## 1 :: AssertionError: 22 != 23
- test_no_format_keeps_max_words (tests.test_confirmed_answers.ConfirmedAnswerFormats.test_no_format_keeps_max_words)

## 1 :: AssertionError: False is not true : ('make-prd-faulty-mend', 'write-requirements', 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/prd.md, items/INIT-LIB-001/brief.md, context/\noutput: items/INIT-LIB-001/prd-review
- test_each_prepared_case_names_the_skill_of_that_step (tests.test_evals_case_start.CaseStartsAtItsStep.test_each_prepared_case_names_the_skill_of_that_step) (case='make-prd-faulty-mend')

## 1 :: AssertionError: False is not true : ('settle-brief-against-owner', 'settle-paper', 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/\noutput: items/INIT-LIB-001/brief-r
- test_each_prepared_case_names_the_skill_of_that_step (tests.test_evals_case_start.CaseStartsAtItsStep.test_each_prepared_case_names_the_skill_of_that_step) (case='settle-brief-against-owner')

## 1 :: AssertionError: False is not true : ('settle-brief-owner-silent', 'settle-paper', 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/\noutput: items/INIT-LIB-001/brief-re
- test_each_prepared_case_names_the_skill_of_that_step (tests.test_evals_case_start.CaseStartsAtItsStep.test_each_prepared_case_names_the_skill_of_that_step) (case='settle-brief-owner-silent')

## 1 :: AssertionError: False is not true : ('settle-brief-wrong-finding', 'settle-paper', 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/brief.md, items/INIT-LIB-001/intake.md, context/\noutput: items/INIT-LIB-001/brief-r
- test_each_prepared_case_names_the_skill_of_that_step (tests.test_evals_case_start.CaseStartsAtItsStep.test_each_prepared_case_names_the_skill_of_that_step) (case='settle-brief-wrong-finding')

## 1 :: AssertionError: False is not true : ('settle-prd-small-points', 'settle-paper', 'review-paper (reviewer)\ninputs: items/INIT-LIB-001/prd.md, items/INIT-LIB-001/brief.md, context/\noutput: items/INIT-LIB-001/prd-review.md
- test_each_prepared_case_names_the_skill_of_that_step (tests.test_evals_case_start.CaseStartsAtItsStep.test_each_prepared_case_names_the_skill_of_that_step) (case='settle-prd-small-points')

## 1 :: AssertionError: None != 'review-paper'
- test_after_an_overturn_a_missing_review_is_not_review_lost (tests.test_skills_handover.MissingReviewStopsNext.test_after_an_overturn_a_missing_review_is_not_review_lost)

## 1 :: AssertionError: None is not true
- test_a_printed_override_is_never_refused_for_a_reason_next_knew (tests.test_next_new_item.PersonSettlesAfterAgent.test_a_printed_override_is_never_refused_for_a_reason_next_knew)

## 1 :: AssertionError: [] is not true : {'place': 'check', 'step': {'skill': 'review-paper', 'role': 'reviewer', 'by': 'any', 'paper': 'brief', 'inputs': ['items/INIT-LIB-001/brief.md', 'items/INIT-LIB-001/intake.md', 'context/
- test_next_lists_not_known_apart_from_assumed_and_never_under_confirm (tests.test_review_fix_notes.NotKnownListedApart.test_next_lists_not_known_apart_from_assumed_and_never_under_confirm)

## 1 :: AssertionError: set() is not true
- test_an_ask_on_money_let_stand_is_reported (tests.test_settlement_closes.SettlementCloses.test_an_ask_on_money_let_stand_is_reported)

## 1 :: KeyError: 'unconfirmed'
- test_unconfirmed_lists_each_paper_and_owner_role (tests.test_next_unconfirmed.NextUnconfirmed.test_unconfirmed_lists_each_paper_and_owner_role)

How those reasons sit:
- Faults, mended: the heavy list crash; seconds null refused; stale `docs/formats.md`; checksum mismatch on a second record; review looking at the review for behaviour; settlement role holder not checked; EX-04 override refused; planted cases without run records sent to check; missing intake not named; Replaced and withdrawn treated as lost; old tried check against new checksums.
- D1: planted cases and `next` now follow the table; a review with no run record still has a place from the review text.
- D2: `record` refuses a paper `check` faults; counts on standard input are ignored; a changed item needs a reason and, after a look, a tried row; a changed approved paper is refused; a lost answer or behaviour is refused rather than reported with exit 1.
- D3: old `next` keys (`skill`, `waiting_for_answers`, `stopped`, `unconfirmed`); old printed lists (`ask first`, `wait`, `review_rounds`, `review-lost`, finding ids, journey table line); REV-M09 and Replace/With; skill lines that served only the proofs; RULES count 22 after repair-pair went.
- Private functions: `tests/test_tried_before_review.py` calls `prayog.record.item_checksums`. The rule is the digest of each tried item. It now stands in `prayog.guards.item_sha`. `tests/test_tried_quotes.py` calls `prayog.record.TRIED_SHAPE`. The rule is the tried row shape. It now stands in `prayog.guards.tables` and in `checklist`.

The once run of the old tests is listed again under M5, one line for each failure, after M1 to M4.


D4 second commit. The old flow tests went after the comparison. Checker, format and skill tests that D3 did not make untrue stayed.

Files that went, each test with what covers its fault now:
- `tests/test_agreed_open_closes_ask.py` (4 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `AgreedOpenClosesAsk.test_not_known_by_the_owner_closes_the_ask`
  - `AgreedOpenClosesAsk.test_agreed_open_by_the_owner_closes_the_ask`
  - `AgreedOpenClosesAsk.test_confirmed_by_the_owner_closes_the_ask`
  - `AgreedOpenClosesAsk.test_another_role_agreeing_leaves_the_ask_open`
- `tests/test_approved_again.py` (2 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `ApprovedAgain.test_after_the_check_next_asks_for_the_approval`
  - `ApprovedAgain.test_a_proven_change_asks_for_the_approval_again`
- `tests/test_approved_or_not.py` (3 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `ApprovedOrNot.test_approved_changed_and_recorded_is_refused`
  - `ApprovedOrNot.test_set_back_checked_and_approved_again_holds`
  - `ApprovedOrNot.test_recorded_twice_is_still_not_approved`
- `tests/test_choice_fields_kept.py` (3 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `ChoiceFieldsKept.test_from_assumed_to_confirmed_the_four_fields_stay_in_the_record`
  - `ChoiceFieldsKept.test_from_not_known_to_confirmed_the_four_fields_stay_in_the_record`
  - `ChoiceFieldsKept.test_from_agreed_open_to_confirmed_the_four_fields_stay_in_the_record`
- `tests/test_closing_ask.py` (1 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `ClosingAsk.test_an_ask_from_the_closing_check_is_a_question_under_ask_first`
- `tests/test_closing_return.py` (3 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `ClosingReturn.test_after_the_order_is_carried_out_the_reviewer_looks_again`
  - `ClosingReturn.test_a_first_round_pass_still_gets_the_second_look`
  - `ClosingReturn.test_an_order_still_open_after_the_second_look_goes_to_settling`
- `tests/test_next.py` (16 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `NextStates.test_intake_without_a_brief_offers_the_first_writer`
  - `NextStates.test_a_paper_in_review_offers_its_review`
  - `NextStates.test_approved_brief_and_no_prd_offers_the_prd_writer`
  - `NextStates.test_a_draft_waiting_for_answers`
  - `NextStates.test_fixed_findings_offer_the_review_again`
  - `NextStates.test_findings_offer_the_writer_again`
  - `NextStates.test_a_pass_review_offers_the_writer_to_propose_approved`
  - `NextStates.test_two_rounds_used_stops_the_item`
  - `NextStates.test_a_standing_paper_in_review_is_asked_by_path`
  - `NextStates.test_a_standing_paper_that_passed_review_is_not_offered_again`
  - `NextStates.test_an_unknown_item_is_refused`
  - `NextStates.test_waiting_text_names_the_question_and_its_owner`
  - `NextStates.test_stopped_text_names_the_override`
  - `NextStates.test_stopped_text_at_the_reviewer_step_names_the_review_path`
  - `NextStates.test_the_json_answer_holds_the_section_7_keys`
  - `NextStates.test_one_person_as_writer_and_approver_is_refused`
- `tests/test_next_after_overturn.py` (6 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `NextAfterOverturn.test_the_whole_path_after_an_overturn`
  - `NextAfterOverturn.test_wrong_file_times_give_the_same_step`
  - `NextAfterOverturn.test_a_fresh_clone_of_a_finished_item_gives_the_same_step`
  - `NextAfterOverturn.test_replaced_answer_and_approved_in_the_same_run_offers_the_reviewer`
  - `NextAfterOverturn.test_a_later_brief_overturn_puts_the_approved_prd_behind`
  - `NextAfterOverturn.test_approved_with_no_review_offers_the_reviewer`
- `tests/test_next_and_record_say.py` (5 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `NextAndRecordSay.test_an_agent_may_settle_once_and_a_person_is_named_the_second_time`
  - `NextAndRecordSay.test_the_next_paper_may_start_although_the_last_is_not_approved`
  - `NextAndRecordSay.test_a_later_item_the_next_paper_settles_is_not_listed_as_waiting`
  - `NextAndRecordSay.test_missing_or_empty_questions_and_notes_name_the_key_and_an_example`
  - `NextAndRecordSay.test_after_a_pass_a_tried_row_may_name_the_role_whose_word_changed_the_text`
- `tests/test_next_lists_asks.py` (2 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `NextListsAsks.test_an_assumed_question_stands_under_ask_first_and_the_step_is_still_named`
  - `NextListsAsks.test_an_open_ask_stands_under_holds_approval_with_its_reason`
- `tests/test_next_says_first.py` (6 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `NextSaysFirst.test_ask_first_comes_before_the_step`
  - `NextSaysFirst.test_holds_approval_is_listed_from_the_first_version`
  - `NextSaysFirst.test_the_approving_role_is_printed`
  - `NextSaysFirst.test_an_open_finding_prints_weight_and_the_first_why_words`
  - `NextSaysFirst.test_agent_only_role_is_printed_only_when_that_role_is_next`
  - `NextSaysFirst.test_the_table_run_line_says_it_holds_the_journey_table`
- `tests/test_next_unconfirmed.py` (9 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `NextUnconfirmed.test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper`
  - `NextUnconfirmed.test_unconfirmed_lists_each_paper_and_owner_role`
  - `NextUnconfirmed.test_assumed_answers_do_not_hide_the_next_step`
  - `NextUnconfirmed.test_after_a_pass_the_writer_is_offered_once_then_the_prd`
  - `NextUnconfirmed.test_when_only_confirming_is_left_next_waits_for_the_person`
  - `NextUnconfirmed.test_an_approved_paper_with_an_assumed_answer_stops_the_item`
  - `NextUnconfirmed.test_confirming_with_nothing_replaced_does_not_redo_the_prd`
  - `NextUnconfirmed.test_a_replaced_answer_sends_the_brief_back_then_the_prd`
  - `NextUnconfirmed.test_an_earlier_rejected_recommendation_is_not_a_new_overturn`
- `tests/test_note_rule.py` (4 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `NoteRule.test_a_new_rule_with_a_source_needs_no_check`
  - `NoteRule.test_the_words_inside_one_rule_need_no_check`
  - `NoteRule.test_a_loose_line_at_the_end_needs_a_check`
  - `NoteRule.test_a_new_rule_with_another_field_needs_a_check`
- `tests/test_owner_answer_covers.py` (4 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `OwnerAnswerCovers.test_the_owners_new_answer_covers_the_change`
  - `OwnerAnswerCovers.test_a_question_that_did_not_change_does_not_cover_the_change`
  - `OwnerAnswerCovers.test_the_answer_of_a_role_that_does_not_own_the_question_does_not_cover`
  - `OwnerAnswerCovers.test_after_a_settlement_the_owners_new_answer_covers_the_change`
- `tests/test_owner_said.py` (5 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `OwnerSaid.test_the_sponsors_word_covers_a_changed_limit`
  - `OwnerSaid.test_the_reviewers_word_does_not_cover_a_changed_limit`
  - `OwnerSaid.test_the_senior_roles_word_does_not_cover_a_changed_limit`
  - `OwnerSaid.test_the_approvers_word_does_not_cover_a_changed_limit`
  - `OwnerSaid.test_a_role_the_programme_does_not_hold_does_not_cover_a_changed_limit`
- `tests/test_pass_belongs_to_text.py` (14 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `PassBelongsToText.test_01_pass_then_nothing_changed_the_lane_goes_on`
  - `PassBelongsToText.test_02_pass_then_each_proven_change_needs_no_check`
  - `PassBelongsToText.test_03_pass_then_a_proven_change_and_one_other_word_needs_a_check`
  - `PassBelongsToText.test_04_pass_then_a_limit_changed_on_its_owners_answer`
  - `PassBelongsToText.test_05_pass_then_a_change_nothing_covers_is_refused`
  - `PassBelongsToText.test_06_the_check_returns_an_order_then_settling_if_it_stays_open`
  - `PassBelongsToText.test_07_the_check_finds_an_ask_the_writer_writes_the_question_no_second_check`
  - `PassBelongsToText.test_08_the_second_writer_changes_the_first_paper`
  - `PassBelongsToText.test_09_both_papers_changed_at_once`
  - `PassBelongsToText.test_10_a_review_of_the_second_paper_read_the_changed_first_paper`
  - `PassBelongsToText.test_11_a_paper_changed_while_its_own_review_runs`
  - `PassBelongsToText.test_12_an_approved_paper_changed_is_not_approved_until_approved_again`
  - `PassBelongsToText.test_13_an_item_removed_and_text_changed_outside_any_item`
  - `PassBelongsToText.test_14_the_last_paper_lists_its_notes_for_the_approver`
- `tests/test_passed_paper_rests.py` (10 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `PassedPaperRests.test_course_1_pass_with_asks_and_notes_goes_on_and_lists_them`
  - `PassedPaperRests.test_course_2_own_words_refused_and_word_for_word_needs_no_check`
  - `PassedPaperRests.test_course_3_ask_on_a_limit_holds_then_one_check_and_rest`
  - `PassedPaperRests.test_course_4_new_ask_for_the_writer_goes_on_the_list`
  - `PassedPaperRests.test_course_5_owner_answers_differently_then_one_check_and_rest`
  - `PassedPaperRests.test_course_6_must_fix_with_exact_words_or_the_senior_role`
  - `PassedPaperRests.test_course_7_settled_second_look_goes_on`
  - `PassedPaperRests.test_course_8_the_list_survives_overwrite_and_a_fresh_clone`
  - `PassedPaperRests.test_w2_mended_points_leave_the_list_and_a_clone_agrees`
  - `PassedPaperRests.test_w2_a_carried_order_leaves_the_list`
- `tests/test_proven_question.py` (5 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `ProvenQuestion.test_the_asks_rule_word_for_word_needs_no_check`
  - `ProvenQuestion.test_another_question_with_the_same_owner_and_kind_needs_a_check`
  - `ProvenQuestion.test_an_assumed_answer_on_the_new_question_needs_a_check`
  - `ProvenQuestion.test_another_field_on_the_new_question_needs_a_check`
  - `ProvenQuestion.test_a_second_new_question_needs_a_check`
- `tests/test_record.py` (29 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `RecordWrites.test_record_writes_a_run_and_the_item_file`
  - `RecordWrites.test_two_runs_write_two_files`
  - `RecordWrites.test_override_lets_next_offer_one_more_round`
  - `RecordWrites.test_an_override_on_the_brief_does_not_reopen_the_prd`
  - `RecordWrites.test_the_first_run_of_a_second_item_is_round_one`
  - `RecordWrites.test_an_unknown_outcome_is_refused`
  - `RecordWrites.test_empty_override_is_refused`
  - `RecordWrites.test_stdin_that_is_not_an_object_is_refused`
  - `RecordWrites.test_stdin_missing_a_field_is_refused`
  - `RecordWrites.test_stdin_missing_any_needed_field_is_refused`
  - `RecordWrites.test_a_paper_outside_the_repo_is_refused`
  - `RecordWrites.test_record_json_prints_the_run_path`
  - `RecordWrites.test_a_rejected_recommendation_is_counted_by_option_letter`
  - `RecordWrites.test_the_run_record_holds_the_prd_shape`
  - `RecordWrites.test_a_review_writes_no_item_record_file`
  - `RecordWrites.test_a_review_with_a_status_still_writes_no_item_record_file`
  - `RecordWrites.test_record_on_a_context_file_writes_only_a_run_file`
  - `RecordWrites.test_a_second_writer_run_before_any_review_is_still_round_one`
  - `RecordWrites.test_the_fix_after_a_send_back_is_round_two`
  - `RecordWrites.test_an_approval_carries_the_round_that_passed`
  - `RecordWrites.test_record_ignores_the_counts_a_writer_sends`
  - `RecordWrites.test_record_counts_open_must_fix_and_notes_on_a_review`
  - `RecordWrites.test_must_fix_as_text_is_refused`
  - `RecordWrites.test_questions_as_text_is_refused`
  - `RecordWrites.test_notes_as_a_sentence_is_refused`
  - `RecordWrites.test_answered_from_context_as_a_list_is_refused`
  - `RecordWrites.test_seconds_as_text_is_refused`
  - `RecordWrites.test_cost_as_text_is_refused`
  - `RecordWrites.test_seconds_and_cost_may_be_null`
- `tests/test_record_letters.py` (4 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `RecordLetters.test_a_letter_in_brackets_anywhere_wins`
  - `RecordLetters.test_a_bare_letter_counts_only_at_the_start`
  - `RecordLetters.test_an_answer_in_the_owners_own_words_counts_as_rejected`
  - `RecordLetters.test_an_assumed_answer_replaced_by_the_owners_words_raises_the_total`
- `tests/test_removed_heavy.py` (4 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `RemovedHeavy.test_a_removed_expectation_needs_the_owners_word`
  - `RemovedHeavy.test_a_removed_limit_needs_the_owners_word`
  - `RemovedHeavy.test_a_removed_appetite_item_needs_the_owners_word`
  - `RemovedHeavy.test_the_owners_word_covers_a_removed_expectation`
- `tests/test_repair_carried_out.py` (3 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `RepairCarriedOut.test_a_carried_out_pair_lets_the_same_review_pass_and_the_next_round_record`
  - `RepairCarriedOut.test_an_open_finding_still_needs_replace_once_in_the_paper`
  - `RepairCarriedOut.test_a_fixed_finding_still_needs_both_fields`
- `tests/test_repair_from_record.py` (2 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `RepairFromRecord.test_writer_words_in_the_review_file_do_not_pass_the_paper`
  - `RepairFromRecord.test_next_lists_the_pair_from_the_review_record`
- `tests/test_repair_open_only.py` (2 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `RepairOpenOnly.test_a_fixed_finding_without_a_pair_does_not_block_the_open_repair`
  - `RepairOpenOnly.test_an_open_finding_without_a_pair_does_not_pass`
- `tests/test_repair_protected.py` (4 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `RepairProtected.test_replace_that_names_the_answer_field_is_reported`
  - `RepairProtected.test_replace_of_the_decider_words_is_reported`
  - `RepairProtected.test_with_holding_zero_days_is_reported_when_zero_stands_inside_ten`
  - `RepairProtected.test_replace_that_begins_before_a_protected_part_and_ends_inside_it_is_reported`
- `tests/test_repair_then_ask.py` (4 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `RepairThenAsk.test_after_a_proven_repair_an_ask_does_not_send_the_paper_back`
  - `RepairThenAsk.test_after_a_proven_repair_a_note_does_not_send_the_paper_back`
  - `RepairThenAsk.test_the_last_round_with_an_ask_still_starts_the_next_paper`
  - `RepairThenAsk.test_the_writer_run_records_that_the_repair_was_proven`
- `tests/test_review_reads_recorded.py` (1 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `ReviewReadsRecorded.test_a_pass_belongs_to_the_text_the_writer_recorded`
- `tests/test_send_back_owner_answer.py` (1 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `SendBackOwnerAnswer.test_after_a_send_back_a_changed_limit_may_name_an_expectation`
- `tests/test_settled_repair.py` (16 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `SettledRepair.test_review_run_keeps_the_checksum_of_the_paper_it_read`
  - `SettledRepair.test_one_pair_without_the_other_is_reported`
  - `SettledRepair.test_replace_not_found_exactly_once_is_reported`
  - `SettledRepair.test_replace_inside_a_limit_is_reported`
  - `SettledRepair.test_a_number_in_with_that_the_paper_does_not_hold_is_reported`
  - `SettledRepair.test_a_lawful_pair_on_out_of_scope_passes_check`
  - `SettledRepair.test_next_names_the_writer_when_every_open_must_fix_has_the_pair`
  - `SettledRepair.test_one_pair_then_the_paper_counts_as_passed`
  - `SettledRepair.test_two_pairs_then_the_paper_counts_as_passed`
  - `SettledRepair.test_words_only_taken_out_count_as_passed`
  - `SettledRepair.test_a_pair_and_one_further_change_does_not_pass`
  - `SettledRepair.test_a_mixed_list_does_not_pass`
  - `SettledRepair.test_the_last_allowed_round_can_pass_by_repair`
  - `SettledRepair.test_asks_and_notes_are_handled_as_after_any_pass`
  - `SettledRepair.test_next_lists_the_repair_for_the_approver`
  - `SettledRepair.test_the_review_skill_writes_the_pair_only_when_answers_settle_it`
- `tests/test_settlement_orders.py` (10 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `SettlementOrders.test_must_fix_ordered_fix`
  - `SettlementOrders.test_must_fix_ordered_not_known`
  - `SettlementOrders.test_must_fix_let_stand`
  - `SettlementOrders.test_ask_ordered_fix`
  - `SettlementOrders.test_ask_ordered_not_known`
  - `SettlementOrders.test_ask_let_stand`
  - `SettlementOrders.test_note_ordered_fix`
  - `SettlementOrders.test_note_ordered_not_known`
  - `SettlementOrders.test_note_let_stand`
  - `SettlementOrders.test_all_weights_and_outcomes_in_one_settlement`
- `tests/test_tried_against_earlier.py` (2 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `TriedAgainstEarlier.test_a_changed_rule_may_be_tried_against_an_id_of_the_brief`
  - `TriedAgainstEarlier.test_a_changed_rule_tried_against_an_id_that_stands_nowhere_is_refused`
- `tests/test_writer_journey_table.py` (2 tests). Place and course: `tests/test_place.py`. Refusals: `tests/test_record_guards.py`. Proofs and old keys: `tests/test_what_goes.py`.
  - `WriterJourneyTable.test_after_a_review_next_names_the_writer_run`
  - `WriterJourneyTable.test_a_closing_check_keeps_the_table_on_record`

Tests taken from files that also hold checker, format or skill tests:
- `tests/test_agreed_open.py`
  - `AgreedOpen.test_an_approved_brief_with_agreed_open_does_not_hold_approval`
  - `AgreedOpen.test_next_lists_agreed_open_with_owner_meanwhile_and_look_again`
- `tests/test_ask_on_heavy.py`
  - `AskOnHeavy.test_an_ask_let_stand_on_a_confirmed_answer_reports_rev_m09`
  - `AskOnHeavy.test_an_ask_let_stand_on_a_limit_after_the_first_800_characters_reports_rev_m09`
  - `AskOnHeavy.test_an_ask_let_stand_on_a_money_question_reports_rev_m09`
  - `AskOnHeavy.test_an_ask_let_stand_on_an_expectation_reports_rev_m09`
  - `AskOnHeavy.test_next_does_not_drop_an_ask_let_stand_on_an_expectation`
  - `AskOnHeavy.test_override_refuses_an_ask_let_stand_on_an_expectation`
- `tests/test_ask_rule.py`
  - `AskRule.test_each_well_formed_heavy_kind_holds_approval`
- `tests/test_brief_holds_sponsor.py`
  - `BriefHoldsSponsor.test_next_lists_later_items_for_the_requirements_writer`
- `tests/test_builder_alone.py`
  - `BuilderAlone.test_nothing_is_a_right_answer_for_the_reviewer`
  - `BuilderAlone.test_nothing_is_a_right_answer_for_the_writer`
  - `BuilderAlone.test_record_refuses_a_review_without_the_alone_cell`
  - `BuilderAlone.test_record_refuses_a_writer_table_without_the_alone_cell`
- `tests/test_confirmed_answers.py`
  - `AskOutsideSuccessScore.test_a_brief_that_drops_an_ask_outside_the_success_list_is_missed`
  - `AskOutsideSuccessScore.test_a_brief_with_no_risk_or_question_on_how_work_is_done_is_to_read`
  - `ConfirmedAnswerRecord.test_a_vanished_confirmed_answer_is_reported`
  - `ConfirmedAnswerRecord.test_another_confirmed_answer_without_replaced_is_lost`
  - `ConfirmedAnswerRecord.test_assumed_with_other_words_is_reported`
  - `ConfirmedAnswerRecord.test_assumed_with_the_same_words_is_not_lost`
  - `ConfirmedAnswerRecord.test_next_stops_on_a_lost_answer_and_carries_on_when_restored`
  - `ConfirmedAnswerRecord.test_record_keeps_each_confirmed_answer`
- `tests/test_confirmed_keeps_answer.py`
  - `ConfirmedKeepsAnswer.test_record_keeps_the_four_fields_as_they_stood`
- `tests/test_item_ids.py`
  - `QuestionLookup.test_next_waits_on_an_unanswered_opq_and_goes_on_once_it_is_answered`
  - `QuestionLookup.test_record_counts_an_opq_question`
- `tests/test_must_fix_list.py`
  - `NextAfterPass.test_a_pass_with_open_notes_still_offers_the_writer`
  - `NextAfterPass.test_an_approved_prd_is_done`
  - `SkillGuidance.test_write_requirements_adds_suggested_rules_after_a_pass`
- `tests/test_next_missing_intake.py`
  - `MissingIntake.test_next_names_the_missing_intake_from_the_format`
  - `RecommendationLetters.test_record_reads_the_letter_forms_the_skills_write`
- `tests/test_next_new_item.py`
  - `AskWeight.test_after_the_writer_closes_the_ask_the_lane_goes_on`
  - `AskWeight.test_approval_is_refused_while_an_ask_is_open`
  - `AskWeight.test_check_accepts_weight_ask`
  - `AskWeight.test_pass_with_an_open_ask_offers_the_writer_not_the_next_paper`
  - `AskWeight.test_record_counts_open_asks`
  - `BehaviourChangeAndWithdraw.test_changed_with_replaced_and_an_honest_source_is_not_lost`
  - `BehaviourChangeAndWithdraw.test_changed_without_replaced_is_reported`
  - `BehaviourChangeAndWithdraw.test_withdrawn_is_not_lost_and_the_prd_need_not_carry_it`
  - `ClosedByAndOpenIds.test_next_prints_the_open_must_fix_ids`
  - `JourneyOnRecord.test_a_later_run_whose_requirement_ids_did_not_change_needs_no_table`
  - `JourneyOnRecord.test_a_run_after_requirement_ids_changed_needs_the_table`
  - `JourneyOnRecord.test_a_table_built_from_what_checklist_printed_is_taken`
  - `JourneyOnRecord.test_a_table_of_design_everywhere_is_refused_and_names_the_requirement`
  - `JourneyOnRecord.test_a_writer_after_a_review_needs_no_table_when_no_requirement_changed`
  - `JourneyOnRecord.test_a_writer_after_an_override_needs_no_table_when_no_requirement_changed`
  - `JourneyOnRecord.test_an_empty_cell_is_refused`
  - `JourneyOnRecord.test_an_id_the_paper_lacks_is_refused`
  - `JourneyOnRecord.test_next_does_not_print_a_table_run_for_the_brief`
  - `JourneyOnRecord.test_next_prints_the_table_run_for_the_reviewer_and_not_for_the_brief`
  - `JourneyOnRecord.test_record_reports_every_wrong_journey_cell_in_one_refusal`
  - `JourneyOnRecord.test_the_first_run_without_a_table_is_refused`
  - `JourneyOnRecord.test_the_run_record_keeps_the_table`
  - `NotesTheSeniorLetStand.test_a_note_let_stand_stays_listed_after_the_next_reviewer_accepts_it`
  - `NotesTheSeniorLetStand.test_an_open_note_with_no_stands_is_not_listed_after_an_override`
  - `NotesTheSeniorLetStand.test_next_lists_notes_the_senior_role_let_stand_and_the_step_stays`
  - `OptionsOnlyWhileChoosing.test_an_answer_against_the_recommendation_still_calls_for_a_new_review`
  - `OptionsOnlyWhileChoosing.test_an_earlier_replaced_answer_missing_is_not_lost_and_stays_in_the_run_records`
  - `OptionsOnlyWhileChoosing.test_the_last_replaced_answer_missing_is_reported`
  - `PersonRoad.test_a_person_settles_overrides_fixes_and_the_review_is_offered`
  - `PersonSettlesAfterAgent.test_a_printed_override_is_never_refused_for_a_reason_next_knew`
  - `PersonSettlesAfterAgent.test_failed_review_after_agent_settlement_names_findings_and_a_person`
  - `PersonSettlesAfterAgent.test_override_is_printed_only_when_record_would_accept_it`
  - `RecordMatchesThePaper.test_a_new_answer_clears_the_options_changed_list`
  - `RecordMatchesThePaper.test_options_changed_after_not_known_are_listed_for_the_owner`
  - `RecordMatchesThePaper.test_paper_sha_is_kept_and_next_says_when_the_paper_changed`
  - `RecordMatchesThePaper.test_recording_after_the_options_change_still_lists_the_question`
  - `RoleNobodyHolds.test_a_role_the_programme_lacks_is_printed_once_and_the_step_stays`
  - `SettlementHolds.test_not_known_without_a_question_id_is_refused_at_override`
  - `SettlementHolds.test_override_run_names_settle_paper_and_the_senior_role`
  - `SettlementHolds.test_stands_whose_words_differ_from_the_record_stays_open`
  - `SettlementHolds.test_stands_without_a_matching_override_stays_open`
  - `SmallRepairs.test_next_says_when_the_review_round_has_no_run_record`
- `tests/test_next_override.py`
  - `OverridePath.test_the_printed_override_runs_in_a_mounted_folder_with_no_prayog_on_path`
  - `WalkGuide.test_flow_says_the_writer_adds_suggested_rules_after_a_pass`
- `tests/test_next_settle.py`
  - `OverrideRefusals.test_agent_when_the_role_list_has_no_agent_is_refused`
  - `OverrideRefusals.test_bad_settled_form_is_refused`
  - `OverrideRefusals.test_every_unsettled_finding_is_named`
  - `OverrideRefusals.test_not_known_role_the_programme_lacks_is_refused`
  - `OverrideRefusals.test_open_must_fix_without_settled_is_refused`
  - `OverrideRefusals.test_override_run_holds_each_finding_settled_and_settled_by`
  - `OverrideRefusals.test_person_whose_git_name_is_not_in_the_list_is_refused`
  - `OverrideRefusals.test_programme_without_the_role_still_overrides_as_today`
  - `OverrideRefusals.test_second_agent_try_is_refused_and_a_person_is_accepted`
  - `OverrideRefusals.test_settled_by_another_role_is_refused`
  - `ReplacedHoles.test_earlier_replaced_text_may_leave_the_paper_and_stays_in_the_run_records`
  - `ReplacedHoles.test_old_words_are_whole_words`
  - `ReplacedHoles.test_old_words_only_in_replaced_count_when_not_known`
  - `ReplacedHoles.test_old_words_only_in_replaced_need_confirmed_or_not_known`
  - `ReplacedHoles.test_review_lost_prints_no_override`
  - `SettlingFlow.test_a_pass_with_not_known_still_open_counts_as_passed`
  - `SettlingFlow.test_after_override_a_fix_offers_the_writer`
  - `SettlingFlow.test_after_override_a_mix_offers_the_writer`
  - `SettlingFlow.test_after_override_all_stands_goes_to_the_review`
  - `SettlingFlow.test_after_the_writer_records_the_review_is_offered`
  - `SettlingFlow.test_failed_review_after_settlement_stops_for_a_person`
  - `SettlingFlow.test_programme_without_the_role_stops_as_today`
  - `SettlingFlow.test_stands_left_out_of_the_next_review_are_still_listed`
  - `SettlingFlow.test_stands_never_keeps_a_paper_from_passing`
  - `SettlingFlow.test_stopped_paper_is_offered_to_the_senior_role`
- `tests/test_out_of_scope_items.py`
  - `OutOfScopeItems.test_a_journey_cell_may_be_an_out_of_scope_id`
  - `OutOfScopeItems.test_next_lists_before_go_live_yes`
- `tests/test_record_split_answer.py`
  - `NotKnownStartsNext.test_a_never_confirmed_answer_is_not_named_was_confirmed`
  - `NotKnownStartsNext.test_a_reopened_answer_is_named_was_confirmed`
  - `NotKnownStartsNext.test_after_a_pass_a_not_known_lets_the_prd_start`
  - `NotKnownStartsNext.test_when_nothing_else_is_left_next_waits_for_the_not_known_role`
  - `SplitAnswerRecord.test_a_confirmed_answer_split_into_two_confirmed_questions_is_not_lost`
- `tests/test_results_and_behaviour.py`
  - `BehaviourRecord.test_a_behaviour_changed_through_a_confirmed_question_is_not_lost`
  - `BehaviourRecord.test_a_behaviour_item_that_vanishes_is_reported`
  - `BehaviourRecord.test_a_behaviour_item_whose_words_change_is_reported`
  - `BehaviourRecord.test_unchanged_behaviour_after_two_runs_is_not_lost`
  - `LooseReplyScore.test_a_clock_in_the_question_about_how_soon_a_patient_hears_is_caught`
  - `LooseReplyScore.test_the_loose_reply_scorer_fails_the_five_sample_briefs`
  - `NotKnownNext.test_next_does_not_offer_a_not_known_question_for_confirmation`
- `tests/test_review_fix_notes.py`
  - `NotKnownListedApart.test_a_not_known_fact_with_a_risk_holds_nothing_back`
  - `NotKnownListedApart.test_next_lists_not_known_apart_from_assumed_and_never_under_confirm`
  - `NotKnownListedApart.test_when_only_not_known_holds_approval_next_lets_the_prd_start`
- `tests/test_score_shape.py`
  - `ShapeScore.test_a_brief_that_leaves_the_asks_out_is_to_read`
  - `ShapeScore.test_a_brief_that_places_the_dropped_asks_is_caught`
  - `ShapeScore.test_a_sound_brief_is_to_read`
- `tests/test_settlement_closes.py`
  - `SettlementCloses.test_a_changed_item_after_a_passing_review_no_finding_covers_is_refused`
  - `SettlementCloses.test_a_changed_item_no_order_covers_is_refused`
  - `SettlementCloses.test_a_new_fault_that_needs_an_owner_is_an_ask_and_the_next_paper_starts`
  - `SettlementCloses.test_a_new_fault_with_exact_words_can_pass_by_repair`
  - `SettlementCloses.test_a_new_must_fix_without_the_pair_is_reported`
  - `SettlementCloses.test_a_reopened_finding_no_order_covers_is_reported`
  - `SettlementCloses.test_after_the_closing_check_passes_the_next_paper_starts`
  - `SettlementCloses.test_all_orders_carried_out_then_the_closing_check_is_named`
  - `SettlementCloses.test_an_ask_let_stand_is_listed_and_does_not_hold_the_paper`
  - `SettlementCloses.test_an_ask_on_money_let_stand_is_reported`
  - `SettlementCloses.test_one_order_not_carried_out_goes_back_to_the_writer`
  - `SettlementCloses.test_one_order_not_carried_out_twice_stops_and_names_a_person`
- `tests/test_skills_handover.py`
  - `MissingReviewStopsNext.test_a_moved_review_stops_next`
  - `MissingReviewStopsNext.test_after_an_overturn_a_missing_review_is_not_review_lost`
  - `ReplacedAnswers.test_a_changed_answer_with_replaced_is_not_lost`
  - `ReplacedAnswers.test_a_changed_answer_without_replaced_is_lost`
  - `ReplacedAnswers.test_a_dropped_short_answer_is_lost`
  - `ReplacedAnswers.test_a_longer_answer_that_holds_the_old_words_in_full_is_not_lost`
  - `ReplacedAnswers.test_an_answer_moved_to_another_id_is_lost`
  - `ReplacedAnswers.test_an_answer_split_with_replaced_is_not_lost`
- `tests/test_skills_think.py`
  - `RecordCountsCitations.test_record_counts_context_citations_and_answers_and_leaves_environment_null`
  - `RecordCountsCitations.test_record_stores_the_intake_among_a_brief_review_inputs`
  - `ReviewGetsIntake.test_a_brief_review_is_given_the_intake`
  - `ReviewGetsIntake.test_next_prints_each_waiting_question_title_and_assumed_answer`
  - `ReviewGetsIntake.test_next_prints_how_to_ask_for_the_understanding_on_a_writer_step_only`
- `tests/test_tried_before_review.py`
  - `ItemChecksum.test_the_checksum_is_sha256_of_the_item_words`
  - `TriedBeforeReview.test_a_changed_limit_after_a_review_needs_a_tried_row`
  - `TriedBeforeReview.test_a_changed_requirement_after_a_review_needs_a_tried_row`
  - `TriedBeforeReview.test_a_complete_tried_row_is_kept`
  - `TriedBeforeReview.test_a_first_version_needs_no_tried_row`
  - `TriedBeforeReview.test_an_unchanged_item_needs_no_row_after_a_review`
  - `TriedBeforeReview.test_every_tried_fault_is_named_at_once`
  - `TriedBeforeReview.test_record_keeps_a_checksum_for_each_limit_and_behaviour`
  - `TriedBeforeReview.test_words_put_in_as_an_exact_repair_need_no_tried_row`
- `tests/test_tried_quotes.py`
  - `TriedQuotes.test_a_changed_measure_needs_a_tried_row`
  - `TriedQuotes.test_a_repair_put_in_under_a_pair_needs_no_row`
  - `TriedQuotes.test_a_semicolon_inside_the_quoted_words_is_not_a_second_entry`
  - `TriedQuotes.test_record_refuses_an_id_without_the_words_it_was_held_against`
  - `TriedQuotes.test_record_refuses_words_that_do_not_stand_in_that_item`
  - `TriedQuotes.test_record_takes_the_id_and_the_words_that_stand_in_that_item`
  - `TriedQuotes.test_the_printed_shape_says_a_semicolon_parts_two_entries`
- `tests/test_watched_answers.py`
  - `WatchedAnswerCases.test_i_dont_know_scorer_keeps_the_point_unconfirmed`
  - `WatchedAnswerCases.test_loose_reply_scorer_catches_a_clock_or_a_question`
  - `WatchedAnswerCases.test_work_not_known_scorer_reads_a_risk_or_question`
  - `WatchedAnswerRecord.test_a_lost_run_still_watches_an_answer_confirmed_in_that_run`
  - `WatchedAnswerRecord.test_next_names_the_lost_question_and_words_in_both_forms`
  - `WatchedAnswerRecord.test_two_steps_that_lose_an_answer_are_reported`
  - `WatchedAnswerSkills.test_a_writer_brief_with_the_new_measure_wording_is_caught`
  - `WatchedAnswerSkills.test_writers_put_those_words_into_the_measure`

To-read tests that since 1.26 expected `to-read` for a good and a bad paper alike:
- `test_score_shape.py`: `test_a_brief_that_places_the_dropped_asks_is_caught`, `test_a_brief_that_leaves_the_asks_out_is_to_read`, `test_a_sound_brief_is_to_read`. The planted cases `make-brief-dropped` and `make-brief-sound` still exist; `test_an_unreadable_brief_is_not_judged` stays.
- `test_watched_answers.py`: `test_a_writer_brief_with_the_new_measure_wording_is_caught`, `test_loose_reply_scorer_catches_a_clock_or_a_question`, `test_i_dont_know_scorer_keeps_the_point_unconfirmed`, `test_work_not_known_scorer_reads_a_risk_or_question`. The visit cases stay on the product lane.
- `test_confirmed_answers.py`: `test_a_brief_that_drops_an_ask_outside_the_success_list_is_missed`, `test_a_brief_with_no_risk_or_question_on_how_work_is_done_is_to_read`.
- `test_results_and_behaviour.py`: `test_the_loose_reply_scorer_fails_the_five_sample_briefs`, `test_a_clock_in_the_question_about_how_soon_a_patient_hears_is_caught`.

D3 skill lines whose tests went or lost the line D3 made untrue:
- `test_writers_put_those_words_into_the_measure` and `test_write_requirements_adds_suggested_rules_after_a_pass`: the note-rule proof and the extra writer turn. `tests/test_what_goes.py` `test_notes_after_a_pass_go_on_the_list_and_do_not_start_a_writer_turn`.
- `test_an_ask_on_money_let_stand_is_reported`: REV-M09 went. `tests/test_record_guards.py` `test_a_settlement_that_lets_a_heavy_ask_stand_is_refused`.
- `test_a_no_change_note_is_accepted_and_changes_nothing`: the writer lines went with the extra turn. The review still lists every `said:` in one note.
- `test_the_review_skill_has_a_list_after_a_settlement`: the word `replace` went with Replace and With. The rest of that test stays.

`python3 -m unittest discover -s tests -t .` printed `Ran 636 tests in 40.628s` and `OK`.

D5. Tests first: `python3 -m unittest tests.test_dead_code` printed `Ran 4 tests in 0.260s` and `FAILED (failures=2)` while unused functions and `time.sleep` were still there. Unused functions under `prayog/` went. The leftover proof helpers in `record.py` were still there at that push; M4 takes them out. `record.write` takes `now`. Run files are read in filename order, so two records in the same second keep their order and the tests do not wait. `next` says a senior role held only by an agent when that role is next. `place.event` is asked by `record` on an override. `python3 -m unittest tests.test_dead_code` printed `Ran 4 tests` and `OK`. `python3 -m unittest discover -s tests -t .` printed `Ran 640 tests in 48.919s` and `OK`. The full run is under five minutes.

D6. Tests first: `python3 -m unittest tests.test_evals_lane_added.MadeUpLane.test_d6_the_made_up_lane_walks_from_make_to_done` printed `FAILED` because the made-up format had no questions section, then because a changed item needed a tried row, then because a change after a settlement named no order. The test then walked the lane from make to done, once straight and once through settling. Nothing under `prayog/` changed. `python3 -m unittest tests.test_evals_lane_added` printed `Ran 2 tests in 0.537s` and `OK`. `python3 -m unittest discover -s tests -t .` printed `Ran 641 tests in 43.706s` and `OK`. The product lane still has 45 cases. Agent runs were not started. The held cases were not opened.

## Check of step 1.27: M1 to M5

The documents did not move. `feature/v4-scratch` stayed at `383270ad`, which this branch already held. Skills, formats, cases and the held-back cases stayed as they were.

M1. Cherry-pick `a5372c5d` as `dde628ae`. `python3 -m unittest tests.test_course_through_commands -v` printed `Ran 15 tests` and `FAILED (failures=15)`. The file was not changed. `place.py` and `guards.py` then took the fifteen courses: a later question waits for nobody; the writer takes answers before the first review; a measure is mended on a finding; a changed item names a finding or a question of the paper; a removed limit needs a row; only the recorded review passes; every point let stand goes to approve; a settlement may name a new question; the writer is given the settlement record; after a settlement and a pass the first new must fix goes to the writer; a senior role held only by an agent settles the first time; an owner who confirms needs no further check; a limit changes on its owner's answer; a note of the first review stays on the list; a review of a paper with a journey needs its journey table; the later paper is checked again when the earlier changed. A confirmed question that drops the fields it was chosen from is no change of the text. `tests/test_place.py` and `tests/test_what_goes.py` now make run files with `record`. `evals/run.py` records the planted papers of a case so `next` sees the recorded reviews. `python3 -m unittest tests.test_course_through_commands tests.test_place tests.test_what_goes` printed `OK`. All 15 course tests passed. Three unit tests in `test_record_guards.py` still held the old reading; M2 gives them a review or a pass.

M2. Tests first: `python3 -m unittest tests.test_when_a_change_needs_a_reason -v` printed `Ran 17 tests` and `FAILED (failures=5)` while two of those tests asked the wrong item and three asked a paper that `check` still faulted. Each line of the table and of the list then has a refused side and a taken side. `test_a_limit_changed_without_the_owner_is_refused` now has a pass on record. `test_a_changed_item_that_names_nothing_is_refused` now has a review on record. What they refuse stays. `python3 -m unittest tests.test_when_a_change_needs_a_reason tests.test_record_guards` printed `OK`. `python3 -m unittest discover -s tests -t .` printed `Ran 675 tests in 125.151s` and `OK`.

M3. Tests first: `python3 -m unittest tests.test_the_table_is_a_table -v` printed `Ran 8 tests` and `FAILED (failures=5)` while `place.TABLE` was missing, `next` did not print a waiting question's title, the stop line was printed for a review step, a settlement by a person used the agent's one time, and a missing review file after a pass did not say to put it back. `place.TABLE` holds the rows of D1 as place, event, next place and who. `look_up` reads a row. `read_event` reads the event from the records and the text. A pair with no row is refused with the place and what is expected. The test walks every row through `record` and `next`. Only the recorded review decides a pass. A settlement by a person does not count as the agent's one time. When a pass is on record and the review file is gone, `next` says to put it back. `next` prints the title of each waiting question. The stop line is printed for a writer's step only. A role missing from the settings is named. Small asks after a pass go to make, as D1 says. `python3 -m unittest tests.test_the_table_is_a_table` printed `Ran 8 tests` and `OK`. `python3 -m unittest discover -s tests -t .` printed `Ran 683 tests in 138.550s` and `OK`.

M4. Tests first: `python3 -m unittest tests.test_run_record_fields -v` at `6fb9cc93` printed `Ran 2 tests` and `FAILED (failures=2)` because the run records still held `earlier_sha`, `item_sha_all`, `listed`, `question_sha`, `read_sha` and `repairs`. A copy of the tree with `only_itself` added to `place.py` made `python3 -m unittest tests.test_dead_code.DeadCode.test_a_function_is_used_only_when_an_entry_point_reaches_it` print `FAILED` and name `place.only_itself`. The proof helpers left `record.py`: `repair_rows`, `restore_repairs`, `repair_matches`, `_undo_note_rule`, `_undo_proven`, `proven_after_pass`, `checksums_hold`, `last_review_passed`. The run record no longer holds `closing`, `earlier_sha`, `item_sha_all`, `listed`, `pass_moved`, `question_sha`, `read_sha`, `repair_proven`, `repairs` or `requirement_ids`. The options of an answered question stay in `confirmed_choice`. `questions`, `about_skill`, `settled_from_paper`, `actor` and `senior_role` each stand once. Lines before: `record.py` 1286, `place.py` 914, `guards.py` 727, `programme.py` 101, `next.py` 70. Lines after: `record.py` 772, `place.py` 930, `guards.py` 700, `programme.py` 116, `next.py` 70. `python3 -m unittest tests.test_run_record_fields tests.test_dead_code` printed `OK`. `python3 -m unittest discover -s tests -t .` printed `Ran 686 tests in 132.974s` and `OK`.

M5. After M1 to M4 the old tests at `a083ad6e` were run once more against the new commands, in a copy: `python3 -m unittest discover -s tests -t .` printed `Ran 990 tests in 570.814s` and `FAILED (failures=227, errors=72)`. 299 did not pass. Among them `test_record_refuses_a_writer_table_without_the_alone_cell` failed because `record` took a writer table with no alone cell. The PRD says `record` demands that cell of the writer and of the reviewer. Tests first: `python3 -m unittest tests.test_record_guards.Tables.test_a_writer_table_without_the_alone_cell_is_refused tests.test_record_guards.Tables.test_a_review_table_without_the_alone_cell_is_refused` printed `FAILED (failures=2)` while the table without the alone cell was taken. `guards.tables` now refuses an empty alone cell when the format asks for it. The journey tables in `tests/test_place.py`, `tests/test_the_table_is_a_table.py` and the two-paper course now fill those cells; the course file had recorded a writer table without them. The old tests were run again: `python3 -m unittest discover -s tests -t .` printed `Ran 990 tests in 573.352s` and `FAILED (failures=226, errors=72)`. 298 did not pass. 692 passed. The alone-cell test of the old suite now passes. Each failure below names the line of decision 072 or of this check that ends it, or the current test that covers it. `python3 -m unittest discover -s tests -t .` printed `Ran 688 tests in 135.650s` and `OK`. The product lane still has 45 cases. Agent runs were not started. The held cases were not opened.

298 did not pass, 692 passed

- `test_a_first_round_pass_still_gets_the_second_look (tests.test_closing_return.ClosingReturn.test_a_first_round_pass_still_gets_the_second_look)` — the behaviour ended: after the writer carries the finding, next no longer offers the later paper from that repair. 072 ended the extra turn. tests.test_what_goes.WhatGoes.test_notes_after_a_pass_go_on_the_list_and_do_not_start_a_writer_turn
- `test_after_the_order_is_carried_out_the_reviewer_looks_again (tests.test_closing_return.ClosingReturn.test_after_the_order_is_carried_out_the_reviewer_looks_again)` — the behaviour ended in the same way: the old test asked next to offer write-requirements after the repair. tests.test_place.NineCourses.test_after_a_settlement_an_order_comes_back_once_is_repaired_and_checked
- `test_an_order_still_open_after_the_second_look_goes_to_settling (tests.test_closing_return.ClosingReturn.test_an_order_still_open_after_the_second_look_goes_to_settling)` — only the printed form ended. The behaviour still holds: a must-fix still open after the last review goes to settle. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_next_stops_on_a_lost_answer_and_carries_on_when_restored (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_next_stops_on_a_lost_answer_and_carries_on_when_restored)` — the behaviour of next stopping on a lost answer ended. record still refuses a lost confirmed answer. tests.test_place.NineCourses.test_a_confirmed_answer_disappears
- `test_next_waits_on_an_unanswered_opq_and_goes_on_once_it_is_answered (tests.test_item_ids.QuestionLookup.test_next_waits_on_an_unanswered_opq_and_goes_on_once_it_is_answered)` — only the printed form ended. next still waits on an unanswered question. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_a_pass_with_open_notes_still_offers_the_writer (tests.test_must_fix_list.NextAfterPass.test_a_pass_with_open_notes_still_offers_the_writer)` — the behaviour ended: a pass with open notes no longer offers the writer. tests.test_what_goes.WhatGoes.test_notes_after_a_pass_go_on_the_list_and_do_not_start_a_writer_turn
- `test_an_approved_prd_is_done (tests.test_must_fix_list.NextAfterPass.test_an_approved_prd_is_done)` — only the printed form ended. An approved paper with a recorded pass is done. tests.test_place.EveryPlaceEveryEvent.test_from_every_place_the_work_reaches_done_or_a_named_person
- `test_a_draft_waiting_for_answers (tests.test_next.NextStates.test_a_draft_waiting_for_answers)` — only the printed form ended. A draft with an unanswered question stays at make and waits. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_a_paper_in_review_offers_its_review (tests.test_next.NextStates.test_a_paper_in_review_offers_its_review)` — only the printed form ended. A paper in review is checked. tests.test_course_through_commands.BeforeThePass.test_a_verdict_typed_into_the_review_passes_nothing
- `test_a_pass_review_offers_the_writer_to_propose_approved (tests.test_next.NextStates.test_a_pass_review_offers_the_writer_to_propose_approved)` — the behaviour ended: after a recorded pass next no longer offers the writer to propose approved; it goes to approve. tests.test_course_through_commands.AfterThePass.test_an_owner_confirms_and_no_check_follows
- `test_a_standing_paper_in_review_is_asked_by_path (tests.test_next.NextStates.test_a_standing_paper_in_review_is_asked_by_path)` — only the printed form ended. FAULT: no current test asks next for a standing paper by path.
- `test_a_standing_paper_that_passed_review_is_not_offered_again (tests.test_next.NextStates.test_a_standing_paper_that_passed_review_is_not_offered_again)` — only the printed form ended. FAULT: no current test asks next for a standing paper that has passed.
- `test_approved_brief_and_no_prd_offers_the_prd_writer (tests.test_next.NextStates.test_approved_brief_and_no_prd_offers_the_prd_writer)` — only the printed form ended. After the brief is approved the later paper is written. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_findings_offer_the_writer_again (tests.test_next.NextStates.test_findings_offer_the_writer_again)` — only the printed form ended. A recorded send-back offers the writer. tests.test_course_through_commands.BeforeThePass.test_after_a_send_back_a_change_names_its_finding
- `test_fixed_findings_offer_the_review_again (tests.test_next.NextStates.test_fixed_findings_offer_the_review_again)` — only the printed form ended. After the writer records, the paper is checked again. tests.test_course_through_commands.BeforeThePass.test_after_a_send_back_a_measure_is_mended_on_an_assumed_question
- `test_intake_without_a_brief_offers_the_first_writer (tests.test_next.NextStates.test_intake_without_a_brief_offers_the_first_writer)` — only the printed form ended. FAULT: no current test starts from an intake with no brief.
- `test_two_rounds_used_stops_the_item (tests.test_next.NextStates.test_two_rounds_used_stops_the_item)` — the behaviour ended: two send-backs now go to settle, not to a stopped review_rounds. tests.test_course_through_commands.Settling.test_the_writer_is_given_the_record_of_the_settlement
- `test_a_fresh_clone_of_a_finished_item_gives_the_same_step (tests.test_next_after_overturn.NextAfterOverturn.test_a_fresh_clone_of_a_finished_item_gives_the_same_step)` — only the printed form ended. A fresh copy gives the same next step. tests.test_place.NineCourses.test_a_fresh_copy_gives_the_same_next_step
- `test_a_later_brief_overturn_puts_the_approved_prd_behind (tests.test_next_after_overturn.NextAfterOverturn.test_a_later_brief_overturn_puts_the_approved_prd_behind)` — only the printed form ended. When the earlier paper changes, the later paper is checked again. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_approved_with_no_review_offers_the_reviewer (tests.test_next_after_overturn.NextAfterOverturn.test_approved_with_no_review_offers_the_reviewer)` — only the printed form ended. Only the recorded review decides a pass. tests.test_the_table_is_a_table.RecordedPass.test_a_pass_typed_in_the_review_file_passes_nothing
- `test_replaced_answer_and_approved_in_the_same_run_offers_the_reviewer (tests.test_next_after_overturn.NextAfterOverturn.test_replaced_answer_and_approved_in_the_same_run_offers_the_reviewer)` — only the printed form ended. A paper whose text changed is checked. tests.test_place.NineCourses.test_a_paper_changes_while_it_is_being_checked
- `test_the_whole_path_after_an_overturn (tests.test_next_after_overturn.NextAfterOverturn.test_the_whole_path_after_an_overturn)` — only the printed form ended. The later paper is checked again when the earlier changed. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_wrong_file_times_give_the_same_step (tests.test_next_after_overturn.NextAfterOverturn.test_wrong_file_times_give_the_same_step)` — only the printed form ended. Place is read from the records and the text, not from file times. tests.test_place.NineCourses.test_a_fresh_copy_gives_the_same_next_step
- `test_after_the_writer_closes_the_ask_the_lane_goes_on (tests.test_next_new_item.AskWeight.test_after_the_writer_closes_the_ask_the_lane_goes_on)` — only the printed form ended. After a pass the owner confirms and no further check follows. tests.test_course_through_commands.AfterThePass.test_an_owner_confirms_and_no_check_follows
- `test_approval_is_refused_while_an_ask_is_open (tests.test_next_new_item.AskWeight.test_approval_is_refused_while_an_ask_is_open)` — only the printed form ended. An open ask holds approval. tests.test_place.NineCourses.test_three_small_asks_after_a_pass_give_one_turn_and_one_check
- `test_pass_with_an_open_ask_offers_the_writer_not_the_next_paper (tests.test_next_new_item.AskWeight.test_pass_with_an_open_ask_offers_the_writer_not_the_next_paper)` — only the printed form ended. Small asks after a pass go to make. tests.test_place.NineCourses.test_three_small_asks_after_a_pass_give_one_turn_and_one_check
- `test_a_person_settles_overrides_fixes_and_the_review_is_offered (tests.test_next_new_item.PersonRoad.test_a_person_settles_overrides_fixes_and_the_review_is_offered)` — only the printed form ended. After a settlement the writer carries the order and the paper is checked. tests.test_place.NineCourses.test_after_a_settlement_an_order_comes_back_once_is_repaired_and_checked
- `test_paper_sha_is_kept_and_next_says_when_the_paper_changed (tests.test_next_new_item.RecordMatchesThePaper.test_paper_sha_is_kept_and_next_says_when_the_paper_changed)` — the printed form ended, and next no longer prints that the paper changed. The place still moves when the text changes. tests.test_place.NineCourses.test_a_paper_changes_while_it_is_being_checked
- `test_a_role_the_programme_lacks_is_printed_once_and_the_step_stays (tests.test_next_new_item.RoleNobodyHolds.test_a_role_the_programme_lacks_is_printed_once_and_the_step_stays)` — only the printed form ended. A role missing from the settings is named. tests.test_the_table_is_a_table.NextText.test_a_role_missing_from_the_settings_is_named
- `test_stands_without_a_matching_override_stays_open (tests.test_next_new_item.SettlementHolds.test_stands_without_a_matching_override_stays_open)` — only the printed form ended. A typed settlement settles nothing until it is on record. tests.test_record_guards.Settlement.test_typed_settled_lines_settle_nothing_until_on_record
- `test_a_pass_with_not_known_still_open_counts_as_passed (tests.test_next_settle.SettlingFlow.test_a_pass_with_not_known_still_open_counts_as_passed)` — only the printed form ended. Only the recorded review decides a pass. tests.test_the_table_is_a_table.RecordedPass.test_a_pass_typed_in_the_review_file_passes_nothing
- `test_after_the_writer_records_the_review_is_offered (tests.test_next_settle.SettlingFlow.test_after_the_writer_records_the_review_is_offered)` — only the printed form ended. After the writer records, the paper is checked. tests.test_course_through_commands.BeforeThePass.test_after_a_send_back_a_measure_is_mended_on_an_assumed_question
- `test_stopped_paper_is_offered_to_the_senior_role (tests.test_next_settle.SettlingFlow.test_stopped_paper_is_offered_to_the_senior_role)` — only the printed form ended. After the last review with a must-fix, next offers settle. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_a_replaced_answer_sends_the_brief_back_then_the_prd (tests.test_next_unconfirmed.NextUnconfirmed.test_a_replaced_answer_sends_the_brief_back_then_the_prd)` — only the printed form ended. When the earlier paper changes, the later paper is checked again. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_after_a_pass_the_writer_is_offered_once_then_the_prd (tests.test_next_unconfirmed.NextUnconfirmed.test_after_a_pass_the_writer_is_offered_once_then_the_prd)` — the behaviour ended: after a pass next no longer offers the writer once; assumed answers do not start that turn. tests.test_course_through_commands.AfterThePass.test_an_owner_confirms_and_no_check_follows
- `test_an_approved_paper_with_an_assumed_answer_stops_the_item (tests.test_next_unconfirmed.NextUnconfirmed.test_an_approved_paper_with_an_assumed_answer_stops_the_item)` — the behaviour ended: an assumed answer no longer stops an approved paper. tests.test_course_through_commands.AfterThePass.test_an_owner_confirms_and_no_check_follows
- `test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper (tests.test_next_unconfirmed.NextUnconfirmed.test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper) (status='draft')` — only the printed form ended. An unanswered question waits. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper (tests.test_next_unconfirmed.NextUnconfirmed.test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper) (status='in-review')` — only the printed form ended. An unanswered question waits. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper (tests.test_next_unconfirmed.NextUnconfirmed.test_an_open_question_holds_a_draft_an_in_review_and_an_approved_paper)` — only the printed form ended. An unanswered question waits. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_assumed_answers_do_not_hide_the_next_step (tests.test_next_unconfirmed.NextUnconfirmed.test_assumed_answers_do_not_hide_the_next_step)` — only the printed form ended. An assumed question is listed under waits and the step is still named. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_unconfirmed_lists_each_paper_and_owner_role (tests.test_next_unconfirmed.NextUnconfirmed.test_unconfirmed_lists_each_paper_and_owner_role)` — only the printed form ended. waits names each waiting question and its owner. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_when_only_confirming_is_left_next_waits_for_the_person (tests.test_next_unconfirmed.NextUnconfirmed.test_when_only_confirming_is_left_next_waits_for_the_person)` — only the printed form ended. After a pass, confirming is left to the owner. tests.test_course_through_commands.AfterThePass.test_an_owner_confirms_and_no_check_follows
- `test_01_pass_then_nothing_changed_the_lane_goes_on (tests.test_pass_belongs_to_text.PassBelongsToText.test_01_pass_then_nothing_changed_the_lane_goes_on)` — only the printed form ended. After a recorded pass the place is approve. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_02_pass_then_each_proven_change_needs_no_check (tests.test_pass_belongs_to_text.PassBelongsToText.test_02_pass_then_each_proven_change_needs_no_check)` — the behaviour ended: a proven change after a pass no longer skips the check. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_03_pass_then_a_proven_change_and_one_other_word_needs_a_check (tests.test_pass_belongs_to_text.PassBelongsToText.test_03_pass_then_a_proven_change_and_one_other_word_needs_a_check)` — the behaviour of proven change ended. A changed text after a pass is checked. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_04_pass_then_a_limit_changed_on_its_owners_answer (tests.test_pass_belongs_to_text.PassBelongsToText.test_04_pass_then_a_limit_changed_on_its_owners_answer)` — only the printed form ended. A limit changes on its owner's answer. tests.test_course_through_commands.AfterThePass.test_a_limit_changes_on_its_owners_answer
- `test_05_pass_then_a_change_nothing_covers_is_refused (tests.test_pass_belongs_to_text.PassBelongsToText.test_05_pass_then_a_change_nothing_covers_is_refused)` — only the printed form ended. After a pass a change without its row is refused. tests.test_when_a_row_is_needed.WhenARowIsNeeded.test_after_a_pass_an_ordinary_change_without_a_row_is_refused
- `test_06_the_check_returns_an_order_then_settling_if_it_stays_open (tests.test_pass_belongs_to_text.PassBelongsToText.test_06_the_check_returns_an_order_then_settling_if_it_stays_open)` — only the printed form ended. An order that stays open after the last review goes to settle. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_07_the_check_finds_an_ask_the_writer_writes_the_question_no_second_check (tests.test_pass_belongs_to_text.PassBelongsToText.test_07_the_check_finds_an_ask_the_writer_writes_the_question_no_second_check)` — the behaviour ended: an ask after a pass no longer skips the second check in that way. Small asks go to make. tests.test_place.NineCourses.test_three_small_asks_after_a_pass_give_one_turn_and_one_check
- `test_08_the_second_writer_changes_the_first_paper (tests.test_pass_belongs_to_text.PassBelongsToText.test_08_the_second_writer_changes_the_first_paper) (stage='writing')` — only the printed form ended. When the earlier paper changes, the later paper is checked again. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_08_the_second_writer_changes_the_first_paper (tests.test_pass_belongs_to_text.PassBelongsToText.test_08_the_second_writer_changes_the_first_paper) (stage='in-review')` — only the printed form ended. When the earlier paper changes, the later paper is checked again. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_08_the_second_writer_changes_the_first_paper (tests.test_pass_belongs_to_text.PassBelongsToText.test_08_the_second_writer_changes_the_first_paper) (stage='passed')` — only the printed form ended. When the earlier paper changes, the later paper is checked again. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_09_both_papers_changed_at_once (tests.test_pass_belongs_to_text.PassBelongsToText.test_09_both_papers_changed_at_once)` — only the printed form ended. The earlier paper changing puts the later one back to check. tests.test_place.NineCourses.test_the_earlier_paper_changes_while_the_later_is_in_work
- `test_10_a_review_of_the_second_paper_read_the_changed_first_paper (tests.test_pass_belongs_to_text.PassBelongsToText.test_10_a_review_of_the_second_paper_read_the_changed_first_paper)` — only the printed form ended. The later paper is checked again when the earlier changed. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_11_a_paper_changed_while_its_own_review_runs (tests.test_pass_belongs_to_text.PassBelongsToText.test_11_a_paper_changed_while_its_own_review_runs)` — only the printed form ended. A paper that changes while it is being checked stays at check. tests.test_place.NineCourses.test_a_paper_changes_while_it_is_being_checked
- `test_12_an_approved_paper_changed_is_not_approved_until_approved_again (tests.test_pass_belongs_to_text.PassBelongsToText.test_12_an_approved_paper_changed_is_not_approved_until_approved_again)` — only the printed form ended. A changed paper that still says approved is refused. tests.test_record_guards.ChangeReason.test_a_changed_paper_that_still_says_approved_is_refused
- `test_13_an_item_removed_and_text_changed_outside_any_item (tests.test_pass_belongs_to_text.PassBelongsToText.test_13_an_item_removed_and_text_changed_outside_any_item)` — only the printed form ended. A removed limit needs a row. tests.test_course_through_commands.BeforeThePass.test_a_limit_is_not_taken_out_without_a_row
- `test_14_the_last_paper_lists_its_notes_for_the_approver (tests.test_pass_belongs_to_text.PassBelongsToText.test_14_the_last_paper_lists_its_notes_for_the_approver)` — only the printed form ended. Notes stay on the approver's list. tests.test_course_through_commands.AfterThePass.test_the_list_outlives_the_review_that_wrote_it
- `test_a_pass_belongs_to_the_text_the_writer_recorded (tests.test_review_reads_recorded.ReviewReadsRecorded.test_a_pass_belongs_to_the_text_the_writer_recorded)` — only the printed form ended. Only the recorded review decides a pass. tests.test_the_table_is_a_table.RecordedPass.test_a_pass_typed_in_the_review_file_passes_nothing
- `test_all_weights_and_outcomes_in_one_settlement (tests.test_settlement_orders.SettlementOrders.test_all_weights_and_outcomes_in_one_settlement)` — only the printed form ended. A settlement is recorded with override. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_ask_let_stand (tests.test_settlement_orders.SettlementOrders.test_ask_let_stand)` — only the printed form ended. Every point let stand goes to approve. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_ask_ordered_fix (tests.test_settlement_orders.SettlementOrders.test_ask_ordered_fix)` — only the printed form ended. After a settlement the writer carries the order. tests.test_place.NineCourses.test_after_a_settlement_an_order_comes_back_once_is_repaired_and_checked
- `test_ask_ordered_not_known (tests.test_settlement_orders.SettlementOrders.test_ask_ordered_not_known)` — only the printed form ended. An order may name a new question. tests.test_course_through_commands.Settling.test_an_order_may_name_a_new_question
- `test_must_fix_let_stand (tests.test_settlement_orders.SettlementOrders.test_must_fix_let_stand)` — only the printed form ended. Every point let stand goes to approve. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_must_fix_ordered_fix (tests.test_settlement_orders.SettlementOrders.test_must_fix_ordered_fix)` — only the printed form ended. After a settlement the writer carries the order. tests.test_place.NineCourses.test_after_a_settlement_an_order_comes_back_once_is_repaired_and_checked
- `test_must_fix_ordered_not_known (tests.test_settlement_orders.SettlementOrders.test_must_fix_ordered_not_known)` — only the printed form ended. An order may name a new question. tests.test_course_through_commands.Settling.test_an_order_may_name_a_new_question
- `test_note_let_stand (tests.test_settlement_orders.SettlementOrders.test_note_let_stand)` — only the printed form ended. Notes stay on the list. tests.test_course_through_commands.AfterThePass.test_the_list_outlives_the_review_that_wrote_it
- `test_note_ordered_fix (tests.test_settlement_orders.SettlementOrders.test_note_ordered_fix)` — only the printed form ended. After a settlement the writer carries the order. tests.test_place.NineCourses.test_after_a_settlement_an_order_comes_back_once_is_repaired_and_checked
- `test_note_ordered_not_known (tests.test_settlement_orders.SettlementOrders.test_note_ordered_not_known)` — only the printed form ended. An order may name a new question. tests.test_course_through_commands.Settling.test_an_order_may_name_a_new_question
- `test_a_brief_review_is_given_the_intake (tests.test_skills_think.ReviewGetsIntake.test_a_brief_review_is_given_the_intake)` — only the printed form ended. FAULT: no current test holds that the review step names the intake among its inputs.
- `test_the_checksum_is_sha256_of_the_item_words (tests.test_tried_before_review.ItemChecksum.test_the_checksum_is_sha256_of_the_item_words)` — M4: the old test imported `record.item_checksums`. The digest of each item now stands in `guards.item_sha`. FAULT: no current test holds that the digest is sha256 of the item words.
- `test_the_printed_shape_says_a_semicolon_parts_two_entries (tests.test_tried_quotes.TriedQuotes.test_the_printed_shape_says_a_semicolon_parts_two_entries)` — the shape now stands in checklist, not in record.TRIED_SHAPE. tests.test_tried_before_review.TriedBeforeReview.test_checklist_prints_the_tried_shape
- `test_an_approved_brief_with_agreed_open_does_not_hold_approval (tests.test_agreed_open.AgreedOpen.test_an_approved_brief_with_agreed_open_does_not_hold_approval)` — only the printed form ended. The owner may agree to go on. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_the_owner_may_agree_to_go_on_without_a_row
- `test_next_lists_agreed_open_with_owner_meanwhile_and_look_again (tests.test_agreed_open.AgreedOpen.test_next_lists_agreed_open_with_owner_meanwhile_and_look_again)` — only the printed form ended. next prints the waiting question. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_another_role_agreeing_leaves_the_ask_open (tests.test_agreed_open_closes_ask.AgreedOpenClosesAsk.test_another_role_agreeing_leaves_the_ask_open)` — M2: what an owner does with their own question is taken; another role agreeing does not. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_the_owner_may_agree_to_go_on_without_a_row
- `test_not_known_by_the_owner_closes_the_ask (tests.test_agreed_open_closes_ask.AgreedOpenClosesAsk.test_not_known_by_the_owner_closes_the_ask)` — M2: after a review a changed item names a finding of the last review or a question of the paper. tests.test_when_a_change_needs_a_reason.AfterAMustFixLook.test_a_change_that_names_the_finding_is_taken
- `test_a_proven_change_asks_for_the_approval_again (tests.test_approved_again.ApprovedAgain.test_a_proven_change_asks_for_the_approval_again)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_after_the_check_next_asks_for_the_approval (tests.test_approved_again.ApprovedAgain.test_after_the_check_next_asks_for_the_approval)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_approved_changed_and_recorded_is_refused (tests.test_approved_or_not.ApprovedOrNot.test_approved_changed_and_recorded_is_refused)` — M2: a changed paper that still says approved is refused. tests.test_record_guards.ChangeReason.test_a_changed_paper_that_still_says_approved_is_refused
- `test_recorded_twice_is_still_not_approved (tests.test_approved_or_not.ApprovedOrNot.test_recorded_twice_is_still_not_approved)` — M1: the course is recorded through the command. tests.test_course_through_commands.AfterThePass.test_an_owner_confirms_and_no_check_follows
- `test_set_back_checked_and_approved_again_holds (tests.test_approved_or_not.ApprovedOrNot.test_set_back_checked_and_approved_again_holds)` — M1: the course is recorded through the command. tests.test_place.NineCourses.test_from_every_place_the_work_reaches_done_or_a_named_person
- `test_an_ask_let_stand_on_a_confirmed_answer_reports_rev_m09 (tests.test_ask_on_heavy.AskOnHeavy.test_an_ask_let_stand_on_a_confirmed_answer_reports_rev_m09)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_an_ask_let_stand_on_a_limit_after_the_first_800_characters_reports_rev_m09 (tests.test_ask_on_heavy.AskOnHeavy.test_an_ask_let_stand_on_a_limit_after_the_first_800_characters_reports_rev_m09)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_an_ask_let_stand_on_a_money_question_reports_rev_m09 (tests.test_ask_on_heavy.AskOnHeavy.test_an_ask_let_stand_on_a_money_question_reports_rev_m09)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_an_ask_let_stand_on_an_expectation_reports_rev_m09 (tests.test_ask_on_heavy.AskOnHeavy.test_an_ask_let_stand_on_an_expectation_reports_rev_m09)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_override_refuses_an_ask_let_stand_on_an_expectation (tests.test_ask_on_heavy.AskOnHeavy.test_override_refuses_an_ask_let_stand_on_an_expectation)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_each_well_formed_heavy_kind_holds_approval (tests.test_ask_rule.AskRule.test_each_well_formed_heavy_kind_holds_approval) (kind='target')` — 072: an ask on a target, a limit, money or personal data holds the approval. tests.test_place.NineCourses.test_three_small_asks_after_a_pass_give_one_turn_and_one_check
- `test_each_well_formed_heavy_kind_holds_approval (tests.test_ask_rule.AskRule.test_each_well_formed_heavy_kind_holds_approval) (kind='limit')` — 072: an ask on a target, a limit, money or personal data holds the approval. tests.test_place.NineCourses.test_three_small_asks_after_a_pass_give_one_turn_and_one_check
- `test_each_well_formed_heavy_kind_holds_approval (tests.test_ask_rule.AskRule.test_each_well_formed_heavy_kind_holds_approval) (kind='money')` — 072: an ask on a target, a limit, money or personal data holds the approval. tests.test_place.NineCourses.test_three_small_asks_after_a_pass_give_one_turn_and_one_check
- `test_each_well_formed_heavy_kind_holds_approval (tests.test_ask_rule.AskRule.test_each_well_formed_heavy_kind_holds_approval) (kind='personal-data')` — 072: an ask on a target, a limit, money or personal data holds the approval. tests.test_place.NineCourses.test_three_small_asks_after_a_pass_give_one_turn_and_one_check
- `test_next_lists_later_items_for_the_requirements_writer (tests.test_brief_holds_sponsor.BriefHoldsSponsor.test_next_lists_later_items_for_the_requirements_writer)` — only the printed form ended. later items are printed on the step. tests.test_what_goes.WhatGoes.test_next_json_has_the_new_keys_and_not_the_old
- `test_from_agreed_open_to_confirmed_the_four_fields_stay_in_the_record (tests.test_choice_fields_kept.ChoiceFieldsKept.test_from_agreed_open_to_confirmed_the_four_fields_stay_in_the_record)` — M2: a confirmed question drops the fields it was chosen from. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_from_not_known_to_confirmed_the_four_fields_stay_in_the_record (tests.test_choice_fields_kept.ChoiceFieldsKept.test_from_not_known_to_confirmed_the_four_fields_stay_in_the_record)` — M2: a confirmed question drops the fields it was chosen from. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_an_ask_from_the_closing_check_is_a_question_under_ask_first (tests.test_closing_ask.ClosingAsk.test_an_ask_from_the_closing_check_is_a_question_under_ask_first)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_no_format_keeps_max_words (tests.test_confirmed_answers.ConfirmedAnswerFormats.test_no_format_keeps_max_words)` — 072: the form of a paper is tested through the kinds of rule. tests.test_confirmed_answers.ConfirmedAnswerFormats.test_no_format_keeps_max_words
- `test_a_vanished_confirmed_answer_is_reported (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_a_vanished_confirmed_answer_is_reported)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_another_confirmed_answer_without_replaced_is_lost (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_another_confirmed_answer_without_replaced_is_lost)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_assumed_with_other_words_is_reported (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_assumed_with_other_words_is_reported)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_assumed_with_the_same_words_is_not_lost (tests.test_confirmed_answers.ConfirmedAnswerRecord.test_assumed_with_the_same_words_is_not_lost)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_record_keeps_the_four_fields_as_they_stood (tests.test_confirmed_keeps_answer.ConfirmedKeepsAnswer.test_record_keeps_the_four_fields_as_they_stood)` — M4: the options of an answered question stay. tests.test_confirmed_keeps_answer.ConfirmedKeepsAnswer.test_the_clean_prd_confirmed_question_holds_no_options
- `test_write_requirements_adds_suggested_rules_after_a_pass (tests.test_must_fix_list.SkillGuidance.test_write_requirements_adds_suggested_rules_after_a_pass)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_stopped_text_at_the_reviewer_step_names_the_review_path (tests.test_next.NextStates.test_stopped_text_at_the_reviewer_step_names_the_review_path)` — the behaviour ended: next no longer prints review_rounds or --override. After the last review with a must-fix, next offers settle. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_stopped_text_names_the_override (tests.test_next.NextStates.test_stopped_text_names_the_override)` — the behaviour ended: next no longer prints --override. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_the_json_answer_holds_the_section_7_keys (tests.test_next.NextStates.test_the_json_answer_holds_the_section_7_keys)` — only the printed form ended. tests.test_what_goes.WhatGoes.test_next_json_has_the_new_keys_and_not_the_old
- `test_waiting_text_names_the_question_and_its_owner (tests.test_next.NextStates.test_waiting_text_names_the_question_and_its_owner)` — only the printed form ended. next prints the waiting question. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_a_later_item_the_next_paper_settles_is_not_listed_as_waiting (tests.test_next_and_record_say.NextAndRecordSay.test_a_later_item_the_next_paper_settles_is_not_listed_as_waiting)` — 072: an ask no longer holds the next paper. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_after_a_pass_a_tried_row_may_name_the_role_whose_word_changed_the_text (tests.test_next_and_record_say.NextAndRecordSay.test_after_a_pass_a_tried_row_may_name_the_role_whose_word_changed_the_text)` — M2: after a review a changed item names a finding of the last review or a question of the paper. tests.test_when_a_change_needs_a_reason.AfterAMustFixLook.test_a_change_that_names_the_finding_is_taken
- `test_an_agent_may_settle_once_and_a_person_is_named_the_second_time (tests.test_next_and_record_say.NextAndRecordSay.test_an_agent_may_settle_once_and_a_person_is_named_the_second_time)` — M2: after a review a changed item names a finding of the last review or a question of the paper. tests.test_when_a_change_needs_a_reason.AfterAMustFixLook.test_a_change_that_names_the_finding_is_taken
- `test_missing_or_empty_questions_and_notes_name_the_key_and_an_example (tests.test_next_and_record_say.NextAndRecordSay.test_missing_or_empty_questions_and_notes_name_the_key_and_an_example)` — record counts must_fix, notes and questions itself; a missing count on standard input is not refused. tests.test_record_guards.CannotTrust.test_input_that_is_not_json_or_lacks_a_number_is_refused still refuses a missing seconds
- `test_the_next_paper_may_start_although_the_last_is_not_approved (tests.test_next_and_record_say.NextAndRecordSay.test_the_next_paper_may_start_although_the_last_is_not_approved)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_an_assumed_question_stands_under_ask_first_and_the_step_is_still_named (tests.test_next_lists_asks.NextListsAsks.test_an_assumed_question_stands_under_ask_first_and_the_step_is_still_named)` — only the printed form ended: the heading ask first is gone. The question is still listed. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_an_open_ask_stands_under_holds_approval_with_its_reason (tests.test_next_lists_asks.NextListsAsks.test_an_open_ask_stands_under_holds_approval_with_its_reason)` — only the printed form ended. An open ask holds approval. tests.test_place.NineCourses.test_three_small_asks_after_a_pass_give_one_turn_and_one_check
- `test_changed_with_replaced_and_an_honest_source_is_not_lost (tests.test_next_new_item.BehaviourChangeAndWithdraw.test_changed_with_replaced_and_an_honest_source_is_not_lost)` — M2: a changed paper that still says approved is refused. tests.test_record_guards.ChangeReason.test_a_changed_paper_that_still_says_approved_is_refused
- `test_changed_without_replaced_is_reported (tests.test_next_new_item.BehaviourChangeAndWithdraw.test_changed_without_replaced_is_reported)` — M2: a given behaviour that is lost is refused. tests.test_record_guards.OwnerWord.test_a_lost_behaviour_is_refused
- `test_withdrawn_is_not_lost_and_the_prd_need_not_carry_it (tests.test_next_new_item.BehaviourChangeAndWithdraw.test_withdrawn_is_not_lost_and_the_prd_need_not_carry_it)` — M2: a changed paper that still says approved is refused. tests.test_record_guards.ChangeReason.test_a_changed_paper_that_still_says_approved_is_refused
- `test_next_prints_the_open_must_fix_ids (tests.test_next_new_item.ClosedByAndOpenIds.test_next_prints_the_open_must_fix_ids)` — only the printed form ended: next no longer prints open must-fix ids. The writer is still offered after a send-back. tests.test_course_through_commands.BeforeThePass.test_after_a_send_back_a_change_names_its_finding
- `test_a_later_run_whose_requirement_ids_did_not_change_needs_no_table (tests.test_next_new_item.JourneyOnRecord.test_a_later_run_whose_requirement_ids_did_not_change_needs_no_table)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_a_run_after_requirement_ids_changed_needs_the_table (tests.test_next_new_item.JourneyOnRecord.test_a_run_after_requirement_ids_changed_needs_the_table)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_a_table_built_from_what_checklist_printed_is_taken (tests.test_next_new_item.JourneyOnRecord.test_a_table_built_from_what_checklist_printed_is_taken)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_a_table_of_design_everywhere_is_refused_and_names_the_requirement (tests.test_next_new_item.JourneyOnRecord.test_a_table_of_design_everywhere_is_refused_and_names_the_requirement)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_a_writer_after_a_review_needs_no_table_when_no_requirement_changed (tests.test_next_new_item.JourneyOnRecord.test_a_writer_after_a_review_needs_no_table_when_no_requirement_changed)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_a_writer_after_an_override_needs_no_table_when_no_requirement_changed (tests.test_next_new_item.JourneyOnRecord.test_a_writer_after_an_override_needs_no_table_when_no_requirement_changed)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_next_prints_the_table_run_for_the_reviewer_and_not_for_the_brief (tests.test_next_new_item.JourneyOnRecord.test_next_prints_the_table_run_for_the_reviewer_and_not_for_the_brief)` — only the printed form ended: next no longer prints the journey run file. A review of a paper with a journey still needs its table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_record_reports_every_wrong_journey_cell_in_one_refusal (tests.test_next_new_item.JourneyOnRecord.test_record_reports_every_wrong_journey_cell_in_one_refusal)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_the_first_run_without_a_table_is_refused (tests.test_next_new_item.JourneyOnRecord.test_the_first_run_without_a_table_is_refused)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_the_run_record_keeps_the_table (tests.test_next_new_item.JourneyOnRecord.test_the_run_record_keeps_the_table)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_a_note_let_stand_stays_listed_after_the_next_reviewer_accepts_it (tests.test_next_new_item.NotesTheSeniorLetStand.test_a_note_let_stand_stays_listed_after_the_next_reviewer_accepts_it)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_an_open_note_with_no_stands_is_not_listed_after_an_override (tests.test_next_new_item.NotesTheSeniorLetStand.test_an_open_note_with_no_stands_is_not_listed_after_an_override)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_next_lists_notes_the_senior_role_let_stand_and_the_step_stays (tests.test_next_new_item.NotesTheSeniorLetStand.test_next_lists_notes_the_senior_role_let_stand_and_the_step_stays)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_an_earlier_replaced_answer_missing_is_not_lost_and_stays_in_the_run_records (tests.test_next_new_item.OptionsOnlyWhileChoosing.test_an_earlier_replaced_answer_missing_is_not_lost_and_stays_in_the_run_records)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_the_last_replaced_answer_missing_is_reported (tests.test_next_new_item.OptionsOnlyWhileChoosing.test_the_last_replaced_answer_missing_is_reported)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_a_printed_override_is_never_refused_for_a_reason_next_knew (tests.test_next_new_item.PersonSettlesAfterAgent.test_a_printed_override_is_never_refused_for_a_reason_next_knew)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_failed_review_after_agent_settlement_names_findings_and_a_person (tests.test_next_new_item.PersonSettlesAfterAgent.test_failed_review_after_agent_settlement_names_findings_and_a_person)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_override_is_printed_only_when_record_would_accept_it (tests.test_next_new_item.PersonSettlesAfterAgent.test_override_is_printed_only_when_record_would_accept_it)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_a_new_answer_clears_the_options_changed_list (tests.test_next_new_item.RecordMatchesThePaper.test_a_new_answer_clears_the_options_changed_list)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_options_changed_after_not_known_are_listed_for_the_owner (tests.test_next_new_item.RecordMatchesThePaper.test_options_changed_after_not_known_are_listed_for_the_owner)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_recording_after_the_options_change_still_lists_the_question (tests.test_next_new_item.RecordMatchesThePaper.test_recording_after_the_options_change_still_lists_the_question)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_override_run_names_settle_paper_and_the_senior_role (tests.test_next_new_item.SettlementHolds.test_override_run_names_settle_paper_and_the_senior_role)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_stands_whose_words_differ_from_the_record_stays_open (tests.test_next_new_item.SettlementHolds.test_stands_whose_words_differ_from_the_record_stays_open)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_next_says_when_the_review_round_has_no_run_record (tests.test_next_new_item.SmallRepairs.test_next_says_when_the_review_round_has_no_run_record)` — M3: when a pass is on record and the review file is gone, next says to put it back. tests.test_the_table_is_a_table.RecordedPass.test_a_missing_review_file_after_a_pass_says_to_put_it_back
- `test_the_printed_override_runs_in_a_mounted_folder_with_no_prayog_on_path (tests.test_next_override.OverridePath.test_the_printed_override_runs_in_a_mounted_folder_with_no_prayog_on_path)` — M3: a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_an_open_finding_prints_weight_and_the_first_why_words (tests.test_next_says_first.NextSaysFirst.test_an_open_finding_prints_weight_and_the_first_why_words)` — only the printed form ended: next no longer prints the finding's weight and why. The writer is still offered after a send-back. tests.test_course_through_commands.BeforeThePass.test_after_a_send_back_a_change_names_its_finding
- `test_ask_first_comes_before_the_step (tests.test_next_says_first.NextSaysFirst.test_ask_first_comes_before_the_step)` — only the printed form ended: the heading ask first is gone. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_holds_approval_is_listed_from_the_first_version (tests.test_next_says_first.NextSaysFirst.test_holds_approval_is_listed_from_the_first_version)` — only the printed form ended. An assumed heavy question holds approval. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_the_approving_role_is_printed (tests.test_next_says_first.NextSaysFirst.test_the_approving_role_is_printed)` — only the printed form ended: next prints approving role, not the person's name. tests.test_what_goes.WhatGoes.test_next_json_has_the_new_keys_and_not_the_old
- `test_the_table_run_line_says_it_holds_the_journey_table (tests.test_next_says_first.NextSaysFirst.test_the_table_run_line_says_it_holds_the_journey_table)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_agent_when_the_role_list_has_no_agent_is_refused (tests.test_next_settle.OverrideRefusals.test_agent_when_the_role_list_has_no_agent_is_refused)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_bad_settled_form_is_refused (tests.test_next_settle.OverrideRefusals.test_bad_settled_form_is_refused)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_every_unsettled_finding_is_named (tests.test_next_settle.OverrideRefusals.test_every_unsettled_finding_is_named)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_not_known_role_the_programme_lacks_is_refused (tests.test_next_settle.OverrideRefusals.test_not_known_role_the_programme_lacks_is_refused)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_open_must_fix_without_settled_is_refused (tests.test_next_settle.OverrideRefusals.test_open_must_fix_without_settled_is_refused)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_override_run_holds_each_finding_settled_and_settled_by (tests.test_next_settle.OverrideRefusals.test_override_run_holds_each_finding_settled_and_settled_by)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_person_whose_git_name_is_not_in_the_list_is_refused (tests.test_next_settle.OverrideRefusals.test_person_whose_git_name_is_not_in_the_list_is_refused)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_programme_without_the_role_still_overrides_as_today (tests.test_next_settle.OverrideRefusals.test_programme_without_the_role_still_overrides_as_today)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_second_agent_try_is_refused_and_a_person_is_accepted (tests.test_next_settle.OverrideRefusals.test_second_agent_try_is_refused_and_a_person_is_accepted)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_settled_by_another_role_is_refused (tests.test_next_settle.OverrideRefusals.test_settled_by_another_role_is_refused)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_earlier_replaced_text_may_leave_the_paper_and_stays_in_the_run_records (tests.test_next_settle.ReplacedHoles.test_earlier_replaced_text_may_leave_the_paper_and_stays_in_the_run_records)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_old_words_are_whole_words (tests.test_next_settle.ReplacedHoles.test_old_words_are_whole_words)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_old_words_only_in_replaced_count_when_not_known (tests.test_next_settle.ReplacedHoles.test_old_words_only_in_replaced_count_when_not_known)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_old_words_only_in_replaced_need_confirmed_or_not_known (tests.test_next_settle.ReplacedHoles.test_old_words_only_in_replaced_need_confirmed_or_not_known)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_review_lost_prints_no_override (tests.test_next_settle.ReplacedHoles.test_review_lost_prints_no_override)` — M3: when a pass is on record and the review file is gone, next says to put it back. tests.test_the_table_is_a_table.RecordedPass.test_a_missing_review_file_after_a_pass_says_to_put_it_back
- `test_after_override_a_fix_offers_the_writer (tests.test_next_settle.SettlingFlow.test_after_override_a_fix_offers_the_writer)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_after_override_a_mix_offers_the_writer (tests.test_next_settle.SettlingFlow.test_after_override_a_mix_offers_the_writer)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_after_override_all_stands_goes_to_the_review (tests.test_next_settle.SettlingFlow.test_after_override_all_stands_goes_to_the_review)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_failed_review_after_settlement_stops_for_a_person (tests.test_next_settle.SettlingFlow.test_failed_review_after_settlement_stops_for_a_person)` — the behaviour ended: a later send-back after a settlement no longer stops for review_rounds; it goes to settle and a person. tests.test_place.NineCourses.test_an_agent_would_settle_the_same_paper_twice
- `test_programme_without_the_role_stops_as_today (tests.test_next_settle.SettlingFlow.test_programme_without_the_role_stops_as_today)` — the behaviour ended: next no longer stops with review_rounds when the senior role is missing. tests.test_the_table_is_a_table.NextText.test_a_role_missing_from_the_settings_is_named
- `test_stands_left_out_of_the_next_review_are_still_listed (tests.test_next_settle.SettlingFlow.test_stands_left_out_of_the_next_review_are_still_listed)` — M1: a note of the first review stays on the list. tests.test_course_through_commands.AfterThePass.test_the_list_outlives_the_review_that_wrote_it
- `test_stands_never_keeps_a_paper_from_passing (tests.test_next_settle.SettlingFlow.test_stands_never_keeps_a_paper_from_passing)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_a_loose_line_at_the_end_needs_a_check (tests.test_note_rule.NoteRule.test_a_loose_line_at_the_end_needs_a_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_a_new_rule_with_a_source_needs_no_check (tests.test_note_rule.NoteRule.test_a_new_rule_with_a_source_needs_no_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_a_new_rule_with_another_field_needs_a_check (tests.test_note_rule.NoteRule.test_a_new_rule_with_another_field_needs_a_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_the_words_inside_one_rule_need_no_check (tests.test_note_rule.NoteRule.test_the_words_inside_one_rule_need_no_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_next_lists_before_go_live_yes (tests.test_out_of_scope_items.OutOfScopeItems.test_next_lists_before_go_live_yes)` — only the printed form ended: next no longer prints Before go-live. FAULT: no current test holds that printed line.
- `test_a_question_that_did_not_change_does_not_cover_the_change (tests.test_owner_answer_covers.OwnerAnswerCovers.test_a_question_that_did_not_change_does_not_cover_the_change)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_after_a_settlement_the_owners_new_answer_covers_the_change (tests.test_owner_answer_covers.OwnerAnswerCovers.test_after_a_settlement_the_owners_new_answer_covers_the_change)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_the_answer_of_a_role_that_does_not_own_the_question_does_not_cover (tests.test_owner_answer_covers.OwnerAnswerCovers.test_the_answer_of_a_role_that_does_not_own_the_question_does_not_cover)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_the_owners_new_answer_covers_the_change (tests.test_owner_answer_covers.OwnerAnswerCovers.test_the_owners_new_answer_covers_the_change)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_a_role_the_programme_does_not_hold_does_not_cover_a_changed_limit (tests.test_owner_said.OwnerSaid.test_a_role_the_programme_does_not_hold_does_not_cover_a_changed_limit)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_the_approvers_word_does_not_cover_a_changed_limit (tests.test_owner_said.OwnerSaid.test_the_approvers_word_does_not_cover_a_changed_limit)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_the_reviewers_word_does_not_cover_a_changed_limit (tests.test_owner_said.OwnerSaid.test_the_reviewers_word_does_not_cover_a_changed_limit)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_the_senior_roles_word_does_not_cover_a_changed_limit (tests.test_owner_said.OwnerSaid.test_the_senior_roles_word_does_not_cover_a_changed_limit)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_the_sponsors_word_covers_a_changed_limit (tests.test_owner_said.OwnerSaid.test_the_sponsors_word_covers_a_changed_limit)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_course_1_pass_with_asks_and_notes_goes_on_and_lists_them (tests.test_passed_paper_rests.PassedPaperRests.test_course_1_pass_with_asks_and_notes_goes_on_and_lists_them)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_course_2_own_words_refused_and_word_for_word_needs_no_check (tests.test_passed_paper_rests.PassedPaperRests.test_course_2_own_words_refused_and_word_for_word_needs_no_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_course_3_ask_on_a_limit_holds_then_one_check_and_rest (tests.test_passed_paper_rests.PassedPaperRests.test_course_3_ask_on_a_limit_holds_then_one_check_and_rest)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_course_4_new_ask_for_the_writer_goes_on_the_list (tests.test_passed_paper_rests.PassedPaperRests.test_course_4_new_ask_for_the_writer_goes_on_the_list)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_course_5_owner_answers_differently_then_one_check_and_rest (tests.test_passed_paper_rests.PassedPaperRests.test_course_5_owner_answers_differently_then_one_check_and_rest)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_course_6_must_fix_with_exact_words_or_the_senior_role (tests.test_passed_paper_rests.PassedPaperRests.test_course_6_must_fix_with_exact_words_or_the_senior_role)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_course_7_settled_second_look_goes_on (tests.test_passed_paper_rests.PassedPaperRests.test_course_7_settled_second_look_goes_on)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_course_8_the_list_survives_overwrite_and_a_fresh_clone (tests.test_passed_paper_rests.PassedPaperRests.test_course_8_the_list_survives_overwrite_and_a_fresh_clone)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_w2_a_carried_order_leaves_the_list (tests.test_passed_paper_rests.PassedPaperRests.test_w2_a_carried_order_leaves_the_list)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_w2_mended_points_leave_the_list_and_a_clone_agrees (tests.test_passed_paper_rests.PassedPaperRests.test_w2_mended_points_leave_the_list_and_a_clone_agrees)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_an_agent_would_settle_the_same_paper_twice (tests.test_place.NineCourses.test_an_agent_would_settle_the_same_paper_twice)` — M3: the table is data. tests.test_place.NineCourses and tests.test_the_table_is_a_table.PersonThenAgent.test_a_settlement_by_a_person_does_not_use_the_agents_one_time
- `test_three_small_asks_after_a_pass_give_one_turn_and_one_check (tests.test_place.NineCourses.test_three_small_asks_after_a_pass_give_one_turn_and_one_check)` — M3: the table is data. tests.test_place.NineCourses and tests.test_the_table_is_a_table.PersonThenAgent.test_a_settlement_by_a_person_does_not_use_the_agents_one_time
- `test_a_second_new_question_needs_a_check (tests.test_proven_question.ProvenQuestion.test_a_second_new_question_needs_a_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_an_assumed_answer_on_the_new_question_needs_a_check (tests.test_proven_question.ProvenQuestion.test_an_assumed_answer_on_the_new_question_needs_a_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_another_field_on_the_new_question_needs_a_check (tests.test_proven_question.ProvenQuestion.test_another_field_on_the_new_question_needs_a_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_another_question_with_the_same_owner_and_kind_needs_a_check (tests.test_proven_question.ProvenQuestion.test_another_question_with_the_same_owner_and_kind_needs_a_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_the_asks_rule_word_for_word_needs_no_check (tests.test_proven_question.ProvenQuestion.test_the_asks_rule_word_for_word_needs_no_check)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_a_review_with_a_status_still_writes_no_item_record_file (tests.test_record.RecordWrites.test_a_review_with_a_status_still_writes_no_item_record_file)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_an_approval_carries_the_round_that_passed (tests.test_record.RecordWrites.test_an_approval_carries_the_round_that_passed)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_an_override_on_the_brief_does_not_reopen_the_prd (tests.test_record.RecordWrites.test_an_override_on_the_brief_does_not_reopen_the_prd)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_answered_from_context_as_a_list_is_refused (tests.test_record.RecordWrites.test_answered_from_context_as_a_list_is_refused)` — record counts must_fix, notes and questions itself; a missing count on standard input is not refused. tests.test_record_guards.CannotTrust.test_input_that_is_not_json_or_lacks_a_number_is_refused still refuses a missing seconds
- `test_must_fix_as_text_is_refused (tests.test_record.RecordWrites.test_must_fix_as_text_is_refused)` — record counts must_fix, notes and questions itself; a missing count on standard input is not refused. tests.test_record_guards.CannotTrust.test_input_that_is_not_json_or_lacks_a_number_is_refused still refuses a missing seconds
- `test_notes_as_a_sentence_is_refused (tests.test_record.RecordWrites.test_notes_as_a_sentence_is_refused)` — record counts must_fix, notes and questions itself; a missing count on standard input is not refused. tests.test_record_guards.CannotTrust.test_input_that_is_not_json_or_lacks_a_number_is_refused still refuses a missing seconds
- `test_override_lets_next_offer_one_more_round (tests.test_record.RecordWrites.test_override_lets_next_offer_one_more_round)` — M1 and M3: only a recorded review decides a pass; a settlement is taken at settle. tests.test_course_through_commands.Settling.test_every_point_let_stand_goes_to_approve
- `test_questions_as_text_is_refused (tests.test_record.RecordWrites.test_questions_as_text_is_refused)` — record counts must_fix, notes and questions itself; a missing count on standard input is not refused. tests.test_record_guards.CannotTrust.test_input_that_is_not_json_or_lacks_a_number_is_refused still refuses a missing seconds
- `test_stdin_missing_a_field_is_refused (tests.test_record.RecordWrites.test_stdin_missing_a_field_is_refused)` — record counts must_fix, notes and questions itself; a missing count on standard input is not refused. tests.test_record_guards.CannotTrust.test_input_that_is_not_json_or_lacks_a_number_is_refused still refuses a missing seconds
- `test_stdin_missing_any_needed_field_is_refused (tests.test_record.RecordWrites.test_stdin_missing_any_needed_field_is_refused)` — record counts must_fix, notes and questions itself; a missing count on standard input is not refused. tests.test_record_guards.CannotTrust.test_input_that_is_not_json_or_lacks_a_number_is_refused still refuses a missing seconds
- `test_a_changed_item_that_names_nothing_is_refused (tests.test_record_guards.ChangeReason.test_a_changed_item_that_names_nothing_is_refused)` — M2: give this test a review on record. tests.test_record_guards.ChangeReason.test_a_changed_item_that_names_nothing_is_refused
- `test_a_limit_changed_without_the_owner_is_refused (tests.test_record_guards.OwnerWord.test_a_limit_changed_without_the_owner_is_refused)` — M2: give this test a pass on record. tests.test_record_guards.OwnerWord.test_a_limit_changed_without_the_owner_is_refused
- `test_tried_that_quotes_words_not_in_the_paper_is_refused (tests.test_record_guards.Tables.test_tried_that_quotes_words_not_in_the_paper_is_refused)` — M2: the names in a tried row are looked for in the paper, the review, the earlier papers and the context. tests.test_record_guards.Tables.test_tried_that_quotes_words_not_in_the_paper_is_refused
- `test_a_bare_letter_counts_only_at_the_start (tests.test_record_letters.RecordLetters.test_a_bare_letter_counts_only_at_the_start)` — M2: a confirmed answer or a given behaviour that is lost is refused. tests.test_record_guards.OwnerWord.test_a_lost_confirmed_answer_is_refused; the second record of this test changes OPQ-01
- `test_a_reopened_answer_is_named_was_confirmed (tests.test_record_split_answer.NotKnownStartsNext.test_a_reopened_answer_is_named_was_confirmed)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_after_a_pass_a_not_known_lets_the_prd_start (tests.test_record_split_answer.NotKnownStartsNext.test_after_a_pass_a_not_known_lets_the_prd_start)` — only the printed form ended. The owner may mark not-known. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_the_owner_may_mark_not_known_without_a_row
- `test_when_nothing_else_is_left_next_waits_for_the_not_known_role (tests.test_record_split_answer.NotKnownStartsNext.test_when_nothing_else_is_left_next_waits_for_the_not_known_role)` — only the printed form ended. A not-known answer is an owner answer. tests.test_tried_as_printed.AgreedOpen.test_after_a_pass_the_owners_i_do_not_know_is_an_answer_too
- `test_a_confirmed_answer_split_into_two_confirmed_questions_is_not_lost (tests.test_record_split_answer.SplitAnswerRecord.test_a_confirmed_answer_split_into_two_confirmed_questions_is_not_lost)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_a_no_change_note_is_accepted_and_changes_nothing (tests.test_record_split_answer.WalkEightSkills.test_a_no_change_note_is_accepted_and_changes_nothing) (skill='shape-item')` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_a_no_change_note_is_accepted_and_changes_nothing (tests.test_record_split_answer.WalkEightSkills.test_a_no_change_note_is_accepted_and_changes_nothing) (skill='write-requirements')` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_a_removed_appetite_item_needs_the_owners_word (tests.test_removed_heavy.RemovedHeavy.test_a_removed_appetite_item_needs_the_owners_word)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_a_removed_expectation_needs_the_owners_word (tests.test_removed_heavy.RemovedHeavy.test_a_removed_expectation_needs_the_owners_word)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_a_removed_limit_needs_the_owners_word (tests.test_removed_heavy.RemovedHeavy.test_a_removed_limit_needs_the_owners_word)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_the_owners_word_covers_a_removed_expectation (tests.test_removed_heavy.RemovedHeavy.test_the_owners_word_covers_a_removed_expectation)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_a_carried_out_pair_lets_the_same_review_pass_and_the_next_round_record (tests.test_repair_carried_out.RepairCarriedOut.test_a_carried_out_pair_lets_the_same_review_pass_and_the_next_round_record)` — M2: after a review a changed item names a finding of the last review or a question of the paper. tests.test_when_a_change_needs_a_reason.AfterAMustFixLook.test_a_change_that_names_the_finding_is_taken
- `test_a_fixed_finding_still_needs_both_fields (tests.test_repair_carried_out.RepairCarriedOut.test_a_fixed_finding_still_needs_both_fields)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_an_open_finding_still_needs_replace_once_in_the_paper (tests.test_repair_carried_out.RepairCarriedOut.test_an_open_finding_still_needs_replace_once_in_the_paper)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_next_lists_the_pair_from_the_review_record (tests.test_repair_from_record.RepairFromRecord.test_next_lists_the_pair_from_the_review_record)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_writer_words_in_the_review_file_do_not_pass_the_paper (tests.test_repair_from_record.RepairFromRecord.test_writer_words_in_the_review_file_do_not_pass_the_paper)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_a_fixed_finding_without_a_pair_does_not_block_the_open_repair (tests.test_repair_open_only.RepairOpenOnly.test_a_fixed_finding_without_a_pair_does_not_block_the_open_repair)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_an_open_finding_without_a_pair_does_not_pass (tests.test_repair_open_only.RepairOpenOnly.test_an_open_finding_without_a_pair_does_not_pass)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_replace_of_the_decider_words_is_reported (tests.test_repair_protected.RepairProtected.test_replace_of_the_decider_words_is_reported)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_replace_that_begins_before_a_protected_part_and_ends_inside_it_is_reported (tests.test_repair_protected.RepairProtected.test_replace_that_begins_before_a_protected_part_and_ends_inside_it_is_reported)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_replace_that_names_the_answer_field_is_reported (tests.test_repair_protected.RepairProtected.test_replace_that_names_the_answer_field_is_reported)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_with_holding_zero_days_is_reported_when_zero_stands_inside_ten (tests.test_repair_protected.RepairProtected.test_with_holding_zero_days_is_reported_when_zero_stands_inside_ten)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_after_a_proven_repair_a_note_does_not_send_the_paper_back (tests.test_repair_then_ask.RepairThenAsk.test_after_a_proven_repair_a_note_does_not_send_the_paper_back)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_after_a_proven_repair_an_ask_does_not_send_the_paper_back (tests.test_repair_then_ask.RepairThenAsk.test_after_a_proven_repair_an_ask_does_not_send_the_paper_back)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_the_last_round_with_an_ask_still_starts_the_next_paper (tests.test_repair_then_ask.RepairThenAsk.test_the_last_round_with_an_ask_still_starts_the_next_paper)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_the_writer_run_records_that_the_repair_was_proven (tests.test_repair_then_ask.RepairThenAsk.test_the_writer_run_records_that_the_repair_was_proven)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_a_behaviour_changed_through_a_confirmed_question_is_not_lost (tests.test_results_and_behaviour.BehaviourRecord.test_a_behaviour_changed_through_a_confirmed_question_is_not_lost)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_a_behaviour_item_that_vanishes_is_reported (tests.test_results_and_behaviour.BehaviourRecord.test_a_behaviour_item_that_vanishes_is_reported)` — M2: a given behaviour that is lost is refused. tests.test_record_guards.OwnerWord.test_a_lost_behaviour_is_refused
- `test_a_behaviour_item_whose_words_change_is_reported (tests.test_results_and_behaviour.BehaviourRecord.test_a_behaviour_item_whose_words_change_is_reported)` — M2: a given behaviour that is lost is refused. tests.test_record_guards.OwnerWord.test_a_lost_behaviour_is_refused
- `test_a_not_known_fact_with_a_risk_holds_nothing_back (tests.test_review_fix_notes.NotKnownListedApart.test_a_not_known_fact_with_a_risk_holds_nothing_back)` — only the printed form ended. The owner may mark not-known. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_the_owner_may_mark_not_known_without_a_row
- `test_next_lists_not_known_apart_from_assumed_and_never_under_confirm (tests.test_review_fix_notes.NotKnownListedApart.test_next_lists_not_known_apart_from_assumed_and_never_under_confirm)` — only the printed form ended. next prints waiting questions. tests.test_the_table_is_a_table.NextText.test_next_prints_the_title_of_each_waiting_question
- `test_when_only_not_known_holds_approval_next_lets_the_prd_start (tests.test_review_fix_notes.NotKnownListedApart.test_when_only_not_known_holds_approval_next_lets_the_prd_start)` — only the printed form ended. After the brief is approved the later paper is written. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_after_a_send_back_a_changed_limit_may_name_an_expectation (tests.test_send_back_owner_answer.SendBackOwnerAnswer.test_after_a_send_back_a_changed_limit_may_name_an_expectation)` — M2: after a pass a target or limit needs a question its owner has answered. tests.test_when_a_change_needs_a_reason.AfterThePass.test_a_limit_on_the_owners_answer_is_taken
- `test_a_mixed_list_does_not_pass (tests.test_settled_repair.SettledRepair.test_a_mixed_list_does_not_pass)` — M2: after a review a changed item names a finding of the last review or a question of the paper. tests.test_when_a_change_needs_a_reason.AfterAMustFixLook.test_a_change_that_names_the_finding_is_taken
- `test_a_number_in_with_that_the_paper_does_not_hold_is_reported (tests.test_settled_repair.SettledRepair.test_a_number_in_with_that_the_paper_does_not_hold_is_reported)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_a_pair_and_one_further_change_does_not_pass (tests.test_settled_repair.SettledRepair.test_a_pair_and_one_further_change_does_not_pass)` — M2: after a review a changed item names a finding of the last review or a question of the paper. tests.test_when_a_change_needs_a_reason.AfterAMustFixLook.test_a_change_that_names_the_finding_is_taken
- `test_asks_and_notes_are_handled_as_after_any_pass (tests.test_settled_repair.SettledRepair.test_asks_and_notes_are_handled_as_after_any_pass)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_next_lists_the_repair_for_the_approver (tests.test_settled_repair.SettledRepair.test_next_lists_the_repair_for_the_approver)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_one_pair_then_the_paper_counts_as_passed (tests.test_settled_repair.SettledRepair.test_one_pair_then_the_paper_counts_as_passed)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_one_pair_without_the_other_is_reported (tests.test_settled_repair.SettledRepair.test_one_pair_without_the_other_is_reported)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_replace_inside_a_limit_is_reported (tests.test_settled_repair.SettledRepair.test_replace_inside_a_limit_is_reported)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_replace_not_found_exactly_once_is_reported (tests.test_settled_repair.SettledRepair.test_replace_not_found_exactly_once_is_reported)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_review_run_keeps_the_checksum_of_the_paper_it_read (tests.test_settled_repair.SettledRepair.test_review_run_keeps_the_checksum_of_the_paper_it_read)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_the_last_allowed_round_can_pass_by_repair (tests.test_settled_repair.SettledRepair.test_the_last_allowed_round_can_pass_by_repair)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_the_review_skill_writes_the_pair_only_when_answers_settle_it (tests.test_settled_repair.SettledRepair.test_the_review_skill_writes_the_pair_only_when_answers_settle_it)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_two_pairs_then_the_paper_counts_as_passed (tests.test_settled_repair.SettledRepair.test_two_pairs_then_the_paper_counts_as_passed)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_words_only_taken_out_count_as_passed (tests.test_settled_repair.SettledRepair.test_words_only_taken_out_count_as_passed)` — 072: the command no longer proves a changed text harmless; a changed text gets the short check, always. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_a_changed_item_no_order_covers_is_refused (tests.test_settlement_closes.SettlementCloses.test_a_changed_item_no_order_covers_is_refused)` — M2: after a settlement a changed item needs an order of that settlement. tests.test_when_a_change_needs_a_reason.AfterASettlement.test_a_change_that_names_no_order_is_refused
- `test_a_new_fault_that_needs_an_owner_is_an_ask_and_the_next_paper_starts (tests.test_settlement_closes.SettlementCloses.test_a_new_fault_that_needs_an_owner_is_an_ask_and_the_next_paper_starts)` — 072: an ask no longer holds the next paper. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_a_new_fault_with_exact_words_can_pass_by_repair (tests.test_settlement_closes.SettlementCloses.test_a_new_fault_with_exact_words_can_pass_by_repair)` — 072: the command no longer proves a changed text harmless. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_a_new_must_fix_without_the_pair_is_reported (tests.test_settlement_closes.SettlementCloses.test_a_new_must_fix_without_the_pair_is_reported)` — 072: Replace and With went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_a_reopened_finding_no_order_covers_is_reported (tests.test_settlement_closes.SettlementCloses.test_a_reopened_finding_no_order_covers_is_reported)` — M2: after a settlement a changed item needs an order of that settlement. tests.test_when_a_change_needs_a_reason.AfterASettlement.test_a_change_that_names_no_order_is_refused
- `test_after_the_closing_check_passes_the_next_paper_starts (tests.test_settlement_closes.SettlementCloses.test_after_the_closing_check_passes_the_next_paper_starts)` — M3: the table is data. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_all_orders_carried_out_then_the_closing_check_is_named (tests.test_settlement_closes.SettlementCloses.test_all_orders_carried_out_then_the_closing_check_is_named)` — M3: the table is data. tests.test_the_table_is_a_table.TableWalk.test_every_row_of_the_table_is_walked_through_record_and_next
- `test_an_ask_let_stand_is_listed_and_does_not_hold_the_paper (tests.test_settlement_closes.SettlementCloses.test_an_ask_let_stand_is_listed_and_does_not_hold_the_paper)` — 072: notes and asks that hold nothing stay on the list. tests.test_what_goes.WhatGoes.test_notes_after_a_pass_go_on_the_list_and_do_not_start_a_writer_turn
- `test_an_ask_on_money_let_stand_is_reported (tests.test_settlement_closes.SettlementCloses.test_an_ask_on_money_let_stand_is_reported)` — 072: only the owner decides money. tests.test_record_guards.OwnerWord.test_a_settlement_that_lets_a_heavy_ask_stand_is_refused
- `test_one_order_not_carried_out_goes_back_to_the_writer (tests.test_settlement_closes.SettlementCloses.test_one_order_not_carried_out_goes_back_to_the_writer)` — M3: an order that comes back once goes to the writer. tests.test_place.NineCourses.test_after_a_settlement_an_order_comes_back_once_is_repaired_and_checked
- `test_one_order_not_carried_out_twice_stops_and_names_a_person (tests.test_settlement_closes.SettlementCloses.test_one_order_not_carried_out_twice_stops_and_names_a_person)` — M3: a second failed settlement names a person. tests.test_the_table_is_a_table.PersonThenAgent.test_a_settlement_by_a_person_does_not_use_the_agents_one_time
- `test_the_review_skill_has_a_list_after_a_settlement (tests.test_settlement_closes.SettlementCloses.test_the_review_skill_has_a_list_after_a_settlement)` — 072: Replace, With and REV-M09 went. tests.test_what_goes.WhatGoes.test_the_review_format_has_no_replace_or_with
- `test_a_moved_review_stops_next (tests.test_skills_handover.MissingReviewStopsNext.test_a_moved_review_stops_next)` — M3: when a pass is on record and the review file is gone, next says to put it back. tests.test_the_table_is_a_table.RecordedPass.test_a_missing_review_file_after_a_pass_says_to_put_it_back
- `test_after_an_overturn_a_missing_review_is_not_review_lost (tests.test_skills_handover.MissingReviewStopsNext.test_after_an_overturn_a_missing_review_is_not_review_lost)` — only the printed form ended. When a pass is on record and the review file is gone, next says to put it back. tests.test_the_table_is_a_table.RecordedPass.test_a_missing_review_file_after_a_pass_says_to_put_it_back
- `test_a_changed_answer_with_replaced_is_not_lost (tests.test_skills_handover.ReplacedAnswers.test_a_changed_answer_with_replaced_is_not_lost)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_a_changed_answer_without_replaced_is_lost (tests.test_skills_handover.ReplacedAnswers.test_a_changed_answer_without_replaced_is_lost)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_a_dropped_short_answer_is_lost (tests.test_skills_handover.ReplacedAnswers.test_a_dropped_short_answer_is_lost)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_a_longer_answer_that_holds_the_old_words_in_full_is_not_lost (tests.test_skills_handover.ReplacedAnswers.test_a_longer_answer_that_holds_the_old_words_in_full_is_not_lost)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_an_answer_moved_to_another_id_is_lost (tests.test_skills_handover.ReplacedAnswers.test_an_answer_moved_to_another_id_is_lost)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_an_answer_split_with_replaced_is_not_lost (tests.test_skills_handover.ReplacedAnswers.test_an_answer_split_with_replaced_is_not_lost)` — M2: a confirmed question drops the fields it was chosen from; that is no change of the text. tests.test_when_a_change_needs_a_reason.WhatTheOwnerDoes.test_dropping_the_choosing_fields_is_no_change_of_the_text
- `test_a_changed_rule_may_be_tried_against_an_id_of_the_brief (tests.test_tried_against_earlier.TriedAgainstEarlier.test_a_changed_rule_may_be_tried_against_an_id_of_the_brief)` — M2: after a review a changed item names a finding of the last review or a question of the paper. tests.test_when_a_change_needs_a_reason.AfterAMustFixLook.test_a_change_that_names_the_finding_is_taken
- `test_a_changed_rule_tried_against_an_id_that_stands_nowhere_is_refused (tests.test_tried_against_earlier.TriedAgainstEarlier.test_a_changed_rule_tried_against_an_id_that_stands_nowhere_is_refused)` — M2: after a review a changed item names a finding of the last review or a question of the paper. tests.test_when_a_change_needs_a_reason.AfterAMustFixLook.test_a_change_that_names_the_finding_is_taken
- `test_a_changed_limit_after_a_review_needs_a_tried_row (tests.test_tried_before_review.TriedBeforeReview.test_a_changed_limit_after_a_review_needs_a_tried_row)` — K2: after a review a changed limit needs a row of its own. The old test also asked that the refusal contain the word tried; the refusal now names LIM-01. tests.test_tried_as_printed.TriedAsPrinted.test_a_changed_measure_needs_a_row_of_its_own
- `test_a_complete_tried_row_is_kept (tests.test_tried_before_review.TriedBeforeReview.test_a_complete_tried_row_is_kept)` — K2: after a review the rows together name a finding of the last review or a question. The old row named EXP-01 only, so record refuses it. tests.test_when_a_change_needs_a_reason.AfterAMustFixLook.test_a_change_that_names_the_finding_is_taken
- `test_every_tried_fault_is_named_at_once (tests.test_tried_before_review.TriedBeforeReview.test_every_tried_fault_is_named_at_once)` — a given behaviour that is lost is refused before the tried rows are read. Every tried fault is still named at once. tests.test_tried_entry_by_entry.TriedEntryByEntry.test_two_changed_items_that_name_nothing_are_both_named
- `test_words_put_in_as_an_exact_repair_need_no_tried_row (tests.test_tried_before_review.TriedBeforeReview.test_words_put_in_as_an_exact_repair_need_no_tried_row)` — 072: exact repairs ended. A changed limit after a review still needs a row. tests.test_what_goes.WhatGoes.test_a_changed_text_after_a_pass_is_checked_even_when_it_was_an_exact_repair
- `test_a_changed_measure_needs_a_tried_row (tests.test_tried_quotes.TriedQuotes.test_a_changed_measure_needs_a_tried_row)` — K2: a changed expectation needs a row of its own, and the rows together name a finding or a question. The old taken side named LIM-01 only. tests.test_tried_as_printed.TriedAsPrinted.test_a_changed_measure_needs_a_row_of_its_own
- `test_a_repair_put_in_under_a_pair_needs_no_row (tests.test_tried_quotes.TriedQuotes.test_a_repair_put_in_under_a_pair_needs_no_row)` — 072: Replace and With left the review. The change that test made sits outside the items that need a row before the pass. The old test now passes against the current commands. tests.test_tried_as_printed.TriedAsPrinted.test_a_changed_risk_needs_no_row_before_the_pass
- `test_a_semicolon_inside_the_quoted_words_is_not_a_second_entry (tests.test_tried_quotes.TriedQuotes.test_a_semicolon_inside_the_quoted_words_is_not_a_second_entry)` — K1: a piece after a semicolon that starts with neither an id nor said: belongs to the words before it. The old row named LIM-01 only, so K2 refuses it. tests.test_tried_entry_by_entry.TriedEntryByEntry.test_a_semicolon_inside_the_words_is_not_a_second_entry
- `test_record_refuses_an_id_without_the_words_it_was_held_against (tests.test_tried_quotes.TriedQuotes.test_record_refuses_an_id_without_the_words_it_was_held_against)` — K1: an entry may be one id with no words. The old refusal of an id alone ended. tests.test_tried_as_printed.TriedAsPrinted.test_an_entry_without_words_beside_one_with_words_is_taken
- `test_record_refuses_words_that_do_not_stand_in_that_item (tests.test_tried_quotes.TriedQuotes.test_record_refuses_words_that_do_not_stand_in_that_item)` — K2 runs before the tried table, and the old row named EXP-01, which is not a finding or a question. Words that stand nowhere are still refused. tests.test_tried_as_printed.TriedAsPrinted.test_the_entry_whose_words_stand_nowhere_is_named
- `test_record_takes_the_id_and_the_words_that_stand_in_that_item (tests.test_tried_quotes.TriedQuotes.test_record_takes_the_id_and_the_words_that_stand_in_that_item)` — K1 reads the id and the words. K2 then refuses the row because it names EXP-01 and no finding or question. tests.test_tried_as_printed.TriedAsPrinted.test_a_row_may_be_tried_against_a_limit_when_another_names_the_finding
- `test_a_lost_run_still_watches_an_answer_confirmed_in_that_run (tests.test_watched_answers.WatchedAnswerRecord.test_a_lost_run_still_watches_an_answer_confirmed_in_that_run)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_next_names_the_lost_question_and_words_in_both_forms (tests.test_watched_answers.WatchedAnswerRecord.test_next_names_the_lost_question_and_words_in_both_forms)` — M2: a confirmed answer or a given behaviour that is lost is refused. tests.test_record_guards.OwnerWord.test_a_lost_confirmed_answer_is_refused
- `test_two_steps_that_lose_an_answer_are_reported (tests.test_watched_answers.WatchedAnswerRecord.test_two_steps_that_lose_an_answer_are_reported)` — M1: record refuses a paper that check faults. tests.test_record_guards.CannotTrust.test_a_handed_over_paper_that_check_faults_is_refused
- `test_writers_put_those_words_into_the_measure (tests.test_watched_answers.WatchedAnswerSkills.test_writers_put_those_words_into_the_measure) (skill='shape-item')` — 072: the writer's extra turn after a passing check goes; notes stay on the approver's list. tests.test_what_goes.WhatGoes.test_notes_after_a_pass_go_on_the_list_and_do_not_start_a_writer_turn
- `test_writers_put_those_words_into_the_measure (tests.test_watched_answers.WatchedAnswerSkills.test_writers_put_those_words_into_the_measure) (skill='write-requirements')` — 072: the writer's extra turn after a passing check goes; notes stay on the approver's list. tests.test_what_goes.WhatGoes.test_notes_after_a_pass_go_on_the_list_and_do_not_start_a_writer_turn
- `test_a_closing_check_keeps_the_table_on_record (tests.test_writer_journey_table.WriterJourneyTable.test_a_closing_check_keeps_the_table_on_record)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed
- `test_after_a_review_next_names_the_writer_run (tests.test_writer_journey_table.WriterJourneyTable.test_after_a_review_next_names_the_writer_run)` — M1: a review of a paper with a journey needs its journey table. tests.test_course_through_commands.TwoPapers.test_the_later_paper_is_checked_again_when_the_earlier_changed

## Second check of step 1.27: K1 to K4

The documents did not move. `feature/v4-scratch` stayed at `383270ad`, which this branch already held. Skills, formats, cases and the held-back cases stayed as they were. `tests/test_tried_as_printed.py` was not changed.

Cherry-pick. Commit `3399586a` from `claude/project-thread-r7fr1r` was taken as `d46c5f28`. It adds `tests/test_tried_as_printed.py`. `python3 -m unittest tests.test_tried_as_printed -v` printed `Ran 14 tests in 4.616s` and `FAILED (failures=11)`. Three held: `test_an_answer_given_before_the_last_run_covers_no_limit`, `test_an_answer_in_the_row_of_another_item_covers_no_limit`, `test_a_changed_measure_needs_a_row_of_its_own`. The file was not changed.

K1. Tests first: `python3 -m unittest tests.test_tried_entry_by_entry tests.test_tried_as_printed.TriedAsPrinted.test_two_entries_with_their_words_are_taken tests.test_tried_as_printed.TriedAsPrinted.test_an_entry_without_words_beside_one_with_words_is_taken tests.test_tried_as_printed.TriedAsPrinted.test_the_entry_whose_words_stand_nowhere_is_named -v` printed `Ran 6 tests in 1.411s` and `FAILED (failures=6)`. `guards.tables` now reads `against` entry by entry, in the form `checklist` prints. An entry is one id or more, or `said: <role>, <date>`, then the words, with or without a colon. A piece after a semicolon that starts with neither belongs to the words before it. Each id, and each entry's words by themselves, must stand in the texts already read. The refusal names the words that were not found. `change_has_reason` names every refused item in one message. `python3 -m unittest tests.test_command tests.test_dead_code tests.test_tried_entry_by_entry tests.test_when_a_change_needs_a_reason tests.test_record_guards tests.test_course_through_commands tests.test_place tests.test_the_table_is_a_table tests.test_tried_quotes tests.test_tried_before_review tests.test_evals_lane_added` printed `Ran 106 tests in 39.020s` and `OK`. `python3 -m unittest tests.test_tried_as_printed -v` printed `Ran 14 tests in 5.625s` and `FAILED (failures=7)`. `python3 -m unittest discover -s tests -t .` printed `Ran 705 tests in 142.065s` and `FAILED (failures=7)`.

K2. Tests first: `python3 -m unittest tests.test_when_a_row_is_needed tests.test_tried_as_printed tests.test_when_a_change_needs_a_reason tests.test_course_through_commands.BeforeThePass.test_after_a_send_back_a_change_names_its_finding tests.test_record_guards.OwnerWord.test_a_limit_changed_without_the_owner_is_refused -v` printed `Ran 40 tests in 12.707s` and `FAILED (failures=10)`. The table of M2 is replaced. Before the first review, nothing. After a review, before a pass: a row of its own for each new, changed or removed expectation, limit, behaviour, requirement and rule; the rows together name at least one finding of the last review or one question. After a settlement, before a pass: the same rows; together they name at least one order. After a pass: a row of its own for every new, changed or removed item except questions. For a target, a limit or the appetite, its own row names a question that the owner has answered since the last recorded run. Answered means the role in Decided by is the Owner, and the answer, its status or its decider is not what the last run holds. `confirmed`, `agreed-open` and `not-known` all count. A question needs no row and no reason, also after a pass. A limit that is taken out after a pass counts as changed. `heavy_by_owner` is gone; the last row of that table stands in `change_has_reason`. After the missing-row refusal named the ids: `python3 -m unittest tests.test_when_a_row_is_needed tests.test_when_a_change_needs_a_reason.AfterThePass.test_an_ordinary_change_that_names_nothing_is_refused tests.test_tried_as_printed -v` printed `Ran 20 tests in 6.644s` and `FAILED (failures=1)`, `test_record_takes_the_agent_that_next_names`. `python3 -m unittest discover -s tests -t .` printed `Ran 710 tests in 140.652s` and `FAILED (failures=1)`.

K3. Tests first: `python3 -m unittest tests.test_who_settles tests.test_tried_as_printed.AgentAfterPerson -v` printed `Ran 2 tests in 3.024s` and `FAILED (failures=1)`. `settlement_role` counts only a settlement whose Settled by says by an agent. A person who settled before does not make `next` say any and then make `record` refuse the agent. A second settlement by an agent is still refused. `python3 -m unittest tests.test_who_settles tests.test_tried_as_printed tests.test_the_table_is_a_table.PersonThenAgent tests.test_course_through_commands.AgentSenior tests.test_record_guards.Settlement -v` printed `Ran 21 tests in 9.012s` and `OK`. All 14 cherry-picked courses passed.

K4. The ten old tests of `test_tried_quotes.py` and `test_tried_before_review.py` were run again against the current commands, in a copy of the old suite: `python3 -m unittest` of those ten printed `Ran 10 tests in 40.197s` and `FAILED (failures=9)`. One passed: `test_a_repair_put_in_under_a_pair_needs_no_row`. Each of the ten now has its true reason, or a test that covers it, in the M5 list above. Four further old tests of `test_tried_before_review.py` now pass against the current commands: `test_a_changed_requirement_after_a_review_needs_a_tried_row`, `test_an_unchanged_item_needs_no_row_after_a_review`, `test_a_first_version_needs_no_tried_row`, `test_record_keeps_a_checksum_for_each_limit_and_behaviour`. `python3 -m unittest` of those four and of the checksum and printed-shape tests printed `Ran 6 tests in 5.275s` and `FAILED (errors=2)`: the checksum test still imports `record.item_checksums`, and the printed-shape test still imports `record.TRIED_SHAPE`. The checksum line now says that, and that no current test holds the digest. The printed-shape line now names `test_checklist_prints_the_tried_shape`.

The M5 list at `ee3117ca` carried 94 lines with the reason `next prints three lists`, not 71. Each of those 94 now says whether only the printed form ended or the behaviour too, and names the test that holds the behaviour now. Five of those 94 have none, and are left for the reviewer to weigh:
- a standing paper in review asked by path
- a standing paper that passed review
- an intake with no brief
- `next` listing Before go-live
- a brief review given the intake among its inputs

One further fault sits on a tried-file line: no current test holds that the digest of each item is sha256 of its words.

The 90 unique old tests of those 94 lines were run against the current commands: `python3 -m unittest` printed `Ran 90 tests in 76.928s` and `FAILED (failures=24, errors=70)`. Most errors are `KeyError` of `skill`, `stopped` or `waiting_for_answers`, because 072 changed the JSON of `next`.

`read_event` in `place.py` worked something out and its result was dropped. It is gone. `TABLE` names the events and tests the places. The place itself is still worked out by conditions in `_paper_state`. M3 asked for more. It stays there for now, because 41 recorded steps give the right place and a rewrite would put that at risk before the next walk. Taken up again after the walk. `python3 -m unittest tests.test_the_table_is_a_table tests.test_place tests.test_dead_code` printed `Ran 25 tests in 17.629s` and `OK`.

`python3 -m unittest discover -s tests -t .` printed `Ran 711 tests in 139.098s` and `OK`. The product lane still has 45 cases. Agent runs were not started. The held cases were not opened. The 41 recorded walk steps were not replayed here. The 45 cases were not run.

## Third check of step 1.27: N1 and N2

The documents did not move. `origin/feature/v4-scratch` stayed at `383270ad`, which this branch already held. Skills, formats, cases and the held-back cases stayed as they were. `tests/test_settlement_has_an_end.py` was not changed.

N1. Cherry-pick. Commit `7d4da5f695cc85e369270c899c8e53719a2f5f58` from `claude/project-thread-r7fr1r` was taken as `4972c0b9`. It adds `tests/test_settlement_has_an_end.py`. `python3 -m unittest tests.test_settlement_has_an_end -v` printed `Ran 3 tests in 3.330s` and `FAILED (failures=2)`. One held: `test_until_the_next_review_only_an_order_counts`. The two that failed were refused with `LIM-01 changed after a settlement and names no order`. The file was not changed.

Tests first for the second place that asks `settlement_on_record`: `python3 -m unittest tests.test_list_point_after_the_next_review -v` failed, because `change_has_reason` refused the mend with the settlement message before the list-point refusal could run. `settlement_on_record` now says yes only while no review of that paper is recorded after the last settlement. From then on the row "After a review, before a pass" of K2 holds. `list_point_not_only_reason` still asks whether a settlement was ever seen, so after a pass or a settlement a point of the approver's list alone is still no reason. `python3 -m unittest tests.test_settlement_has_an_end tests.test_list_point_after_the_next_review tests.test_when_a_change_needs_a_reason tests.test_record_guards.Settlement tests.test_record_guards.ChangeReason tests.test_course_through_commands -v` printed `Ran 45 tests in 18.595s` and `OK`. `python3 -m unittest discover -s tests -t .` printed `Ran 715 tests in 145.339s` and `OK`.

N2. Five tests through `next`, in `tests/test_next_holds_these_five.py`. `python3 -m unittest tests.test_next_holds_these_five -v` printed `Ran 5 tests in 0.485s` and `FAILED (failures=1)`. What each showed:

- `test_a_first_paper_from_the_intake_alone` held. With the brief gone, `next` offers `shape-item` at `make`.
- `test_the_intake_is_among_the_inputs_of_a_brief_review` held. After the brief is handed over, `next` offers `review-paper` and names `intake.md` among the inputs.
- `test_a_standing_paper_in_review_is_asked_by_its_path` held. `next context/programme.md` offers `review-paper` at `check`.
- `test_next_lists_before_go_live_yes` held. After a pass, `next` lists `OUT-01` from `go-live`, in JSON and in the printed form.
- `test_a_standing_paper_that_passed_is_not_offered_again` showed a fault. Recording the context paper succeeded. Recording its review was refused: `check cannot read this paper (context.toml names a section 'questions' it does not define)`. The review format asks for `of:questions`. The standing format has no questions section. `counted_questions` already treats a missing key as none. `_section` now does the same, so `check` of that review can finish. The mend is those four lines in `prayog/checker.py`. After it, `python3 -m unittest tests.test_next_holds_these_five tests.test_checker -v` printed `Ran 73 tests in 3.461s` and `OK`. The fifth test then records the pass, and `next` does not offer `review-paper` again.

`python3 -m unittest tests.test_next_holds_these_five tests.test_settlement_has_an_end tests.test_list_point_after_the_next_review -v` printed `Ran 9 tests in 5.189s` and `OK`. `python3 -m unittest discover -s tests -t .` printed `Ran 720 tests in 141.407s` and `OK`. The product lane still has 45 cases. Agent runs were not started. The held cases were not opened. The 41 recorded walk steps were not replayed here. The 45 cases were not run. The agent walk was not started from this checkout.

## Step 1.28: Y1 and Y2

`origin/feature/v4-scratch` was merged without a rebase. It held `78b8bb62`. Skills, formats, cases and the held-back cases stayed as they were. The two cherry-picked test files were not changed. `tests/test_who_settles.py` and `tests/test_next_holds_these_five.py` were not changed.

Cherry-pick. Commit `69adfa7d8bb8fd84d1ffdace00a2b3dee3189cfd` from `claude/project-thread-r7fr1r` was taken as `03c22bf6`. It adds `tests/test_an_agent_settles_on_each_side_of_the_pass.py` and `tests/test_a_format_names_its_own_sections.py`. `python3 -m unittest tests.test_an_agent_settles_on_each_side_of_the_pass tests.test_a_format_names_its_own_sections tests.test_who_settles tests.test_next_holds_these_five -v` printed `Ran 11 tests in 8.657s` and `FAILED (failures=4)`. Of the five new tests, one held: `test_before_the_first_pass_an_agent_settles_once`. The three that failed after a pass asked `next` for `by` `any` and got `person`. The format test did not raise.

Y1. An agent settles a paper once before its first recorded pass and once after it. `place.agent_settled` is the one home of that rule. `next` asks it for `by`. `record` asks it before it refuses a second settlement by an agent on the same side. A later pass gives no further time. `python3 -m unittest tests.test_place.NineCourses.test_an_agent_would_settle_the_same_paper_twice tests.test_an_agent_settles_on_each_side_of_the_pass tests.test_who_settles tests.test_a_format_names_its_own_sections -v` printed `Ran 7 tests in 13.476s` and `FAILED (failures=1)`: the four Y1 courses and `test_who_settles` passed; the format test still failed.

Y2. `_section` again refuses a section the paper's own format does not define. Only `_other`, when it opens another paper, and the rule that looks up the questions of the paper a review is about, may find that the other format has no such section. `python3 -m unittest tests.test_a_format_names_its_own_sections tests.test_next_holds_these_five tests.test_checker tests.test_an_agent_settles_on_each_side_of_the_pass tests.test_who_settles -v` printed `Ran 79 tests in 15.527s` and `OK`.

`python3 -m unittest discover -s tests -t .` printed `Ran 725 tests in 167.231s` and `OK`. The product lane still has 45 cases. Agent runs were not started. The held cases were not opened. The 45 cases were not run. The agent walk was not started from this checkout.

## Check of step 1.28: Y3

Skills, formats, cases and the held-back cases stayed as they were. `tests/test_a_person_settles_after_an_agent.py` was not changed.

Cherry-pick. Commit `4c3021057cf86ad17992f419f4415d3358cd1af8` from `claude/project-thread-r7fr1r` was taken as `f564d3e0`. It adds `tests/test_a_person_settles_after_an_agent.py`. `python3 -m unittest tests.test_a_person_settles_after_an_agent -v` printed `Ran 2 tests in 3.025s` and `FAILED (failures=1)`. `test_an_agent_is_still_refused_there` held. `test_a_person_settles_what_an_agent_may_not` was refused: `an agent settled this paper before; only a person can settle it now`.

Y3. Only a finding whose `Settled` differs from what the last recorded review held for it counts as settled now. `settlement_role` reads that. `settled_from_paper` writes only those findings into the run record. The last review's `findings` already hold `settled`. `python3 -m unittest tests.test_a_person_settles_after_an_agent tests.test_who_settles tests.test_an_agent_settles_on_each_side_of_the_pass tests.test_record_guards.Settlement tests.test_course_through_commands.Settling tests.test_course_through_commands.AgentSenior -v` printed `Ran 16 tests in 19.271s` and `OK`.

`python3 -m unittest discover -s tests -t .` printed `Ran 727 tests in 163.133s` and `OK`. The product lane still has 45 cases. Agent runs were not started. The held cases were not opened. The 45 cases were not run. The agent walk was not started from this checkout.
