# HOW MANY GOOD SHADOWS IN A ROW, AND BY WHICH RULE? Drawn 20,000 times from the measured works (runs/judges learn.jsonl: what the judge who knows only the store wrote on each, and
# whether the stand-in user accepted it). Free.   python "research/inside the app/cheaper/switch rule.py"
import os, json, random, itertools, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.stdout.reconfigure(encoding="utf-8"); random.seed(5)
R = [r for r in map(json.loads, open(os.path.join(HERE, "runs", "judges learn.jsonl"), encoding="utf-8")) if r["judge"] == "sonnet, notes" and r["says"] is not None]; U = {}
for r in R: U[r["step"], r["variant"], r["video"], r["run"]] = (-int(r["says"]), r["user"])
C, S = "F one, table", "F sonnet"
print("step | works | accepted: cheap, Sonnet | no note from the judge: cheap, Sonnet | notes a work: cheap, Sonnet")
P = {}
for k in ("writer.0", "planner.0", "subtitler.0"):
    a = {v: [x for (s, w, vid, _), x in U.items() if s == k and w == C and vid == v] for v in {key[2] for key in U}}; b = {v: [x for (s, w, vid, _), x in U.items() if s == k and w == S and vid == v] for v in a}; P[k] = [(x, y) for v in a for x in a[v] for y in b[v]]
    X, Y = [x for L in a.values() for x in L], [x for L in b.values() for x in L]; f = lambda L, g: f"{sum(map(g, L))}/{len(L)}"; print(k, "|", len(X), len(Y), "|", f(X, lambda x: x[1]), f(Y, lambda x: x[1]), "|", f(X, lambda x: x[0] == 0), f(Y, lambda x: x[0] == 0), "|", round(sum(x[0] for x in X) / len(X), 2), round(sum(x[0] for x in Y) / len(Y), 2))
V = {(x["step"], x["variant"], x["video"], x["run"]): x["near"] for x in map(json.loads, open(os.path.join(HERE, "runs", "variants learn.jsonl"), encoding="utf-8"))}
Q = {k: [(U[k, C, v, i][0], U[k, S, v, j][0], 1 - V[k, C, v, i], 1 - V[k, S, v, j]) for (s, w, v, i) in U if s == k and w == C for j in (1, 2) if (k, S, v, j) in U] for k in P}
print("\nhow far from the approved work, cheap against a second Sonnet:", {k: (round(sum(x[2] for x in L) / len(L), 3), round(sum(x[3] for x in L) / len(L), 3), round(sum(x[2] for x in L) / sum(x[3] for x in L), 2)) for k, L in Q.items()})
print("\nnotes | at most so many times as far | N in a row | chance to have gone over after 3 / 6 / 10 shadows: script, plan, subtitles")
for notes, far, N in itertools.product(("not more than Sonnet", "not looked at"), (1.5, 2, 2.5, 3, 99), (1, 2, 3)):
    out = []
    for k in Q:
        T = []
        for _ in range(6000):
            L = []; t = 99
            for i in range(1, 11):
                L.append(random.choice(Q[k])); M = L[-N:]
                if len(M) == N and (notes == "not looked at" or all(x[0] <= x[1] for x in M)) and sum(x[2] for x in M) <= far * sum(x[3] for x in M): t = i; break
            T.append(t)
        out.append(" / ".join(f"{sum(t <= m for t in T) / len(T):.2f}" for m in (3, 6, 10)))
    print(notes, "|", far, "|", N, "|", " | ".join(out))

print("\nAS THE ENGINE DOES IT: the second Sonnet beside the first three shadows only, its distance taken as the middle of those; notes against its own, later none allowed")
print("at most so many times as far | N in a row | gone over after 3 / 6 / 10 shadows: script, plan, subtitles")
for far, N in itertools.product((1.25, 1.5, 1.75, 2, 2.5, 3), (1, 2, 3)):
    out = []
    for k in Q:
        T = []
        for _ in range(6000):
            L, Y = [], []; t = 99
            for i in range(1, 11):
                x = random.choice(Q[k])
                if i <= 3: Y.append(x[3])
                L.append((x[0] <= (x[1] if i <= 3 else 0), x[2])); M = L[-N:]
                if len(M) == N and all(a for a, _ in M) and sum(b for _, b in M) / N <= far * sum(Y) / len(Y): t = i; break
            T.append(t)
        out.append(" / ".join(f"{sum(t <= m for t in T) / len(T):.2f}" for m in (3, 6, 10)))
    print(far, "|", N, "|", " | ".join(out))
