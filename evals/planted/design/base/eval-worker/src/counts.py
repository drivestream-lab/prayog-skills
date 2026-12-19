"""Counts titles per day for the weekly report."""
from app.bus import subscribe


@subscribe("report.weekly")
def count(event):
    return event["rows"]
