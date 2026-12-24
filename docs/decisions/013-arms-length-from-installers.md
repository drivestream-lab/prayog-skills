# 013. Prayog works at arm's length from any installer

Agreed: 24 December 2026.

## Choice

Prayog must work on a programme set up by hand. Nothing that ships names an installer. An installer depends only on `release.json`, `prayog mount` and `docs/programme-needs.md`.

## Options tested

- The installer owns upgrade and the runner.
- Arm's length.

## Evidence

If upgrade or the runner lived in an installer, Prayog could not be used or tested without it, and the two could not release separately.
