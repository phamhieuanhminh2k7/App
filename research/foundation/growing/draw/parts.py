"""the cheap way: Haiku does the parts, one small order each. Each part alone, or all of them."""
from lib import *
def store_text(st, part, n=3):
    """what this part sees of the approved videos: its own fields only"""
    out = ""
    for w in st.works[-n:]:
        inp = w["input"]; R = []
        for r in w["rows"]:
            S = sorted({sent_of(inp, r["from_word"]), sent_of(inp, r["to_word"])}); base = {"id": r["id"], "sentences": list(range(S[0], S[-1] + 1)), "piece": r["piece"], "shows": r["shows"]}
            if part == "inputs": base["props"] = r["props"]
            if part == "timing": base |= {"props": r["props"], "from_word": r["from_word"], "state_words": r["state_words"], "to_word": r["to_word"]}
            if part == "placing": base |= {k: r[k] for k in "xywh"}
            R.append(base)
        out += f"\nAPPROVED VIDEO \"{inp['title']}\":\n{numbered(inp) if part == 'timing' else ' '.join(f'S{n}: ' + ' '.join(q['w'] for q in s) for n, s in enumerate(sentences(inp), 1))}\n" + "\n".join(json.dumps(r, ensure_ascii=False) for r in R) + "\n"
    return ("\nHOW IT WAS DONE IN APPROVED VIDEOS OF THIS CLIENT (do it the same way, for the new words):" + out) if out else ""
def sents(inp): return "\n".join(f"S{n}: " + " ".join(q["w"] for q in s) for n, s in enumerate(sentences(inp), 1))
def span(inp, r): return list(range(sent_of(inp, r["from_word"]), sent_of(inp, r["to_word"]) + 1))
NEWFORM = '{"id":"oneword","what":"one line: the thing","states":[["name","what is seen"], ...2 to 5],"moves":"what moves","props":{"label":{"means":"...","example":"...","other":"a longer or bigger value of another video"}}}'
HEAD = lambda what: f"You do ONE job on the pictures of a short silent video for {CLIENT}: {what}\n"
def alone_frame(given, part): return f"\nTHE ROWS (one row = one thing on the screen):\n" + "\n".join(json.dumps(r, ensure_ascii=False) for r in given) + "\n"
def merge(rows, got, fields):
    by = {str(g.get("id")): g for g in got if isinstance(g, dict)}; out = []
    for r in rows: g = by.get(r["id"], {}); out.append({**r, **{f: g.get(f) for f in fields}})
    return out
def choose(run, inp, st, given=None, model="haiku", cardform=3, notext=False, tag=""):
    """which things: whole (also which sentences each covers) or for given rows"""
    lib = {i: x["card"] for i, x in st.lib.items()}
    q = HEAD("choose which thing is shown when. The pictures must SHOW what the words say, so that somebody without sound follows it.") + rules_text(st.rules, ["choosing"]) + f"\nTHE LIBRARY (pieces this client already has):\n{cards(st.lib, cardform)}\n" + store_text(st, "choosing") + f"\nTHE VIDEO NOW: \"{inp['title']}\"\n{sents(inp)}\n"
    if given is not None:
        q += alone_frame([{"id": r["id"], "sentences": span(inp, r)} for r in given], "choosing") + f"\nFor every row choose the library piece that can show what its sentences say. \"new\" only when no library piece can show it; then say in \"what\" which thing has to be drawn.\nAnswer with only JSON: {{\"rows\":[{{\"id\":\"a\",\"piece\":\"<library id or new>\",\"shows\":\"at most 8 words\",\"what\":\"only for new\"}}, ...]}}"
        ids = {r["id"] for r in given}
        def chk(v):
            if not isinstance(v, dict) or not isinstance(v.get("rows"), list): return ["answer {rows: [...]}"]
            F = [f"row {i} is missing" for i in ids - {str(r.get("id")) for r in v["rows"]}] + [f"row {r.get('id')}: '{r.get('piece')}' is not in the library and not 'new'" for r in v["rows"] if r.get("piece") != "new" and r.get("piece") not in lib]
            return F or rule_faults(inp, [{**g, "piece": next(r["piece"] for r in v["rows"] if str(r["id"]) == g["id"]), "props": None} for g in given], [r for r in st.rules if r["part"] == "choosing"])
    else:
        q += f"\nWrite 4 to 7 rows, one row = one thing on the screen while its sentences are said. Every sentence belongs to a row; rows follow one another, one thing at a time. Take a library piece whenever one can show it; only when none can, a new piece, general so that later videos can use it (its words and numbers all in props).{getattr(st, 'push', '')}\nAnswer with only JSON: {{\"rows\":[{{\"id\":\"a\",\"sentences\":[1,2],\"piece\":\"<id>\",\"shows\":\"at most 8 words\"}}, ...],\"new\":[{NEWFORM}]}}"
        def chk(v):
            if not isinstance(v, dict) or not isinstance(v.get("rows"), list) or not v["rows"]: return ["answer {rows: [...], new: [...]}"]
            new = newdict(v.get("new")); F = new_faults(new, lib); n = len(sentences(inp))
            for r in v["rows"]:
                if r.get("piece") not in lib and r.get("piece") not in new: F.append(f"row {r.get('id')}: piece '{r.get('piece')}' is neither in the library nor in new")
                if not (isinstance(r.get("sentences"), list) and r["sentences"] and all(isinstance(s, int) and 1 <= s <= n for s in r["sentences"])): F.append(f"row {r.get('id')}: sentences must be numbers 1 to {n}")
            if F: return F
            miss = set(range(1, n + 1)) - {s for r in v["rows"] for s in r["sentences"]}
            if miss: F.append(f"no row for the sentences {sorted(miss)}")
            if len(v["rows"]) > 8: F.append("at most 7 rows")
            own = sum(r["piece"] in lib for r in v["rows"]); least = getattr(st, "least", 0)
            if lib and own < least * len(v["rows"]): F.append(f"only {own} of {len(v['rows'])} rows use a library piece: at least {least:.0%} must; the same piece may say another thing through its props")
            return F or rule_faults(inp, [{"id": r["id"], "piece": r["piece"]} for r in v["rows"]], [r for r in st.rules if r["part"] == "choosing"])
    a = ask_json(run, "choose" + tag, model, q, chk); return a
def inputs(run, inp, st, given, cardsof, model="haiku", cardform=3):
    used = {r["piece"]: cardsof[r["piece"]] for r in given}
    q = (HEAD("write the inputs (props) of every piece: the words and numbers it shows.") + rules_text(st.rules, ["inputs"]) + "\nTHE PIECES:\n" + "\n".join(card(i, c, cardform) for i, c in used.items()) + "\n" + store_text(st, "inputs") + f"\nTHE VIDEO NOW: \"{inp['title']}\"\n{sents(inp)}\n"
         + alone_frame([{"id": r["id"], "sentences": r["sentences"], "piece": r["piece"], "shows": r["shows"]} for r in given], "inputs") + "\nGive every row ALL props of its piece, each of the same kind as in the card (text, number, list). Numbers are the script's own; work out nothing it does not say unless the picture needs it.\nAnswer with only JSON: {\"rows\":[{\"id\":\"a\",\"props\":{...}}, ...]}")
    def chk(v):
        if not isinstance(v, dict) or not isinstance(v.get("rows"), list): return ["answer {rows: [...]}"]
        R = merge(given, v["rows"], ["props"]); return row_faults(inp, R, cardsof, ["inputs"]) or rule_faults(inp, [{**r, "from_word": None} for r in R], [r for r in st.rules if r["part"] == "inputs"])
    a = ask_json(run, "inputs", model, q, chk); a["rows"] = merge(given, (a["value"] or {}).get("rows") or [], ["props"]) if isinstance(a["value"], dict) else None; return a
def timing(run, inp, st, given, cardsof, model="haiku"):
    used = {r["piece"]: cardsof[r["piece"]] for r in given}
    q = (HEAD("say on which word every thing comes, changes and leaves.") + rules_text(st.rules, ["timing"]) + "\nTHE PIECES AND THEIR STATES:\n" + "\n".join(card(i, c, 2) for i, c in used.items()) + "\n" + store_text(st, "timing") + f"\nTHE VIDEO NOW: \"{inp['title']}\", every word with its number:\n{numbered(inp)}\n"
         + alone_frame([{k: r[k] for k in ("id", "sentences", "piece", "shows", "props")} for r in given], "timing") + "\nfrom_word = the word on which the thing appears; state_words = [[state number, word on which that state begins], ...], the first on from_word, a state begins on the very word that says it, leave out states this video does not say; to_word = the last word during which it is still there. One word is about 0.35 seconds. Never leave the screen bare for more than 1.5 seconds; the last row stays to the last word."
         + "\nAnswer with only JSON: {\"rows\":[{\"id\":\"a\",\"from_word\":0,\"state_words\":[[0,0],[1,6]],\"to_word\":13}, ...]}")
    bare = [{**r, "x": None, "y": None, "w": None, "h": None} for r in given]
    def chk(v):
        if not isinstance(v, dict) or not isinstance(v.get("rows"), list): return ["answer {rows: [...]}"]
        R = merge(bare, v["rows"], ["from_word", "state_words", "to_word"]); return row_faults(inp, R, cardsof, ["timing"]) or rule_faults(inp, [{**r, "y": None} for r in R], [r for r in st.rules if r["part"] == "timing"])
    a = ask_json(run, "timing", model, q, chk); a["rows"] = merge(given, (a["value"] or {}).get("rows") or [], ["from_word", "state_words", "to_word"]) if isinstance(a["value"], dict) else None; return a
def placing(run, inp, st, given, cardsof, model="haiku"):
    q = (HEAD("say where every thing stands and how big it is.") + rules_text(st.rules, ["placing"]) + "\nTHE FRAME: 1080 wide, 1920 high, y grows downward. x, y = the MIDDLE of the thing's place, w, h = its size (at least 300 each).\nTHE PIECES:\n" + "\n".join(card(r, cardsof[r], 1) for r in {r["piece"] for r in given}) + "\n" + store_text(st, "placing") + f"\nTHE VIDEO NOW: \"{inp['title']}\"\n"
         + alone_frame([{k: r[k] for k in ("id", "piece", "shows")} for r in given], "placing") + "\nAnswer with only JSON: {\"rows\":[{\"id\":\"a\",\"x\":540,\"y\":960,\"w\":900,\"h\":1000}, ...]}")
    def chk(v):
        if not isinstance(v, dict) or not isinstance(v.get("rows"), list): return ["answer {rows: [...]}"]
        R = merge(given, v["rows"], list("xywh")); return row_faults(inp, R, cardsof, ["placing"]) or rule_faults(inp, [{**r, "from_word": None} for r in R], [r for r in st.rules if r["part"] == "placing"])
    a = ask_json(run, "placing", model, q, chk); a["rows"] = merge(given, (a["value"] or {}).get("rows") or [], list("xywh")) if isinstance(a["value"], dict) else None; return a
def approved(n, st):
    """an approved work as the parts need it: rows with their sentences, every card and code"""
    w = work(n); cardsof, codes = {i: x["card"] for i, x in st.lib.items()}, {i: x["code"] for i, x in st.lib.items()}; hist = Store(range(1, int(n) + 1)) if str(n).isdigit() else st
    for i, x in list(hist.lib.items()) + [(p["id"], {"card": p["card"], "code": read(f"{H}/{p['file']}")}) for p in w["pieces"]]:
        if any(r["piece"] == i for r in w["rows"]): cardsof[i], codes[i] = x["card"], x["code"]
    return w, [{**r, "sentences": span(w["input"], r)} for r in w["rows"]], cardsof, codes
def ok_rows(rows): return bool(rows) and all(r.get(f) is not None for r in rows for f in FIELDS)
# ------------------------------------------------ comparison with the approved work
def iou(a, b):
    ax, ay, bx, by = [(r["x"] - r["w"] / 2, r["y"] - r["h"] / 2) for r in (a, b)][0] + [(r["x"] - r["w"] / 2, r["y"] - r["h"] / 2) for r in (a, b)][1]
    o = max(0, min(ax + a["w"], bx + b["w"]) - max(ax, bx)) * max(0, min(ay + a["h"], by + b["h"]) - max(ay, by)); return o / (a["w"] * a["h"] + b["w"] * b["h"] - o)
def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return float(abs(a - b) <= .02 * max(abs(a), abs(b), 1e-9))
    if isinstance(a, str) and isinstance(b, str): A, B = set(re.findall(r"[a-z0-9.,]+", a.lower())), set(re.findall(r"[a-z0-9.,]+", b.lower())); return float(len(A & B) >= .5 * max(len(A), len(B), 1))
    if isinstance(a, list) and isinstance(b, list): return sum(same(x, y) for x, y in zip(a, b)) / max(len(a), len(b), 1)
    return float(a == b)
def agree(part, inp, made, appr, lib):
    """0..1. lib = the ids the store had: a piece the approved work took from later counts as 'new'"""
    name = lambda i: i if i in lib else "new"; B = {r["id"]: r for r in appr}
    if part == "choosing": return sum(name(m["piece"]) == name(B[m["id"]]["piece"]) for m in made) / len(appr)
    if part == "inputs": V = [same(m["props"].get(k), v) for m in made for k, v in B[m["id"]]["props"].items()]; return sum(V) / max(1, len(V))
    if part == "timing":
        V = []
        for m in made:
            b = B[m["id"]]; V += [abs(m["from_word"] - b["from_word"]) <= 2, abs(m["to_word"] - b["to_word"]) <= 2]; S = dict(map(tuple, m["state_words"][1:])); V += [s in S and abs(S[s] - w) <= 2 for s, w in b["state_words"][1:]]
        return sum(V) / len(V)
    if part == "placing": return sum(iou(m, B[m["id"]]) for m in made) / len(appr)
    N = len(words(inp)); hit = 0                                                # whole: share of the words during which the same thing is seen
    for i in range(N):
        on = lambda R: {name(r["piece"]) for r in R if r["from_word"] <= i <= r["to_word"]}; a, b = on(made), on(appr); hit += 1 if a == b else len(a & b) / max(1, len(a | b))
    return hit / N
def timing2(run, inp, st, given, cardsof, model="haiku"):
    """code says from and to (sentences + the bare beat of the approved videos), the worker only on which word each state begins"""
    from codetiming import frame, beat
    fr = frame(inp, [(r["id"], r["sentences"]) for r in given], beat(st)); rows = [{**r, "from_word": fr[r["id"]][0], "to_word": fr[r["id"]][1]} for r in given]; W = words(inp); used = {r["piece"]: cardsof[r["piece"]] for r in given}
    ex = ""
    for w in st.works[-3:]:
        ex += f"\nAPPROVED VIDEO \"{w['input']['title']}\":\n" + "\n".join(json.dumps({"id": r["id"], "piece": r["piece"], "words": " ".join(f"{q['i']}:{q['w']}" for q in words(w["input"])[r["from_word"]:r["to_word"] + 1]), "state_words": r["state_words"]}, ensure_ascii=False) for r in w["rows"]) + "\n"
    q = (HEAD("say on which word every thing changes.") + rules_text([r for r in st.rules if r["from"] != "habit"], ["timing"]) + "\nTHE PIECES AND THEIR STATES:\n" + "\n".join(card(i, c, 2) for i, c in used.items()) + ("\n\nHOW IT WAS DONE IN APPROVED VIDEOS:" + ex if ex else "") + f"\nTHE VIDEO NOW: \"{inp['title']}\". Each row with the words said while it is on the screen, every word with its number:\n"
         + "\n".join(json.dumps({"id": r["id"], "piece": r["piece"], "shows": r["shows"], "props": r["props"], "words": " ".join(f"{q['i']}:{q['w']}" for q in W[r["from_word"]:r["to_word"] + 1])}, ensure_ascii=False) for r in rows)
         + "\n\nstate_words = [[state number, word number], ...]: the first begins on the row's first word; a later state begins on the very word that says it. Leave out states these words do not say. No sums of seconds are needed: the coming and leaving is already set.\nAnswer with only JSON: {\"rows\":[{\"id\":\"a\",\"state_words\":[[0,0],[1,6]]}, ...]}")
    bare = [{**r, "x": None, "y": None, "w": None, "h": None} for r in rows]
    def chk(v):
        if not isinstance(v, dict) or not isinstance(v.get("rows"), list): return ["answer {rows: [...]}"]
        return [f for f in row_faults(inp, merge(bare, v["rows"], ["state_words"]), cardsof, ["timing"]) if "nothing is on" not in f and "screen is bare" not in f]
    a = ask_json(run, "timing2", model, q, chk); a["rows"] = merge(rows, (a["value"] or {}).get("rows") or [], ["state_words"]) if isinstance(a["value"], dict) else None; return a
