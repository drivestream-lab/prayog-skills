"""Read the programme file and find the repo a command is running in."""
from __future__ import annotations

import tomllib
from pathlib import Path

from prayog.paper import Unreadable

REQUIRED = ("programme", "release", "roles", "limits")
ROLE_KEYS = ("sponsor", "product", "tech-lead", "builder", "reviewer", "challenger", "approver")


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
    writers = []
    for name in writer_roles:
        people = _people(roles, name)
        if not people:
            raise Unreadable("bad-programme-file", f"{path}: roles.{name} has no writer")
        writers.extend(people)
    about = steps.about_format(all_fmts)
    reviewer_role = about["role"] if about else "reviewer"
    reviewers = _people(roles, reviewer_role)
    approvers = [a for a in _people(roles, "approver") if a != "agent"]
    if not writers or not reviewers or not approvers:
        raise Unreadable("bad-programme-file", f"{path}: roles cannot fill writer, reviewer and approver")
    for writer in writers:
        for reviewer in reviewers:
            for approver in approvers:
                writer_ok = reviewer != writer or (writer == "agent" and reviewer == "agent")
                if writer_ok and approver != writer:
                    return
    raise Unreadable("bad-programme-file", f"{path}: one person is the only writer and the only approver")
