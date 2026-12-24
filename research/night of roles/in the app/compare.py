# two plans of the same script, unit by unit: python compare.py runs/a runs/c  (who was called where, and what each wrote)
import json, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
def load(d):
    t = open(os.path.join(d, "plan.txt"), encoding="utf-8").read() if os.path.isfile(os.path.join(d, "plan.txt")) else open(os.path.join(d, "plan.json"), encoding="utf-8").read()
    i = t.find("{"); return json.JSONDecoder().raw_decode(t[i:])[0]
A, B = load(sys.argv[1]), load(sys.argv[2])
def by_unit(P): return {u: p for p in P["phrases"] for u in p["units"]}
a, b = by_unit(A), by_unit(B)
units = {}
u = os.path.join(sys.argv[1], "units.txt")
if os.path.isfile(u): units = {int(l.split(".")[0]): l.split(". ", 1)[1] for l in open(u, encoding="utf-8").read().splitlines() if l[:1].isdigit()}
print("hero:", A.get("hero"), "|", B.get("hero"))
print("moments:", len(A["phrases"]), len(B["phrases"]))
cut = lambda P: {tuple(p["units"]) for p in P["phrases"]}
print("same cuts:", len(cut(A) & cut(B)), "only first:", sorted(cut(A) - cut(B)), "only second:", sorted(cut(B) - cut(A)))
for ag in ("reader", "layout", "colour", "motion", "shapes", "picture"):
    x = [tuple(p["units"]) for p in A["phrases"] if ag in (p.get("call") or {})]; y = [tuple(p["units"]) for p in B["phrases"] if ag in (p.get("call") or {})]
    print(f"{ag}: {len(x)} / {len(y)} moments")
for n in sorted(set(a) | set(b)):
    print(f"\n## unit {n} {units.get(n, '')}")
    for tag, P in (("1", a), ("2", b)):
        p = P.get(n)
        if p: print(f" {tag} {p['units']} h={json.dumps(p.get('handover'), separators=(',', ':'))}"); [print(f"    {k}: {' / '.join(v if isinstance(v, list) else [v])}") for k, v in (p.get("call") or {}).items()]
