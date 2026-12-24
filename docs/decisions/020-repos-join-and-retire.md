# 020. A programme can start with two repos, and repos join and retire

Agreed: 24 December 2026, as part of the document reviews of that day.

## Choice

A programme is complete with only its meta and solution design repos. `services.toml` in the meta repo is the one list of repos. A repo joins by a PR to that file and a mount. An entry is never removed: a repo that leaves is marked retired. A repo an initiative needs and that does not exist is named as proposed, and Prayog never creates it. A repo with open work cannot be retired silently, and retiring one that others depend on is an item of its own.

## Options tested

- A fixed list of repos set at onboarding.
- The list of repos read from GitHub.
- A catalogue file that people change by PR.

## Evidence

The person stated on 24 December 2026 that on day one a programme may have only the meta and solution design repos and that service repos are added and removed through its life. A file changed by PR gives each change an approver and a date, and approved papers that name a retired repo still resolve.
