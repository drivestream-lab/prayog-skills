# Harness profiles

One profile per stack: the repo's layout and the skills it mounts. **Identity equality:** the filename stem,
the YAML `profile:` field and the repo's `stack` in the setup facts are the **same** name (no aliases); a stack
with no profile mounts its role's (`role_profiles`: meta-pm, solution-design), an app repo `generic.yaml`.

`skills:` lists every skill the repo mounts — lane skills and forge skills alike. Each skill's lane is the
contract's (`steps.<skill>.lane`); the setup mounts `skills/<name>/` (or `skills/forge/<name>/`)
at the pinned ref and refuses a listed skill the pin does not carry. For every repo but meta it also copies the
profile to `.harness/profile.yaml`.

| Profile | Consumer repos |
|---------|----------------|
| [meta-pm.yaml](meta-pm.yaml) | the meta repo: the pm lane, triage |
| [solution-design.yaml](solution-design.yaml) | the solution-design repo: the solution and plan lanes |
| [python-backend.yaml](python-backend.yaml) | FastAPI microservices |
| [nextjs-frontend.yaml](nextjs-frontend.yaml) | Next.js BFF portals |
| [terraform-iac.yaml](terraform-iac.yaml) | Terraform IaC |
| [flink.yaml](flink.yaml) | Flink streaming monorepos |
| [edge-agent.yaml](edge-agent.yaml) | Edge agent services |
| [edge-inference-engine.yaml](edge-inference-engine.yaml) | Edge inference engine |
| [android-kotlin.yaml](android-kotlin.yaml) | Android / Kotlin apps |
| [ios-swift.yaml](ios-swift.yaml) | iOS / Swift apps |
| [rust-device.yaml](rust-device.yaml) | Rust device daemons |
| [generic.yaml](generic.yaml) | an app repo whose stack has no profile (the renderer warns) |

App profiles mount `/ground-solution` (spec lane) before `/write-spec`, never meta. Every profile mounts
the forge skills; app profiles also mount the enabler
`/setup-required-checks`. Curated community skills are not on profile lists: a programme mounts them through
the delivery file's `stacks.<stack>.skills` (`docs/community-skills.md`).

Domain or team names (e.g. `data-platform-devs`) are **not** profile names.
