# Forge reads

Read-only operations spec-lane skills perform on the forge. Skills name the
**operation**; this file holds the command per forge, so no skill prompt
hardcodes one.

| Operation | GitHub (`gh`) |
|---|---|
| The merge commit of a merged pull request | `gh pr view <link> --json state,mergeCommit -q .mergeCommit.oid` |
| A file at a commit | `gh api repos/<owner>/<repo>/contents/<path>?ref=<sha> -q .content \| base64 -d` |
| A file on a branch | `gh api repos/<owner>/<repo>/contents/<path>?ref=<branch> -q .content \| base64 -d` |
| The commit that last changed a file on a branch | `gh api "repos/<owner>/<repo>/commits?path=<path>&sha=<branch>&per_page=1" -q '.[0].sha'` |

With a clone beside the repo, the same reads are local: `git -C <clone> log -1
--format=%H origin/<branch> -- <path>` after `git -C <clone> fetch`.
