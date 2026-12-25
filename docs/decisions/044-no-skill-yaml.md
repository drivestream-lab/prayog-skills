# 044. A skill is one file, and has no `skill.yaml`

Agreed: 25 December 2026, by the lead. It records a choice the documents already made without a file of its own.

## Choice

A skill is a folder with one `SKILL.md`: a short header (`name`, `description`) and judgement guidance. There is no `skill.yaml` or any other machine-read file beside it. Everything such a file was once meant to hold has one other home:

| What | Home |
| --- | --- |
| Which paper the skill writes, what must be approved first, the role, the repo, the capabilities it needs | The flow keys of that paper's format: `skill`, `after`, `starts_from`, `role`, `home`, `per`, `needs` |
| What the skill may read | The inputs `next` lists for the step, computed from those keys |
| What good output is | The attributes of the format, read through `checklist` |
| Which server and tools give a capability | The programme's tools file, from scratch.2 |
| Version | The release. Skills, formats and command are versioned together |
| How well it performs | The planted cases under `evals/` and the run records |

## Options tested

- `SKILL.md` plus a `skill.yaml` per skill, as the first skill standard drafts proposed.
- `SKILL.md` alone, with the flow in the formats.

## Evidence

In rc.9.2 a skill was named in four files, and the two peela walks found about twelve rules where text and code disagreed. A `skill.yaml` that names the paper a skill writes would say the same thing as the format's `skill` key, which constitution rule 3 forbids. The command uses only Python's built-in library, which has no YAML reader, so it could not read the file anyway (rule 6, rule 12). Phase 1 built `next` for three skills from the format keys alone.

## What this leaves open

Four skills write no paper: build-task, review-change, verify-wave and unblock-item. They have no format to carry their flow keys. Where their step is declared is open question Q-26 of the PRD, settled in the design step of scratch.4. It will be a file under `formats/` or the wave record, not a file beside the skill.
