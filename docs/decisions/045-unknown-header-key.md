# 045. A header key the format does not define is a finding

Agreed: 25 December 2026, by the lead, from the review of the phase 1 PR.

## Choice

`check` reports each header key that no rule of the paper's format names, as a finding of the format's `header-field` attribute. `record` writes an item-record file only when the paper's format defines `status` and the paper belongs to an item. It decides from the format, never from the header in front of it.

## Options tested

- Accept unknown keys, as the build did.
- Refuse, as decision 042 does for an unknown section.
- A finding.

## Evidence

In the agent tests of phase 1, 34 of 100 reviews carried a `status` and 60 an `id`, against decision 041, and `check` passed them all. A review with a status can then be taken for a paper of the item. This differs from an unknown section, where rules silently did not run, so the paper could not be read as its format describes and a refusal was right. Here the paper is fully read and holds something it should not, which is what a finding is for, and the writer sees every such key in one run. Every format has a `header-field` attribute, so no new attribute or rule type is needed.
