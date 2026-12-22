# Next step (how every skill starts and ends a run)

One shape for how every run starts and ends, as `question-message.md` is one
shape for every question. The person should know in one glance what to run
next, who runs it and where — and two people (or a person and an agent) never
work the same step at once.

## Start

Every skill's run starts here (its § Start of run cites this section), in this order:

0. **Know the session:** `prayog session --model <the model you run as>` — an
   agent passes `--model` (its stamps name the model; without it the session
   prints `MISSING`); a person leaves it out. **Attended** — a person steers in
   chat. **Governed** — a governor launched the run and nobody steers it: ask
   nothing in chat (`question-message.md` § Asking), and read the forge only
   where `forge: gh`. If it prints `MISSING`, stop and name what is missing.
1. **The item comes from where you are.** Leave the id out when the branch or
   the repo names it (`prayog check <step>` and `prayog claim <step>` infer it; several
   items → they list the choices and you ask the person which one). Never guess.
2. **Claim the step:** `prayog claim <step>` — `<step>` is the skill's name (a contract step:
   `--contract CTR-nn`); it takes no other flag (an agent's model is the session's, step 0).
   If it says `REFUSED taken by …`, stop and tell the person who holds it. If it
   says `REFUSED on develop`, switch to the branch it names (the lane's papers
   go to their own pull request) and claim again. If it refuses `unsigned-upstream` or
   `stale-upstream`, stop: the step starts only from its upstream as signed on its repo's
   integration branch (`sources.md` § Upstream). The claim is the session's identity,
   held only while this step is in progress.

## End

3. **One line saying what this run produced** — the artifact and its verdict. One line, never a
   paragraph. Then every `NOT CHECKED HERE` line the run's commands printed, verbatim: what this
   session could not read. It is never a pass. Attended, tell the person what to check;
   governed, the governor checks it. A command that exits 4 (`UNCHECKED`) could check nothing
   here: the run waits on that check, as it would on a refusal.
4. **The next steps, verbatim, in chat.** Run `prayog check <step>`; after `PASS` it releases
   your claim and ends with the next steps from the item's frontier
   (`bin/prayog frontier`), as plain lines a person and an agent read alike, told from the
   lane the next step belongs to:
   - `Next for <id> (<kind>) — <lane> lane:` — the header names the lane.
   - `Loop:` — the author and its judge at the judge's stage (`/write-prd ↔ /run-readiness
     candidate-1`), the round in that stage of cap and the decision packet, only while the stage's
     loop runs (until the judge passes the stage).
   - `Commit first:` — the step that changed the papers and every uncommitted paper of the item
     (the owner's answers in a packet are `/resolve-decisions`'), whichever step wrote them.
   - `Run` / `Then run` — the exact command, where, who runs it (a judge: a new chat or a sub-agent
     given only the files; a human skill: its owner, in person) and why — a revise names the
     judge's critical rows and reasons with the author's own findings. Before a gate, `/open-pr`
     opens its pull request.
   - `Approval:` / `Merge:` — a gate's act on its open pull request, said by the engine:
     `<decider team> approves PR #N`, or, approved on its head, the merge once the `prayog` check
     passes. A Request-changes review on the head sends the version back to its producer.
   - `Blocked:` / `Taken:` / `Elsewhere:` / `Optional:` — what someone must act on; an advisory gate
     only right after its paper is written.
   - `Pending in the <lane> lane:` — the lane's steps left, in order, through its gate.
   - `Done in the <lane> lane:` — a loop as one pair with its stage and its rounds in it, kept
     after the commit; a staged step is done once its stage passed; when a lane has just opened,
     one line closes the lane before it (`Done in the pm lane: prd gate signed.`).
   Nothing beyond the lane, and no count of steps that wait (`prayog frontier --all` lists them).
   Copy the lines as they are, outside any code block; never write your own next step. A gate's
   check states its facts (PASS, the refusals, the `drop:` paths); `/open-pr` commits the drop,
   and the decider team signs by approving the pull request's head. Where no programme is around the repo (a bare checkout), the
   validator's own line stays:
   ```
   Next: <command> — <role>, <where>
   ```
   - A judge runs `in a new chat or a sub-agent given only the files`.
   - A loop names the file to answer in and the skill to re-run.
5. **No handoff or forge block in chat.** At a pull-request step the forge
   baton lives in the validated manifest's `handoff.forge` (title,
   `body-from`, `includable`, every placeholder filled; the contract pins
   action and draft) — `/open-pr` reads it from there (`bad-forge`).
6. Nothing else: no recap of the workflow, no list of dropped files (the gate
   names those when it runs).

## Scripts

Every command a skill runs — `prayog check`, `prayog ask`, `prayog claim`, the validators —
runs from the repo root as `python3 prayog-skills/bin/prayog <command> …`, the
same command for a person, an agent and every runtime. When `prayog-skills/bin/prayog`
is not on disk (the skills were copied without the harness), nothing can be
checked or recorded: stop with the line `prayog check` prints for a step whose
validator is missing, and do not write a log or a paper by hand.

There is no `/next` skill: the next steps at the end of every skill is where a
person sees the item's progress, and the board shows it for everyone. Agents
read the same frontier as JSON: `prayog frontier --json`.
