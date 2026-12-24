# Flow

An item starts as a raw intake. shape-item writes the brief. When the brief is approved, write-requirements writes the PRD. review-paper reviews any paper that is in review, including a context file asked for by its path.

`prayog next` names the one next step. A person or an agent does that step, runs `prayog check`, and calls `prayog record`.

A paper is approved when its PR has one approving review by someone other than the author, and GitHub merges it. The header status `approved` is the writer's proposal in that PR.

A third review round is not offered. A person can record an override, and `next` then offers one more round.
