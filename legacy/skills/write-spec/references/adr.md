# Architecture decision records

An engineering decision is recorded at the weight it deserves. `/write-spec`
gives every decision one `adr_disposition`; only `adr-required` decisions get
an ADR file. ADRs follow **MADR 4.0** (Markdown Architectural Decision
Records), which carries Nygard's original elements (title, status, context,
decision, consequences) and the decision rationale ISO/IEC/IEEE 42010 asks
for (options considered, drivers, rationale).

## Spec decision or ADR

Most decisions belong in the **spec** (`decisions`, usually `spec-only`):
behaviour, interfaces, inputs and outputs, data shapes, anything the PRD or
a contract already decided, and choices that follow the repo's conventions.
An **ADR** records an architectural decision a later initiative must know to
stay consistent. Expect few: often none, rarely more than two per
initiative.

**The ADR test** — all must hold:

1. **More than one viable option**: at least two options that each satisfy
   the PRD and its contracts. An option that breaks either is a strawman,
   not an option. Anything the PRD or a contract already decided has one
   option and is a spec decision.
2. **A difference at run time**: you can name how the system behaves
   differently under each option, grounded in the code you read.
3. **It outlives this initiative**: a later initiative needs the record to
   stay consistent, and reversing it is costly.
4. **One concern**: it records exactly one contract `adr_concern` —
   `security-model`, `process-topology`, `data-authority`,
   `integration-pattern` or `cross-cutting-convention` — and no other ADR of
   this initiative records the same concern. When an accepted ADR in
   `adr_dir` already covers the concern, the new one **supersedes** it
   (`overlapping-adr`).

| Disposition | When | Recorded |
|---|---|---|
| `spec-only` | **The default.** The ADR test fails, or the choice is local and easily reversed | the decision and its rationale in the spec |
| `adr-required` | The ADR test passes | the decision in the spec **and** an ADR file holding the architectural rationale — the spec never shrinks to a pointer |
| `deferred-with-default` | It can wait without blocking the waves | the spec names the **risk**, the **safe default** built now, and the **observable trigger** that reopens it |

**Who decides.** Facts, not judgment, decide when the tech lead is asked: a
decision that references a contract, shapes stored data, or is an interface
while the PRD declares untrusted input or personal data
(`unasked-disposition`); `adr` decisions always (`decision_kinds`, `ask:
always`). Being asked does not make it an ADR: the question recommends
`spec-only` unless the ADR test passes, and says which parts of the test it
passes. Other decisions may be dispositioned by `/write-spec`; the judge
scores every one (S4).

## File

`{adr_dir}/adr-{nnnn}-{slug}.md` — `adr_dir` from the repo's profile,
`nnnn` the next free four-digit number, `slug` lowercase words joined by
hyphens.

```markdown
---
status: proposed
date: YYYY-MM-DD
concern: <one adr_concern>
decision-makers: tech-lead
consulted: quality-engineer
informed: software-engineer
supersedes:
---

# <short title naming the problem and the chosen solution>

## Context and Problem Statement

<the forces at play, from this initiative: what exists (repo paths from the
grounding), what the PRD needs (REQ / CTR ids), why a decision is needed now>

## Decision Drivers

* <driver>
* <driver>

## Considered Options

* <option 1>
* <option 2>

## Decision Outcome

Chosen option: "<option 1>", because <rationale tied to the drivers>.

### Consequences

* Good, because <…>
* Bad, because <…>

### Confirmation

<how compliance is checked: a test, a review row, a structural check>

## Pros and Cons of the Options

### <option 1>

* Good, because <…>
* Bad, because <…>

### <option 2>

* Good, because <…>
* Bad, because <…>

## More Information

<REQ / CTR ids, the spec decision id, related or superseded ADRs>
```

## Rules

1. `status` is a contract `adr_status`: `proposed` → `accepted`, or
   `rejected`; later `deprecated`, or `superseded` with `superseded-by:`
   naming the newer ADR file. An ADR becomes `accepted` when the tech
   lead's answer is clerked.
2. An **accepted ADR is never edited**. A changed decision is a new ADR
   whose `supersedes:` names the old file; the old one turns `superseded`.
3. At least two considered options, each satisfying the PRD and its
   contracts; the chosen option is one of them; every option has its pros and
   cons; consequences name at least one good and one bad.
4. An ADR never decides what a user sees. It cites REQ / CTR ids and does not
   restate or change their behaviour; a decision that needs new user-visible
   behaviour is a PRD the spec lane rejects (S10, "PRD rejected: re-triage").
5. `prayog lint adr` checks the structure; whether the trade-off is real is the
   judge's row (`/review-spec` S4).
