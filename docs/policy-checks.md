# The policy check

A governed repo requires one check, `prayog`, beside the native rulesets.
Approvals are the rulesets': every governed branch requires one approval on
the head by someone who is not its author or last pusher, dismisses an
approval on a push, merges by merge commit only and has no bypass
(`delivery-contract.yaml` `bindings.github.rulesets`). Signing a gate is the
decider approving its pull request; the check never reads an approval.

prayog-skills owns the check: the rules (`prayog/rules/policy.py`), the
GitHub adapter that gathers facts and posts the verdict (`prayog/ci/github.py`),
and the shape of their configuration (`bindings.github.policy_json`). The
setup copies both files, with their package layout, from the repo's pinned
prayog-skills to `.github/prayog/` (`bindings.github.evaluator`; the lock
carries their text, so the code and the contract come from one commit),
renders `policy.json` and `.github/workflows/prayog.yml`, and makes `prayog`
required; it decides nothing and carries no copy of the rules.

## What `prayog` checks

One commit status, `prayog`, posted on the pull request head by
`github-actions[bot]`. It passes when every rule holds
(`bindings.github.check.rules`); each failure names its fix.

| Rule | Holds when |
|---|---|
| routing | the head is a branch kind the base role accepts, its item id matches its kind's format, a task or closeout branch merges into its own item's feature branch, and an integrate head contains the tip of `feature/{id}` (read through the compare API; else `merge feature/{id} into <head>, push, and re-run`) |
| labels | each label the head's branch kind needs (`policy.json` `required_labels`: the repo's `task_gates` level, `wave/accepted` under `wave_signoff: label`) is on the pull request and was applied by someone who is not an author of it |
| papers | no path the pull request's gate drops (from the contract's `artifacts.drop-at`) exists at the head: else `papers not dropped: <paths>` — commit the drop |
| harness | `.github/` and `.prayog/` (`harness_paths`) change only from a harness work branch (`harness/{id}`) |
| hold | the pull request carries no `hold` label |

The gate a pull request leads to is told from its branch alone (its branch
kind, base role and the kind's path, `policy.json` `kind_gates`); no title,
comment or changed file decides it. A base that is not a governed branch
passes `n/a`. A push removes `task/verified` (`check.removes_on_push`) in the
same run, so a verification never outlives the code it verified.

Independence counts a merge commit's author too (a hand-resolved conflict is
code). Only a merge GitHub commits (the contract's `merge_exempt_committers`:
login `web-flow` or GitHub's noreply committer email, with a signature GitHub
verified) is not counted: the "Update branch" button, or a pull request merged
on GitHub.

## Status text and redoing a task

The status description leads with what is missing, then the detail, cut to
GitHub's 140 characters at a word boundary; the run summary (the status's
link) has the full text.

To redo a task in a new pull request: a task has one branch name
(`{kind}/{id}-{task}`, no suffix), so close the old pull request and delete its
branch first; then re-create the branch from `feature/{id}` with only its own
commits and open the new pull request.

## Which version runs

The workflow runs on `pull_request_target`, from the commit its own definition
was loaded from, and reads `policy.json` from that same checkout: it never
checks out or runs pull-request code, and code and configuration never come
from different harness versions.

Statuses belong to a commit, not a pull request: two pull requests with the
same head show the same result.

`policy.json` carries a `schema_version`; if it is older or unknown, or the
check fails for any other reason, `prayog` fails with the fix: re-apply the
programme setup and land its pull request.

## The name `prayog` is reserved

The ruleset requires the status `prayog` from the github-actions App. A
workflow job named `prayog` would post a check run of the same name from the
same App, which GitHub may count for the required check. `prayog
required-checks` refuses a workflow job that reports the name
(`reserved-name`; `/setup-required-checks`).
