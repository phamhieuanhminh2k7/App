"""what must a card hold: 1 = name and one line, 2 = + the states, 3 = + the props with an example.  python .../cardtest.py K held,held,..."""
from parts import *
import parts
def names(i, c, f): return card(i, c, f) + ("" if f == 3 else "\n   props: " + ", ".join(c["props"]))
def go(k, held, runs=4):
    st = upto(k); run = f"{H}/runs/cards"; J, K = [], []; real = parts.card
    for h in held:
        w, R, C, cd = approved(h, st); inp = w["input"]; inlib = [r for r in R if r["piece"] in st.lib]
        for f in (1, 2, 3):
            for n in range(runs):
                K.append(("choosing", h, f, n)); J.append(lambda f=f, inp=inp, R=R: choose(run, inp, st, R, cardform=f, tag=f" card{f}"))
                K.append(("inputs", h, f, n)); J.append(lambda f=f, inp=inp, R=R, C=C: inputs(run, inp, st, R, C, cardform=f if f == 3 else f + .1))
    parts.card = lambda i, c, f=3: names(i, c, int(f)) if f != int(f) else real(i, c, int(f))
    for (p, h, f, n), g in zip(K, many(J)):
        w, R, C, cd = approved(h, st); inp = w["input"]; lib = set(st.lib); L = {"k": k, "held": h, "form": f, "run": n, "part": p, "dollars": g.get("dollars"), "valid_first": not g.get("first", [1]), "first_faults": g.get("first", [])[:3]}
        if p == "choosing" and isinstance(g.get("value"), dict) and g["value"].get("rows"):
            by = {str(r.get("id")): r.get("piece") for r in g["value"]["rows"]}; right = {r["id"]: r["piece"] if r["piece"] in lib else "new" for r in R}
            L |= {"agree": sum(by.get(i) == p_ for i, p_ in right.items()) / len(right), "false_new": sum(by.get(i) == "new" and p_ != "new" for i, p_ in right.items()), "false_library": sum(by.get(i) != "new" and p_ == "new" for i, p_ in right.items()), "other_piece": sum(by.get(i) != p_ and "new" not in (by.get(i), p_) for i, p_ in right.items()), "n_new": sum(v == "new" for v in right.values()), "n_lib": sum(v != "new" for v in right.values())}
        if p == "inputs" and g.get("rows") and all(r.get("props") for r in g["rows"]): L["agree"] = agree("inputs", inp, g["rows"], R, lib)
        line("cards.jsonl", L)
if __name__ == "__main__":
    go(int(sys.argv[1]), sys.argv[2].split(","))
    A = [json.loads(l) for l in open(H + "/cards.jsonl", encoding="utf-8")]
    for p in ("choosing", "inputs"):
        for f in (1, 2, 3):
            X = [a for a in A if a["part"] == p and a["form"] == f and a["k"] == int(sys.argv[1])]; V = [a["agree"] for a in X if a.get("agree") is not None]
            print(p, f, "n", len(X), "agree", round(sum(V) / max(1, len(V)), 2), "first valid", sum(a["valid_first"] for a in X), {q: sum(a.get(q, 0) for a in X) for q in ("false_new", "n_lib", "false_library", "n_new", "other_piece")} if p == "choosing" else "", "$", round(sum(a["dollars"] or 0 for a in X) / len(X), 5))
