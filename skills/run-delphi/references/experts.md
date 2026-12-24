# Delphi experts (the panel of `/run-delphi`)

The panel is recruited once, before round 1, and kept for every round. Each expert
is a **separate agent in its own context** (a sub-agent, as
`prayog-skills/references/judge-context.md` separates a judge from an author), so
no expert reads another's assessment of the current round before posting its own.

## The three standing experts

| Expert (`role`) | Mandate | Evidence it looks for |
|---|---|---|
| **domain** | competitor products, user flows, domain conventions and defaults | competitor product docs and help pages, published feature descriptions, industry conventions for the domain's workflows |
| **technology** | tech stack, security, privacy, data modelling, integration behaviour, feasibility | vendor and platform documentation, security guidance (for example input handling and secret storage), data-protection texts, integration docs |
| **business** | operations, fulfilment, sales, retention, support, statutory and audit duties | operations guides, benchmarks, statutes and regulations on records and retention, support practice |

Add a **specialist** (`specialist-<field>`, for example clinical, legal, hardware,
safety) only when the PRD's domain needs expertise none of the three holds. A
specialist follows the same brief and counts as one more expert.

## The expert brief (given to each expert, nothing else)

```text
You are the <role> expert on the Delphi panel for <id>, round <n>.
Read: docs/prd/<id>/1.md, docs/outline/<id>.md, docs/intake/<id>.md,
docs/delphi/<id>/rounds/<n>/blockers.md, and — from round 2 on — the previous
round's discussion and report. Do not read any other expert's assessment of this
round.
Your mandate: <the row above>.
For every key blocker, and every advisory item you can speak to, research web
and data sources and write the three-step solution walk:
  1. Identical solution in the domain? yes / partial / no — what exists, with
     the real URLs you retrieved in this run.
  2. Practicality: high / medium / low — fit to this product's actors,
     operations and stated appetite.
  3. Feasibility: high / medium / low — buildable and operable within scope.
Then give your proposed answer, your confidence, any veto (feasibility,
security, safety, legal) with its reason, and new sub-questions you found.
Where the item is the PM's (a kill assumption, the problem's evidence, scope
appetite, the kill line), give benchmarks only and write "PM decides".
Never invent a URL, a competitor feature, a statute or a benchmark. Say which
jurisdiction you assumed.
Write docs/delphi/<id>/rounds/<n>/expert-<role>-assessment.md from the
assessment template in protocol.md.
```

In the discussion, each expert receives the same brief plus every assessment of
the round, and writes its response to the disagreements and trade-offs into
`discussion.md`, in its own section.
