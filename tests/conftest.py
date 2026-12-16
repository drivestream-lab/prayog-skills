# The fixture repos under tests/fixtures/ carry their own sample tests (a service repo's
# acceptance tests); they are data for the validators, never part of this suite.
collect_ignore = ["fixtures"]

import os  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402

from support import GH_TEAMS_SH  # noqa: E402


def pytest_configure(config):
    """Every `gh` the scripts run answers team reads offline (fake_gh_teams.py) and hands any other call to the
    real gh: no test reads a forge team."""
    real = shutil.which("gh") or ""
    bin_dir = Path(tempfile.mkdtemp(prefix="prayog-gh-"))
    gh = bin_dir / "gh"
    rest = f'exec "{real}" "$@"\n' if real else 'echo "gh: not installed" >&2\nexit 127\n'
    gh.write_text(f"#!/bin/sh\n{GH_TEAMS_SH}{rest}")
    gh.chmod(0o755)
    os.environ["PATH"] = f"{bin_dir}{os.pathsep}{os.environ['PATH']}"
