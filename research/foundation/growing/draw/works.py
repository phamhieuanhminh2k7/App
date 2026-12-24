"""the approved works, one after the other: Sonnet makes, code checks, Opus stands in for the client.  python .../works.py FROM TO"""
from lib import *
RUN = H + "/runs/works"
def client(run, inp, pic, taste, before=None):
    q = (f"You stand in for a client who ordered a video. You see {JOB(inp)}\n\nWHAT YOU LIKE (you never told the workers; you only react to what you see):\n{taste}\n\n"
         + (f"In the round before you said: {json.dumps(before, ensure_ascii=False)}\n\n" if before else "")
         + "Would you publish this? If not, give at most 3 notes, the ones that bother you most, in the loose words a user types (short, no numbers in pixels, no list of your likes), each naming the row or the moment. Do not note things that are only a matter of taste outside your likes unless they look broken or wrong. "
         'Answer with only JSON: {"approve":true|false,"notes":[{"row":"b" or null,"text":"..."}]}')
    r = look(run, "client", "opus", [pic], q); v = find_json(r["text"]) or {}; return bool(v.get("approve")), (v.get("notes") or [])[:3], r["dollars"], r["seconds"]
RULEQ = """A user gave a note on one video. Turn it into ONE rule that a worker of his next videos can follow without having seen this one.
part = who has to follow it: choosing (which thing is shown), inputs (the words and numbers written on a thing), timing (when a thing comes, changes, leaves, how long, bare time), placing (where and how big), drawing (how a thing looks: lines, colours, style).
rule = one general sentence in the same meaning as the note, not about this video only; name no row.
check = the closed form below if code can measure it, else null. A made-up number is only allowed where the note's meaning gives it. Never a check that means less or more than the note.
"""
def take(run, inp, rows, note, rules, model="sonnet"):
    row = next((r for r in flat(inp, rows) if r["id"] == note.get("row")), None)
    q = RULEQ + CHECKFORM + f"\n\nRULES ALREADY KEPT:\n" + ("\n".join("- " + r["rule"] for r in rules) or "none") + f"\n\nTHE ROW IT WAS ABOUT: {json.dumps(row, ensure_ascii=False)}\nALL ROWS: {json.dumps(flat(inp, rows), ensure_ascii=False)}\nTHE NOTE: \"{note['text']}\"\n\n" + 'Answer with only JSON: {"part":"...","rule":"...","check":{...} or null,"already":true if a kept rule says this already}'
    ok = lambda v: [] if isinstance(v, dict) and v.get("part") in ("choosing", "inputs", "timing", "placing", "drawing") and v.get("rule") else ["part must be one of the five, rule a sentence"]
    a = ask_json(run, "take", model, q, ok); return a["value"] or {"part": "choosing", "rule": note["text"], "check": None}, a["dollars"]
def make(run, inp, st, model="sonnet", drawer="sonnet"):
    """one planning call + a call for each new piece -> dict(rows, new cards, codes ...)"""
    a = ask_json(run, "plan", model, plan_prompt(inp, st), plan_check(inp, st)); v = a["value"]; rows = clean(v["rows"]); new = newdict(v.get("new")); new = {i: c for i, c in new.items() if any(r["piece"] == i for r in rows)}
    D = draw_many(run, [(i, i, c) for i, c in new.items()], drawer, st) if new else {}
    return {"rows": rows, "new": new, "D": D, "first": a["first"], "faults": a["faults"], "dollars": a["dollars"] + sum(d["dollars"] for d in D.values()), "seconds": a["seconds"] + max([d["seconds"] for d in D.values()] or [0]), "plan_dollars": a["dollars"]}
def one(n, ids, taste=TASTE, out=None, parts=None, given=None):
    out = out or n; run = f"{RUN}/{out}"; inp = INPUTS[n]; st = Store(ids); t0 = time.time(); m = given or make(run, inp, st); rows = m["rows"]
    lib = {i: x["code"] for i, x in st.lib.items()}; cardsof = {i: x["card"] for i, x in st.lib.items()}; mine = {}
    for i, c in m["new"].items(): mine[i] = m["D"][i]["code"]; cardsof[i] = c
    cost = {"make": m["dollars"], "notes": 0, "judge": 0, "take": 0}; clock = m["seconds"]; notes, rules, said = [], [], None; first_draw = {i: [f[0] for f in d["first"]] for i, d in m["D"].items()}; approved = False
    for rnd in range(3):
        pic, err = films([(n, inp, rows, {**lib, **mine})])[n]; os.makedirs(run, exist_ok=True); pic.save(f"{run}/round{rnd}.png")
        if err: print("  picture errors", err)
        ok, N, d, s = client(run, inp, pic, taste, said); cost["judge"] += d; print(f"work {out} round {rnd}: approve {ok}", *(f"\n     [{x.get('row')}] {x['text']}" for x in N), flush=True)
        if ok or not N: approved = True; break
        said = N; got = many([lambda x=x: take(run, inp, rows, x, st.rules + rules) for x in N])
        for x, g in zip(N, got):
            if isinstance(g, dict): print("take failed", g); continue
            r, d = g; cost["take"] += d; known = bool(r.get("already")); notes.append({"text": x["text"], "row": x.get("row"), "part": r["part"], "rule": r["rule"], "check": r.get("check"), "round": rnd + 1, "already": known, "applied": rnd < 2, "standin": True})
            if not known: rules.append({"part": r["part"], "rule": r["rule"], "check": r.get("check"), "from": out})
        if rnd == 2: break                                                     # heard and kept as rules, not carried out any more
        now = copy.copy(st); now.rules = st.rules + rules; now.lib = {**st.lib, **{i: {"card": cardsof[i], "code": c} for i, c in mine.items()}}
        extra = (f"\nTHE ROWS NOW:\n{json.dumps(rows, ensure_ascii=False)}\n\nTHE CLIENT SAW IT AND SAYS:\n" + "\n".join(f"- [row {x.get('row')}] {x['text']}" for x in N)
                 + "\nChange what the notes touch, keep everything else as it is. If a piece must LOOK different (its drawing), name it in \"redraw\": [{\"piece\":\"id\",\"change\":\"what to change in the drawing\"}], and if the note holds for every drawing name every piece it holds for. \"new\" only for pieces that do not exist yet.\n")
        a = ask_json(run, "change", "sonnet", plan_prompt(inp, now, extra) + '\nAdd to the JSON: "redraw": [] or the list.', plan_check(inp, now)); cost["notes"] += a["dollars"]; clock += a["seconds"]; v = a["value"]
        if not v: continue
        rows = clean(v["rows"]); new = {i: c for i, c in newdict(v.get("new")).items() if any(r["piece"] == i for r in rows)}; tasks = []
        for i, c in new.items(): cardsof[i] = c
        now2 = copy.copy(now); D = draw_many(run, [(i, i, c) for i, c in new.items()], "sonnet", now2) if new else {}
        for i, d in D.items(): mine[i] = d["code"]; cost["notes"] += d["dollars"]
        def redo(x):
            i = x["piece"]; r = ask(run, "redraw " + i, "sonnet", draw_prompt(i, cardsof[i], now, 0) + f"\n\nTHE PIECE AS IT IS:\n{ {**lib, **mine}[i]}\n\nTHE CLIENT WANTS THIS CHANGED: {x['change']}\nChange only that. Answer with the whole piece in the same form."); return i, code_of(r["text"], i), r["dollars"], r["seconds"]
        want = {x["piece"]: x for x in (v.get("redraw") or []) if isinstance(x, dict) and x.get("piece") in {**lib, **mine} and x["piece"] not in new}
        R = [x for x in many([lambda x=x: redo(x) for x in want.values()]) if not isinstance(x, dict)]
        if R:
            G = piece_faults([(i, i, cardsof[i], c) for i, c, _, _ in R])
            for i, c, d, s in R:
                cost["notes"] += d
                if any(f[0] in ("LOAD", "CRASH") for f in G[i]) or not c: print("  redraw broken, old kept:", i, G[i][:1]); continue
                mine[i] = c
        clock += max([x[3] for x in R] + [d["seconds"] for d in D.values()] or [0])
    used = {r["piece"] for r in rows}; P = []
    for i, c in mine.items():
        if i in used or i in lib: f = f"pieces/{out}_{i}.js"; save(f"{H}/{f}", c); P.append({"id": i, "card": cardsof[i], "file": f, "new": i not in lib})
    cov = sum(r["piece"] in lib for r in rows) / len(rows); total = cost["make"] + cost["notes"] + cost["take"]
    save(f"{H}/works/{out}.json", {"id": out, "input": inp, "rows": rows, "pieces": P, "notes": notes, "rules": rules, "dollars": round(total, 4), "seconds": round(clock), "cost": cost, "clock": round(time.time() - t0), "coverage": cov, "approved": approved, "loosened": calibrate(inp, rows, st.rules + rules, [x["rule"] for x in notes if not x["applied"]]), "first_plan_faults": m["first"], "first_draw_faults": first_draw, "standin": True, "who": "sonnet"})
    pic.save(f"{H}/works/{out}.png")
    print(f"== work {out}: ${total:.3f} (make {cost['make']:.3f}, notes {cost['notes']:.3f}) judge ${cost['judge']:.3f}  clock {time.time() - t0:.0f} s  coverage {cov:.0%}  notes {len(notes)}  new {[p['id'] for p in P if p['new']]}  library {len(lib)}", flush=True)
if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for n in range(a, b + 1): one(str(n), range(1, n))
