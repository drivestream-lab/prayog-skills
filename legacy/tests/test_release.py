"""tools/release.py guards a release: rc only from contract-v3, pre-release only, Latest and main untouched.

git and gh are mocked; nothing here touches the network or a real repo."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("release", ROOT / "tools" / "release.py")
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)

SHA = "a" * 40
HEAD = "b" * 40
PARENT = "c" * 40
V = "3.0.0-rc.8"
TAG = f"v{V}"
README = f"# prayog-skills\nTag: **`{TAG}`**\n"
CHANGELOG = f"# Changelog\n\n## [Unreleased]\n\n## [{V}] — 2026-12-08\n"
PR_JSON = f'[{{"number":7,"baseRefName":"contract-v3","mergeCommit":{{"oid":"{SHA}"}},"headRefOid":"{HEAD}"}}]'


class FakeRunner(release.Runner):
    """Answers commands from a table of regex → (rc, out); a list answers successive calls."""

    def __init__(self, apply: bool, table: dict[str, object]) -> None:
        super().__init__(apply, ROOT)
        self.table = {**table, **{k: v for k, v in DEFAULTS.items() if k not in table}}  # overrides match first
        self.ran: list[str] = []

    def _exec(self, cmd: list[str]) -> tuple[int, str]:
        line = " ".join(cmd)
        self.ran.append(line)
        for pattern, answer in self.table.items():
            if re.search(pattern, line):
                if isinstance(answer, list):
                    return answer.pop(0) if len(answer) > 1 else answer[0]
                return answer
        raise AssertionError(f"unexpected command: {line}")


DEFAULTS: dict[str, object] = {
    r"^git status --porcelain": (0, ""),
    r"^git rev-parse -q --verify refs/tags/": (1, ""),
    r"^git rev-parse -q --verify refs/heads/": (1, ""),
    r"^git ls-remote --tags": (0, ""),
    r"^git fetch": (0, ""),
    r"^git rev-parse --abbrev-ref HEAD": (0, f"release/{TAG}"),
    r"^git merge-base --is-ancestor": (0, ""),
    r"^git show \S+:VERSION": (0, V),
    r"^git show \S+:README.md": (0, README),
    r"^git show \S+:CHANGELOG.md": (0, CHANGELOG),
    r"^git rev-list --parents": (0, f"{SHA} {PARENT} {HEAD}"),
    r"^gh pr list": (0, PR_JSON),
    r"^gh api repos/\S+/releases/latest": (0, "v0.5.5"),
    r"^gh api repos/\S+/commits/main": (0, "d" * 40),
    rf"^gh api repos/\S+/commits/{re.escape(TAG)}": (0, SHA),
    r"^gh api repos/\S+/compare/": (0, "diverged"),
    r"^gh release view .* isPrerelease": (0, '{"isPrerelease":true,"tagName":"%s"}' % TAG),
    r"^gh release view": (1, "release not found"),
    r"^git clone": (0, ""),
    r"^git -C \S+ show HEAD:VERSION": (0, V),
    r"^git -C \S+ show HEAD:delivery-contract.lock.json": (0, "{}"),
}


def run(argv: list[str], table: dict[str, object] | None = None, root: Path = ROOT) -> tuple[int, str, FakeRunner]:
    fake = FakeRunner("--apply" in argv, table or {})
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = release.main(argv, run=fake, root=root)
    return rc, buf.getvalue(), fake


def acts(fake: FakeRunner) -> list[str]:
    return [line for line in fake.ran if re.match(r"^(git (switch|commit|tag|push)|gh (pr create|release create))", line)]


class VersionGuards(unittest.TestCase):
    def test_stable_version_is_refused_without_the_stable_flag(self) -> None:
        rc, out, _ = run(["3.0.0", "prepare"])
        self.assertEqual(rc, 1)
        self.assertIn("stable releases are protected", out)
        self.assertIn("--stable", out)

    def test_stable_flag_with_an_rc_is_refused(self) -> None:
        rc, out, _ = run([V, "prepare", "--stable"])
        self.assertEqual(rc, 1)
        self.assertIn("drop --stable", out)

    def test_malformed_version_is_refused(self) -> None:
        rc, out, _ = run(["v3.0.0-rc8", "prepare"])
        self.assertEqual(rc, 1)
        self.assertIn("e.g. 3.0.0-rc.8", out)

    def test_a_lane_release_is_rc_n_m_and_no_deeper(self) -> None:
        self.assertTrue(release.VERSION_RE.match("3.0.0-rc.9.1"))
        rc, out, _ = run(["3.0.0-rc.9.1.1", "prepare"])
        self.assertEqual(rc, 1)
        self.assertIn("N.N.N-rc.N.M", out)
        stamps = importlib.util.spec_from_file_location("prove_stamps", ROOT / "tools" / "prove_stamps.py")
        ps = importlib.util.module_from_spec(stamps)
        stamps.loader.exec_module(ps)
        order = sorted(["3.0.0-rc.10", "3.0.0-rc.9.1", "3.0.0-rc.9", "3.0.0-rc.9.2"], key=ps.version_key)
        self.assertEqual(order, ["3.0.0-rc.9", "3.0.0-rc.9.1", "3.0.0-rc.9.2", "3.0.0-rc.10"])
        self.assertTrue(ps.TAG.match("v3.0.0-rc.9.1") and not ps.TAG.match("v3.0.0-rc.9.1.1"))

    def test_stable_runs_from_main(self) -> None:
        rc, out, fake = run(["3.0.0", "prepare", "--stable"], {r"^git ls-remote": (0, "")})
        self.assertEqual(rc, 0, out)
        self.assertIn("git switch -c release/v3.0.0 origin/main", out)


class Prepare(unittest.TestCase):
    def test_dry_run_prints_every_action_and_changes_nothing(self) -> None:
        rc, out, fake = run([V, "prepare"], {r"^git show origin/\S+:VERSION": (0, "3.0.0-rc.7")})
        self.assertEqual(rc, 0, out)
        self.assertIn(f"would run  git switch -c release/{TAG} origin/contract-v3", out)
        self.assertIn(f"would write VERSION = {V}", out)
        self.assertIn("--apply", out.split("NEXT:")[1])
        self.assertEqual(acts(fake), [])

    def test_apply_writes_version_and_commits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tests").mkdir()
            rc, out, fake = run([V, "prepare", "--apply"], {r"^git (switch|commit)": (0, ""),
                                                            r"^git show origin/\S+:VERSION": (0, "3.0.0-rc.7")}, root=root)
            self.assertEqual(rc, 0, out)
            self.assertEqual((root / "VERSION").read_text(), V + "\n")
            self.assertEqual(acts(fake)[0], f"git switch -c release/{TAG} origin/contract-v3")

    def test_a_version_already_set_on_the_base_is_kept_without_a_commit(self) -> None:
        for version in ("3.0.0-rc.9.1", V):
            with tempfile.TemporaryDirectory() as tmp:
                rc, out, fake = run([version, "prepare", "--apply"], {
                    r"^git (switch|commit)": (0, ""), r"^git show origin/\S+:VERSION": (0, version),
                    r"^git rev-parse --abbrev-ref HEAD": (0, f"release/v{version}")}, root=Path(tmp))
                self.assertEqual(rc, 0, out)
                self.assertIn(f"kept       VERSION = {version}", out)
                self.assertFalse(any(a.startswith("git commit") for a in acts(fake)), acts(fake))
                self.assertFalse((Path(tmp) / "VERSION").exists())

    def test_dirty_tree_is_refused(self) -> None:
        rc, out, _ = run([V, "prepare"], {r"^git status": (0, " M VERSION")})
        self.assertEqual(rc, 1)
        self.assertIn("commit or stash", out)

    def test_existing_tag_is_refused(self) -> None:
        rc, out, _ = run([V, "prepare"], {r"^git ls-remote": (0, f"{SHA}\trefs/tags/{TAG}")})
        self.assertEqual(rc, 1)
        self.assertIn("already exists", out)
        self.assertIn("never moves", out)


class PullRequest(unittest.TestCase):
    def test_dry_run_opens_the_pr_against_contract_v3(self) -> None:
        rc, out, fake = run([V, "pr"])
        self.assertEqual(rc, 0, out)
        self.assertIn("gh pr create -R drivestream-lab/prayog-skills --base contract-v3", out)
        self.assertEqual(acts(fake), [])

    def test_wrong_branch_is_refused(self) -> None:
        rc, out, _ = run([V, "pr"], {r"^git rev-parse --abbrev-ref": (0, "contract-v3")})
        self.assertEqual(rc, 1)
        self.assertIn(f"git switch release/{TAG}", out)

    def test_branch_not_on_the_base_tip_is_refused(self) -> None:
        rc, out, _ = run([V, "pr"], {r"^git merge-base": (1, "")})
        self.assertEqual(rc, 1)
        self.assertIn("git rebase origin/contract-v3", out)

    def test_version_mismatch_is_refused(self) -> None:
        rc, out, _ = run([V, "pr"], {r"^git show \S+:VERSION": (0, "3.0.0-rc.7")})
        self.assertEqual(rc, 1)
        self.assertIn(f"set VERSION to {V}", out)

    def test_readme_must_name_the_tag(self) -> None:
        rc, out, _ = run([V, "pr"], {r"^git show \S+:README.md": (0, "# prayog-skills\nTag: v3.0.0-rc.7\n")})
        self.assertEqual(rc, 1)
        self.assertIn("README.md", out)

    def test_changelog_must_have_the_section(self) -> None:
        rc, out, _ = run([V, "pr"], {r"^git show \S+:CHANGELOG.md": (0, "## [Unreleased]\n")})
        self.assertEqual(rc, 1)
        self.assertIn(f"## [{V}]", out)


class Tag(unittest.TestCase):
    def test_tags_the_verified_merge_commit(self) -> None:
        rc, out, fake = run([V, "tag", "--apply"], {r"^git (tag|push)": (0, "")})
        self.assertEqual(rc, 0, out)
        self.assertEqual(acts(fake), [f"git tag -a {TAG} {SHA} -m {TAG}", f"git push -q origin refs/tags/{TAG}"])

    def test_pr_merged_into_another_base_is_refused(self) -> None:
        rc, out, fake = run([V, "tag", "--apply"], {r"^gh pr list": (0, PR_JSON.replace("contract-v3", "main"))})
        self.assertEqual(rc, 1)
        self.assertIn("not contract-v3", out)
        self.assertEqual(acts(fake), [])

    def test_squash_merge_is_refused(self) -> None:
        rc, out, fake = run([V, "tag", "--apply"], {r"^git rev-list --parents": (0, f"{SHA} {PARENT}")})
        self.assertEqual(rc, 1)
        self.assertIn("merge commit", out)
        self.assertEqual(acts(fake), [])

    def test_no_merged_pr_is_refused(self) -> None:
        rc, out, _ = run([V, "tag"], {r"^gh pr list": (0, "[]")})
        self.assertEqual(rc, 1)
        self.assertIn(f"tools/release.py {V} pr --apply", out)

    def test_version_at_the_merge_commit_must_match(self) -> None:
        rc, out, _ = run([V, "tag"], {r"^git show \S+:VERSION": (0, "3.0.0-rc.7")})
        self.assertEqual(rc, 1)
        self.assertIn("merge commit", out)


def programme_term() -> str:
    terms = [t.strip() for t in (ROOT / "tests" / "programme-terms.txt").read_text().splitlines()
             if t.strip() and not t.startswith("#")]
    return terms[0]


class Notes(unittest.TestCase):
    def notes(self, text: str) -> Path:
        tmp = Path(tempfile.mkdtemp()) / "rn.md"
        tmp.write_text(text, encoding="utf-8")
        return tmp

    def test_programme_names_are_refused(self) -> None:
        path = self.notes(f"{TAG}: walked on {programme_term()}.")
        rc, out, _ = run([V, "notes", "--notes", str(path)])
        self.assertEqual(rc, 1)
        self.assertIn("test programme", out)

    def test_notes_only_terms_are_refused(self) -> None:
        path = self.notes(f"{TAG}: re-applied to mandate-sandbox.")
        rc, out, _ = run([V, "notes", "--notes", str(path)])
        self.assertEqual(rc, 1)

    def test_todo_is_refused(self) -> None:
        path = self.notes(f"{TAG}\n- TODO highlights")
        rc, out, _ = run([V, "notes", "--notes", str(path)])
        self.assertEqual(rc, 1)
        self.assertIn("TODO", out)

    def test_template_is_written_on_apply(self) -> None:
        path = Path(tempfile.mkdtemp()) / "rn.md"
        rc, out, _ = run([V, "notes", "--notes", str(path), "--apply"])
        self.assertEqual(rc, 0, out)
        text = path.read_text()
        self.assertIn(TAG, text)
        self.assertIn("TODO", text)
        self.assertIn(f"lock schema {release.schemas(ROOT)['lock_schema']}", text)
        self.assertIsNone(release.PAIRING.search(text))

    def test_notes_pairing_a_setup_release_are_refused(self) -> None:
        for line in ("Pairs with launchpad v0.5.40-rc.9.", "Install launchpad v0.6.0 first."):
            rc, out, _ = run([V, "notes", "--notes", str(self.notes(f"Pre-release {TAG}. {line}"))])
            self.assertEqual(rc, 1, line)
            self.assertIn("lock and manifest schemas", out)

    def test_clean_notes_pass(self) -> None:
        path = self.notes(f"Pre-release {TAG}. Example: INIT-SHOP-012 search suggestions.")
        rc, out, _ = run([V, "notes", "--notes", str(path)])
        self.assertEqual(rc, 0, out)
        self.assertIn("publish", out.split("NEXT:")[1])


class Publish(unittest.TestCase):
    def setUp(self) -> None:
        self.rn = Path(tempfile.mkdtemp()) / "rn.md"
        self.rn.write_text(f"Pre-release {TAG}.", encoding="utf-8")
        self.tagged = {r"^git ls-remote": (0, f"{SHA}\trefs/tags/{TAG}"), r"^gh release create": (0, "")}

    def test_rc_is_always_prerelease_and_never_latest(self) -> None:
        rc, out, _ = run([V, "publish", "--notes", str(self.rn)], self.tagged)
        self.assertEqual(rc, 0, out)
        self.assertRegex(out, rf"would run  gh release create {re.escape(TAG)} .*--verify-tag .*--prerelease --latest=false")

    def test_fails_when_latest_moves(self) -> None:
        table = dict(self.tagged, **{r"^gh api repos/\S+/releases/latest": [(0, "v0.5.5"), (0, TAG)]})
        rc, out, _ = run([V, "publish", "--notes", str(self.rn), "--apply"], table)
        self.assertEqual(rc, 1)
        self.assertIn("Latest moved", out)
        self.assertIn("gh release edit v0.5.5", out)

    def test_fails_when_main_moves(self) -> None:
        table = dict(self.tagged, **{r"^gh api repos/\S+/commits/main": [(0, "d" * 40), (0, "e" * 40)]})
        rc, out, _ = run([V, "publish", "--notes", str(self.rn), "--apply"], table)
        self.assertEqual(rc, 1)
        self.assertIn("main moved", out)

    def test_tag_off_the_merge_commit_is_refused(self) -> None:
        table = dict(self.tagged, **{rf"^gh api repos/\S+/commits/{re.escape(TAG)}": (0, "f" * 40)})
        rc, out, fake = run([V, "publish", "--notes", str(self.rn), "--apply"], table)
        self.assertEqual(rc, 1)
        self.assertIn("not on the merge commit", out)
        self.assertEqual(acts(fake), [])

    def test_missing_tag_is_refused(self) -> None:
        rc, out, _ = run([V, "publish", "--notes", str(self.rn)])
        self.assertEqual(rc, 1)
        self.assertIn(f"{V} tag --apply", out)


class Verify(unittest.TestCase):
    def test_passes_and_checks_a_clean_clone(self) -> None:
        rc, out, fake = run([V, "verify"])
        self.assertEqual(rc, 0, out)
        self.assertTrue(any(line.startswith(f"git clone -q --depth 1 --branch {TAG}") for line in fake.ran))
        self.assertIn("main does not contain", out)

    def test_rc_as_latest_fails(self) -> None:
        rc, out, _ = run([V, "verify"], {r"^gh api repos/\S+/releases/latest": (0, TAG)})
        self.assertEqual(rc, 1)
        self.assertIn("--latest", out)

    def test_main_containing_the_rc_fails(self) -> None:
        rc, out, _ = run([V, "verify"], {r"^gh api repos/\S+/compare/": (0, "behind")})
        self.assertEqual(rc, 1)
        self.assertIn("main contains", out)

    def test_clean_clone_with_the_wrong_version_fails(self) -> None:
        rc, out, _ = run([V, "verify"], {r"^git -C \S+ show HEAD:VERSION": (0, "3.0.0-rc.7")})
        self.assertEqual(rc, 1)
        self.assertIn("clean clone", out)


class Friendly(unittest.TestCase):
    def test_every_refusal_names_a_fix_and_ends_with_next(self) -> None:
        cases = [(["3.0.0", "prepare"], {}), ([V, "prepare"], {r"^git status": (0, "?? x")}),
                 ([V, "tag"], {r"^gh pr list": (0, "[]")}), ([V, "verify"], {r"^gh release view": (1, "")})]
        for argv, table in cases:
            rc, out, _ = run(argv, table)
            self.assertEqual(rc, 1, out)
            refusal = next(line for line in out.splitlines() if line.startswith("REFUSED"))
            self.assertIn(" — ", refusal)
            self.assertIn("NEXT:", out)


if __name__ == "__main__":
    unittest.main()
