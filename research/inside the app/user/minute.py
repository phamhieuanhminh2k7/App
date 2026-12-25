# tokens and dollars of each video, from the app's own diary; a talk's numbers grow from call to call, so only what is new in each call is added
#   python "research/inside the app/user/minute.py"
import collections, glob, json, os, sys
sys.stdout.reconfigure(encoding="utf-8"); U = "cache/inside the app/user/"; V = collections.OrderedDict()
for f in sorted(glob.glob(U + "logs/*.jsonl")):
    for l in open(f, encoding="utf-8"):
        d = json.loads(l)
        if not d.get("step") or "~" in d["step"]: continue
        v = V.setdefault(d["video"], {"dollars": 0, "tokens": 0, "in": 0, "out": 0, "calls": 0, "by": collections.Counter(), "last": {}}); u = d["tokens"]; now = (u["new"] + u["read"], u["out"]); was = v["last"].get(d["step"], (0, 0)); again = now[0] >= was[0] and now[1] >= was[1] and d.get("mode") and u["read"] > 5000 or False
        a, b = (now[0] - was[0], now[1] - was[1]) if again and now[0] > was[0] * 1.2 else now; v["last"][d["step"]] = now; v["in"] += a; v["out"] += b; v["tokens"] += a + b; v["dollars"] += d["worth"]; v["calls"] += 1; v["by"][d["step"].split(".")[0]] += d["worth"] * 1000
print("| Video | Length | Calls | Tokens | Dollars | Tokens a minute | Dollars a minute | Animator | All others |\n|---|---|---|---|---|---|---|---|---|")
for n, (k, v) in enumerate(V.items(), 1):
    p = U + "projects/" + k.split("/")[1]; m = p + "/flow/mc/measures.json"; s = json.load(open(m, encoding="utf-8"))["length_s"] if os.path.isfile(m) else 34; w = sum(x["credits"] for x in json.load(open(p + "/flow.json", encoding="utf-8"))["run"]["steps"].values()) / 1000
    print(f"| {n}. {k.split('/')[1][:34]} | {s} s | {v['calls']} | {v['tokens'] / 1e6:.2f} million ({v['in'] / 1e6:.2f} read, {v['out'] / 1e6:.2f} written) | {w:.2f} | {v['tokens'] / 1e6 / s * 60:.2f} million | {w / s * 60:.2f} | {v['by']['animator']:.0f} | {sum(v['by'].values()) - v['by']['animator']:.0f} |")
