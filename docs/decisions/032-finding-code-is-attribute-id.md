# 032. A finding code is the attribute id

Agreed: 24 December 2026, as part of phase 0.

## Choice

When `check` reports a finding, the code it prints is the id of the attribute that failed. A planted case names that same id. `checklist` lists those ids. A refusal is not a finding: it has its own short list of codes, and each of those codes has a test.

## Options tested

- A separate finding-code list beside the attribute ids.
- One id for both the attribute and the finding.

## Evidence

The PRD states that a finding code is the id of the attribute that failed, so `check`, a planted case and `checklist` name the same thing. Two lists would drift, which is the fault decision 006 was written to stop. The refusal codes used from phase 0 are NO-FILE, NO-HEADER, BAD-HEADER, UNKNOWN-PAPER, BAD-FORMAT-VERSION, UNKNOWN-RULE and BAD-FORMAT.
