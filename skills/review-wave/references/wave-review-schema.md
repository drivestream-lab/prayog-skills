# Wave review schema (`docs/spec/{id}/closeout/reviews/W{wave}.md`)

## Sections

| Section | Holds |
|---|---|
| `## rows` | W1–W5: verdict, the quote it rests on, and what fails |
| `## claims` | one line per requirement the closeout claims: evidenced (the test that proves it) or unevidenced (what is missing) |
| `## callouts` | what was not as it should be (`prayog-skills/references/sources.md`) |
| `## recommendation` | the action the rows and claims give, and the numbered reasons |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001", "wave": 1, "round": 1,
  "sources": [
    {"artifact": "closeout", "repo": "<consumer-repo-b>", "path": "docs/spec/INIT-XXX-001/closeout/W1.md", "commit": "<sha>", "status": "unsigned"},
    {"artifact": "test-cases", "repo": "<consumer-repo-b>", "path": "docs/spec/INIT-XXX-001/test-cases.md", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [],
  "judge": {"mode": "new-chat"},
  "rows": [{"id": "W1", "verdict": "PASS", "quote": "…"},
           {"id": "W2", "verdict": "FAIL", "quote": "REQ-04: TCS-003 calls handle() and checks send() was called"},
           {"id": "W3", "verdict": "PASS", "quote": "…"}, {"id": "W4", "verdict": "PASS", "quote": "…"},
           {"id": "W5", "verdict": "PASS", "quote": "…"}],
  "claims": [{"req": "REQ-04", "verdict": "unevidenced",
              "evidence": "no test measures the 5-minute bound; TCS-003 only checks that an email is sent"}],
  "recommend": {"action": "findings", "reasons": [{"id": "1", "text": "W2: REQ-04's 5-minute bound is not proven", "rows": ["W2"]}]},
  "handoff": {"stage": "review-wave", "outcome": "findings"}
}
```

| Key | Rule |
|---|---|
| `judge` | `{mode, brief, at?}`: mode `new-chat` or `sub-agent` (`prayog-skills/references/judge-context.md`; `leaked-brief`) |
| `rows[]` | W1–W5 each with `verdict` (`PASS` / `FAIL` / `ACCEPTED`) and a `quote`; an `ACCEPTED` row names `question` (its owner's, answered in person) and `reason`, and is copied into the signed paper's `callouts` |
| `claims[]` | every requirement the closeout claims: `evidenced` with the test that proves it, or `unevidenced` with what is missing |
| `recommend.action` | derived: any FAIL (an `ACCEPTED` row is not one) or an unevidenced claim → `findings`, else `pass` |
