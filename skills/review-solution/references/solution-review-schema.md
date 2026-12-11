# Solution review schema (`docs/solution/{id}-review.md`)

## Sections

| Section | Holds |
|---|---|
| `## rows` | D1–D8: verdict, the quote it rests on, and what fails |
| `## outs` | one line per out repo: agree or disagree, and why (what was searched) |
| `## risks` | risks, sensitivity points and non-risks, each against a requirement |
| `## callouts` | upstream not as it should be (`prayog-skills/references/sources.md`) |
| `## recommendation` | the action the rows give, and the numbered reasons |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "round": 1,
  "sources": [
    {"artifact": "prd", "repo": "shop-meta", "path": "docs/prd/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
    {"artifact": "impact", "repo": "shop-meta", "path": "docs/impact/INIT-XXX-001.md", "commit": "<sha>", "status": "unsigned"},
    {"artifact": "solution", "repo": "shop-meta", "path": "docs/solution/INIT-XXX-001.md", "commit": "<sha>", "status": "unsigned"}
  ],
  "callouts": [],
  "rows": [{"id": "D1", "verdict": "PASS", "quote": "…"}, {"id": "D2", "verdict": "PASS", "quote": "…"},
           {"id": "D3", "verdict": "PASS", "quote": "…"}, {"id": "D4", "verdict": "PASS", "quote": "…"},
           {"id": "D5", "verdict": "PASS", "quote": "…"}, {"id": "D6", "verdict": "PASS", "quote": "…"},
           {"id": "D7", "verdict": "PASS", "quote": "…"}, {"id": "D8", "verdict": "PASS", "quote": "…"}],
  "outs": [{"repo": "shop-billing", "verdict": "agree", "note": "searched item.*, ItemStatus, /items: invoices only"}],
  "risks": [{"from": "CTR-02", "threatens": "REQ-01", "why": "the cancel trusts a caller id no repo verifies",
             "mitigation": "SLD-02 names where identity comes from"}],
  "sensitivity": [{"from": "CTR-01", "touches": "REQ-02", "why": "a new status value reaches every importer"}],
  "recommend": {"action": "pass", "reasons": [{"id": "1", "text": "D1–D8 PASS"}]},
  "handoff": {
    "stage": "review-solution", "outcome": "pass", "next": "<steps.review-solution.outcomes.pass>",
    "forge": {"title": "solution: <id>", "body-from": "docs/solution/<id>.md",
              "head_ref": "<kind>/<id>-solution", "base_ref": "<the integration branch>",
              "comment-from": "docs/solution/<id>-review.md",
              "includable": ["docs/impact/", "docs/solution/", "docs/contracts/ledger.yaml"]}
  }
}
```

| Key | Rule |
|---|---|
| `rows[]` | D1–D8 each with `verdict` (`PASS` / `FAIL`) and a `quote` from the files |
| `outs[]` | every out of the impact map: `agree` / `disagree` and a note naming what was searched |
| `risks[]` | `from` (a decision `SLD-nn` or contract `CTR-nn`), `threatens` (a `REQ-nn`), `why`, and a `mitigation` when one exists — an unmitigated risk FAILs D8 |
| `sensitivity[]` | where a small change ripples into a requirement; informs the reviewers of the contracts and specs |
| `recommend.action` | derived: a disagreed out → `impact`; any FAIL → `findings`; else `pass` |
| `handoff.forge` | on `pass`: the pull request's title, body, branch and first comment, every placeholder filled |
