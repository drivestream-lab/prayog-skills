# Mounting

Mounting puts one release of the harness into one repo. The command never commits.

Python 3.11 or newer must be the `python3` on the PATH. The command refuses without it.

From a checkout of this release:

```sh
bin/prayog mount <repo> --role meta --dry-run
bin/prayog mount <repo> --role meta
```

`--skills-dir` names the skills folder and defaults to `.claude/skills`. `--json` prints the same facts as JSON. `--check` is run from inside the mounted repo and fails if a mounted file was edited by hand.

The meta role writes `prayog.toml` from the example only when that file is absent, and creates `items/`, `context/` and `runs/` if they are missing. A paper, an existing programme file and the records are never touched.

## An older harness

If the repo already has an older harness, remove its skills from every skills folder, its submodule and its workflows first. `mount` leaves a file it did not place, so an old skill such as `write-prd` would stay beside `write-requirements`, and an agent may pick the old one.

## After mounting

1. Replace the example names in `prayog.toml` with this programme's people and limits.
2. Run `.prayog/bin/prayog mount --check` from inside the repo.
3. Commit the harness files and open a PR by the programme's own rules.
4. Set the branch rule and the required check in `docs/programme-needs.md` before the first paper.

On an upgrade, mount the new release, then change `release` in `prayog.toml` to the new release in the same PR. If those two disagree, the check fails. Mounting again removes a file the old mount record lists and the new release does not, including when `--skills-dir` changes.

## `--skills-dir` for each coding tool

This phase mounted with the default `.claude/skills`. Cursor unattended runs (`cursor-agent`) found and used the skills in that folder. Claude Code was not tried. Mounting with another `--skills-dir` was tested by the suite, and was not tried with a coding tool. A programme on another folder passes `--skills-dir`.

## Cursor

Open the mounted repo itself as the folder. After mounting, or after switching branch, reload the window. Allow third-party skills in the settings. To start a skill for an item, ask `.prayog/bin/prayog next <id>` and run the skill it names.

## The first item

The paper paths below are the ones a person types. Their home is each format under `formats/`.

Write the programme context at `context/programme.md`, with status `in-review`. A sample of that file is `evals/prd/base/context/programme.md` in the checkout. That file is reviewed and approved first. Ask for its next step with `.prayog/bin/prayog next context/programme.md`. A context file has no writer skill. After a passing review, `next` says `nothing to do`, and the person sets the status to `approved`. After a send-back, the person fixes the file by hand, then asks for the review again.

Write the intake at `items/<id>/intake.md`. Ask for the item's next step with `.prayog/bin/prayog next <id>`.

Run the skill that `next` names. In Cursor, open the mounted repo and ask the agent to use that skill. To see the understanding first, say so when you start that writer step; `next` prints the same line. A review runs in a fresh session: do not review a paper in the session that wrote it. Claude Code was not tried.

When a paper asks a question, the answer is written on that question: the choice, its source, who decided, and whether it is assumed or confirmed. When a person is in the session, the writing skill asks one question at a time and records the reply as confirmed. When nobody is there, the writer goes on with the recommended option marked assumed. The person confirms every assumed answer before anything is approved.

After a passing review, `next` offers the writer again. The writer adds each suggested rule from a note. If no answer is assumed, the writer sets the status to `approved`. If an answer is assumed, the status stays `in-review` and the next paper may be written. When only confirming is left, `next` waits for the person. A paper is approved when its PR has one approving review by someone other than the author, and GitHub merges it. The header status `approved` is the writer's proposal in that PR.

At the round limit, `next` prints `stopped: review_rounds`. The person reads the open must-fix, then runs the printed override with a reason. That allows one more fix and one more review. `prayog-check` stays red on a PR while its paper is `in-review`, and that is intended.
