# Judge context (every row judge)

A judge that drafted the work grades its memory, not the files. A judge runs
in **another context than the author's**: a new chat, or a sub-agent given
only the files.

If this chat wrote the work, launch the judge as a **sub-agent** when the
runtime can, with exactly this brief and nothing else — no summary, no
reasons, no view of the work:

`Run /<judge> <args> in the repo at <path>. Read only the files your read scope allows; you have no other context.`

`<judge> <args>` is the judge's own invocation as its skill names it (for
example `/review-solution INIT-XXX-001`). `<path>` is the repo's absolute path,
so a sub-agent that does not start in the repo finds it; it is the brief's only
variable part, and it may be left out with its words (`in the repo at`).
Otherwise end the run with the judge as the next step, in a new chat.

The judge records `judge {mode: new-chat | sub-agent, brief, at?}` in its
manifest (contract `judge_mode`). The check refuses a missing mode, and a
sub-agent brief that is not exactly the sentence above (`leaked-brief`).
