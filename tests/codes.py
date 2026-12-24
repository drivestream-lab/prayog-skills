"""List every finding code. A helper for tests, not a command."""
from prayog import formats


def all_codes() -> list[str]:
    return [a["id"] for name in formats.names() for a in formats.load(name)["attribute"]]
