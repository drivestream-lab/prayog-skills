# 011. Skills name capabilities, not servers

Agreed: 24 December 2026.

## Choice

A skill names what it needs. The programme's `prayog.toml` maps each capability to an MCP server and the tools allowed. Outside tools are read-only unless a role is given a write. GitHub is reached through its MCP server in every environment. Each capability says whether to stop or answer "not known" when it is missing.

## Options tested

- Skills call `gh` and named servers.
- Capabilities mapped per programme.

## Evidence

A cloud agent may have no `gh`, and a programme may change its code graph or tracker. With names in skills, each such change is an edit to every skill.
