# 017. The builder's standing rules have one home

Agreed: 24 December 2026.

## Choice

`docs/constitution.md` holds the rules. `CLAUDE.md` imports it. The Cursor rule carries a generated copy, checked by a test. `AGENTS.md` points to it.

## Options tested

- Separate rule files per tool.
- One text.

## Evidence

Claude Code inlines an imported file. Cursor does not inline a file named inside a rule, so a pointer alone would not load the rules there.
