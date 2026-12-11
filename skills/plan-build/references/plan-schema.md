# Plan schema (`docs/plan/{id}.md`, in the meta repo)

One build order across the impacted repos, reconciled from each repo's own
waves. Re-written as more specs are signed (incremental): it covers what is
specified and names what is still waiting.

## Sections

| Section | Holds |
|---|---|
| `## summary` | the order in a few lines: what starts at once, what waits, and the critical path |
| `## order` | every wave of every covered repo, earliest first: what it builds, what it needs, what it starts on (a stub or a released provider), what it switches on for users |
| `## waits` | each wait and why: a library release, or a provider live before a switch-on |
| `## waiting` | the repos still specifying, and what their specs may change here |
| `## callouts` | what was not as it should be (`prayog-skills/references/sources.md`) |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "sources": [
    {"artifact": "solution", "repo": "shop-meta", "path": "docs/solution/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
    {"artifact": "work-manifest", "repo": "shop-orders", "path": "docs/spec/INIT-XXX-001/manifest.yaml", "commit": "<sha>", "status": "signed"},
    {"artifact": "work-manifest", "repo": "shop-web", "path": "docs/spec/INIT-XXX-001/manifest.yaml", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [],
  "covers": ["shop-common", "shop-orders", "shop-web"],
  "waiting": ["shop-notify"],
  "order": [
    {"repo": "shop-common", "wave": 1},
    {"repo": "shop-orders", "wave": 1},
    {"repo": "shop-web", "wave": 1},
    {"repo": "shop-web", "wave": 2, "enables": ["the Cancel button (flag cancel_enabled)"]}
  ],
  "critical_path": ["shop-common W1", "shop-orders W1", "shop-web W2"],
  "handoff": {"stage": "plan-build", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `sources`, `callouts` | `prayog-skills/references/sources.md` — the solution and at least one signed work manifest are mandatory; one row per repo's work manifest |
| `covers`, `waiting` | every impacted repo is in exactly one: covered (its spec is signed) or waiting |
| `order[]` | every wave of every covered repo once, earliest first |
| `order[].enables` | what the wave switches on for users (a flag, a release toggle) — such a wave comes after every provider it needs is **live**, not only stubbed |
| `critical_path` | the chain of waves the item's finish waits on |
| waits | a library need orders the waves (the provider's wave is released first); an api or event need is built on the published stub and orders nothing — until a wave switches it on |
