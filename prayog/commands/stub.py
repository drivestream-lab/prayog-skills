#!/usr/bin/env python3
"""Serve a contract's stub from its spec — the fallback when the programme declares no stub tool.

Usage: prayog stub SPEC [--port N]

The spec is the stub (spec-first): consumers build against what the provider's
OpenAPI or AsyncAPI file promises, served from that file, never against a
hand-written fake. A programme declares a full tool per contract type in its
delivery file (`stub_tools`: a command with {spec} and {port}); this serves only
the spec's own examples, with the standard library:

  OpenAPI   each operation answers with an example response. A request body
            equal to one of the operation's named request examples gets the
            response example of the same name (and its status); otherwise the
            first example of the lowest 2xx response.
  AsyncAPI  GET /<channel> returns the example messages of that channel, as a
            JSON list.

A request the spec has no example for answers 501 and says so: the gap is the
spec's, never filled in here. The spec is JSON, or YAML (PyYAML when installed,
else the subset prayog/yamlread.py reads). Runs until stopped; prints
`serving <spec> on http://127.0.0.1:<port>` once it listens. Exit 2 on a usage
error or an unreadable spec. Stdlib only.
"""
from __future__ import annotations

import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

METHODS = ("get", "put", "post", "delete", "patch", "head", "options")


def load(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        return json.loads(text)
    from prayog import yamlread
    return yamlread.load(text) or {}


def _examples(node: Any) -> dict[str, Any]:
    """A media node's examples by name ({name: {value}} or a single `example`)."""
    if not isinstance(node, dict):
        return {}
    named = {k: (v.get("value") if isinstance(v, dict) and "value" in v else v)
             for k, v in (node.get("examples") or {}).items()}
    return named or ({"example": node["example"]} if "example" in node else {})


def _media(op_part: Any) -> dict:
    content = (op_part or {}).get("content") or {} if isinstance(op_part, dict) else {}
    return next(iter(content.values()), {}) if content else {}


def _route(template: str) -> re.Pattern:
    return re.compile("^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(template)) + "/?$")


def answer(spec: dict, method: str, path: str, body: Any) -> tuple[int, Any]:
    """The status and JSON body the spec's examples give for one request."""
    path = path.split("?", 1)[0]
    if "asyncapi" in spec:
        for name, ch in (spec.get("channels") or {}).items():
            if method == "get" and _route("/" + str(ch.get("address") or name).lstrip("/")).match(path):
                msgs = (ch.get("messages") or {}).values() if isinstance(ch.get("messages"), dict) else []
                return 200, [ex.get("payload", ex) for m in msgs if isinstance(m, dict)
                             for ex in m.get("examples") or [] if isinstance(ex, dict)]
        return 501, {"error": f"no channel in the spec for {path}"}
    for template, item in (spec.get("paths") or {}).items():
        op = (item or {}).get(method) if isinstance(item, dict) else None
        if not isinstance(op, dict) or not _route(template).match(path):
            continue
        responses = {str(code): r for code, r in (op.get("responses") or {}).items()}
        asked = _examples(_media(op.get("requestBody")))
        name = next((n for n, v in asked.items() if v == body), None)
        if name is not None:
            for code, r in sorted(responses.items()):
                if name in _examples(_media(r)):
                    return int(code), _examples(_media(r))[name]
        for code, r in sorted(responses.items()):
            ex = _examples(_media(r))
            if code.startswith("2") and ex:
                return int(code), next(iter(ex.values()))
        return 501, {"error": f"the spec has no example response for {method.upper()} {template}"}
    return 501, {"error": f"no operation in the spec for {method.upper()} {path}"}


def serve(spec: dict, label: str, port: int) -> None:
    class Handler(BaseHTTPRequestHandler):
        def _do(self) -> None:
            n = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(n) if n else b""
            try:
                body = json.loads(raw) if raw else None
            except ValueError:
                body = raw.decode("utf-8", "replace")
            status, out = answer(spec, self.command.lower(), self.path, body)
            data = json.dumps(out).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _do

        def log_message(self, *_: Any) -> None:
            pass

    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"serving {label} on http://127.0.0.1:{httpd.server_address[1]}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


def main(argv: list[str]) -> int:
    args = argv[1:]
    port = 0
    if "--port" in args:
        i = args.index("--port")
        if i + 1 >= len(args) or not args[i + 1].isdigit():
            print(__doc__)
            return 2
        port, args = int(args[i + 1]), args[:i] + args[i + 2:]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        spec = load(Path(args[0]))
    except (OSError, ValueError) as e:
        print(f"unreadable spec {args[0]}: {e}")
        return 2
    serve(spec, args[0], port)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
