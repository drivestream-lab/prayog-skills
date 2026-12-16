# The policy checks

The contract's gates are enforced by checks that run in every governed repo,
not by native approval counts. prayog-skills owns them: the rules
(`prayog/rules/policy.py`), the GitHub adapter that gathers facts and posts
results (`prayog/ci/github.py`), and the shape of their configuration
(`delivery-contract.yaml` `github.policy_json`). The setup copies both files,
with their package layout, from the repo's pinned prayog-skills to
`.github/prayog/` (`github.evaluator`; the lock carries their text, so the code
and the contract come from one commit), renders `policy.json` and the
workflows, which run `PYTHONPATH=.github/prayog python3 -m prayog.ci.github
<mode>`, and makes the checks required; it decides nothing and carries no
copy of the rules.

| Check | Passes when |
|---|---|
| `policy-branch-name` | the head branch is a branch kind the base accepts (into `develop`: a work branch `{kind}/{id}` or the integrate branch `{kind}/{id}-integrate`) |
| `policy-merge-source` | the head's branch kind may merge into the base; an integrate branch also contains the tip of `feature/{id}` (read through the compare API), else it fails with `merge feature/{id} into <head>, push, and re-run` |
| `policy-review` | a task pull request meets its repo's `task_gate` level (`open`, `verified`, `reviewed`): into `feature/{id}`, and a shortcut task pull request into `develop` (a kind whose flow is `shortcut` or `shortcut-if-single-task`), which also needs `policy-gate` (its kind's integrate gate) |
| `policy-gate` | the gate's papers are dropped (no path in its `drops`, from the contract's `artifacts.drop-at`, is left at the head: else `papers not dropped: <paths> — commit the drop (the PR's opener or agent), then sign`); a gate that signs artifacts (prd, spec, wave, integrate) has a valid attestation (`/sign-gate`): right gate and item, the current head, a decider `autonomy` allows, not an author, unedited, and digests that match the files at the head (read through the API); a gate that signs nothing (harness, closure, release) also passes on a decider-team approval; and no audit finding is open (for an integrate pull request: on the `feature/{id}` it contains). A work branch that could lead to two gates (prd or closure on meta, spec or closure on a service repo, and a `/sign-gate --repair` pull request from that branch) is judged as the gate whose signed files it changes, else the gate its title (`<gate>: <id>`, `repair: <gate> <id>`) or attestation names, else the gate whose papers it drops; otherwise it fails and says how to title it, never falling back to a gate that signs nothing |
| `policy-audit` | pushes to governed branches carry provenance; a finding opens an issue with its NEXT |

## Who may sign: the teams, read live

`policy.json` names each gate's, guarded path's and the verifiers' team, never
its people: people are added to the teams by hand in the forge. On every run
the checks read the teams' members with the org secret `policy.json` names
(`token_secret`, a token with `read:org`; `GITHUB_TOKEN` cannot read teams). A
missing token, or one that cannot read a team, fails every check closed, and
the status names the secret to set. `prayog attest`, `prayog receipt` and
`prayog gate task` read the same teams through the user's `gh` session and refuse
the same way (`gh auth refresh -s read:org`).

An agent signs only where `autonomy.sign.<gate>.<kind>` lets agents sign, and
only as a governance agent (`agents`). Sitting in a decider team gives an agent
nothing. A bot that `agents` does not list never verifies, reviews or signs.

## Guarded paths

At every task gate level, `open` included, a pull request that touches a
guarded path (`task_gates.guarded_paths`) also needs an independent approval on
the current head by the path's decider: `.github/` (the policy machinery) in
every repo, and `config/` in the meta repo (the programme's delivery file). A
service repo's `config/` is its own.

CODEOWNERS routes review requests only; no check reads it.

## Hold, status text and redoing a task

While the pull request or its item ticket carries the `hold` label,
`policy-review` and `policy-gate` fail with `held: <who added hold> … — remove
the hold label to resume`. The checks find the item ticket from the head
branch's item id: the intake issue an id like `BUG-API-32` names, else the
programme issue whose body carries the board marker
`<!-- prayog-board: <id> -->`. Labelling the pull request re-runs the checks;
after removing `hold` from the ticket, comment on the pull request.

Each status description leads with what is missing and who may still act (not
an author, allowed by `autonomy`), then the detail, cut to GitHub's 140
characters at a word boundary; the run summary (the status's link) has the
full text. When every identity who may verify, review or sign is an author of
the change, the description names the way out instead: add a person to the
team, or the agent redoes the change in a new pull request. Each policy status
names who satisfied it and whether that identity is a person or an agent
(`integrate: signed by rel (human, attestation)`).

To redo a task in a new pull request: a task has one branch name
(`{kind}/{id}-{task}`, no suffix), so close the old pull request and delete its
branch first; the agent then re-creates the branch from `feature/{id}` with
only its own commits and opens the new pull request.

## Independence and merge commits

Independence counts a merge commit's author too (a hand-resolved conflict is
code). Only a merge GitHub commits (the contract's `merge_exempt_committers`:
login `web-flow` or GitHub's noreply committer email, any case, with a
signature GitHub verified; an unsigned merge naming them counts) is not
counted: the "Update branch" button, or a pull request merged on GitHub.

## Which version runs

`policy.yml` runs the adapter from the default branch and reads `policy.json`
from that same checkout, never from the pull request's base, so a feature
branch cut before a setup change still gets the new checks with their own
configuration. `policy-branch-name` and `policy-merge-source` run the pull
request's base branch's policy files, so an open feature branch whose policy
files are older keeps the old branch checks for its task pull requests.

Statuses and check runs belong to a commit, not a pull request: two pull
requests with the same head show the same results, so `policy-branch-name` and
`policy-merge-source` name the pull request and head branch they were computed
for (`#24 feature/<id>: …`, the refusal as the check's annotation).

`policy.json` carries a `schema_version`; if it is older or unknown, or the
checks fail for any other reason, `policy-gate` (and `policy-audit` on a push)
fails with the fix: re-apply the programme setup and land its pull request.
