# Contract schema (`contracts/{id}-{contract}/v{version}/contract.md`, in the provider repo)

One version of one interface, written so a consumer can build against it
without asking the provider anything. The id is written in full (`{id}-{contract}`):
the contract outlives its item.

## Sections

| Section | Holds |
|---|---|
| `## summary` | what this version promises and to whom, and the PRD requirements it serves |
| `## operations` | each operation (API) or message (event) a consumer uses: name, input, output, when it happens |
| `## fields` | every field: type, required or optional, example, constraint (format, pattern, range, the closed or extensible set of values) |
| `## errors` | each error a consumer must handle: when, its code and body, what the consumer should do |
| `## examples` | request → response or message pairs, each in the spec and runnable against it, served as the stub |
| `## compatibility` | against the previous version of the same interface: what was added, what (if anything) breaks, and why it cannot be an extension |
| `## stub` | how consumers serve the spec as their stub (the programme's tool, or `prayog stub <spec>`), and how the examples are replayed against it |
| `## callouts` | what was not as it should be (`prayog-skills/references/sources.md`) |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001", "contract": "CTR-02", "api": "<provider-repo>-api", "version": 2, "type": "api",
  "provider": "<provider-repo>", "consumers": ["<consumer-repo>"],
  "sources": [
    {"artifact": "solution", "repo": "<meta-repo>", "path": "docs/solution/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
    {"artifact": "prd", "repo": "<meta-repo>", "path": "docs/prd/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"}
  ],
  "callouts": [],
  "read": ["docs/prd/INIT-XXX-001.md", "../<repo>/<path>"],
  "code_access": ["workspace"],
  "fields": [
    {"name": "<operation>.<entity>_id", "type": "string", "required": true, "example": "<id>", "constraint": "<pattern>"},
    {"name": "<entity>.status", "type": "string", "required": true, "example": "<state-b>",
     "values": ["<state-a>", "<state-b>", "<state-c>"], "extensible": true},
    {"name": "<entity>.<changed>_at", "type": "string", "required": false, "example": "<timestamp>", "constraint": "RFC 3339"}
  ],
  "errors": ["409 <not_allowed>: <why the entity's state refuses it> — show why, refresh the status"],
  "examples": ["<call with an allowed id> → 200 {status: <state-b>}", "<call with a refused id> → 409 <not_allowed>"],
  "spec": "contracts/INIT-XXX-001-CTR-02/v2/openapi.yaml",
  "stub_run": {"command": "<the repo's command that replays every example against the stub at {url}>"},
  "breaking": false,
  "handoff": {"stage": "write-contract", "outcome": "pass"}
}
```

| Key | Rule |
|---|---|
| `read` | every file read: this repo's paths, a clone beside it as `../<repo>/…` (`prayog-skills/references/code-access.md` § Read scope; `borrowed-answer`) |
| `code_access` | the sources that read the code (`prayog-skills/references/code-access.md` § Record the source; at least one) |
| `sources`, `callouts` | `prayog-skills/references/sources.md` — the solution is mandatory; the PRD optional |
| `api`, `version`, `consumers`, `breaking` | as the signed solution's envelope for this CTR; a difference is a question, not an edit |
| `fields[]` | every field a consumer uses: `name` (`<operation or message>.<field>`), `type`, `required`, `example`, and a `constraint` where a value is limited; a set of values names them in `values` and says whether it is `extensible` (consumers must accept values they do not know) |
| `errors[]`, `examples[]` | every error a consumer handles; examples that cover each operation and each error |
| `spec` | the OpenAPI (api) or AsyncAPI (event) file, with every example in it: it is the stub consumers build against, never a hand-written one (`missing-spec`); a schema contract names its JSON Schema; a library has none |
| `stub_run` | api and event: `command`, run from the repo root with `{url}` (the served stub), replays every example and exits 0 only when each returns what it promises. The check serves the spec (the programme's `stub_tools`, else `prayog stub`), runs it and stops the stub (`unrun-stub`, `stub-not-served`, `failed-stub-run`); a count is never reported |
| `folded` | (optional) the decision packet's ids (`Q2`) whose owner's changed answer this contract has folded (`prayog-skills/references/decision-packet.md` § The author) |
| `breaking` | computed against the previous version of the same `api`, never chosen: a field gone, a type changed, an optional field made required, a required field added to a request, or a value added to a closed set |
