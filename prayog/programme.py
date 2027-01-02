"""Read the programme file and find the repo a command is running in."""
from __future__ import annotations

import subprocess
import tomllib
from pathlib import Path

from prayog.paper import Unreadable

REQUIRED = ("programme", "release", "roles", "limits")


def find_root(start: Path | None = None) -> Path:
    here = (start or Path.cwd()).resolve()
    for folder in (here, *here.parents):
        if (folder / "prayog.toml").is_file():
            return folder
    raise Unreadable("bad-programme-file", "no programme file in this folder or its parents")


def load(root: Path) -> dict:
    path = Path(root) / "prayog.toml"
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except OSError as err:
        raise Unreadable("bad-programme-file", f"cannot read {path}: {err.strerror}") from err
    except tomllib.TOMLDecodeError as err:
        raise Unreadable("bad-programme-file", f"{path} is not valid TOML ({err})") from err
    except UnicodeDecodeError as err:
        raise Unreadable("bad-programme-file", f"{path} is not UTF-8 text") from err
    for key in REQUIRED:
        if key not in data:
            raise Unreadable("bad-programme-file", f"{path} has no {key!r}")
    if not isinstance(data["roles"], dict) or not isinstance(data["limits"], dict):
        raise Unreadable("bad-programme-file", f"{path}: roles and limits must be tables")
    if "review_rounds" not in data["limits"] or not isinstance(data["limits"]["review_rounds"], int):
        raise Unreadable("bad-programme-file", f"{path}: limits.review_rounds must be an integer")
    _independence(data["roles"], path)
    return data


def report(root: Path, next_role: str | None = None) -> str:
    data = load(root)
    from prayog import steps

    about = steps.about_format(steps.load_all())
    prefix = (about or {}).get("settle_prefix") or ""
    if not prefix:
        return ""
    lines = []
    roles = data["roles"]
    seen = []
    for fmt in steps.writer_formats(steps.load_all()):
        role = prefix + (fmt.get("role") or "")
        if not role or role in seen or role not in roles:
            continue
        seen.append(role)
        if next_role and role != next_role:
            continue
        holders = _people(roles, role)
        if holders and all(name == "agent" for name in holders):
            lines.append(
                f"{role} is held only by an agent; a person must hold that role before it can settle"
            )
    return "\n".join(lines)


def _people(roles: dict, name: str) -> list[str]:
    value = roles.get(name, [])
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        raise Unreadable("bad-programme-file", f"roles.{name} must be a list of names")
    return value


def _independence(roles: dict, path: Path) -> None:
    from prayog import steps

    all_fmts = steps.load_all()
    writer_roles = []
    for fmt in steps.writer_formats(all_fmts):
        role = fmt.get("role")
        if role and role not in writer_roles:
            writer_roles.append(role)
    about = steps.about_format(all_fmts)
    reviewer_role = about["role"] if about else "reviewer"
    reviewers = _people(roles, reviewer_role)
    approvers = [a for a in _people(roles, "approver") if a != "agent"]
    if not writer_roles or not reviewers or not approvers:
        raise Unreadable("bad-programme-file", f"{path}: roles cannot fill writer, reviewer and approver")
    for name in writer_roles:
        writers = _people(roles, name)
        if not writers:
            raise Unreadable("bad-programme-file", f"{path}: roles.{name} has no writer")
        found = False
        for writer in writers:
            for reviewer in reviewers:
                for approver in approvers:
                    writer_ok = reviewer != writer or (writer == "agent" and reviewer == "agent")
                    if writer_ok and approver != writer:
                        found = True
        if not found:
            raise Unreadable("bad-programme-file", f"{path}: one person is the only writer and the only approver")


def actor(root: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "config", "user.name"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        return out.stdout.strip() or "unknown"
    except OSError:
        return "unknown"
