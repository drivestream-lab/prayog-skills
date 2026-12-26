# Commands

Generated from the command. Do not edit by hand.

Every command exits 0 for pass, 1 for findings and 2 for refused, and takes `--json`.

## `check`

- Question: Is this paper well formed under its format?
- Reads: One paper and the papers its header names
- Writes: Nothing
- Does: check a paper against its format; reports every finding
- Arguments: `paper`, `--json`

## `checklist`

- Question: What must a reviewer judge for this kind of paper?
- Reads: One format
- Writes: Nothing
- Does: print what the reviewer judges for a kind of paper
- Arguments: `kind`, `--all`, `--json`

## `next`

- Question: What is the one next step for this item or standing paper?
- Reads: Paper headers, reviews, records, formats, the programme file
- Writes: Nothing
- Does: name the one next step for an item or a standing paper
- Arguments: `item`, `--json`

## `record`

- Question: What just happened?
- Reads: The paper, and one JSON object on standard input
- Writes: One run file, and the item-record file when the paper's format defines a status and the paper belongs to an item
- Does: write the run record, and the item record when the format defines a status and the paper belongs to an item
- Arguments: `paper`, `--override`, `--json`

## `mount`

- Question: Is the harness in this repo, at which release, and intact?
- Reads: A harness release and the target repo
- Writes: Harness files and the mount record
- Does: place one release into one repo, or check what was placed
- Arguments: `repo`, `--role`, `--skills-dir`, `--dry-run`, `--check`, `--json`

