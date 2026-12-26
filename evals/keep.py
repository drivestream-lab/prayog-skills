"""Keep the papers and mount.json of a finished run. Drop the mounted harness."""
from __future__ import annotations

import shutil
from pathlib import Path


def keep_mount_only(folder: Path) -> None:
    folder = Path(folder).resolve()
    mount = folder / ".prayog" / "mount.json"
    held = mount.read_bytes() if mount.is_file() else None
    for name in (".prayog", ".claude", ".github"):
        path = folder / name
        if path.exists():
            shutil.rmtree(path)
    if held is not None:
        dest = folder / ".prayog"
        dest.mkdir()
        (dest / "mount.json").write_bytes(held)
