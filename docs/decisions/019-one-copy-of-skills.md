# 019. Mount places one copy of the skills

Agreed: 24 December 2026, as part of the document reviews of that day.

## Choice

`mount` writes the skills once, into `.claude/skills/` unless `--skills-dir` names another folder. There is no second copy inside `.prayog/`.

## Options tested

- A master copy in `.prayog/` and one copy per coding tool, compared by `mount --check`.
- One copy in a folder the tools share.

## Evidence

Claude Code reads `.claude/skills/`. Cursor's documentation lists that folder among the ones it reads. One copy cannot drift, so the comparison is not needed. Read from documentation and not yet tried: if a tool cannot read the folder, PRD assumption A-06 names the fall-back.
