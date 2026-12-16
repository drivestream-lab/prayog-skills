#!/usr/bin/env python3
"""Check that a repo's CI reports every check name its governance requires.

Usage: prayog required-checks --governance FILE --repo NAME [--workflows DIR]
                          [--branch ROLE=BRANCH ...] [--json]

  --governance FILE  the programme's governance file (launchpad GovernanceConfig);
                     reads repos.<NAME>.required_checks = {branch-role: [check-name]}
  --repo NAME        the repository name without the owner
  --workflows DIR    the repo's workflow folder (default: .github/workflows)
  --branch ROLE=BR   the branch a role binds to when the programme renamed it
                     (default: the contract's branches.roles.<role>.default)
  --json             print {verdict, repo, findings, warnings, checks} as JSON

The governance file names the checks; the ruleset (written by launchpad from
the contract's rulesets plus governance required_checks) makes them required.
This script only proves the repo's own workflows report those names on a pull
request into each role's branch, and that no workflow can make a required
check pass without running it or impersonate a check the contract owns.

Refusals (exit 1), each with its fix:
  unknown-repo          the repo has no governance entry
  unknown-role          required_checks names a role the contract has no branch for
  reserved-required     governance requires a check the contract already owns
  reserved-name         a workflow job reports a check name the contract owns
                        (the contract's generated workflows are exempt)
  missing-check         no pull_request job reports the name
  not-on-branch         the job never runs on pull requests into the role's branch
  duplicate-check       more than one pull_request job reports the name
  dynamic-name          the job's name is an expression, so the name is unknowable
  matrix-name           a matrix job reports "name (values)", never the bare name
  pull-request-target   the job runs on pull_request_target (privileged token)
  can-skip              a job-level `if:` can skip the job; a skipped check passes
  skip-on-failed-needs  the job `needs` others without `if: always()`; it is
                        skipped (and passes) when a needed job fails
  always-passes         `continue-on-error: true` lets the check pass on failure
Warnings (exit 0): paths filters (the check may never report and the pull
request waits) and a missing merge_group trigger on the integration role.

Exit 0 when every required check is wired, 1 on a refusal, 2 on a usage error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("FAIL  PyYAML is required for prayog required-checks")
    sys.exit(2)

ROOT = Path(__file__).resolve().parents[2]
PR_EVENTS = ("pull_request", "pull_request_target")


def load_lock() -> dict:
    return json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))


def reserved_checks(lock: dict) -> set[str]:
    names = set(lock["bindings"]["github"].get("policy_checks") or {})
    for role in ((lock["bindings"]["github"].get("rulesets") or {}).get("roles") or {}).values():
        names |= set(role.get("checks") or [])
    return names


def sample_branch(pattern: str) -> str:
    """A concrete branch for a role pattern (`feature/{id}` -> `feature/ITEM-001`)."""
    return re.sub(r"\{[^}]+\}", "ITEM-001", pattern)


def glob_re(pattern: str) -> re.Pattern:
    """GitHub filter glob: `**` crosses `/`, `*` and `?` do not."""
    out, i = [], 0
    while i < len(pattern):
        c = pattern[i]
        if pattern.startswith("**", i):
            out.append(".*")
            i += 2
            continue
        if c == "*":
            out.append("[^/]*")
        elif c == "?":
            out.append("[^/]")
        elif c == "+":
            out.append("+")
        elif c == "[":
            j = pattern.find("]", i)
            if j == -1:
                out.append(re.escape(c))
            else:
                out.append(pattern[i:j + 1])
                i = j + 1
                continue
        else:
            out.append(re.escape(c))
        i += 1
    return re.compile("^" + "".join(out) + "$")


def branch_matches(spec: dict, branch: str) -> bool:
    """Apply a trigger's branches / branches-ignore filter to a base branch."""
    if "branches" in spec:
        hit = False
        for pat in spec.get("branches") or []:
            pat = str(pat)
            neg = pat.startswith("!")
            if glob_re(pat[1:] if neg else pat).match(branch):
                hit = not neg
        return hit
    if "branches-ignore" in spec:
        return not any(glob_re(str(p)).match(branch) for p in spec.get("branches-ignore") or [])
    return True


def triggers(doc: dict) -> dict:
    on = doc.get("on", doc.get(True))  # PyYAML reads a bare `on:` key as True
    if isinstance(on, str):
        return {on: {}}
    if isinstance(on, list):
        return {str(e): {} for e in on}
    if isinstance(on, dict):
        return {str(k): (v or {}) for k, v in on.items()}
    return {}


def load_workflows(folder: Path) -> list[dict]:
    jobs = []
    for path in sorted(list(folder.glob("*.yml")) + list(folder.glob("*.yaml"))):
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        if not isinstance(doc, dict):
            continue
        on = triggers(doc)
        for job_id, job in (doc.get("jobs") or {}).items():
            if not isinstance(job, dict):
                continue
            name = str(job.get("name") or job_id)
            jobs.append({
                "file": path.name,
                "job": job_id,
                "name": name,
                "on": on,
                "if": job.get("if"),
                "needs": job.get("needs"),
                "matrix": bool((job.get("strategy") or {}).get("matrix")),
                "continue_on_error": job.get("continue-on-error") is True
                or any(isinstance(s, dict) and s.get("continue-on-error") is True
                       for s in job.get("steps") or []),
            })
    return jobs


def runs_on_pr_into(job: dict, branch: str) -> bool:
    spec = job["on"].get("pull_request")
    return spec is not None and branch_matches(spec if isinstance(spec, dict) else {}, branch)


def check(governance: dict, repo: str, jobs: list[dict], lock: dict,
          branch_overrides: dict[str, str]) -> dict:
    findings: list[dict] = []
    warnings: list[dict] = []

    def refuse(code: str, message: str, fix: str) -> None:
        findings.append({"code": code, "message": message, "fix": fix})

    def warn(code: str, message: str) -> None:
        warnings.append({"code": code, "message": message})

    entry = ((governance.get("repos") or {}).get(repo))
    if not isinstance(entry, dict):
        refuse("unknown-repo", f"governance has no repos.{repo}",
               "add the repo to the governance file, or pass the repository name without the owner")
        return {"verdict": "FAIL", "repo": repo, "findings": findings, "warnings": warnings, "checks": {}}

    roles = (lock.get("branches") or {}).get("roles") or {}
    reserved = reserved_checks(lock)
    required = entry.get("required_checks") or {}
    checks: dict[str, list[str]] = {}

    generated = {Path(str(w.get("file") or "")).name for w in (lock["bindings"]["github"].get("workflows") or {}).values()}
    jobs = [j for j in jobs if j["file"] not in generated]
    for job in jobs:
        if job["name"] in reserved:
            refuse("reserved-name",
                   f"{job['file']} job {job['job']} reports {job['name']!r}, a check the contract owns",
                   "rename the job; only the generated policy workflow reports that check")

    for role, names in required.items():
        if role not in roles:
            refuse("unknown-role", f"required_checks.{role}: the contract has no branch role {role!r}",
                   f"use one of: {', '.join(sorted(roles))}")
            continue
        branch = branch_overrides.get(role) or sample_branch(str(roles[role].get("default") or role))
        for name in names or []:
            name = str(name)
            if name in reserved:
                refuse("reserved-required",
                       f"required_checks.{role} names {name!r}, which the contract already requires",
                       "remove it from governance required_checks; the ruleset already requires it")
                continue
            same = [j for j in jobs if j["name"] == name]
            pr_jobs = [j for j in same if any(e in j["on"] for e in PR_EVENTS)]
            dynamic = [j for j in jobs if "${{" in j["name"] and any(e in j["on"] for e in PR_EVENTS)]
            if not pr_jobs:
                if same:
                    refuse("missing-check",
                           f"{name!r} ({role}): job {same[0]['file']}:{same[0]['job']} does not run on pull_request",
                           "add a pull_request trigger to that workflow")
                elif dynamic:
                    for j in dynamic:
                        refuse("dynamic-name",
                               f"{name!r} ({role}): {j['file']}:{j['job']} is named by an expression ({j['name']!r})",
                               f"give the job the fixed name: {name}")
                else:
                    refuse("missing-check", f"{name!r} ({role}): no workflow job reports this check",
                           f"add a job with `name: {name}` to a workflow on pull_request")
                continue
            for j in pr_jobs:
                where = f"{j['file']}:{j['job']}"
                if "pull_request_target" in j["on"]:
                    refuse("pull-request-target",
                           f"{name!r}: {where} runs on pull_request_target with a privileged token",
                           "run CI on pull_request; pull_request_target is for the generated policy workflow only")
                if j["matrix"]:
                    refuse("matrix-name",
                           f"{name!r}: {where} is a matrix job; it reports '{name} (<values>)', not {name!r}",
                           f"rename the matrix job and add a job `name: {name}` that needs it, "
                           "with `if: always()` and a step that fails unless every needed job succeeded")
                if j["continue_on_error"]:
                    refuse("always-passes", f"{name!r}: {where} sets continue-on-error: true",
                           "remove continue-on-error from the job and its steps")
                cond = str(j["if"]) if j["if"] is not None else ""
                if cond and "always()" not in cond:
                    refuse("can-skip", f"{name!r}: {where} has `if: {cond}`; a skipped required check passes",
                           "remove the job-level if; put conditions on steps, and fail rather than skip")
                if j["needs"] and "always()" not in cond:
                    refuse("skip-on-failed-needs",
                           f"{name!r}: {where} needs {j['needs']}; if a needed job fails it is skipped and passes",
                           "add `if: always()` and a first step that fails unless every needed job succeeded")
                elif j["needs"]:
                    warn("needs-result",
                         f"{name!r}: {where} runs always(); make sure it fails when a needed job did not succeed")
                spec = j["on"].get("pull_request") if "pull_request" in j["on"] else {}
                if isinstance(spec, dict) and ("paths" in spec or "paths-ignore" in spec):
                    warn("paths-filter",
                         f"{name!r}: {where} has a paths filter; a pull request outside it waits for a check that never reports")
                if role == "integration" and "merge_group" not in j["on"]:
                    warn("merge-group",
                         f"{name!r}: {where} has no merge_group trigger; add it before the programme turns on the merge queue")
            if len(pr_jobs) > 1:
                refuse("duplicate-check",
                       f"{name!r}: reported by {', '.join(j['file'] + ':' + j['job'] for j in pr_jobs)}",
                       "keep one job with this name; a second job can satisfy the check on its own")
            on_branch = [j for j in pr_jobs if runs_on_pr_into(j, branch)]
            if not on_branch:
                refuse("not-on-branch",
                       f"{name!r} ({role}): no job runs on pull requests into {branch!r}",
                       f"widen the pull_request branches filter to include {branch!r}")
            checks.setdefault(role, []).append(name)

    verdict = "FAIL" if findings else "PASS"
    return {"verdict": verdict, "repo": repo, "findings": findings, "warnings": warnings, "checks": checks}


def render(result: dict) -> str:
    lines = [f"{result['verdict']}  required checks for {result['repo']}"]
    for f in result["findings"]:
        lines.append(f"  ✗ {f['code']}: {f['message']}")
        lines.append(f"      fix: {f['fix']}")
    for w in result["warnings"]:
        lines.append(f"  ! {w['code']}: {w['message']}")
    for role, names in sorted(result["checks"].items()):
        lines.append(f"  ✓ {role}: {', '.join(names)}")
    if result["verdict"] == "PASS":
        lines.append("next: commit the workflow on a task branch and open the task pull request; "
                     "a .github/ change waits for a release-decider approval")
    else:
        lines.append("next: apply each fix, then run prayog required-checks again")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--governance", required=True)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--workflows", default=".github/workflows")
    ap.add_argument("--branch", action="append", default=[])
    ap.add_argument("--json", action="store_true")
    try:
        args = ap.parse_args(argv[1:])
    except SystemExit:
        return 2
    overrides = {}
    for item in args.branch:
        role, sep, branch = item.partition("=")
        if not sep or not role or not branch:
            print(f"usage: --branch ROLE=BRANCH (got {item!r})", file=sys.stderr)
            return 2
        overrides[role] = branch
    gov_path, wf = Path(args.governance), Path(args.workflows)
    if not gov_path.is_file():
        print(f"governance file not found: {gov_path}", file=sys.stderr)
        return 2
    if not wf.is_dir():
        print(f"workflow folder not found: {wf} (create it, or pass --workflows)", file=sys.stderr)
        return 2
    governance = yaml.safe_load(gov_path.read_text(encoding="utf-8")) or {}
    result = check(governance, args.repo, load_workflows(wf), load_lock(), overrides)
    print(json.dumps(result, indent=2) if args.json else render(result))
    return 0 if result["verdict"] == "PASS" else 1
