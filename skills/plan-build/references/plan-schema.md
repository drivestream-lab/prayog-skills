# Plan schema (`docs/plan/{id}.md`, in the solution-design repo)

One build order across the impacted repos, reconciled from each repo's own
waves. Re-written as more specs are signed (incremental): it covers what is
specified and names what is still waiting.

## Sections

| Section | Holds |
|---|---|
| `## summary` | the order in a few lines: what starts at once, what waits, and the critical path |
| `## order` | every wave of every covered repo, earliest first: what it builds, what it needs, what it starts on (a signed contract, or a provider's built code), what it switches on for users |
| `## waits` | each wait and why: a library to be built, or a wave live before a switch-on |
| `## waiting` | the repos still specifying, and what their specs may change here |
| `## callouts` | what was not as it should be (`prayog-skills/references/sources.md`) |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "sources": [
    {"artifact": "solution", "repo": "<design-repo>", "path": "docs/solution/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
    {"artifact": "work-manifest", "repo": "<provider-repo>", "path": "docs/spec/INIT-XXX-001/manifest.yaml", "commit": "<sha>", "status": "signed"},
    {"artifact": "work-manifest", "repo": "<consumer-repo>", "path": "docs/spec/INIT-XXX-001/manifest.yaml", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [],
  "covers": ["<lib-repo>", "<provider-repo>", "<consumer-repo>"],
  "waiting": ["<consumer-repo-b>"],
  "order": [
    {"repo": "<lib-repo>", "wave": 1},
    {"repo": "<provider-repo>", "wave": 1},
    {"repo": "<consumer-repo>", "wave": 1},
    {"repo": "<consumer-repo>", "wave": 2, "enables": ["<what reaches users>"], "after": [{"repo": "<reader-repo>", "wave": 1}]}
  ],
  "critical_path": ["<lib-repo> W1", "<provider-repo> W1", "<consumer-repo> W2"],
  "handoff": {"stage": "plan-build", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `sources`, `callouts` | `prayog-skills/references/sources.md` — the solution and at least one signed work manifest are mandatory; one row per repo's work manifest |
| `covers`, `waiting` | every impacted repo is in exactly one: covered (its spec is signed) or waiting; never an archived repo (`archived-repo`) or an external one (`external-repo`). Build in a repo the setup has not created yet waits (`waiting-on-setup`, naming repo, role, stack and team) |
| `order[]` | every wave of every covered repo once, earliest first |
| `order[].enables` | what the wave switches on for users, in the team's words — such a wave comes after every provider it needs is **live**, not only signed |
| `order[].after` | (optional) waves that must be live before this one switches on, whatever their contracts say: a reader that must accept before this writer sends (`early-enable`) |
| `assumptions` | (optional; empty when the lane raised none and was handed none) the register: every assumption this paper rests on and every one handed to this lane, in the shape and with the closes `prayog-skills/references/assumptions.md` defines (`bad-register`, `assumption-unclosed`) |
| `critical_path` | the chain of waves the item's finish waits on |
| `order[].estimate`, `estimate` | (optional) each wave's size, and the critical path's total, best effort, `prayog-skills/references/manifest-core.md` § Shared fields (`malformed-weeks`) |
| waits | a library need orders the waves (the providing wave first); an api or event need is built against the signed contract and orders nothing — until a wave switches it on |
