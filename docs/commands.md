# Commands

Generated from the command. Do not edit by hand.

Every command exits 0 for pass, 1 for findings and 2 for refused, and takes `--json`.

## `check`

- Does: check a paper against its format; reports every finding
- Arguments: `paper`, `--json`

## `checklist`

- Does: print what the reviewer judges for a kind of paper
- Arguments: `kind`, `--all`, `--json`

## `next`

- Does: name the one next step for an item or a standing paper
- Arguments: `item`, `--json`

## `record`

- Does: write the run record, and the item record when the paper has a status
- Arguments: `paper`, `--override`, `--json`

## `mount`

- Does: place one release into one repo, or check what was placed
- Arguments: `repo`, `--role`, `--skills-dir`, `--dry-run`, `--check`, `--json`

