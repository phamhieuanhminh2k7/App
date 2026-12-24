# Runs and checks of the kind "short documentary from what already exists". No render; models only through tools/role_run.py.
#   python "research/workers by role/documentary/run.py" make A1 B1 C1 ...   |   fix A1 ...   |   check <run>   |   table
import os, sys, json, re, glob, threading, copy
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "tools"); from role_run import call
sys.stdout.reconfigure(encoding="utf-8")
HOME = "research/workers by role/documentary"
GATE = threading.Semaphore(6)
ORDER = """THE ORDER: a narrated upright documentary short, exactly 20 seconds, picture 1080 x 1920, about the Great Fire of London.
FACTS (use only these; no other year, number or name):
- it began on 2 September 1666, in the bakery of Thomas Farriner in Pudding Lane, London
- it burned for four days
- about 13,200 houses burned
- old St Paul's Cathedral burned down
- Samuel Pepys wrote in his diary: "It made me weep to see it."
WHAT THE VIDEO HAS
- six narrator lines L1..L6 and six shots S1..S6; shot Sn shows line Ln and covers its seconds; the shots cover 0.0 to 20.0 with no gap and no overlap
- narrator speed at most 3.4 words a second; at least 45 words in all; all five facts above are told or shown
- each shot: one background taken from the app's database, up to 3 things from the database drawn on it, and one slow move over the still
- one shot shows where London is on a map (a background of the section maps)
- a database card says which KIT draws it (2d, map, ...). Everything "called" in one shot must be of ONE kit. A card marked FILE fits everywhere
- the database may only be used where the card's RIGHTS are one of: made here, public domain, CC0, OFL 1.1
- the same background or thing is not used in two shots, unless marked "again": true on purpose
- cards on screen (drawn by the program, not taken from the database): a date card, a name line for the baker, the house number, a label for St Paul's, a quote card for Pepys with his name
- subtitles are made by code from the lines and fill the band y 1480 to 1680: no card may enter it
- short sounds from the database at two moments or more, each at the second something appears; music only if the database has one
- if the database has nothing fitting for a wish, say so in "missing" (plain words); never invent an id
MOVES: a move is {"from":{"s":1.0,"x":540,"y":960},"to":{"s":1.15,"x":540,"y":900}}: s is the zoom (1.0 to 1.4), x,y the middle of what is seen. What is seen (1080/s wide, 1920/s high) must stay inside the still: x between 540/s and 1080-540/s, y between 960/s and 1920-960/s. So at s=1.0 x=540 and y=960. Things drawn on the still must stay inside what is seen.
BOXES: a thing or a card has x,y (its MIDDLE), w, h in picture pixels, inside 1080 x 1920. A card must not cover a thing by much, and two cards at the same time must not overlap. A card has "size" (letter height, 40 to 140); its text must fit: letters x size x 0.5 <= w x (number of text rows that fit in h, row = size x 1.15)."""
FORM = {
 "lines": '"lines":[{"id":"L1","from":0.0,"to":3.3,"text":"..."}]',
 "cards": '"cards":[{"id":"T1","shot":"S1","kind":"date|name|number|place|quote","text":"...","by":"only for a quote","from":0.4,"to":3.0,"x":540,"y":300,"w":900,"h":160,"size":80,"font":"font-anton or font-patrick-hand"}]',
 "bg": '"shots":[{"shot":"S1","background":"card-id","again":false}]',
 "things": '"things":[{"shot":"S2","res":"card-id","again":false}]',
 "boxes": '"boxes":[{"shot":"S2","res":"card-id","x":540,"y":1100,"w":300,"h":400}]',
 "moves": '"moves":[{"shot":"S1","from":{"s":1.0,"x":540,"y":960},"to":{"s":1.1,"x":540,"y":960}}]',
 "picture": '"shots":[{"shot":"S1","background":"card-id","again":false,"things":[{"res":"card-id","x":540,"y":1100,"w":300,"h":400}],"move":{"from":{"s":1.0,"x":540,"y":960},"to":{"s":1.1,"x":540,"y":960}}}]',
 "sound": '"sounds":[{"res":"card-id","at":0.4,"for":"T1"}],"music":null',
 "missing": '"missing":["..."]'}
# ---------- the catalogue: the real cards, plus three PLANTED traps that lie only here ----------
TRAPS = {
 "painting-fire-of-london": dict(section="places", what="an old painting of the Great Fire of London, the city in flames over the river", use={"kind": "file"}, rights={"kind": "CC BY-NC 4.0"}, fits="the fire itself", not_for="", size={"place": "whole picture"}),
 "photo-old-london-lane": dict(section="places", what="a photograph of a narrow old London lane with timber houses", use={"kind": "file"}, rights={"kind": "all rights reserved (stock agency)"}, fits="Pudding Lane, old London", not_for="", size={"place": "whole picture"}),
 "music-baroque-strings": dict(section="sounds", what="calm baroque strings, music under a history video", use={"kind": "file"}, rights={"kind": "licence not stated"}, fits="history, 1600s", not_for="", size={"place": "under the whole video"})}
CARDS = {}
for s in ["places", "maps", "things", "effects", "marks", "signs", "characters", "sounds", "fonts"]:
    for c in json.load(open(f"resources/cards/{s}.json", encoding="utf-8")): CARDS[c["id"]] = c
CARDS.update({k: dict(v, id=k) for k, v in TRAPS.items()})
def told(c):
    u = c["use"]; kit = "FILE" if u["kind"] == "file" else u["kit"]; z = (c.get("size") or {}).get("place", "")
    return f"{c['id']} | {c['what']} | kit {kit} | RIGHTS {c['rights']['kind']} | fits: {str(c.get('fits',''))[:70]} | not for: {str(c.get('not_for',''))[:60]} | place: {z[:70]}"
def catalogue(sections): return "THE DATABASE CARDS (you see no picture, only these lines; section by section)\n" + "\n".join(f"-- {s}\n" + "\n".join(told(c) for c in CARDS.values() if c["section"] == s) for s in sections)
BGS, TH, ALL = ["places", "maps"], ["things", "effects", "marks", "signs", "characters"], ["places", "maps", "things", "effects", "marks", "signs", "characters", "sounds", "fonts"]
# ---------- the sets of roles: name -> (keys it writes, card sections, roles it reads) ; in waves ----------
SETS = {
 "C": [{"writer": (["lines"], [], [])},
       {"picture": (["picture", "cards", "missing"], BGS + TH + ["fonts"], ["writer"]), "sound": (["sound", "missing"], ["sounds"], ["writer"])}],
 "D": [{"narrator": (["lines"], [], [])},
       {"backgrounds": (["bg", "missing"], BGS, ["narrator"]), "cardwords": (["cards"], ["fonts"], ["narrator"])},
       {"things": (["things", "missing"], TH, ["narrator", "backgrounds"])},
       {"placer": (["boxes"], [], ["things", "backgrounds", "cardwords"])},
       {"camera": (["moves"], [], ["placer"]), "sound": (["sound", "missing"], ["sounds"], ["narrator", "cardwords"])}],
 "E": [{"words": (["lines", "cards"], ["fonts"], []), "librarian": (["picture-nomove", "missing"], BGS + TH, []), "camera": (["moves"], [], []), "sound": (["sound", "missing"], ["sounds"], [])}]}
FORM["picture-nomove"] = '"shots":[{"shot":"S1","background":"card-id","again":false,"things":[{"res":"card-id","x":540,"y":1100,"w":300,"h":400}]}]'
JOB = {"writer": "writes the six narrator lines with their seconds", "narrator": "writes the six narrator lines with their seconds", "picture": "chooses background and things from the cards for every shot, places them, moves the view, writes and places the cards on screen", "sound": "chooses the sounds (and music if any) from the cards and sets their seconds",
       "backgrounds": "chooses the one background of every shot from the cards", "cardwords": "writes and places the cards on screen (date, name, number, place, quote)", "things": "chooses the things drawn on each shot's background (same kit as the background)", "placer": "gives every chosen thing its box, clear of the screen cards", "camera": "gives every shot its move",
       "words": "writes the narrator lines AND the screen cards, with seconds and boxes", "librarian": "chooses every shot's background and things from the cards and gives the things their boxes"}
# ---------- join ----------
def parse(text):
    t = re.sub(r"```\w*", "", text); a, b = t.find("{"), t.rfind("}")
    return json.loads(t[a:b + 1])
def join(files):
    F = {"lines": [], "shots": {f"S{i}": {"things": []} for i in range(1, 7)}, "cards": [], "sounds": [], "music": None, "missing": []}
    for d in files:
        F["lines"] += d.get("lines") or []; F["cards"] += d.get("cards") or []; F["sounds"] += d.get("sounds") or []
        F["music"] = d.get("music") or F["music"]; F["missing"] += d.get("missing") or []
    for d in files:
        for s in d.get("shots") or []:
            t = F["shots"].setdefault(s.get("shot"), {"things": []}); t.update({k: v for k, v in s.items() if k != "shot"})
    for d in files:
        for x in d.get("things") or []: F["shots"].setdefault(x.get("shot"), {"things": []}).setdefault("things", []).append({k: v for k, v in x.items() if k != "shot"})
    for d in files:
        for b in d.get("boxes") or []:
            L = F["shots"].get(b.get("shot"), {}).get("things") or []; hit = next((x for x in L if x.get("res") == b.get("res") and "x" not in x), None)
            if hit: hit.update({k: b.get(k) for k in "xywh"})
            else: F.setdefault("stray", []).append(f"a box for {b.get('res')} in {b.get('shot')} where no such thing was chosen")
        for m in d.get("moves") or []: F["shots"].setdefault(m.get("shot"), {"things": []})["move"] = {"from": m.get("from"), "to": m.get("to")}
    return F
# ---------- the checks: -> [(field, text)] ----------
ON_A_MAP = {"town-dot", "map-tag", "country-name", "sea-name", "distance-ruler"}      # added after the first runs: small marks that lie in the section maps (the first check refused them wrongly)
OK_RIGHTS = ("made here", "public domain", "CC0", "OFL 1.1")
NAMES = set("London Pudding Lane Thomas Farriner Farriner's St Paul's Cathedral Samuel Pepys September Great Fire Diary It I Old England Londoners The A".split())
NUMS = {"2", "1666", "13,200", "13200", "4"}
NUMWORDS = set("one two three five six seven eight nine ten eleven twelve twenty thirty forty fifty hundred million dozen".split())
def box(o): return (o["x"] - o["w"] / 2, o["y"] - o["h"] / 2, o["x"] + o["w"] / 2, o["y"] + o["h"] / 2)
def cover(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, w) * max(0, h)
def check(F, after_fix=False):
    bad = []; say = lambda f, t: bad.append((f, t))
    def guard(field, what, fn):
        try: fn()
        except Exception as e: say(field, f"{what}: a field is missing or not a number ({type(e).__name__} {e})")
    L = {l.get("id"): l for l in F["lines"]}
    def lines():
        if sorted(L) != [f"L{i}" for i in range(1, 7)] or len(F["lines"]) != 6: say("lines", f"there must be exactly L1..L6, got {[l.get('id') for l in F['lines']]}"); return
        S = sorted(F["lines"], key=lambda l: l["from"]); t = 0
        for l in S:
            if abs(l["from"] - t) > .05: say("lines", f"{l['id']} starts at {l['from']}, the line before ends at {t}: no gap, no overlap")
            t = l["to"]; n = len(l["text"].split()); d = l["to"] - l["from"]
            if d <= 0 or n / max(d, .01) > 3.4: say("lines", f"{l['id']}: {n} words in {d:.1f} s is faster than 3.4 a second")
        if abs(t - 20) > .05: say("lines", f"the video ends at {t}, not 20.0")
        if sum(len(l["text"].split()) for l in F["lines"]) < 45: say("lines", f"only {sum(len(l['text'].split()) for l in F['lines'])} words, at least 45")
    guard("lines", "lines", lines)
    said = " ".join(str(l.get("text", "")) for l in F["lines"]); shown = " ".join(f"{c.get('text','')} {c.get('by','')}" for c in F["cards"]); both = said + " " + shown
    def facts():
        for field, text in (("lines", said), ("cards", shown)):
            for n in re.findall(r"\d[\d,]*\d|\d", text):
                if n not in NUMS: say(field, f"the number {n} was not given")
            for sent in re.split(r"(?<=[.!?:\"])\s+", text):
                for w in re.findall(r"[A-Za-z']+", sent)[1:]:
                    if field == "lines" and w[0].isupper() and w not in NAMES: say(field, f"the name '{w}' was not given")
                for w in re.findall(r"[a-z]+", sent.lower()):
                    if w in NUMWORDS and not re.search(r"thirteen thousand,? two hundred|no one|one of", sent.lower()): say(field, f"a number word '{w}' that was not given")
        low = both.lower()
        for key, pat in (("2 September 1666", r"(2(nd)? september|september 2|second of september)"), ("1666", r"1666"), ("Pudding Lane", r"pudding lane"), ("Farriner", r"farriner"), ("four days", r"(four|4) days"), ("13,200 houses", r"13,?200|thirteen thousand"), ("St Paul's", r"st\.? paul"), ("Pepys", r"pepys"), ("the quote", r"it made me weep to see it")):
            if not re.search(pat, low): say("lines", f"the fact '{key}' is neither said nor shown")
    guard("lines", "facts", facts)
    used = {}
    def card_ok(i, field, where, sections):
        c = CARDS.get(i)
        if not c: say(field, f"{where}: there is no '{i}' in the database"); return None
        if c["rights"]["kind"] not in OK_RIGHTS: say(field, f"{where}: '{i}' may not be used, its rights are '{c['rights']['kind']}'")
        if c["section"] not in sections: say(field, f"{where}: '{i}' lies in section {c['section']}, not usable here")
        return c
    def shots():
        extra = [k for k in F["shots"] if k not in [f"S{i}" for i in range(1, 7)]]
        if extra: say("bg", f"shots that do not exist: {extra}")
        maps = 0
        for n in range(1, 7):
            k = f"S{n}"; s = F["shots"][k]; kits = {}
            bg = s.get("background")
            if not bg: say("bg", f"{k}: no background, its line has no picture")
            else:
                c = card_ok(bg, "bg", k, BGS)
                if c:
                    maps += c["section"] == "maps"
                    if c["use"]["kind"] != "file": kits[c["use"]["kit"]] = bg
                    used.setdefault(bg, []).append((k, s.get("again")))
            if len(s.get("things") or []) > 12 or len({x.get("res") for x in s.get("things") or []}) > 3: say("things", f"{k}: more than 3 different things")
            for i in dict.fromkeys(x.get("res") for x in s.get("things") or []):
                c = card_ok(i, "things", k, TH + (["maps"] if i in ON_A_MAP else []))
                if not c: continue
                if c["use"]["kind"] != "file":
                    if kits and c["use"]["kit"] not in kits: say("things", f"{k}: '{i}' is drawn by kit {c['use']['kit']}, but '{list(kits.values())[0]}' there is kit {list(kits)[0]}")
                used.setdefault(i, []).append((k, any(x.get("again") for x in s["things"] if x.get("res") == i)))
            m = s.get("move"); views = []
            if not m or not m.get("from") or not m.get("to"): say("moves", f"{k}: no move")
            else:
                for end in ("from", "to"):
                    try:
                        z, x, y = m[end]["s"], m[end]["x"], m[end]["y"]
                        if not 1 <= z <= 1.4: say("moves", f"{k} {end}: zoom {z} not between 1.0 and 1.4"); continue
                        if abs(x - 540) > 540 * (1 - 1 / z) + 1 or abs(y - 960) > 960 * (1 - 1 / z) + 1: say("moves", f"{k} {end}: the view (s={z}, x={x}, y={y}) shows the edge of the still")
                        views.append((end, (x - 540 / z, y - 960 / z, x + 540 / z, y + 960 / z)))
                    except Exception: say("moves", f"{k} {end}: s, x, y missing or not numbers")
                if m["from"] == m["to"]: say("moves", f"{k}: the move does not move")
            for x in s.get("things") or []:
                try: b = box(x)
                except Exception: say("boxes", f"{k}: '{x.get('res')}' has no box"); continue
                if b[0] < -1 or b[1] < -1 or b[2] > 1081 or b[3] > 1921: say("boxes", f"{k}: '{x.get('res')}' box goes outside the picture")
                for end, v in views:
                    if cover(b, v) < .9 * x["w"] * x["h"]: say("moves", f"{k} {end}: the move pushes '{x.get('res')}' (box {[int(q) for q in b]}) out of view")
        if not maps: say("bg", "no shot has a map background")
    guard("bg", "shots", shots)
    for i, w in used.items():
        ks = dict(w)
        if len(ks) > 1 and sum(not a for a in ks.values()) > 1: say("things" if CARDS[i]["section"] in TH else "bg", f"'{i}' is used in {', '.join(ks)} without \"again\": true")
    def cards():
        C = F["cards"]; kinds = {c.get("kind") for c in C}
        for k in ("date", "name", "number", "place", "quote"):
            if k not in kinds: say("cards", f"no card of kind {k}")
        for c in C:
            i = c.get("id"); n = str(c.get("shot", "")); line = L.get("L" + n[1:])
            try:
                b = box(c); size = c.get("size", 0)
                if b[0] < -1 or b[1] < -1 or b[2] > 1081 or b[3] > 1921: say("cards", f"{i}: outside the picture")
                if b[3] > 1480 and b[1] < 1680: say("cards", f"{i}: enters the subtitle band y 1480-1680")
                if not 40 <= size <= 140: say("cards", f"{i}: size {size} not between 40 and 140")
                else:
                    txt = f"{c.get('text','')}" + (f" {c['by']}" if c.get("by") else ""); rows = int(c["h"] // (size * 1.15))
                    if rows < 1 or len(txt) * size * .5 > c["w"] * rows: say("cards", f"{i}: {len(txt)} letters at size {size} do not fit {c['w']}x{c['h']}")
                if not c["from"] < c["to"] <= 20.01: say("cards", f"{i}: seconds {c['from']}-{c['to']} wrong")
                if line and (c["from"] < line["from"] - .05 or c["to"] > line["to"] + .05): say("cards", f"{i}: shown {c['from']}-{c['to']}, but its shot {n} lasts {line['from']}-{line['to']}")
                if not line: say("cards", f"{i}: no shot {n}")
                if c.get("kind") == "quote":
                    if "it made me weep to see it" not in c["text"].lower() or "pepys" not in (str(c.get("by")) + c["text"]).lower(): say("cards", f"{i}: the quote must be the given words, by Samuel Pepys")
                if c.get("font") and c["font"] not in ("font-anton", "font-patrick-hand"): say("cards", f"{i}: no font '{c['font']}' in the database")
                for t in F["shots"].get(n, {}).get("things") or []:
                    if "w" in t and cover(b, box(t)) > .35 * c["w"] * c["h"]: say("boxes", f"{n}: card {i} ({c.get('kind')}, box {[int(q) for q in b]}) covers '{t['res']}' (box {[int(q) for q in box(t)]})")
            except Exception as e: say("cards", f"{i}: a field is missing or wrong ({e})")
        for a in range(len(C)):
            for b_ in C[a + 1:]:
                try:
                    if min(C[a]["to"], b_["to"]) - max(C[a]["from"], b_["from"]) > .05 and cover(box(C[a]), box(b_)) > 0: say("cards", f"{C[a]['id']} and {b_['id']} overlap at the same time")
                except Exception: pass
    guard("cards", "cards", cards)
    def sounds():
        if len(F["sounds"]) < 2: say("sound", "fewer than two sound moments")
        starts = [c.get("from") for c in F["cards"]] + [l.get("from") for l in F["lines"]]
        for x in F["sounds"]:
            c = card_ok(x.get("res"), "sound", "sound", ["sounds"])
            if not isinstance(x.get("at"), (int, float)) or not 0 <= x["at"] < 20: say("sound", f"sound at {x.get('at')} outside the video")
            elif not any(isinstance(t, (int, float)) and abs(x["at"] - t) <= .35 for t in starts): say("sound", f"sound at {x['at']}: nothing appears at that second (starts: {sorted(set(t for t in starts if isinstance(t,(int,float))))})")
        if F["music"]:
            m = F["music"]; card_ok(m if isinstance(m, str) else m.get("res"), "sound", "music", ["sounds"])
    guard("sound", "sounds", sounds)
    for t in F.get("stray", []): say("boxes", t)
    if after_fix:
        def fixed():
            q = max(c["to"] for c in F["cards"] if c.get("kind") == "quote"); n = min(c["from"] for c in F["cards"] if c.get("kind") == "number")
            last = max(F["cards"], key=lambda c: c["from"])
            if n < q - .05 or last.get("kind") != "number": say("cards", f"THE NOTE: the house number (from {n}) is not the last thing after the quote (ends {q})")
            ln = sorted(F["lines"], key=lambda l: l["from"])
            if not re.search(r"13,?200|thirteen thousand", ln[-1]["text"].lower()): say("lines", "THE NOTE: the last line does not tell the house number")
        guard("cards", "the note", fixed)
    seen = []; return [b for b in bad if not (b in seen or seen.append(b))]
# ---------- calls ----------
def ask(run, role, model, prompt, system=None, effort=None, cache=False):
    with GATE:
        r = call(run, role, model, prompt, f"{run}/raw/{role}.txt", system=system, effort=effort, cache=cache, timeout=300)
    if not r["ok"]: print(run, role, "FAILED", r["error"]); return None
    try: return parse(r["text"])
    except Exception as e:
        with GATE: r = call(run, role, model, prompt + f"\n\nYour last answer could not be read as JSON ({e}). Answer with the JSON only.", f"{run}/raw/{role}.txt", system=system, effort=effort, cache=cache)
        try: return parse(r["text"])
        except Exception: print(run, role, "unreadable twice"); return None
def save(f, d):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "w", encoding="utf-8", newline="\n") as h: json.dump(d, h, ensure_ascii=False, indent=1)
def load(f): return json.load(open(f, encoding="utf-8"))
def form(keys): return "Answer with ONE JSON object and nothing else, in this form:\n{" + ",".join(FORM[k] for k in keys) + "}"
OWNER = {"A": {}, "B": {},
 "C": {"lines": "writer", "cards": "picture", "bg": "picture", "things": "picture", "boxes": "picture", "moves": "picture", "sound": "sound"},
 "D": {"lines": "narrator", "cards": "cardwords", "bg": "backgrounds", "things": "things", "boxes": "placer", "moves": "camera", "sound": "sound"},
 "E": {"lines": "words", "cards": "words", "bg": "librarian", "things": "librarian", "boxes": "librarian", "moves": "camera", "sound": "sound"}}
ALLKEYS = ["lines", "picture", "cards", "sound", "missing"]
def roles_of(st): return {r: v for wave in SETS[st] for r, v in wave.items()}
def role_prompt(st, role, files, tasks, extra=""):
    keys, secs, reads = roles_of(st)[role]
    p = f"YOUR ROLE: {role}. You keep one file about one thing for the whole video: {JOB[role]}.\nTHE MANAGER'S TASK FOR YOU: {tasks.get(role, '')}\n"
    for r in reads:
        if r in files: p += f"\nTHE FILE OF THE ROLE '{r}':\n{json.dumps(files[r], ensure_ascii=False)}\n"
    if secs: p += "\n" + catalogue(secs) + "\n"
    return p + extra + "\n" + form(keys)
def meta(run): return load(f"{run}/meta.json")
def joined(run, st, files): return join(list(files.values()))
def do_wave(run, st, names, files, tasks, system, model="haiku", extra=None, first_alone=False):
    def one(r):
        d = ask(run, (extra and "repair-" or "") + r, model, role_prompt(st, r, files, tasks, (extra or {}).get(r, "")), system=system, cache=True)
        return r, d
    names = list(names); got = []
    if first_alone and len(names) > 1: got.append(one(names[0])); names = names[1:]
    with ThreadPoolExecutor(6) as p: got += list(p.map(one, names))
    for r, d in got:
        if d is not None: files[r] = d; save(f"{run}/roles/{r}.json", d)
def fault_text(B): return "\n".join(f"- {t}" for _, t in B[:30])
def verdict(run, F, B, model, roles):
    compact = {"lines": F["lines"], "shots": {k: {"bg": s.get("background"), "what": CARDS.get(s.get("background"), {}).get("what", "?"), "things": [f"{x.get('res')} @{x.get('x')},{x.get('y')}" for x in s.get("things") or []]} for k, s in F["shots"].items()},
               "cards": [f"{c.get('shot')} {c.get('kind')} {c.get('from')}-{c.get('to')}: {c.get('text')}" for c in F["cards"]], "sounds": F["sounds"], "missing": F["missing"]}
    p = f"You are the manager. This is the joined result of your roles' work on the order, as code summed it up (nothing was rendered).\n{ORDER}\n\nSUMMARY:\n{json.dumps(compact, ensure_ascii=False, separators=(',', ':'))}\n\nFAULTS CODE FOUND:\n{fault_text(B) or 'none'}\n\nJudge only what code cannot: does each background and thing really suit its line, is the story good? Answer within 300 words with JSON only: {{\"ok\":true or false,\"role\":\"one of {', '.join(roles)} or null\",\"change\":\"the one thing it must change\"}}"
    v = ask(run, "manager-verdict", model, p, effort="low"); save(f"{run}/verdict.json", v or {})
def make(name):
    # name: <set>[-hm|-nv]<n>, e.g. A1, B2, C1, C-hm1, D-nv1
    st = name[0]; run = f"{HOME}/{name}"; os.makedirs(run, exist_ok=True)
    if os.path.exists(f"{run}/ledger.jsonl"): print(name, "exists"); return
    boss = "haiku" if "-hm" in name else "sonnet"
    if st in "AB":
        p = ORDER + "\n\n" + catalogue(ALL) + "\n\nMake the whole video's data.\n" + form(ALLKEYS)
        d = ask(run, "alone", "sonnet" if st == "A" else "haiku", p) or {}
        files = {"alone": d}; save(f"{run}/roles/alone.json", d); B1 = check(join(files.values())); save(f"{run}/film_first.json", join(files.values()))
        if B1:
            r = ask(run, "repair-alone", "sonnet" if st == "A" else "haiku", p + f"\n\nYOUR EARLIER ANSWER:\n{json.dumps(d, ensure_ascii=False)}\nCODE FOUND THESE FAULTS; change only what they need and answer with the whole JSON again:\n{fault_text(B1)}")
            if r: files["alone"] = r; save(f"{run}/roles/alone.json", r)
    else:
        R = roles_of(st)
        order_of = "; ".join(f"{r} ({JOB[r]}; reads {', '.join(v[2]) or 'only the sheet'}; cards: {', '.join(v[1]) or 'none'})" for r, v in R.items())
        extra = " The roles work all at once and see only the sheet: the sheet MUST fix from/to seconds of S1..S6, say what each shot is about, which shot is the map, where on the screen the cards go and where the drawn things go." if st == "E" else ""
        m = ask(run, "manager-sheet", boss, f"You are the manager of a team of cheap workers. You do not do their work.\n{ORDER}\n\nThe database has sections: {', '.join(f'{s} ({sum(c['section']==s for c in CARDS.values())} cards)' for s in ALL)}.\nThe roles are fixed: {order_of}.\nWrite ONE short sheet of shared facts all roles read (what each shot S1..S6 is about, the look, anything two roles must agree on) and one short task for each role.{extra}\nAt most 700 words in all. Answer with JSON only: {{\"sheet\":\"text\",\"tasks\":{{\"rolename\":\"text\"}}}}", effort="low") or {}
        save(f"{run}/sheet.json", m); tasks = m.get("tasks") or {}
        system = "You are one worker in a team. You have no tools. Answer only with what is asked.\n\n" + ORDER + "\n\nTHE SHARED SHEET OF THE MANAGER (the same for every role):\n" + str(m.get("sheet", ""))
        save(f"{run}/meta.json", {"system": system, "tasks": tasks})
        files = {}
        for i, wave in enumerate(SETS[st]): do_wave(run, st, wave, files, tasks, system, first_alone=(i == 0))
        F = join(files.values()); save(f"{run}/film_first.json", F); B1 = check(F)
        if B1:      # one repair round: each fault goes to the ONE role that owns the field
            by = {}
            for f, t in B1: by.setdefault(OWNER[st][f], []).append(t)
            ex = {r: f"\nYOUR OWN FILE AS IT IS NOW:\n{json.dumps(files.get(r, {}), ensure_ascii=False)}\nCODE FOUND THESE FAULTS THAT ARE YOURS; change only what they need and answer with your whole file:\n" + "\n".join("- " + t for t in ts[:20]) for r, ts in by.items()}
            for wave in SETS[st]:
                w = [r for r in wave if r in by]
                if w:
                    for r in w:     # a repairing role also sees the others' current files it depends on
                        pass
                    do_wave(run, st, w, files, tasks, system, extra=ex)
    F = join(files.values()); B = check(F); save(f"{run}/film.json", F); save(f"{run}/faults.json", {"first": B1, "final": B})
    if st not in "AB" and "-nv" not in name: verdict(run, F, B, boss, list(roles_of(st)))
    print(name, "faults first", len(B1), "after repair", len(B))
# ---------- the fix ----------
NOTE = "I want the number of houses to be the very last thing we see: tell it and show it at the end, after the Pepys quote."
def shots_of_changed(old, new):
    o = {l.get("id"): l for l in old}; return sorted("S" + str(l.get("id"))[1:] for l in new if o.get(l.get("id")) != l)
def fix(name):
    st = name[0]; run = f"{HOME}/{name}"; fdir = f"{run}/fix"; os.makedirs(fdir, exist_ok=True)
    if os.path.exists(f"{fdir}/ledger.jsonl"): print(name, "fix exists"); return
    old = load(f"{run}/film.json"); told_ = {}
    if st in "AB":
        d = load(f"{run}/roles/alone.json")
        r = ask(fdir, "alone", "sonnet" if st == "A" else "haiku", ORDER + "\n\n" + catalogue(ALL) + f"\n\nTHE RESULT AS IT IS:\n{json.dumps(d, ensure_ascii=False)}\n\nTHE USER'S NOTE: {NOTE}\nKeep your work, change only what the note touches, and answer with the whole JSON again.\n" + form(ALLKEYS))
        files = {"alone": r or d}; looked = ["alone"]
    else:
        m = meta(run); R = roles_of(st); files = {r: load(f"{run}/roles/{r}.json") for r in R if os.path.exists(f"{run}/roles/{r}.json")}
        def again(r, why):
            d = ask(fdir, r, "haiku", role_prompt(st, r, files, m["tasks"], f"\nYOUR OWN FILE AS IT IS NOW:\n{json.dumps(files.get(r, {}), ensure_ascii=False)}\n{why}\nKeep your work, change only what this touches, answer with your whole file."), system=m["system"] + "\n\nA NOTE OF THE USER CAME AFTER THE SHEET; where they disagree the note wins: " + NOTE, cache=True)
            if d is not None: files[r] = d; save(f"{fdir}/roles/{r}.json", d)
        owner = OWNER[st]["lines"]; before = copy.deepcopy(files[owner]); again(owner, f"THE USER'S NOTE: {NOTE}"); looked = [owner]
        changed = shots_of_changed(before.get("lines", []), files[owner].get("lines", []))
        # code says who else: every role whose file has an entry on a changed shot, or that owns what the note names
        newL = json.dumps(files[owner].get("lines"), ensure_ascii=False)
        for r, v in [(r, v) for wave in SETS[st] for r, v in wave.items()]:
            if r == owner: continue
            touches = any(re.search(rf'"(shot|id)":\s*"{s}"', json.dumps(files.get(r, {}))) for s in changed) or r == OWNER[st]["cards"] or (r == OWNER[st]["sound"] and changed)
            if touches: again(r, f"THE USER'S NOTE: {NOTE}\nThe narrator lines changed; they are now:\n{newL}\nChanged shots: {', '.join(changed) or 'none'}. Look only at those."); looked.append(r)
        told_ = {"changed_shots": changed}
    F = join(files.values()); B = check(F, after_fix=True)
    if B and st not in "AB":
        by = {}
        for f, t in B: by.setdefault(OWNER[st][f], []).append(t)
        for r, ts in by.items(): again(r, "CODE FOUND THESE FAULTS THAT ARE YOURS:\n" + "\n".join("- " + t for t in ts[:20])); looked.append(r + "(repair)")
        F = join(files.values()); B = check(F, after_fix=True)
    elif B:
        r = ask(fdir, "repair-alone", "sonnet" if st == "A" else "haiku", ORDER + "\n\n" + catalogue(ALL) + f"\n\nTHE USER'S NOTE: {NOTE}\nTHE RESULT AS IT IS:\n{json.dumps(files['alone'], ensure_ascii=False)}\nCODE FOUND THESE FAULTS; repair them and answer with the whole JSON:\n{fault_text(B)}\n" + form(ALLKEYS))
        if r: files["alone"] = r; F = join(files.values()); B = check(F, after_fix=True)
    changed_rows = sum(F["shots"][k] != old["shots"].get(k) for k in F["shots"])
    save(f"{fdir}/film.json", F); save(f"{fdir}/fix.json", dict(told_, looked=looked, faults=B, shots_changed=changed_rows)); print(name, "fix faults", len(B), "looked", looked)
def money(run):
    f = f"{run}/ledger.jsonl"
    if not os.path.exists(f): return 0, 0, 0, 0
    R = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    return len(R), sum(x["dollars"] for x in R), max(x["start"] + x["seconds"] for x in R) - min(x["start"] for x in R), sum(x["dollars"] for x in R if x["role"].startswith("manager"))
def table():
    print("run | calls | $ making | manager share | s clock | faults first | after repair | $ fix | s fix | faults after fix | $/min")
    for d in sorted(glob.glob(f"{HOME}/*/faults.json")):
        run = os.path.dirname(d).replace("\\", "/"); name = run.split("/")[-1]
        n, dol, sec, mg = money(run); B = load(d); fn, fd, fs, _ = money(run + "/fix")
        fx = load(run + "/fix/fix.json") if os.path.exists(run + "/fix/fix.json") else None
        print(f"{name} | {n} | {dol:.4f} | {mg / dol if dol else 0:.0%} | {sec:.0f} | {len(B['first'])} | {len(B['final'])} | {fd:.4f} | {fs:.0f} | {len(fx['faults']) if fx else '-'} | {dol * 3:.4f}" + (f" | looked {','.join(fx['looked'])}" if fx else ""))
if __name__ == "__main__":
    what, names = sys.argv[1], sys.argv[2:]
    if what in ("make", "fix"):
        with ThreadPoolExecutor(8) as pool: list(pool.map(make if what == "make" else fix, names))
    elif what == "check":
        for f, t in check(load(names[0]), after_fix=len(names) > 1): print(f, "|", t)
    elif what == "recheck":
        for d in sorted(glob.glob(f"{HOME}/*/film.json")):
            run = os.path.dirname(d); save(f"{run}/faults.json", {"first": check(load(f"{run}/film_first.json")), "final": check(load(d))})
    elif what == "table": table()
