"""The one entry point: `prayog <command> [args]` (docs/architecture.md § Commands).

Usage:
  prayog <command> [args]        a command below; `prayog <command> --help` for its own usage
  prayog lint <paper> [args]     one paper's rules (contract `validator: papers.<paper>`)
  prayog gate <gate> REPO ID …   one gate's refusals (contract `script: gates.<gate>`)
  prayog help                    this text

Exit 0 on pass, 1 on a refusal or failure, 2 on a usage error; check also exits 3 on a hold.
"""
from __future__ import annotations

import ast
import importlib
from pathlib import Path

# command -> its module under prayog/
COMMANDS = {
    "check": "commands.check",
    "frontier": "commands.frontier",
    "ids": "commands.item_ids",
    "session": "commands.session",
    "delivery": "commands.delivery",
    "render-setup": "commands.render_setup",
    "stamp": "commands.stamp",
    "ask": "commands.ask",
    "claim": "commands.claim",
    "send-back": "commands.send_back",
    "receipt": "commands.receipt",
    "upstream": "commands.upstream",
    "board-plan": "commands.board_plan",
    "board-bind": "commands.board_bind",
    "board-links": "commands.board_links",
    "required-checks": "commands.required_checks",
    "policy": "ci.github",
}


def _usage() -> int:
    print(__doc__.strip())
    print("\nCommands:")
    for name, mod in COMMANDS.items():
        src = Path(__file__).resolve().parent.joinpath(*mod.split(".")).with_suffix(".py")
        head = (ast.get_docstring(ast.parse(src.read_text(encoding="utf-8"))) or "").splitlines()
        print(f"  {name:16} {head[0] if head else ''}")
    return 2


def main(argv: list[str]) -> int:
    """Run a command; an integration branch that cannot be read refuses it (pm.IntegrationError, never a guess)."""
    from prayog import manifest as pm
    try:
        return _run(argv)
    except pm.IntegrationError as e:
        print(f"REFUSE  {e}")
        return 1


def _run(argv: list[str]) -> int:
    from prayog import manifest as pm
    if not argv or argv[0] in ("help", "-h", "--help"):
        return _usage()
    cmd, rest = argv[0], argv[1:]
    if cmd in ("lint", "gate"):
        if not rest:
            print(f"usage: prayog {cmd} <{'paper' if cmd == 'lint' else 'gate'}> [args]")
            return 2
        pkg = "papers" if cmd == "lint" else "gates"
        try:
            mod = importlib.import_module(f"prayog.rules.{pkg}.{rest[0].replace('-', '_')}")
        except ModuleNotFoundError:
            print(f"unknown {pkg[:-1]}: {rest[0]}")
            return 2
        args = [f"prayog {cmd} {rest[0]}", *rest[1:]]
        if hasattr(mod, "main"):  # a rule module with its own flags or output
            return mod.main(args)
        if cmd == "lint":
            return pm.run_main(args, mod.lint, mod.__doc__, getattr(mod, "after_pass", None))
        return pm.gate_main(args, mod.__name__, mod.__doc__)
    if cmd not in COMMANDS:
        print(f"unknown command: {cmd}\n")
        return _usage()
    mod = importlib.import_module(f"prayog.{COMMANDS[cmd]}")
    return mod.main([f"prayog {cmd}", *rest])
