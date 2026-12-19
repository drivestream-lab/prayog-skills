"""Replays every example of an OpenAPI spec against a served stub: each named request gets the response
example of the same name, with its status. Usage: replay.py URL SPEC"""
import json
import sys
import urllib.error
import urllib.request

url, spec = sys.argv[1], json.load(open(sys.argv[2]))
bad = 0
for path, item in spec["paths"].items():
    for method, op in item.items():
        asked = next(iter(op["requestBody"]["content"].values()))["examples"]
        for name, ex in asked.items():
            code, want = next((c, next(iter(r["content"].values()))["examples"][name]["value"])
                              for c, r in op["responses"].items()
                              if name in next(iter(r["content"].values())).get("examples", {}))
            req = urllib.request.Request(url + path, data=json.dumps(ex["value"]).encode(), method=method.upper(),
                                         headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req) as r:
                    got = (r.status, json.load(r))
            except urllib.error.HTTPError as e:
                got = (e.code, json.load(e))
            if got != (int(code), want):
                bad += 1
                print(f"{name}: {method.upper()} {path} gave {got}, the spec promises {(int(code), want)}")
sys.exit(1 if bad else 0)
