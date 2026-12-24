"""test job: captions for one minute of talk (chosen, not shared, code checks all, short)"""
import json, math
from xml.sax.saxutils import escape
ID = "captions"; TITLE = "captions for one minute of talk"
PROPERTIES = {"new": "chosen", "shared": False, "check": "all", "reading": "short"}
PREDICT = {"design": "tries", "why": "nothing is drawn, the pieces do not collide and code can check every rule, so a cheap worker that gets its faults back should end right for the least money"}
# ---- the talk: words, the pause after a word in [seconds]; seconds worked out from the letters (no recording exists)
_TALK = """My sister Ana Ruiz runs a small bakery in New York. [0.8] Last spring her big oven broke on a Friday night. [0.45]
The repair man wanted 900 dollars. [0.7] She had 200 orders for Saturday morning. [0.9] So she did something strange. [0.35]
She walked next door, [0.65] to the pizza place, [0.2] and asked for their oven. [0.75] They close at 11. [0.3] She starts at 4. [0.5]
The heat is still in the stone. [0.8] For three weeks she baked 60 loaves a night in a pizza oven. [0.5]
And people came back asking for more. [0.35] What did you do to the bread? [0.95] Nothing. [0.85] It was the stone. [0.35]
It holds heat longer than steel, [0.25] so the crust gets thicker. [0.7] She never fixed the old oven. [0.4]
She sold it for 400 dollars, [0.25] and now she pays the pizza place 50 dollars a week. [0.8] My point is simple. [0.4]
Before you buy the tool, [0.7] look at who is not using theirs."""
_SAY = {"900": 11, "200": 10, "11": 6, "4": 4, "60": 5, "400": 11, "50": 5}
WORDS = []; _t = 0.3
for _w in _TALK.split():
    if _w[0] == "[": _t += float(_w[1:-1]) - 0.03; continue
    _c = _w.strip(".,?"); _d = 0.09 + 0.045 * _SAY.get(_c, len(_c))
    WORDS.append((_w, round(_t, 2), round(_t + _d, 2))); _t += _d + 0.03
N = len(WORDS); LENGTH = round(WORDS[-1][2] + 0.8, 2)
def _w(n): return WORDS[n - 1][0]
def _s(n): return WORDS[n - 1][1]
def _e(n): return WORDS[n - 1][2]
def _bare(n): return _w(n).strip(".,?!").lower()
SENT = {n for n in range(1, N + 1) if _w(n)[-1] in ".?!"}
LONG = {n for n in range(1, N) if _s(n + 1) - _e(n) > 0.6}
def _find(phrase, nth=1):
    p = phrase.lower().split()
    for n in range(1, N - len(p) + 2):
        if [_bare(n + i) for i in range(len(p))] == p:
            nth -= 1
            if not nth: return n
    raise KeyError(phrase)
_TIES = ["Ana Ruiz", "New York", "Friday night", "900 dollars", "200 orders", "pizza place", "three weeks", "60 loaves", "pizza oven", "400 dollars", "50 dollars"]
TIES = {_find(p) for p in _TIES} | {_find("pizza place", 2)}          # n and n+1 belong together
NOEND = "a an the of to and but or so in on at for from with my her their than who".split()
LITTLE = NOEND + "it is was she they you do did what had not i".split()
KINDS = {"fact": "#FFD33D", "good": "#5BE08A", "bad": "#FF6B5E"}
def _len(a, b): return sum(len(_w(n)) for n in range(a, b + 1)) + b - a
FACTOR = {"normal": 0.55, "upper": 0.68}
def _off(rows, i):      # when chunk i leaves (rows sorted: (a, b))
    a, b = rows[i]; t = _e(b) + 0.5
    return min(t, _s(rows[i + 1][0])) if i + 1 < len(rows) else t

INPUT = ("A person talks to the camera, upright short of %.0f seconds. The talk, every word with its number and the second it begins; "
  "a long pause (over 0.6 s) is marked ||.\n" % LENGTH
  + " ".join(f"{n}:{_w(n)}@{_s(n):.2f}" + (" ||" if n in LONG else "") + ("\n" if n in SENT else "") for n in range(1, N + 1))
  + f"\nThe last word ends at {_e(N):.2f}.\nWords that belong together (numbers of the pair): " + ", ".join(f"{n}+{n+1} {_w(n).strip('.,')} {_w(n+1).strip('.,')}" for n in sorted(TIES))
  + ".\nThe picture is 540 wide and 960 high. The speaker's face ends at y 590; the phone's own buttons begin at y 830.")
GOAL = ("Make the captions of this talk for people who watch without sound. Each caption is a short run of words that is read in one glance and "
  "shows ONE beat of the story. Good captions break where the voice breathes, never give the surprise away early, and colour only the words "
  "that carry the story, so that somebody who reads only the coloured words still gets it.")
RULES = [
 "Every spoken word is in exactly one chunk, in order: the first chunk begins at word 1, each next one begins at the word after the last, the final one ends at word %d." % N,
 "A chunk has 1 to 5 words. It never runs over the end of a sentence (. or ?) and never over a long pause (||): the next word starts a new chunk.",
 "A chunk is seen from the start of its first word until the next chunk begins, but at most 0.5 s after its last word ends. It must be seen at least 0.7 s, so very short words need company.",
 "A line has at most 24 letters, counting spaces and marks. A chunk is one line, or two lines when `after` names the last word of the upper line. More than 24 letters needs a break.",
 "No chunk and no upper line ends on one of these words: " + ", ".join(NOEND) + ". (Only allowed when the sentence ends there.)",
 "Words that belong together (the pairs in the input) stay in the same chunk and on the same line.",
 "Coloured words: one word at most in a chunk, in 25% to 40% of all chunks, never in three chunks one after the other.",
 "Never colour a little word: " + ", ".join(LITTLE) + ".",
 "The point of the talk is the stone: the word \"stone\" (%d or %d) is coloured at least once." % (_find("stone"), _find("stone", 2)),
 "The captions stand under the face and above the buttons: y (the middle of the block) from 640 to 780. Size 28 to 56. The longest line must fit: letters x 0.55 x size (case normal) or letters x 0.68 x size (case upper) is at most 492.",
 "(eyes) A surprise or an answer stands in a chunk of its own, not together with the words that lead to it.",
]
FORM = """One JSON object with four tables:
"chunks": [{"id": "c1", "from": first word number, "to": last word number}, ...]   every caption in order; ids are free but unique
"breaks": [{"id": "c1", "after": word number}, ...]   only chunks with two lines; id = the chunk; after = the last word of the upper line (from <= after < to)
"emphasis": [{"id": "c1", "word": word number, "kind": "fact"|"good"|"bad"}, ...]   only chunks with a coloured word; id = the chunk; fact = yellow, good = green, bad = red
"style": [{"id": "captions", "size": letter size in pixels, "y": middle of the caption block in pixels from the top, "case": "normal"|"upper"}]   exactly this one row"""
EXAMPLE = json.dumps({"chunks": [{"id": "c1", "from": 1, "to": 4}, {"id": "c2", "from": 5, "to": 9}, {"id": "c3", "from": 10, "to": 10}],
  "breaks": [{"id": "c2", "after": 7}], "emphasis": [{"id": "c3", "word": 10, "kind": "bad"}],
  "style": [{"id": "captions", "size": 36, "y": 700, "case": "normal"}]})
LAYERS = [{"name": "chunks", "keys": ["chunks"], "order": "where every caption begins and ends"},
          {"name": "lines", "keys": ["breaks", "style"], "order": "where a caption breaks into two lines, and the size, place and case of all captions"},
          {"name": "colour", "keys": ["emphasis"], "order": "which words are coloured, and how"}]
STRONG = "chunks"
_HALF = _find("the stone") + 1
PIECES = [{"name": "first half", "order": f"make only the captions for words 1 to {_HALF}; ids a1, a2, ... ; keep the 25% to 40% of colour within your part; style: size 36, y 700, case normal"},
          {"name": "second half", "order": f"make only the captions for words {_HALF+1} to {N}; ids b1, b2, ... ; keep the 25% to 40% of colour within your part; style: size 36, y 700, case normal"}]
def join(parts):
    ps = [p for p in parts.values() if isinstance(p, dict)]
    out = {k: [r for p in ps for r in (p.get(k) if isinstance(p.get(k), list) else [])] for k in ("chunks", "breaks", "emphasis")}
    out["style"] = next((p["style"] for p in ps if p.get("style")), []); return out

CHOICE_FORM = """One JSON object. Code cuts the captions, breaks the lines and fits the size; you only decide what matters:
"alone": [{"from": word number, "to": word number}, ...]   0 to 12 runs of 1 to 5 words that must be a caption of their own (surprises, answers, the point)
"colour": [{"word": word number, "kind": "fact"|"good"|"bad"}, ...]   14 to 20 words, the most important first (fact yellow, good green, bad red); code takes as many as the rules allow
"length": "short"|"medium"|"long"   how many words a caption holds, about 3, 4 or 5
"place": "high"|"middle"|"low"
"size": "small"|"medium"|"big"
"case": "normal"|"upper\""""
CHOICE_EXAMPLE = json.dumps({"alone": [{"from": 10, "to": 10}], "colour": [{"word": 10, "kind": "bad"}, {"word": 3, "kind": "fact"}], "length": "medium", "place": "middle", "size": "medium", "case": "normal"})

def _num(v):
    if isinstance(v, bool): return None
    try: f = float(v)
    except (TypeError, ValueError): return None
    return f if math.isfinite(f) else None
def _int(v):
    f = _num(v); return int(f) if f is not None and f == int(f) else None
def _break(a, b, limit=24):
    """best word to break after; None = one line; False = impossible"""
    if _len(a, b) <= limit: return None
    ok = [m for m in range(a, b) if _bare(m) not in NOEND and m not in TIES and _len(a, m) <= limit and _len(m + 1, b) <= limit]
    return min(ok, key=lambda m: (abs(_len(a, m) - _len(m + 1, b)) - (4 if _w(m)[-1] == "," else 0))) if ok else False
def build(choice):
    if not isinstance(choice, dict): raise ValueError("the choice must be one JSON object")
    pick = lambda k, d: d[choice[k]] if isinstance(choice.get(k), str) and choice[k] in d else (_ for _ in ()).throw(ValueError(f'"{k}" must be one of ' + ", ".join(d)))
    want = pick("length", {"short": 3, "medium": 4, "long": 5}); y = pick("place", {"high": 660, "middle": 705, "low": 755})
    size = pick("size", {"small": 30, "medium": 36, "big": 44}); case = pick("case", {"normal": "normal", "upper": "upper"})
    cuts = set(SENT | LONG); inside = set()
    if not isinstance(choice.get("alone", []), list) or not isinstance(choice.get("colour"), list): raise ValueError('"alone" and "colour" must be lists')
    for r in choice.get("alone", []):
        a, b = (_int(r.get("from")), _int(r.get("to"))) if isinstance(r, dict) else (None, None)
        if a is None or b is None or not 1 <= a <= b <= N: raise ValueError(f"alone: {str(r)[:60]} is no run of words from 1 to {N}")
        if b - a > 4: raise ValueError(f"alone: words {a} to {b} are more than 5")
        if any(m in cuts for m in range(a, b)): raise ValueError(f"alone: words {a} to {b} run over the end of a sentence or a long pause")
        for m in (a - 1, b):
            if 0 < m < N: 
                if m in TIES: raise ValueError(f"alone: words {a} to {b} tear the pair {m}+{m+1} apart")
                if _bare(m) in NOEND and m not in SENT: raise ValueError(f'alone: words {a} to {b} would leave a caption ending on the little word "{_w(m)}" (word {m}); begin the run at that word or end it elsewhere')
                cuts.add(m)
        inside |= set(range(a, b))
    if inside & cuts: raise ValueError("alone: two runs overlap")
    best = {0: (0, None)}
    for b in range(1, N + 1):
        if b < N and (b in inside or b in TIES or (_bare(b) in NOEND and b not in SENT)): continue
        for a in range(max(1, b - 4), b + 1):
            if a - 1 not in best or any(m in cuts for m in range(a, b)) or _break(a, b) is False: continue
            seen = min(_e(b) + .5, _s(b + 1) if b < N else 1e9) - _s(a)
            if seen < 0.7: continue
            c = best[a - 1][0] + (b - a + 1 - want) ** 2 + (0 if b in SENT | LONG or _w(b)[-1] == "," else 1.2) + (1 if _len(a, b) > 24 else 0)
            if b not in best or c < best[b][0]: best[b] = (c, a)
    if N not in best: raise ValueError("no captions fit around the runs in \"alone\"; name fewer or longer ones")
    ch = []; b = N
    while b: a = best[b][1]; ch.append((a, b)); b = a - 1
    ch.reverse(); most = int(len(ch) * .4); least = math.ceil(len(ch) * .25); em = {}
    stone = [_find("stone"), _find("stone", 2)]; col = []
    for r in choice["colour"]:
        n = _int(r.get("word")) if isinstance(r, dict) else None
        if n is None or not 1 <= n <= N or r.get("kind") not in KINDS: raise ValueError(f"colour: {str(r)[:60]} needs a word number from 1 to {N} and a kind fact, good or bad")
        if _bare(n) in LITTLE: raise ValueError(f'colour: word {n} "{_w(n)}" is a little word')
        col.append((n, r["kind"]))
    if not any(n in stone for n, _ in col): raise ValueError(f'colour: the word "stone" ({stone[0]} or {stone[1]}) must be in it')
    col.sort(key=lambda c: c[0] not in stone)
    for n, k in col:
        i = next(i for i, (a, b) in enumerate(ch) if a <= n <= b)
        if i in em or len(em) >= most: continue
        t = set(em) | {i}
        if any({j, j + 1, j + 2} <= t for j in (i - 2, i - 1, i)): continue
        em[i] = (n, k)
    if len(em) < least: raise ValueError(f"colour: only {len(em)} captions could be coloured, {least} are needed; name more words, spread over the whole talk")
    br = {i: _break(a, b) for i, (a, b) in enumerate(ch)}
    wide = max(max(_len(a, br[i] or b), _len(br[i] + 1, b) if br[i] else 0) for i, (a, b) in enumerate(ch))
    size = max(28, min(size, int(492 / (wide * FACTOR[case]))))
    return {"chunks": [{"id": f"c{i+1}", "from": a, "to": b} for i, (a, b) in enumerate(ch)],
            "breaks": [{"id": f"c{i+1}", "after": m} for i, m in br.items() if m],
            "emphasis": [{"id": f"c{i+1}", "word": em[i][0], "kind": em[i][1]} for i in sorted(em)],
            "style": [{"id": "captions", "size": size, "y": y, "case": case}]}

def _piece(n): return "first half" if n is not None and n <= _HALF else "second half"
def check(result):
    F = []
    def f(key, text, n=None):
        d = {"key": key, "text": text}
        if n is not None: d["piece"] = _piece(n)
        F.append(d)
    if not isinstance(result, dict): return [{"key": "chunks", "text": "the result is not one JSON object"}]
    T = {}
    for k in ("chunks", "breaks", "emphasis", "style"):
        v = result.get(k)
        if not isinstance(v, list): f(k, f'the table "{k}" is missing or is not a list'); v = []
        T[k] = []; seen = set()
        for r in v:
            if not isinstance(r, dict) or r.get("id") in (None, ""): f(k, f'{k}: a row is not an object with an id: {str(r)[:50]}'); continue
            i = str(r["id"])
            if i in seen: f(k, f'{k}: the id {i} stands twice'); continue
            seen.add(i); T[k].append((i, r))
    ch = []
    for i, r in T["chunks"]:
        a, b = _int(r.get("from")), _int(r.get("to"))
        if a is None or b is None or not 1 <= a <= b <= N: f("chunks", f'chunk {i}: from {r.get("from")} to {r.get("to")} is no run of words between 1 and {N}'); continue
        ch.append((a, b, i))
    ch.sort(); want = 1
    if not ch: f("chunks", "there is no caption at all")
    for a, b, i in ch:
        if a > want: f("chunks", f"chunk {i} begins at word {a}, but word {want} \"{_w(want)}\" is in no chunk", want)
        if a < want: f("chunks", f"chunk {i} begins at word {a}, but the words up to {want-1} are already in the chunk before (a word stands twice)", a)
        want = max(want, b + 1)
    if ch and want <= N: f("chunks", f"the words {want} to {N} are in no chunk", want)
    say = lambda a, b: '"' + " ".join(_w(n) for n in range(a, b + 1))[:60] + '"'
    spans = [(a, b) for a, b, _ in ch]
    br = {i: _int(r.get("after")) for i, r in T["breaks"]}; ids = {i: (a, b) for a, b, i in ch}
    for i, r in T["breaks"]:
        if i not in ids: f("breaks", f"breaks: there is no chunk {i}")
        elif br[i] is None or not ids[i][0] <= br[i] < ids[i][1]: f("breaks", f'breaks: chunk {i} goes from {ids[i][0]} to {ids[i][1]}, a break after {r.get("after")} is not inside it', ids[i][0]); br[i] = None
    longest = 0
    for k, (a, b, i) in enumerate(ch):
        if b - a + 1 > 5: f("chunks", f"chunk {i} {say(a,b)} has {b-a+1} words, 5 are allowed", a)
        for m in range(a, b):
            if m in SENT: f("chunks", f'chunk {i} {say(a,b)} runs over the end of a sentence after word {m} "{_w(m)}"', a); break
            if m in LONG: f("chunks", f'chunk {i} {say(a,b)} runs over the long pause after word {m} "{_w(m)}" ({_s(m+1)-_e(m):.2f} s)', a); break
        t = _off(spans, k) - _s(a)
        if t < 0.65: f("chunks", f"chunk {i} {say(a,b)} is seen only {t:.2f} s, at least 0.7 s is needed: join it with a neighbour or give it another word", a)
        if b not in SENT and b < N and _bare(b) in NOEND: f("chunks", f'chunk {i} {say(a,b)} ends on the little word "{_w(b)}" (word {b})', a)
        if b in TIES: f("chunks", f'chunk {i} ends between {b} "{_w(b)}" and {b+1} "{_w(b+1)}", which belong together', a)
        m = br.get(i)
        for p, q in ([(a, m), (m + 1, b)] if m else [(a, b)]):
            n = _len(p, q); longest = max(longest, n)
            if n > 24: f("breaks", f"chunk {i}: the line {say(p,q)} has {n} letters, 24 are allowed", a)
        if m and _bare(m) in NOEND: f("breaks", f'chunk {i}: its upper line ends on the little word "{_w(m)}" (word {m})', a)
        if m and m in TIES: f("breaks", f'chunk {i}: the line breaks between "{_w(m)}" and "{_w(m+1)}", which belong together', a)
    em = {}
    for i, r in T["emphasis"]:
        n = _int(r.get("word"))
        if i not in ids: f("emphasis", f"emphasis: there is no chunk {i}"); continue
        if n is None or not ids[i][0] <= n <= ids[i][1]: f("emphasis", f'emphasis: word {r.get("word")} is not in chunk {i} (words {ids[i][0]} to {ids[i][1]})', ids[i][0]); continue
        if str(r.get("kind")) not in KINDS: f("emphasis", f'emphasis in chunk {i}: the kind "{r.get("kind")}" is not fact, good or bad', n)
        if _bare(n) in LITTLE: f("emphasis", f'emphasis in chunk {i}: "{_w(n)}" (word {n}) is a little word and is never coloured', n)
        em[i] = n
    if ch:
        q = len(em) / len(ch)
        if not 0.245 <= q <= 0.405: f("emphasis", f"{len(em)} of {len(ch)} chunks have a coloured word ({100*q:.0f}%), 25% to 40% are allowed: between {math.ceil(len(ch)*.25)} and {int(len(ch)*.4)}")
        k = 0
        for a, b, i in ch:
            k = k + 1 if i in em else 0
            if k == 3: f("emphasis", f"three chunks in a row have a coloured word, the third is {i} {say(a,b)}", a)
        if not any(_bare(n) == "stone" for n in em.values()): f("emphasis", f'the point is missing: the word "stone" ({_find("stone")} or {_find("stone",2)}) is never coloured')
    st = [r for i, r in T["style"] if i == "captions"]
    if len(T["style"]) != 1 or not st: f("style", 'style needs exactly one row, with the id "captions"')
    else:
        s, y, c = _num(st[0].get("size")), _num(st[0].get("y")), st[0].get("case")
        if s is None or not 28 <= s <= 56: f("style", f'the size {st[0].get("size")} is not between 28 and 56')
        if y is None or not 640 <= y <= 780: f("style", f'y {st[0].get("y")} is not between 640 and 780')
        if c not in ("normal", "upper"): f("style", f'the case "{c}" is not normal or upper')
        elif s and longest * FACTOR[c] * s > 494: f("style", f"the longest line has {longest} letters: at size {s:g} and case {c} it is {longest*FACTOR[c]*s:.0f} wide, 492 are allowed")
    return F[:12]

_STR = _find("strange"); _BAK = next(n for n in range(1, N + 1) if n in SENT)
def _rows(r, k): return [x for x in (r.get(k) or []) if isinstance(x, dict)] if isinstance(r, dict) and isinstance(r.get(k), list) else []
def _holder(r, n):
    for x in _rows(r, "chunks"):
        a, b = _int(x.get("from")), _int(x.get("to"))
        if a and b and a <= n <= b: return str(x.get("id"))
    return "none"
def _sty(r, k):
    x = _rows(r, "style"); return _num(x[0].get(k)) if x else None
def _first(r): return [str(x.get("id")) for x in _rows(r, "chunks") if (_int(x.get("from")) or 999) <= _BAK]
NOTES = [
 {"text": "The captions sit a little too close to my chin. Move them all down a bit, about 25 pixels, and leave the rest.",
  "may": ["style[captions].y"], "done": lambda b, a: (_sty(a, "y") or 0) - (_sty(b, "y") or 0) >= 12},
 {"text": 'When I say "strange", make that word red.', "may": lambda b: [f"emphasis[{_holder(b, _STR)}]"],
  "done": lambda b, a: any(_int(x.get("word")) == _STR and x.get("kind") == "bad" for x in _rows(a, "emphasis")) and not any(_int(x.get("word")) == _STR and x.get("kind") == "bad" for x in _rows(b, "emphasis"))},
 {"text": "It starts too loud. No coloured words in my first sentence, please, the one about my sister.", "may": lambda b: [f"emphasis[{i}]" for i in _first(b)] or ["emphasis"],
  "done": lambda b, a: any((_int(x.get("word")) or 999) <= _BAK for x in _rows(b, "emphasis")) and not any((_int(x.get("word")) or 999) <= _BAK for x in _rows(a, "emphasis"))},
]
W, H = 540, 960
STILLS = [round(_s(_find(p)) + 0.15, 2) for p in ("ruiz", "900", "strange", "loaves", "thicker", "theirs")]
def svg(result, t):
    t = float(t); st = (_rows(result, "style") or [{}])[0]; size = _num(st.get("size")) or 36; y = _num(st.get("y")) or 700; up = st.get("case") == "upper"
    talk = any(s <= t <= e for _, s, e in WORDS); mo = 5 + (7 + 6 * math.sin(t * 17)) * talk; bob = 3 * math.sin(t * 1.7); tilt = 1.6 * math.sin(t * .9); blink = (t % 3.7) < .12
    eye = "".join(f'<ellipse cx="{x}" cy="352" rx="8" ry="{1.5 if blink else 9}" fill="#2B2230"/><circle cx="{x+3}" cy="348" r="{0 if blink else 2.6}" fill="#fff"/>' for x in (228, 312))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     '<defs><linearGradient id="w" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#46586B"/><stop offset="1" stop-color="#232C3A"/></linearGradient>'
     '<radialGradient id="l" cx=".18" cy=".2" r=".7"><stop offset="0" stop-color="#FFD9A0" stop-opacity=".55"/><stop offset="1" stop-color="#FFD9A0" stop-opacity="0"/></radialGradient>'
     '<linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/></linearGradient></defs>',
     f'<rect width="{W}" height="{H}" fill="url(#w)"/><g opacity=".5"><rect x="392" y="150" width="148" height="9" fill="#1A212C"/><rect x="408" y="96" width="17" height="54" fill="#C56B4E"/><rect x="429" y="84" width="14" height="66" fill="#D9A35B"/><rect x="447" y="102" width="20" height="48" fill="#6E93A8"/><path d="M492 150 v-26 h28 v26 z" fill="#B97A55"/><path d="M506 124 q-20 -30 -8 -48 q12 20 8 48 q4 -30 22 -34 q0 24 -22 34" fill="#6FA37B"/></g>',
     f'<rect width="{W}" height="{H}" fill="url(#l)"/>',
     f'<g transform="translate(0 {bob:.1f})"><path d="M40 960 C40 700 120 612 222 590 L318 590 C420 612 500 700 500 960 Z" fill="#D8775A"/><path d="M222 590 Q270 640 318 590 L312 470 H228 Z" fill="#D9A07C"/>'
     f'<path d="M228 500 Q270 560 312 500 V528 Q270 590 228 528 Z" fill="#B87F5E" opacity=".7"/><g transform="rotate({tilt:.2f} 270 520)"><path d="M150 380 C130 210 200 150 272 150 C350 150 412 214 390 385 L384 470 H156 Z" fill="#3A2730"/><ellipse cx="270" cy="372" rx="104" ry="138" fill="#EDB890"/><path d="M164 352 C160 232 214 214 262 236 C320 262 366 256 378 350 C392 220 330 172 270 172 C206 172 148 222 164 352" fill="#3A2730"/>'
     f'{eye}<path d="M212 328 q16 -9 32 0 M296 328 q16 -9 32 0" stroke="#3A2730" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M270 366 q-9 26 2 30" stroke="#C98B68" stroke-width="4" fill="none" stroke-linecap="round"/><ellipse cx="270" cy="438" rx="{26 - mo*.4:.1f}" ry="{mo:.1f}" fill="#7A2E33"/><circle cx="206" cy="400" r="15" fill="#E58F75" opacity=".35"/><circle cx="334" cy="400" r="15" fill="#E58F75" opacity=".35"/></g></g>',
     f'<rect y="560" width="{W}" height="400" fill="url(#d)"/>']
    ch = sorted((_int(r.get("from")), _int(r.get("to")), str(r.get("id"))) for r in _rows(result, "chunks") if _int(r.get("from")) and _int(r.get("to")) and 1 <= _int(r["from"]) <= _int(r["to"]) <= N)
    sp = [(a, b) for a, b, _ in ch]; now = [k for k in range(len(ch)) if _s(sp[k][0]) <= t < _off(sp, k)]
    if now:
        k = now[-1]; a, b, i = ch[k]; m = next((_int(r.get("after")) for r in _rows(result, "breaks") if str(r.get("id")) == i), None)
        em = {_int(r.get("word")): KINDS.get(str(r.get("kind")), "#fff") for r in _rows(result, "emphasis") if str(r.get("id")) == i}
        lines = [(a, m), (m + 1, b)] if m and a <= m < b else [(a, b)]
        p = min(1, (t - _s(a)) / .14); z = .82 + .18 * (1 - (1 - p) ** 3) ; o.append(f'<g transform="translate(270 {y:.1f}) scale({z:.3f})" opacity="{min(1, .3 + p):.2f}" font-family="Arial" font-weight="700" font-size="{size:g}" text-anchor="middle" stroke="#10131A" stroke-width="{size*.2:.1f}" stroke-linejoin="round" paint-order="stroke">')
        for j, (p0, p1) in enumerate(lines):
            yy = (j - (len(lines) - 1) / 2) * size * 1.2 + size * .35
            o.append(f'<text y="{yy:.1f}">' + " ".join(f'<tspan fill="{em.get(n, "#FFFFFF")}">{escape(_w(n).upper() if up else _w(n))}</tspan>' for n in range(p0, p1 + 1)) + "</text>")
        o.append("</g>")
    return "".join(o) + "</svg>"
def text(result):
    ch = sorted((_int(r.get("from")), _int(r.get("to")), str(r.get("id"))) for r in _rows(result, "chunks") if _int(r.get("from")) and _int(r.get("to")) and 1 <= _int(r["from"]) <= _int(r["to"]) <= N)
    br = {str(r.get("id")): _int(r.get("after")) for r in _rows(result, "breaks")}; em = {str(r.get("id")): (_int(r.get("word")), r.get("kind")) for r in _rows(result, "emphasis")}
    L = ["Captions, one per row ( / = second line, *word* = coloured, || = long pause before the next):"]
    for a, b, i in ch:
        L.append(f"{_s(a):5.1f} s  " + "".join((f"*{_w(n)}*({em[i][1]})" if i in em and em[i][0] == n else _w(n)) + (" / " if br.get(i) == n else " ") for n in range(a, b + 1)) + ("||" if b in LONG else ""))
    s = (_rows(result, "style") or [{}])[0]; L.append(f"size {s.get('size')}, y {s.get('y')}, case {s.get('case')}"); return "\n".join(L)

# ---- one correct result by hand: | new caption, / second line, *word* coloured (f g b)
_GOOD = """My sister *Ana:f Ruiz | runs a small *bakery:f | in New York. | Last spring | her big oven *broke:b | on a Friday night. | The repair man | wanted *900:b dollars. |
She had *200:f orders | for Saturday morning. | So she did | something *strange.:f | She walked next door, | to the pizza place, | and asked / for their *oven.:g | They close at 11. | She starts at 4. |
The heat is | still in the *stone.:g | For three weeks she | baked *60:f loaves a night | in a pizza oven. | And people came back | asking for more. | What did you do | to the bread? | *Nothing.:f |
It was the *stone.:g | It holds heat | longer than steel, | so the crust / gets *thicker.:g | She never fixed | the old oven. | She sold it | for 400 dollars, | and now she pays | the pizza place | *50:f dollars a week. |
My point is simple. | Before you buy the tool, | look at who is not | using *theirs.:g"""
def _hand(src):
    r = {"chunks": [], "breaks": [], "emphasis": [], "style": [{"id": "captions", "size": 37, "y": 700, "case": "normal"}]}; n = 1
    for i, c in enumerate(src.split("|"), 1):
        a = n
        for w in c.split():
            if w == "/": r["breaks"].append({"id": f"c{i}", "after": n - 1}); continue
            if w[0] == "*": r["emphasis"].append({"id": f"c{i}", "word": n, "kind": {"f": "fact", "g": "good", "b": "bad"}[w[-1]]})
            n += 1
        r["chunks"].append({"id": f"c{i}", "from": a, "to": n - 1})
    return r
GOOD = _hand(_GOOD)
def _bad(fn):
    g = json.loads(json.dumps(GOOD)); fn(g); return g
def _merge(g, k): g["chunks"][k]["to"] = g["chunks"][k + 1]["to"]; del g["chunks"][k + 1]
BAD = [(_bad(lambda g: g["chunks"].pop(3)), "in no chunk"),
       (_bad(lambda g: _merge(g, 1)), "words, 5 are allowed"),
       (_bad(lambda g: _merge(g, 26)), "sentence"),
       (_bad(lambda g: _merge(g, 12)), "long pause"),
       (_bad(lambda g: (g["chunks"][0].update(to=3), g["chunks"][1].update({"from": 4}))), "belong together"),
       (_bad(lambda g: (g["chunks"][12].update(to=g["chunks"][12]["to"] + 2), g["chunks"][13].update({"from": g["chunks"][13]["from"] + 2}))), "little word"),
       (_bad(lambda g: g.update(emphasis=g["emphasis"][:5])), "25%"),
       (_bad(lambda g: g["style"][0].update(size=54)), "492"),
       (_bad(lambda g: g["emphasis"][1].update(word=GOOD["chunks"][1]["from"] + 1)), "never coloured"),
       (_bad(lambda g: g.update(emphasis=[e for e in g["emphasis"] if _bare(e["word"]) != "stone"])), "the point is missing")]
GOOD_CHOICE = {"alone": [{"from": _find("nothing"), "to": _find("nothing")}, {"from": _find("something strange"), "to": _STR}],
  "colour": [{"word": _find(w, k), "kind": q} for w, k, q in [("stone", 2, "good"), ("nothing", 1, "fact"), ("strange", 1, "fact"), ("broke", 1, "bad"), ("900", 1, "bad"), ("stone", 1, "good"), ("ruiz", 1, "fact"), ("200", 1, "fact"),
     ("thicker", 1, "good"), ("60", 1, "fact"), ("theirs", 1, "good"), ("400", 1, "good"), ("50", 1, "fact"), ("tool", 1, "fact"), ("steel", 1, "fact"), ("bakery", 1, "fact")]],
  "length": "medium", "place": "middle", "size": "big", "case": "normal"}
