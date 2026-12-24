# Commands

Generated from the command. Do not edit by hand.

Every command exits 0 for pass, 1 for findings and 2 for refused, and takes `--json`.

## `check`

- Question: Is this paper well formed under its format?
- Reads: One paper and the papers its header names
- Writes: Nothing

## `checklist`

- Question: What must a reviewer judge for this kind of paper?
- Reads: One format
- Writes: Nothing

## `next`

- Question: What is the one next step for this item or standing paper?
- Reads: Paper headers, reviews, records, formats, the programme file
- Writes: Nothing

## `record`

- Question: What just happened?
- Reads: The paper, and one JSON object on standard input
- Writes: One run file, and the item-record file when the paper has a status

## `mount`

- Question: Is the harness in this repo, at which release, and intact?
- Reads: A harness release and the target repo
- Writes: Harness files and the mount record

The only other options are `checklist --all`, `record --override`, and for `mount`:
`--role`, `--skills-dir`, `--dry-run`, `--check`.
