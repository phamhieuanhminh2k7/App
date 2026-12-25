# WHERE IS THE LINE BETWEEN "FEELS LIKE THE SAME SERIES" AND NOT? Free. A: each approved work beside the three before it, in the roads with a store. B: the first version of an agent that knows
# nothing of him, for the same topics, beside the same three. The line has to lie between.   python "research/inside the app/cheaper/feel cut.py"
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8"); import flow_grow as G
def works(road, first=False):
    out = []
    for f in sorted(glob.glob(os.path.join(APP, "cache", "cheaper", road, "projects", "*", "flow.json")), key=os.path.getctime):
        r = json.load(open(f, encoding="utf-8"))["run"]; W = {}
        for g in ("script", "plan", "subs"):
            v = 1 if first else r["resources"][g]["v"]; p = os.path.join(os.path.dirname(f), "flow", g, f"v{v}.json")
            if os.path.isfile(p): W[g] = json.load(open(p, encoding="utf-8"))["text"]
        out.append(W)
    return out
A, O, W2, OF = works("learn"), works("off", True), works("words"), works("off"); cut = (0.7, 0.75, 0.8, 0.85, 0.9)
for g in ("script", "plan", "subs"):
    F = lambda L: [G.feel(x[g]) for x in L if g in x]; a, w, o, of = F(A), F(W2), F(O), F(OF)
    same = [G.steady(a[i], a[:i]) for i in range(3, len(a))] + [G.steady(w[i], w[:i]) for i in range(3, len(w))]; strange = [G.steady(o[i], a[:i]) for i in range(3, min(len(o), len(a)))]; alone = [G.steady(of[i], of[:i]) for i in range(3, len(of))]
    q = lambda L: f"{min(L):.2f} to {max(L):.2f}, middle {sorted(L)[len(L) // 2]:.2f}"; print(g, "| same series", q(same), "| a stranger's work", q(strange), "| approved without a store", q(alone)); print("    line:", {c: (f"keeps {sum(x >= c for x in same)}/{len(same)}", f"lets in {sum(x >= c for x in strange)}/{len(strange)}") for c in cut})
