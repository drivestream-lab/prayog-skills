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
    {"artifact": "prd", "repo": "shop-meta", "path": "docs/prd/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [
    {"source": "code", "what": "shop-legacy is not readable by this session", "effect": "its verdict comes from the catalog only"}
  ],
  "code_access": ["workspace"],
  "repos": [
    {"repo": "shop-api", "verdict": "in", "why": "REQ-03: it emits the event that changes",
     "link": "event",
     "evidence": [{"source": "workspace", "at": "shop-api@<sha>", "path": "src/items.py", "line": 8,
                   "quote": "bus.emit(\"item.bought\""}]},
    {"repo": "shop-analytics", "verdict": "maybe", "why": "subscribes to every item event", "q": "Q1",
     "link": "event",
     "evidence": [{"source": "workspace", "at": "shop-analytics@<sha>", "path": "src/counters.py", "line": 5,
                   "quote": "@subscribe(\"item.*\")"}]},
    {"repo": "shop-billing", "verdict": "out", "why": "owns invoices only",
     "searched": ["item.bought", "item.*", "/items", "ItemStatus"]},
    {"repo": "shop-legacy", "verdict": "maybe", "why": "the catalog lists it as a consumer of items-api", "q": "Q2",
     "access": "catalog-only"}
  ],
  "handoff": {"stage": "map-impact", "outcome": "pass", "next": "<steps.map-impact.outcomes.pass>"}
}
```

| Key | Rule |
|---|---|
| `sources`, `callouts` | `prayog-skills/references/sources.md` — the PRD is mandatory |
| `code_access` | the sources used to read code (contract `code_access.sources`); at least one |
| `repos[]` | every service repo in the catalog, once |
| `verdict` | `in` (the code shows it must change) · `maybe` (a link the code cannot settle — a question) · `out` (nothing it owns is touched) |
| `link` | in and maybe: the link type (contract `code_access.link_types`): `call`, `event`, `data`, `library`, `pipeline` |
| `evidence[]` | in and maybe: a **use site** — the line that calls, subscribes, reads or imports — never a version pin or a manifest entry. `at` is `<repo>@<full sha>` on the repo's integration branch; `quote` is text on that line |
| `searched[]` | out: what was searched for, re-run by the check — include the changed names, the topics with their wildcards, and the shared type names |
| `q` | maybe: the question id in `docs/impact/{id}-questions.md` |
| `handoff` | `outcome`: `needs-input` while a maybe's question is open, else `pass`; `next` is what the contract's `steps.map-impact.outcomes` names for it |
| `access` | `catalog-only` when the repo could not be read: no evidence or searches, a callout naming the repo, and never `out` |
