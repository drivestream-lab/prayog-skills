# Plan review schema (`docs/plan/{id}-review.md`, in the solution-design repo)

## Sections

| Section | Holds |
|---|---|
| `## rows` | P1–P6: verdict, the quote it rests on, and what fails |
| `## critical-path` | the chain of waves the finish waits on, and any avoidable wait in it |
| `## callouts` | what was not as it should be (`prayog-skills/references/sources.md`) |
| `## recommendation` | the action the rows give, and the numbered reasons |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001", "round": 1,
  "sources": [
    {"artifact": "plan", "repo": "<design-repo>", "path": "docs/plan/INIT-XXX-001.md", "commit": "<sha>", "status": "unsigned"},
    {"artifact": "solution", "repo": "<design-repo>", "path": "docs/solution/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
    {"artifact": "work-manifest", "repo": "<consumer-repo>", "path": "docs/spec/INIT-XXX-001/manifest.yaml", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [],
  "judge": {"mode": "new-chat"},
  "rows": [{"id": "P1", "verdict": "PASS", "quote": "…"}, {"id": "P2", "verdict": "PASS", "quote": "…"},
           {"id": "P3", "verdict": "FAIL", "quote": "<consumer-repo> W2: TSK-W2-01 turns <flag> on"},
           {"id": "P4", "verdict": "PASS", "quote": "…"}, {"id": "P5", "verdict": "PASS", "quote": "…"},
           {"id": "P6", "verdict": "PASS", "quote": "…"}],
  "critical_path": ["<lib-repo> W1", "<provider-repo> W1", "<consumer-repo> W2"],
  "recommend": {"action": "findings", "reasons": [{"id": "1", "text": "P3: <consumer-repo> W2 switches <the feature> on before <provider-repo> W1 is live", "rows": ["P3"]}]},
  "handoff": {"stage": "review-plan", "outcome": "findings"}
}
```

| Key | Rule |
|---|---|
| `judge` | `{mode, brief, at?}`: mode `new-chat` or `sub-agent` (`prayog-skills/references/judge-context.md`; `leaked-brief`) |
| `rows[]` | P1–P6 each with `verdict` (`PASS` / `FAIL` / `ACCEPTED`) and a `quote`; an `ACCEPTED` row names `question` (its owner's, answered in person) and `reason`, and is copied into the signed paper's `callouts` |
| `critical_path` | the waves the finish waits on, in order |
| `recommend.action` | derived: any FAIL (an `ACCEPTED` row is not one) → `findings`, else `pass` |
| `handoff.forge` | on `pass`: the pull request's title, body, paths and first comment; its branches are the contract's (`prayog check` prints them) |
