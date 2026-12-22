"""Helpers several test modules share: git in a fixture repo, finding codes, a fake `gh`, and the documented
question body."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def independence() -> dict:
    """The contract's independence block as the setup renders it into policy.json."""
    sys.path.insert(0, str(ROOT))
    from prayog import manifest as pm
    ind = pm.contract()["independence"]
    return {k: ind[k] for k in ("merge_commits", "merge_exempt_committers", "merge_exempt_requires")}


def authors(pr: dict, cfg: dict | None = None) -> set[str]:
    """The change's authors (policy.authors) of a pull request in the file shape (prayog/facts/pr.py)."""
    from prayog.facts import pr as pr_facts
    from prayog.rules import policy
    return policy.authors(cfg or independence(), pr_facts.to_facts(pr))


def github_merge(commit: dict) -> bool:
    """policy.github_merge for one commit in the file shape."""
    from prayog.facts import pr as pr_facts
    from prayog.rules import policy
    return policy.github_merge(independence(), pr_facts.to_facts({"commits": [commit]}).commits[0])


def codes(findings) -> set[str]:
    return {str(f).split(":", 1)[0] for f in findings}


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                          check=True, capture_output=True, text=True).stdout.strip()


def fake_gh(tmp: Path, script: str) -> dict:
    """An environment whose `gh` is a Python script (argv in sys.argv[1:])."""
    bin_dir = tmp / "fake-bin"
    bin_dir.mkdir(exist_ok=True)
    gh = bin_dir / "gh"
    gh.write_text(f"#!{sys.executable}\nimport json, sys\nargs = sys.argv[1:]\n{script}\n", encoding="utf-8")
    gh.chmod(0o755)
    return {"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0,0"}



# The one documented question: the chat body of references/question-message.md § Body, every placeholder filled
# with neutral text. A placeholder this table does not know fails the test that fills it (the doc and the parser
# stay one shape, #185).
BODY_FILL = {
    "id": "1", "short title": "How a refusal is worded", "r": "1", "i": "1", "k": "1",
    "the question, one line": "How should a refused request be worded for the person who made it?",
    "scenario: who, what happens, why the artifact cannot decide alone":
        "a person whose request is refused sees a notice; the draft names no words for it",
    "one short paragraph the next artifact can carry": "The notice names the reason and what the person can do next.",
    "A|B|C": "A",
    "why this option and not the others — two sentences max":
        "it tells the person what to do next and keeps the wording a product decision",
    "where": "the draft", "register entry": "ASM-01", "kind": "scope", "owner": "the product manager",
}
BODY_ROWS = (("the notice names the reason and the next step", "the person knows what to do", "longer text"),
             ("the notice names only the refusal", "short", "the person retries blind"),
             ("no notice; the request disappears", "nothing to word", "the person thinks it worked"))
BODY_FACTS = ("a refused request shows a notice", "people retry after a refusal")


def documented_body() -> str:
    """The chat body template from question-message.md with every placeholder filled."""
    import re
    text = (ROOT / "references" / "question-message.md").read_text(encoding="utf-8")
    body = re.search(r"^## Body\n.*?```markdown\n(.*?)```", text, re.S | re.M).group(1)
    rows, facts = iter(BODY_ROWS), iter(BODY_FACTS)
    out = []
    for line in body.splitlines():
        if line.startswith("| **"):
            cells = next(rows)
            line = re.sub(r"\{what happens\} \| \{one line\} \| \{one line\}", " | ".join(cells), line)
        line = re.sub(r"\{fact\}", lambda _m: next(facts), line)
        for k, v in BODY_FILL.items():
            line = line.replace("{" + k + "}", v)
        left = re.findall(r"\{[^}]*\}", line)
        if left:
            raise AssertionError(f"question-message.md § Body has a placeholder no test fills: {left}")
        out.append(line)
    return "\n".join(out) + "\n"


def programme(meta: Path, roles: dict[str, str]) -> Path:
    """Write the meta repo's .prayog/programme.json: each repo with its role (live), the meta repo as meta, and the
    branches as the setup names them (develop, main)."""
    import json
    (meta / ".prayog").mkdir(parents=True, exist_ok=True)
    repos = {meta.name: "meta", **roles}
    path = meta / ".prayog" / "programme.json"
    path.write_text(json.dumps({"repos": {n: {"role": r, "status": "live"} for n, r in repos.items()},
                                "branches": {"integration": "develop", "feature": "feature/{id}", "release": "main"}}))
    return path


def repin_contracts(repo: Path, iid: str) -> None:
    """Pin the grounding report's contract digests to the contract files in `repo` as they are now (a fixture
    edited on purpose: the grounding is re-read, never stale)."""
    import hashlib
    import json
    import re
    report = repo / "docs" / "grounding" / iid / "report.md"
    text = report.read_text(encoding="utf-8")
    m = json.loads(re.search(r"```json\n(.*?)\n```", text, re.S).group(1))
    for c in m.get("contracts") or []:
        f = repo / "contracts" / f"{iid}-{c.get('id')}" / f"v{c.get('version')}" / "contract.md"
        if "sha256" in c and f.is_file():
            c["sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
    report.write_text(re.sub(r"```json\n(.*?)\n```", lambda _: "```json\n" + json.dumps(m, indent=2, ensure_ascii=False)
                             + "\n```", text, count=1, flags=re.S), encoding="utf-8")


def rekind(root: Path, iid: str, kind: str, base: str = "INIT-FX-030") -> Path:
    """The spec-lane base package (fx-api grounded on the signed solution in the fx-design clone beside it, the PRD in
    the fx-meta clone) under `root`, as item `iid` of `kind`: every delivery kind grounds its spec on the signed
    solution the same way. Returns the service repo; the grounding's contract digests are the renamed files'."""
    import re
    for repo in (root / "fx-api", root / "fx-meta", root / "fx-design"):
        for p in sorted(repo.rglob(f"*{base}*"), key=lambda p: -len(p.parts)):
            p.rename(p.with_name(p.name.replace(base, iid)))
        for p in [*repo.rglob("*.md"), *repo.rglob("*.yaml"), *repo.rglob("*.json")]:
            text = p.read_text(encoding="utf-8").replace(base, iid)
            p.write_text(re.sub(r"^kind: initiative$", f"kind: {kind}", text, flags=re.M), encoding="utf-8")
    repin_contracts(root / "fx-api", iid)
    return root / "fx-api"
