# Documentation

Contracts live in `delivery-contract.yaml` and `workflow.yaml`. These pages
do not fork them.

| You | Start here |
|-----|------------|
| Walk the v3 pin | [guide.md](guide.md) |
| What this repo is | [overview.md](overview.md) |
| Skills catalog (core, enabler, curated community) and the community skill policy | [community-skills.md](community-skills.md) |
| Launchpad / harness | launchpad reads the pinned contract lock (`delivery-contract.lock.json`) |

## Releasing

Maintainers release with [`scripts/release.py`](../scripts/release.py). Every
step is a dry run that prints each action; add `--apply` to act. Each run ends
with a NEXT box naming the next command.

```bash
scripts/release.py 3.0.0-rc.8 prepare --apply   # release/v3.0.0-rc.8 from contract-v3, VERSION written
# edit README.md + CHANGELOG.md on the branch, commit
scripts/release.py 3.0.0-rc.8 pr --apply        # checks VERSION/README/CHANGELOG, opens the PR to contract-v3
# PR reviewed and merged with a merge commit
scripts/release.py 3.0.0-rc.8 tag --apply       # tags the verified merge commit
scripts/release.py 3.0.0-rc.8 notes --notes rn.md --apply   # template; fill it
scripts/release.py 3.0.0-rc.8 publish --notes rn.md --apply # --prerelease --latest=false
scripts/release.py 3.0.0-rc.8 verify            # pre-release, Latest and main untouched, clean clone
```

Guards: an rc comes only from `contract-v3` and is never Latest; `main` is
never touched. A stable `N.N.N` is refused unless `--stable` is given, and then
runs from `main`. The script refuses an existing tag, a dirty tree, a PR merged
into another base or without a merge commit, a VERSION or README that does not
name the version, and notes that name a test programme
(`tests/programme-terms.txt`, `tests/release-notes-terms.txt`) or still say
TODO. Release launchpad after prayog: its release pins this tag.
