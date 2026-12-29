# THE KIT OF A WORKFLOW (29 December 2026): the finished pieces its agents choose from and fill. What comes back in every video of a kind is built ONCE, when the workflow is made
# (engine/flow_maker.py orders the pieces, a Sonnet each draws one, code runs it, the Sonnet looks at it beside stills of the finished video), and never drawn again.
#   <project>/Code/kit/<date>/kit.json   the way of the kind: windows, captions, music, and every piece with the slots it has
#                            /world.js     the figures, places and colours all pieces share, drawn first and once: WORLD = { figure(K, parent, o), ... }
#                            /<piece>.js   PIECE("<name>", (box, K, o) => t => { ... })      /<piece>.jpg   what it looks like
# It lies beside the project's own code, so it goes with the project when he gives it away. An agent holds its date (its own resource "kit"): an earlier workflow brought back finds its own kit again.
import concurrent.futures, glob, io, json, os, re, threading, time
import places, safe
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.join(HERE, "kinds", "seats"); SIZE = {"upright": (1080, 1920), "short": (1080, 1920), "wide": (1920, 1080)}
SEATS = ("effects", "animation", "side", "words", "code"); DEPTH = {"code": 5, "effects": 30, "animation": 10, "side": 60, "words": 70}; MOST = 24; WORKERS = 4; TRIES = 5
IS = ("text", "number", "choice", "colour", "picture", "place", "yes", "list", "rows"); NAME = re.compile(r"^[a-z][a-z0-9_]{1,30}$")
def text_of(f):
    with open(os.path.join(KIND, f), encoding="utf-8") as h: return h.read()
def folder(project, i, *more): return places.project(project, places.CODE, "kit", i, *more)
def read(project, i): return as_now(safe.read_json(folder(project, i, "kit.json"), {}) or {})
def as_now(k):
    """a kit made before 29 December 2026, evening, called two seats otherwise: stickers and memes, and words where they do not run through the whole video, are one agent now"""
    for p in k.get("pieces") or []:
        if p["seat"] == "stickers" or p["seat"] == "subtitles" and not (k.get("captions") or {}).get("on"): p["seat"] = "side"
        elif p["seat"] == "subtitles": p["seat"] = "words"
    return k
def picture_slots(S): return [n for n, s in S.items() if s["is"] == "picture"] + [n for n, s in S.items() if s["is"] == "rows" and any(q["is"] == "picture" for q in s["of"].values())]
def of_agent(a): return next((x.get("text", "").strip() for x in a.get("fixed") or [] if x["name"] == "kit"), "")
def of_run(run): return next((k for a in run.A.values() if (k := of_agent(a))), "")
def window(k): W = k["windows"][-1]; w, h = SIZE[k["shape"]]; return round(W["w"] * w), round(W["h"] * h)
def room(k, p): return window(k) if p["space"] == "window" else SIZE[k["shape"]]

# ---------- what a slot may hold ----------
def slot_faults(name, s, deep=0):
    if not isinstance(s, dict) or s.get("is") not in IS: return [f"the slot '{name}': 'is' is one of {', '.join(IS)}"]
    bad = [] if str(s.get("what") or "").strip() else [f"the slot '{name}' does not say what it is (what)"]
    if s["is"] == "choice" and not (isinstance(s.get("of"), list) and s["of"]): bad.append(f"the slot '{name}': a choice needs its list (of)")
    if s["is"] == "rows":
        if deep or not isinstance(s.get("of"), dict) or not s["of"]: bad.append(f"the slot '{name}': rows need the slots of one row (of), and no rows in rows")
        else: bad += [x for n, q in s["of"].items() for x in slot_faults(f"{name}.{n}", q, 1)]
    return bad
def told_slot(n, s):
    T = {"text": f"text, at most {s.get('most', 40)} letters", "number": f"number {s.get('from', 0)} to {s.get('to', 100)}", "choice": "one of " + ", ".join(map(str, s.get("of") or [])) if s["is"] == "choice" else "", "colour": "colour as #hex", "picture": "name of a picture or clip of the project, or {need} (what is missing)", "place": "[x, y], shares of its space from 0 to 1", "yes": "true or false",
         "list": f"list of texts, at most {s.get('most', 6)}", "rows": f"list of at most {s.get('most', 8)} " + "{" + "; ".join(told_slot(a, b) for a, b in s["of"].items()) + "}" if s["is"] == "rows" else ""}[s["is"]]
    return f"{n}: {T}" + (", may be left out" if s.get("can_miss") else "") + f" ({s.get('what', '')})"
def told(p): return f"- {p['name']}{'' if p['space'] == 'window' else ', over the whole film'}: {p['about']} WHEN: {p['when']}" + (f" Stands {p['seconds']:g} s as a rule." if p["seat"] != "code" else "") + "".join(f"\n    {told_slot(n, s)}" for n, s in p["slots"].items())
def value_faults(where, n, s, v, have=None):
    bad = lambda t: [f"{where}: '{n}' {t}"]; i = s["is"]
    if v is None: return [] if s.get("can_miss") else bad("is missing")
    if i == "text": return bad("is a text") if not isinstance(v, str) else bad(f"has {len(v)} letters; {s.get('most', 40)} is the most") if len(v) > s.get("most", 40) else []
    if i == "number": return bad("is a number") if isinstance(v, bool) or not isinstance(v, (int, float)) else bad(f"is {v}; it goes from {s.get('from', 0)} to {s.get('to', 100)}") if not s.get("from", 0) <= v <= s.get("to", 100) else []
    if i == "choice": return [] if v in s["of"] else bad(f"is '{v}'; there are: {', '.join(map(str, s['of']))}")
    if i == "colour": return [] if isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v) else bad("is a colour like #22AA88")
    if i == "picture" and isinstance(v, dict): return [] if len(str(v.get("need") or "").split()) >= 2 and have is not None else bad("names a need: {\"need\": \"what is seen, in a few words\", \"kind\": \"clip\" or \"picture\"}")
    if i == "picture": return [] if have is None or v in have else bad(f"is '{v}', which does not lie here" + (f"; there are: {', '.join(list(have)[:40])}" if have else "; no pictures lie here"))
    if i == "place": return [] if isinstance(v, list) and len(v) == 2 and all(isinstance(q, (int, float)) and 0 <= q <= 1 for q in v) else bad("is [x, y], each from 0 to 1")
    if i == "yes": return [] if isinstance(v, bool) else bad("is true or false")
    if not isinstance(v, list): return bad("is a list")
    if len(v) > s.get("most", 6 if i == "list" else 8): return bad(f"has {len(v)} entries; {s.get('most', 6 if i == 'list' else 8)} is the most")
    if i == "list": return [] if all(isinstance(q, str) and len(q) <= s.get("letters", 60) for q in v) else bad(f"holds texts of at most {s.get('letters', 60)} letters")
    return [x for k, q in enumerate(v, 1) for x in (filled_faults(f"{where}, {n} {k}", s["of"], q, have) if isinstance(q, dict) else bad(f"entry {k} is an object"))]
def filled_faults(where, slots, o, have=None): return [f"{where}: there is no slot '{n}'; there are: {', '.join(slots) or 'none'}" for n in o if n not in slots] + [x for n, s in slots.items() for x in value_faults(where, n, s, o.get(n), have)]

# ---------- the way of a kind ----------
def faults(k):
    """what is wrong with the design of a kit, in plain words"""
    import flow_tools_short as T
    bad = []; n = lambda q, a, b: isinstance(q, (int, float)) and not isinstance(q, bool) and a <= q <= b
    if not k.get("windows"): bad.append("windows: at least one, where the picture stands")
    for i, w in enumerate(k.get("windows") or []):
        if not all(n(w.get(q), 0, 1) for q in "xywh") or w["w"] < .05 or w["h"] < .05 or w["x"] + w["w"] > 1.002 or w["y"] + w["h"] > 1.002: bad.append(f"window {i + 1}: x, y, w, h are shares of the film from 0 to 1, and it lies inside")
        if not n(w.get("blur", 0), 0, .2) or not n(w.get("dark", 0), 0, 1) or not n(w.get("round", 0), 0, .2): bad.append(f"window {i + 1}: blur (a share of the film's height) and round go to 0.2, dark to 1")
    c = k.get("captions") or {}
    if c.get("on") and (not n(c.get("words", 4), 1, 12) or not n(c.get("letters", 24), 6, 60)): bad.append("captions: words 1 to 12, letters 6 to 60 at a time")
    m = k.get("music") or {}; bad += [f"there is no music '{x}'" for x in m.get("cards") or [] if x not in T.cards("music")]
    if m.get("cards") and not n(m.get("under", 20), 8, 40): bad.append("music: under is how many dB it lies under the voice, 8 to 40")
    P = k.get("pieces") or []; names = [p.get("name") for p in P]
    if bad: return bad
    if len(P) > MOST: bad.append(f"{len(P)} pieces; {MOST} is the most: some of them are the same piece with other slots")
    for p in P:
        i = str(p.get("name"))
        if not NAME.match(i): bad.append(f"the name '{i}': small letters, numbers and _"); continue
        if names.count(i) > 1: bad.append(f"two pieces are called '{i}'")
        if p.get("seat") not in SEATS: bad.append(f"{i}: its seat is one of {', '.join(SEATS)}"); continue
        if p.get("space") not in ("window", "film"): bad.append(f"{i}: space is window or film")
        if p["seat"] == "animation" and p.get("space") != "window": bad.append(f"{i}: an animation fills the window")
        if p["seat"] == "animation" and any(s.get("is") == "picture" and not s.get("can_miss") for s in (p.get("slots") or {}).values() if isinstance(s, dict)): bad.append(f"{i}: a picture in an animation can_miss: the moment must still stand when nobody finds it")
        for q in ("about", "looks") + (("when",) if p["seat"] != "code" else ()):
            if len(str(p.get(q) or "").split()) < 3: bad.append(f"{i}: '{q}' is missing")
        if not n(p.get("seconds", 2), .2, 30): bad.append(f"{i}: seconds is how long it stands as a rule, 0.2 to 30")
        if p.get("sound") and p["sound"] not in T.cards("sounds"): bad.append(f"{i}: the app has no sound '{p['sound']}'")
        S = p.get("slots") or {}; w = [x for q, s in S.items() for x in slot_faults(q, s)]; bad += [f"{i}: {x}" for x in w]
        if not w and i != "captions":
            for e in ("example", "hard"): bad += filled_faults(f"{i}, its {e}", S, p.get(e) or {})
    for s, q in (k.get("seats") or {}).items():
        if s not in SEATS[:4] or not isinstance(q, dict) or not 0 < len(str(q.get("name") or "")) <= 24 or not isinstance(q.get("does"), list) or not 1 <= len(q["does"]) <= 3 or not all(isinstance(x, str) and 0 < len(x) <= 30 for x in q["does"]): bad.append(f"seats, {s}: one of {', '.join(SEATS[:4])}, with name (at most 24 letters) and does (one to three things, at most 30 letters each)")
    for x in k.get("over") or []:
        if not isinstance(x, list) or sorted(map(str, x)) != ["animation", "effects"]: bad.append("over: [[\"effects\", \"animation\"]] when effects lie on animations in this kind, or the other way round; else leave it out")
    if any(p.get("seat") == "words" for p in P) and not c.get("on") and sum(p.get("seat") == "words" for p in P) < 2 and not (k.get("seats") or {}).get("words"): bad.append("words: one single title is no agent of its own; it belongs to side. The seat words stands where words run through the whole video")
    w = k.get("world")
    if sum(p.get("seat") == "animation" for p in P) > 1 and not w: bad.append("world is missing: several animation pieces need one world that is drawn once (figures, places, light)")
    if w and (len(str(w.get("looks") or "").split()) < 30 or not isinstance(w.get("parts"), list) or not w["parts"] or not all(isinstance(q, dict) and NAME.match(str(q.get("name"))) and len(str(q.get("what") or "").split()) > 3 for q in w["parts"])): bad.append("world: looks (at least 30 words), and parts, each with name and what (what it is and what can be different about it)")
    if "world" in names: bad.append("no piece is called world")
    if c.get("on") and "captions" not in names: bad.append("captions are on, so a piece 'captions' of the seat code is needed")
    if "captions" in names and next(p for p in P if p.get("name") == "captions").get("seat") != "code": bad.append("captions belongs to the seat code: code lays it")
    return bad
def clean(k):
    """the design as it is kept"""
    P = [{"name": p["name"], "seat": p["seat"], "space": p["space"], "about": str(p["about"]).strip(), "when": str(p.get("when") or "").strip(), "looks": str(p["looks"]).strip(), "seconds": float(p.get("seconds") or 2), "slots": p.get("slots") or {}, "example": p.get("example") or {}, "hard": p.get("hard") or {}, "sound": p.get("sound") or "", "behind": bool(p.get("behind")), "seen_at": [round(float(x), 2) for x in p.get("seen_at") or []][:8]} for p in k.get("pieces") or []]
    return {**{x: k.get(x) for x in ("kind", "shape", "told_by", "recording", "person", "side_footage")}, "seats": {s: {"name": str(q["name"]).strip(), "does": [str(x).strip() for x in q["does"]]} for s, q in (k.get("seats") or {}).items()}, "over": k.get("over") or [], "windows": [{q: w.get(q, 0) for q in ("x", "y", "w", "h", "blur", "dark", "round")} for w in k["windows"]], "captions": {"on": False, **(k.get("captions") or {})}, "music": k.get("music") or {}, "world": {"looks": str(k["world"]["looks"]).strip(), "parts": k["world"]["parts"][:8], "seen_at": [round(float(x), 2) for x in k["world"].get("seen_at") or []][:8]} if k.get("world") else None, "pieces": P}

# ---------- building it ----------
def lines_for(k, secs=6.0):
    """words for trying the captions out: of no video"""
    import seats
    W = "This is how the words of a voice stand here, some short and some extraordinarily long.".split(); d = secs / len(W); return seats.caption_lines([[w, round(i * d, 2), round((i + .9) * d, 2)] for i, w in enumerate(W)], k["captions"], {"strong": [5, 12]})
class Build:
    """the pieces of one kit, drawn side by side by Sonnets"""
    def __init__(self, project, i, apart=None, tell=lambda t: None, paid=lambda model, credits: None):
        self.project, self.i, self.apart, self.tell, self.paid = project, i, apart, tell, paid; self.k = read(project, i); self.d = folder(project, i); self.mended = {}; self.state = {n: "waits" for n in [*(["world"] if self.k.get("world") else []), *(p["name"] for p in self.k["pieces"])] if not os.path.isfile(self.js(n))}; self.over, self.done, self.guard, self.why = threading.Event(), threading.Event(), threading.RLock(), {}
    def js(self, n): return os.path.join(self.d, n + ".js")
    def start(self): threading.Thread(target=self.run, daemon=True).start(); return self
    def stop(self): self.over.set()
    def run(self):
        try:
            if "world" in self.state: self.one("world")
            with concurrent.futures.ThreadPoolExecutor(WORKERS) as X: list(X.map(lambda n: self.one(n), [n for n in self.state if n != "world"]))
        finally: self.tell(""); self.done.set()
    def one(self, n, wish=""):
        if self.over.is_set(): return
        p = next((q for q in self.k["pieces"] if q["name"] == n), None) or self.world()
        with self.guard: self.state[n] = "works"; self.tell("Draws " + ", ".join(x for x, s in self.state.items() if s == "works"))
        try: self.draw(p, wish); self.state[n] = "done"; self.why.pop(n, None)
        except Exception as e: self.state[n] = "failed"; self.why[n] = str(e)[:300]; print(f"kit: {n}: {type(e).__name__}: {e}", flush=True)
        with self.guard: now = ", ".join(x for x, s in self.state.items() if s == "works"); self.tell("Draws " + (now or "the pieces") if now or not self.done.is_set() else "")      # a piece that is mended later: nothing is said once it stands
    def world(self):
        """the shared world, tried out like a piece: a sheet that shows its parts"""
        w = self.k["world"]; return {"name": "world", "seat": "animation", "space": "window", "about": "The figures, places and light all pieces share.", "when": "", "looks": w["looks"], "seconds": 3.0, "slots": {}, "example": {}, "hard": {}, "behind": False, "seen_at": w["seen_at"]}
    def ask(self, pics, text, role):
        import watch_reference as W, take_apart as A
        if os.environ.get("FLOW_STAND_IN"): return stand_in(role)
        w = os.path.join(places.STATE, "logs", "kit"); os.makedirs(w, exist_ok=True); t = W.ask("sonnet", pics, text, w, role, tries=2, timeout=420, system=text_of("piece.md")); c = A.last_worth(os.path.join(w, "ledger.jsonl"), role); c and self.paid("sonnet", c * 1000); return t
    def tried(self, p, code, what):
        """runs it alone, filled in the usual way and in the hardest -> (faults, [(picture, its words)])"""
        import seats
        k = self.k; T = [(name, o) for name, o in (("as a rule", p["example"]), ("filled as full as it goes", p["hard"])) if o or name == "as a rule"]; bad, cells = [], []; w = os.path.join(places.STATE, "kit tried", self.i, p["name"]); os.makedirs(w, exist_ok=True); safe.write_text(os.path.join(w, p["name"] + ".js"), code)
        for m, (name, o) in enumerate(T):
            secs = 6.0 if p["name"] == "captions" else p["seconds"]; f = seats.empty(k, secs); o = {"lines": lines_for(k)} if p["name"] == "captions" else o; f["calls"] = [seats.call(p, "try", 0, secs, o)]; seats.stand_ins(w, f, p, o)
            q = [round(secs * x, 2) for x in ((.05, .15, .35, .6, .85, .97) if not m else (.4, .8))]; page = seats.stage(w, f, {**self.shared(p), p["name"]: code}, f"page {m}"); S, said, M = seats.seen(w, f, page, q, f"{what} {m}", [round(secs * x, 2) for x in (.3, .5, .7)])
            bad += [f"{x} ({name})" for x in said[:4]] + [f"{x} ({name})" for x in seats.faults(f, M)]; cells += [(crop(S[t], k, p), f"{name}, {t:.2f} s") for t in q if t in S]
            if not said and not any(M.values()): bad.append(f"nothing with a name (data-name) is on the picture ({name})")
        return bad, cells
    def shared(self, p): t = safe_text(self.js("world")) if self.k.get("world") and p["name"] != "world" else ""; return {"world": t} if t else {}
    def draw(self, p, wish=""):
        import seats
        k = self.k; w, h = room(k, p); refs = [t for t in p["seen_at"]]; pics = []; had = safe_text(self.js(p["name"]))
        if self.apart and refs: import watch_reference as W; pics.append(W.sheet(self.apart.watch, refs, wide=1500, high=1300))
        world = self.shared(p).get("world", "") if p["seat"] in ("animation", "effects") else ""
        if world and (x := picture(self.project, self.i, "world")): from PIL import Image; pics.append(Image.open(x).convert("RGB"))
        order = "\n".join([f"THE PIECE: \"{p['name']}\"", f"What it is: {p['about']}", f"Its space: {w} x {h} points" + ("; the picture of the film lies under it" if p["space"] == "film" or p["seat"] != "animation" else "; it fills all of it, nothing lies under it") + (", and it stands BEHIND the person" if p.get("behind") else ""), f"It stands {p['seconds']:g} seconds as a rule, sometimes half and sometimes twice as long (K.seconds says it).", "HOW IT LOOKS AND MOVES\n" + p["looks"],
            "ITS SLOTS (what o holds)\n" + ("- lines: [{from, to, words: [[word, from, to, strong]]}], seconds of the film; at each moment at most one line stands" if p["name"] == "captions" else "\n".join("- " + told_slot(n, s) for n, s in p["slots"].items()) or "none"), "Filled as a rule: " + json.dumps(p["example"], ensure_ascii=False), "Filled as full as it goes: " + json.dumps(p["hard"], ensure_ascii=False)])
        if p["name"] == "world": order = "\n".join(["THE SHARED WORLD OF A KIT. Every piece of the kit is drawn with it, by others, so that a figure or a place looks the same in all of them.", "HOW IT LOOKS\n" + p["looks"], "ITS PARTS (a function for each)\n" + "\n".join(f"- {q['name']}: {q['what']}" for q in k["world"]["parts"]), f"The space of a piece is {w} x {h} points, but a part takes the size it is told.", text_of("world.md")])
        elif world: order += "\n\nTHE SHARED WORLD (the picture shows it). Figures, places and light come from it and from nowhere else; do not draw your own. Its code is on the page already, do not repeat it:\n```js\n" + world.split("PIECE(")[0].strip() + "\n```"
        head = ("The first picture: stills of a finished video that has such a thing. It shows the manner and the level. Draw the thing of the order, not what is around it, and none of that video's words, names or people.\n\n" if pics else "") + order
        ask = head + (f"\n\nTHE PIECE AS IT IS\n```js\n{had}\n```\n\nIT IS TO BE PUT RIGHT: {wish}\nAnswer with the whole ```js block." if had and wish else "\n\nDraw it. Answer with one ```js block."); a = self.ask(pics, ask, f"piece {p['name']}"); best, looked = None, False
        first = []
        for n in range(TRIES):
            if self.over.is_set(): raise RuntimeError("stopped")
            c = fence(a); bad = wrong(c, p["name"]); cells = []
            if not bad: bad, cells = self.tried(p, c, f"try {n + 1}")
            first = first or bad
            if c and cells and (best is None or len(bad) <= len(best[1])): best = (c, bad, cells)
            if n == TRIES - 1 or looked and not bad: break
            see = [*pics, seats.board(cells)] if cells else pics
            a = self.ask(see, head + f"\n\nTHE PIECE AS YOU WROTE IT\n```js\n{c}\n```\n\n" + (f"Code ran it and found:\n- " + "\n- ".join(bad[:10]) + ("\nThe last picture shows it." if cells else "") + "\n\nMend it. Answer with the whole ```js block." if bad else "It runs. The last picture shows it, filled as a rule and as full as it goes. Is it as good as the order asks, at the level of the finished video? Can everything be read, does nothing stick out, does it come and go as ordered? If it is right, answer only KEEP. Else answer with the whole ```js block, better."), f"look {p['name']}"); looked = looked or not bad
            if not bad and re.fullmatch(r"\W*KEEP\W*", (a or "").strip()): break
        if not best: raise RuntimeError("no code that runs: " + "; ".join(first or bad)[:200])
        safe.write_text(self.js(p["name"]), best[0]); seats.board(best[2]).save(os.path.join(self.d, p["name"] + ".jpg"), quality=86); page_picture(best[2]).save(os.path.join(self.d, p["name"] + "__page.jpg"), quality=88)
        if best[1]: self.why[p["name"]] = "stands, but code still sees: " + "; ".join(best[1][:3])
    def told(self): return "\n".join(f"- {n}: {s}" + (f" ({self.why[n]})" if n in self.why else "") for n, s in self.state.items())
def ready(project, i): k = read(project, i); return [n for n in [*(["world"] if k.get("world") else []), *(p["name"] for p in k.get("pieces") or [])] if not os.path.isfile(folder(project, i, n + ".js"))]
def page_picture(cells):
    """what the owner sees of a piece: four clean stills side by side, without words of the app"""
    from PIL import Image
    L = [c[0] if isinstance(c[0], Image.Image) else Image.open(c[0]).convert("RGB") for c in cells]; L = [L[k] for k in dict.fromkeys(min(k, len(L) - 1) for k in (2, 3, 4, 6))]; h = 480; L = [x.convert("RGB").resize((round(x.width * h / x.height), h)) for x in L]; s = Image.new("RGB", (sum(x.width for x in L) + 8 * (len(L) - 1), h), (24, 25, 28)); at = 0
    for x in L: s.paste(x, (at, 0)); at += x.width + 8
    return s
def shown(project, i, name):
    f = folder(project, i, os.path.basename(str(name)) + "__page.jpg"); return f if NAME.match(str(name)) and os.path.isfile(f) else picture(project, i, name)
def picture(project, i, name):
    f = folder(project, i, os.path.basename(str(name)) + ".jpg"); return f if NAME.match(str(name)) and os.path.isfile(f) else None
def pictures(project, i, seat=None):
    """what the pieces of a seat look like, on sheets for the agent that chooses -> [files]"""
    from PIL import Image, ImageDraw, ImageFont
    k = read(project, i); P = [p for p in k["pieces"] if (seat is None or p["seat"] == seat) and picture(project, i, p["name"])]
    if not P: return []
    to = os.path.join(places.STATE, "kit tried", i); os.makedirs(to, exist_ok=True); out = []; font = ImageFont.truetype("arialbd.ttf", 24)
    for q in range(0, len(P), 6):
        rows = []
        for p in P[q:q + 6]:
            with Image.open(picture(project, i, p["name"])) as im: im = im.convert("RGB"); im.thumbnail((1500, 300))
            r = Image.new("RGB", (1500, im.height + 34), (30, 30, 34)); ImageDraw.Draw(r).text((6, 4), p["name"], font=font, fill=(255, 255, 255)); r.paste(im, (0, 34)); rows.append(r)
        s = Image.new("RGB", (1500, sum(r.height for r in rows))); y = 0
        for r in rows: s.paste(r, (0, y)); y += r.height
        f = os.path.join(to, f"sheet {seat or 'all'} {q // 6 + 1}.jpg"); s.save(f, quality=84); out.append(f)
    return out
def crop(f, k, p):
    """a piece that lives in the window is looked at large: the window alone"""
    from PIL import Image
    im = Image.open(f).convert("RGB")
    if p["space"] != "window": return im
    W = k["windows"][-1]; return im.crop((round(W["x"] * im.width), round(W["y"] * im.height), round((W["x"] + W["w"]) * im.width), round((W["y"] + W["h"]) * im.height)))
def safe_text(f):
    try:
        with open(f, encoding="utf-8") as h: return h.read()
    except OSError: return ""
def fence(a): L = re.findall(r"```(?:js|javascript)?\s*\n(.*?)```", a or "", re.S); return max(L, key=len) if L else ""
def wrong(c, name):
    if name == "world" and "WORLD" not in c: return ["there is no const WORLD = { ... } in it"]
    if "PIECE(" not in c: return ["the answer has no ```js block with a PIECE(...) call"]
    N = re.findall(r"PIECE\(\s*[\"'`]([^\"'`]+)", c); return [f"PIECE is called once, with \"{name}\""] * (N != [name]) + [f"{w} may not be used: every picture follows from t alone" for w in ("Math.random", "setTimeout", "setInterval", "requestAnimationFrame", "Date.now", "performance.now", "fetch(", "XMLHttpRequest", "import(", "@keyframes") if w in c]
def stand_in(role):
    n = role.split(" ", 1)[1]
    return "KEEP" if role.startswith("look") else f"```js\n{'const WORLD = {};' if n == 'world' else ''}\nPIECE(\"{n}\", (box, K, o) => {{ const e = K.el(box, \"left:20%;top:{sum(map(ord, n)) % 8 * 10 + 10}%;font:700 40px Arial;color:#fff\", {{ name: \"{n}\", text: \"{n}\" }}); return t => {{ e.style.opacity = K.part(t, 0, .1); }}; }});\n```"
