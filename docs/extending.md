# Extending

To add an attribute:

1. Write a planted-fault case under `evals/` that triggers only that fault.
2. Add the attribute to the format file. That file is the only home of the rule.
3. Run `python3 tests/generate_docs.py`, then the suite. A judgement case must pass `check` clean.

To add a format, add the format file, a clean base, and a case for every attribute.

To add a skill, add `skills/<name>/SKILL.md`. The skill asks `.prayog/bin/prayog next`, holds judgement only, and ends with `.prayog/bin/prayog record`. It never names the path of a paper, an attribute id, a server or `gh`. The one path it may hold is `.prayog/bin/prayog`. A change to a skill or a format also changes `evals/`.

## Worked example

Add a judgement attribute that a brief names why the work is needed now.

1. Write `evals/brief/cases/brief-no-why-now.toml`. It plants one fault: the problem never says why now. The case names the attribute and the words a review must quote.
2. Add the attribute to `formats/brief.toml`, with `kind = "judgement"` and a statement a reviewer can apply.
3. Run `python3 tests/generate_docs.py`, then `python3 -m unittest discover -s tests -t .`. The planted case must pass `check` with no findings, because the command cannot judge why now. Then run the reviewer on that case.

The same three steps add a rule the command can check: the planted case must then fail `check` with that attribute's id, and with no other id.
