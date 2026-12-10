"""PoC graph v2 CLI: next / do / sign / answer / claim / release / enable-ux. See FORMATS.md.
Every command prints the NEXT box from the frontier, so skills never compute their own `Next:`."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine as E   # noqa: E402
import verify        # noqa: E402

DEFAULT_ACTOR = "nikd10x"
ICON = {"runnable": "▶", "taken": "⧗", "blocked": "?", "partial": "✎", "stale": "⟳", "waiting": "⏸",
        "skipped": "–", "done": "✓"}


# ------------------------------------------------------------------ rendering (the NEXT box)
def render(fr: dict, actor: str | None = None) -> str:
    es = [dict(e, state="runnable", reason=(e.get("reason") or "") + " your claim") if e["state"] == "taken" and e.get("by") == actor else e
          for e in fr["entries"]]
    lines = [f"NEXT — {fr['item']} ({fr['kind']})" + ("  ✓ flow complete" if fr["done"] else "")]

    def where(e):
        return f"in {e['repo']}" if e.get("repo") else ""

    def what(e):
        if e.get("type") == "step":
            return f"{e['lane']} · /{e['step']}" + (f" {e['instance']}" if e.get("instance") else "")
        if e.get("type") == "gate":
            return f"{e['lane'] or e['gate']} · sign {e['gate']}" + (f" {e['instance']}" if e.get("instance") else "")
        return f"{e.get('lane') or ''} · {e.get('block') or ''}" + (f" {e['instance']}" if e.get("instance") else "")

    order = ["stale", "runnable", "partial", "blocked", "taken", "waiting", "skipped"]
    for state in order:
        for e in [x for x in es if x["state"] == state]:
            tail = ""
            if state == "runnable":
                who = e.get("who")
                tail = f"  {e.get('command', '')}" + (f"   signers: {', '.join(who)}" if isinstance(who, list) else "")
                if e.get("reason"):
                    tail += f"   ({e['reason']})"
            elif state == "stale":
                tail = f"  changed: {', '.join(e['changed'])}  → {e.get('command')}   signers: {', '.join(e.get('who') or [])}"
            elif state == "partial":
                tail = f"  still needs: {', '.join(e['missing'])} → {e.get('command')}   signers: {', '.join(e.get('who') or [])}"
            elif state == "blocked":
                tail = "  waiting on " + "; ".join(
                    f"{q['q']} ({q['owner_team']}): {q['question']} {q['options']} rec {q.get('recommendation')}"
                    f" → poc answer {q['q']} <option>" for q in e["questions"])
            elif state == "taken":
                tail = f"  taken by {e.get('by')}"
            elif state in ("waiting", "skipped"):
                tail = f"  {e.get('reason', '')}"
            lines.append(f"  {ICON[state]} {what(e):<40} {where(e):<16}{tail}")
    done = [x for x in es if x["state"] == "done"]
    if done:
        lines.append("  ✓ done: " + ", ".join(
            (f"{d['gate']} gate" if d.get("type") == "gate" else f"/{d['step']}") + (f" {d['instance']}" if d.get("instance") else "")
            for d in done))
    return "\n".join(lines)


# ------------------------------------------------------------------ helpers
def cwd_repo(root: Path) -> str | None:
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    except OSError:
        return None
    if not top:
        return None
    p = Path(top).resolve()
    return p.name if p.parent == root.resolve() else None


def find(P: E.Programme, item: str, typ: str, name: str, key: str | None) -> dict | None:
    for e in P.frontier(item)["entries"]:
        if e.get("type") == typ and e.get(typ if typ == "gate" else "step") == name and (e.get("instance") or None) == (key or None):
            return e
    return None


def why_not(P, item, name, key) -> str:
    fr = P.frontier(item)
    mine = [e.get("reason") for e in fr["entries"] if key and e.get("instance") == key and e.get("reason")]
    if mine:
        return mine[0]
    stale = [e for e in fr["entries"] if e["state"] == "stale"]
    if stale:
        s = stale[0]
        return f"gate {s['gate']}{' ' + s['instance'] if s.get('instance') else ''} is stale ({', '.join(s['changed'])} changed) — re-sign it first"
    first = next((e for e in fr["entries"] if e["state"] in ("runnable", "blocked", "partial", "taken")), None)
    return (f"the flow is at {first.get('step') or first.get('gate')} in {first.get('repo')} ({first['state']})"
            if first else "it is not reachable yet")


def stamp(P, ctx, skill, actor, repo, model=None) -> dict:
    i = P.ident(actor)
    d = {"item": ctx.item, "kind": ctx.kind, "skill": skill, "lane": ctx.lane, "repo": repo, "act": "author",
         "actor": actor, "actor-type": i["type"], "model": model or ("poc-agent" if i["type"] == "agent" else "n/a")}
    if ctx.key:
        d["instance"] = ctx.key
    return d


# ------------------------------------------------------------------ step content (stubs: the flow is tested, not the writing)
def gen_map_impact(P, ctx, draft):
    scn = P.scn
    if draft:
        rows = E.load_yaml(Path(draft)).get("repos") if isinstance(E.load_yaml(Path(draft)), dict) else E.load_yaml(Path(draft))
    else:
        rows = []
        for name, svc in P.catalog.items():
            if svc.get("type") != "service":
                continue
            repo = P.repo(name)
            head = E.git(repo, "rev-parse", "HEAD")
            row = {"repo": name, "verdict": "out", "why": "no requirement touches what it owns (searched for: "
                   + ", ".join(s["pattern"] for s in scn["search"]) + ")"}
            for s in scn["search"]:
                hit = E.git(repo, "grep", "-n", "-F", s["pattern"], "HEAD", "--", ".", ":(exclude).cursor", ":(exclude).claude", check=False)
                if hit:
                    first = hit.splitlines()[0]          # HEAD:path:line:text
                    _, path, line, _ = first.split(":", 3)
                    row = {"repo": name, "verdict": s["verdict"], "why": s["why"],
                           "evidence": [{"source": "workspace", "at": f"{name}@{head}", "path": path, "line": int(line),
                                         "quote": s["pattern"]}]}
                    if s["verdict"] == "maybe":
                        row["q"] = "Q1"
                    break
            rows.append(row)
    fails = []
    for r in rows:
        for ev in r.get("evidence") or []:
            ok, why = verify.workspace(P.root, ev)
            if ok != "ok":
                fails.append(f"{r['repo']}: {why}")
        if r.get("verdict") in ("in", "maybe") and not r.get("evidence"):
            fails.append(f"{r['repo']}: verdict {r['verdict']} has no evidence")
    if fails:
        raise E.Refusal("unverified evidence — fix or remove these rows, then run again:\n    " + "\n    ".join(fails))
    qs = P.questions(ctx.item)
    for s in scn["search"]:
        if s.get("question") and any(r.get("q") == "Q1" for r in rows) and not any(q["q"] == "Q1" for q in qs):
            qs.append({"q": "Q1", "step": "map-impact", **s["question"], "answer": None, "answered_by": None})
    P.save_questions(ctx.item, qs)
    body = "Impact of " + ctx.item + ". Each in/maybe row cites code found by searching the local repos; " \
           "the engine re-checked every citation with git."
    return {"repos": rows}, body


def gen_design_ux(P, ctx, draft):
    f = P.scn["figma"]
    if draft:
        screens = E.load_yaml(Path(draft))["screens"]
    else:
        ver = verify.figma_version(f["file"]) or "unknown"
        screens = [{"name": f["screen"], "evidence": {"source": "figma", "file": f["file"], "node": f["node"],
                                                       "version": ver, "states": f["states"]}}]
    notes = []
    for s in screens:
        ok, why = verify.figma(s["evidence"])
        if ok == "fail":
            raise E.Refusal(f"unverified design evidence for {s['name']}: {why}")
        notes.append(f"{s['name']}: {ok} — {why}")
    return {"screens": screens}, "Design for " + ctx.item + ".\n\n" + "\n".join(notes)


def gen_solution(P, ctx, draft):
    inn = {k for k, _ in P.instances("impact.in", ctx) or []}
    contracts = [c for c in P.scn["contracts"] if c["provider"] in inn and set(c["consumers"]) <= inn]
    providers = [c["provider"] for c in contracts]
    order = list(dict.fromkeys(providers + sorted(inn - set(providers))))
    return {"contracts": contracts, "order": order}, f"Solution for {ctx.item}: {len(inn)} repos, {len(contracts)} contracts."


def gen_contract(P, ctx, draft):
    c = ctx.inst
    return {"contract": c["id"], "version": c["version"], "fields": c.get("fields") or []}, \
        f"{c['id']} v{c['version']} ({c['type']}), provided by {c['provider']} for {', '.join(c['consumers'])}."


def gen_spec(P, ctx, draft):
    base = ctx.but(of=None, inst=None, key=None)
    provides, needs = [], []
    for k, c in P.instances("solution.contracts", base) or []:
        ref = f"{k}@v{c['version']}"
        if c["provider"] == ctx.key:
            provides.append(ref)
        if ctx.key in c.get("consumers") or []:
            needs.append(ref)
    data = {"provides": provides, "needs": needs}
    ux = P.art_path("ux", base)
    if ux.exists() and P.catalog[ctx.key].get("kind") == "frontend":
        data["screens"] = [s["evidence"] for s in E.frontmatter(ux)[0].get("screens") or []]
    return data, f"Spec for {ctx.key}."


def gen_plan(P, ctx, draft):
    block = P.find_block("per-repo")
    inn = [k for k, _ in P.instances("impact.in", ctx) or []]
    covers = [k for k, inst in P.instances("impact.in", ctx) or []
              if P.gate_state("spec", ctx.but(of="repo", inst=inst, key=k, lane="spec"))[0] == "done"]
    sol = E.frontmatter(P.art_path("solution", ctx))[0]
    order = [r for r in sol.get("order") or [] if r in covers]
    return {"covers": covers, "order": order, "waiting": [r for r in inn if r not in covers]}, \
        f"Build plan for {ctx.item}: {len(covers)} of {len(inn)} repos planned."


GEN = {"map-impact": gen_map_impact, "design-ux": gen_design_ux, "write-solution": gen_solution,
       "write-contract": gen_contract, "write-spec": gen_spec, "plan-build": gen_plan}


# ------------------------------------------------------------------ commands
def do(item, skill, key, actor, here, draft=None, model=None) -> str:
    P = E.Programme()
    i = P.ident(actor)
    if skill == "write-spec" and not key:
        key = here
    e = find(P, item, "step", skill, key)
    if not e:
        raise E.Refusal(f"/{skill}{' ' + key if key else ''} cannot run yet for {item}: {why_not(P, item, skill, key)}")
    if e["state"] == "done":
        raise E.Refusal(f"/{skill}{' ' + key if key else ''} is already done for {item}")
    if e["state"] == "blocked":
        qs = ", ".join(q["q"] for q in e["questions"])
        raise E.Refusal(f"/{skill} is waiting on {qs} — the owner answers with `poc answer {qs} <option>`")
    if here != e["repo"]:
        raise E.Refusal(f"/{skill}{' ' + key if key else ''} runs in {e['repo']}, not {here or 'this folder'} — "
                        f"open {e['repo']} in Cursor and run it there")
    if i["type"] not in P.ct["autonomy"]["author"]:
        raise E.Refusal(f"a {i['type']} may not author steps")
    ctx = P.ctx_for(item, e["lane"], e.get("of"), key)
    P.claim(e["repo"], e["branch"], actor)
    data, body = GEN[skill](P, ctx, draft)
    art = next(b["produces"] for b in walk_blocks(P) if b.get("skill") == skill)
    E.write_artifact(P.art_path(art, ctx), {**stamp(P, ctx, skill, actor, e["repo"], model), **data}, body)
    P.commit(e["repo"], actor, f"{skill} {item}{' ' + key if key else ''}")
    P.commit(E.META, actor, f"{skill} {item}: records")
    return f"✓ /{skill}{' ' + key if key else ''} written by {actor} in {e['repo']}\n\n" + render(E.Programme().frontier(item), actor)


def walk_blocks(P):
    def walk(bs):
        for b in bs or []:
            yield b
            for br in b.get("branches") or []:
                yield from walk(br.get("body"))
            yield from walk(b.get("body"))
    yield from walk(P.wf["kinds"]["initiative"]["graph"])


def sign(item, gid, key, actor, here) -> str:
    P = E.Programme()
    i = P.ident(actor)
    if gid == "spec" and not key:
        key = here
    e = find(P, item, "gate", gid, key)
    label = f"{gid}{' ' + key if key else ''}"
    if not e:
        raise E.Refusal(f"gate {label} is not reachable yet for {item}: {why_not(P, item, gid, key)}")
    if e["state"] == "done":
        raise E.Refusal(f"gate {label} is already signed")
    if e["state"] == "waiting":
        raise E.Refusal(f"gate {label} cannot be signed: {e['reason']}")
    if here != e["repo"]:
        raise E.Refusal(f"gate {label} lives in {e['repo']}, not {here or 'this folder'} — open {e['repo']} and sign there")
    if i["type"] not in (P.ct["autonomy"]["sign"].get(gid) or []):
        raise E.Refusal(f"autonomy: a {i['type']} may not sign {gid} (allowed: {', '.join(P.ct['autonomy']['sign'][gid])})"
                        f" — waiting for a human signer: {', '.join(e.get('who') or []) or 'none eligible'}")
    ctx = P.ctx_for(item, e["lane"], e.get("of"), key)
    if actor in P.authors(gid, ctx):
        raise E.Refusal(f"independence: {actor} authored what {label} signs — another signer: "
                        f"{', '.join(P.eligible(gid, ctx, P.needed(gid, ctx))) or 'none eligible'}")
    needed = P.needed(gid, ctx)
    state, info = P.gate_state(gid, ctx)
    prior = (info.get("receipt") or {}).get("signatures") or [] if state == "partial" else []
    remaining = [t for t in needed if t not in {s["team"] for s in prior}]
    mine = [t for t in remaining if t in i["teams"]]
    if not mine:
        raise E.Refusal(f"{label} needs {', '.join(remaining)}; {actor} is not in them — eligible: "
                        f"{', '.join(P.eligible(gid, ctx, remaining)) or 'none'}")
    rec = {"gate": gid, "item": item, "instance": key, "needed": needed,
           "signatures": prior + [{"team": t, "actor": actor, "actor_type": i["type"], "at": E.now()} for t in mine],
           "digests": P.pinned(gid, ctx), "at": E.now()}
    figma = P.figma_pins(gid, ctx)
    if figma:
        rec["figma"] = figma
    rp = P.receipt_path(gid, ctx)
    rp.parent.mkdir(parents=True, exist_ok=True)
    rp.write_text(json.dumps(rec, indent=1) + "\n")
    complete = set(needed) <= {s["team"] for s in rec["signatures"]}
    if complete:
        art = P.ct["gates"][gid]["signs"][0]
        P.release(P.art_repo(art, ctx), P.branch(ctx))
    P.commit(e["repo"], actor, f"sign {label} {item}")
    msg = (f"✓ {label} signed by {actor} ({', '.join(mine)})" + ("" if complete else
           f" — still needs {', '.join(t for t in needed if t not in {s['team'] for s in rec['signatures']})}"))
    return msg + "\n\n" + render(E.Programme().frontier(item), actor)


def answer(item, qid, option, actor) -> str:
    P = E.Programme()
    i = P.ident(actor)
    qs = P.questions(item)
    q = next((x for x in qs if x["q"] == qid), None)
    if not q:
        raise E.Refusal(f"no question {qid} for {item}")
    if q.get("answer"):
        raise E.Refusal(f"{qid} is already answered ({q['answer']}) by {q['answered_by']}")
    if i["type"] not in P.ct["autonomy"]["answer"]:
        raise E.Refusal(f"autonomy: a {i['type']} may not answer an owner question — {qid} waits for {q['owner_team']}")
    if q["owner_team"] not in i["teams"]:
        raise E.Refusal(f"{qid} is owned by {q['owner_team']}; {actor} is not in it")
    if option not in q["options"]:
        raise E.Refusal(f"{qid} options are {', '.join(q['options'])}")
    q.update(answer=option, answered_by=actor)
    P.save_questions(item, qs)
    P.commit(E.META, actor, f"answer {qid} {item}")
    return f"✓ {qid} answered {option} ({q['options'][option]}) by {actor}\n\n" + render(E.Programme().frontier(item), actor)


def enable_ux(on: bool) -> str:
    P = E.Programme()
    spec = P.ct["lanes"]["ux"]
    missing = [s for s in spec["skills"] if not P.skill_installed(s)]
    if on and missing:
        raise E.Refusal(f"the ux lane is provisioned but its skills are not installed in {E.META}: {', '.join(missing)} — "
                        f"re-run setup.sh with --with-ux-skills first")
    gp = P.repo(E.META) / "config/governance.yaml"
    gov = E.load_yaml(gp) or {}
    gov.setdefault("lanes", {}).setdefault("ux", {})["enabled"] = on
    import yaml
    gp.write_text(yaml.safe_dump(gov, sort_keys=False))
    P.commit(E.META, "setup", f"lanes.ux.enabled: {on}")
    return f"✓ lanes.ux.enabled = {on}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="poc")
    ap.add_argument("cmd")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--as", dest="actor", default=os.environ.get("POC_ACTOR", DEFAULT_ACTOR))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--from", dest="draft")
    ap.add_argument("--model")
    a = ap.parse_args(argv)
    try:
        root = E.find_root()
        here = cwd_repo(root)
        c, args = a.cmd, a.args
        if c == "next":
            fr = E.Programme().frontier(args[0])
            print(json.dumps(fr, indent=1) if a.json else render(fr, a.actor))
        elif c == "do":
            print(do(args[1], args[0], args[2] if len(args) > 2 else None, a.actor, here, a.draft, a.model))
        elif c == "sign":
            print(sign(args[1], args[0], args[2] if len(args) > 2 else None, a.actor, here))
        elif c == "answer":
            item = args[2] if len(args) > 2 else E.load_yaml(E.SCENARIO)["item"]
            print(answer(item, args[0], args[1], a.actor))
        elif c in ("claim", "release"):
            P = E.Programme()
            skill, item, key = args[0], args[1], (args[2] if len(args) > 2 else None)
            e = find(P, item, "step", skill, key or (here if skill == "write-spec" else None))
            if not e:
                raise E.Refusal(f"/{skill} {key or ''} is not on the frontier")
            (P.claim(e["repo"], e["branch"], a.actor) if c == "claim" else P.release(e["repo"], e["branch"]))
            print(f"✓ {c}ed {e['branch']} in {e['repo']}" + (f" for {a.actor}" if c == "claim" else ""))
        elif c in ("enable-ux", "disable-ux"):
            print(enable_ux(c == "enable-ux"))
        else:
            ap.error(f"unknown command {c}")
        return 0
    except E.Refusal as r:
        print(f"REFUSED  {r}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
