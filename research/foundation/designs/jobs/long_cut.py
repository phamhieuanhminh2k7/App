"""A cut of 45 to 60 seconds chosen from 40 minutes of talk. The talk is somebody's recording: its words are READ from cache/longtalk/words.json
(on this PC only, never in git); this file holds sentence numbers and rules, not the text."""
import json, re, os, itertools
ID = "long_cut"; TITLE = "a cut of 45 to 60 seconds chosen from 40 minutes of talk"
PROPERTIES = {"new": "chosen", "shared": False, "check": "part", "reading": "long"}
PREDICT = {"design": "form", "why": "Haiku reads 8,000 words well and picks well; what it gets wrong is the sum of the seconds and the loose first "
           "words, and both are numbers code can work out. Readers side by side should come second: the reading is long, but fits one head."}
SOURCE = "cache/longtalk/words.json"
def _load():
    if not os.path.exists(SOURCE): raise FileNotFoundError(f"{SOURCE} is missing: the transcript of the long talk lies only on the second PC")
    out, cur = [], []
    for part in json.load(open(SOURCE, encoding="utf-8")):
        for w in part["words"]:
            if w["start"] >= 2405: break
            cur.append(w)
            if re.search(r"[.?!][\"']?$", w["word"].strip()): out.append(cur); cur = []
    return {i + 1: (round(c[0]["start"], 1), round(c[-1]["end"], 1), " ".join(w["word"].strip() for w in c)) for i, c in enumerate(out)}
S = _load(); LAST = len(S)
TOPIC = "Why is a simple job at home so hard for a robot? Not the planned steps: the little things that go wrong on the way."
INPUT = f"""THE TALK: the first 40 minutes of a podcast. A host talks with a robotics professor who also runs a robotics company. The transcript was made by a
machine: small mishearings happen, and it does not say who speaks.
WHAT THE USER ASKED FOR: "One short upright video from this talk, 45 to 60 seconds. {TOPIC}"
EVERY SENTENCE: number | start - end in seconds | words. A sentence lasts its end minus its start.
""" + "\n".join(f"{n} | {a} - {b} | {t}" for n, (a, b, t) in S.items())
GOAL = ("Choose the passages of the talk that together make one short video of 45 to 60 seconds for people who never heard of this podcast. It answers the "
        "user's question and nothing else. GOOD means: the first seconds make a stranger stay, then a claim, then a thing one can see before one's eyes, "
        "then the reason or the thought it leaves behind. It must sound like one person making one point, not like scraps; every passage adds something new.")
HANG = "he she it that this these those they so but and or because then also like which".split()
DROP = "so but and or because then also like well yeah okay now right you know i think mean".split()
RULES = [
    f"Only sentences that exist (1 to {LAST}), always whole ones: a passage runs from sentence `from` to sentence `to`, with everything between them. A passage lasts the end second of `to` minus the start second of `from` (skipped words are not taken off).",
    "candidates: 8 to 16 rows, each at most 22 seconds. passages: 4 to 8 rows; every passage lies inside one candidate (the whole candidate or a part of it).",
    "All passages together last 45 to 60 seconds. No sentence is in two passages.",
    "The hook is the passage at place 1, the only one with the role hook. It lasts at most 6 seconds and is understood with nothing before it.",
    "A passage must not BEGIN with a word that hangs on something cut away: " + ", ".join(HANG) + " (also it's, that's, they're). Cut such words off with `skip` (0 to 4 words from the beginning). Only these may be skipped: " + ", ".join(DROP) + ", and `that` straight after `think`. If the first word is a real pronoun (it, they, this, that), take the sentence before it too, or another passage. The one exception: the sentence just before is itself the end of the passage played just before.",
    "Setup before payoff: a sentence that speaks of a thing by a short name (the screw, the little tab, `your two examples`, the Airbnb thing) needs the sentence that first brings that thing in, earlier in the cut or in the same passage.",
    "At least 80% of the time answers the user's question. Nothing from the advertisements in the talk.",
    "The point is there: at least one passage in which a real thing goes wrong in somebody's hands, and at least one that says in general why that makes the job hard.",
    "title: 3 to 9 words, at most 60 letters and signs, with the word robot in it or a word that is heard in the cut. point: one sentence of 8 to 30 words, what the viewer knows afterwards.",
    "order has one row for every passage, places 1, 2, 3 ... without a hole.",
    "(eyes) After the hook the passages follow each other like one thought; the last one ends the video and does not open a new question.",
    "(eyes) Leave out stammering, politeness and technical words a stranger would not know, where the same is said better elsewhere."]
FORM = """{"candidates": [{"id": short name, letters and _, "from": sentence number, "to": sentence number, "score": 1 to 10, how well it answers the user's question for a stranger, "hook": true if it could open the video (at most 6 s, understood alone), else false}],
 "passages": [{"id": short name, "from": sentence number, "to": sentence number, "skip": how many words are cut off its beginning, 0 to 4, "role": "hook" | "claim" | "example" | "reason" | "end"}],
 "order": [{"id": the id of a passage, "place": 1, 2, 3 ...}],
 "title": text, "point": text}"""
EXAMPLE = json.dumps({"candidates": [
    {"id": "dead_starter", "from": 41, "to": 41, "score": 9, "hook": True}, {"id": "warm_shelf", "from": 44, "to": 46, "score": 8, "hook": False},
    {"id": "smell", "from": 52, "to": 53, "score": 7, "hook": False}, {"id": "float_test", "from": 60, "to": 62, "score": 9, "hook": False},
    {"id": "flour_price", "from": 75, "to": 76, "score": 2, "hook": False}, {"id": "grandmother", "from": 88, "to": 90, "score": 6, "hook": False},
    {"id": "cold_night", "from": 101, "to": 102, "score": 8, "hook": False}, {"id": "patience", "from": 130, "to": 130, "score": 8, "hook": True}],
    "passages": [{"id": "dead_starter", "from": 41, "to": 41, "skip": 0, "role": "hook"}, {"id": "warm_shelf", "from": 44, "to": 46, "skip": 1, "role": "claim"},
    {"id": "float_test", "from": 60, "to": 62, "skip": 0, "role": "example"}, {"id": "cold_night", "from": 101, "to": 102, "skip": 2, "role": "reason"},
    {"id": "patience", "from": 130, "to": 130, "skip": 0, "role": "end"}],
    "order": [{"id": "dead_starter", "place": 1}, {"id": "warm_shelf", "place": 2}, {"id": "float_test", "place": 3}, {"id": "cold_night", "place": 4}, {"id": "patience", "place": 5}],
    "title": "Your bread dough is not dead", "point": "A starter that looks dead is usually only cold, and a day on a warm shelf brings it back."})
LAYERS = [{"name": "candidates", "keys": ["candidates"], "order": "Read the whole talk and list the 8 to 16 passages that could be in this video, scored; at least two that could open it."},
          {"name": "choice", "keys": ["passages"], "order": "From the candidates choose the 4 to 8 passages of the cut (a candidate or a part of it), with skip and role; add up their seconds: 45 to 60."},
          {"name": "order and title", "keys": ["order", "title", "point"], "order": "Put the chosen passages in the order in which they are played, hook first, setup before payoff; write the title and the one point."}]
STRONG = "choice"
def _pieces():
    total = sum(len(t.split()) for _, _, t in S.values()); out, n, first = [], 0, 1
    for i, (_, _, t) in S.items():
        n += len(t.split())
        if n >= total * (len(out) + 1) / 4 or i == LAST: out.append((first, i)); first = i + 1
    return out
PIECES = [{"name": f"reader {k + 1}", "order": f"Read only sentences {a} to {b}; three others read the rest. Give only candidates: your 2 to 5 best (score honestly: 1 to 3 if your part hardly speaks "
           "about the question; the scores of all readers are compared), each a whole little thought of at most 22 seconds. Leave passages and order as empty lists. Write title and point as they would fit your best candidate."}
          for k, (a, b) in enumerate(_pieces())]
# ---- what the talk really says (sentence numbers, found by reading it)
ON = set([164, 165, *range(176, 186), 208, 209, 210, 211, 213, 214, 215, 217, *range(221, 225), 227, *range(233, 244), 251, 252, 255, *range(261, 283), 317])
WRONG = {183, 237, 251, 267, 270, 271, 272, 273, 274}
WHY = {165, 176, 181, 208, 215, 217, 235, 241, 242, 243, 262, 265, 268, 275, 280, 281}
ADS = {*range(141, 152), *range(324, 342)}
NEED = {**{n: ({209, 213}, "the two examples (the furniture box and the guest flat)") for n in (214, 215, 216, 217, 222, 223, 224, 227)}, 210: ({209}, "the job that is asked about"), 211: ({209}, "the job that is asked about"),
        **{n: ({237, 251}, "the screw that rolls away") for n in (238, 239, 240, 241, 252, 255)}, 184: ({183}, "the dropped part"), 234: ({233}, "the wrong belief about the hour-long job"),
        **{n: ({266}, "the plastic pack with its film") for n in (267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278)}, 318: ({317}, "the child")}
def _norm(w): return re.sub(r"[^a-z']", "", w.lower())
def _words(n): return S[n][2].split()
def _first(n, skip):
    w = _words(n); return _norm(w[skip]).split("'")[0] if skip < len(w) else ""
def _badskip(n, skip):
    w = [_norm(x) for x in _words(n)[:skip]]
    return next((x for i, x in enumerate(w) if x not in DROP and not (x == "that" and i and w[i - 1] == "think")), None)
def _autoskip(n):
    for k in range(5):
        if k < len(_words(n)) and _first(n, k) not in HANG and _badskip(n, k) is None and not (k and _norm(_words(n)[k]) in DROP and k < 4): return k
    return next((k for k in range(5) if k < len(_words(n)) and _first(n, k) not in HANG and _badskip(n, k) is None), None)
def _len(p): return S[p["to"]][1] - S[p["from"]][0]
def _int(v):
    if isinstance(v, bool): return None
    if isinstance(v, str) and re.fullmatch(r"\s*\d+\s*", v): return int(v)
    return int(v) if isinstance(v, (int, float)) and v == v and abs(v) < 1e9 and v == int(v) else None
def _range(r):
    a, b = _int(r.get("from")), _int(r.get("to"))
    return (a, b) if a in S and b in S and a <= b else None
def _played(result):
    """the passages in playing order as clean rows; what is broken is left out"""
    rows = result.get("passages") if isinstance(result, dict) else None; order = result.get("order") if isinstance(result, dict) else None
    place = {str(o.get("id")): _int(o.get("place")) for o in order if isinstance(o, dict)} if isinstance(order, list) else {}
    out = [{"id": str(r.get("id")), "from": _range(r)[0], "to": _range(r)[1], "skip": max(0, min(_int(r.get("skip")) or 0, 4)), "role": r.get("role")}
           for r in rows if isinstance(r, dict) and _range(r)] if isinstance(rows, list) else []
    return sorted(out, key=lambda p: (place.get(p["id"]) or 99))
def _needs(play):
    """[(row, sentence, what is missing)]"""
    seen, out = set(), []
    for p in play:
        for n in range(p["from"], p["to"] + 1):
            if n in NEED and not (NEED[n][0] & seen): out.append((p["id"], n, NEED[n][1])); break
            seen.add(n)
    return out
def check(result):
    F = []
    def f(key, text): F.append({"key": key, "text": text})
    if not isinstance(result, dict): return [{"key": "passages", "text": "the result is no JSON object"}]
    def table(key):
        v = result.get(key)
        if not isinstance(v, list): f(key, f"{key} is missing or no list"); return []
        good = [r for r in v if isinstance(r, dict) and isinstance(r.get("id"), (str, int)) and str(r.get("id")).strip()]
        if len(good) < len(v): f(key, f"{key}: {len(v) - len(good)} row(s) are no object with an id")
        ids = [str(r["id"]) for r in good]
        for i in sorted({i for i in ids if ids.count(i) > 1}): f(key, f"{key}: the id {i} is used twice")
        return good
    cand, pas, order = table("candidates"), table("passages"), table("order")
    if not 8 <= len(cand) <= 16: f("candidates", f"there are {len(cand)} candidates, allowed are 8 to 16")
    if not 4 <= len(pas) <= 8: f("passages", f"there are {len(pas)} passages, allowed are 4 to 8")
    cr = []
    for r in cand:
        g = _range(r)
        if not g: f("candidates", f"candidate {r['id']}: from {r.get('from')} to {r.get('to')} are not sentences of the talk (1 to {LAST}, from before to)"); continue
        cr.append(g); d = S[g[1]][1] - S[g[0]][0]
        if d > 22.05: f("candidates", f"candidate {r['id']} lasts {d:.1f} s, at most 22 are allowed")
        s = _int(r.get("score"))
        if s is None or not 1 <= s <= 10: f("candidates", f"candidate {r['id']}: score {r.get('score')} is not a whole number from 1 to 10")
    for r in pas:
        g = _range(r)
        if not g: f("passages", f"passage {r['id']}: from {r.get('from')} to {r.get('to')} are not sentences of the talk (1 to {LAST}, from before to)"); continue
        if not any(a <= g[0] and g[1] <= b for a, b in cr): f("passages", f"passage {r['id']} (sentences {g[0]} to {g[1]}) lies in no candidate")
        k = _int(r.get("skip"))
        if k is None or not 0 <= k <= 4: f("passages", f"passage {r['id']}: skip is {r.get('skip')}, allowed are 0 to 4")
        elif k >= len(_words(g[0])): f("passages", f"passage {r['id']}: skip cuts away all of sentence {g[0]}")
        elif _badskip(g[0], k): f("passages", f"passage {r['id']}: skip {k} cuts off the word \"{_badskip(g[0], k)}\", which belongs to the sentence")
        if r.get("role") not in ("hook", "claim", "example", "reason", "end"): f("passages", f"passage {r['id']}: role {r.get('role')} is not hook, claim, example, reason or end")
    ids, places = [str(r["id"]) for r in pas], [_int(r.get("place")) for r in order]
    if sorted(ids) != sorted(str(r["id"]) for r in order): f("order", "order does not name every passage exactly once")
    if sorted(p or 0 for p in places) != list(range(1, len(order) + 1)): f("order", f"the places in order are {places}, they must be 1 to {len(order)} without a hole")
    play = _played(result)
    if play:
        total = sum(map(_len, play)); each = ", ".join(f"{p['id']} {_len(p):.1f}" for p in play)
        if not 44.9 <= total <= 60.1: f("passages", f"the cut lasts {total:.1f} s, it must last 45 to 60 ({each})")
        used = [n for p in play for n in range(p["from"], p["to"] + 1)]; twice = sorted({n for n in used if used.count(n) > 1})
        if twice: f("passages", f"overlap: sentence(s) {twice[:5]} are in two passages")
        h = play[0]
        if h["role"] != "hook" or sum(p["role"] == "hook" for p in play) != 1: f("order", f"the passage at place 1 ({h['id']}) must be the hook, and no other passage")
        if _len(h) > 6.05: f("passages", f"the hook {h['id']} lasts {_len(h):.1f} s, at most 6 are allowed")
        for i, p in enumerate(play):
            w = _first(p["from"], p["skip"])
            if w in HANG and not (i and play[i - 1]["to"] == p["from"] - 1):
                f("passages", f"passage {p['id']} begins with the hanging word \"{w}\" (sentence {p['from']}, skip {p['skip']})")
        for i, n, what in _needs(play)[:3]: f("order" if NEED[n][0] & set(used) else "passages", f"passage {i}: sentence {n} comes before its setup, nobody has heard yet of {what}")
        ad = sorted(set(used) & ADS)
        if ad: f("passages", f"sentence(s) {ad[:4]} are from an advertisement")
        dur = lambda n: S[n][1] - S[n][0]; al = sum(map(dur, used)) or 1; off = [n for n in used if n not in ON]
        share = 1 - sum(map(dur, off)) / al
        if share < 0.795: f("passages", f"only {share * 100:.0f}% of the time is about the user's question, at least 80% must be (not about it: sentences {off[:6]})")
        if not set(used) & WRONG: f("passages", "the point is missing: no passage in which a real thing goes wrong in somebody's hands")
        if not set(used) & WHY: f("passages", "the point is missing: no passage says in general why the little things that go wrong make the job hard")
    t, p = result.get("title"), result.get("point")
    if not isinstance(t, str) or not 3 <= len(t.split()) <= 9 or len(t) > 60: f("title", f"the title must have 3 to 9 words and at most 60 letters, it is {str(t)[:80]!r}")
    elif play:
        said = {_norm(w) for q in play for n in range(q["from"], q["to"] + 1) for w in _words(n)}
        tw = {_norm(w) for w in t.split()}
        if not any(w.startswith("robot") for w in tw) and not any(len(w) > 3 and (w in said or w.rstrip("s") in said) for w in tw): f("title", f"the title {t!r} has neither the word robot nor a word that is heard in the cut")
    if not isinstance(p, str) or not 8 <= len(p.split()) <= 30: f("point", f"point must be one sentence of 8 to 30 words, it has {len(p.split()) if isinstance(p, str) else 0}")
    return F[:12]
def _choose(cands):
    """from scored candidates (clean rows) the best set of 4 to 8 that lasts 45 to 60 s, hook first, the rest in the order of the talk; None if there is none"""
    c = [dict(x, skip=_autoskip(x["from"]), d=_len(x)) for x in cands]; c = [x for x in c if x["skip"] is not None]
    c = sorted(c, key=lambda x: -x["score"])[:14]; best = None
    for h in c:
        if h["d"] > 6.05 or h["from"] in NEED: continue
        rest = [x for x in c if x is not h]
        for k in range(3, 8):
            for some in itertools.combinations(rest, k):
                d = h["d"] + sum(x["d"] for x in some)
                if not 45 <= d <= 60: continue
                allp = [h, *sorted(some, key=lambda x: x["from"])]; used = [n for x in allp for n in range(x["from"], x["to"] + 1)]
                if len(used) != len(set(used)): continue
                v = sum((x["score"] - 5) * x["d"] for x in allp) / d + (1.5 if h["hook"] else 0) + h["score"] * .15 + (.3 if k > 3 else 0)
                if (best is None or v > best[0]) and not _needs(allp): best = (v, allp)
    return best and best[1]
def _assemble(cands, play, title, point):
    roles = ["hook"] + ["claim"] + ["example"] * (len(play) - 3) + ["end"]
    return {"candidates": [{k: x[k] for k in ("id", "from", "to", "score", "hook")} for x in cands],
            "passages": [{"id": x["id"], "from": x["from"], "to": x["to"], "skip": x.get("skip") or 0, "role": r} for x, r in zip(play, roles)],
            "order": [{"id": x["id"], "place": i + 1} for i, x in enumerate(play)], "title": title, "point": point}
def _clean(rows):
    out, seen = [], set()
    for r in rows if isinstance(rows, list) else []:
        g = _range(r) if isinstance(r, dict) else None
        if not g or g in seen: continue
        seen.add(g); i = str(r.get("id") or f"s{g[0]}")
        while i in {x["id"] for x in out}: i += "_2"
        s = _int(r.get("score")); out.append({"id": i, "from": g[0], "to": g[1], "score": min(10, max(1, s or 1)), "hook": r.get("hook") is True})
    return out
def join(parts):
    """The readers only offer; code chooses: the 16 best scored that last at most 22 s, then every set of 4 to 8 that fits 45 to 60 s with a hook of at most 6 s,
    no overlap and setup before payoff; the set with the best score per second wins, the talk's own order is kept after the hook. It does NOT know what is on the topic: that rests on the scores."""
    ps = [p for p in parts.values() if isinstance(p, dict)]
    c = _clean([r for p in ps for r in (p.get("candidates") if isinstance(p.get("candidates"), list) else [])])
    c = sorted([x for x in c if _len(x) <= 22], key=lambda x: -x["score"])[:16]
    top = max(ps, key=lambda p: max([x["score"] for x in _clean(p.get("candidates"))] or [0]), default={})
    play = _choose(c)
    if not play:    # nothing fits: the best four, and check() says what is wrong
        play = [dict(x, skip=_autoskip(x["from"]) or 0) for x in c[:4]]
        play.sort(key=lambda x: (not x["hook"], x["from"]))
    return _assemble(sorted(c, key=lambda x: x["from"]), play, top.get("title"), top.get("point"))
CHOICE_FORM = """{"picks": [{"id": short name, "from": sentence number, "to": sentence number, "score": 1 to 10, how well it answers the user's question for a stranger, "hook": true if it could open the video, else false}], "title": text, "point": text}
Give 8 to 14 picks. A pick is one whole little thought of at most 22 seconds. At least two picks with hook true: each at most 6 seconds and understood alone. Give also the pick that brings a thing in (the first time it is named), not only the one that uses it.
You do NOT add up seconds, cut off first words or set the order: code tries every set of 4 to 8 picks, keeps those of 45 to 60 seconds with the setup before the payoff, takes the one with the best scores, plays the hook first and the rest in the order of the talk."""
CHOICE_EXAMPLE = json.dumps({"picks": [{k: r[k] for k in ("id", "from", "to", "score", "hook")} for r in json.loads(EXAMPLE)["candidates"]], "title": "Your bread dough is not dead",
                             "point": "A starter that looks dead is usually only cold, and a day on a warm shelf brings it back."})
def build(choice):
    picks = choice.get("picks") if isinstance(choice, dict) else None
    if not isinstance(picks, list): raise ValueError("picks is missing or no list")
    for r in picks:
        if not isinstance(r, dict) or not _range(r): raise ValueError(f"the pick {str(r)[:80]} does not name sentences 1 to {LAST} (from before to)")
        if _len(dict(zip(("from", "to"), _range(r)))) > 22.05: raise ValueError(f"the pick {r.get('id')} lasts {_len(dict(zip(('from', 'to'), _range(r)))):.1f} s, at most 22 are allowed")
    c = _clean(picks)
    if not 8 <= len(c) <= 14: raise ValueError(f"there are {len(c)} different picks, allowed are 8 to 14")
    if not any(x["hook"] and _len(x) <= 6.05 for x in c): raise ValueError("no pick with hook true lasts at most 6 seconds")
    play = _choose(c)
    if not play: raise ValueError("no set of 4 to 8 picks lasts 45 to 60 seconds with a hook of at most 6 seconds, no overlap and the setup before the payoff; seconds of the picks: "
                                  + ", ".join(f"{x['id']} {_len(x):.1f}" + ("" if _autoskip(x["from"]) is not None else " (begins with a hanging word)") for x in c))
    return _assemble(c, play, choice.get("title"), choice.get("point"))
def _cut(r): return [(p["from"], p["to"]) for p in _played(r)]
def _secs(p): return S[p[1]][1] - S[p[0]][0]
NOTES = [
    {"text": "The opening is too slow for me. Open with something shorter.", "may": ["passages", "order", "candidates"],
     "done": lambda a, b: bool(_cut(a) and _cut(b)) and _secs(_cut(b)[0]) < _secs(_cut(a)[0]) - 0.2},
    {"text": "I want the word home in the title.", "may": ["title"],
     "done": lambda a, b: a.get("title") != b.get("title") and "home" in re.findall(r"[a-z]+", str(b.get("title")).lower())},
    {"text": "I don't like how it ends. Take the last passage out and end with something else.", "may": ["passages", "order", "candidates"],
     "done": lambda a, b: bool(_cut(a) and _cut(b)) and not any(x <= _cut(a)[-1][1] and y >= _cut(a)[-1][0] for x, y in _cut(b))}]
W, H = 540, 960
STILLS = [0.5, 8, 16, 26, 38, 48]
def svg(result, t): return None
def text(result):
    play = _played(result if isinstance(result, dict) else {}); at, out = 0, [f"TITLE: {result.get('title')}", f"THE POINT: {result.get('point')}", f"LENGTH: {sum(map(_len, play)):.1f} s", ""]
    for p in play:
        w = " ".join(S[n][2] for n in range(p["from"], p["to"] + 1)).split()[p["skip"]:]
        out.append(f"[{at:.0f} s, {p['role']}] " + " ".join(w)); at += _len(p)
    return "\n".join(out)
def _c(i, a, b, s, h=False): return {"id": i, "from": a, "to": b, "score": s, "hook": h}
_CANDS = [_c("child", 317, 317, 8, True), _c("skills", 235, 237, 10), _c("couch", 239, 240, 8), _c("pack", 266, 266, 9), _c("tab_breaks", 272, 272, 8), _c("knife", 274, 274, 8),
          _c("never_clean", 265, 265, 8, True), _c("easier", 213, 215, 7), _c("common_sense", 183, 183, 7), _c("no_words", 280, 281, 6)]
_POINT = "A robot can learn the steps of a job, but a home is full of small surprises that no list of steps covers."
GOOD = {"candidates": _CANDS, "passages": [{"id": i, "from": a, "to": b, "skip": k, "role": r} for i, a, b, k, r in (
    ("child", 317, 317, 0, "hook"), ("skills", 235, 237, 0, "claim"), ("couch", 239, 240, 0, "example"), ("pack", 266, 266, 0, "example"),
    ("tab_breaks", 272, 272, 0, "example"), ("knife", 274, 274, 1, "example"), ("never_clean", 265, 265, 0, "end"))],
    "order": [{"id": i, "place": n + 1} for n, i in enumerate("child skills couch pack tab_breaks knife never_clean".split())],
    "title": "The tiny screw that beats every robot", "point": _POINT}
def _bad(fn):
    g = json.loads(json.dumps(GOOD)); fn(g); return g
def _swap(g, a, b):
    o = {r["id"]: r for r in g["order"]}; o[a]["place"], o[b]["place"] = o[b]["place"], o[a]["place"]
BAD = [(_bad(lambda g: g["passages"][1].update({"from": 900, "to": 901})), "not sentences"),
       (_bad(lambda g: g["passages"].pop(3)), "it must last"),
       (_bad(lambda g: g["passages"][5].update(skip=0)), "hanging"),
       (_bad(lambda g: _swap(g, "pack", "tab_breaks")), "setup"),
       (_bad(lambda g: g["passages"][6].update({"from": 239, "to": 239})), "overlap"),
       (_bad(lambda g: _swap(g, "child", "skills")), "hook"),
       (_bad(lambda g: (g["candidates"].append(_c("ad", 145, 146, 1)), g["passages"][6].update({"from": 145, "to": 146}))), "advertisement"),
       (_bad(lambda g: (g["candidates"].append(_c("cats", 307, 309, 5)), g["passages"][3].update({"from": 307, "to": 309}))), "80%"),
       (_bad(lambda g: g.update(title="Robots")), "title")]
GOOD_CHOICE = {"picks": _CANDS, "title": "The tiny screw that beats every robot", "point": _POINT}
