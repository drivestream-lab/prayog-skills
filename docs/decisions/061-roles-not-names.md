# 061. Papers record roles, not names

Settled 28 December 2026. The person asked: "instead of using human name we should be using roles". The exact form is the design lead's.

## Choice

No paper and no context file holds a person's name. `Decided by` is `<role>, by a person` or `by an agent`, and the date, with `passed on by <role>` where it applies. `said:` is a role and a date. A standing choice is decided by a role. An agent still never passes a decision on and never writes `said:` for itself.

## Why

- The rules use only the role and whether a person or an agent held it.
- A name goes stale when the holder changes, and is personal data in a file many people and agents read.
- It means nothing when an agent holds the role, which is the organisation this is built for.
- Who it was is not lost: the programme's settings list who may hold a role, git and the PR say who wrote and approved, and the run record keeps the identity of the checkout.

## What it replaces

The names in decision 059's form of a passed-on decision and in PRD 6.1. The tests that a skill's name is not written as a person's name are no longer needed. The examples in older decision files stay as history.

## What it costs

When two people may hold one role, the paper alone does not say which of them answered. The run record of that session does.

## Added the same day

The brief's header loses its required key `sponsor`, which held a name. The programme's settings say who holds the role.
