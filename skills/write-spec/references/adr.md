# Architecture decision records

An engineering decision is recorded at the weight it deserves. `/write-spec`
gives every decision one `adr_disposition`; only `adr-required` decisions get
an ADR file. ADRs follow **MADR 4.0** (Markdown Architectural Decision
Records), which carries Nygard's original elements (title, status, context,
decision, consequences) and the decision rationale ISO/IEC/IEEE 42010 asks
for (options considered, drivers, rationale).

## Disposition

| Disposition | When | Recorded |
|---|---|---|
| `adr-required` | **All three** hold: (1) independent implementers could choose incompatibly; (2) the answer is not obvious from compliant code and the repo's rules; (3) a real trade-off exists — you can name the **difference in system behaviour** between the options, grounded in the code you read. **And** at least one: it crosses modules or services, touches security or privacy, chooses data or storage authority or deployment shape, is hard to reverse, constrains later initiatives, or departs from the repo's rules on purpose. | an ADR file, plus the decision in the spec |
| `tdd-only` | A local, easily reversed choice already bounded by the repo's rules. | the decision and its rationale in the spec |
| `deferred-with-default` | It can wait without blocking the waves. | the spec names the **risk**, the **safe default** built now, and the **observable trigger** that reopens it |

Criterion (3) is not a checkbox. "One ADR or three" is not a trade-off; nor
is any choice where every option behaves the same at run time. If no
behaviour difference can be named, the decision is `tdd-only` — or the
grounding has surfaced a different question underneath; record that one.

`adr` decisions are owned by the **tech-lead** (`decision_kinds`, `ask:
always`): `/write-spec` drafts the options and recommends; the tech lead
decides through a question in `docs/spec/{id}/questions.md`.

**Who picks the disposition.** Facts, not judgment, decide when the tech
lead does: a decision that references a contract, shapes stored data, or is
an interface while the PRD declares untrusted input or personal data is put
to the tech lead with a recommended disposition (`unasked-disposition`).
Other decisions may be dispositioned by `/write-spec`; the judge scores every
one (S4).

## File

`{adr_dir}/adr-{nnnn}-{slug}.md` — `adr_dir` from the repo's profile,
`nnnn` the next free four-digit number, `slug` lowercase words joined by
hyphens.

```markdown
---
status: proposed
date: YYYY-MM-DD
decision-makers: tech-lead
consulted: quality-engineer
informed: software-engineer
supersedes:
---

# <short title naming the problem and the chosen solution>

## Context and Problem Statement

<the forces at play, from the grounding: what exists, what the PRD needs
(REQ / CTR ids only), why a decision is needed now>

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
3. At least two considered options; the chosen option is one of them; every
   option has its pros and cons; consequences name at least one good and one
   bad.
4. An ADR never decides what a user sees. It cites REQ / CTR ids and does not
   restate or change their behaviour; a decision that needs new user-visible
   behaviour goes back to the PM (`review_action: back-to-pm`).
5. `adr_lint.py` checks the structure; whether the trade-off is real is the
   judge's row (`/review-spec` S4).
