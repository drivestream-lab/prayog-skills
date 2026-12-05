---
status: accepted
date: 2026-12-04
concern: cross-cutting-convention
decision-makers: tech-lead
consulted: quality-engineer
informed: software-engineer
supersedes:
---

# Return refusals of CTR-01 as a typed error body

## Context and Problem Statement

CTR-01 has no error shape today: `src/app/routes.py` returns only the name (grounding GRI-02). REQ-02 needs refusals the consumer can tell apart.

## Decision Drivers

* the consumer must tell a refusal from a failure
* one shape for every error of CTR-01

## Considered Options

* typed error body
* status code only

## Decision Outcome

Chosen option: "typed error body", because the consumer can show the reason without guessing.

### Consequences

* Good, because every refusal carries its reason code.
* Bad, because the consumer must parse one more shape.

### Confirmation

ACT-02 asserts the error body on a refused name.

## Pros and Cons of the Options

### typed error body

* Good, because reasons are explicit.
* Bad, because the body grows.

### status code only

* Good, because nothing new to parse.
* Bad, because two refusals look the same.

## More Information

REQ-02, CTR-01, SDC-02.
