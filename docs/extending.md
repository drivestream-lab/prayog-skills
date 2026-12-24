# Extending

To add an attribute:

1. Write a planted-fault case under `evals/` that triggers only that fault.
2. Add the attribute to the format file. That file is the only home of the rule.
3. Run the suite. A judgement case must pass `check` clean.

To add a format, add the format file, a clean base, and a case for every attribute.

To add a skill, add `skills/<name>/SKILL.md`. The skill asks `prayog next`, holds judgement only, and ends with `prayog record`. It never names a path, an attribute id, a server or `gh`. A change to a skill or a format also changes `evals/`.
