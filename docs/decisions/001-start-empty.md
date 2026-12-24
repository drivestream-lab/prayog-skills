# 001. v4 starts on an empty branch

Agreed: 24 December 2026.

## Choice

Branch `feature/v4-scratch` is cut from the rc.9.2 tag and its first commit removes every file. Releases are tags `v4.0.0-scratch.N` on that branch. The rc.9.2 tag is never moved.

## Options tested

- Refactor rc.9.2 lane by lane.
- Keep rc.9.2 beside the new work in a `legacy` folder.
- Start empty, with rc.9.2 readable only at its tag.

## Evidence

A coding agent reads whatever is in the repo and copies its patterns. rc.9.2 holds 18,436 lines of Python in 93 files, 7,815 lines of skill text in 34 skills and 397 finding codes, of which about 114 appear in no text. `develop` is the older v0.5.6 line and an ancestor of rc.9.2, so the tag is the right base and can still merge into either line.
