import os, sys, json, subprocess
HERE = "research/workers by role/data story"
def chk(d):
    p = subprocess.run([sys.executable, f"{HERE}/check.py", d], capture_output=True, text=True, encoding="utf-8"); return json.loads(p.stdout)
for n in sorted(os.listdir(HERE)):
    b = f"{HERE}/{n}"
    if not os.path.exists(f"{b}/log.json"): continue
    first = f"{b}/first" if os.path.exists(f"{b}/first") else f"{b}/joined"
    final = f"{b}/repaired" if os.path.exists(f"{b}/repaired") else f"{b}/joined"
    r = {"first": chk(first), "final": chk(final)}
    if os.path.exists(f"{b}/fixed"):
        sys.path.insert(0, HERE); sys.path.insert(0, "tools"); from run import fix_faults
        r["fixed"] = chk(f"{b}/fixed") + fix_faults(f"{b}/fixed")
    json.dump(r, open(f"{b}/faults recounted.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(n, {k: len(v) for k, v in r.items()})
