# The numbers of the roads, from their files. python "research/inside the app/cheaper/tables.py"
import os, json, glob, sys
sys.stdout.reconfigure(encoding="utf-8"); HERE = os.path.dirname(os.path.abspath(__file__)); m = lambda L: round(sum(L) / len(L), 2) if L else None
for f in sorted(glob.glob(os.path.join(HERE, "runs", "*.json"))):
    d = json.load(open(f, encoding="utf-8")); print(f"\n{d['name']} ({d['kind']}, {d['settings']})\nvideo | credits of the work | first version | the user (Opus) | notes | taste, first | taste, end | minutes | learning | who")
    for v in d["videos"]:
        g = v.get("grow") or {}; w = lambda c: sum(x for k, x in c.items() if k != "user.0")
        print(v["title"], "|", w(v["credits"]), "|", w(v["credits to the first version"]), "|", v["credits"]["user.0"], "|", v["notes written"], "|", m(v["score of the first"].values()), "|", m(v["score at the end"].values()), "|", v["minutes"], "|", round(sum(x.get("learning") or 0 for x in g.values())), "|", {k.split(".")[0]: (x.get("who") if x.get("title") else "-", "" if x.get("held") is None else "held" if x["held"] else "not", x.get("near"), x.get("yardstick"), x.get("accepted"), x.get("consistent")) for k, x in g.items()})
