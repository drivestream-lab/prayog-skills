# Constitution of prayog-skills

These rules hold in every phase. If a task seems to need breaking one, stop and
write the conflict in the phase's evidence file. Do not work around it.

## What this repo is
1. A software delivery harness: formats, one command, skills, planted-fault tests.
   The requirements are in docs/engineering-prd.md and are referred to by id.
2. Build only what the current phase of docs/build-plan.md lists.

## One home for each rule
3. A paper's sections, attributes, path and place in the flow are
   written only in its file under formats/. Never repeat them in a skill, in code or in a document
   that is not generated.
4. A skill holds judgement guidance only. It never names the path of a paper,
   an attribute id, a server, a tool of a server, or `gh`. It asks the command,
   and it says what it needs to know. It fetches nothing itself: the agent or
   the person brings the knowledge. It calls the command by its one mounted
   path, `.prayog/bin/prayog`, and names no other path.
5. The command decides what a script can decide. It never judges meaning.

## The command
6. Python 3.11 or newer, built-in library only. No package is installed, ever.
7. Only commands of PRD section 7, each added in the phase the build plan
   names. A command that section 7 lacks needs the PRD changed first.
8. One module per command. cli.py holds arguments and exit codes only.
9. Only `mount` and `record` write files, and no two runs ever write the same
   file. No command opens a network connection.
10. Exit 0 pass, 1 findings, 2 refused. A check that cannot read its input
    refuses. It never passes by default.
11. Report every finding, not the first.
12. Files people write are TOML or Markdown. Files tools write are JSON. A skill
    header is YAML because the Agent Skills standard requires it.

## Tests come first
13. Every situation of a built lane has a planted-fault case, as
    evals/situations.toml and the formats say. Every form line of a format is
    tested through its kind of rule. Every finding code has a test that triggers it.
14. A change that adds a way a guarantee can break adds a situation or a case in
    the same PR. After a change to a skill, the reviewer runs the lane's cases again.
15. Never weaken, skip or delete a test to make a run pass. A test goes only
    when its replacement is there and has been seen to fail on the same kind of
    fault.
16. A judgement case must pass the command clean, or it is not a judgement case.
17. Cases under evals/held/ are never read while tuning a skill.

## Independence
18. Nothing that ships names launchpad or any other installer. An installer
    depends only on release.json, `prayog mount` and docs/programme-needs.md.
    Nothing that ships names a source of knowledge either, by product or by
    kind: no graph, no search service. Where a programme keeps what it knows
    is the programme's business, written in its own settings and guide.
19. What ships is exactly what release.json lists. tests, evals and docs never
    ship.

## Size
20. No count of words or lines stops a paper or a skill. The command prints
    the count as information. The fault is repetition and filler, which a
    reviewer finds by reading, and a paper or skill that fails its purpose.
21. Prefer deleting to adding. Do not add an option, a field or a layer that no
    requirement asks for.

## Git
22. The line of work is the branch feature/v4-scratch. Each phase is a branch
    cut from it and one PR back into it. Never force-push. Never move, delete
    or recreate the tag v3.0.0-rc.9.2. Do not create release tags.
23. Commit messages: `<type>(scratch.N): <what changed>`.
24. This branch started empty on purpose. rc.9.2 is not here. Read an old file
    only deliberately, with `git show v3.0.0-rc.9.2:<path>`, to learn what
    went wrong. Never copy code or skill text from it. The trial branch
    claude/project-thread-xk7sdb may be read and carried in phase 0 only, each
    file checked against the PRD first. After phase 0 it is not a source.

## Writing
25. Plain words. Say why, with the evidence, for every decision recorded in
    docs/decisions/.
26. Report what was run and what it printed. Say plainly what was not run.
