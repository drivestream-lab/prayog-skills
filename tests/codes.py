"""List every finding code. A helper for tests, not a command."""
from prayog import formats


def listing() -> list[tuple[str, str, str]]:
    rows = []
    for name in formats.names():
        for attr in formats.load(name)["attribute"]:
            rows.append((attr["id"], attr["kind"], attr["statement"]))
    return rows
