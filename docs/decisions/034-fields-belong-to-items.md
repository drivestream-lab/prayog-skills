# 034. A field always belongs to an item, and `field-when` may watch the same item

Agreed: 24 December 2026. Replaces decision 024 on what `field-when` watches.

## Choice

The paper shape keeps one rule: a field belongs to an item. So the brief's Appetite is a section holding one item with `Time` and optional `Cost`. `field-when` requires a field when another field has a given value, and that other field is a header field or a field of the same item. A section that `section-required` does not name is optional, so a paper with no known risk or no open question leaves the section out. The rule types stay at twelve.

## Options tested

- Fields directly under a section, with a new rule type to require them.
- A thirteenth rule type for "a bet names its measure".
- Make "a bet names its measure" a judgement.
- One item for Appetite, and a wider `field-when`.

## Evidence

Section-level fields would give the reader and every rule type a second shape to handle for one section of one paper. Whether a risk of kind bet has a measure is something a script can decide, so by constitution rule 5 the command decides it. An empty Risks section cannot pass a rule that says sections are not empty, and "None" typed under a heading is noise a reviewer then has to read.
