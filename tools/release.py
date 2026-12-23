#!/usr/bin/env python3
"""Release prayog-skills with production guards.

Usage: tools/release.py VERSION STEP [--apply] [--stable] [--notes FILE]

An rc (3.0.0-rc.8) is a pre-release from contract-v3: never Latest, never main.
A stable version (3.0.0) is refused unless --stable is given; it then runs the
same steps from main and becomes Latest.

Steps, in order. Each is a dry run that prints every action unless --apply:
  prepare   branch release/vVERSION from origin/<base> and write VERSION
  pr        check the branch (VERSION, README, CHANGELOG), push it, open the PR to <base>
  tag       after the PR merges: tag its merge commit vVERSION, push the tag
  notes     check the release notes file (--apply writes a template when it is missing)
  publish   create the release from --notes; rc: --prerelease --latest=false; Latest and main must not move
  verify    release kind, Latest and main untouched, a clean clone of the tag reports VERSION

Every refusal names its fix; every run ends with the next steps. Exit 0 = done or
dry run clean, 1 = refused or a post-check failed, 2 = usage.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "drivestream-lab/prayog-skills"
RC_BASE = "contract-v3"
STABLE_BASE = "main"
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(-rc\.\d+(\.\d+)?)?$")  # rc.N, or a lane release rc.N.M
STEPS = ("prepare", "pr", "tag", "notes", "publish", "verify")
NOTES_TEMPLATE = """**Pre-release for v3 programmes only (sdd-delivery/v3).** Set up with any setup that supports
`sdd-delivery/v3`, lock schema {lock_schema} and manifest schema {manifest_schema} (docs/setup-interface.md).
`main` and the Latest release are unchanged.

### Highlights
- TODO one line per user-visible change

### Upgrade (v3 programmes)
1. Check the setup supports lock schema {lock_schema} and manifest schema {manifest_schema}.
2. Set the programme's prayog-skills pin to `{tag}` in the setup.
3. Re-apply the setup (dry run first); land the pin move through the pull request it opens.

Full notes: CHANGELOG.md.
"""


# a release pairs with no setup release: it names the schemas a setup must support
PAIRING = re.compile(r"\bpair(?:s|ed)?\s+with\b|\blaunchpad\s+v?\d", re.I)


def schemas(root: Path) -> dict[str, int]:
    """The lock and manifest schemas this release speaks (the setup interface's versions)."""
    lock = json.loads((root / "delivery-contract.lock.json").read_text(encoding="utf-8"))
    return {"lock_schema": lock["lock_schema"], "manifest_schema": lock["manifest_schema"]}


class Refusal(Exception):
    """What is wrong — and the fix. `next_cmd` goes into the next steps."""

    def __init__(self, what: str, fix: str, next_cmd: str = "") -> None:
        super().__init__(f"{what} — {fix}")
        self.next_cmd = next_cmd


class Runner:
    """Reads always run; acts run only with --apply, otherwise they are printed."""

    def __init__(self, apply: bool, cwd: Path = ROOT) -> None:
        self.apply = apply
        self.cwd = cwd

    def _exec(self, cmd: list[str]) -> tuple[int, str]:
        p = subprocess.run(cmd, cwd=self.cwd, capture_output=True, text=True)
        return p.returncode, (p.stdout if p.returncode == 0 else p.stdout + p.stderr).strip()

    def read(self, *cmd: str) -> tuple[int, str]:
        return self._exec(list(cmd))

    def out(self, *cmd: str) -> str:
        rc, text = self._exec(list(cmd))
        if rc != 0:
            raise Refusal(f"`{' '.join(cmd)}` failed: {text.splitlines()[-1] if text else rc}",
                          "run it by hand to see why (gh auth status, git fetch origin), then re-run")
        return text

    def act(self, *cmd: str) -> str:
        line = " ".join(cmd)
        if not self.apply:
            print(f"  would run  {line}")
            return ""
        print(f"  run        {line}")
        rc, text = self._exec(list(cmd))
        if rc != 0:
            raise Refusal(f"`{line}` failed: {text}", "fix the cause above, then re-run this step with --apply")
        return text


def next_box(lines: list[str]) -> None:
    width = max(len(x) for x in lines + ["NEXT:"]) + 2
    print()
    print("╔" + "═" * (width + 2) + "╗")
    print(f"║  {'NEXT:':<{width}}║")
    print("╠" + "═" * (width + 2) + "╣")
    for line in lines:
        print(f"║  {line:<{width}}║")
    print("╚" + "═" * (width + 2) + "╝")


def terms_pattern(root: Path = ROOT) -> re.Pattern:
    """Programme names from the shipped-files guard list plus the notes-only list."""
    terms: list[str] = []
    for name in ("programme-terms.txt", "release-notes-terms.txt"):
        path = root / "tests" / name
        if path.is_file():
            terms += [t.strip() for t in path.read_text(encoding="utf-8").splitlines()
                      if t.strip() and not t.startswith("#")]
    return re.compile(r"(?<!\w)(" + "|".join(re.escape(t) for t in terms) + r")(?!\w)", re.I)


class Release:
    def __init__(self, version: str, *, stable: bool, notes: Path | None, run: Runner, root: Path = ROOT) -> None:
        self.version = version
        self.stable = stable
        self.notes = notes
        self.run = run
        self.root = root
        self.tag = f"v{version}"
        self.branch = f"release/{self.tag}"
        self.base = STABLE_BASE if stable else RC_BASE
        self.cmd = f"tools/release.py {version}" + (" --stable" if stable else "")

    # ---- guards -------------------------------------------------------
    def check_version(self) -> None:
        if not VERSION_RE.match(self.version):
            raise Refusal(f"{self.version!r} is not N.N.N, N.N.N-rc.N or N.N.N-rc.N.M",
                          "pass the version without a leading v, e.g. 3.0.0-rc.8")
        is_rc = "-rc." in self.version
        if not is_rc and not self.stable:
            raise Refusal(f"{self.version} is a stable version and stable releases are protected",
                          "release an rc (N.N.N-rc.N) from contract-v3, or pass --stable to release from main")
        if is_rc and self.stable:
            raise Refusal(f"{self.version} is an rc; --stable is for N.N.N only",
                          "drop --stable (an rc is always a pre-release from contract-v3)")

    def check_clean(self) -> None:
        dirty = self.run.out("git", "status", "--porcelain")
        if dirty:
            raise Refusal("the working tree has uncommitted changes",
                          "commit or stash them (git status), then re-run")

    def tag_exists(self) -> bool:
        local = self.run.read("git", "rev-parse", "-q", "--verify", f"refs/tags/{self.tag}")[0] == 0
        remote = self.run.out("git", "ls-remote", "--tags", "origin", f"refs/tags/{self.tag}")
        return local or bool(remote)

    def check_no_tag(self) -> None:
        if self.tag_exists():
            raise Refusal(f"tag {self.tag} already exists", "a released tag never moves; pick the next version")

    def check_tree(self, ref: str, where: str) -> None:
        version = self.run.out("git", "show", f"{ref}:VERSION").strip()
        if version != self.version:
            raise Refusal(f"VERSION on {where} is {version!r}, not {self.version}",
                          f"set VERSION to {self.version} on {self.branch} and commit")
        readme = self.run.out("git", "show", f"{ref}:README.md")
        if self.tag not in readme:
            raise Refusal(f"README.md on {where} does not name {self.tag}",
                          f"add {self.tag} to the README header and Version row on {self.branch}")

    def merged_pr(self) -> tuple[int, str]:
        raw = self.run.out("gh", "pr", "list", "-R", REPO, "--state", "merged", "--head", self.branch,
                           "--json", "number,baseRefName,mergeCommit,headRefOid")
        prs = json.loads(raw or "[]")
        if not prs:
            raise Refusal(f"no merged pull request from {self.branch}",
                          "open it with the pr step and get it merged first", f"{self.cmd} pr --apply")
        pr = prs[0]
        if pr["baseRefName"] != self.base:
            raise Refusal(f"PR #{pr['number']} merged into {pr['baseRefName']}, not {self.base}",
                          f"release {'stable from main' if self.stable else 'an rc from contract-v3'} only; "
                          f"open a new {self.branch} PR against {self.base}")
        sha = (pr.get("mergeCommit") or {}).get("oid", "")
        parents = self.run.out("git", "rev-list", "--parents", "-n", "1", sha).split()
        if len(parents) != 3 or parents[2] != pr["headRefOid"]:
            raise Refusal(f"{sha[:7]} is not the merge commit of PR #{pr['number']} (squash or rebase merge)",
                          "release PRs land with a merge commit; re-open the release PR and merge it with a merge commit")
        if self.run.read("git", "merge-base", "--is-ancestor", sha, f"origin/{self.base}")[0] != 0:
            raise Refusal(f"{sha[:7]} is not on origin/{self.base}", f"run git fetch origin {self.base}, then re-run")
        return pr["number"], sha

    def check_notes(self) -> str:
        if self.notes is None:
            raise Refusal("no release notes file given", "pass --notes FILE (the notes step writes a template)",
                          f"{self.cmd} notes --notes rn-{self.version}.md --apply")
        if not self.notes.is_file():
            raise Refusal(f"release notes {self.notes} do not exist",
                          "write them, or run the notes step with --apply for a template",
                          f"{self.cmd} notes --notes {self.notes} --apply")
        text = self.notes.read_text(encoding="utf-8")
        hits = sorted({m.group(0) for m in terms_pattern(self.root).finditer(text)})
        if hits:
            raise Refusal(f"release notes name a test programme: {', '.join(hits)}",
                          "use a neutral example (INIT-SHOP-012, shop-api / shop-web) and re-run")
        if "TODO" in text:
            raise Refusal("release notes still contain TODO", f"fill every TODO in {self.notes}")
        pairing = PAIRING.search(text)
        if pairing:
            raise Refusal(f"release notes pair this release with a setup release ({pairing.group(0)!r})",
                          "name the lock and manifest schemas a setup must support instead (the notes template does)")
        if self.tag not in text and self.version not in text:
            raise Refusal(f"release notes do not name {self.tag}", f"name {self.tag} in {self.notes}")
        return text

    def latest(self) -> str:
        rc, tag = self.run.read("gh", "api", f"repos/{REPO}/releases/latest", "--jq", ".tag_name")
        return tag if rc == 0 else ""

    def main_sha(self) -> str:
        return self.run.out("gh", "api", f"repos/{REPO}/commits/{STABLE_BASE}", "--jq", ".sha")

    def tag_commit(self) -> str:
        return self.run.out("gh", "api", f"repos/{REPO}/commits/{self.tag}", "--jq", ".sha")

    # ---- steps --------------------------------------------------------
    def prepare(self) -> list[str]:
        self.check_clean()
        self.check_no_tag()
        self.run.out("git", "fetch", "-q", "origin", self.base)
        if self.run.read("git", "rev-parse", "-q", "--verify", f"refs/heads/{self.branch}")[0] == 0:
            raise Refusal(f"branch {self.branch} already exists locally",
                          f"continue on it with the pr step, or delete it (git branch -D {self.branch})",
                          f"{self.cmd} pr")
        self.run.act("git", "switch", "-c", self.branch, f"origin/{self.base}")
        rc, base_version = self.run.read("git", "show", f"origin/{self.base}:VERSION")
        if rc == 0 and base_version.strip() == self.version:
            print(f"  kept       VERSION = {self.version} (already set on {self.base}; no commit)")
        else:
            print(f"  {'write' if self.run.apply else 'would write':<10} VERSION = {self.version}")
            if self.run.apply:
                (self.root / "VERSION").write_text(self.version + "\n", encoding="utf-8")
            self.run.act("git", "commit", "-q", "-m", f"chore: release {self.tag}.", "--", "VERSION")
        return [f"Edit README.md (header + Version + Set up with) and add `## [{self.version}]` to",
                "CHANGELOG.md; commit on the branch, then:",
                f"{self.cmd} pr"]

    def pr(self) -> list[str]:
        self.check_clean()
        self.check_no_tag()
        head = self.run.out("git", "rev-parse", "--abbrev-ref", "HEAD")
        if head != self.branch:
            raise Refusal(f"on branch {head}, not {self.branch}", f"git switch {self.branch} (or run prepare)",
                          f"{self.cmd} prepare --apply")
        self.run.out("git", "fetch", "-q", "origin", self.base)
        if self.run.read("git", "merge-base", "--is-ancestor", f"origin/{self.base}", "HEAD")[0] != 0:
            raise Refusal(f"{self.branch} is not based on the tip of origin/{self.base}",
                          f"git rebase origin/{self.base}, then re-run")
        self.check_tree("HEAD", self.branch)
        changelog = self.run.out("git", "show", "HEAD:CHANGELOG.md")
        if not re.search(rf"^## \[{re.escape(self.version)}\]", changelog, re.M):
            raise Refusal(f"CHANGELOG.md has no `## [{self.version}]` section",
                          f"add it under [Unreleased] on {self.branch} and commit")
        self.run.act("git", "push", "-q", "-u", "origin", self.branch)
        self.run.act("gh", "pr", "create", "-R", REPO, "--base", self.base, "--head", self.branch,
                     "--title", f"release: {self.tag}",
                     "--body", f"Release {self.tag}: VERSION, README, CHANGELOG. Merge with a merge commit; "
                               f"then `{self.cmd} tag --apply`.")
        return ["Get the PR reviewed and merged with a merge commit, then:", f"{self.cmd} tag"]

    def tag_step(self) -> list[str]:
        self.check_clean()
        self.check_no_tag()
        self.run.out("git", "fetch", "-q", "origin", self.base)
        number, sha = self.merged_pr()
        self.check_tree(sha, f"merge commit {sha[:7]}")
        print(f"  verified   PR #{number} merge commit {sha[:7]} on {self.base}")
        self.run.act("git", "tag", "-a", self.tag, sha, "-m", self.tag)
        self.run.act("git", "push", "-q", "origin", f"refs/tags/{self.tag}")
        return [f"{self.cmd} notes --notes rn-{self.version}.md --apply   (then fill it)",
                f"{self.cmd} publish --notes rn-{self.version}.md"]

    def notes_step(self) -> list[str]:
        if self.notes is not None and not self.notes.exists():
            print(f"  {'write' if self.run.apply else 'would write':<10} {self.notes} from the template")
            if self.run.apply:
                self.notes.write_text(NOTES_TEMPLATE.format(tag=self.tag, **schemas(ROOT)), encoding="utf-8")
                return [f"Fill every TODO in {self.notes}, then:",
                        f"{self.cmd} notes --notes {self.notes}"]
            return [f"{self.cmd} notes --notes {self.notes} --apply"]
        self.check_notes()
        print(f"  checked    {self.notes}: names {self.tag}, no TODO, no test programme names")
        return [f"{self.cmd} publish --notes {self.notes}"]

    def publish(self) -> list[str]:
        if not self.tag_exists():
            raise Refusal(f"tag {self.tag} does not exist", "tag the release PR merge commit first",
                          f"{self.cmd} tag --apply")
        _, sha = self.merged_pr()
        if self.tag_commit() != sha:
            raise Refusal(f"tag {self.tag} is not on the merge commit {sha[:7]} of {self.branch}",
                          "delete the stray tag (git push origin :refs/tags/TAG) and re-run the tag step")
        if self.run.read("gh", "release", "view", self.tag, "-R", REPO, "--json", "tagName")[0] == 0:
            raise Refusal(f"release {self.tag} already exists", "a published release is not re-created",
                          f"{self.cmd} verify")
        self.check_notes()
        latest, main = self.latest(), self.main_sha()
        print(f"  before     Latest = {latest or '(none)'}, {STABLE_BASE} = {main[:7]}")
        kind = ["--latest"] if self.stable else ["--prerelease", "--latest=false"]
        self.run.act("gh", "release", "create", self.tag, "-R", REPO, "--verify-tag", "--title", self.tag,
                     "--notes-file", str(self.notes), *kind)
        if self.run.apply and not self.stable:
            after_latest, after_main = self.latest(), self.main_sha()
            if after_latest != latest:
                raise Refusal(f"Latest moved from {latest} to {after_latest}",
                              f"restore it now: gh release edit {latest} -R {REPO} --latest")
            if after_main != main:
                raise Refusal(f"{STABLE_BASE} moved from {main[:7]} to {after_main[:7]}",
                              f"find who pushed to {STABLE_BASE} and restore {main[:7]}; a release never moves it")
            print(f"  checked    Latest still {latest}, {STABLE_BASE} still {main[:7]}")
        return [f"{self.cmd} verify"]

    def verify(self) -> list[str]:
        rc, raw = self.run.read("gh", "release", "view", self.tag, "-R", REPO, "--json", "isPrerelease,tagName")
        if rc != 0:
            raise Refusal(f"release {self.tag} does not exist", "publish it first",
                          f"{self.cmd} publish --notes rn-{self.version}.md")
        pre = json.loads(raw)["isPrerelease"]
        latest = self.latest()
        sha = self.tag_commit()
        if self.stable:
            if pre or latest != self.tag:
                raise Refusal(f"stable {self.tag} is {'a pre-release' if pre else 'published'} and Latest is {latest}",
                              f"gh release edit {self.tag} -R {REPO} --prerelease=false --latest")
        else:
            if not pre:
                raise Refusal(f"{self.tag} is not marked pre-release",
                              f"gh release edit {self.tag} -R {REPO} --prerelease --latest=false")
            if latest == self.tag:
                raise Refusal(f"Latest is the rc {self.tag}",
                              f"point Latest back at the stable release: gh release edit <stable tag> -R {REPO} --latest")
            status = self.run.out("gh", "api", f"repos/{REPO}/compare/{STABLE_BASE}...{sha}", "--jq", ".status")
            if status in ("behind", "identical"):
                raise Refusal(f"{STABLE_BASE} contains the rc commit {sha[:7]} (compare: {status})",
                              f"an rc never lands on {STABLE_BASE}; restore {STABLE_BASE} to the last stable release")
        print(f"  checked    {self.tag} {'stable' if self.stable else 'pre-release'}, Latest = {latest or '(none)'}"
              + ("" if self.stable else f", {STABLE_BASE} does not contain {sha[:7]}"))
        with tempfile.TemporaryDirectory() as tmp:
            clone = Path(tmp) / "clone"
            self.run.out("git", "clone", "-q", "--depth", "1", "--branch", self.tag,
                         f"https://github.com/{REPO}.git", str(clone))
            version = self.run.out("git", "-C", str(clone), "show", "HEAD:VERSION").strip()
            if version != self.version:
                raise Refusal(f"a clean clone of {self.tag} reports VERSION {version!r}",
                              "the tag is on the wrong commit; stop and ask the release decider")
            lock = self.run.out("git", "-C", str(clone), "show", "HEAD:delivery-contract.lock.json")
            json.loads(lock)
        print(f"  checked    clean clone of {self.tag}: VERSION {self.version}, contract lock present")
        return [f"Announce {self.tag}: programmes move their pin through the setup (the notes' upgrade steps)."]


def main(argv: list[str] | None = None, run: Runner | None = None, root: Path = ROOT) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("version")
    ap.add_argument("step", choices=STEPS)
    ap.add_argument("--apply", action="store_true", help="act (default: dry run that prints every action)")
    ap.add_argument("--stable", action="store_true", help="a stable N.N.N release from main (protected)")
    ap.add_argument("--notes", type=Path, help="release notes file (notes, publish)")
    args = ap.parse_args(argv)
    rel = Release(args.version, stable=args.stable, notes=args.notes,
                  run=run or Runner(args.apply), root=root)
    mode = "apply" if rel.run.apply else "dry run"
    print(f"release {rel.tag} · {args.step} · {mode} · base {rel.base}")
    try:
        rel.check_version()
        step = {"prepare": rel.prepare, "pr": rel.pr, "tag": rel.tag_step, "notes": rel.notes_step,
                "publish": rel.publish, "verify": rel.verify}[args.step]
        nxt = step()
    except Refusal as r:
        print(f"REFUSED  {r}")
        next_box([r.next_cmd] if r.next_cmd else [f"Fix the above, then: {rel.cmd} {args.step}"])
        return 1
    if not rel.run.apply and args.step not in ("verify",) and not (args.step == "notes" and rel.notes
                                                                   and rel.notes.exists()):
        nxt = [f"Dry run clean. Act with: {rel.cmd} {args.step}"
               + (f" --notes {rel.notes}" if rel.notes else "") + " --apply"]
    next_box(nxt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
