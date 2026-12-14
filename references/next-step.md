# Next step (how every skill starts and ends a run)

One shape for how every run starts and ends, as `question-message.md` is one
shape for every question. The person should know in one glance what to run
next, who runs it and where — and two people (or a person and an agent) never
work the same step at once.

## Start

1. **The item comes from where you are.** Leave the id out when the branch or
   the repo names it (`check.py <step>` and `claim.py <step>` infer it; several
   items → they list the choices and you ask the person which one). Never guess.
2. **Claim the step:** `claim.py <step>` (a contract step: `--contract CTR-nn`).
   If it says `REFUSED taken by …`, stop and tell the person who holds it. If it
   says `REFUSED on develop`, switch to the branch it names (the lane's papers
   go to their own pull request) and claim again. The claim is the session's identity,
   held only while this step is in progress.

## End

3. **One line saying what this run produced** — the artifact and its verdict.
4. **The NEXT box, verbatim.** Run `check.py <step>`; after `PASS` it releases
   your claim and ends with the NEXT box from the item's frontier
   (`scripts/frontier.py`): every step that can run now with the repo it runs
   in, the gates waiting for a signer, what is blocked or taken and by whom,
   the skips, and one line for what waits behind them. Copy it; never write
   your own next step. A gate's check keeps its signing procedure (commit the
   drop, check at the head, attest) above the box. Where no programme is
   around the repo (a bare checkout), the validator's own line stays:
   ```
   Next: <command> — <role>, <where>
   ```
   - A judge runs `in a new chat or a sub-agent given only the files`.
   - A loop names the file to answer in and the skill to re-run.
5. **No handoff or forge block in chat.** At a pull-request step the forge
   baton lives in the validated manifest's `handoff.forge` (title,
   `body-from`, `includable`, every placeholder filled; the contract pins
   action, draft and labels) — `/open-pr` reads it from there (`bad-forge`).
6. Nothing else: no recap of the workflow, no list of dropped files (the gate
   names those when it runs).

## Scripts

Every script a skill runs — `check.py`, `ask.py`, `claim.py`, the validators —
runs from the repo root as `python3 prayog-skills/scripts/<script> …`, the same
command for a person, an agent and every runtime. When `prayog-skills/scripts/`
is not on disk (the skills were copied without the harness), nothing can be
checked or recorded: stop with the line `check.py` prints for a step whose
validator is missing, and do not write a log or a paper by hand.

There is no `/next` skill: the NEXT box at the end of every skill is where a
person sees the item's progress, and the board shows it for everyone. Agents
read the same frontier as JSON: `frontier.py --json`.
