# Code access (the design lanes and grounding)

How a skill reads the programme's code, and how its paper says which source
answered. A code-graph tool is configured on the agent's runtime (by the person
or by the governor), never by the setup, so the skill's own first step is the
check that works.

## The order

Use, in this order, what the session has:

1. a **code-graph tool** in this session (callers, subscribers, importers): it
   follows links text cannot;
2. the **workspace**: the programme's repos cloned beside this one (`../<repo>`);
3. **code search** on the forge (`prayog-skills/references/forge-reads.md`, code
   search): text only.

With none of them, **stop** (`prayog-skills/references/stop.md`): "Code access
is not available: clone the programme's repos beside this repo, or enable a
code-graph tool in this session." With some repos unreadable, go on and call
each one out (`sources.md`); a paper that rows repos marks them `access:
catalog-only`.

## Read scope

Every design paper declares what it read in its manifest's `read`: this
repo's paths, and a clone beside it as `../<repo>/…`. Another item's papers,
the harness and the agent runtimes' files are never read (`borrowed-answer`).

## What is never evidence

Harness files mention every requirement and prove nothing: never cite or
search the paths in contract `code_access.exclude` (`harness-evidence`).

## Record the source

Every design paper names the sources that answered in its manifest's
`code_access` (contract `code_access.sources`; at least one, `no-code-access`).
A paper from the catalogue alone is a guess.

## The evidence, not the tool

A citation is `{at: "<repo>@<commit>", path, line, quote}`, whatever source
found it. The checks read it back with git on the repo's integration branch
(`unverified-evidence`), so a judge checks the evidence, never which tool
produced it.

## What text cannot settle

A link that text search cannot settle — one made at run time (a name built from
a variable, a handler registered from a table, a callback wired at start-up) or
by generated code — is never guessed `out`: it stays `maybe`, asked of
its owner, and the question says "a code-graph tool would settle this".
