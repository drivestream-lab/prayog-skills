# Forge reads

Read-only operations spec-lane and build-lane skills perform on the forge. Skills name the
**operation**; this file holds the command per forge, so no skill prompt
hardcodes one. In a **governed session without a forge** (`prayog session`
says `forge: none`) none of these runs: each read is reported as `NOT CHECKED
HERE <what>` for the governor, and the commands below do the same. A **local programme** (no forge remote) has no issues, pull requests or board: the intake is
the file `docs/intake/{id}.md` (contract `intake-local`), branches are local (`git branch`), and an operation
with no local counterpart is a justified no-op.

| Operation | GitHub (`gh`) |
|---|---|
| The merge commit of a merged pull request | `gh pr view <link> --json state,mergeCommit -q .mergeCommit.oid` |
| A file at a commit | `gh api repos/<owner>/<repo>/contents/<path>?ref=<sha> -q .content \| base64 -d` |
| A file on a branch | `gh api repos/<owner>/<repo>/contents/<path>?ref=<branch> -q .content \| base64 -d` |
| The commit that last changed a file on a branch | `gh api "repos/<owner>/<repo>/commits?path=<path>&sha=<branch>&per_page=1" -q '.[0].sha'` |
| The labels on the item ticket (`hold`) | `gh search issues "prayog-board: <id>" --owner <owner> --include-prs=false --json number,labels,body,repository` (the issue whose body has the whole marker `<!-- prayog-board: <id> -->`, in whichever repo holds the intake: meta for an initiative, the service repo for a daily kind). `prayog check` and `prayog lint task plan` read it the same way and, for a held item, print only `HELD …` and exit 3 (never 0, so a hold is never read as PASS) |
| The head branch of every pull request, in any state (`item_id.nnn_sources` `pr-heads`) | `gh pr list -R <owner>/<repo> --state all --limit 1000 --json headRefName -q '.[].headRefName'` |
| A task pull request's facts for the task gate | `python3 prayog-skills/bin/prayog gate task . <id> --pr <n>` reads them (`gh pr view` plus the issue timeline's label events) |

With a clone beside the repo, the same reads are local: `git -C <clone> log -1
--format=%H origin/<branch> -- <path>` after `git -C <clone> fetch`.
