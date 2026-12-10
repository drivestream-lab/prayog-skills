"""Headless run of every PoC scenario through the real CLI (bin/poc, bin/poc-agent) in a fresh sandbox each.
usage: scenario_test.py [SANDBOX_DIR] [--only H1,M4] [--skip-figma]"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ITEM = "INIT-POC-001"
ARGS = sys.argv[1:]
ROOT = Path(next((a for a in ARGS if not a.startswith("--")), "/tmp/poc-graph-v2-test")).resolve()
ONLY = next((a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--only=")), None)
SKIP_FIGMA = "--skip-figma" in ARGS
results: list[tuple[str, bool, str]] = []


def setup(ux=False):
    subprocess.run([str(HERE / "setup.sh"), str(ROOT)] + (["--with-ux-skills"] if ux else []),
                   check=True, capture_output=True)


def poc(*args, repo="poc-meta", actor="nikd10x", tool="poc"):
    r = subprocess.run([str(ROOT / "bin" / tool), *args, "--as", actor], cwd=ROOT / repo, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)


def fr():
    return json.loads(poc("next", ITEM, "--json")[1])


def entry(**kw):
    for e in fr()["entries"]:
        if all(e.get(k) == v for k, v in kw.items()):
            return e
    return None


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    return cond


def ok(rc_out):
    rc, out = rc_out
    if rc:
        raise AssertionError(out)
    return out


def to_solution(signer="poc-architect", author="nikd10x"):
    ok(poc("sign", "prd", ITEM))
    ok(poc("do", "map-impact", ITEM, actor=author))
    ok(poc("answer", "Q1", "B"))
    ok(poc("do", "write-solution", ITEM, actor=author))
    ok(poc("sign", "solution", ITEM, actor=signer))


def contracts():
    ok(poc("do", "write-contract", ITEM, "CTR-01", repo="poc-api", actor="agent-1"))
    ok(poc("sign", "contract", ITEM, "CTR-01", repo="poc-api", actor="poc-architect"))
    ok(poc("sign", "contract", ITEM, "CTR-01", repo="poc-api"))
    ok(poc("do", "write-contract", ITEM, "CTR-05", repo="poc-notify", actor="agent-1"))
    ok(poc("sign", "contract", ITEM, "CTR-05", repo="poc-notify", actor="poc-architect"))
    ok(poc("sign", "contract", ITEM, "CTR-05", repo="poc-notify"))


def spec(repo, signer):
    ok(poc("do", "write-spec", ITEM, repo=repo, actor="agent-1"))
    ok(poc("sign", "spec", ITEM, repo=repo, actor=signer))


# ------------------------------------------------------------------ scenarios
def H1():
    setup(); ok(poc("sign", "prd", ITEM))
    ux = entry(lane="ux", state="skipped")
    check("H1 ux skipped with a record", ux and (ROOT / ux["record"]).exists(), str(ux))
    check("H1 solution runnable", entry(step="map-impact", state="runnable"))


def H2():
    setup(); to_solution()
    c1, c5 = entry(step="write-contract", instance="CTR-01"), entry(step="write-contract", instance="CTR-05")
    check("H2 contracts fan out to their providers", c1 and c1["repo"] == "poc-api" and c5 and c5["repo"] == "poc-notify")
    repos = {e["instance"] for e in fr()["entries"] if e.get("block") == "per-repo" and e.get("instance")}
    check("H2 specs only in impacted repos", repos == {"poc-api", "poc-notify", "poc-web"}, str(repos))
    web = entry(block="per-repo", instance="poc-web")
    check("H2 join each: web waits for both contracts", web and "CTR-01" in web["reason"] and "CTR-05" in web["reason"])


def H3():
    setup(); to_solution(); contracts(); spec("poc-api", "poc-architect"); spec("poc-notify", "poc-architect")
    pb = entry(step="plan-build")
    check("H3 incremental: plan runs on 2 of 3 specs", pb and pb["state"] == "runnable" and "poc-web" not in pb.get("reason", ""), str(pb))
    ok(poc("do", "plan-build", ITEM, actor="agent-1")); ok(poc("sign", "plan", ITEM))
    check("H3 flow not done while web's spec is open", not fr()["done"])
    spec("poc-web", "nikd10x")
    pb = entry(step="plan-build")
    check("H3 plan re-runs when the last spec lands", pb and "re-run" in pb.get("reason", ""), str(pb))
    ok(poc("do", "plan-build", ITEM, actor="agent-1")); ok(poc("sign", "plan", ITEM))
    check("H3 flow complete", fr()["done"])


def H4():
    setup(); to_solution(); contracts()
    with open(ROOT / "poc-meta/docs/prd" / f"{ITEM}.md", "a") as f:
        f.write("- REQ-22: mute a flat\n")
    check("H4 prd stale after an edit", entry(gate="prd", state="stale"))
    ok(poc("sign", "prd", ITEM))
    check("H4 solution stale after the prd re-sign", entry(gate="solution", state="stale"))
    rc, out = poc("do", "write-spec", ITEM, repo="poc-api", actor="agent-1")
    check("H4 spec refuses while the solution is stale", rc == 1 and "stale" in out, out.strip())


def H5():
    setup(); to_solution()
    rc, out = poc("do", "write-contract", ITEM, "CTR-01", repo="poc-meta")
    check("H5 wrong folder refused, naming the repo", rc == 1 and "runs in poc-api" in out, out.strip())


def H6():
    setup(); ok(poc("sign", "prd", ITEM))
    head = subprocess.run(["git", "-C", str(ROOT / "poc-notify"), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    draft = ROOT / "draft.yaml"
    draft.write_text(json.dumps({"repos": [{"repo": "poc-notify", "verdict": "in", "why": "made up",
                                            "evidence": [{"source": "workspace", "at": f"poc-notify@{head}",
                                                          "path": "src/consumers.py", "line": 5,
                                                          "quote": "@subscribe(\"item.renamed\")"}]}]}))
    rc, out = poc("do", "map-impact", ITEM, "--from", str(draft))
    check("H6 made-up citation refused", rc == 1 and "unverified evidence" in out, out.strip()[:200])


def H7():
    if SKIP_FIGMA:
        return
    setup(ux=True); ok(poc("enable-ux")); ok(poc("sign", "prd", ITEM))
    check("H7 ux branch runs when enabled", entry(step="design-ux", state="runnable"))
    out = ok(poc("do", "design-ux", ITEM))
    body = (ROOT / f"poc-meta/docs/ux/{ITEM}.md").read_text()
    check("H7 figma evidence verified via REST", "ok — figma" in body, body[-200:])
    ok(poc("sign", "ux", ITEM, actor="poc-architect"))
    rec = json.loads((ROOT / f"poc-meta/docs/receipts/{ITEM}/ux.json").read_text())
    check("H7 ux receipt pins the figma node", rec.get("figma"), str(rec.get("figma")))


def A1():
    setup(); ok(poc("sign", "prd", ITEM))
    out = ok(poc(ITEM, "--until-stuck", tool="poc-agent", actor="agent-1"))
    check("A1 agent ran map-impact", "ran   /map-impact" in out)
    check("A2 agent stops at the owner question", "an agent never answers it" in out)
    rc, out2 = poc("answer", "Q1", "B", actor="agent-1")
    check("A2 agent answering is refused", rc == 1 and "may not answer" in out2)
    ok(poc("answer", "Q1", "B"))
    out = ok(poc(ITEM, "--until-stuck", tool="poc-agent", actor="agent-1"))
    check("A1 agent waits for a human solution signer", "needs a human" in out, out[:400])


def A3():
    setup(); ok(poc("sign", "prd", ITEM))
    rc, out = poc("do", "plan-build", ITEM, actor="agent-1")
    check("A3 plan before specs refused", rc == 1 and "cannot run yet" in out, out.strip())
    check("A3 plan not listed as runnable", not entry(step="plan-build", state="runnable"))


def M1():
    setup(); ok(poc("sign", "prd", ITEM)); ok(poc("do", "map-impact", ITEM, actor="agent-1")); ok(poc("answer", "Q1", "B"))
    ok(poc("do", "write-solution", ITEM, actor="agent-1"))
    rc, out = poc("sign", "solution", ITEM, actor="agent-1")
    check("M1 agent signing the solution refused (autonomy)", rc == 1 and "autonomy" in out, out.strip())
    check("M1 human signs the agent's solution", poc("sign", "solution", ITEM)[0] == 0)


def M2():
    setup(); to_solution(); contracts()
    ok(poc("do", "write-spec", ITEM, repo="poc-api", actor="nikd10x"))
    out = ok(poc(ITEM, "--once", tool="poc-agent", actor="agent-1"))
    check("M2 agent continues the other specs from the files", "write-spec poc-notify" in out and "write-spec poc-web" in out
          and "write-spec poc-api" not in out.split("NEXT")[0], out[:600])


def M4():
    setup(); to_solution()
    ok(poc("claim", "write-contract", ITEM, "CTR-01", repo="poc-api"))
    out = ok(poc(ITEM, "--once", tool="poc-agent", actor="agent-1"))
    check("M4 agent skips a claimed step", "taken by nikd10x" in out and "ran   /write-contract CTR-05" in out, out[:500])
    rc, out = poc("do", "write-contract", ITEM, "CTR-01", repo="poc-api", actor="agent-1")
    check("M4 forcing a claimed step refused", rc == 1 and "taken by nikd10x" in out, out.strip())


def M5():
    setup(); to_solution()
    ok(poc("do", "write-contract", ITEM, "CTR-01", repo="poc-api", actor="agent-1"))
    ok(poc("sign", "contract", ITEM, "CTR-01", repo="poc-api", actor="poc-architect"))
    e = entry(gate="contract", instance="CTR-01")
    check("M5 partial: still needs web-design (nikd10x)", e and e["state"] == "partial" and e["missing"] == ["web-design"]
          and e["who"] == ["nikd10x"], str(e))


def P1():
    setup()
    rc, out = poc("enable-ux")
    check("P1 enabling ux without its skills refused", rc == 1 and "not installed" in out, out.strip())
    gov = ROOT / "poc-meta/config/governance.yaml"
    gov.write_text(gov.read_text().replace("enabled: false", "enabled: true"))
    rc, out = poc("next", ITEM)
    check("P1 contract refuses a programme with ux on and no skills", rc == 1 and "not installed" in out, out.strip())
    setup(ux=True); ok(poc("enable-ux")); ok(poc("sign", "prd", ITEM))
    check("P1 with skills: ux branch appears", entry(step="design-ux"))


def G1():
    r = subprocess.run([str(ROOT / ".venv/bin/python"), str(HERE / "golden_test.py")], capture_output=True, text=True)
    check("G1 rc.8 initiative + bug walks unchanged", r.returncode == 0, r.stdout.strip().splitlines()[-1])


ALL = [H1, H2, H3, H4, H5, H6, H7, A1, A3, M1, M2, M4, M5, P1, G1]

if __name__ == "__main__":
    for fn in ALL:
        if ONLY and fn.__name__ not in ONLY:
            continue
        try:
            fn()
        except AssertionError as e:
            results.append((f"{fn.__name__} (setup step failed)", False, str(e).strip()[:300]))
    w = max(len(n) for n, _, _ in results)
    for n, p, d in results:
        print(f"{'PASS' if p else 'FAIL'}  {n:<{w}}" + ("" if p else f"   {d}"))
    fails = sum(not p for _, p, _ in results)
    print(f"\n{len(results) - fails}/{len(results)} checks passed")
    sys.exit(1 if fails else 0)
