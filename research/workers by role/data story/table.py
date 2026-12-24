import os, json
def led(f):
    p = f + "/ledger.jsonl"
    return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []
def s(rows):
    if not rows: return (0, 0.0, 0.0, 0.0)
    return (len(rows), sum(r["dollars"] for r in rows), max(r["start"] + r["seconds"] for r in rows) - min(r["start"] for r in rows), sum(r["dollars"] for r in rows if r["role"].startswith("manager")))
for n in sorted(os.listdir(".")):
    if not os.path.exists(n + "/log.json"): continue
    lg = json.load(open(n + "/log.json", encoding="utf-8")); F = json.load(open(n + "/faults recounted.json", encoding="utf-8"))
    m, fb, x = s(led(n + "/make")), s(led(n + "/feedback")), s(led(n + "/fix"))
    dur = json.load(open((n + ("/repaired" if os.path.exists(n + "/repaired") else "/joined")) + "/lines.json", encoding="utf-8"))["lines"][-1]["e"] + 2.2
    words = lambda k: len(F[k]) if k in F else "-"
    print(f"{n} {lg['set']} mgr={lg['manager_model']}/{lg['look']} calls={m[0]} make=${m[1]:.4f} clock={m[2]:.0f}s share={m[3]/m[1]*100:.0f}% fb={fb[0]}/${fb[1]:.4f} faults={words('first')}/{words('final')} fixcalls={x[0]} fix=${x[1]:.4f} fixs={x[2]:.0f} fixfaults={words('fixed')} dur={dur:.1f}")
