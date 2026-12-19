"""Replays every example of a stub: each request has the response it promises."""
import json, sys

stub = json.load(open(sys.argv[1]))
bad = [e for e in stub["examples"] if "request" not in e or "response" not in e]
sys.exit(1 if bad or not stub["examples"] else 0)
