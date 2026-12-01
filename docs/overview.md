# Overview

prayog-skills is the **portable delivery pin** for specification-driven
development. Humans and agents share one contract: `sdd-delivery/v3`.

It is not a folder of Cursor tips. After Launchpad `apply-harness`, Cursor,
Claude Code, PI, and OpenCode invoke the same `/<name>` skills.

## Surfaces

```text
delivery-contract.yaml + workflow.yaml
        │  kinds, gates, artifacts, records
        ▼
skills/{name}/SKILL.md
        │  one skill per step
        ▼
docs/guide.md
        │  human walk (github profile default)
```

| Surface | Owns |
|---------|------|
| **Pin** | Kinds, gates, artifact lifecycle, stamps, online-signal schema |
| **Skills** | How to produce the step's artifacts; stamp `skill-version` |
| **Guide** | What a person runs, in order |

Knew v0.5.6? [`v2-to-v3.md`](v2-to-v3.md). Do not remount that walk on this pin.

## Two workspaces

| Lane | Repo | First skills |
|------|------|----------------|
| **PM** | `*-meta` | `/write-outline`, `/write-prd`, `/run-readiness`, `/sign-gate` |
| **Dev** | App repos | `/write-spec`, `/write-tests`, `/build-wave`, `/sign-gate` |

Do not mix trees. Meta does not implement; the app repo does not own the PRD.

## What we ask of a remount

1. Pin the **tag** (`v3.0.0-rc.4`), not a moving branch, for new programmes.
2. Materialize `skills/{name}/` (Launchpad already does).
3. Seed Cursor **and** Claude Code runtimes.
4. Last `/sign-gate` on a touched repo folds papers; do not add a purge command.
5. Partner charts (DORA) read `records.online-signal`; they are not a skill.
