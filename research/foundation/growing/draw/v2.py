"""the cheap way rebuilt after its first faults: think of the thing BEFORE seeing the library, then match strictly; code sets coming, leaving and place; the approved videos' habits are checks.
python .../v2.py K held,held [runs] [way,way]"""
from curve import *
import codetiming, codeplacing
from families import Tidy
def sec_sents(inp): return "\n".join(f"S{n} ({s[-1]['to'] - s[0]['from']:.1f} s): " + " ".join(q["w"] for q in s) for n, s in enumerate(sentences(inp), 1))
def least(st): return min([secs(w["input"], r)[1] - secs(w["input"], r)[0] for w in st.works[-3:] for r in w["rows"]] or [3])
def think(run, inp, st, model):
    """rows and the best thing for each, without the library"""
    lo = max(2.5, least(st) - .3); g = codetiming.beat(st); ex = ""
    for w in st.works[-3:]:
        ex += f"\nAPPROVED VIDEO \"{w['input']['title']}\":\n{sents(w['input'])}\n" + "\n".join(json.dumps({"id": r["id"], "sentences": r["sentences"], "thing": st.lib.get(r["piece"], {"card": {"what": r["piece"]}})["card"]["what"], "shows": r["shows"]}, ensure_ascii=False) for r in spans(w["rows"], w["input"])) + "\n"
    q = (HEAD("think what is seen while each sentence is said. Somebody without sound must follow the story from the pictures alone.") + rules_text(st.rules, ["choosing"]) + ("\nHOW IT WAS DONE IN APPROVED VIDEOS:" + ex if ex else "") + f"\nTHE VIDEO NOW: \"{inp['title']}\", each sentence with how long it is said:\n{sec_sents(inp)}\n"
         + f"\nWrite 4 to 6 rows. One row = one single thing on the screen while its sentences are said; sentences go in order, every sentence belongs to exactly one row; a row's sentences together take at least {lo + g:.1f} seconds, so short sentences are joined. \"thing\" = the ONE object that people know at a glance and that is most truly what these words talk about (the trip is a suitcase, not a bag; a takeaway dinner is a food box, not a cup). \"shows\" = what happens to it during the words, at most 10 words. Rows that show the same object use exactly the same words for \"thing\".\nAnswer with only JSON: {{\"rows\":[{{\"id\":\"a\",\"sentences\":[1,2],\"thing\":\"...\",\"shows\":\"...\"}}, ...]}}")
    same_end = any((r.get("check") or {}).get("op") == "equals_first" for r in st.rules)
    def chk(v):
        if not isinstance(v, dict) or not isinstance(v.get("rows"), list) or not v["rows"]: return ["answer {rows: [...]}"]
        n = len(sentences(inp)); R = v["rows"]
        if not all(isinstance(r.get("sentences"), list) and r["sentences"] and all(isinstance(s, int) and 1 <= s <= n for s in r["sentences"]) and r.get("thing") for r in R): return [f"every row needs sentences (numbers 1 to {n}), thing, shows"]
        if [s for r in R for s in r["sentences"]] != list(range(1, n + 1)): return ["the sentences of the rows, read one after the other, must be 1 to " + str(n) + ", each once"]
        T = codetiming.frame(inp, [(str(m), r["sentences"]) for m, r in enumerate(R)], g); F = []
        for m, r in enumerate(R):
            a, b = secs(inp, {"from_word": T[str(m)][0], "to_word": T[str(m)][1]})
            if b - a < lo: F.append(f"row {r.get('id')} is only {b - a:.1f} s on the screen, at least {lo:.1f}: join it with a neighbour")
        if same_end and R[0]["thing"].strip().lower() != R[-1]["thing"].strip().lower(): F.append(f"the last row must show the same thing as the first ('{R[0]['thing']}'), come back changed")
        return F
    a = ask_json(run, "think", model, q, chk); return a
def match(run, inp, st, rows, model):
    """for each thing the library piece that IS that thing, or new with its card"""
    lib = {i: x["card"] for i, x in st.lib.items()}; things = list(dict.fromkeys(r["thing"].strip().lower() for r in rows)); L = [{"thing": t, "shows": [r["shows"] for r in rows if r["thing"].strip().lower() == t]} for t in things]
    q = (HEAD("say for every wanted thing whether the library has it.") + f"\nTHE LIBRARY:\n{cards(st.lib)}\n\nTHE WANTED THINGS and what they have to do:\n" + "\n".join(json.dumps(x, ensure_ascii=False) for x in L)
         + "\n\nA library piece fits ONLY if somebody who sees it without sound would call it by the wanted thing's name, and its states and props can do what is asked. Another object with a fitting label does NOT fit. If none fits, make a new piece: general, its words and numbers all in props (few), 2 to 5 states, each clearly different, no face, no person."
         + rules_text(st.rules, ["drawing"]) + f"\nAnswer with only JSON: {{\"match\":[{{\"thing\":\"...\",\"would_be_called\":\"what a viewer calls the best library piece\",\"piece\":\"<library id or the id of a new piece>\"}}, ...],\"new\":[{NEWFORM}]}}")
    def chk(v):
        if not isinstance(v, dict) or not isinstance(v.get("match"), list): return ["answer {match, new}"]
        new = newdict(v.get("new")); F = new_faults(new, lib); M = {str(m.get("thing")).strip().lower(): m.get("piece") for m in v["match"]}
        return F + [f"no answer for the thing '{t}'" for t in things if t not in M] + [f"'{M[t]}' for '{t}' is neither in the library nor in new" for t in things if t in M and M[t] not in lib and M[t] not in new]
    return ask_json(run, "match", model, q, chk)
def whole(run, inp, st, thinker="haiku", matcher="haiku"):
    log = {}; a = log["think"] = think(run, inp, st, thinker)
    if not isinstance(a["value"], dict) or not a["value"].get("rows"): return None, {}, log
    rows = a["value"]["rows"]; b = log["match"] = match(run, inp, st, rows, matcher)
    if not isinstance(b["value"], dict): return None, {}, log
    lib = {i: x["card"] for i, x in st.lib.items()}; new = newdict(b["value"].get("new")); M = {str(m.get("thing")).strip().lower(): m.get("piece") for m in b["value"].get("match", [])}; cardsof = {**lib, **new}
    rows = [{"id": "abcdefghijkl"[n], "sentences": r["sentences"], "piece": M.get(r["thing"].strip().lower()), "shows": f"{r['thing']}: {r['shows']}"} for n, r in enumerate(rows)]
    if any(r["piece"] not in cardsof for r in rows) or new_faults({i: c for i, c in new.items() if any(r["piece"] == i for r in rows)}, lib): return None, {}, log
    c = log["inputs"] = inputs(run, inp, st, rows, cardsof)
    if not c["rows"]: return None, {}, log
    d = log["timing2"] = timing2(run, inp, st, c["rows"], cardsof)
    if not d["rows"]: return None, {}, log
    rows = [{**r, **codeplacing.place(st, r["piece"])} for r in d["rows"]]
    return (rows if ok_rows(rows) else None), {i: c for i, c in new.items() if any(r["piece"] == i for r in rows)}, log
WAYS = {"v2 haiku, library as it grew": ("grown", "haiku", "haiku"), "v2 haiku, tidied": ("tidy", "haiku", "haiku"), "v2 sonnet thinks, as it grew": ("grown", "sonnet", "haiku"), "v2 sonnet thinks, tidied": ("tidy", "sonnet", "haiku"), "v2 sonnet thinks and matches, tidied": ("tidy", "sonnet", "sonnet")}
def go(k, held, runs=3, ways=None, out="v2.jsonl", tidy=5, taste=TASTE):
    run = f"{H}/runs/v2_{k}"; ways = ways or list(WAYS)[:4]; hb = habits(upto(k)); ST = {"grown": upto(k)}
    if any(WAYS[w][0] == "tidy" for w in ways):
        ST["tidy"] = Tidy(tidy)
        if k > tidy:                                                          # what came after the tidying is added as it came
            late = Store(range(tidy + 1, k + 1)); g = upto(k); f = load(f"{H}/families/{tidy}.json")
            for i, x in late.lib.items():
                if i not in f["covers"]: ST["tidy"].lib[i] = x
            ST["tidy"].rules = g.rules; ST["tidy"].works = [{**w, "rows": [{**r, "piece": f["covers"].get(r["piece"], r["piece"])} for r in w["rows"]]} for w in g.works]
    for s in ST.values(): s.rules = s.rules + hb
    K = [(w, h, n) for h in held for w in ways for n in range(runs)]; t0 = time.time(); G = dict(zip(K, many([lambda x=x: whole(run, INPUTS[x[1]], ST[WAYS[x[0]][0]], *WAYS[x[0]][1:]) for x in K]))); print("texts", round(time.time() - t0), flush=True); DD = {}
    for w in ways:
        T = [(f"{h}|{n}|{i}", i, c) for (w2, h, n), g in G.items() if w2 == w and isinstance(g, tuple) and g[0] for i, c in g[1].items()]
        if T: DD.update({(w, key): d for key, d in draw_many(run, T, "sonnet", ST[WAYS[w][0]]).items()})
        print(w, "drawn", len(T), round(time.time() - t0), flush=True)
    F, L = {}, {}
    for (w, h, n), g in G.items():
        key = f"{w}|{h}|{n}"; st = ST[WAYS[w][0]]; L[key] = {"k": k, "way": w, "held": h, "run": n, "library": len(st.lib)}
        if not isinstance(g, tuple) or not ok_rows(g[0]): L[key]["fail"] = str(g)[:400]; continue
        rows, new, log = g; cc = {i: x["code"] for i, x in st.lib.items()}; D = {i: DD.get((w, f"{h}|{n}|{i}")) for i in new}; cc.update({i: d["code"] for i, d in D.items() if d}); text = sum(x["dollars"] for x in log.values())
        L[key] |= {"coverage": sum(r["piece"] in st.lib for r in rows) / len(rows), "new": list(new), "pieces": [r["piece"] for r in rows], "text_dollars": text, "dollars": text + sum(d["dollars"] for d in D.values() if d), "seconds": sum(x["seconds"] for x in log.values()) + max([d["seconds"] for d in D.values() if d] or [0]), "valid_first": {p: not x["first"] for p, x in log.items()}, "habits_broken": [q["rule"].split(" (so")[0] for q in hb if run_check(q["check"], flat(INPUTS[h], rows))], "drawing_ok": sum(not d["faults"] for d in D.values() if d), "rows": rows}; F[key] = (INPUTS[h], rows, cc)
    P = films([(key, *v) for key, v in F.items()]); os.makedirs(run + "/sheets", exist_ok=True); A = {}
    for h in held:
        if work(h): _, R, _, cd = approved(h, ST["grown"]); A[h] = films([("a", INPUTS[h], R, cd)])["a"][0]
    for key, (im, e) in P.items():
        if im: im.save(f"{run}/sheets/{key.replace('|', ' ')}.png")
    KS = [key for key in F if P[key][0] and key.split("|")[1] in A]
    for key, j in zip(KS, many([lambda key=key: pair(run, "judge v2", P[key][0], A[key.split("|")[1]], INPUTS[key.split("|")[1]], taste, seed=key) for key in KS])): L[key].update({f: j.get(f) for f in ("verdict", "approve", "other_approve", "why", "broken")})
    for key, l in L.items(): line(out, l)
    for w in ways:
        X = [l for l in L.values() if l["way"] == w and "coverage" in l]; J = [l for l in X if l.get("verdict")]; m = lambda f: sum(l[f] for l in X) / max(1, len(X))
        print(f"{w:38} runs {len(X)}/{sum(l['way'] == w for l in L.values())}  coverage {m('coverage'):.2f}  text ${m('text_dollars'):.4f}  all ${m('dollars'):.3f}  {m('seconds'):.0f} s  habits broken {sum(len(l['habits_broken']) for l in X) / max(1, len(X)):.1f}  not worse {sum(l['verdict'] != 'worse' for l in J)}/{len(J)}  approve {sum(bool(l['approve']) for l in J)}/{len(J)}", flush=True)
if __name__ == "__main__": go(int(sys.argv[1]), sys.argv[2].split(","), int(sys.argv[3]) if len(sys.argv) > 3 else 3, [list(WAYS)[int(i)] for i in sys.argv[4].split(",")] if len(sys.argv) > 4 else None)
