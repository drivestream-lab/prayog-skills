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
| `## examples` | request → response or message pairs a consumer can replay, each also in the spec |
| `## compatibility` | against the previous version of the same interface: what was added, what (if anything) breaks, and why it cannot be an extension |
| `## callouts` | what was not as it should be (`prayog-skills/references/sources.md`) |
| `## manifest` | the json below |

## Manifest

```json
{
  "item": "INIT-XXX-001", "contract": "CTR-02", "api": "<provider-repo>-api", "version": 2, "type": "api",
  "provider": "<provider-repo>", "consumers": ["<consumer-repo>"],
  "sources": [
    {"artifact": "solution", "repo": "<design-repo>", "path": "docs/solution/INIT-XXX-001.md", "commit": "<sha>", "status": "signed"},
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
| `fields[]` | every field a consumer uses: `name` (`<operation or message>.<field>`), `type`, `required`, `example`, `in` (api: `request` or `response`), and a `constraint` where a value is limited; a set of values names them in `values` and says whether it is `extensible` (consumers must accept values they do not know) |
| `errors[]`, `examples[]` | every error a consumer handles; examples that cover each operation and each error |
| `spec` | api and event: the machine-readable spec, in the format the team uses (OpenAPI, AsyncAPI, protobuf, a frame layout…), with every example in it unchanged (`missing-spec`); whether it agrees with the fields is the review's I2. A schema contract may name one; a library has none |
| `folded` | (optional) the decision packet's ids (`Q2`) whose owner's changed answer this contract has folded (`prayog-skills/references/decision-packet.md` § The author) |
| `assumptions` | (optional; empty when the lane raised none and was handed none) the register: every assumption this paper rests on and every one handed to this lane, in the shape and with the closes `prayog-skills/references/assumptions.md` defines (`bad-register`, `assumption-unclosed`) |
| `review` | written by the owner's review before the gate (`gates.contract.review`: every open assumption and unanswered question the sweep finds, answered in the contract's packet), never by this skill (`review-unresolved`) |
| `breaking` | computed from the fields of the previous version of the same `api`, never chosen: a field gone, a type changed, an optional field made required, a value added to a closed set, or a required field added to what consumers send (an api field not marked `in: response`; any schema field) |
