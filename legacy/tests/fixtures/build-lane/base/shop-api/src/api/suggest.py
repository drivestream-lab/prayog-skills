NAMES = ["ab", "ac", "b"]


def suggest(prefix: str) -> list[str]:
    return [n for n in NAMES if prefix and n.startswith(prefix)][:5]
