# the table of all runs, from the ledgers and a fresh check of every stored video.  python table.py  (from this folder)
import json, os, re, subprocess, glob
rd = lambda f: open(f, encoding="utf-8").read()
FIXROLES = ("fix:", "manager:route", "manager:sheet-fix", "fix-follow")
NEEDS = {"tankwater": ["tankK"], "bowlwater": ["bowlK"], "pipewater": ["pipeK"], "tapflow": ["tapOpen"], "flap": ["flapUp"], "handle": ["handleTurn"], "float": ["floatY", "tankK", "surfY"]}
def copied(R):
    """a role that draws a thing whose 'when' is already written elsewhere must call it, not write its own"""
    import sys; sys.path.insert(0, "../../../tools")
    info = json.loads(rd(f"{R}/run.json"))
    if info["set"] in ("sonnet", "haiku"): return []
    from runner import SETS
    S = SETS[info["set"]]; defs = rd(f"{R}/sheet.js") + "".join(rd(f) for f in glob.glob(f"{R}/roles/*.js") if "fixed" not in f); out = []
    for r in S["roles"]:
        f = f"{R}/roles/{r['name']}.js"
        if not r["draws"] or not os.path.exists(f): continue
        code = rd(f)
        for i in r["ids"]:
            names = [n for n in NEEDS.get(i, []) if re.search(r"S\.%s\s*=" % n, defs)]
            if names and f'"{i}"' in code.replace("'", '"') and not any(re.search(r"S\.(%s)\b" % n, code) for n in names) and r["name"] != "motion": out.append(f"{r['name']}:{i} does not use S.{names[0]}")
    return out
def chk(v):
    if not os.path.exists(v): return None
    subprocess.run(["node", "check.mjs", v, "--json", v[:-3] + ".recheck.json"], capture_output=True)
    return json.loads(rd(v[:-3] + ".recheck.json"))["n"]
if __name__ == "__main__":
    for f in sorted(glob.glob("*/run.json")):
        R = os.path.dirname(f); info = json.loads(rd(f)); rows = [json.loads(l) for l in open(f"{R}/ledger.jsonl", encoding="utf-8")]
        make = [x for x in rows if not x["role"].startswith(FIXROLES)]; d = sum(x["dollars"] for x in make); m = sum(x["dollars"] for x in make if x["role"].startswith("manager"))
        look = sum(x["dollars"] for x in make if x["role"] in ("manager:look",) or x["role"].startswith("look-fix"))
        first = chk(f"{R}/video first.js") if os.path.exists(f"{R}/video first.js") else chk(f"{R}/video.js")
        final = chk(f"{R}/video.js"); c = copied(R)
        print(f"{R:4} {info['set']:9} mgr={info.get('manager')} roles={info['roles']} calls={len(make)} ${d:.4f} mgr_share={m/d:.0%} look+fix=${look:.4f} min={info['minutes']:.1f} first={first} final={final} copied={len(c)} $/min={d*3:.3f} failed={sum(not x['ok'] for x in make)}")
        for x in c: print("      ", x)
        for name in ("fix note1.json", "fix.json", "fix2.json"):
            if os.path.exists(f"{R}/{name}"):
                j = json.loads(rd(f"{R}/{name}")); print(f"       {name}: roles={j['roles']} ${j['dollars']:.4f} mgr=${j['manager_dollars']:.4f} {j['seconds']}s calls={j['calls']} low {j['low_before']}->{j['low_after']} faults {j['faults_before']}->{j['faults_after']} followers={j.get('followers')}")
