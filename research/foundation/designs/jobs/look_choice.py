"""THE LOOK of one short video, chosen from its script (colours by role, letters, line, corners, grain, the turn)"""
import json, re, math, colorsys
from xml.sax.saxutils import escape
ID = "look_choice"; TITLE = "the look of one short video, chosen from its script"
PROPERTIES = {"new": "chosen", "shared": False, "check": "eyes", "reading": "short"}
PREDICT = {"design": "form", "why": "Everything is chosen, not drawn, and what code can check here is arithmetic on colours a small model cannot do in its head: let it name hues and moods and let code work out the hex values. Whether it fits the mood stays for eyes."}
LINES = {1: "Your plant is not thirsty. It is drowning.",
 2: "Every Sunday you pour in one full glass of water.",
 3: "The leaves turn yellow, so you pour in even more.",
 4: "But look under the soil. Roots need air as much as they need water.",
 5: "In wet soil the tiny gaps fill up, and the roots cannot breathe.",
 6: "After ten days a grey rot starts to eat them, and it climbs towards the stem.",
 7: "So stop. Push one finger two centimetres into the soil.",
 8: "If it feels wet, close the tap and simply walk away.",
 9: "If it feels dry, water it until a little runs out below.",
 10: "Three weeks later, the first new leaf opens."}
TURN = 7
THINGS = {"plant": ["plant", "leaves", "leaf", "stem"], "pot": [], "water": ["water", "wet"], "soil": ["soil"], "roots": ["roots"],
          "air": ["air", "breathe"], "rot": ["rot"], "number": ["ten", "two", "three"]}
HEROES = {1: ["plant"], 2: ["water"], 3: ["plant", "water"], 4: ["roots", "soil", "air"], 5: ["roots", "soil", "air"], 6: ["rot", "number"],
          7: ["number", "soil"], 8: ["water", "soil"], 9: ["water", "soil"], 10: ["plant", "number"]}
ROLES = ["text", "accent_a", "accent_b", "warning", "quiet"]
FAMILIES = {"Arial": [400, 700], "Arial Black": [900], "Bahnschrift": [300, 400, 700], "Consolas": [400, 700], "Georgia": [400, 700],
            "Impact": [400], "Segoe Print": [400, 700], "Trebuchet MS": [400, 700]}
INPUT = "THE SCRIPT (an upright video of 40 seconds, each line 4 seconds, one calm narrator)\n" + "\n".join(f"{n}. {t}" for n, t in LINES.items()) + """
The story turns at line 7: lines 1 to 6 are the slow harm, lines 7 to 10 are the relief.

THE THINGS THAT ARE DRAWN (id: the words of the script that name it)
""" + "\n".join(f"{k}: {', '.join(v) or '(never named, always in the picture)'}" for k, v in THINGS.items()) + """
rot is the danger of this story. number is any figure that stands big in the picture.

WHAT CAN BE THE HERO OF EACH LINE (the one thing shown strongest)
""" + "\n".join(f"line {n}: {' or '.join(v)}" for n, v in HEROES.items()) + """

THE LETTERS THAT ARE ON THE MACHINE (family: its weights)
""" + "\n".join(f"{k}: {', '.join(map(str, v))}" for k, v in FAMILIES.items()) + """

THE PICTURE: flat drawings with an even outline, a cut-open plant pot, the subtitle of the line below, one strong word in it."""
GOAL = """Choose the whole look of this short video for people who love plants but keep killing them. Good means: one glance tells the mood (something is quietly going wrong, then relief), the look belongs to THIS subject and is no standard dark-blue-and-orange, every thing keeps its colour through the whole video, and the danger is seen at once because nothing else has its colour. The change at the turn must be felt. Everything must stay easy to read on a phone."""
RULES = [
 "colours has exactly the rows ground, text, accent_a, accent_b, warning, each with before (lines 1 to 6) and after (lines 7 to 10) as #RRGGBB.",
 "accent_a, accent_b and warning have the SAME hex in before and after. Only ground and text may change.",
 "Contrast by the WCAG formula: text on ground at least 4.5 before and after; accent_a, accent_b and warning on ground at least 3.0 on BOTH grounds.",
 "The hues of accent_a and accent_b lie at least 40 degrees apart on the colour wheel, and the hue of warning at least 25 degrees from each of them. All three have a saturation (HSL) of at least 0.25.",
 "The ground changes visibly at the turn: the distance of ground before and after, sqrt(dR^2 + dG^2 + dB^2) with values 0 to 255, is at least 60.",
 "things has one row for each of the 8 things, with one colour role. rot has warning and nothing else has it. plant and water have an accent each, not the same one. Each accent is on at most 3 things.",
 "lines has one row for each line 1 to 10. ground is before for lines 1 to 6 and after for lines 7 to 10. hero is one of the heroes allowed for that line. hero_colour is the role that this thing has in things.",
 "strong_word is ONE word that stands in that line. If the word names a thing (list in the facts), word_colour is that thing's role; otherwise it is text, accent_a or accent_b.",
 "letters has the rows title, subtitle, number: a family from the list with one of ITS weights, at most 2 different families in all. size in pixels of a 540 wide picture: title 56 to 96, subtitle 30 to 44, number 120 to 240.",
 "shape has the rows line (outline 3 to 14 pixels), corner (roundness 0 to 60 pixels), grain (paper grain 0 to 0.3, 0 is none). turn has one row: line 7, how is cut, fade or wipe, seconds 0 to 1 (0 only and always for cut).",
 "(eyes) The colours, the letters and the shapes tell the same mood, and it is the mood of this story.",
 "(eyes) The drawing is pleasant: the colours belong together, no colour shouts except the danger."]
FORM = """{"colours": [{"id": "ground|text|accent_a|accent_b|warning", "before": "#RRGGBB", "after": "#RRGGBB"}],   5 rows
 "things": [{"id": "<thing>", "colour": "text|accent_a|accent_b|warning|quiet"}],   8 rows; quiet = the text colour at 45 percent strength
 "lines": [{"id": <line number>, "ground": "before|after", "hero": "<thing>", "hero_colour": "<role>", "strong_word": "<one word of the line>", "word_colour": "<role>"}],   10 rows
 "letters": [{"id": "title|subtitle|number", "family": "<family>", "weight": <number>, "size": <pixels>}],   3 rows
 "shape": [{"id": "line|corner|grain", "value": <number>}],   3 rows
 "turn": [{"id": "turn", "line": 7, "how": "cut|fade|wipe", "seconds": <0 to 1>}]}"""
def rows(*r): return [dict(x) for x in r]
EXAMPLE = json.dumps({"_about": "another video: a lighthouse whose lamp goes out (4 lines, turn at line 3, things: tower, lamp, sea, storm = the danger)",
 "colours": [{"id": "ground", "before": "#1B1430", "after": "#3A2350"}, {"id": "text", "before": "#F3EEFF", "after": "#F3EEFF"}, {"id": "accent_a", "before": "#E9B44C", "after": "#E9B44C"}, {"id": "accent_b", "before": "#6FC7C0", "after": "#6FC7C0"}, {"id": "warning", "before": "#F0708A", "after": "#F0708A"}],
 "things": [{"id": "tower", "colour": "text"}, {"id": "lamp", "colour": "accent_a"}, {"id": "sea", "colour": "accent_b"}, {"id": "storm", "colour": "warning"}],
 "lines": [{"id": 1, "ground": "before", "hero": "lamp", "hero_colour": "accent_a", "strong_word": "lamp", "word_colour": "accent_a"}, {"id": 2, "ground": "before", "hero": "storm", "hero_colour": "warning", "strong_word": "storm", "word_colour": "warning"}, {"id": 3, "ground": "after", "hero": "tower", "hero_colour": "text", "strong_word": "climbs", "word_colour": "text"}, {"id": 4, "ground": "after", "hero": "sea", "hero_colour": "accent_b", "strong_word": "sea", "word_colour": "accent_b"}],
 "letters": [{"id": "title", "family": "Trebuchet MS", "weight": 700, "size": 72}, {"id": "subtitle", "family": "Trebuchet MS", "weight": 400, "size": 34}, {"id": "number", "family": "Impact", "weight": 400, "size": 170}],
 "shape": [{"id": "line", "value": 5}, {"id": "corner", "value": 8}, {"id": "grain", "value": 0.1}],
 "turn": [{"id": "turn", "line": 3, "how": "wipe", "seconds": 0.6}]})
LAYERS = [{"name": "palette", "keys": ["colours"], "order": "choose the five colours before and after the turn, with the contrasts and hues the rules ask for"},
          {"name": "form", "keys": ["letters", "shape", "turn"], "order": "choose letters, outline, corners, grain and the way of the turn so that they tell the same mood as the colours"},
          {"name": "roles", "keys": ["things", "lines"], "order": "give every thing its colour role, then every line its ground, hero and strong word"}]
STRONG = "palette"
PIECES = [{"name": "colours and form", "order": "make only the tables colours, letters, shape and turn; give things and lines as empty lists"},
          {"name": "things and lines", "order": "make only the tables things and lines; give all other tables as empty lists"}]
KEYS = ["colours", "things", "lines", "letters", "shape", "turn"]
def join(parts):
    out = {k: [] for k in KEYS}
    for p in parts.values():
        for k in KEYS:
            v = p.get(k) if isinstance(p, dict) else None
            if isinstance(v, list): out[k] += v
    return out
# ---------- colour sums
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def lum(h):
    f = [c / 255 for c in rgb(h)]; f = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in f]
    return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]
def contrast(a, b):
    x, y = sorted([lum(a), lum(b)], reverse=True); return (x + .05) / (y + .05)
def hue(h): return colorsys.rgb_to_hls(*[c / 255 for c in rgb(h)])[0] * 360
def sat(h): return colorsys.rgb_to_hls(*[c / 255 for c in rgb(h)])[2]
def apart(a, b): d = abs(hue(a) - hue(b)) % 360; return min(d, 360 - d)
def dist(a, b): return math.dist(rgb(a), rgb(b))
def ishex(s): return isinstance(s, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", s) is not None
def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
def words(s): return re.findall(r"[a-z]+", str(s).lower())
# ---------- the small form
GROUNDS = {"murky green": "#1E2A1C", "wet earth": "#2B211B", "dark moss": "#28331F", "night blue": "#141D2E", "deep aubergine": "#271A2B", "cold slate": "#25303A", "black water": "#0F1F22",
           "morning cream": "#F7F0DE", "pale mint": "#E3F3E4", "soft linen": "#EFE6DA", "light sky": "#E2F0F7", "blush paper": "#FAEAE3", "fresh leaf": "#D5EBC2", "sun yellow": "#FBE8A6"}
HUES = {"red": 4, "orange": 24, "amber": 42, "yellow": 54, "lime": 85, "green": 130, "teal": 174, "blue": 208, "indigo": 235, "violet": 268, "magenta": 310, "pink": 338}
STRENGTH = {"soft": .42, "middle": .62, "vivid": .85}
LETTERS = {"poster": ("Impact", 400, "Arial", 700, 88), "heavy": ("Arial Black", 900, "Arial", 700, 62), "storybook": ("Georgia", 700, "Georgia", 400, 70), "handmade": ("Segoe Print", 700, "Trebuchet MS", 400, 62),
           "technical": ("Bahnschrift", 700, "Bahnschrift", 400, 78), "friendly": ("Trebuchet MS", 700, "Trebuchet MS", 400, 72), "report": ("Consolas", 700, "Arial", 400, 66), "serious paper": ("Georgia", 700, "Arial", 400, 72)}
LINEW = {"thin": 4, "middle": 7, "thick": 11}; CORNER = {"sharp": 0, "soft": 14, "round": 40}; GRAIN = {"none": 0, "light": .1, "strong": .22}
CHOICE_FORM = f"""You only choose names; code works out every hex, contrast and size.
{{"ground_before": one of {', '.join(GROUNDS)},
 "ground_after": another one of the same list (dark to light, or the other way, is a strong turn),
 "accent_a": a hue of {', '.join(HUES)}, "accent_b": another hue, "warning": a third hue,   (neighbours in this list are too close; red/orange/amber lie near each other)
 "strength": soft|middle|vivid,
 "accent_a_on": 1 to 3 things, "accent_b_on": 1 to 3 other things (plant and water: one in each), "quiet_on": things that stay back (never plant, water, rot); all others get the text colour, rot gets the warning by itself,
 "letters": one of {', '.join(LETTERS)},
 "line": thin|middle|thick, "corner": sharp|soft|round, "grain": none|light|strong, "turn": cut|fade|wipe,
 "lines": [{{"line": 1 to 10, "hero": an allowed hero of that line, "strong_word": one word of that line}}]   10 rows }}"""
CHOICE_EXAMPLE = json.dumps({"_about": "another video: a lighthouse whose lamp goes out", "ground_before": "deep aubergine", "ground_after": "light sky", "accent_a": "amber", "accent_b": "teal", "warning": "pink", "strength": "middle",
 "accent_a_on": ["lamp"], "accent_b_on": ["sea"], "quiet_on": ["rocks"], "letters": "storybook", "line": "thin", "corner": "soft", "grain": "light", "turn": "wipe", "lines": [{"line": 1, "hero": "lamp", "strong_word": "lamp"}, {"line": 2, "hero": "storm", "strong_word": "storm"}]})
def build(c):
    def pick(k, lst):
        v = c.get(k) if isinstance(c, dict) else None
        if not isinstance(v, str) or v not in lst: raise ValueError(f"{k} is {v!r}, allowed: {', '.join(lst)}")
        return v
    gb, ga = GROUNDS[pick("ground_before", GROUNDS)], GROUNDS[pick("ground_after", GROUNDS)]
    if dist(gb, ga) < 60: raise ValueError("ground_before and ground_after look nearly the same: choose two that differ clearly")
    H = {k: HUES[pick(k, HUES)] for k in ("accent_a", "accent_b", "warning")}; S = STRENGTH[pick("strength", STRENGTH)]
    d = lambda a, b: min(abs(H[a] - H[b]), 360 - abs(H[a] - H[b]))
    if d("accent_a", "accent_b") < 43: raise ValueError("accent_a and accent_b are too close on the colour wheel: at least 40 degrees apart")
    for a in ("accent_a", "accent_b"):
        if d(a, "warning") < 28: raise ValueError(f"warning is too close to {a} on the colour wheel: at least 25 degrees apart")
    def colour(h):
        best = None
        for l in range(20, 90):
            x = "#%02X%02X%02X" % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h / 360, l / 100, S)); m = min(contrast(x, gb), contrast(x, ga))
            if m >= 3.1 and (best is None or abs(l - 58) < best[0]): best = (abs(l - 58), x)
        if not best: raise ValueError("no colour of this hue reads on both grounds: choose two dark grounds, two light ones, or a clearer dark and light pair")
        return best[1]
    text = lambda g: ("#F6F1E6" if lum(g) < .2 else "#22261F")
    cols = [dict(id="ground", before=gb, after=ga), dict(id="text", before=text(gb), after=text(ga))] + [dict(id=k, before=colour(H[k]), after=colour(H[k])) for k in H]
    role = {t: "text" for t in THINGS}; role["rot"] = "warning"
    for k, r in (("quiet_on", "quiet"), ("accent_a_on", "accent_a"), ("accent_b_on", "accent_b")):
        v = c.get(k, [] if r == "quiet" else None)
        if not isinstance(v, list) or any(not isinstance(t, str) or t not in THINGS or t == "rot" for t in v): raise ValueError(f"{k} must be a list of things out of {', '.join(t for t in THINGS if t != 'rot')}")
        if r != "quiet" and not 1 <= len(set(v)) <= 3: raise ValueError(f"{k} must name 1 to 3 things")
        for t in v:
            if role[t] != "text": raise ValueError(f"{t} stands in two lists")
            role[t] = r
    if {role["plant"], role["water"]} != {"accent_a", "accent_b"}: raise ValueError("plant and water must stand one in accent_a_on and the other in accent_b_on")
    got = {}
    for r in c.get("lines") if isinstance(c.get("lines"), list) else []:
        if isinstance(r, dict) and str(r.get("line")).isdigit(): got[int(r["line"])] = r
    out = []
    for n in LINES:
        r = got.get(n)
        if not r: raise ValueError(f"line {n} is missing in lines")
        h, w = r.get("hero"), str(r.get("strong_word", "")).strip(" .,!?")
        if h not in HEROES[n]: raise ValueError(f"line {n}: hero {h!r} is not allowed, only {' or '.join(HEROES[n])}")
        if len(words(w)) != 1 or words(w)[0] not in words(LINES[n]): raise ValueError(f"line {n}: strong_word {w!r} is not one word of that line")
        t = next((k for k, v in THINGS.items() if words(w)[0] in v), None)
        out.append(dict(id=n, ground="before" if n < TURN else "after", hero=h, hero_colour=role[h], strong_word=w, word_colour=role[t] if t else "text"))
    f = LETTERS[pick("letters", LETTERS)]; how = pick("turn", ["cut", "fade", "wipe"])
    return {"colours": cols, "things": [dict(id=k, colour=v) for k, v in role.items()], "lines": out,
            "letters": [dict(id="title", family=f[0], weight=f[1], size=f[4]), dict(id="subtitle", family=f[2], weight=f[3], size=36), dict(id="number", family=f[0], weight=f[1], size=190)],
            "shape": [dict(id="line", value=LINEW[pick("line", LINEW)]), dict(id="corner", value=CORNER[pick("corner", CORNER)]), dict(id="grain", value=GRAIN[pick("grain", GRAIN)])],
            "turn": [dict(id="turn", line=TURN, how=how, seconds=0 if how == "cut" else .6)]}
# ---------- the check
def check(res):
    F = []; res = res if isinstance(res, dict) else {}
    def bad(k, t): F.append({"key": k, "piece": "things and lines" if k in ("things", "lines") else "colours and form", "text": t})
    T = {}
    want = {"colours": ["ground", "text", "accent_a", "accent_b", "warning"], "things": list(THINGS), "lines": [str(n) for n in LINES], "letters": ["title", "subtitle", "number"], "shape": ["line", "corner", "grain"], "turn": ["turn"]}
    for k, ids in want.items():
        v = res.get(k); T[k] = {}
        if not isinstance(v, list): bad(k, f"{k} is missing or no list"); continue
        for r in v:
            i = str(r.get("id")).strip() if isinstance(r, dict) else None
            if i not in ids: bad(k, f"{k}: a row has the id {i!r}, allowed: {', '.join(ids)}")
            elif i in T[k]: bad(k, f"{k}: the row {i} stands twice")
            else: T[k][i] = r
        miss = [i for i in ids if i not in T[k]]
        if miss: bad(k, f"{k}: rows missing: {', '.join(miss)}")
    C = {}
    for i, r in T["colours"].items():
        for w in ("before", "after"):
            if ishex(r.get(w)): C[i, w] = r[w]
            else: bad("colours", f"colours {i}: {w} is {r.get(w)!r}, it must be #RRGGBB")
    for w in ("before", "after"):
        for i, need in (("text", 4.5), ("accent_a", 3), ("accent_b", 3), ("warning", 3)):
            if (i, w) in C and ("ground", w) in C:
                q = contrast(C[i, w], C["ground", w])
                if q < need - .02: bad("colours", f"colours {i}: contrast {q:.2f} on the ground {w} the turn ({C[i, w]} on {C['ground', w]}), at least {need} is needed")
    A = {}
    for i in ("accent_a", "accent_b", "warning"):
        if (i, "before") in C and (i, "after") in C:
            A[i] = C[i, "before"]
            if C[i, "before"].lower() != C[i, "after"].lower(): bad("colours", f"colours {i}: before {C[i, 'before']} and after {C[i, 'after']} must be the same hex")
            if sat(A[i]) < .245: bad("colours", f"colours {i}: saturation {sat(A[i]):.2f}, at least 0.25 is needed")
    for a, b, need in (("accent_a", "accent_b", 40), ("accent_a", "warning", 25), ("accent_b", "warning", 25)):
        if a in A and b in A and apart(A[a], A[b]) < need - 1: bad("colours", f"colours {a} and {b}: hues only {apart(A[a], A[b]):.0f} degrees apart, at least {need} are needed")
    if ("ground", "before") in C and ("ground", "after") in C and dist(C["ground", "before"], C["ground", "after"]) < 59.5:
        bad("colours", f"colours ground: before and after are only {dist(C['ground', 'before'], C['ground', 'after']):.0f} apart, at least 60 is needed so that the turn is seen")
    role = {}
    for i, r in T["things"].items():
        if r.get("colour") in ROLES: role[i] = r["colour"]
        else: bad("things", f"things {i}: colour {r.get('colour')!r} is no role, allowed: {', '.join(ROLES)}")
    for i, c in role.items():
        if i == "rot" and c != "warning": bad("things", f"things rot: it is the danger and must have warning, not {c}")
        if i != "rot" and c == "warning": bad("things", f"things {i}: it has the warning colour, only rot may have it")
        if i in ("plant", "water") and c not in ("accent_a", "accent_b"): bad("things", f"things {i}: it must have an accent, not {c}")
    if role.get("plant") and role.get("plant") == role.get("water"): bad("things", f"things plant and water: both have {role['plant']}, they need different accents")
    for a in ("accent_a", "accent_b"):
        n = [i for i, c in role.items() if c == a]
        if len(n) > 3: bad("things", f"things: {a} is on {len(n)} things ({', '.join(n)}), at most 3 are allowed")
    for i, r in T["lines"].items():
        n = int(i); g = "before" if n < TURN else "after"
        if r.get("ground") != g: bad("lines", f"lines {i}: ground is {r.get('ground')!r}, it must be {g} because the turn is at line 7")
        h = r.get("hero")
        if h not in HEROES[n]: bad("lines", f"lines {i}: hero {h!r} is not allowed, only {' or '.join(HEROES[n])}")
        elif h in role and r.get("hero_colour") != role[h]: bad("lines", f"lines {i}: hero_colour is {r.get('hero_colour')!r} but {h} has {role[h]} in things")
        w = words(r.get("strong_word"))
        if len(w) != 1 or w[0] not in words(LINES[n]): bad("lines", f"lines {i}: strong_word {r.get('strong_word')!r} is not one word of the line \"{LINES[n]}\""); continue
        t = next((k for k, v in THINGS.items() if w[0] in v), None); c = r.get("word_colour")
        if t and t in role and c != role[t]: bad("lines", f"lines {i}: word_colour is {c!r} but the word {w[0]} names {t}, which has {role[t]} in things")
        if not t and c not in ("text", "accent_a", "accent_b"): bad("lines", f"lines {i}: word_colour is {c!r}, for the word {w[0]} only text, accent_a or accent_b are allowed")
    fam = set()
    for i, r in T["letters"].items():
        f, w, s = r.get("family"), r.get("weight"), r.get("size"); lo, hi = {"title": (56, 96), "subtitle": (30, 44), "number": (120, 240)}[i]
        if not isinstance(f, str) or f not in FAMILIES: bad("letters", f"letters {i}: family {f!r} is not in the list")
        else:
            fam.add(f)
            if str(w) not in [str(x) for x in FAMILIES[f]]: bad("letters", f"letters {i}: {f} has no weight {w!r}, only {', '.join(map(str, FAMILIES[f]))}")
        if not num(s) or not lo <= s <= hi: bad("letters", f"letters {i}: size {s!r}, allowed {lo} to {hi}")
    if len(fam) > 2: bad("letters", f"letters: {len(fam)} families ({', '.join(sorted(fam))}), at most 2 are allowed")
    for i, r in T["shape"].items():
        lo, hi = {"line": (3, 14), "corner": (0, 60), "grain": (0, .3)}[i]
        if not num(r.get("value")) or not lo <= r["value"] <= hi: bad("shape", f"shape {i}: value {r.get('value')!r}, allowed {lo} to {hi}")
    for r in T["turn"].values():
        if str(r.get("line")) != str(TURN): bad("turn", f"turn: line {r.get('line')!r}, the story turns at line 7")
        h, s = r.get("how"), r.get("seconds")
        if h not in ("cut", "fade", "wipe"): bad("turn", f"turn: how is {h!r}, allowed cut, fade, wipe")
        if not num(s) or not 0 <= s <= 1: bad("turn", f"turn: seconds {s!r}, allowed 0 to 1")
        elif (h == "cut") != (s == 0): bad("turn", f"turn: {h} with {s} seconds; 0 only and always for cut")
    return F[:12]
# ---------- notes
def _row(r, k, i): return next((x for x in r.get(k, []) if isinstance(x, dict) and str(x.get("id")) == str(i)), {})
NOTES = [
 {"text": "The outlines are too weak on my phone. Make them clearly thicker.", "may": ["shape[line].value"], "done": lambda b, a: (_row(a, "shape", "line").get("value") or 0) >= min(14, 1.2 * (_row(b, "shape", "line").get("value") or 99))},
 {"text": "The rot should be purple. Leave everything else as it is.", "may": ["colours[warning]"],
  "done": lambda b, a: ishex(_row(a, "colours", "warning").get("before")) and 255 <= hue(_row(a, "colours", "warning")["before"]) <= 325 and _row(a, "colours", "warning") != _row(b, "colours", "warning")},
 {"text": "In the very last sentence I want another word to stand out, not that one.", "may": ["lines[10].strong_word", "lines[10].word_colour"],
  "done": lambda b, a: words(_row(a, "lines", 10).get("strong_word")) != words(_row(b, "lines", 10).get("strong_word")) and "".join(words(_row(a, "lines", 10).get("strong_word"))) in words(LINES[10])}]
# ---------- the picture
W, H = 540, 960
STILLS = [2, 10, 18, 22, 26, 38]      # title, a thing (line 3), under the soil (5), the warning (6), the turn (7), the end (10)
def svg(res, t):
    n = max(1, min(10, int(t // 4) + 1)); L = _row(res, "lines", n); g = L.get("ground") if L.get("ground") in ("before", "after") else "before"
    def col(role, g=g):
        r = _row(res, "colours", "text" if role == "quiet" else role).get(g); return r if ishex(r) else "#888888"
    def thing(k): r = _row(res, "things", k).get("colour"); return col(r), (.45 if r == "quiet" else 1)
    val = lambda i, d: _row(res, "shape", i).get("value") if num(_row(res, "shape", i).get("value")) else d
    lw, cr, gr = max(0, min(20, val("line", 5))), max(0, min(80, val("corner", 10))), max(0, min(.5, val("grain", 0)))
    def font(i):
        r = _row(res, "letters", i); s = r.get("size") if num(r.get("size")) else 40
        return f'font-family="{escape(str(r.get("family")), {chr(34): ""})}, Arial" font-weight="{escape(str(r.get("weight")), {chr(34): ""})}"', max(8, min(300, s))
    ink = col("text"); bg = col("ground"); hero = L.get("hero"); u = (t % 4) / 4; o = []
    def grp(k, body, near=()):       # the hero at full strength, the rest a little back
        c, a = thing(k); o.append(f'<g opacity="{a * (1 if k == hero or k in near else .62):.2f}">' + body.replace("@", c) + "</g>")
    st = f'stroke="{ink}" stroke-width="{lw}" stroke-linejoin="round" stroke-linecap="round"'
    sway = 5 * math.sin(t * 1.3); droop = {1: 10, 2: 14, 3: 34, 4: 38, 5: 44, 6: 58, 7: 46, 8: 32, 9: 16, 10: -8}[n]
    def leaf(x, y, a, s, fill="@"): return f'<g transform="translate({x} {y}) rotate({a + sway * .6:.1f}) scale({s})"><path d="M0 0 C30 -46 96 -46 128 0 C96 40 30 40 0 0Z" fill="{fill}" {st}/><path d="M14 0 L98 0" fill="none" {st} stroke-opacity=".55"/></g>'
    top = -20 if n != 1 else 60
    plant = f'<path d="M270 {520+top} C262 {450+top} 276 {380+top} 270 {300+top}" fill="none" stroke="@" stroke-width="{lw + 9}" stroke-linecap="round"/>' + "".join(leaf(270, y + top, a, s) for y, a, s in
        ((470, -18 + droop, .95), (455, -162 - droop, .95), (385, -30 + droop, 1), (375, -150 - droop, 1), (305, -58 + droop * .8, .8), (305, -122 - droop * .8, .8)))
    if n == 10: plant += leaf(270, 312 + top, -90, .3 + .3 * (1 - (1 - min(1, u * 1.6)) ** 3))
    grp("plant", plant)
    y0 = 520 + top; pot = f'M{120} {y0} H420 L{388} {y0 + 215 - cr * .5:.0f} Q{384} {y0 + 230} {384 - cr:.0f} {y0 + 230} H{156 + cr:.0f} Q156 {y0 + 230} {152} {y0 + 215 - cr * .5:.0f} Z'
    c, a = thing("soil"); o.append(f'<path d="M140 {y0 + 22} H400 L376 {y0 + 214} H164 Z" fill="{c}" opacity="{.2 if hero != "soil" else .5}"/>' + "".join(f'<circle cx="{160 + (i * 67) % 222}" cy="{y0 + 44 + (i * 41) % 155}" r="{4 + i % 3 * 2}" fill="{c}" opacity="{a * (.75 if hero == "soil" else .4):.2f}"/>' for i in range(22)))
    rt = "".join(f'<path d="M270 {y0 + 14} C{270 + dx * .2:.0f} {y0 + 70} {270 + dx:.0f} {y0 + 70} {270 + dx * 1.1:.0f} {y0 + dy}" fill="none" stroke="@" stroke-width="{lw + 4}" stroke-linecap="round"/>' for dx, dy in ((-88, 150), (-45, 190), (0, 196), (45, 186), (88, 145)))
    grp("roots", rt)
    if n in (4, 5): grp("air", "".join(f'<circle cx="{x}" cy="{y0 + y - (u * 26 if n == 4 else 0):.0f}" r="{r if n == 4 else r * (1 - .6 * u):.1f}" fill="none" stroke="@" stroke-width="{lw}"/>' for x, y, r in ((205, 92, 15), (248, 152, 11), (302, 100, 14), (338, 150, 12), (222, 178, 9))), ("air",))
    if n in (2, 3, 5, 6, 8, 9):
        w = ""
        if n in (2, 3, 9):
            k = (u * 2) % 1; w = "".join(f'<path d="M{x} {y0 - 40 - 170 + ((k + i / 3) % 1) * 170:.0f} q-15 27 0 38 q15 -11 0 -38Z" fill="@"/>' for i, x in enumerate((150, 176, 132)))
            w += f'<g transform="translate(74 {y0 - 330}) rotate(38)"><rect x="0" y="0" width="84" height="112" rx="{min(cr, 40):.0f}" fill="none" stroke="@" stroke-width="{lw}"/><path d="M8 44 H76 V104 H8Z" fill="@" opacity=".8"/></g>'
        else: w = f'<path d="M156 {y0 + 100} q28 -14 57 0 t57 0 t57 0 t57 0 L374 {y0 + 212} H166Z" fill="@" opacity=".5"/>'
        grp("water", w, ("water",))
    if n == 6: grp("rot", "".join(f'<circle cx="{270 + dx}" cy="{y0 + dy}" r="{r * (.7 + .3 * u):.1f}" fill="@"/>' for dx, dy, r in ((-94, 146, 19), (-66, 118, 14), (-48, 186, 20), (2, 190, 21), (48, 182, 19), (92, 140, 18), (62, 110, 13), (-2, 146, 14), (8, 96, 11))) + f'<path d="M270 {y0 + 60} V{y0 + 10}" stroke="@" stroke-width="{lw + 5}" stroke-linecap="round"/>', ("rot",))
    grp("pot", f'<path d="{pot}" fill="none" stroke="@" stroke-width="{lw + 2}" stroke-linejoin="round"/><rect x="104" y="{y0 - 22}" width="332" height="44" rx="{min(cr, 22):.0f}" fill="{bg}" stroke="@" stroke-width="{lw + 2}"/>', ("pot",))
    big = {6: "10 days", 7: "2 cm", 10: "3 weeks"}.get(n)
    if big:
        f, s = font("number"); c, a = thing("number"); a1, a2 = big.split()
        o.append(f'<text x="42" y="{s * .82 + 22:.0f}" {f} font-size="{s}" fill="{c}" opacity="{a}">{a1}<tspan font-size="{s * .32:.0f}" dx="12">{a2}</tspan></text>')
    if n == 1:
        f, s = font("title"); tw = ["Your plant is", "not thirsty.", "It is drowning."]
        for i, x in enumerate(tw): o.append(f'<text x="42" y="{100 + i * s * 1.08:.0f}" {f} font-size="{s}" fill="{ink}" textLength="{min(456, len(x) * s * .52):.0f}" lengthAdjust="spacingAndGlyphs">{x}</text>')
    else:
        f, s = font("subtitle"); out, cur = [], []
        for w in LINES[n].split():
            if len(" ".join(cur + [w])) * s * .53 > 440: out.append(cur); cur = []
            cur.append(w)
        out.append(cur); sw = "".join(words(L.get("strong_word"))); c = col(L.get("word_colour")); hit = False; yy = 862 - (len(out) - 1) * s * .62
        o.append(f'<rect x="30" y="{yy - s * 1.25:.0f}" width="480" height="{len(out) * s * 1.24 + s * .55:.0f}" rx="{cr}" fill="{ink}" fill-opacity=".07" stroke="{ink}" stroke-opacity=".35" stroke-width="{max(1.5, lw * .4):.1f}"/>')
        for i, l in enumerate(out):
            sp = []
            for w in l:
                m = not hit and sw and "".join(words(w)) == sw; hit = hit or m
                sp.append(f'<tspan fill="{c}" font-weight="700">{escape(w)}</tspan>' if m else escape(w))
            o.append(f'<text x="270" y="{yy + i * s * 1.24:.0f}" text-anchor="middle" {f} font-size="{s}" fill="{ink}">' + " ".join(sp) + "</text>")
    back = f'<rect width="540" height="960" fill="{bg}"/>'
    T = _row(res, "turn", "turn"); sec = T.get("seconds") if num(T.get("seconds")) else 0
    if n == TURN and sec and (t % 4) < sec:
        p = (t % 4) / sec; old = col("ground", "before"); back += f'<rect width="540" height="{960 * (1 - p):.0f}" fill="{old}"/>' if T.get("how") == "wipe" else f'<rect width="540" height="960" fill="{old}" opacity="{1 - p:.2f}"/>'
    grain = f'<filter id="g"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 2.4 -1"/></filter><rect width="540" height="960" filter="url(#g)" opacity="{gr}"/>' if gr else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="540" height="960" viewBox="0 0 540 960">{back}{"".join(o)}{grain}</svg>'
def text(res):
    o = []
    for r in res.get("colours", []): o.append(f"{r.get('id')}: {r.get('before')} before the turn, {r.get('after')} after")
    o.append("things: " + ", ".join(f"{r.get('id')} = {r.get('colour')}" for r in res.get("things", [])))
    for r in res.get("lines", []): o.append(f"line {r.get('id')} ({r.get('ground')}): hero {r.get('hero')} in {r.get('hero_colour')}; strong word \"{r.get('strong_word')}\" in {r.get('word_colour')}")
    for r in res.get("letters", []): o.append(f"{r.get('id')} letters: {r.get('family')} {r.get('weight')}, {r.get('size')} px")
    o.append("shape: " + ", ".join(f"{r.get('id')} {r.get('value')}" for r in res.get("shape", [])))
    for r in res.get("turn", []): o.append(f"the turn at line {r.get('line')}: {r.get('how')}, {r.get('seconds')} s")
    return "\n".join(o)
# ---------- good and bad
_c = lambda i, b, a=None: {"id": i, "before": b, "after": a or b}
_R = {"plant": "accent_a", "pot": "text", "water": "accent_b", "soil": "quiet", "roots": "text", "air": "accent_b", "rot": "warning", "number": "text"}
_L = [(1, "plant", "drowning", "accent_b"), (2, "water", "water", 0), (3, "plant", "yellow", "accent_a"), (4, "roots", "air", 0), (5, "air", "breathe", 0), (6, "rot", "rot", 0), (7, "number", "stop", "text"), (8, "soil", "walk", "text"), (9, "water", "dry", "text"), (10, "plant", "leaf", 0)]
GOOD = {"colours": [_c("ground", "#1C2A22", "#EFF2DC"), _c("text", "#EDF0DF", "#1C2A22"), _c("accent_a", "#5B9140"), _c("accent_b", "#3A87B0"), _c("warning", "#CF5A6E")],
 "things": [{"id": k, "colour": v} for k, v in _R.items()],
 "lines": [{"id": n, "ground": "before" if n < 7 else "after", "hero": h, "hero_colour": _R[h], "strong_word": w, "word_colour": c or _R[next(k for k, v in THINGS.items() if w in v)]} for n, h, w, c in _L],
 "letters": [{"id": "title", "family": "Georgia", "weight": 700, "size": 66}, {"id": "subtitle", "family": "Trebuchet MS", "weight": 400, "size": 36}, {"id": "number", "family": "Georgia", "weight": 700, "size": 180}],
 "shape": [{"id": "line", "value": 5}, {"id": "corner", "value": 22}, {"id": "grain", "value": 0.12}], "turn": [{"id": "turn", "line": 7, "how": "fade", "seconds": 0.8}]}
def _bad(k, i, **kw):
    r = json.loads(json.dumps(GOOD)); _row(r, k, i).update(kw); return r
BAD = [(_bad("colours", "accent_a", before="#2F5A2A", after="#2F5A2A"), "contrast"), (_bad("colours", "accent_b", before="#3F8F4E", after="#3F8F4E"), "degrees"),
       (_bad("things", "water", colour="warning"), "only rot"), (_bad("lines", 7, ground="before"), "turn is at line 7"), (_bad("lines", 4, hero_colour="accent_a"), "hero_colour"),
       (_bad("letters", "title", weight=900), "no weight"), (_bad("colours", "ground", after="#203028"), "apart"), (_bad("lines", 2, strong_word="bottle"), "not one word"), (_bad("colours", "warning", after="#D04A5E"), "same hex")]
GOOD_CHOICE = {"ground_before": "wet earth", "ground_after": "fresh leaf", "accent_a": "green", "accent_b": "blue", "warning": "magenta", "strength": "middle", "accent_a_on": ["plant"], "accent_b_on": ["water", "air"], "quiet_on": ["soil"],
 "letters": "handmade", "line": "middle", "corner": "round", "grain": "light", "turn": "wipe", "lines": [{"line": n, "hero": h, "strong_word": w} for n, h, w, c in _L]}
