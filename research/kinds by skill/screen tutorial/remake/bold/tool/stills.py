"""single pictures of the film without making it:  python stills.py <order.json> <out.png> <columns> <width> <second> [...]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tutorial as T
f, out, cols, wide, *S = sys.argv[1:]; O = T.load(f); X, V = T.timed(f, O); d = os.path.join(T.home(f), "film"); P = T.Plan(O, X, V, d); D = T.Draw(P)
print("length", P.n / 30, "steps", [(e["n"], round((P.pre + e["from"]) / 30, 1), round((P.pre + e.get("act", 0)) / 30, 1)) for e in P.log])
T.sheet([D.frame(int(float(s) * 30)) for s in S], os.path.join(T.home(f), out), int(cols), int(wide))
