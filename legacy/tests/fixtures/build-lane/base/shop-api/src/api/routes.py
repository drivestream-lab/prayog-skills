from api.suggest import suggest


def route(path: str, q: str) -> list[str]:
    return suggest(q) if path == "/suggest" else []
