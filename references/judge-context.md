# Judge context (every row judge, and the rival design's author)

A judge that drafted the work grades its memory, not the files; a rival
written by the author of what it rivals is a straw man. Both run in **another
context than the author's**: a new chat, or a sub-agent given only the files.

If this chat wrote the work, launch the run as a **sub-agent** when the
runtime can, with exactly this brief and nothing else — no summary, no
reasons, no view of the work:

`Run /<skill> <args> in the repo at <path>. Read only the files your read scope allows; you have no other context.`

`/<skill> <args>` is the run's own invocation as its skill names it (for
example `/review-solution INIT-XXX-001`, `/write-solution INIT-XXX-001 --rival`). `<path>` is the repo's absolute path,
so a sub-agent that does not start in the repo finds it; it is the brief's only
variable part, and it may be left out with its words (`in the repo at`).
Otherwise end the run with that invocation as the next step, in a new chat.

The judge records `judge {mode: new-chat | sub-agent, brief, at?}` in its
manifest (contract `judge_mode`); the rival's author records the same as
`author`. The check refuses a missing mode, and a
sub-agent brief that is not exactly the sentence above (`leaked-brief`).
