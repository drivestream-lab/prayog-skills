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
    {"artifact": "prd", "repo": "<meta-repo>", "path": "docs/prd/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
    {"artifact": "impact", "repo": "<meta-repo>", "path": "docs/impact/INIT-XXX-001.md", "commit": "<sha>", "status": "unsigned"},
    {"artifact": "solution", "repo": "<meta-repo>", "path": "docs/solution/INIT-XXX-001.md", "commit": "<sha>", "status": "unsigned"},
    {"artifact": "solution-rival", "repo": "<meta-repo>", "path": "docs/solution/INIT-XXX-001-rival.md", "commit": "<sha>", "status": "unsigned"}
  ],
  "callouts": [],
  "read": ["docs/prd/INIT-XXX-001.md", "../<repo>/<path>"],
  "judge": {"mode": "new-chat"},
  "rival": {"rows": [{"id": "D1", "verdict": "PASS", "quote": "…"}], "q": "Q4", "chosen": "solution",
            "kept": [{"what": "the rival's switch lets the consumer ship dark", "from": "rival"}]},
  "code_access": ["workspace"],
  "rows": [{"id": "D1", "verdict": "PASS", "quote": "…"}, {"id": "D2", "verdict": "PASS", "quote": "…"},
           {"id": "D3", "verdict": "PASS", "quote": "…"}, {"id": "D4", "verdict": "PASS", "quote": "…"},
           {"id": "D5", "verdict": "PASS", "quote": "…"}, {"id": "D6", "verdict": "PASS", "quote": "…"},
           {"id": "D7", "verdict": "PASS", "quote": "…"}, {"id": "D8", "verdict": "PASS", "quote": "…"}],
  "outs": [{"repo": "<repo-d>", "verdict": "agree", "note": "its own records only",
            "searched": ["item.", "ItemStatus", "/items"]}],
  "risks": [{"from": "CTR-02", "threatens": "REQ-01", "why": "the change trusts a caller id no repo verifies",
             "mitigation": "SLD-02 names where identity comes from"}],
  "sensitivity": [{"from": "CTR-01", "touches": "REQ-02", "why": "a new status value reaches every importer"}],
  "recommend": {"action": "pass", "reasons": [{"id": "1", "text": "D1–D8 PASS", "rows": ["D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"]}]},
  "handoff": {
    "stage": "review-solution", "outcome": "pass",
    "forge": {"title": "solution: <id>", "body-from": "docs/solution/<id>.md",
              "comment-from": "docs/solution/<id>-review.md",
              "includable": ["docs/impact/", "docs/solution/", "docs/contracts/ledger.yaml"]}
  }
}
```

| Key | Rule |
|---|---|
| `rival` | `{rows, q, chosen, kept}`: the rival design scored on D1–D8 (`rows`, quotes read back); `q` the owner's answered `solution-choice` question; `chosen` `solution` or `rival` (the rival → `findings`); `kept` what the other design contributes (`missing-rival`, `unchosen-rival`) |
| `read` | every file read: this repo's paths, a clone beside it as `../<repo>/…` (`prayog-skills/references/code-access.md` § Read scope; `borrowed-answer`) |
| `judge` | `{mode, brief, at?}`: mode `new-chat` or `sub-agent` (`prayog-skills/references/judge-context.md`; `leaked-brief`) |
| `code_access` | the sources that read the code (`prayog-skills/references/code-access.md` § Record the source; at least one) |
| `rows[]` | D1–D8 each with `verdict` (`PASS` / `FAIL` / `ACCEPTED`) and a `quote` that occurs verbatim in a source paper, or `evidence` (a code citation read back) when the row rests on code (`unquoted-verdict`); an `ACCEPTED` row names `question` (its owner's, answered in person) and `reason`, and is copied into the signed paper's `callouts` |
| `outs[]` | every out of the impact map: `agree` with `searched` (the judge's own searches, run again by the check: `out-contradicted`) or `disagree` with `evidence` (the code that links it, read back) |
| `risks[]` | `from` (a decision `SLD-nn` or contract `CTR-nn`), `threatens` (a `REQ-nn`), `why`, and a `mitigation` when one exists — an unmitigated risk FAILs D8 |
| `sensitivity[]` | where a small change ripples into a requirement; informs the reviewers of the contracts and specs |
| `recommend.action` | derived: a disagreed out → `impact`; any FAIL (an `ACCEPTED` row is not one) → `findings`; else `pass` |
| `handoff.forge` | on `pass`: the pull request's title, body, the paths it carries and its first comment, every placeholder filled; its branches are the contract's (`prayog check` prints them) |
