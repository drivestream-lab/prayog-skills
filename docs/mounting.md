# Mounting

Mounting puts one release of the harness into one repo. The command never commits.

From a checkout of this release:

```sh
bin/prayog mount <repo> --role meta --dry-run
bin/prayog mount <repo> --role meta
```

`--skills-dir` names the skills folder and defaults to `.claude/skills`. `--json` prints the same facts as JSON. `--check` is run from inside the mounted repo and fails if a mounted file was edited by hand.

The meta role writes `prayog.toml` from the example only when that file is absent, and creates `items/`, `context/` and `runs/` if they are missing. A paper, an existing programme file and the records are never touched.

After mounting, commit the harness files and open a PR by the programme's own rules.
