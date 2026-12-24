# 038. Three classes of paper, and one way for each thing to change

Agreed: 24 December 2026.

## Choice

Each format says how long its paper is kept. Standing papers belong to the programme and change by PR for its whole life. Record papers belong to an item, are frozen when approved and are never removed. Working papers, the reviews and challenges, are removed by close-item's PR when the item closes. A record never links to a working paper. Six things change, each in one stated way: the harness, a format, an approved paper, a standing paper, the programme's settings, and the design itself. This is part of the architecture, in `docs/architecture.md` sections 9 and 10.

## Options tested

- Keep every paper for ever.
- Decide what to remove item by item.
- A class on each format, and removal by PR at close.

## Evidence

At rc.9.2, 39 of 44 kinds of paper left the branch, with the rule spread over a contract file and the skills, and one item's papers lay in about 12 top-level folders. Keeping everything buries the decisions under the reviews that led to them. A class in the format is data, so the command and the tests can use it. The person stated on 24 December 2026 that version and change management belong to the architecture, and that working papers and papers to preserve must be told apart.
