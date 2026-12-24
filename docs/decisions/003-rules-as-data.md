# 003. Paper rules are data, read by one general checker

Agreed: 24 December 2026.

## Choice

Each kind of paper has one format file with its sections, attributes, size limit and path. One checker applies a short fixed list of rule types to any format. A rule no type can express is a judgement.

## Options tested

- A Python module of rules per paper, as in rc.9.2.
- A full rule language.
- A fixed list of rule types over format files.

## Evidence

rc.9.2 has 8,521 lines of rules, 1,239 of them for the PRD alone, and the same rule often also sits in skill text: about 15 rules were only in code, about 12 contradicted the text and about 11 were never enforced. The trial slice expressed 28 command-checked attributes of three formats with ten rule types in under 200 lines.
