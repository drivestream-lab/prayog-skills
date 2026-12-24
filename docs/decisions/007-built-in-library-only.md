# 007. The command uses only Python's built-in library

Agreed: 24 December 2026.

## Choice

No package is installed. Files people write are TOML or Markdown. Files tools write are JSON. A skill header stays YAML because the Agent Skills standard requires it, and the command never reads it.

## Options tested

- YAML everywhere with a YAML package.
- TOML and JSON with the built-in library.

## Evidence

The command is mounted into every repo and run by cloud agents and GitHub checks, where installing packages is slow or blocked. Python's built-in library reads TOML and JSON and has no YAML reader.
