# 042. A section the format does not define is refused

Agreed: 24 December 2026, by the lead, from the review of the phase 0 PR.

## Choice

`check` refuses a paper that has a `##` title its format does not define, with the code `unknown-section`, and names every such title in the message. The same refusal covers a `- **Field:**` line that belongs to no item.

## Options tested

- Ignore unknown sections, as the first build did.
- Report them as a finding of the format's `section-required` attribute.
- Refuse.

## Evidence

Tried on the phase 0 build: a brief whose Risks section was titled `## Risk` and whose risk had the kind `wild` passed with exit 0, because no rule looked at a section it did not know. That is a check passing on input it could not read, which constitution rule 10 forbids. A finding would need an attribute to carry the code, and the review format has no `section-required` attribute, so that route needs a made-up attribute in some formats. A refusal needs none, works for every format, and keeps the promise that a planted case gives exactly its own code. The size case that pads a paper with a `## Appendix` section must pad inside a section the format defines.
