"""one point of the curve.  python .../curve.py K [held,held,held]"""
from parts import *
import works
PARTS = ["choosing", "inputs", "timing", "placing", "drawing"]
def spans(R, inp):
    """the sentences a row covers by most of its words"""
    out = []
    for r in R:
        S = [n for n, s in enumerate(sentences(inp), 1) if sum(r["from_word"] <= q["i"] <= r["to_word"] for q in s) * 2 >= len(s)]; out.append({**r, "sentences": S or [sent_of(inp, r["from_word"])]})
    return out
def broken_rules(inp, rows, st):
    F = flat(inp, rows); return sum(bool(run_check(r["check"], F)) for r in st.rules if r.get("check"))
def cheap_whole(run, inp, st):
    """all text parts by Haiku -> rows, new cards, what each part cost and whether it was valid"""
    log = {}; a = choose(run, inp, st, tag=" whole"); log["choosing"] = a
    if not isinstance(a["value"], dict) or a["faults"] and not isinstance(a["value"].get("rows"), list): return None, {}, log
    lib = {i: x["card"] for i, x in st.lib.items()}; new = newdict(a["value"].get("new")); cardsof = {**lib, **new}
    rows = [r for r in clean(a["value"]["rows"]) if r.get("piece") in cardsof]
    if new_faults({i: new[i] for i in {r["piece"] for r in rows} if i in new}, lib): return None, {}, log
    for n, r in enumerate(rows): r["id"] = "abcdefghijkl"[n]
    for name, f in (("inputs", inputs), ("timing", timing2), ("placing", placing)):
        b = f(run, inp, st, rows, cardsof); log[name] = b
        if not b["rows"]: return None, {}, log
        rows = b["rows"]
    return (rows if ok_rows(rows) and not row_faults(inp, rows, cardsof, ["inputs", "timing"])[:0] else None), {i: c for i, c in new.items() if any(r["piece"] == i for r in rows)}, log
def point(k, held=None, out="curve.jsonl", taste=TASTE, runs=4, who="haiku", stage=None, st=None):
    t0 = time.time(); run = f"{H}/runs/curve{k if stage is None else stage}"; st = st or upto(k); held = [h for h in (held or dict.fromkeys([str(k + 1), str(k + 2), "10"])) if work(h)]; print(f"k={k} held {held}, library {len(st.lib)}, rules {len(st.rules)}", flush=True)
    AP = {h: approved(h, st) for h in held}; lib = set(st.lib); codes = {i: x["code"] for i, x in st.lib.items()}; jobs, keys = [], []
    def add(key, f): keys.append(key); jobs.append(f)
    text = {"choosing": lambda inp, R, C, m: choose(run, inp, st, R, m), "inputs": lambda inp, R, C, m: inputs(run, inp, st, R, C, m), "timing": lambda inp, R, C, m: timing(run, inp, st, R, C, m), "placing": lambda inp, R, C, m: placing(run, inp, st, R, C, m), "timing2": lambda inp, R, C, m: timing2(run, inp, st, spans(R, inp), C, m)}
    for h in held:
        w, R, C, cd = AP[h]; inp = w["input"]
        for n in range(runs):
            for p, f in text.items():
                if p != "timing" or n < 2: add(("alone", p, h, n, "haiku"), lambda f=f, inp=inp, R=R, C=C: f(inp, R, C, "haiku"))
            add(("whole", "", h, n, "haiku"), lambda inp=inp: cheap_whole(run, inp, st))
        for p, f in text.items():
            if p != "timing2": add(("alone", p, h, 0, "sonnet"), lambda f=f, inp=inp, R=R, C=C: f(inp, R, C, "sonnet"))
        add(("whole", "", h, 0, "sonnet"), lambda inp=inp: works.make(run, inp, st))
    o = sorted(range(len(jobs)), key=lambda n: keys[n][0] != "whole"); got = dict(zip([keys[n] for n in o], many([jobs[n] for n in o]))); print(f"  texts {time.time() - t0:.0f} s", flush=True)
    # ---- drawing
    tasks_h, tasks_s = [], []
    for h in held:
        w, R, C, cd = AP[h]
        for n in range(runs):
            for i in ({r["piece"] for r in R} - lib if n < 2 else ()): tasks_h.append((f"D|{h}|{n}|{i}", i, C[i]))
            g = got[("whole", "", h, n, "haiku")]
            if isinstance(g, tuple) and g[0]:
                for i, c in g[1].items():
                    if n < 2: tasks_h.append((f"W|{h}|{n}|{i}", i, c))
                    else: tasks_s.append((f"W|{h}|{n}|{i}", i, c))
    DH = draw_many(run, tasks_h, "haiku", st) if tasks_h else {}; DS = draw_many(run, tasks_s, "sonnet", st) if tasks_s else {}; print(f"  drawn {len(tasks_h)} by haiku, {len(tasks_s)} by sonnet, {time.time() - t0:.0f} s", flush=True)
    # ---- the results as rows + codes
    RES = []
    for (kind, p, h, n, m), g in got.items():
        w, R, C, cd = AP[h]; inp = w["input"]; L = {"k": k, "held": h, "run": n, "who": m, "part": p or "whole", "agree": None, "rules_broken": None, "valid_first": None, "coverage": None, "verdict": None, "approve": None, "broken": [], "dollars": 0, "seconds": 0}
        if stage is not None: L["stage"] = stage
        rows = None; c = dict(codes)
        if isinstance(g, dict) and "error" in g and "value" not in g and "rows" not in g: L["error"] = g["error"]; RES.append((L, None, None, h)); continue
        if kind == "alone":
            L |= {"valid_first": not g["first"], "left": g["faults"][:3], "dollars": g["dollars"], "seconds": g["seconds"]}; v = g["value"]; good = isinstance(v, dict) and isinstance(v.get("rows"), list)
            if p == "choosing":
                if good:
                    by = {str(r.get("id")): r for r in v["rows"]}; rows = [{**r, "piece": by[r["id"]].get("piece"), "shows": by[r["id"]].get("shows"), "what": by[r["id"]].get("what")} for r in R if r["id"] in by]; L["agree"] = agree(p, inp, rows, R, lib); L["rules_broken"] = sum(bool(run_check(q["check"], [{"id": r["id"], "piece": r["piece"]} for r in rows])) for q in st.rules if q["part"] == p and q.get("check")); L["chosen"] = {r["id"]: r["piece"] for r in rows}; L["right"] = {r["id"]: (r["piece"] if r["piece"] in lib else "new") for r in R}
            else:
                rows = g.get("rows")
                if ok_rows(rows): L["agree"] = agree("timing" if p == "timing2" else p, inp, rows, R, lib); L["rules_broken"] = broken_rules(inp, rows, st); c = cd
                else: rows = None
            RES.append((L, rows, c, h))
        else:
            if m == "sonnet": rows, new, D = g["rows"], g["new"], g["D"]; L |= {"valid_first": not g["first"], "left": g["faults"][:3], "dollars": g["dollars"], "seconds": g["seconds"], "drawing_first": {i: not d["first"] for i, d in D.items()}}; variants = [("sonnet", D)]
            else:
                rows, new, log = g; base = sum(x["dollars"] for x in log.values()); sec = sum(x["seconds"] for x in log.values()); L |= {"valid_first": all(not x["first"] for x in log.values()), "left": [f for x in log.values() for f in x["faults"]][:3], "dollars": base, "seconds": sec}
                variants = [("haiku", {i: DH.get(f"W|{h}|{n}|{i}") for i in new})] if n < 2 else [("mix", {i: DS.get(f"W|{h}|{n}|{i}") for i in new})]
            if not ok_rows(rows): RES.append((L, None, None, h)); continue
            for name, D in variants:
                X = copy.deepcopy(L); X["who"] = name; cc = dict(codes)
                for i, d in D.items():
                    if d: cc[i] = d["code"]
                    if d and m != "sonnet": X["dollars"] += d["dollars"]; X["seconds"] += d["seconds"]
                X["new"] = len(D); X["drawing_ok"] = sum(not (d or {"faults": 1})["faults"] for d in D.values()); X["agree"] = agree("whole", inp, rows, R, lib); X["coverage"] = sum(r["piece"] in lib for r in rows) / len(rows); X["rules_broken"] = broken_rules(inp, rows, st); X["pieces"] = [r["piece"] for r in rows]; X["rows"] = rows; X["cards"] = new; RES.append((X, rows, cc, h))
    for h in held:                                                                # drawing alone
        w, R, C, cd = AP[h]; miss = {r["piece"] for r in R} - lib
        for n in range(min(2, runs)):
            if not miss: continue
            D = {i: DH[f"D|{h}|{n}|{i}"] for i in miss}; X = {"k": k, "held": h, "run": n, "who": "haiku", "part": "drawing", "agree": sum(not d["faults"] for d in D.values()) / len(D), "rules_broken": 0, "valid_first": all(not d["first"] for d in D.values()), "first_ok": sum(not d["first"] for d in D.values()), "pieces_n": len(D), "coverage": None, "verdict": None, "approve": None, "broken": [], "dollars": sum(d["dollars"] for d in D.values()), "seconds": max(d["seconds"] for d in D.values())}
            if stage is not None: X["stage"] = stage
            RES.append((X, R, {**cd, **{i: d["code"] for i, d in D.items()}}, h))
    # ---- pictures and the blind judge
    F = {f"A{h}": (AP[h][0]["input"], AP[h][1], AP[h][3]) for h in held}
    see = [n for n, (L, rows, c, h) in enumerate(RES) if rows and (L["part"] == "whole" or L["who"] == "sonnet" or L["run"] < 2)]
    for n in see:
        if RES[n][0]["part"] != "choosing": F[n] = (AP[RES[n][3]][0]["input"], RES[n][1], RES[n][2])
    P = films([(key, *v) for key, v in F.items()]); print(f"  pictures {len(P)}, {time.time() - t0:.0f} s", flush=True); os.makedirs(run + "/sheets", exist_ok=True)
    for key, (im, e) in P.items():
        if im: im.save(f"{run}/sheets/" + (f"{RES[key][0]['part']} {RES[key][0]['who']} {RES[key][0]['held']} {RES[key][0]['run']}.png" if isinstance(key, int) else f"{key}.png"))
    def judge(n):
        L, rows, c, h = RES[n]; inp = AP[h][0]["input"]; seed = f"{k}{n}{h}"
        if L["part"] == "choosing":
            say = lambda R: "\n".join(f"- while the words say \"{' '.join(q['w'] for q in words(inp) if r['from_word'] <= q['i'] <= r['to_word'])}\": " + (st.lib[r["piece"]]["card"]["what"] if r["piece"] in lib else (r.get("what") or AP[h][2].get(r["piece"], {}).get("what", "?"))) + f" (shows: {r['shows']})" for r in R)
            return judge_pair(run, "judge choosing", say(rows), say(AP[h][1]), f"ONLY which thing is shown when, in a silent upright video for {CLIENT}. Look at nothing else (size, place, exact words come later).", taste, images=False, seed=seed)
        return pair(run, "judge " + L["part"], P[n][0], P[f"A{h}"][0], inp, taste, seed) if P[n][0] else {"verdict": None, "error": "no picture"}
    for n, j in zip(see, many([lambda n=n: judge(n) for n in see])): RES[n][0].update({"verdict": j.get("verdict"), "approve": j.get("approve"), "broken": j.get("broken", []), "why": j.get("why", j.get("error", "")), "other_approve": j.get("other_approve"), "judge_dollars": j.get("dollars", 0)}); RES[n][0]["picture_errors"] = P[n][1] if n in P else []
    for L, *_ in RES: line(out, L)
    print(f"  k={k} done {time.time() - t0:.0f} s", flush=True); show([r[0] for r in RES]); return RES
def show(R):
    for p in ["choosing", "inputs", "timing", "timing2", "placing", "drawing", "whole"]:
        for w in ("haiku", "mix", "sonnet"):
            X = [r for r in R if r["part"] == p and r["who"] == w]; J = [r for r in X if r["verdict"]]; av = lambda f: (lambda V: f"{sum(V) / len(V):.2f}" if V else "-")([float(r[f]) for r in X if r.get(f) is not None])
            if X: print(f"    {p:9} {w:7} n {len(X):2}  agree {av('agree')}  first valid {av('valid_first')}  rules broken {av('rules_broken')}  not worse {sum(r['verdict'] != 'worse' for r in J)}/{len(J)}  approve {sum(bool(r['approve']) for r in J)}/{len(J)}  coverage {av('coverage')}  ${sum(r['dollars'] for r in X) / len(X):.4f}  {sum(r['seconds'] for r in X) / len(X):.0f} s", flush=True)
if __name__ == "__main__": point(int(sys.argv[1]), sys.argv[2].split(",") if len(sys.argv) > 2 else None)
