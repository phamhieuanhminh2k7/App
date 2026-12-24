# THE PATH OF A NOTE: one small reading, then code. (a) read (b) find the owner (c) write down what may change (d) absolute values,
# written by code or by the one seat that must (e) dependents by construction (f) compare every frame, refuse, one retry (g) say it.
import os, sys, json, re, copy, math
sys.path[:0] = ["tools"]
import role_run, model as M

OPT = {"echo": False, "playhead": False, "guard": False, "rows": False}       # what the rounds of improvement switch on
COLOURS = "white cream yellow gold orange red pink blue lightblue green brown grey black night wine sky paper ink".split()
WARM = {"cream", "brown", "orange", "wine", "red", "yellow", "gold", "pink"}
def parse(t):
    t = re.sub(r"```\w*", "", t).strip(); i = t.find("{"); return json.JSONDecoder().raw_decode(t[i:])[0]
def ask(run, role, model, prompt, name, effort="low"):
    out = f"{run}/{name}.txt"
    if os.path.exists(out): return open(out, encoding="utf-8").read()
    r = role_run.call(run, f"{role}|{name}", model, prompt, out, effort=effort, timeout=600)
    return r["text"]
def seen_at(V, m):
    """a thing belongs to a moment when it is there for half of it (or half of its own time is there)"""
    def mostly(t):
        o = min(t["to"], m["b"]) - max(t["from"], m["a"]) + 1
        return o > 0 and (not OPT["echo"] or o >= .5 * min(m["b"] - m["a"] + 1, t["to"] - t["from"] + 1))
    return [t for t in V["things"] if t["show"] and mostly(t)]
def index(B, V):
    L = []
    for m in V["moments"]:
        th = "; ".join(f"{t['name']} ({t['colour']}, at {t['place']}" + (f", label \"{t['label']}\"" if t["label"] else "") + (f", beside it: {', '.join(t['beside'])}" if t["beside"] else "") + (f", states {', '.join(str(q['state']) + ' on word ' + repr(B['W'][q['on']]['w']) for q in t['states'])}" if t["states"] and B["key"] != "D" else "") + ")" for t in seen_at(V, m)) or "no picture"
        L.append(f"moment {m['n']} [{m['s']:.1f}-{m['e']:.1f} s] words \"{m['words']}\" | picture: {th} | background {V['look']['grounds'].get(str(m['n']))}")
    return "\n".join(L)

# ---------- (a) read ----------
def read_prompt(B, V, note, at, earlier, fault=""):
    return f"""A user of a video app wrote a note on a video. Turn the note into a small form. You change nothing yourself.
THE VIDEO: {B['about']}.
{index(B, V)}
{f"An earlier note of this user was already carried out: {chr(34)}{earlier}{chr(34)}." if earlier else ""}{f"The user was looking at second {at} when writing." if at else ""}

THE NOTE: "{note}"

The form is JSON:
{{"changes": [ {{"kind": "...", "target": "thing|beside|label|words|background|everything", "name": "name of the picture thing, or null", "moments": [numbers] or "all", "how": "...", "amount": "little|normal|much", "word": "a spoken word or null", "text": "new text or null", "old": "old text or null", "state": "state name or null"}} ], "assumed": "if you had to guess what was meant, one short plain sentence, else empty"}}
kind and its "how":
 size: bigger | smaller        colour: a colour of this list: {', '.join(COLOURS)}       move: left | right | up | down
 time: earlier | later  (word = the spoken word on which it should happen, moments = where it happens now; state = which state, if a state)
 speed: slower | faster        energy: calmer | livelier        simpler        remove        add (name = the new thing wanted)
 idea (another picture for a place; also when the note only says they dislike something)
 text (old, text)              longer (name = what stays; moments = the LATER moments it must also be on)
 look: warmer | colder | serious | playful | darker | lighter  (a mood for the whole video)
 undo (put back as before the earlier note)          nothing (the note names something that is not in this video: then say so in "assumed")
Rules: two wishes = two changes. "moments" are only the ones the note is about ("all" only if it means the whole video). Use the names exactly as listed. Answer with only the JSON.{(chr(10) + 'YOUR EARLIER FORM WAS REFUSED BY CODE: ' + fault) if fault else ''}"""

SAY = {"calm": ("pop", "none", "slow"), "lively": ("slam", "punch", "fast")}
def names(V): return {t["name"] for t in V["things"]} | {b for t in V["things"] for b in t["beside"]}
def match_name(V, n):
    if not n: return None
    n = str(n).lower().replace("_", " ")
    L = sorted(names(V))
    return next((x for x in L if x.lower().replace("_", " ") == n), None) or next((x for x in L if n in x.lower().replace("_", " ") or x.lower().replace("_", " ") in n), None)
def moments_of(V, c, at):
    ms = c.get("moments"); n = len(V["moments"])
    if ms == "all": return [m["n"] for m in V["moments"]]
    ms = [int(x) for x in (ms or []) if str(x).isdigit() and 1 <= int(x) <= n]
    if not ms and at: ms = [m["n"] for m in V["moments"] if m["s"] <= at < m["e"]]
    return ms
def normalise(B, V, form, at):
    """code's repairs of the reading; -> (changes, fault)"""
    out = []
    for c in form.get("changes") or []:
        c = dict(c); c["kind"] = str(c.get("kind", "")).lower(); c["how"] = str(c.get("how") or "").lower()
        if c["kind"] == "nothing": continue
        nm = c.get("name"); found = match_name(V, nm)
        if c["kind"] != "add" and nm and not found and c.get("target") in ("thing", "beside"): return [], f"there is no '{nm}' in the video; the things are {', '.join(sorted(names(V)))}. Use one of them, or kind nothing."
        c["name"] = nm if c["kind"] == "add" else found
        if found and c.get("target") == "thing" and found not in {t["name"] for t in V["things"]}: c["target"] = "beside"
        c["ms"] = moments_of(V, c, at)
        if not c["ms"]:
            if found: c["ms"] = [m["n"] for m in V["moments"] if any(t["name"] == found or found in t["beside"] for t in seen_at(V, m))]
            if c["kind"] in ("look",) : c["ms"] = [m["n"] for m in V["moments"]]
        if not c["ms"] and c["kind"] not in ("look", "undo"): return [], f"'{c['kind']}' names no moment"
        if OPT["echo"] and found and len(c["ms"]) > 1 and re.search(r"\b(part|bit)\b", form.get("_note", "")):      # "the finger part" is where the finger is said
            said = [n for n in c["ms"] if any(w in V["moments"][n - 1]["words"].lower() for w in found.lower().replace("-", " ").split() if len(w) > 3)]
            if said: c["ms"] = said
        if OPT["echo"] and c["kind"] == "time" and c.get("state"):
            want = str(c["state"]).lower()
            if any(want in str(q["state"]).lower() or str(q["state"]).lower().replace("label ", "") in want for t in V["things"] for q in t["states"]): c["target"] = "thing"      # a named part of a thing is a state of it
        if OPT["rows"]:
            nth = re.search(r"\b(first|second|third) time\b", form.get("_note", ""))
            if nth and c["kind"] == "time" and c.get("word"):
                s = re.sub(r"[^\w]", "", str(c["word"]).lower().split()[-1]); hits = [i for i, x in enumerate(B["W"]) if re.sub(r"[^\w]", "", x["w"].lower()) == s]
                if hits: c["at_word"] = hits[min(["first", "second", "third"].index(nth[1]), len(hits) - 1)]
            if c["kind"] == "time" and c.get("target") == "label" and c["how"] == "later":
                i = word_index(B, V, c.get("word"), c["ms"])
                if i is not None: c["ms"] = [m["n"] for m in V["moments"] if m["a"] <= i <= m["b"]]
            if c["kind"] in ("size", "colour", "move", "speed") and c.get("target") in ("thing", None):      # one picture is one thing: it changes for its whole time
                rows = [t for n in c["ms"] for t in seen_at(V, V["moments"][n - 1]) if not found or t["name"] == found]
                c["ms"] = sorted(set(c["ms"]) | {m["n"] for t in rows for m in V["moments"] if t in seen_at(V, m)})
        out.append(c)
    return out, ""

# ---------- (c) what may change, from the form alone ----------
def may(B, V, changes):
    A = []
    for c in changes:
        k, tg, nm, ms = c["kind"], c.get("target"), c.get("name"), c["ms"]
        if OPT["echo"] and k in ("remove", "longer", "idea", "add", "time", "undo"): A.append((r"words:.*", ["x", "y", "w", "h"], ms))      # the words stand in the room the picture leaves
        th = rf"thing:{re.escape(nm)}" if nm and tg != "beside" else r"thing:.*"
        dep = [("label|count", ["x", "y", "size"], ms), (r"beside:.*", ["x", "y", "size"], ms)]      # what hangs on the thing
        words = (r"words:.*", None, ms)
        if k == "size":
            A += [(r"words:.*", ["size", "w", "h"], ms)] if tg == "words" else [("label", ["size"], ms)] if tg == "label" else [(th, ["size", "w", "h", "x", "y"], ms)] + dep
        elif k == "colour":
            A += [(r"words:.*", ["colour"], ms)] if tg == "words" else [("label", ["colour"], ms), (th, ["colour"], ms)] if tg == "label" else [("ground", ["colour"], ms), (r"words:.*", ["colour"], ms)] if tg == "background" else [(th, ["colour"], None)] if tg == "thing" else [("ground", ["colour"], ms), (th, ["colour"], ms)]
        elif k == "move": A += [(r"words:.*", ["x", "y"], ms)] if tg == "words" else [(th, ["x", "y"], ms)] + dep
        elif k == "time":
            wide = set(ms) | {n for n in (min(ms) - 1, min(ms) - 2, max(ms) + 1) if 1 <= n <= len(V["moments"])}
            A += [(th, ["state"], sorted(wide)), (rf"beside:{re.escape(nm or '')}.*", None, sorted(wide)), ("label", None, sorted(wide))] + ([(th, None, sorted(wide))] if tg == "thing" and not c.get("state") else [])
        elif k == "speed": A += [(th, ["speed"], ms)]
        elif k == "energy": A += [(th, ["speed", "act"], ms), (r"words:.*", ["act", "enter"], ms)]
        elif k == "simpler": A += [(r"beside:.*|label|count", None, ms), (r"thing:.*", ["act", "state"], ms), (r"words:.*", ["act", "enter"], ms)]
        elif k == "remove":
            A += [(r"words:.*", None, ms)] if tg == "words" else [("label", None, ms)] if tg == "label" else [(rf"beside:{re.escape(nm or '')}", None, None)] if tg == "beside" else [(th, None, ms), ("label|count", None, ms), (r"beside:.*", None, ms)]
        elif k == "add": A += [(r"thing:(?!(?:%s)$).*" % "|".join(map(re.escape, names(V))), None, ms)]
        elif k == "idea": A += [(r"thing:.*|label|count|beside:.*", None, ms), (r"words:.*", ["act", "enter"], ms)]
        elif k == "text": A += [("label", ["text"], ms)] if tg != "words" else [(r"words:.*", ["text", "key"], ms)]
        elif k == "longer": A += [(rf"thing:{re.escape(nm or '')}|beside:{re.escape(nm or '')}|label|count", None, ms), (r"thing:.*", None, ms)]
        elif k in ("look", "undo"): A += [("ground", ["colour"], None), (r"thing:.*", ["colour", "speed"] if k == "look" else None, None), (r"words:.*", ["colour"], None)] + ([(r"label|beside:.*", None, None)] if k == "undo" else [])
    return A

def diff(tb, ta):
    out = []
    for f, (a, b) in enumerate(zip(tb, ta)):
        for k in a.keys() | b.keys():
            if k not in a or k not in b: out.append((f, k, "*"))
            else: out += [(f, k, q) for q in a[k].keys() | b[k].keys() if a[k].get(q) != b[k].get(q)]
    return out
def outside(B, ch, allowed):
    mom = {m["n"]: m for m in B["V"]["moments"]}; bad = {}
    spans = [(re.compile(rx), at, None if ms is None else [(mom[n]["s"] * 10 - 3, mom[n]["e"] * 10 + 3) for n in ms]) for rx, at, ms in allowed]
    for f, k, q in ch:
        if not any(rx.fullmatch(k) and (at is None or q in at) and (sp is None or any(a <= f <= b for a, b in sp)) for rx, at, sp in spans): bad[(k, q)] = bad.get((k, q), 0) + 1
    return {k: v for k, v in bad.items() if v > 3}
def off_screen(B, tb, ta):
    W, H = B["canvas"]
    for f, (a, b) in enumerate(zip(tb, ta)):
        for k, v in b.items():
            if k.startswith("thing:") and v != a.get(k) and "x" in v:
                if not (0 <= v["x"] <= W and 0 <= v["y"] <= H) or v["w"] > W * 1.35: return f"{k[6:]} would leave the screen"
    return ""

# ---------- (d) values ----------
FACT = {"little": 1.15, "normal": 1.3, "much": 1.6}
MOOD = {"warmer": ({"paper": "cream", "night": "brown", "blue": "orange", "green": "brown", "black": "brown", "sky": "cream", "room": "brown", "lightpage": "cream"}, {"blue": "orange", "lightblue": "gold", "green": "gold", "white": "cream", "snow": "cream", "grey": "brown", "paper": "cream", "ink": "brown"}),
        "colder": ({"paper": "sky", "cream": "sky", "brown": "night", "orange": "blue", "wine": "blue", "lightpage": "sky", "room": "night"}, {"red": "blue", "orange": "lightblue", "gold": "lightblue", "yellow": "lightblue", "cream": "snow"}),
        "serious": ({"paper": "night", "cream": "brown", "sky": "blue", "orange": "wine", "room": "night", "lightpage": "night"}, {"yellow": "grey", "gold": "grey", "orange": "wine", "pink": "grey"}),
        "playful": ({"night": "blue", "black": "blue", "brown": "orange", "wine": "orange", "paper": "sky", "room": "blue", "lightpage": "cream"}, {"grey": "yellow", "white": "yellow", "brown": "orange"})}
MOOD["darker"] = (MOOD["serious"][0], {}); MOOD["lighter"] = ({"night": "paper", "black": "paper", "blue": "sky", "brown": "cream", "wine": "cream", "green": "cream", "orange": "cream", "room": "lightpage"}, {})
DARKG = {"night", "black", "brown", "wine", "green", "blue", "orange", "room"}
def word_index(B, V, w, ms):
    s = re.sub(r"[^\w]", "", str(w or "").lower().split()[-1]) if w else ""
    if not s: return None
    W = B["W"]; hits = [i for i, x in enumerate(W) if re.sub(r"[^\w]", "", x["w"].lower()) == s]
    if not hits: return None
    mid = next(m for m in V["moments"] if m["n"] == ms[0])["a"] if ms else 0
    return min(hits, key=lambda i: abs(i - mid))
def apply(B, V, changes, run, name, at):
    V = copy.deepcopy(V); mom = {m["n"]: m for m in V["moments"]}; did = []; calls = 0
    for c in changes:
        k, tg, nm, ms, how = c["kind"], c.get("target"), c.get("name"), c["ms"], c["how"]
        things = [t for t in V["things"] if any(t in seen_at(V, mom[n]) for n in ms) and (not nm or tg == "beside" or t["name"] == nm)]
        words = [w for w in V["words"] if w["n"] in ms]
        f = FACT.get(c.get("amount"), 1.3)
        if k == "size":
            f = f if how.startswith("big") else 1 / f
            if tg == "words":
                for w in words: w["size"] = round(w["size"] * f, 2)
            elif tg == "label":
                for t in things: t["label_size"] = round((t.get("label_size") or t["size"]) * f, 2)
            else:
                for t in things:
                    wd = M.box_thing(B, t)[2]; t["size"] = round(min(t["size"] * f, t["size"] * B["canvas"][0] * 1.2 / max(wd, 1)) if f > 1 else t["size"] * f, 2)
        elif k == "colour":
            col = how if how in COLOURS else next((x for x in COLOURS if x in how), None)
            if not col: continue
            if tg == "words":
                for w in words: w["colour"] = col
            elif tg == "background":
                for n in ms: V["look"]["grounds"][str(n)] = col
                for w in words:
                    if w["colour"] in ("ink", "paper", "white"): w["colour"] = "paper" if col in DARKG else "ink"
            elif tg == "label":
                for t in things: t["label_colour"] = col
            else:
                for t in (V["things"] if tg == "thing" and nm else things):
                    if not nm or t["name"] == nm: t["colour"] = col
        elif k == "move":
            W, H = B["canvas"]; dx = {"left": -1, "right": 1}.get(how, 0) * W * .14 * f / 1.3; dy = {"up": -1, "down": 1}.get(how, 0) * H * .08 * f / 1.3
            for t in (words if tg == "words" else things):
                if tg == "words": t["dx"] += round(dx); t["dy"] += round(dy); continue
                x, y, wd, h = M.box_thing(B, t)
                t["dx"] += round(max(min(dx, max(0, W - wd / 2 * .7 - x)), min(0, wd / 2 * .7 - x))) if dx else 0
                t["dy"] += round(max(min(dy, max(0, H - h / 2 * .7 - y)), min(0, h / 2 * .7 - y))) if dy else 0
        elif k == "time":
            i = c.get("at_word", word_index(B, V, c.get("word"), ms)); first = min(ms)
            if tg == "beside":
                have = [m["n"] for m in V["moments"] if any(nm in t["beside"] for t in seen_at(V, m))]
                if not have: continue
                to = next((m["n"] for m in V["moments"] if i is not None and m["a"] <= i <= m["b"]), have[0] - 1 if how == "earlier" else have[0] + 1)
                for t in V["things"]:
                    if how == "earlier" and to <= t["n"] < have[0]: t["beside"].append(nm)
                    if how == "later" and have[0] <= t["n"] < to and nm in t["beside"]: t["beside"].remove(nm)
            elif tg == "label":
                for t in things:
                    if t["label"] and i is not None:
                        t["label_from"] = i
                        if OPT["echo"] and not OPT["rows"] and how == "later":        # (round 1 only) no row of the same label shows it earlier
                            for u in V["things"]:
                                if u["label"] == t["label"] and u["from"] < i: u["label_from"] = i
            else:
                st = [(t, q) for t in things for q in t["states"]]
                if c.get("state"):
                    want = str(c["state"]).lower(); hit = [(t, q) for t, q in st if want in str(q["state"]).lower() or str(q["state"]).lower() in want]
                else: hit = []
                if not hit and st: hit = [min(st, key=lambda p: abs(p[1]["on"] - (i if i is not None else mom[first]["a"])))]
                if hit:
                    t, q = hit[0]; old_on = q["on"]; q["on"] = i if i is not None else max(t["from"], q["on"] + (-2 if how == "earlier" else 2))
                    if OPT["echo"]:                                                  # a state it crosses would be overtaken: it goes
                        a_, b_ = sorted((old_on, q["on"])); t["states"] = [p for p in t["states"] if p is q or not a_ < p["on"] <= b_]
                elif things:
                    t = things[0]; to = i if i is not None else max(0, t["from"] + (-3 if how == "earlier" else 3))
                    for u in V["things"]:
                        if u is not t and u["from"] < to <= u["to"]: u["to"] = to - 1
                    t["from"] = to
        elif k == "speed":
            for t in things: t["speed"] = "slow" if how.startswith("slow") else "fast"
        elif k == "energy":
            enter, act, speed = SAY["calm" if how.startswith("calm") else "lively"]
            for w in words: w["enter"], w["act"] = enter, act
            for t in things: t["speed"] = speed; t["act"] = "none" if how.startswith("calm") else "shake"
        elif k == "simpler":
            for t in things:
                if not (t["beside"] or t["label"] or t["act"] != "none") and len(t["states"]) > (0 if OPT["echo"] else 1): t["states"] = [] if OPT["echo"] else t["states"][:1]
                t["beside"] = []; t["label"] = ""; t["act"] = "none"; t.pop("count", None)
            for w in words: w["act"] = "none"; w["enter"] = "pop"
        elif k == "remove":
            if tg == "words":
                for w in words: w["show"] = False
            elif tg == "label":
                for t in things: t["label"] = ""
            elif tg == "beside":
                for t in V["things"]: t["beside"] = [b for b in t["beside"] if b != nm]
            else:
                for t in things: t["show"] = False
        elif k == "text":
            old, new = str(c.get("old") or ""), str(c.get("text") or "")
            if not new and not (OPT["rows"] and old): continue
            rows = [(w, "text") for w in words] if tg == "words" else [(t, "label") for t in things if t["label"]]
            for r, key in rows:
                if old and old.lower() in r[key].lower(): r[key] = re.sub(re.escape(old), lambda _: new, r[key], flags=re.I)
                elif key == "label" and new: r[key] = new
        elif k == "longer":
            last = max(mom[n]["b"] for n in ms); firsts = min(mom[n]["a"] for n in ms)
            if any(nm in t["beside"] for t in V["things"]):
                for t in V["things"]:
                    if t["n"] in ms and nm not in t["beside"]: t["beside"].append(nm)
            else:
                cand = [t for t in V["things"] if t["name"] == nm and t["from"] <= last]
                if not cand: continue
                t = max(cand, key=lambda t: t["from"]); t["to"] = max(t["to"], last)
                for u in V["things"]:
                    if u is not t and u["from"] <= last and u["to"] >= max(firsts, t["from"] + 1) and u["from"] > t["from"]:
                        if u["to"] <= last: u["show"] = False
                        else: u["from"] = last + 1
        elif k == "look":
            g, th = MOOD.get(how, ({}, {}))
            for n, v in V["look"]["grounds"].items():
                if v in g: V["look"]["grounds"][n] = g[v]
            for t in V["things"]: t["colour"] = th.get(t["colour"], t["colour"])
            for w in V["words"]:
                dark = V["look"]["grounds"][str(w["n"])] in DARKG
                if w["colour"] == "ink" and dark: w["colour"] = "paper"
                elif w["colour"] in ("paper", "white") and not dark: w["colour"] = "ink"
        elif k == "undo":
            b = B.get("prev", B["V"]) if OPT["echo"] else B["V"]
            for t, t0 in zip(V["things"], b["things"]):
                if t["n"] in ms or how == "all": t.clear(); t.update(copy.deepcopy(t0))
            for n in ms: V["look"]["grounds"][str(n)] = b["look"]["grounds"][str(n)]
            for w, w0 in zip(V["words"], b["words"]):
                if w["n"] in ms: w.clear(); w.update(w0)
        elif k in ("add", "idea"):
            V = seat_draws(B, V, c, run, f"{name} {k}")
    return V

# ---------- the one seat that must make something new: Sonnet ----------
FORM = """A drawing is one Python file: def draw(k, s, t, c): in a box of 1000x1000 around 0,0 (x, y from -500 to 500). s = 0 (first state) to 1 (second), any number between = on the way (move continuously), t = seconds.
k offers only: k.rect(x,y,w,h,colour,turn=0,alpha=1,round=0) (x,y = centre), k.circle(x,y,r,colour,alpha), k.ring(x,y,rx,ry,thick,colour), k.line(x1,y1,x2,y2,thick,colour), k.poly([(x,y),...],colour,alpha). Colours are the strings "paper","ink","accent","second","third". No imports but math, no loops with while. Use most of the box. Flat, bold, friendly."""
def free_box(B, V, ms):
    W, H = B["canvas"]; s = .24 * min(W, H) * (1 if H > W else 1.4)
    taken = []
    for n in ms:
        m = V["moments"][n - 1]
        taken += [M.box_thing(B, t) for t in seen_at(V, m)] + [M.box_words(B, V, w) for w in V["words"] if w["n"] == n]
    spots = [(W - s / 2 - 40, s / 2 + 90), (s / 2 + 40, s / 2 + 90), (W - s / 2 - 40, H - s / 2 - 90), (s / 2 + 40, H - s / 2 - 90), (W / 2, s / 2 + 60), (W / 2, H - s / 2 - 60)]
    def over(p): return sum(max(0, min(p[0] + s / 2, x + w / 2) - max(p[0] - s / 2, x - w / 2)) * max(0, min(p[1] + s / 2, y + h / 2) - max(p[1] - s / 2, y - h / 2)) for x, y, w, h in taken)
    x, y = min(spots, key=over); return [round(x), round(y), round(s), round(s)]
def seat_draws(B, V, c, run, name):
    ms = c["ms"]; mom = {m["n"]: m for m in V["moments"]}
    said = " ".join(mom[n]["words"] for n in ms)
    now = "; ".join(f"{t['name']}: {t['shows']}" for n in ms for t in seen_at(V, mom[n])) or "nothing"
    want = f"A small new picture of: {c.get('name')}" if c["kind"] == "add" else "ANOTHER picture for this moment: a clearly different idea from the one now, not a repaint"
    p = f"""In a video the narrator says: "{said}". On screen now: {now}.
The user wants: {want}.
{FORM}
Answer with one line "NAME: short name of the thing" and then only the Python file."""
    dr = M._mod("drawer", f"{M.R}/drawer.py"); t = ask(run, "drawer", "sonnet", p, name)
    if OPT["echo"]:
        open(f"{run}/{name}.try.py", "w", encoding="utf-8", newline="\n").write("import math\n" + re.sub(r"```\w*", "", t[t.find("def draw"):]))
        bad = dr.check(f"{run}/{name}.try.py", 2) if "def draw" in t else ["there is no function draw"]
        if bad and bad[0].startswith(("does not load", "crashes", "there is no")): t = ask(run, "drawer", "sonnet", p + "\nYOUR EARLIER FILE:\n" + t + "\nCODE FOUND: " + bad[0] + "\nAnswer with the whole corrected answer.", name + " again")
    nm = re.search(r"NAME:\s*(.+)", t); nm = re.sub(r"[^\w -]", "", nm[1]).strip().lower()[:30] if nm else (c.get("name") or "new picture")
    code = re.sub(r"```\w*", "", t[t.find("def draw") if "def draw" in t else 0:]); code = ("import math\n" if "math." in code else "") + code
    path = f"{run}/{name}.py"; open(path, "w", encoding="utf-8", newline="\n").write(code)
    if dr.check(path, 2) and dr.check(path, 2)[0].startswith(("does not load", "crashes")): return V      # nothing is shown that cannot be drawn
    a, b = min(mom[n]["a"] for n in ms), max(mom[n]["b"] for n in ms)
    old = [t for t in V["things"] if t["show"] and t["from"] <= b and t["to"] >= a]
    if c["kind"] == "idea" and old:
        o = old[0]
        for t in old:                                                          # the old picture makes room only for these moments
            if t["from"] >= a and t["to"] <= b: t["show"] = False
            elif t["from"] < a <= t["to"]:
                if t["to"] > b: V["things"].append(dict(copy.deepcopy(t), id=t["id"] + "b", **{"from": b + 1}))
                t["to"] = a - 1
            elif t["from"] <= b < t["to"]: t["from"] = b + 1
        V["things"].append(dict(M.thing(f"x{len(V['things'])}", ms[0], nm, a, b, o["place"], o["colour"], "a new picture"), art=path))
    else:
        V["things"].append(dict(M.thing(f"x{len(V['things'])}", ms[0], nm, a, b, "free", "gold", "added"), art=path, box=free_box(B, V, ms)))
    return V

# ---------- echo: code reads the note a second time for the few words that cannot mean anything else ----------
ECHO = [(r"too big|smaller|shrink", "size", "smaller"), (r"too small|bigger|larger|more giant", "size", "bigger"), (r"slow(er)? (it )?down|slower", "speed", "slower"), (r"faster|speed it up", "speed", "faster"),
        (r"earlier|sooner|too late|comes in late", "time", "earlier"), (r"too early|wait (un)?till?|hold it till|until he says", "time", "later"), (r"get rid of|lose the|take out|remove|kill the", "remove", None)]
def echo(note, changes):
    n = note.lower(); kinds = {(c["kind"], c["how"]) for c in changes}
    if any(c["kind"] in ("undo",) for c in changes) or not changes: return ""
    for rx, k, h in ECHO:
        if re.search(rx, n) and not any(a == k and (h is None or b.startswith(h[:4])) for a, b in kinds): return f"the note says '{re.search(rx, n)[0]}', but your form has no change of kind {k}{' ' + h if h else ''}"
    for col in COLOURS[:-2]:
        if re.search(rf"\b{col}\b", n) and col not in ("night", "paper") and any(c["kind"] == "colour" for c in changes) and not any(c["how"] == col for c in changes) and not (OPT["rows"] and any(c["how"] in n for c in changes if c["kind"] == "colour")): return f"the note says {col}; the form names another colour"
    return ""

def tell(changes, assumed, refused, B):
    if refused: return f"I could not do that without risking the rest, so nothing was changed ({refused})."
    if not changes: return assumed or "I found nothing to change for that, so the video is as it was."
    part = lambda c: f"{c['kind']} {c['how']}".strip() + (f" of the {c['name']}" if c.get("name") else f" of the {c.get('target')}") + (" everywhere" if len(c["ms"]) == len(B["V"]["moments"]) else f" at {min(B['V']['moments'][n - 1]['s'] for n in c['ms']):.0f}s")
    return "Changed: " + "; ".join(map(part, changes)) + (f". I assumed: {assumed}" if assumed else ".")

def run_note(B, note, at, earlier, run, name):
    """-> {V, refused, says, form}"""
    V0 = B["V"]; fault = ""
    for tryno in (1, 2):
        raw = ask(run, "read", "haiku", read_prompt(B, V0, note, at if OPT["playhead"] else None, earlier, fault), f"{name} read{tryno}")
        try: form = parse(raw); form["_note"] = note.lower(); changes, fault = normalise(B, V0, form, at if OPT["playhead"] else None)
        except Exception: form, changes, fault = {}, [], "that was not the JSON form"
        assumed = str(form.get("assumed") or "")
        if not fault and OPT["echo"]: fault = echo(note, changes)
        if fault: continue
        if not changes: return dict(V=copy.deepcopy(V0), refused="", says=tell([], assumed, "", B), form=form)
        allowed = may(B, V0, changes)
        V1 = apply(B, V0, changes, run, name, at)
        tb, ta = M.trace(B, V0), M.trace(B, V1); ch = diff(tb, ta)
        fault = "nothing on screen changes with this form: check the target, the name and the moments" if not ch else off_screen(B, tb, ta)
        if not fault and (bad := outside(B, ch, allowed)): fault = "these would change too, though not asked: " + ", ".join(f"{k} {q}" for k, q in list(bad)[:4])
        if not fault and OPT["guard"]: fault = guard(B, V0, V1, changes)
        if not fault: return dict(V=V1, refused="", says=tell(changes, assumed, "", B), form=form)
    return dict(V=copy.deepcopy(V0), refused=fault, says=tell([], "", fault, B), form=form)
def guard(B, V0, V1, changes):
    """does the trace show what the form claims? and did nothing land on the words?"""
    tb, ta = M.trace(B, V0), M.trace(B, V1)
    for c in changes:
        ms = c["ms"]; fr = [f for n in ms for f in range(int(V0["moments"][n - 1]["s"] * 10), min(len(tb), int(V0["moments"][n - 1]["e"] * 10)))]
        rx = r"words:.*" if c.get("target") == "words" else r"thing:.*|label"
        pairs = [(tb[f][k], ta[f].get(k)) for f in fr for k in tb[f] if re.fullmatch(rx, k) and (not c.get("name") or c.get("target") == "words" or k == "label" or c["name"] in k)]
        if c["kind"] == "move" and pairs:
            a, s = {"left": ("x", -1), "right": ("x", 1), "up": ("y", -1), "down": ("y", 1)}.get(c["how"], ("x", 0))
            if not any(n and (n[a] - o[a]) * s > 20 for o, n in pairs): return f"nothing moved {c['how']}: there may be no room that way"
        if c["kind"] == "size" and pairs:
            if not any(n and (n["size"] - o["size"]) * (1 if c["how"].startswith("big") else -1) > 0 for o, n in pairs): return "nothing got " + c["how"]
        if c["kind"] in ("add", "idea") and not any(k.startswith("thing:") and ta[f][k].get("art") for f in fr for k in ta[f]): return "the new picture could not be drawn"
        if c["kind"] == "add":
            for f in fr:
                new = [v for k, v in ta[f].items() if k.startswith("thing:") and k not in tb[f]]
                for v in new:
                    for k, w in ta[f].items():
                        if k.startswith("words:") and abs(v["x"] - w["x"]) * 2 < (v["w"] + w["w"]) * .7 and abs(v["y"] - w["y"]) * 2 < (v["h"] + w["h"]) * .7: return "the new picture would lie on the words"
    return ""

# ---------- the line to beat: this afternoon's way ----------
def plain(B, note, at, earlier, run, name):
    V = B["V"]; file = json.dumps({"words": [f"{i}:{w['w']}" for i, w in enumerate(B["W"])], **V}, ensure_ascii=False, separators=(",", ":"))
    p = f"""Here is the file of a video ({B['about']}). The canvas is {B['canvas'][0]}x{B['canvas'][1]}. "moments" are the parts (a, b = first and last word number), "look" the background colour per moment,
"words" the words on screen per moment (size is a factor, dx/dy shift in pixels, enter = way in, act = what the key word does), "things" the pictures (from, to = word numbers, place, size factor, dx/dy, colour, speed normal|slow|fast, act, label printed on it, states on word numbers, beside = things standing next to it, show).
{file}
{f"An earlier note was already carried out: {chr(34)}{earlier}{chr(34)}." if earlier else ""}{f"The user was looking at second {at}." if at and OPT['playhead'] else ""}
The user's note: "{note}"
{("Colours the renderer knows: " + ", ".join(COLOURS) + ".") if OPT["playhead"] else ""}
Change the file so the note is carried out. Answer with only the whole file as JSON ("moments", "look", "words", "things")."""
    raw = ask(run, "plain", "haiku", p, name)
    try:
        V1 = parse(raw); V1 = {k: V1[k] for k in ("moments", "look", "words", "things")}; V1["moments"] = V["moments"]
        for t in V1["things"]: t.setdefault("show", True); t.setdefault("dx", 0); t.setdefault("dy", 0); t.setdefault("size", 1.0); t.setdefault("beside", []); t.setdefault("states", []); t.setdefault("label", "")
        for w in V1["words"]: w.setdefault("show", True)
        M.trace(B, V1)
    except Exception as e: return dict(V=copy.deepcopy(V), refused=f"unreadable file: {type(e).__name__}", says="", form={})
    return dict(V=V1, refused="", says="done", form={})
