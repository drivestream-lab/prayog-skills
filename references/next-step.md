# Next step (how every skill starts and ends a run)

One shape for how every run starts and ends, as `question-message.md` is one
shape for every question. prayog checks the papers and names, in one line, what
the step's own outcome leads to; the person (or the agent they run) decides what
to run and when.

## Start

Every skill's run starts here (its § Start of run cites this section), in this order:

0. **Know the session:** `prayog session --model <the model you run as>` — an
   agent passes `--model` (its stamps name the model; without it the session
   prints `MISSING`); a person leaves it out. **Attended** — a person steers in
   chat. **Governed** — a governor launched the run and nobody steers it: ask
   nothing in chat (`question-message.md` § Asking), and read the forge only
   where `forge: gh`. If it prints `MISSING`, stop and name what is missing.
1. **The item comes from where you are.** Leave the id out when the branch or
   the repo names it (`prayog check <step>` and `prayog upstream <step>` infer it; several
   items → they list the choices and you ask the person which one). Never guess.
2. **Check the step's start:** `prayog upstream <step>` — `<step>` is the skill's name (a contract
   step: `--contract CTR-nn`). On any refusal, stop and say it. `wrong-branch`: the step's
   papers go on its lane's branch (their own pull request), never straight to the integration
   branch — switch to the branch it names and run it again. `unsigned-upstream` or
   `stale-upstream`: the step starts only from its upstream as signed on its repo's integration
   branch (`sources.md` § Upstream).

## End

3. **One line saying what this run produced** — the artifact and its verdict. One line, never a
   paragraph. Then every `NOT CHECKED HERE` line the run's commands printed, verbatim: what this
   session could not read. It is never a pass. Attended, tell the person what to check;
   governed, the governor checks it. A command that exits 4 (`UNCHECKED`) could check nothing
   here: the run waits on that check, as it would on a refusal.
4. **The step's ending, verbatim, in chat.** Run `prayog check <step>`; after `PASS` it ends with:
   - `Commit first: <the step's papers git has not committed>` — only when there are some;
   - one `Next: <command with the id> in <repo> — <why>` line, from the step's own handoff
     outcome through the contract. The why is the outcome and the paper's own reason (a judge's
     failing rows and its reasons, when it sends the work back). A judge's command adds that it
     runs in a new chat or a sub-agent given only the files. When the step's own outcome ends its hop (triage:
     pass), the line names the item's next step in its kind graph (workflow.yaml), and a step whose contract
     asks a board sync starts it with `/sync-board`. When the outcome leads through a pull
     request and a gate, the line is the chain (`/commit-workspace → /open-pr → <decider> approves
     the <gate> pull request → …`).
   Copy both lines as they are, outside any code block; never write your own next step. A gate's
   check states its facts (PASS, the refusals, the `drop:` paths); `/open-pr` commits the drop,
   and the decider team signs by approving the pull request's head.
5. **No handoff or forge block in chat.** At a pull-request step the forge
   baton lives in the validated manifest's `handoff.forge` (title,
   `body-from`, `includable`, every placeholder filled; the contract pins
   action and draft) — `/open-pr` reads it from there (`bad-forge`).
6. Nothing else: no recap of the workflow, no list of dropped files (the gate
   names those when it runs).

## Scripts

Every command a skill runs — `prayog check`, `prayog ask`, `prayog upstream`, the validators —
runs from the repo root as `python3 prayog-skills/bin/prayog <command> …`, the
same command for a person, an agent and every runtime. When `prayog-skills/bin/prayog`
is not on disk (the skills were copied without the harness), nothing can be
checked or recorded: stop with the line `prayog check` prints for a step whose
validator is missing, and do not write a log or a paper by hand.

There is no `/next` skill and no engine that decides what runs: the `Next:` line at
the end of every step's check names what its outcome leads to, and the board shows
the item's progress for everyone. Agents read the same lines in `prayog check <step> --json`
(`next`).
