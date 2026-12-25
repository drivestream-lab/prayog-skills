# 046. A skill calls the command by its mounted path

Agreed: 25 December 2026, by the lead, from the review of the phase 1 PR. It changes constitution rule 4, so the person is told.

## Choice

Every skill calls the command as `.prayog/bin/prayog`, from the root of the repo. That is the one path a skill may hold. Rule 4 now forbids the path of a paper, which is what it was written to prevent. Agent tests run in a folder placed by `mount`, with no `prayog` on `PATH`.

## Options tested

- Keep the plain name `prayog` and have the installer or the person put it on `PATH`.
- Have `mount` write a line into the instruction file each coding tool reads (`AGENTS.md`, `CLAUDE.md`, a Cursor rule) saying where the command is.
- Have `mount` place a launcher at the root of the repo.
- Name the mounted path in the skill.

## Evidence

The skills of phase 1 said `prayog next`, `mount` placed the command at `.prayog/bin/prayog`, and no document joined the two. The test runners set `PATH` themselves, which hid it. In 100 agent runs the agents ran an older `prayog`: 47 reviews break a header rule the mounted `check` reports, and many logs say `check` passed.

`PATH` fails three ways: an agent's shell may reset it, it is per machine while a mount is per repo, and section 8 says nothing is installed on the machine. A line in a tool's instruction file needs `mount` to write into files the programme owns, which MT-02 forbids, differs per tool, and is a line an agent may not read. A launcher at the root is still a path in the skill and adds a file to every repo. The mounted path is the same in every repo and role, is already written in the check workflow and in MT-01, and is in the one text an agent certainly reads before acting: the skill.

Rule 4 exists because rc.9.2 wrote paper paths in 26 skill files and they drifted from the code. The command's own location is not such a path: it is the fixed anchor of the mount, and a release that moved it would move the skills in the same release.

Not tried: a run inside Cursor and inside Claude Code on a mounted repo. The phase 1 walk on peela is that test, and its acceptance already says mounting needs no help beyond the guide.
