# Next step (every skill that ends a run)

One shape for how every run ends, as `question-message.md` is one shape for
every question. The person should know in one glance what to run next, who
runs it and where.

## Rules

1. **One line saying what this run produced** — the artifact and its verdict.
2. **The validator's ending, verbatim.** After `PASS`, the lane's validator
   prints the ending from the validated manifest `handoff` and the workflow.
   Copy it; never write your own next step.
   ```
   Next: <command> — <role>, <where>
   Also: <command> — in <other programme repo>      (only when there is one)
   Notes: <row> should-fix; …                        (only when there are some)
   ```
   - When the next authoring step sits behind a pull request and a gate, `Next:`
     is one chain: `/commit-workspace → /open-draft-pr → /sign-gate <gate>
     (<decider>) → /<next skill> <id> (<role>)`.
   - A judge runs `in a new chat or a sub-agent given only the files`.
   - A loop names the file to answer in and the skill to re-run.
3. **No handoff or forge block in chat.** At a pull-request step the forge
   baton lives in the validated manifest's `handoff.forge` (title,
   `body-from`, `includable`, every placeholder filled; the workflow pin owns
   action, draft and labels) — `/open-draft-pr` reads it from there
   (`bad-forge`).
4. Nothing else: no recap of the workflow, no list of dropped files (the gate
   names those when it runs).
