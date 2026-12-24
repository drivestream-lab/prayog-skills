# Judge context (every row judge, the red team and the comparison)

A judge that drafted the work grades its memory, not the files; a red team
that drafted what it attacks writes a straw man; a comparison by a candidate's
author favours it. Each runs in **another context than the author's**: a new
chat, or a sub-agent given only the files.

If this chat wrote the work, launch the run as a **sub-agent** when the
runtime can, with exactly this brief and nothing else — no summary, no
reasons, no view of the work:

`Run /<skill> <args> in the repo at <path>. Read only the files your read scope allows; you have no other context.`

`/<skill> <args>` is the run's own invocation as its skill names it (for
example `/review-solution INIT-XXX-001`, `/write-solution-red INIT-XXX-001`). `<path>` is the repo's absolute path,
so a sub-agent that does not start in the repo finds it; it is the brief's only
variable part, and it may be left out with its words (`in the repo at`).
Otherwise end the run with that invocation as the next step, in a new chat.

A row judge records `judge {mode: new-chat | sub-agent, brief, at?}` in its
manifest (contract `judge_mode`). The check refuses a missing mode, and a
sub-agent brief that is not exactly the sentence above (`leaked-brief`).
