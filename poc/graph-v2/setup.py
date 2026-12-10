"""Build the PoC sandbox (called by setup.sh after it made the venv). Stdlib only.
usage: setup.py ROOT [--with-ux-skills]"""
import os
import subprocess
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
ITEM = "INIT-POC-001"
REPOS = {
    "poc-meta": {"type": "meta", "owner": "design-decider"},
    "poc-api": {"type": "service", "kind": "backend", "owner": "api-design", "providesApis": ["ctr-01"]},
    "poc-notify": {"type": "service", "kind": "backend", "owner": "notify-design", "providesApis": ["ctr-05"]},
    "poc-web": {"type": "service", "kind": "frontend", "owner": "web-design", "consumesApis": ["ctr-01", "ctr-05"]},
    "poc-analytics": {"type": "service", "kind": "backend", "owner": "data-design"},
    "poc-billing": {"type": "service", "kind": "backend", "owner": "billing-design"},
}
SEED = {
    "poc-api": {"src/items.py": '''\
        """Items API."""
        from app import route, bus, store


        @route("POST /items/{id}/bought")
        def mark_bought(id, member):
            item = store.mark_bought(id, member)
            bus.emit("item.bought", item)
            return item
        '''},
    "poc-notify": {"src/consumers.py": '''\
        """Notify flatmates."""
        from app import subscribe, push


        @subscribe("item.bought")
        def on_bought(item):
            push.to_flatmates(item.flat, f"{item.bought_by} bought {item.name}")
        '''},
    "poc-web": {"src/markBought.ts": '''\
        // The mark-bought button and the notifications feed.
        export async function markBought(id: string) {
          return fetch(`/items/${id}/bought`, { method: "POST" });
        }

        export const feed = new EventSource("/notify/feed");
        '''},
    "poc-analytics": {"src/counters.py": '''\
        """Count item events."""
        from app import subscribe, metrics


        @subscribe("item.*")
        def count(event):
            metrics.incr(event.type)
        '''},
    "poc-billing": {"src/invoice.py": '''\
        """Monthly invoice for the flat's subscription."""


        def invoice(flat, month):
            return {"flat": flat.id, "month": month, "amount": 0}
        '''},
}
SKILLS = {
    "next": ("Show the PoC frontier (what can run now, what waits, and why) for an item.",
             "{bin} next {{ID}}", "Show the output verbatim."),
    "sign": ("Sign a PoC gate (prd, ux, solution, contract, spec, plan) as the current identity.",
             "{bin} sign {{GATE}} {{ID}} [{{INSTANCE}}] [--as ACTOR]",
             "GATE and INSTANCE come from the user's words, e.g. `/sign contract INIT-POC-001 CTR-01 as poc-architect`."),
    "answer": ("Record the owner's answer to a PoC question.", "{bin} answer {{Q}} {{OPTION}} [--as ACTOR]",
               "Only record an answer the user gave you; never choose one yourself."),
    "map-impact": ("PoC solution lane: find which repos an item touches by searching the local code, with evidence.",
                   "{bin} do map-impact {{ID}} --from <draft.yaml>", "MAP"),
    "write-solution": ("PoC solution lane: write the solution (contracts, order).", "{bin} do write-solution {{ID}}", ""),
    "write-contract": ("PoC contract lane: write one contract in its provider repo.",
                       "{bin} do write-contract {{ID}} {{CTR}}", "CTR is the contract id, e.g. CTR-01."),
    "write-spec": ("PoC spec lane: write this repo's spec.", "{bin} do write-spec {{ID}}", ""),
    "plan-build": ("PoC plan lane: plan the build across repos.", "{bin} do plan-build {{ID}}", ""),
}
UX_SKILL = ("design-ux", "PoC UX lane: read the design in Figma and cite it.", "{bin} do design-ux {{ID}} --from <draft.yaml>", "UX")

MAP_TEXT = """\
Before running the command, do the impact search yourself — this is the real step:
1. Read the requirements in `../poc-meta/docs/prd/{{ID}}.md`.
2. Search every sibling repo folder (`../poc-*`, not poc-meta) for the code each requirement touches
   (e.g. what emits or subscribes to `item.bought`, what calls `/bought`). Use grep / read files.
3. Write `/tmp/impact-{{ID}}.yaml` with `repos:` — one row per service repo:
   `{repo, verdict: in|maybe|out, why, evidence: [{source: workspace, at: "<repo>@<full commit sha>", path, line, quote}]}`.
   `at` is `git -C ../<repo> rev-parse HEAD`; `quote` is text that is really on that line. A `maybe` row gets `q: Q1`.
   An `out` row has no evidence.
4. Run the command with `--from /tmp/impact-{{ID}}.yaml`. The engine re-checks every citation with git and refuses
   made-up ones. If it refuses, fix the rows and run again.
If the user says "scripted", run the command without --from (the engine searches by itself)."""
UX_TEXT = """\
First check that a Figma tool is in your tools (Cursor: the Figma plugin). If it is not, STOP and tell the user:
"Design access is not available: enable the Figma MCP in Cursor's MCP settings."
Otherwise:
1. Use the Figma tool on file `{figma_file}` (node `{figma_node}`, the "Mark bought" section) to read its frames.
2. Write `/tmp/ux-{{ID}}.yaml` with `screens: [{name: mark-bought, evidence: {source: figma, file, node, version,
   states: [the state frames you found]}}]` (version: the file's current version).
3. Run the command with `--from /tmp/ux-{{ID}}.yaml`. The engine re-checks it through Figma's REST API.
If the user says "scripted", run without --from."""


def sh(*a, cwd=None):
    subprocess.run(a, cwd=cwd, check=True, capture_output=True, text=True)


def skill_md(name, desc, cmd, extra, bin_, figma):
    body = {"MAP": MAP_TEXT, "UX": UX_TEXT}.get(extra, extra)
    body = body.replace("{figma_file}", figma["file"]).replace("{figma_node}", figma["node"])
    return textwrap.dedent(f"""\
        ---
        name: {name}
        description: {desc}
        ---
        # /{name} (PoC graph v2)

        Run from the repo folder open in this window. The item id defaults to {ITEM}.
        If the user says "as <identity>", add `--as <identity>` (nikd10x, poc-architect, agent-1).

        """) + (body + "\n\n" if body else "") + textwrap.dedent(f"""\
        Command:

            {cmd.format(bin=bin_)}

        Show the user the command output exactly as printed, including the NEXT box. Do not summarise it.
        If it says REFUSED, show the refusal and stop — never work around it.
        If the NEXT box shows a question, ask the user that question in chat (with its options and
        recommendation); record only their answer with /answer.
        """)


def main():
    root = Path(sys.argv[1]).resolve()
    with_ux = "--with-ux-skills" in sys.argv
    bin_ = root / "bin" / "poc"
    sys.path.insert(0, str(HERE))
    import yaml  # the venv has it
    scn = yaml.safe_load((HERE / "scenario.yaml").read_text())
    (root / ".poc-root").write_text("PoC graph v2 sandbox\n")
    (root / "bin").mkdir(exist_ok=True)
    py = root / ".venv/bin/python"
    for name, target in (("poc", "poc.py"), ("poc-agent", "agent.py")):
        p = root / "bin" / name
        p.write_text(f'#!/bin/sh\nPOC_HOME="{root}" exec "{py}" "{HERE / target}" "$@"\n')
        p.chmod(0o755)
    (root / "FINDINGS.md").write_text(textwrap.dedent("""\
        # PoC walk findings

        One line per finding: scenario, what you expected, what happened, how it felt.

        | # | Scenario | Expected | Happened | Verdict (ok / confusing / wrong) |
        |---|---|---|---|---|
        """))
    services = {}
    for name, meta in REPOS.items():
        r = root / name
        r.mkdir()
        sh("git", "init", "-q", "-b", "develop", cwd=r)
        for rel, code in SEED.get(name, {}).items():
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(textwrap.dedent(code))
        services[name] = {k: v for k, v in meta.items()}
        skills = dict(SKILLS)
        for skill, (desc, cmd, extra) in skills.items():
            for rt in (".cursor/skills", ".claude/skills"):
                d = r / rt / skill
                d.mkdir(parents=True)
                (d / "SKILL.md").write_text(skill_md(skill, desc, cmd, extra, bin_, scn["figma"]))
        if with_ux:
            name_, desc, cmd, extra = UX_SKILL
            for rt in (".cursor/skills", ".claude/skills"):
                d = r / rt / name_
                d.mkdir(parents=True)
                (d / "SKILL.md").write_text(skill_md(name_, desc, cmd, extra, bin_, scn["figma"]))
    meta = root / "poc-meta"
    (meta / "config").mkdir()
    (meta / "config/service-catalog.yaml").write_text(yaml.safe_dump({"services": services}, sort_keys=False))
    (meta / "config/governance.yaml").write_text(yaml.safe_dump(
        {"lanes": {"ux": {"enabled": False}}, "design": {"figma_file": scn["figma"]["file"]}}, sort_keys=False))
    prd = meta / f"docs/prd/{ITEM}.md"
    prd.parent.mkdir(parents=True)
    reqs = "\n".join(f"- {k}: {v}" for k, v in scn["requirements"].items())
    prd.write_text(f"---\nitem: {ITEM}\nkind: initiative\nskill: write-prd\nlane: pm\nrepo: poc-meta\nact: author\n"
                   f"actor: agent-1\nactor-type: agent\nmodel: poc-agent\nuser_visible: true\n---\n"
                   f"# {scn['title']}\n\n{reqs}\n")
    for name in REPOS:
        sh("git", "add", "-A", cwd=root / name)
        sh("git", "-c", "user.name=setup", "-c", "user.email=setup@poc.local", "commit", "-qm", "seed", cwd=root / name)
    print(f"sandbox ready: {root}\n  open {root / 'poc-meta'} in Cursor, then: /next {ITEM}\n  terminal: {bin_} next {ITEM}")


if __name__ == "__main__":
    main()
