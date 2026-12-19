# Contract review schema (`docs/contracts/{id}/{contract}-review.md`, in the provider repo)

## Sections

| Section | Holds |
|---|---|
| `## rows` | I1–I5: verdict, the quote it rests on, and what fails |
| `## consumers` | one block per consumer: its real use (the call site, handler or spec line), and whether the contract fits it |
| `## stub` | what the check's replay of the examples against the served spec printed, and what it shows |
| `## callouts` | what was not as it should be (`prayog-skills/references/sources.md`) |
| `## recommendation` | the action the rows give, and the numbered reasons |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001", "contract": "CTR-02", "api": "<provider-repo>-api", "version": 2, "round": 1,
  "sources": [
    {"artifact": "contract", "repo": "<provider-repo>", "path": "contracts/INIT-XXX-001-CTR-02/v2/contract.md", "commit": "<sha>", "status": "unsigned"},
    {"artifact": "solution", "repo": "<meta-repo>", "path": "docs/solution/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [],
  "read": ["docs/prd/INIT-XXX-001.md", "../<repo>/<path>"],
  "judge": {"mode": "new-chat"},
  "code_access": ["workspace"],
  "rows": [{"id": "I1", "verdict": "PASS", "quote": "…"}, {"id": "I2", "verdict": "PASS", "quote": "…"},
           {"id": "I3", "verdict": "PASS", "quote": "…"}, {"id": "I4", "verdict": "PASS", "quote": "…"},
           {"id": "I5", "verdict": "PASS", "quote": "…"}],
  "consumers": [{"repo": "<consumer-repo>", "verdict": "fits",
                 "evidence": {"at": "<consumer-repo>@<sha>", "path": "<client file>", "line": 4, "quote": "<the call as written>"},
                 "note": "reads status and id; both promised"}],
  "recommend": {"action": "pass", "reasons": [{"id": "1", "text": "I1–I5 PASS", "rows": ["I1", "I2", "I3", "I4", "I5"]}]},
  "handoff": {
    "stage": "review-contract", "outcome": "pass",
    "forge": {"title": "contract: <id> CTR-02 v2", "body-from": "contracts/<id>-CTR-02/v2/contract.md",
              "comment-from": "docs/contracts/<id>/CTR-02-review.md", "includable": ["contracts/<id>-CTR-02/v2/"]}
  }
}
```

| Key | Rule |
|---|---|
| `read` | every file read: this repo's paths, a clone beside it as `../<repo>/…` (`prayog-skills/references/code-access.md` § Read scope; `borrowed-answer`) |
| `judge` | `{mode, brief, at?}`: mode `new-chat` or `sub-agent` (`prayog-skills/references/judge-context.md`; `leaked-brief`) |
| `code_access` | the sources that read the code (`prayog-skills/references/code-access.md` § Record the source; at least one) |
| `rows[]` | I1–I5 each with `verdict` (`PASS` / `FAIL` / `ACCEPTED`) and a `quote`; an `ACCEPTED` row names `question` (its owner's, answered in person) and `reason`, and is copied into the signed paper's `callouts` |
| `consumers[]` | every consumer the contract names: `fits` / `misfits` with the line of its code or spec that shows it (`evidence`, read back with git: `prayog-skills/references/code-access.md`), or `unread` when its code could not be read — then its team's fit question (kind `contract-fit`, `asked-to` the repo) is in the contract's log (`unasked-consumer`) |
| I3 | rests on running the examples: the check serves the spec and runs the contract's `stub_run.command` itself; the review reports no count |
| `recommend.action` | derived: any FAIL (an `ACCEPTED` row is not one) → `findings`, else `pass` |
| `handoff.forge` | on `pass`: the pull request's title, body, paths and first comment; its branches are the contract's (`prayog check` prints them) |
