"""The title service: echoes a book title back, and announces each one."""
from app.bus import publish


def echo(title: str) -> dict:
    if not title.strip():
        raise ValueError("empty title")
    publish("title.echoed", {"title": title})
    return {"text": title}
