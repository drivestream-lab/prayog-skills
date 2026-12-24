# 014. The harness is mounted as plain files

Agreed: 24 December 2026.

## Choice

`prayog mount` copies one release into a repo and records it. The same command checks it, mounts a newer release and removes it. It never commits.

## Options tested

- A git submodule plus copies of the skills, as in peela on rc.9.2.
- Plain files placed by a command.

## Evidence

A clone without submodules has no harness, which is the normal case for a cloud agent. Peela keeps three copies of the skills per repo with nothing to notice a difference.
