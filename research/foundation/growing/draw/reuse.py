"""three ways to make a library pay: as it grew / told to reuse / tidied into general pieces. The cheap way whole; what is missing is drawn by Sonnet.  python .../reuse.py K held,held"""
from curve import *
from families import Tidy
def go(k, held, runs=3, ways=("as it grew", "told to reuse", "tidied", "tidied + habits"), out="reuse.jsonl"):
    run = f"{H}/runs/reuse{k}"; ST = {}
    for w in ways:
        s = Tidy(k) if "tidied" in w else upto(k)
        if "habits" in w: s.rules += habits(upto(k))
        if w == "told to reuse" : s.push = " At least two thirds of the rows must use library pieces: the same piece may say another thing through its props."; s.least = .6
        ST[w] = s
    K = [(w, h, n) for h in held for w in ways for n in range(runs)]; t0 = time.time(); G = dict(zip(K, many([lambda x=x: cheap_whole(run, INPUTS[x[1]], ST[x[0]]) for x in K]))); print("texts", round(time.time() - t0), flush=True); DD = {}
    for w in ways:
        T = [(f"{h}|{n}|{i}", i, c) for (w2, h, n), g in G.items() if w2 == w and isinstance(g, tuple) and g[0] for i, c in g[1].items()]
        if T: DD.update({(w, key): d for key, d in draw_many(run, T, "sonnet", ST[w]).items()})
        print(w, "drawn", len(T), round(time.time() - t0), flush=True)
    F, L = {}, {}
    for (w, h, n), g in G.items():
        key = f"{w}|{h}|{n}"; st = ST[w]; L[key] = {"k": k, "way": w, "held": h, "run": n, "library": len(st.lib)}
        if not isinstance(g, tuple) or not ok_rows(g[0]): L[key]["fail"] = str(g)[:300]; continue
        rows, new, log = g; cc = {i: x["code"] for i, x in st.lib.items()}; D = {i: DD.get((w, f"{h}|{n}|{i}")) for i in new}; cc.update({i: d["code"] for i, d in D.items() if d})
        text = sum(x["dollars"] for x in log.values()); L[key] |= {"coverage": sum(r["piece"] in st.lib for r in rows) / len(rows), "new": list(new), "pieces": [r["piece"] for r in rows], "text_dollars": text, "dollars": text + sum(d["dollars"] for d in D.values() if d), "seconds": sum(x["seconds"] for x in log.values()) + max([d["seconds"] for d in D.values() if d] or [0]), "valid_first": {p: not x["first"] for p, x in log.items()}, "rules_broken": broken_rules(INPUTS[h], rows, st), "habits_broken": sum(bool(run_check(q["check"], flat(INPUTS[h], rows))) for q in habits(upto(k))), "drawing_ok": sum(not d["faults"] for d in D.values() if d), "rows": rows}; F[key] = (INPUTS[h], rows, cc)
    P = films([(key, *v) for key, v in F.items()]); os.makedirs(run + "/sheets", exist_ok=True); A = {}
    for h in held:
        w = work(h)
        if w: _, R, _, cd = approved(h, ST[ways[0]]); A[h] = films([("a", w["input"], R, cd)])["a"][0]
    for key, (im, e) in P.items():
        if im: im.save(f"{run}/sheets/{key.replace('|', ' ')}.png")
    KS = [key for key in F if P[key][0] and key.split("|")[1] in A]
    for key, j in zip(KS, many([lambda key=key: pair(run, "judge reuse", P[key][0], A[key.split("|")[1]], INPUTS[key.split("|")[1]], seed=key) for key in KS])): L[key].update({"verdict": j.get("verdict"), "approve": j.get("approve"), "other_approve": j.get("other_approve"), "why": j.get("why"), "broken": j.get("broken")})
    for key, l in L.items(): line(out, l)
    for w in ways:
        X = [l for key, l in L.items() if l["way"] == w and "coverage" in l]; J = [l for l in X if l.get("verdict")]; m = lambda f: sum(l[f] for l in X) / max(1, len(X))
        print(f"{w:16} library {len(ST[w].lib)} runs {len(X)}/{sum(l['way'] == w for l in L.values())}  coverage {m('coverage'):.2f}  ${m('dollars'):.3f}  {m('seconds'):.0f} s  habits broken {m('habits_broken'):.1f}  not worse {sum(l['verdict'] != 'worse' for l in J)}/{len(J)}  approve {sum(bool(l['approve']) for l in J)}/{len(J)}", flush=True)
if __name__ == "__main__": go(int(sys.argv[1]), sys.argv[2].split(","))
