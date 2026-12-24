# the workflow: ONE Opus plan, then Haiku workers (one small task each), code checks, one Haiku reviewer per agent.
# python run.py v1          (answers are kept in runs/<name>/answers; a second call only asks what is missing)
import json, os, re, sys, random, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "../../../tools"))
from role_run import call, call_many
from cards import PIECES, OTHERS, PALETTES, STATES, SLOTS
from build import W, N, F, plain, score_of, painted_words, fill_missing, CHAIN
NAME = sys.argv[1] if len(sys.argv) > 1 else "v1"
RUN = os.path.relpath(os.path.join(H, "runs", NAME)); ANS = os.path.join(RUN, "answers"); os.makedirs(ANS, exist_ok=True)
words = lambda a, b: " ".join(f"{i}:{W[i]['w']}" for i in range(max(0, a), min(N, b + 1)))
def parse(t):
    t = t.strip(); a = min([i for i in (t.find("{"), t.find("[")) if i >= 0], default=-1)
    if a < 0: raise ValueError("no JSON")
    return json.JSONDecoder().raw_decode(t[a:])[0]
def ask(role, model, prompt, tag, system=None, effort=None, timeout=600):
    out = os.path.join(ANS, tag + ".txt")
    if os.path.exists(out): return open(out, encoding="utf-8").read()
    r = call(RUN, role, model, prompt, out, system=system, effort=effort, timeout=timeout)
    if not r["ok"]: raise RuntimeError(f"{role}: {r['error']}")
    return r["text"]

# ---------- 1. the orchestrator ----------
def plan():
    cat = [(k, v[0] + (f"  [takes over: {STATES[k][0]} -> leaves: {STATES[k][1]}]" if k in STATES else "")) for k, v in PIECES.items()] + list(OTHERS.items()); random.Random(7).shuffle(cat)
    script = "\n".join(words(a, b) + f"   [seconds {W[a]['s']:.1f} to {W[b]['e']:.1f}]" for a, b in
                       [(0, 7), (8, 15), (16, 22), (23, 28), (29, 34), (35, 44), (45, 55), (56, 61), (62, 69), (70, 82), (83, 94), (95, 105), (106, 118), (119, 127)])
    p = f"""You are the director of a 47 second "words on screen" short, upright, one narrator. The narrator's words themselves are set on screen by other agents; you decide what else happens in the picture.
The brackets after a line say what that agent can take over and what it leaves: your calls must join up (what one leaves, the next takes over). The picture is ONE continuous drawing with no cuts: each agent you call takes over exactly what the one before it left (place, size, colour, movement). Find the one object the whole story can live on, and let things happen to it on the right words.

THE SCRIPT (number:word, then the seconds of the line)
{script}

THE CATALOGUE of agents you may call (one line each; most will not be needed; call one only where it shows what the words say; one agent may be called only once):
""" + "\n".join(f"- {k}: {d}" for k, d in cat) + f"""

COLOUR SETS (choose one): blue (cobalt ground, cream paper, yellow), red (brick, cream, amber), green (dark green, cream, orange), black (near black, cream, gold), warm (burnt orange, cream, gold).

Answer with only this JSON:
{{"idea": "one sentence", "palette": "one of the five names",
 "calls": [{{"agent": "name from the catalogue", "from": first word number, "to": last word number of its moment,
             "must": ["one or two short lines a checker can test: which word it acts on, what is shown, what it must be true"],
             "leaves": "what is on screen when it ends (the next agent starts from this)"}}]}}
Calls in time order, covering the whole script from word 0 to word {N-1}; neighbouring moments may overlap by a few words."""
    P = parse(ask("orchestrator", "opus", p, "plan", timeout=900)); bad = handovers(P)
    if bad:
        P2 = parse(ask("orchestrator, repair", "opus", p + f"\n\nYour plan was:\n{json.dumps(P)}\nIt does not join up: {'; '.join(bad)}. Answer with the whole corrected JSON.", "plan_repair", timeout=900))
        P2["handover_faults_first"] = bad; return P2
    return P
def handovers(P):
    state = "start"; bad = []
    for c in sorted((c for c in P["calls"] if c.get("agent") in STATES), key=lambda c: c["from"]):
        need, give = STATES[c["agent"]]
        if need != state: bad.append(f"'{c['agent']}' at word {c['from']} takes over a {need}, but what is there is a {state}")
        state = give
    return bad

# ---------- 2. one Haiku per called agent ----------
def card_text(name):
    d, f = PIECES[name]
    say = {"w": "a word number", "ws": "a list of word numbers in time order", "t": "a short label in capital letters"}
    return d, f, "\n".join(f'  "{k}": {say[kind]} - {what}' for k, (kind, what) in f.items())
def check_stage(name, ans, c):
    f = PIECES[name][1]; bad = []; lo, hi = c["from"] - 1, min(N - 1, c["to"] + (8 if name == "folds" else 4))
    for k, (kind, _) in f.items():
        v = ans.get(k)
        if kind == "w":
            if not isinstance(v, int) or not lo <= v <= hi: bad.append(f'"{k}" must be one word number from {max(0,lo)} to {hi}')
        elif kind == "ws":
            if not isinstance(v, list) or not all(isinstance(i, int) and lo <= i <= hi for i in v) or v != sorted(set(v)): bad.append(f'"{k}" must be a list of different word numbers from {max(0,lo)} to {hi}, rising')
        elif not isinstance(v, str) or not v.strip() or len(v) > 60: bad.append(f'"{k}" must be a short text')
    ws = ans.get("ons")
    if name in ("swing", "creases", "double") and isinstance(ws, list) and len(ws) != 3: bad.append('"ons" needs exactly three word numbers')
    if name == "folds" and isinstance(ws, list) and not 5 <= len(ws) <= 9: bad.append('"ons" needs one word for every fold; the script reaches fold seven, so about 7')
    one = [ans.get(k) for k, (kind, _) in f.items() if kind == "w" and k not in ("printed", "word")]
    if name not in ("sheet",) and all(isinstance(i, int) for i in one) and one != sorted(one): bad.append("the word numbers must rise in the order of the keys")
    return bad
def stage_prompt(name, c, before, fault=""):
    d, f, fields = card_text(name)
    if name == "folds":
        return f"""You set the timing of ONE thing in a video: {d}.
The narrator's words, as number:word : {words(c['from'] - 2, c['to'] + 8)}
The script names the fold the paper reaches (here: fold SEVEN, at 'Seven folds'). Count: a spoken count tells the layers (two layers = 1 fold, four = 2, eight = 3 folds), so those folds land on those counts. The folds after that, up to the number named, land on the words that follow that say it keeps doubling, up to and including the number's own word.
First list the folds in short lines, one per fold (fold number: word number), then give the answer on the last line as only JSON: {{"ons": [word numbers]}}"""
    return f"""You set the timing of ONE thing in a video: {d}.
The narrator's words, as number:word : {words(c['from'] - 3, c['to'] + 4)}
On screen when your thing starts: {before}
Your director's lines, which your answer must satisfy:
""" + "\n".join("- " + m for m in c["must"]) + f"""
Answer with only a JSON object with these keys:
{fields}
Choose the word on which the thing should be SEEN to happen (the word that says it).""" + (f"\n\nYour last answer was refused: {fault}. Answer again." if fault else "")
def review_prompt(c, ans, name):
    d, f, _ = card_text(name)
    said = {k: ([f"{i}:{W[i]['w']}" for i in v] if f[k][0] == "ws" else f"{v}:{W[v]['w']}" if f[k][0] == "w" else v) for k, v in ans.items() if k in f}
    return f"""Check one worker's answer. The thing: {d}. The words: {words(c['from'] - 3, c['to'] + 4)}
The director's lines:
""" + "\n".join("- " + m for m in c["must"]) + f"""
The answer (word numbers with their words): {json.dumps(said, ensure_ascii=False)}
The meaning of the keys: {json.dumps({k: w for k, (_, w) in f.items()}, ensure_ascii=False)}
Judge only what these keys can change; a line about anything else is not your concern. Work through the lines one by one. A word one or two places away from the best one is fine. Refuse only for a clear break of a line.
Answer with only JSON: {{"ok": true or false, "why": "one short line if false"}}"""

def stager(k, c, before):
    name = c["agent"]; fault = ""; log = []
    for n in range(1, 4):
        t = ask(f"agent {name}", "haiku", stage_prompt(name, c, before, fault), f"stage_{k:02d}_{name}_{n}", effort="low")
        try: t = (re.findall(r"\{[^{}]*\}", t) or [t])[-1]; ans = {k: (int(v) if isinstance(v, str) and v.strip().isdigit() and PIECES[name][1].get(k, ("t",))[0] == "w" else v) for k, v in parse(t).items()}; bad = check_stage(name, ans, c)
        except (ValueError, AttributeError) as e: ans, bad = {}, [f"not JSON ({e})"]
        if bad: fault = "; ".join(bad); log.append(("code", fault)); continue
        if n < 3 and name != "folds":
            try: v = parse(ask(f"review {name}", "haiku", review_prompt(c, ans, name), f"review_{k:02d}_{name}_{n}", effort="low"))
            except ValueError: v = {"ok": True}
            if not v.get("ok", True): fault = "the reviewer: " + str(v.get("why")); log.append(("review", fault)); keep = ans; continue
        return ans, log
    return (ans or locals().get("keep") or {}), log

def to_stage(calls_answers, palette):
    an, lb, extra = {}, {}, {"strikes": [], "tower_words": []}
    for name, a in calls_answers:
        g = a.get
        one = lambda key, src: an.__setitem__(key, a[src]) if isinstance(a.get(src), int) else None
        many = lambda keys: [an.__setitem__(key, v) for key, v in zip(keys, g("ons") or [])]
        if name == "sheet": one("printed", "printed"); one("beat", "beat"); lb["print"] = plain(W[g("printed")]["w"]).upper() if isinstance(g("printed"), int) else ""
        elif name == "flat": one("flat", "on"); one("flat_until", "until")
        elif name == "measure": one("measure", "on")
        elif name == "open": one("open", "on")
        elif name == "folds": an["folds"] = g("ons") or []
        elif name == "side": one("side", "on"); lb["side"] = str(g("label", "")).upper()
        elif name == "beside": one("finger_in", "in"); one("beside_word", "word"); one("finger_out", "out"); lb["beside"] = str(g("name", "")).upper()
        elif name == "press":
            one("press", "on"); one("limp", "limp"); lb["block"] = str(g("block", "")).upper()
            if isinstance(g("on"), int): lb["presser"] = plain(W[g("on")]["w"]).upper()[:10]
        elif name == "fightback": one("crouch", "on"); one("throw", "throw")
        elif name == "row": one("row", "on"); lb["symbol"] = str(g("symbol", ""))[:3]
        elif name == "swing": many(["swing1", "swing2", "swing3"])
        elif name == "compare":
            one("tower_show", "hand_on"); lb["towers"] = [t for t in ["HAND", "YOU", "HOUSE", "TALLEST BUILDING"] if t in str(g("show", "")).upper()]; shown = " ".join(lb["towers"]).split(); extra["tower_words"] = [i for i in range(N - 1) if "TALLEST BUILDING" in lb["towers"] and plain(W[i]["w"]) == "tallest" and plain(W[i + 1]["w"]) == "building" for i in (i, i + 1)] + ([g("hand_on")] if isinstance(g("hand_on"), int) and "HAND" in lb["towers"] else [])
        elif name == "grow": one("grow1", "g22"); one("grow2", "g23"); one("space", "g30"); one("climb", "g41"); one("arrive", "g42")
        elif name == "moon": one("moon_line", "on")
        elif name == "dive": one("dive", "on"); one("number_off", "after"); lb["big_number"] = str(g("number", ""))[:4]
        elif name == "strike": extra["strikes"] = g("words") or []
        elif name == "creases": many(["crease1", "crease2", "crease3"])
        elif name == "collapse": one("fall_flat", "on")
        elif name == "double": many(["double1", "double2", "double3"])
        elif name == "explode":
            one("explode", "on")
            if isinstance(g("on"), int):
                w = plain(W[g("on")]["w"]).upper(); cut = 5 if w == "EVERYTHING" else (len(w) + 1) // 2; lb["big"] = [w[:cut], w[cut:]]
        elif name == "shrink": one("shrink", "on")
        elif name == "tip": one("tip", "tip"); one("stand", "stand")
        elif name == "near": one("near", "on"); one("near_end", "until"); lb.setdefault("block", str(g("block", "")).upper())
        elif name == "lastfold": one("last", "on")
    lb.setdefault("column", "FOLD"); lb["block"] = f"FOLD {len(an.get('folds') or []) or 7}"
    return {"anchors": an, "labels": lb, "palette": palette if palette in PALETTES else "blue", **extra}

# ---------- 3. screens and typography ----------
def cutter():
    ends = [i for i in range(N - 1) if re.search(r"[.!?:,]$", W[i]["w"])]; fault = ""
    for n in range(1, 4):
        p = f"""A narrator speaks over a phone video; the words are shown screen by screen. Divide the words into screens.
Words as number:word : {words(0, N - 1)}
A new screen may only start at one of these numbers: {[0] + [i + 1 for i in ends]}
Rules: one screen = one thought. 3 to 16 words; a sentence of one or two words joins the sentence before or after it. Between 22 and 28 screens. Do not split a sentence unless it is longer than 10 words. A new screen at a turn of the story.
Answer with only JSON: {{"starts": [word numbers, the first is 0]}}""" + (f"\n\nYour last answer was refused: {fault}. Answer again." if fault else "")
        t = ask("screen cutter", "haiku", p, f"cut_{n}", effort="low")
        try: s = sorted(set(parse(t)["starts"]))
        except (ValueError, KeyError, TypeError): fault = "not the JSON asked for"; continue
        ok = {0, *[i + 1 for i in ends]}; L = [b - a for a, b in zip(s, s[1:] + [N])]
        bad = ([f"not allowed starts: {[i for i in s if i not in ok]}"] if set(s) - ok else []) + (["the first start must be 0"] if s[:1] != [0] else []) + \
              ([f"{len(s)} screens; 22 to 28 are wanted"] if not 22 <= len(s) <= 28 else []) + ([f"screens starting at {[a for a, l in zip(s, L) if l > 16 or l < 2]} are too long or too short"] if any(l > 16 or l < 2 for l in L) else [])
        if not bad: return s
        fault = "; ".join(bad)
    return [i for i in s if i in ok]

LITTLE = set("a an and as at be but by for from he i if in is it its me my no of on or our she so than that the their then they this to was we were with you your".split())
def type_prompt(batch, painted, fault=""):
    text = "\n".join(f"screen {a}: " + " ".join(f"{i}:{W[i]['w']}" for i in range(a, b) if i not in painted) for a, b in batch)
    return f"""You set type for a "words on screen" phone video. For each screen below, group its words into lines and choose the word to stress.
{text}
Rules:
- A line holds 1 to 4 words that belong together. Little words (a, of, the, it, is, and, to, so, you) never stand alone on a line.
- A number that matters stands alone on its own line.
- Never part two words that are one thing: a number and its noun (fold seven), a describing word and its noun (small thing).
- Before you answer, look at each line: a line that is ONE little word is wrong, join it to its neighbour.
- Every number:word of the screen is used once, in order.
- Stress at most ONE word on a screen, or none when nothing stands out. Ranking: not, never, nothing, a number that leads the sentence, then the noun or verb that carries the screen.
Answer with only JSON: {{"screens": [{{"screen": number, "lines": [[word numbers], ...], "stress": [word number] or []}}]}}""" + (f"\n\nYour last answer was refused: {fault}. Answer again." if fault else "")
def typesetter(k, batch, painted):
    fault = ""; best = {}
    for n in range(1, 4):
        t = ask("typesetter", "haiku", type_prompt(batch, painted, fault), f"type_{k}_{n}", effort="low"); bad = []
        try: got = {s["screen"]: s for s in parse(t)["screens"]}
        except (ValueError, KeyError, TypeError): fault = "not the JSON asked for"; continue
        for a, b in batch:
            want = [i for i in range(a, b) if i not in painted]; s = got.get(a)
            if s is None: bad.append(f"screen {a} is missing"); continue
            flat = [i for ln in s.get("lines", []) for i in ln]
            if flat != want: bad.append(f"screen {a}: the lines must hold exactly {want} in order")
            elif any(len(ln) > 4 for ln in s["lines"]): bad.append(f"screen {a}: a line has more than 4 words")
            elif any(len(ln) == 1 and plain(W[ln[0]]["w"]) in LITTLE for ln in s["lines"]) and len(s["lines"]) > 1: bad.append(f"screen {a}: a line is one little word; join it to its neighbour")
            elif len(s.get("stress", [])) > 1: bad.append(f"screen {a}: at most one stressed word")
            else: best[a] = s
        if not bad: break
        fault = "; ".join(bad[:5])
    return [{"start": a, "lines": best.get(a, {}).get("lines") or [[i for i in range(a, b) if i not in painted]], "stress": best.get(a, {}).get("stress", [])} for a, b in batch]

def placer(calls):
    """the picture placer: which spoken word belongs INSIDE the drawing, in the place a called piece offers"""
    have = [(SLOTS[c["agent"]], c) for c in calls if c["agent"] in SLOTS]
    if not have: return {}
    p = "Words are part of a drawing. For each place below choose the ONE spoken word that belongs in it.\n" + "\n".join(
        f'- "{key}": {what}. The words of that moment, as number:word : {words(c["from"], c["to"] + 2)}' for (_, key, what, _), c in have) + \
        '\nAnswer with only JSON like {' + ", ".join(f'"{k}": word number' for (_, k, _, _), _ in have) + "}"
    ans = parse(ask("picture placer", "haiku", p, "slots", effort="low")); out = {}
    for (_, key, _, at), c in have:
        v = ans.get(key)
        if isinstance(v, int) and c["from"] - 1 <= v <= c["to"] + 3: out[str(v)] = list(at)
    return out
def main():
    t0 = time.time(); P = plan(); calls = [c for c in P["calls"] if c.get("agent") in PIECES]; wrong = [c["agent"] for c in P["calls"] if c.get("agent") not in PIECES]
    from concurrent.futures import ThreadPoolExecutor
    befores = ["nothing yet: the video starts"] + [c.get("leaves", "") for c in calls[:-1]]
    with ThreadPoolExecutor(5) as pool:
        cut = pool.submit(cutter); res = list(pool.map(lambda a: stager(*a), [(k, c, b) for k, (c, b) in enumerate(zip(calls, befores))])); starts = cut.result()
    stage = to_stage([(c["agent"], a) for c, (a, _) in zip(calls, res)], P.get("palette"))
    # handover: a thing brought in for one moment is gone when the next agent takes over
    for k, c in enumerate(calls[:-1]):
        if c["agent"] == "beside" and "finger_out" in stage["anchors"]: stage["anchors"]["finger_out"] = min(stage["anchors"]["finger_out"], calls[k + 1]["from"])
    for c in calls:
        if c["agent"] == "flat": stage["anchors"].update(flat=c["from"], flat_until=c["from"] + 1)              # the tip starts with its moment and is done on the next word
        if c["agent"] == "creases" and "number_off" in stage["anchors"]: stage["anchors"]["number_off"] = max(stage["anchors"]["number_off"], c["from"])   # what was dived into stays until the next agent takes over
    an, made = fill_missing(stage); painted = painted_words({**stage, "anchors": an}, an)
    stage["slots"] = placer(calls)
    spans = list(zip(starts, starts[1:] + [N])); batches = [spans[i:i + 7] for i in range(0, len(spans), 7)]
    with ThreadPoolExecutor(4) as pool: screens = [s for part in pool.map(lambda a: typesetter(a[0], a[1], painted), enumerate(batches)) for s in part]
    order = []; last = -1
    for k in CHAIN:
        v = stage["anchors"].get(k)
        if v is None or k in ("printed", "beside_word", "measure", "beat", "flat_until"): continue
        lo, hi = (min(v), max(v)) if isinstance(v, list) and v else (v, v) if isinstance(v, int) else (None, None)
        if lo is None: continue
        if lo < last - 1: order.append(f"{k} at word {lo} is before the link before it (word {last})")
        last = max(last, hi)
    log = {"handover_faults_first": P.get("handover_faults_first", []), "handover_faults_after": handovers(P), "idea": P.get("idea"), "called": [c["agent"] for c in P["calls"]], "no_drawing": wrong, "retries": {c["agent"]: l for c, (_, l) in zip(calls, res) if l}, "filled_by_code": made, "order_faults": order, "seconds": round(time.time() - t0)}
    out = os.path.join(H, NAME)
    os.makedirs(out, exist_ok=True)
    json.dump({"screens": screens, "stage": stage, "log": log}, open(os.path.join(out, "decisions.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    score_of(screens, stage, out)
    print(json.dumps(log, indent=1, ensure_ascii=False))
if __name__ == "__main__": main()
