"""Test job: writing the text on screen of a short product story (upright, no voice, only words)."""
import json, math, copy, re
import xml.sax.saxutils as sx

ID = "fresh_lines"
TITLE = "the words on screen of a 24 second product story"
PROPERTIES = {"new": "drawn", "shared": False, "check": "part", "reading": "short"}
PREDICT = {"design": "strongfirst", "why": "New words have to be made and code can only check lengths, numbers and order, not whether a line is good; so a stronger model should write the words, and Haiku can do the plan and the cards."}

FACTS = {
 "F1": "The Halden is a raincoat, sewn by 6 people in a workshop above the harbour of the town of Halden.",
 "F2": "It weighs 310 grams, about as much as a tin of soup.",
 "F3": "It folds into its own pocket; packed, it is 14 centimetres wide.",
 "F4": "No two coats look the same. Buyers cannot pick a colour: they get what the cloth gives.",
 "F5": "Long before anybody cuts it, the cloth has been checked by hand every 100 hours, for years.",
 "F6": "In its earlier life the cloth stood heat of up to 120 degrees, week after week.",
 "F7": "In 2021 the office moved to a building with 40 parking places.",
 "F8": "THE TWIST: the cloth comes from retired hot-air balloons. After about 600 hours in the air a balloon may not fly any more; most were burned or buried.",
 "F9": "One balloon is enough for 240 coats.",
 "F10": "A label inside every coat gives the name of its balloon and the date of the last flight.",
 "F11": "The coat costs 129 euros, and tears are mended free for 10 years.",
 "F12": "The web shop was rebuilt last spring by an agency in Oslo and now loads in 2 seconds.",
 "F13": "The founder, Ingrid Moe, sewed sails before; her dog is called Pim.",
 "F14": "The first 240 coats were gone in 9 days.",
 "F15": "The next balloon is cut on 3 March. The waiting list is open on the workshop's page.",
 "F16": "The paper for the parcels comes from 3 different suppliers."}
TWIST = "F8"
SLOTS = [("hook", 0.0, 2.8), ("line1", 2.8, 5.6), ("line2", 5.6, 8.4), ("line3", 8.4, 11.4), ("line4", 11.4, 14.2), ("line5", 14.2, 17.6), ("line6", 17.6, 20.8), ("closing", 20.8, 24.0)]
IDS = [s[0] for s in SLOTS]
CPS = 15
MAXL = {i: int((b - a) * CPS + 1e-6) for i, a, b in SLOTS}
MINL = {i: math.ceil(MAXL[i] * 0.4) for i in IDS}
KEYS = ["balloon", "hot-air", "hot air", "fly", "flies", "flew", "flown", "flying", "flight", "sky", "skies", "pilot", "basket", "airborne", "altitude", "cloud"]
WORN = ["game changer", "game-changer", "next level", "revolutionary", "say goodbye", "meet the", "introducing", "like never before", "more than just", "not just", "isn't just", "imagine", "what if",
        "secret", "unleash", "elevate", "you won't believe", "ever wondered", "the best part", "but wait", "perfect for", "made with love", "a story", "literally", "sustainable", "unique"]
COLORS = {"cream": ("#f4ead6", "#25303a", "#b23a24"), "sage": ("#c9d6c1", "#22332b", "#8a2f1d"), "sky blue": ("#bcd6e2", "#1f3140", "#9c3420"), "sand": ("#e3cfa6", "#33291c", "#7d2d52"),
          "rust": ("#a8452c", "#fff4e4", "#ffd98a"), "navy": ("#22384f", "#f3ecdd", "#ffc56b"), "pine": ("#2a4a3e", "#f3ecdd", "#ffcf7a"), "plum": ("#5a2f4d", "#f8ecdf", "#ffc98a")}

INPUT = """The video: 24 seconds, upright, no voice. The ONLY words are the ones you write; they stand one after another on calm coloured cards.
Who sees it: people scrolling on a phone who have never heard of this product.

THE FACT SHEET (as the maker sent it; not everything in it matters to somebody who sees the video):
""" + "\n".join(f"{k}: {v}" for k, v in FACTS.items()) + """

THE SLOTS (one line of text for each; letters = every character counts, spaces and full stops too):
""" + "\n".join(f"- {i}: {a:g} to {b:g} s, {MINL[i]} to {MAXL[i]} letters" for i, a, b in SLOTS) + f"""

WORDS THAT GIVE THE TWIST AWAY (also inside longer words): {', '.join(KEYS)}

WORN-OUT PHRASES, never used: {', '.join(WORN)}

CARD COLOURS (code owns the shades; light: cream, sage, sky blue, sand; dark: rust, navy, pine, plum): {', '.join(COLORS)}"""
GOAL = ("Write the words of a short product story: one hook, six lines, one closing line. A stranger should stop at the hook because something about this coat is odd, become more curious line by line, "
        "get the surprise in one clean moment, and know at the end what he can do. Good means: plain spoken words, concrete things instead of praise, each line follows from the one before, "
        "the lines before the twist make sense AGAIN once one knows it, and the twist needs no second reading.")
RULES = [
    "Exactly eight rows in every table, ids hook, line1, line2, line3, line4, line5, line6, closing, in this order.",
    f"Length: at most {CPS} letters for each second of the slot, and at least 40 percent of that; the slots list the two numbers for each row. Every character counts.",
    "plan: every row rests on ONE fact, F1 to F16. The hook rests on the twist, F8. The twist is TOLD in line5 or line6 (that row rests on F8 too). No other fact is used twice.",
    "The row that tells the twist contains the word 'balloon' or 'balloons'. No row before it (the hook too) contains any word from the list of words that give the twist away.",
    "F9 and F10 speak of the balloon, so they can only be used after the row that tells the twist.",
    "Numbers: write them as digits (6, not six). Every number in a line must stand in the fact that this line rests on. At least 2 and at most 5 of the eight rows contain a number.",
    "No worn-out phrase from the list. No exclamation marks, no emoji, no hashtags; at most one row is a question.",
    "No line repeats another: two rows never share more than half of their longer words (words of 4 letters or more).",
    "The word 'coat' or 'raincoat' stands in the hook or in line1. The closing line rests on F11, F14 or F15.",
    "cards: strong is one word (or number) copied exactly from the text of the same row; code colours it. color is one of the eight names, and two cards after each other never have the same colour.",
    "cards: size 44 to 88 px. The text is set in rows of at most 428 px (a letter is 0.58 x size wide, spaces count) and may fill at most 6 rows; the longest word must fit into one row.",
    "(eyes) Facts that mean nothing to a buyer (office, web shop, parcels) stay out. The hook is about the strange past of the cloth without giving it away.",
]
FORM = """{"plan": [{"id": "hook", "fact": "F8", "job": "what this line does to the viewer, 2 to 8 words"}, ... eight rows],
 "lines": [{"id": "hook", "text": "the words on the screen"}, ... eight rows],
 "cards": [{"id": "hook", "strong": "one word of the text", "color": "cream|sage|sky blue|sand|rust|navy|pine|plum", "size": px}, ... eight rows]}
The rows of the three tables join by id. Times are not written: code takes them from the slots."""
EXAMPLE = json.dumps({"plan": [{"id": "hook", "fact": "F4", "job": "makes the bench look odd"}, {"id": "line1", "fact": "F1", "job": "says what it is"}, {"id": "line2", "fact": "F4", "job": "tells the surprise"}],
    "lines": [{"id": "hook", "text": "This bench has heard 900 concerts."}, {"id": "line1", "text": "2 brothers build it in Ghent."}, {"id": "line2", "text": "The wood was the floor of an opera stage."}],
    "cards": [{"id": "hook", "strong": "concerts", "color": "navy", "size": 68}, {"id": "line1", "strong": "Ghent", "color": "cream", "size": 60}, {"id": "line2", "strong": "opera", "color": "rust", "size": 64}]})
LAYERS = [{"name": "plan", "keys": ["plan"], "order": "which fact each row rests on, in which order, and what the row does to the viewer"},
          {"name": "words", "keys": ["lines"], "order": "the eight texts themselves, on the facts of the plan"},
          {"name": "cards", "keys": ["cards"], "order": "for each text the strong word, the card's colour and the size of the letters"}]
STRONG = "words"
PIECES = [{"name": "before the twist", "order": "make only the rows hook, line1, line2, line3 and line4 in all three tables. Use for line1 to line4 only facts from F1 to F6. The twist is told by somebody else in line5. The card of line4 must not be navy"},
          {"name": "from the twist on", "order": "make only the rows line5, line6 and closing in all three tables. line5 tells the twist (F8); line6 and closing use facts from F9 to F16. The card of line5 is navy"}]
_P1 = set(IDS[:5])
def join(parts):
    out = {"plan": [], "lines": [], "cards": []}
    for p in PIECES:
        d = parts.get(p["name"]) if isinstance(parts, dict) else None
        for k in out:
            v = d.get(k) if isinstance(d, dict) else None
            if isinstance(v, list): out[k] += v
    return out

def _rows(r, k):
    v = r.get(k) if isinstance(r, dict) else None
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []
def _num(v):
    if isinstance(v, bool): return None
    try: v = float(v)
    except (TypeError, ValueError): return None
    return v if math.isfinite(v) else None
def _norm(s): return str(s).replace("\u2019", "'").replace("\u2011", "-").lower()
SPELL = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "hundred": 100, "thousand": 1000}
def _numbers(s): return re.findall(r"\d+(?:[.,]\d+)*", str(s))
def _long(s): return {w for w in re.findall(r"[a-z]+", _norm(s)) if len(w) >= 4}
def _keys(s): return [k for k in KEYS if re.search((r"\b" if k in ("fly", "sky") else "") + re.escape(k), _norm(s))]
def _wrap(text, size, wide=428):
    out = [""]; m = max(1, int(wide / (0.58 * size) + 1e-6))
    for w in str(text).split():
        if out[-1] and len(out[-1]) + 1 + len(w) > m: out.append(w)
        else: out[-1] = (out[-1] + " " + w).strip()
    return out, m
def _strip(w): return w.strip(".,;:?!\"'()").lower()

def check(result):
    F = []
    def f(key, t, row=None):
        d = {"key": key, "text": t}
        if row in IDS: d["piece"] = PIECES[0]["name"] if row in _P1 else PIECES[1]["name"]
        F.append(d)
    if not isinstance(result, dict): return [{"key": "lines", "text": "the result is no JSON object"}]
    T = {}
    for k in ("plan", "lines", "cards"):
        got = [str(r.get("id"))[:20] for r in _rows(result, k)]
        if got != IDS:
            miss = [i for i in IDS if i not in got]
            f(k, f"{k} must have the eight rows hook, line1 to line6, closing in this order; " + (f"missing: {', '.join(miss)}" if miss else f"found: {', '.join(got)[:120]}"), miss[0] if miss else None)
        T[k] = {r["id"]: r for r in reversed(_rows(result, k)) if r.get("id") in IDS}
    text = {i: r["text"].strip() for i, r in T["lines"].items() if isinstance(r.get("text"), str)}
    fact = {i: str(r.get("fact")).strip().upper() for i, r in T["plan"].items()}
    for i in IDS:
        if i in T["lines"] and not text.get(i): f("lines", f"{i} has no text", i)
        if i in fact and fact[i] not in FACTS: f("plan", f"{i} rests on '{fact[i][:20]}', allowed is one fact from F1 to F16", i)
        if i in T["plan"] and not str(T["plan"][i].get("job") or "").strip(): f("plan", f"{i} has no job", i)
    for i, s in text.items():
        if s and not MINL[i] <= len(s) <= MAXL[i]: f("lines", f"{i} has {len(s)} letters, allowed are {MINL[i]} to {MAXL[i]}: '{s[:70]}'", i)
    if "hook" in fact and fact["hook"] != TWIST: f("plan", f"the hook rests on {fact['hook'][:20]}, it must rest on the twist, {TWIST}", "hook")
    tw = [i for i in ("line5", "line6") if fact.get(i) == TWIST]
    if len(tw) != 1: f("plan", f"the twist ({TWIST}) must be told in exactly one of line5 and line6; it is planned in {', '.join(tw) or 'neither'}", "line5")
    used = {}
    for i in IDS:
        x = fact.get(i)
        if x in FACTS and x != TWIST:
            if x in used: f("plan", f"{x} is used twice, in {used[x]} and {i}", i)
            used[x] = i
        if x == TWIST and i not in ("hook", "line5", "line6"): f("plan", f"{i} rests on the twist {TWIST}; only the hook and line5 or line6 may", i)
    at = IDS.index(tw[0]) if tw else 6
    if tw and tw[0] in text and "balloon" not in _norm(text[tw[0]]): f("lines", f"{tw[0]} should tell the twist, but the word balloon is missing in '{text[tw[0]][:60]}'", tw[0])
    for i in IDS[:at]:
        k = _keys(text.get(i, ""))
        if k: f("lines", f"{i} gives the twist away before it is told: '{k[0]}'", i)
        if fact.get(i) in ("F9", "F10"): f("plan", f"{i} uses {fact[i]}, which speaks of the balloon, before the twist is told", i)
    if fact.get("closing") in FACTS and fact["closing"] not in ("F11", "F14", "F15"): f("plan", f"the closing line rests on {fact['closing']}, allowed are F11, F14, F15", "closing")
    withn = q = 0
    for i, s in text.items():
        nums = _numbers(s); withn += bool(nums); q += "?" in s; ok = _numbers(FACTS.get(fact.get(i), ""))
        for n in nums:
            if n not in ok: f("lines", f"{i} says the number {n}, but its fact {fact.get(i, '')[:6]} has {('only ' + ', '.join(ok)) if ok else 'no number'}", i)
        for w in re.findall(r"[a-z]+", _norm(s)):
            if w in SPELL: f("lines", f"{i} spells the number '{w}'; numbers are written as digits, and only those of the fact", i); break
        for w in WORN:
            if re.search(r"\b" + re.escape(w) + r"\b", _norm(s)): f("lines", f"{i} uses the worn-out phrase '{w}'", i)
        if "!" in s or "#" in s or any(ord(c) > 0x2190 for c in s): f("lines", f"{i} has an exclamation mark, a hashtag or an emoji", i)
    if len(text) == 8 and not 2 <= withn <= 5: f("lines", f"{withn} of the eight rows contain a number, allowed are 2 to 5")
    if q > 1: f("lines", f"{q} rows are questions, allowed is 1")
    for a in range(8):
        for b in range(a + 1, 8):
            x, y = _long(text.get(IDS[a], "")), _long(text.get(IDS[b], ""))
            if x and y and (len(x & y) > 0.5 * min(len(x), len(y)) and min(len(x), len(y)) > 1 or text[IDS[a]].lower() == text[IDS[b]].lower()): f("lines", f"{IDS[b]} repeats {IDS[a]}: they share {', '.join(sorted(x & y))}", IDS[b])
    if text and not re.search(r"coat", _norm(text.get("hook", "") + " " + text.get("line1", ""))): f("lines", "neither the hook nor line1 says 'coat' or 'raincoat', so nobody knows what this is about", "line1")
    last = None
    for i in IDS:
        c = T["cards"].get(i)
        if not c: last = None; continue
        col, z, s = c.get("color"), _num(c.get("size")), text.get(i, "")
        if not isinstance(col, str) or col not in COLORS: f("cards", f"card {i}: color is '{str(col)[:20]}', allowed are {', '.join(COLORS)}", i)
        elif col == last: f("cards", f"card {i} has the same colour ({col}) as the card before it", i)
        last = col
        w = _strip(str(c.get("strong") or ""))
        if s and (not w or w not in [_strip(x) for x in s.split()]): f("cards", f"card {i}: the strong word '{str(c.get('strong'))[:30]}' is not one word of the text '{s[:60]}'", i)
        if z is None or not 44 <= z <= 88: f("cards", f"card {i}: size is {str(c.get('size'))[:12]}, allowed is 44 to 88", i); continue
        if s:
            rows, m = _wrap(s, z); lw = max(s.split(), key=len)
            if len(lw) > m: f("cards", f"card {i}: at size {z:g} only {m} letters fit into a row, but '{lw[:30]}' has {len(lw)}", i)
            elif len(rows) > 6: f("cards", f"card {i}: at size {z:g} the text needs {len(rows)} rows, allowed are 6", i)
    return F[:12]

# ---------- the small form: patterns that build() fills from parts it owns
HOOKS = {"earlier job": "This raincoat had another job first.", "ask the cloth": "Ask this coat where its cloth has been.", "older": "The cloth of this coat has retired once.", "never worn": "This coat worked for years. Unworn."}
TWISTS = {"plain": "It is cut from retired hot-air balloons.", "what it was": "It was a hot-air balloon until it grew old.", "hours": "600 hours in the air. Then a balloon retires.", "saved": "Most old balloons get burned. These get sewn."}
PARTS = {
 "F1": {"number first": "6 people sew it, above a harbour.", "short and flat": "Sewn above a harbour in Halden.", "two beats": "A harbour. 6 people. This coat."},
 "F2": {"number first": "310 grams. A tin of soup.", "short and flat": "It weighs as much as a tin of soup.", "two beats": "Pick it up. It's a tin of soup."},
 "F3": {"number first": "14 centimetres wide, once it's packed.", "short and flat": "It folds into its own pocket.", "two beats": "Fold it. Now it is its own pocket."},
 "F4": {"number first": "No 2 are alike.", "short and flat": "You can't pick the colour.", "two beats": "Pick a colour? The cloth decides."},
 "F5": {"number first": "Every 100 hours, hands went over it.", "short and flat": "Hands have checked it for years.", "two beats": "Checked by hand. For years."},
 "F6": {"number first": "120 degrees, week after week.", "short and flat": "It has stood worse than rain: heat.", "two beats": "Rain is easy. It stood 120 degrees."},
 "F9": {"number first": "240 coats come out of one balloon.", "short and flat": "One balloon makes a lot of coats.", "two beats": "One balloon. 240 coats."},
 "F10": {"number first": "The label gives its last flight date.", "short and flat": "Your label names the balloon it was.", "two beats": "Look inside: its name, its last flight."},
 "F11": {"number first": "129 euros. Tears mended for 10 years.", "short and flat": "Tear it, and they mend it free.", "two beats": "You tear it. They mend it, 10 years."},
 "F13": {"number first": "Ingrid Moe used to sew sails.", "short and flat": "Its maker used to sew sails.", "two beats": "First sails. Then this."},
 "F14": {"number first": "240 coats, gone in 9 days.", "short and flat": "The first ones were gone in days.", "two beats": "The first 240? Gone in 9 days."},
 "F15": {"number first": "3 March: the next cut. Join the list.", "short and flat": "The waiting list is open.", "two beats": "Next cut: 3 March. The list is open."}}
PARTS["F4"]["number first"] = "No other one looks like yours."
MOODS = {"calm": ["cream", "sage", "sand", "sky blue"], "dark": ["navy", "pine", "plum", "rust"], "light then dark": ["cream", "navy", "sage", "plum"]}
CHOICE_FORM = f"""{{"hook": one of {list(HOOKS)}, "twist": {{"at": "line5|line6", "pattern": one of {list(TWISTS)}}},
 "rows": [{{"id": "line1", "fact": one of {list(PARTS)}, "pattern": "number first|short and flat|two beats"}}, ... one row for each of line1 to line6 except the one of the twist, and one for closing],
 "strong": "the number|the last word|the longest word", "mood": one of {list(MOODS)}, "letters": "medium|big"}}
You only decide which fact stands where and which pattern tells it; code owns the sentences. The patterns:
hook: earlier job = "{HOOKS['earlier job']}"; ask the cloth = "{HOOKS['ask the cloth']}"; older = "{HOOKS['older']}"; never worn = "{HOOKS['never worn']}"
twist: plain = "{TWISTS['plain']}"; what it was = "{TWISTS['what it was']}"; hours = "{TWISTS['hours']}"; saved = "{TWISTS['saved']}"
rows: number first = opens with the number of the fact; short and flat = one plain sentence without drama; two beats = two short pieces, the second turns the first.
""" + "\n".join(f"{k}: " + " / ".join(f'{p} = "{t}"' for p, t in v.items()) for k, v in PARTS.items())
CHOICE_EXAMPLE = json.dumps({"hook": "older", "twist": {"at": "line6", "pattern": "saved"}, "rows": [{"id": "line1", "fact": "F1", "pattern": "short and flat"}, {"id": "line2", "fact": "F3", "pattern": "two beats"}], "strong": "the last word", "mood": "dark", "letters": "medium"})
def build(c):
    def bad(t): raise ValueError(t)
    def pick(v, table, what):
        if not isinstance(v, str) or v not in table: bad(f"{what} is {str(v)[:40]!r}, allowed are: {', '.join(table)}")
        return v
    if not isinstance(c, dict): bad("the choice is no JSON object")
    text = {"hook": HOOKS[pick(c.get("hook"), HOOKS, "hook")]}; tw = c.get("twist") if isinstance(c.get("twist"), dict) else bad("twist is missing")
    at = pick(tw.get("at"), ("line5", "line6"), "twist: at"); text[at] = TWISTS[pick(tw.get("pattern"), TWISTS, "twist: pattern")]
    fact = {"hook": TWIST, at: TWIST}; job = {"hook": "makes the cloth's past look odd", at: "tells the surprise"}; seen = {}
    for r in _rows(c, "rows"):
        i = pick(r.get("id"), [x for x in IDS[1:] if x != at], "a row's id"); k = pick(r.get("fact"), PARTS, f"fact of {i}"); p = pick(r.get("pattern"), PARTS["F1"], f"pattern of {i}")
        if i in fact: bad(f"{i} is there twice")
        if k in seen: bad(f"{k} is used twice, in {seen[k]} and {i}")
        if k in ("F9", "F10") and IDS.index(i) < IDS.index(at): bad(f"{i} uses {k}, which speaks of the balloon, before the twist in {at}")
        if i == "closing" and k not in ("F11", "F14", "F15"): bad(f"the closing line rests on {k}, allowed are F11, F14, F15")
        seen[k] = i; fact[i] = k; job[i] = {"number first": "a number that makes one look", "short and flat": "one plain fact, said drily", "two beats": "turns on its second half"}[p]
        text[i] = next((PARTS[k][x] for x in (p, "short and flat", "two beats", "number first") if MINL[i] <= len(PARTS[k][x]) <= MAXL[i]), None) or bad(f"no pattern of {k} fits the length of {i}")
    miss = [i for i in IDS if i not in fact]
    if miss: bad(f"no row for {', '.join(miss)}")
    st = pick(c.get("strong"), ("the number", "the last word", "the longest word"), "strong"); mood = MOODS[pick(c.get("mood"), MOODS, "mood")]; big = {"medium": 60, "big": 72}[pick(c.get("letters"), ("medium", "big"), "letters")]
    cards = []
    for n, i in enumerate(IDS):
        ws = [w.strip(".,;:?") for w in text[i].split()]; nb = [w for w in ws if w.isdigit()]
        w = nb[0] if st == "the number" and nb else ws[-1] if st == "the last word" else max(ws, key=len)
        if i == at: w = next(x for x in ws if "balloon" in x.lower())
        z = big
        while z > 44 and (len(_wrap(text[i], z)[0]) > 6 or max(map(len, text[i].split())) > _wrap(text[i], z)[1]): z -= 2
        col = mood[n % 4]
        if i == at: col = "rust" if col != "rust" and cards[-1]["color"] != "rust" else col
        if cards and col == cards[-1]["color"]: col = next(x for x in mood if x != col)
        cards.append({"id": i, "strong": w, "color": col, "size": z})
    r = {"plan": [{"id": i, "fact": fact[i], "job": job[i]} for i in IDS], "lines": [{"id": i, "text": text[i]} for i in IDS], "cards": cards}
    f = [x for x in check(r) if x["key"] != "cards"]
    if f: bad(f["text"] if isinstance(f, dict) else "; ".join(x["text"] for x in f[:3]))
    return r

def _get(r, k, i, c): return next((x.get(c) for x in _rows(r, k) if x.get("id") == i), None)
NOTES = [
    {"text": "The letters on the very first card are too big for me, make them a bit smaller.", "may": ["cards[hook].size"],
     "done": lambda b, a: _num(_get(a, "cards", "hook", "size")) is not None and _num(_get(a, "cards", "hook", "size")) <= (_num(_get(b, "cards", "hook", "size")) or 0) - 4},
    {"text": "The last line is too long for me, say it in fewer words.", "may": ["lines[closing].text", "cards[closing].strong", "cards[closing].size"],
     "done": lambda b, a: 0 < len(str(_get(a, "lines", "closing", "text") or "")) <= len(str(_get(b, "lines", "closing", "text") or "")) - 3},
    {"text": "Line 3 leaves me cold. Take another fact from the sheet there.", "may": ["plan[line3]", "lines[line3]", "cards[line3].strong", "cards[line3].size"],
     "done": lambda b, a: _get(a, "plan", "line3", "fact") != _get(b, "plan", "line3", "fact") and _get(a, "lines", "line3", "text") != _get(b, "lines", "line3", "text") and bool(_get(a, "lines", "line3", "text"))},
]
W, H = 540, 960
STILLS = [1.6, 7.2, 13.2, 16.4, 19.6, 22.8]   # hook, line2, line4, line5, line6, closing (all eight stand in text())
def _ease(u): u = max(0, min(1, u)); return 1 - (1 - u) ** 3
def svg(result, t):
    esc = lambda s: sx.escape(str(s), {'"': "&quot;"})
    clean = lambda s: "".join(c for c in str(s) if c.isprintable() and not 0xD800 <= ord(c) <= 0xDFFF and ord(c) not in (0xFFFE, 0xFFFF))
    i, a, b = next((s for s in SLOTS if s[1] <= t < s[2]), SLOTS[-1]); n = IDS.index(i)
    c = next((r for r in _rows(result, "cards") if r.get("id") == i), {}); s = clean(_get(result, "lines", i, "text") or "")
    col = c.get("color") if isinstance(c.get("color"), str) else ""; bg, ink, acc = COLORS.get(col, ("#cccccc", "#333333", "#333333")); z = max(12, min(200, _num(c.get("size")) or 44))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, sans-serif"><defs><radialGradient id="g" cx="35%" cy="25%" r="95%"><stop offset="0" stop-color="#ffffff" stop-opacity=".16"/><stop offset="1" stop-color="#000000" stop-opacity=".12"/></radialGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="{bg}"/><rect width="{W}" height="{H}" fill="url(#g)"/>']
    o.append(f'<path d="M36 36 H504 V924 H36 Z" fill="none" stroke="{ink}" stroke-opacity=".28" stroke-width="2.5" stroke-dasharray="11 8"/>')   # a seam, like on a coat
    rows, m = _wrap(s, z); lh = 1.16 * z; y = 480 - lh * len(rows) / 2 + z * .86; k = 0; strong = _strip(str(c.get("strong") or "")); done = False
    for r in rows:
        sp = []
        for w in r.split():
            u = _ease((t - a - .06 - k * .07) / .3); k += 1; hit = not done and strong and _strip(w) == strong; done = done or hit
            sp.append(f'<tspan fill="{acc if hit else ink}" fill-opacity="{u:.2f}">{esc(w)}</tspan>')
        o.append(f'<text x="56" y="{y:.1f}" font-size="{z:g}" font-weight="700" letter-spacing="{-.01 * z:.2f}">{" ".join(sp)}</text>'); y += lh
    return "".join(o) + "</svg>"
def text(result):
    o = []
    for i, a, b in SLOTS:
        o.append(f"{a:g}-{b:g} s  {i}: {_get(result, 'lines', i, 'text')}   [rests on {_get(result, 'plan', i, 'fact')}; strong word: {_get(result, 'cards', i, 'strong')}; card {_get(result, 'cards', i, 'color')}, {_get(result, 'cards', i, 'size')} px]")
    return "\n".join(o)

_G = [("hook", "F8", "makes the cloth's past look odd", "This raincoat had a dangerous first job.", "dangerous", "navy", 64), ("line1", "F1", "says who makes it", "6 people sew it, above a harbour.", "harbour", "cream", 64),
      ("line2", "F6", "a strange number about the cloth", "They need cloth that stood 120 degrees.", "120", "sand", 64), ("line3", "F5", "makes the past stranger", "Hands checked it every 100 hours, for years.", "years", "sage", 60),
      ("line4", "F4", "last oddity before the answer", "And nobody can choose the colour.", "nobody", "pine", 64), ("line5", "F8", "tells the surprise", "Because every coat was once a hot-air balloon.", "balloon", "rust", 68),
      ("line6", "F10", "makes it personal", "Yours has its last flight on the label.", "last", "sky blue", 64), ("closing", "F15", "what one can do now", "The next one is cut on 3 March. Get in line.", "3", "navy", 62)]
GOOD = {"plan": [{"id": g[0], "fact": g[1], "job": g[2]} for g in _G], "lines": [{"id": g[0], "text": g[3]} for g in _G], "cards": [{"id": g[0], "strong": g[4], "color": g[5], "size": g[6]} for g in _G]}
def _broken(k, i, **v):
    g = copy.deepcopy(GOOD); next(r for r in g[k] if r["id"] == i).update(v); return g
BAD = [(_broken("lines", "line2", text="They need cloth that stood 140 degrees."), "140"), (_broken("lines", "hook", text="This raincoat has been in the sky."), "gives the twist away"),
       (_broken("lines", "line1", text="6 people sew it by hand in a small workshop above a harbour."), "letters, allowed"), (_broken("lines", "line5", text="Because the cloth is really very, very old."), "balloon is missing"),
       (_broken("lines", "line4", text="Meet the coat without a colour chart."), "worn-out"), (_broken("lines", "line6", text="Every coat was a hot-air balloon once."), "repeats"),
       (_broken("cards", "line3", strong="decade"), "strong word"), (_broken("cards", "line5", color="pine"), "same colour"), (_broken("plan", "line3", fact="F9"), "before the twist"), (_broken("cards", "hook", size=88), "fit into a row")]
GOOD_CHOICE = {"hook": "earlier job", "twist": {"at": "line5", "pattern": "plain"}, "rows": [{"id": "line1", "fact": "F1", "pattern": "short and flat"}, {"id": "line2", "fact": "F6", "pattern": "two beats"}, {"id": "line3", "fact": "F5", "pattern": "number first"},
    {"id": "line4", "fact": "F4", "pattern": "short and flat"}, {"id": "line6", "fact": "F9", "pattern": "two beats"}, {"id": "closing", "fact": "F15", "pattern": "two beats"}], "strong": "the number", "mood": "light then dark", "letters": "big"}
