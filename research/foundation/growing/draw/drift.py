"""the client changes his style. python .../drift.py first|make N|after"""
from curve import *
import works
S8 = list(range(1, 9))
def store(extra=()): s = Store(S8 + list(extra)); s.rules += habits(s); return s
def cheap(stage, inp_id, st, runs=3):
    """the cheap way before anybody says so; the approved drift work does not exist yet: the judge looks alone"""
    run = f"{H}/runs/drift"; inp = INPUTS[inp_id]; G = many([lambda: cheap_whole(run, inp, st) for _ in range(runs)]); T = [(f"{n}|{i}", i, c) for n, g in enumerate(G) if isinstance(g, tuple) and g[0] for i, c in g[1].items()]
    D = draw_many(run, T, "sonnet", st) if T else {}; F = {}; L = {}
    for n, g in enumerate(G):
        L[n] = {"stage": stage, "k": len(st.works), "held": inp_id, "run": n, "who": "mix", "part": "whole", "dollars": 0}
        if not isinstance(g, tuple) or not ok_rows(g[0]): L[n]["fail"] = str(g)[:200]; continue
        rows, new, log = g; cc = {i: x["code"] for i, x in st.lib.items()}; mine = {i: D[f"{n}|{i}"] for i in new}; cc.update({i: d["code"] for i, d in mine.items()}); F[n] = (inp, rows, cc)
        L[n] |= {"coverage": sum(r["piece"] in st.lib for r in rows) / len(rows), "pieces": [r["piece"] for r in rows], "new": list(new), "valid_first": {p: not x["first"] for p, x in log.items()}, "rules_broken": broken_rules(inp, rows, st), "dollars": sum(x["dollars"] for x in log.values()) + sum(d["dollars"] for d in mine.values()), "seconds": sum(x["seconds"] for x in log.values()) + max([d["seconds"] for d in mine.values()] or [0]), "rows": rows}
    P = films([(n, *v) for n, v in F.items()]); os.makedirs(run + "/sheets", exist_ok=True)
    def see(n): P[n][0].save(f"{run}/sheets/{stage} {inp_id} {n}.png"); return works.client(run, inp, P[n][0], TASTE_D)
    for n, j in zip(F, many([lambda n=n: see(n) for n in F])):
        if isinstance(j, tuple): L[n] |= {"approve": j[0], "notes": j[1]}
    for l in L.values(): line("drift.jsonl", l); print(stage, inp_id, {k: v for k, v in l.items() if k not in ("rows", "stage", "held")}, flush=True)
def sort_notes(inp_id):
    """which part do the notes on a cheap drift video fall on (what the program would see): one Haiku call a note"""
    out = []
    for l in open(H + "/drift.jsonl", encoding="utf-8"):
        d = json.loads(l)
        if d["held"] == inp_id and d["stage"] == "before":
            for x in d.get("notes") or []: r, c = works.take(H + "/runs/drift", INPUTS[inp_id], d["rows"], x, store().rules); out.append({"run": d["run"], "text": x["text"], "part": r["part"], "rule": r["rule"], "already": r.get("already")})
    save(f"{H}/drift notes {inp_id}.json", out); print("notes fall on", {p: sum(o["part"] == p for o in out) for p in PARTS}); return out
if __name__ == "__main__":
    a = sys.argv[1]
    if a == "before": [cheap("before", i, store()) for i in ("d1", "d2", "d3")]; [sort_notes(i) for i in ("d1", "d2", "d3")]
    if a == "make": n = sys.argv[2]; prev = [f"d{i}" for i in range(1, int(n[1]))]; works.one(n, S8 + prev, TASTE_D)
    if a == "after": m = sys.argv[2]; nx = f"d{int(m[1]) + 1}"; cheap("after " + m, nx, store([f"d{i}" for i in range(1, int(m[1]) + 1)]))
