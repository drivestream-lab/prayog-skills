"""The module of mount: place one release into one repo, and check what was placed."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from prayog import steps
from prayog.paper import Unreadable

QUESTION = "Is the harness in this repo, at which release, and intact?"
READS = "A harness release and the target repo"
WRITES = "Harness files and the mount record"

ROOT = Path(__file__).resolve().parent.parent
ROLES = ("meta", "solution-design", "service")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _release() -> dict:
    path = ROOT / "release.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        raise Unreadable("bad-format", f"cannot read release.json: {err}") from err


def _dest(src: str, skills_dir: str) -> str:
    if src.startswith("skills/"):
        return skills_dir.rstrip("/") + "/" + src[len("skills/"):]
    if src.startswith("workflows/"):
        return ".github/workflows/" + Path(src).name
    if src in ("bin/prayog",) or src.startswith("prayog/") or src.startswith("formats/") or src in (
        "VERSION", "LICENSE", "release.json",
    ):
        return ".prayog/" + src
    return src


def _plan(role: str, skills_dir: str) -> list[tuple[str, str]]:
    release = _release()
    rows = []
    for src in release["files"]:
        if src == "examples/prayog.toml":
            continue
        rows.append((src, _dest(src, skills_dir)))
    return rows


def _write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _folders(role: str) -> list[str]:
    found: list[str] = []
    for fmt in steps.load_all():
        head = fmt["path"].split("/")[0]
        if "{" in head:
            continue
        wanted = fmt.get("per") == "item" or (role == "meta" and fmt.get("per") == "programme")
        if wanted and head not in found:
            found.append(head)
    if role == "meta" and "runs" not in found:
        found.append("runs")
    return [name + "/" for name in found]


def place(repo: Path, role: str, skills_dir: str, dry: bool, as_json: bool) -> int:
    if role not in ROLES:
        raise Unreadable("bad-programme-file", f"role must be one of {', '.join(ROLES)}")
    repo = repo.resolve()
    planned = _plan(role, skills_dir)
    actions = []
    for src, dest in planned:
        target = repo / dest
        source = ROOT / src
        if not source.is_file():
            raise Unreadable("no-file", f"{src} is not in this release")
        state = "add" if not target.exists() else ("keep" if target.read_bytes() == source.read_bytes() else "change")
        actions.append({"path": dest, "action": state})
    new_paths = {dest for _, dest in planned}
    old_paths = _old_paths(repo)
    dropped = [path for path in old_paths if path not in new_paths]
    for path in dropped:
        actions.append({"path": path, "action": "remove"})
    extras = _folders(role)
    if role == "meta" and not (repo / "prayog.toml").exists():
        actions.append({"path": "prayog.toml", "action": "add"})
    if dry:
        payload = {"role": role, "skills_dir": skills_dir, "files": actions, "folders": extras}
        if as_json:
            print(json.dumps(payload))
        else:
            for row in actions:
                print(f"{row['action']} {row['path']}")
        return 0
    for path in dropped:
        target = repo / path
        if target.is_file():
            target.unlink()
    for src, dest in planned:
        _write(repo / dest, (ROOT / src).read_bytes())
        if dest.endswith("bin/prayog"):
            (repo / dest).chmod(0o755)
    for folder in extras:
        (repo / folder).mkdir(parents=True, exist_ok=True)
    if role == "meta" and not (repo / "prayog.toml").exists():
        example = ROOT / "examples" / "prayog.toml"
        _write(repo / "prayog.toml", example.read_bytes())
    files = []
    for _, dest in planned:
        files.append({"path": dest, "sha256": _sha(repo / dest)})
    record = {
        "release": _release()["release"],
        "role": role,
        "skills_dir": skills_dir,
        "files": files,
    }
    mount_json = repo / ".prayog" / "mount.json"
    text = json.dumps(record, indent=2) + "\n"
    if not mount_json.is_file() or mount_json.read_text(encoding="utf-8") != text:
        _write(mount_json, text.encode("utf-8"))
    if as_json:
        print(json.dumps(record))
    else:
        print(f"mounted {_release()['release']} as {role}")
    return 0


def _old_paths(repo: Path) -> list[str]:
    path = repo / ".prayog" / "mount.json"
    if not path.is_file():
        return []
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    rows = record.get("files") if isinstance(record, dict) else None
    if not isinstance(rows, list):
        return []
    return [row["path"] for row in rows if isinstance(row, dict) and "path" in row]


def check(repo: Path, as_json: bool) -> int:
    path = repo / ".prayog" / "mount.json"
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        raise Unreadable("no-file", f"cannot read the mount record: {err}") from err
    if not isinstance(record, dict) or not isinstance(record.get("files"), list) or "release" not in record:
        raise Unreadable("bad-header", "the mount record is not a complete record")
    findings = []
    mounted = repo / ".prayog" / "release.json"
    try:
        held = json.loads(mounted.read_text(encoding="utf-8")).get("release")
    except (OSError, json.JSONDecodeError):
        held = None
    if record.get("release") != held:
        findings.append(
            f"mount.json release {record.get('release')} differs from release.json release {held}"
        )
    for row in record.get("files", []):
        target = repo / row["path"]
        if not target.is_file():
            findings.append(row["path"])
            continue
        if _sha(target) != row["sha256"]:
            findings.append(row["path"])
    if as_json:
        print(json.dumps({"findings": findings}))
    elif findings:
        for name in findings:
            print(name)
    else:
        print("pass")
    return 1 if findings else 0


def run(repo: str | None, role: str | None, skills_dir: str, dry: bool, check_only: bool, as_json: bool) -> int:
    try:
        if check_only:
            return check(Path(repo or ".").resolve(), as_json)
        if not repo or not role:
            raise Unreadable("bad-programme-file", "mount needs a repo and --role")
        return place(Path(repo), role, skills_dir, dry, as_json)
    except Unreadable as err:
        if as_json:
            print(json.dumps({"refused": {"code": err.code, "message": err.message}}))
        else:
            print(f"refused: {err.code}: {err.message}", file=sys.stderr)
        return 2
