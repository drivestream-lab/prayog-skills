# 005. A check that cannot read its input refuses

Agreed: 24 December 2026.

## Choice

Exit codes are 0 pass, 1 findings, 2 refused. A missing or unreadable input is 2, never 0. Every finding is reported, not only the first.

## Options tested

- Skip what cannot be read.
- Refuse.

## Evidence

In the peela walks on rc.9.2 guards passed when their input was missing, and `check` stopped at the first finding, which cost a round per finding.
