"""A sentence of the user -> the workflow changed, and the proof of what moved.   python change.py <built.json> <out.json> "sentence" [model]"""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import agents as AG, build as B, parts as P
def flat(f, given):
    """every single thing of a workflow with its place, so that two can be compared to the letter"""
    out = {}
    for r in f["resources"]: [out.__setitem__(f"thing {r['id']}: {k}", json.dumps(v, ensure_ascii=False)) for k, v in r.items()]
    for a in f["agents"]:
        for k, v in a.items():
            if k == "rules": [out.__setitem__(f"agent {a['id']}: rule {q.get('note')}", q["text"]) for q in v]
            else: out[f"agent {a['id']}: {k}"] = json.dumps(v, ensure_ascii=False)
    for r, t in given.items():
        try: d = json.loads(t)
        except ValueError: out[f"given {r}"] = t; continue
        def go(p, v):
            if isinstance(v, dict): [go(f"{p} > {k}", q) for k, q in v.items()]
            else: out[p] = json.dumps(v, ensure_ascii=False)
        go(f"given {r}", d)
    return out
def moved(a, b): return [{"what": k, "was": a.get(k), "now": b.get(k)} for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); x = json.load(open(sys.argv[1], encoding="utf-8")); s = sys.argv[3]; m = (sys.argv[4:] or ["sonnet"])[0]; W = {w["id"]: w for w in B.catalogue()["workflows"]}; y = copy.deepcopy(x); log = []; on = [l["what"] for l in x["log"] if l["do"] == "part" and l["ok"]]
    parts = "\n".join(f"[{p['id']}] {p['name']}: {p['look']} Fits: {p['fits']}" for p in B.catalogue()["parts"] if p["id"] in P.JOIN and p["id"] not in on)
    d, c, t, _ = AG.ask("changer", m, AG.CHANGER, "THE SENTENCE OF THE USER\n\"" + s + "\"\n\nWHAT CODE READS (\"give\")\n" + "\n\n".join(P.READS[q] for q in [x["base"], *on] if q in P.READS) + "\n\nPARTS THAT COULD BE ADDED\n" + parts + "\n\nTHE WORKFLOW\n" + B.told(x["flow"], x["given"]))
    B.change(y["flow"], x["base"], d, y["given"], log, W[x["base"]].get("sockets")); M = moved(flat(x["flow"], x["given"]), flat(y["flow"], y["given"])); h = B.holes(y["flow"]); ok = B.accepted(x["name"] + " changed", y["flow"]); y.update({"sentence": s, "told": d.get("told"), "meant": d.get("meant"), "change log": log, "moved": M, "holes": h, "the app says": ok or "taken"}); json.dump(y, open(sys.argv[2], "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
    print(f"\"{s}\"  [{m}, {c} credits, {t} s]  the app says: {ok or 'taken'}; holes {h}"); [print("  told:", q["wish"], "->", q["done"]) for q in d.get("told") or []]; print("  meant:", d.get("meant")); [print("  refused:", l) for l in log if not l["ok"]]; n = len(flat(x["flow"], x["given"])); print(f"  MOVED: {len(M)} of {n} things"); [print("   *", q["what"], "\n       was:", str(q["was"])[:260], "\n       now:", str(q["now"])[:360]) for q in M]
