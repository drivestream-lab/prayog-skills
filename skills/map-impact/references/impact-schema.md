# Impact map schema (`docs/impact/{id}.md`)

The impact map says which of the programme's repos a PRD changes, and why, with
evidence anyone can re-read. One row per service repo in the catalog.

## Sections

| Section | Holds |
|---|---|
| `## summary` | one paragraph: how many repos are in, maybe and out, and the links that carry the change |
| `## graph` | the links traced from the change: changed element → repo, by link type (a short list or table) |
| `## repos` | one block per repo: verdict, why (the requirement it serves), the evidence or what was searched |
| `## callouts` | what was not as it should be (an upstream unsigned, a repo unreadable) and its effect |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "sources": [
    {"artifact": "prd", "repo": "<meta-repo>", "path": "docs/prd/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [
    {"source": "code", "what": "<repo-e> is not readable by this session", "effect": "its verdict comes from the catalog only"}
  ],
  "code_access": ["workspace"],
  "read": ["docs/prd/INIT-XXX-001.md", "../<repo>/<path>"],
  "repos": [
    {"repo": "<service-repo>", "verdict": "in", "why": "REQ-03: it emits the event that changes",
     "link": "event",
     "evidence": [{"source": "workspace", "at": "<service-repo>@<sha>", "path": "src/items.py", "line": 8,
                   "quote": "bus.emit(\"item.changed\""}]},
    {"repo": "<repo-c>", "verdict": "maybe", "why": "subscribes to every item event", "q": "Q1",
     "link": "event",
     "evidence": [{"source": "workspace", "at": "<repo-c>@<sha>", "path": "src/counters.py", "line": 5,
                   "quote": "@subscribe(\"item.*\")"}]},
    {"repo": "<repo-d>", "verdict": "out", "why": "owns its own records only; touches no item",
     "searched": ["item.changed", "item.*", "/items", "ItemStatus"]},
    {"repo": "<repo-e>", "verdict": "maybe", "why": "the catalog lists it as a consumer of items-api", "q": "Q2",
     "access": "catalog-only"}
  ],
  "catalog": {"<service-repo>": "3f9a1c0b7d2e", "<repo-c>": "a41b9e07c3d8", "<repo-d>": "none", "<repo-e>": "0c7e5b2a9f14"},
  "handoff": {"stage": "map-impact", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `catalog` | each row's catalogue entry fingerprint when the map was written (`"none"`: no entry); the check names the values to record and refuses a later change (`catalog-drift`) |
| `amendments` | after the solution gate signed the map: `[{n, repos, why}]`, numbered from 1, each repo a row (`bad-amendment`); § Amend in the skill |
| `waves` | the waves the in and maybe repos need, set against the PRD's appetite (`budget.waves`, `by`) — the PM's budget is never repos (`over-appetite`) |
| `over_appetite` | when `waves` exceeds the appetite: `{q, choice: cut, later or bring-in, cost: {waves}}`; `q` is the PM's answered `scope-change` question (`over-appetite`) |
| `read` | every file read: this repo's paths, a clone beside it as `../<repo>/…` (`prayog-skills/references/code-access.md` § Read scope; `borrowed-answer`) |
| `sources`, `callouts` | `prayog-skills/references/sources.md` — the PRD is mandatory |
| `code_access` | the sources used to read code (contract `code_access.sources`); at least one |
| `repos[]` | every service repo in the catalog, once |
| `verdict` | `in` (the code shows it must change) · `maybe` (a link the code cannot settle — a question) · `out` (nothing it owns is touched) |
| `link` | in and maybe: the link type (contract `code_access.link_types`): `call`, `event`, `data`, `library`, `pipeline` |
| `evidence[]` | in and maybe: a **use site** — the line that calls, subscribes, reads or imports — never a version pin or a manifest entry. `at` is `<repo>@<full sha>` on the repo's integration branch; `quote` is text on that line |
| `searched[]` | out: what was searched for, re-run by the check — include the changed names, the topics with their wildcards, and the shared type names |
| `q` | maybe: the question id in `docs/impact/{id}-questions.md` |
| `handoff` | `outcome`: `needs-input` while a maybe's or an over-appetite question is open; `failed` when the PM cut the overrun or moved it to later ("PRD rejected: re-triage"); else `pass`; where it leads is the contract's (`steps.map-impact.outcomes`), never written here |
| `assumptions` | (optional; empty when the lane raised none and was handed none) the register: every assumption this paper rests on and every one handed to this lane, in the shape and with the closes `prayog-skills/references/assumptions.md` defines (`bad-register`, `assumption-unclosed`) |
| `access` | `catalog-only` when the repo could not be read: no evidence or searches, a callout naming the repo, and never `out` |
