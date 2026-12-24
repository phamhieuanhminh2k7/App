# THE PATH OF A NOTE on a floor video: (a) one Haiku reads it over the rows (b) code turns the form into changes, absolute numbers
# (c) code writes down what may change (d) builds the page again (e) DRAWS the touched stretch before and after and checks
# (f) one retry with the fault (g) one plain sentence. Sonnet only where something new must be drawn.
import os, re, sys, json, math, copy, time, colorsys, base64, threading
import numpy as np
from common import *
import rows as R
NAMES, rgb, colour_name = R.NAMES, R.rgb, R.colour_name
def parse(t):
    t = re.sub(r"```\w*", "", t).strip(); i = t.find("{"); return json.JSONDecoder().raw_decode(t[i:])[0]
def hexof(c): return "#%02x%02x%02x" % tuple(int(max(0, min(255, round(x)))) for x in c)
def sentences(words):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if re.search(r"[.!?]$", w["w"]) or i == len(words) - 1: out.append(cur); cur = []
    return out
def transcript(words): return "\n".join(f"[{words[s[0]]['s']:.1f} s] " + " ".join(words[i]["w"] for i in s) for s in sentences(words))
ABOUT = {"data": "a data story: how coins (income, wealth) are shared between the richest ten, middle forty and poorest fifty of 100 people", "map": "a map story about Lesotho, a country inside South Africa",
         "paper": "a words-on-screen short about folding a sheet of paper", "bees": "a words-on-screen short about bees and honey"}
def rows_of(v): return J(v.job.o("rows.json"))["rows"]
def index(v, rows, at):
    L = []
    for r in rows:
        if r["kind"] == "words" and r["name"].startswith("words on screen: ") and at is not None and not (r["born"] - 4 <= at <= r["gone"] + 4): continue
        near = "" if at is None else (" <- on screen at the second the user is looking at" if r["born"] <= at < r["gone"] else "")
        L.append(f"{r['id']} | {r['kind']}: {r['name']}" + (f" ({r['what']})" if r["what"] else "") + f" | {r['born']}-{r['gone']} s | {r['colour']} | {r['place']}" + (f" | changes at " + ", ".join(f"{s['at']} s '{s['word']}'" for s in r["states"][:5]) if r["states"] else "") + near)
    return "\n".join(L)
def read_prompt(v, rows, note, at, fault=""):
    return f"""A user of a video app wrote a note on a video. Turn the note into a small form. You change nothing yourself.
THE VIDEO: {ABOUT.get(v.name, '')}. Upright, {v.length:.0f} seconds.
THE SPOKEN WORDS:
{transcript(v.words['words'])}
EVERY THING ON SCREEN (id | kind: what | seconds | colour | place):
{index(v, rows, at)}
The user was looking at second {at} when writing.
THE NOTE: "{note}"

Answer with only this JSON:
{{"changes": [ {{"kind": "...", "items": ["i3"] or "all", "how": "...", "amount": "little|normal|much", "when": "moment|whole", "word": "a spoken word or null", "old": "words on screen now, or null", "text": "new words, or null"}} ], "assumed": "if you had to guess what was meant, one short plain sentence, else empty"}}
kind, and its "how":
 size: bigger | smaller   (every wish about how big something is, also "much bigger", "I can't read it", "it takes too much room")
 colour: one of {', '.join(NAMES)}
 move: left | right | up | down
 time: earlier | later   (word = the spoken word on which it should happen)
 speed: slower | faster
 bounce: less | more     (springy, jumpy, overshooting movement)
 from: left | right | top | bottom   (the side a thing should come in from)
 energy: calmer | livelier
 simpler                 (too busy, too much at once)
 remove
 add                     (text = what new picture is wanted)
 idea                    (draw a DIFFERENT picture for a thing: only when they ask for another picture or only say they dislike it; never for a wish about size, colour, place or movement)
 text                    (old = the words as they are now on screen, text = the new words)
 longer                  (the thing should stay on screen longer)
 look: warmer | colder | darker | lighter | serious | playful   (a mood for the whole video; items = "all")
 nothing                 (the note is about something this video does not have or cannot mean anything here; say so in "assumed")
Rules: two wishes = two changes. "items" lists the ids the note is about, only those; a thing that appears several times has several ids, take all of them unless the note means one moment. "when" is whole unless the note means only this moment. Words on screen are items of kind words.{(chr(10) + 'YOUR EARLIER FORM WAS TRIED AND REFUSED BY CODE: ' + fault + ' Give a form that avoids this (other items, a smaller amount, or kind nothing).') if fault else ''}"""

# ---------- (b) the form becomes changes ----------
FACT = {"little": 1.15, "normal": 1.35, "much": 1.7}
class Nothing(Exception): pass
def chosen(v, rows, c, at):
    ids = c.get("items"); by = {r["id"]: r for r in rows}
    L = [r for r in rows] if ids == "all" else [by[i] for i in (ids or []) if i in by]
    if not L and c["kind"] not in ("look", "add"): raise Nothing("it names nothing that is on screen")
    return L
def things_of(L): return list(dict.fromkeys(t for r in L for t in r["things"]))
def window_of(v, c, at, L):
    """the seconds the note is about"""
    a, b = min(r["born"] for r in L), max(r["gone"] for r in L)
    if c.get("when") == "moment" and at is not None:
        s = next((s for s in sentences(v.words["words"]) if v.words["words"][s[0]]["s"] - .3 <= at <= v.words["words"][s[-1]]["e"] + .6), None)
        if s: a, b = max(a, v.words["words"][s[0]]["s"]), min(b, v.words["words"][s[-1]]["e"] + .3)
    return a, b
def inter(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
def size_of(b): return max(0, b[2] - b[0]) * max(0, b[3] - b[1])
def union(B): return [min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)]
def boxes_now(things, ids, ts):
    """per second: {thing id: box} out of the before-look"""
    return {t: {i: x[0] for i, x in things[t].items() if i in ids} for t in ts if t in things}
def contrast(a, b):
    lum = lambda h: (.2126 * rgb(h)[0] + .7152 * rgb(h)[1] + .0722 * rgb(h)[2]) / 255
    return abs(lum(a) - lum(b))
def hls(h): return colorsys.rgb_to_hls(*[x / 255 for x in rgb(h)])
def recolour(cols, main, to):
    """the main colour and its shades become the new colour; a shade keeps how much lighter or darker it was"""
    h0, l0, s0 = hls(main); h1, l1, s1 = hls(to); neutral = s0 < .18 or l0 > .93 or l0 < .07; out = {}
    for c in cols:
        h, l, s = hls(c)
        near = abs(c != main) if False else None
        if neutral: same = sum((a - b) ** 2 for a, b in zip(rgb(c), rgb(main))) < 900
        else: same = s > .15 and min(abs(h - h0), 1 - abs(h - h0)) < .07
        if not same: continue
        nl = max(.03, min(.97, l1 + (l - l0) * .8)); out[c] = hexof([x * 255 for x in colorsys.hls_to_rgb(h1, nl, s1)])
    out[main] = to; return out
MOOD = {"warmer": lambda h, l, s: (h + (((.07 - h + .5) % 1) - .5) * .55, l, min(1, s * 1.05 + .08)), "colder": lambda h, l, s: (h + (((.6 - h + .5) % 1) - .5) * .6, l, min(1, s + .06)),
        "darker": lambda h, l, s: (h, l * .55 if l < .75 else l, s), "lighter": lambda h, l, s: (h, l + (1 - l) * .45 if l > .12 else l, s),
        "serious": lambda h, l, s: (h, l * .8 if l < .8 else l * .95, s * .45), "playful": lambda h, l, s: (h, min(.95, l * 1.06), min(1, s * 1.35 + .1))}

def plan(v, rows, changes, note, at, near, run, name, faults_in):
    """-> fixes, allowed ids, words (new or None), drawings, said, flags"""
    Ws = v.words["words"]; fixes, allowed, says, drawings = [], set(), [], {}; words = None; flags = {"pixels": True, "move": [], "allow_all": False, "target": set(), "text": False}
    all_cols = sorted({c for r in rows for c in r["colours"]} | {c for t in J(v.job.o("things.json")) for c in t["colours"]})
    for c in changes:
        k, how, amount = c["kind"], str(c.get("how") or "").lower(), c.get("amount") or "normal"
        if k == "nothing": continue
        if k == "look":
            if how not in MOOD: raise Nothing(f"there is no look called {how}")
            m = {x: hexof([y * 255 for y in colorsys.hls_to_rgb(*(lambda h, l, s: (h % 1, max(0, min(1, l)), max(0, min(1, s))))(*MOOD[how](*hls(x))))]) for x in all_cols}
            m = {a: b for a, b in m.items() if a != b}; allids = things_of(rows)
            fixes.append({"op": "recolor", "ids": allids, "map": m}); g = v.job.design.get("colours", {}).get("ground", "#000000").lower()
            if g in m: fixes.append({"op": "ground", "colour": m[g], "ids": []})
            allowed |= set(allids); flags["allow_all"] = True; says.append(f"made the whole video {how}"); continue
        if k == "add":
            L = []; d = draw(v, rows, c, note, at, run, name, None); fixes.append(d[0]); drawings.update(d[1]); allowed.add(d[0]["id"]); says.append(d[2]); continue
        L = chosen(v, rows, c, at); a, b = window_of(v, c, at, L); ids = things_of(L)
        if c.get("when") == "moment" and c.get("items") != "all": L = [r for r in L if r["gone"] > a and r["born"] < b] or L; ids = things_of(L)
        names = ", ".join(dict.fromkeys(short(r) for r in L[:3])) + (" and more" if len(L) > 3 else "")
        allowed |= set(ids); flags["target"] |= set(ids)
        # where these things are
        ts = [t for t in near if a - .05 <= t <= b + .05]
        vis = [[x[0] for i, x in near[t].items() if i in ids and x[1] > .5 and x[0][2] > x[0][0]] for t in ts]; vis = [union(x) for x in vis if x]
        U = sorted(vis, key=size_of)[int(len(vis) * .9)] if vis else union([r["box"] for r in L])
        if k == "size":
            f = FACT.get(amount, 1.35); f = f if how.startswith("big") else 1 / f
            worst = union(vis) if vis else U; cx, cy = (U[0] + U[2]) / 2, (U[1] + U[3]) / 2; W, H = v.W, v.H; dx = dy = 0; note_ = ""
            if L[0]["kind"] == "background" or all(r["kind"] == "map" for r in L): raise Nothing("that fills the whole picture already")
            if f > 1:
                room = min(.96 * W / max(1, worst[2] - worst[0]), .92 * H / max(1, worst[3] - worst[1]))
                if room < 1.07: raise Nothing(f"{names} already reaches across the picture")
                if f > room: f = room; note_ = " (as far as the frame allows)"
                nb = [cx + (worst[0] - cx) * f, cy + (worst[1] - cy) * f, cx + (worst[2] - cx) * f, cy + (worst[3] - cy) * f]
                dx = max(0, .02 * W - nb[0]) - max(0, nb[2] - .98 * W) if (nb[0] < 0 or nb[2] > W) else 0; dy = max(0, .02 * H - nb[1]) - max(0, nb[3] - .98 * H) if (nb[1] < 0 or nb[3] > H) else 0
                # neighbours, by the layout's own rule: they step up or down out of the way
                moved, seen_ = {}, set()
                for t in ts:
                    inside = [x[0] for i, x in near[t].items() if i in ids and x[1] > .5]
                    if not inside: continue
                    g = union(inside); g2 = [cx + (g[0] - cx) * f + dx, cy + (g[1] - cy) * f + dy, cx + (g[2] - cx) * f + dx, cy + (g[3] - cy) * f + dy]
                    for i, x in near[t].items():
                        bx = x[0]
                        if i in ids or x[1] < .5 or size_of(bx) > .5 * W * H or size_of(bx) < 1 or inter(bx, g) > .1 * size_of(bx) or inter(bx, g2) < .08 * size_of(bx): continue
                        mv = (g2[1] - 16 - bx[3]) if (bx[1] + bx[3]) / 2 < (g[1] + g[3]) / 2 else (g2[3] + 16 - bx[1])
                        if abs(mv) > abs(moved.get(i, 0)): moved[i] = mv; seen_.add(i)
                for i, mv in moved.items():
                    row = next(r for r in rows if i in r["things"]); group = row["things"] if row["kind"] == "words" else [i]
                    bx = union([near[t][j][0] for t in near for j in group if j in near[t] and j == i] or [[0, 0, 0, 0]])
                    if bx[1] + mv < .01 * H or bx[3] + mv > .99 * H: continue          # no room: the check will say what is covered
                    for j in group:
                        if not any(x.get("op") == "shift" and x["ids"] == [j] for x in fixes): fixes.append({"op": "shift", "ids": [j], "dx": 0, "dy": round(mv)}); allowed.add(j)
                if moved: note_ += "; what was in the way stepped aside"
            fixes.append({"op": "scale", "ids": ids, "k": round(f, 3), "cx": round(cx), "cy": round(cy)})
            if dx or dy: fixes.append({"op": "shift", "ids": ids, "dx": round(dx), "dy": round(dy)})
            says.append(f"made {names} {'bigger' if f > 1 else 'smaller'}, x{f:.2f}{note_}")
        elif k == "colour":
            to = NAMES.get(how) or next((NAMES[n] for n in NAMES if n in how), None)
            if not to: raise Nothing(f"I do not know the colour {how}")
            if all(r["kind"] == "background" for r in L):
                g = L[0]["colours"]; m = {x: to for x in set(g) | {t_ for t in J(v.job.o("things.json")) if t["id"] in ids for t_ in t["colours"]}}
                fixes.append({"op": "recolor", "ids": ids, "map": m}); fixes.append({"op": "ground", "colour": to, "ids": []})
                flip = {}
                for t in J(v.job.o("things.json")):
                    if t["kind"] == "text" and t["born"] < b and t["gone"] > a and t["colours"] and contrast(t["colours"][0], to) < .3:
                        new = "#141418" if contrast("#141418", to) > contrast("#f4f1e8", to) else "#f4f1e8"; fixes.append({"op": "recolor", "ids": [t["id"]], "map": {t["colours"][0]: new}}); allowed.add(t["id"])
                flags["allow_all"] = True
            else:
                per = {}
                for r in L:
                    cols = sorted({x for t in J(v.job.o("things.json")) if t["id"] in r["things"] for x in t["colours"]} | set(r["colours"]))
                    if r["kind"] == "words": m = {x: to for x in cols}
                    else: m = recolour(cols, r["colours"][0], to) if r["colours"] else {}
                    if m: fixes.append({"op": "recolor", "ids": r["things"], "map": m})
            says.append(f"turned {names} {how}")
        elif k == "move":
            f = FACT.get(amount, 1.35) / 1.35; W, H = v.W, v.H
            dx = {"left": -.13, "right": .13}.get(how, 0) * W * f; dy = {"up": -.09, "down": .09}.get(how, 0) * H * f
            if not (dx or dy): raise Nothing(f"I do not know the direction {how}")
            w = union(vis) if vis else U
            dx = max(min(dx, max(0, .99 * W - w[2])), min(0, .01 * W - w[0])); dy = max(min(dy, max(0, .99 * H - w[3])), min(0, .01 * H - w[1]))
            if abs(dx) < 15 and abs(dy) < 15: raise Nothing(f"there is no room to move {names} {how}")
            fixes.append({"op": "shift", "ids": ids, "dx": round(dx), "dy": round(dy)}); says.append(f"moved {names} {how}")
        elif k == "time":
            sign = -1 if how.startswith("earl") else 1; word = re.sub(r"[^\w]", "", str(c.get("word") or "").lower().split()[-1]) if c.get("word") else ""
            hits = [i for i, x in enumerate(Ws) if word and re.sub(r"[^\w]", "", x["w"].lower()) == word]
            evs = [(s["at"], r) for r in L for s in r["states"]]
            to = None
            if hits:
                ref = a; i = min(hits, key=lambda i: (0 if (Ws[i]["s"] - ref) * sign > 0 else 1, abs(Ws[i]["s"] - ref))); to = Ws[i]["s"]
            state = None
            if evs:
                pick = [s for s in evs if to is None or (to - s[0]) * sign > 0]
                if pick and (to is None and at is not None and any(abs(s[0] - at) < 2 for s in pick) or to is not None and min(abs(s[0] - to) for s in pick) < min(abs(r["born"] - to) for r in L)):
                    state = min(pick, key=lambda s: abs(s[0] - (to if to is not None else at)))[0]
            ref = state if state is not None else min(r["born"] for r in L)
            dt = (to - ref) if to is not None else .8 * sign
            if dt * sign <= .05: dt = .8 * sign
            if ref + dt < 0: dt = -ref
            if abs(dt) < .1: raise Nothing(f"{names} is there from the first second")
            fixes.append({"op": "time", "ids": ids, "dt": round(dt, 2), **({"at": state} if state is not None else {})}); flags["move"].append(("time", sign)); says.append(f"{names} now happens {abs(dt):.1f} s {'earlier' if sign < 0 else 'later'}")
        elif k == "speed":
            slow = how.startswith("slow"); f = FACT.get(amount, 1.35) * 1.25; fixes += pace(L, at, round(f if slow else 1 / f, 2)); flags["move"].append(("speed", 1 if slow else -1)); says.append(f"made the movement of {names} {'slower' if slow else 'faster'}")
        elif k == "bounce":
            less = how.startswith("less")
            fixes.append({"op": "ease", "ids": ids, "from": ["spring", "back"] if less else ["out", "inout"], "to": "out" if less else "back"}); flags["move"].append(("bounce", -1 if less else 1)); says.append(f"{names} moves with {'less' if less else 'more'} bounce")
        elif k == "from":
            side = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1)}.get(how)
            if not side: raise Nothing(f"I do not know the side {how}")
            for r in L:
                w = r["box"]; dx = -(w[2] + 20) if side[0] < 0 else (v.W - w[0] + 20) if side[0] > 0 else 0; dy = -(w[3] + 20) if side[1] < 0 else (v.H - w[1] + 20) if side[1] > 0 else 0
                born = max(r["born"], 0); fixes.append({"op": "enter", "ids": r["things"], "at": born, "dur": .7, "dx": dx, "dy": dy})
            flags["move"].append(("from", how)); says.append(f"{names} now comes in from the {how}")
        elif k == "energy":
            calm = how.startswith("calm"); fixes += pace(L, at, 1.7 if calm else .6); fixes.append({"op": "ease", "ids": ids, "from": ["spring", "back"] if calm else ["out", "inout", "linear"], "to": "inout" if calm else "back"})
            flags["move"].append(("energy", -1 if calm else 1)); says.append(f"made {names} {'calmer' if calm else 'livelier'}")
        elif k == "simpler":
            t = at if at is not None else (a + b) / 2; here = [r for r in rows if r["born"] <= t < r["gone"] and r["kind"] not in ("background", "words", "map")]
            pool = [r for r in here if r in L] or here
            if len(here) >= 2:
                drop = sorted(pool if len(pool) < len(here) else pool, key=lambda r: (r["kind"] not in ("text", "number"), size_of(r["box"])))[0]
                if drop["kind"] == "number" and size_of(drop["box"]) > .05 * v.W * v.H and len(here) > 1: drop = min(here, key=lambda r: size_of(r["box"]))
                fixes.append({"op": "hide", "ids": drop["things"]}); allowed |= set(drop["things"]); says.append(f"simpler: took away {short(drop)} (there were {len(here)} things at once)")
            elif any(r["states"] for r in pool):
                fixes.append({"op": "stretch", "ids": things_of(pool), "f": 1.7}); fixes.append({"op": "ease", "ids": things_of(pool), "from": ["spring", "back"], "to": "inout"}); allowed |= set(things_of(pool)); says.append("simpler: less movement, since only one thing is on screen")
            else:
                r = pool[0] if pool else L[0]; cols = sorted({x for t_ in J(v.job.o("things.json")) if t_["id"] in r["things"] for x in t_["colours"]} | set(r["colours"]))
                if len(cols) < 3: raise Nothing("there is only one plain thing on screen there")
                m = {x: (cols and r["colours"][0]) for x in cols if contrast(x, r["colours"][0]) < .2}; fixes.append({"op": "recolor", "ids": r["things"], "map": m}); allowed |= set(r["things"]); says.append("simpler: fewer colours in it")
        elif k == "remove":
            if any(r["kind"] == "background" for r in L): raise Nothing("the background cannot be taken away; I can change its colour")
            fixes.append({"op": "hide", "ids": ids}); says.append(f"took away {names}")
        elif k == "longer":
            g = max(r["gone"] for r in L)
            if g >= v.length - .1: raise Nothing(f"{names} already stays to the end")
            s = next((s for s in sentences(Ws) if Ws[s[0]]["s"] >= g - .3), None); till = min(v.length, (Ws[s[-1]]["e"] + .3) if s else v.length)
            till = min(till, g + 4)
            fixes.append({"op": "until", "ids": things_of([r for r in L if r["gone"] >= g - .1]), "t": round(till, 2)}); says.append(f"{names} stays {till - g:.1f} s longer")
        elif k == "text":
            old, new = str(c.get("old") or "").strip(), str(c.get("text") or "").strip()
            if not old or not new: raise Nothing("I could not tell which words should become which")
            o_, n_ = old.split(), new.split(); bare = lambda x: re.sub(r"[^\w%]", "", x.lower())
            while len(o_) > 1 and len(n_) > 1 and bare(o_[0]) == bare(n_[0]): o_, n_ = o_[1:], n_[1:]
            while len(o_) > 1 and len(n_) > 1 and bare(o_[-1]) == bare(n_[-1]): o_, n_ = o_[:-1], n_[:-1]
            old, new = " ".join(o_).strip(".,!?"), " ".join(n_).strip(".,!?")
            T = J(v.job.o("things.json")); hit = [t["id"] for t in T if t["kind"] == "text" and any(old.lower() in x.lower() for x in t["texts"])]
            words = copy.deepcopy(v.words); n_said = 0; norm = lambda x: re.sub(r"[^\w%]", "", x.lower()); want = [norm(x) for x in old.split()]
            for i in range(len(words["words"]) - len(want) + 1):
                if [norm(x["w"]) for x in words["words"][i:i + len(want)]] == want:
                    punct = re.search(r"[.!?,:;]*$", words["words"][i + len(want) - 1]["w"])[0]; parts = new.split()
                    for j in range(len(want)):
                        piece = " ".join(parts[j:j + 1]) if j < len(want) - 1 else " ".join(parts[j:])
                        words["words"][i + j]["w"] = (piece or "") + (punct if j == len(want) - 1 else "")
                    n_said += 1
                    grow = (len(new) - len(old)) * .055
                    for x in words["words"][i + len(want):]: x["s"] = round(x["s"] + grow, 2); x["e"] = round(x["e"] + grow, 2)
                    words["words"][i + len(want) - 1]["e"] = round(words["words"][i + len(want) - 1]["e"] + grow, 2); words["length"] = round(words["length"] + max(0, grow), 2)
                    break
            if not hit and not n_said: raise Nothing(f"the words '{old}' are not on screen")
            if hit: fixes.append({"op": "text", "ids": hit, "old": old, "text": new.upper() if any(x.isupper() and len(x) > 1 for t in T if t["id"] in hit for x in t["texts"]) else new})
            allowed |= set(hit) | {t["id"] for t in T if t["kind"] == "text"}; flags["text"] = (old, new, n_said)
            if not n_said: words = None
            says.append(f"changed '{old}' to '{new}' on screen" + (" (the voice still says the old words: that line has to be recorded again, and the seconds after it will move)" if n_said else ""))
        elif k == "idea":
            r = next((r for r in L if r["born"] <= (at or r["born"]) < r["gone"]), L[0])
            if r["kind"] in ("background", "map", "words"): raise Nothing(f"I can draw another picture for a thing, not for {short(r)}")
            d = draw(v, rows, c, note, at, run, name, r); fixes.append({"op": "hide", "ids": r["things"]}); fixes.append(d[0]); drawings.update(d[1]); allowed |= set(r["things"]) | {d[0]["id"]}; says.append(d[2])
        else: raise Nothing(f"I do not know how to do '{k}'")
    return fixes, allowed, words, drawings, says, flags
def pace(L, at, f):
    """slower or faster: what was scheduled is stretched; a recorded drawing has its own time warped round the second meant"""
    out = []; rec = [r for r in L if r["kind"] == "drawing"]; rest = [r for r in L if r["kind"] != "drawing"]
    if rest: out.append({"op": "stretch", "ids": things_of(rest), "f": f})
    for r in rec:
        near = at if at is not None and r["born"] <= at < r["gone"] else (r["states"][0]["at"] if r["states"] else (r["born"] + r["gone"]) / 2)
        a = max(r["born"], near - 1.0); b = min(r["gone"], a + 2.2)
        out.append({"op": "warp", "ids": r["things"], "a": round(a, 2), "b": round(b, 2), "f": f})
    return out
def short(r):
    n = r["name"].replace("drawing of the ", "the ").replace("words on screen: ", "the words '").replace("the words on screen (subtitles)", "the subtitles")
    n = re.sub(r"^text ", "the ", n); n = re.sub(r"^\d+ x ", "the ", n)
    return (n[:34] + "'") if n.startswith("the words '") else n[:40]

# ---------- the one seat that draws: the drawer skill's form, its checks and its one retry ----------
DRAWER = os.path.join(HERE, "../the drawer 2"); _draw_lock = threading.Lock()
def drawer():
    sys.path.append(DRAWER) if DRAWER not in sys.path else None
    import form, piececheck
    return form, piececheck
def piece_of(t, ident):
    t = re.sub(r"```\w*", "", t); i = t.find("KINDS["); 
    if i < 0: return ""
    code = t[i:].split("\n=== ")[0].strip(); return re.sub(r'KINDS\[\s*["\'][^"\']+["\']\s*\]', f'KINDS["{ident}"]', code, count=1)
def draw(v, rows, c, note, at, run, name, old):
    form, check = drawer()
    moment = next((s for s in sentences(v.words["words"]) if v.words["words"][s[-1]]["e"] >= (at or 0)), sentences(v.words["words"])[-1])
    said = " ".join(v.words["words"][i]["w"] for i in moment); want = c.get("text") or note
    ident = "new_" + re.sub(r"\W+", "_", name)
    what = (f"a picture for a video ({ABOUT.get(v.name)}) while the narrator says \"{said}\". " +
            (f"It takes the place of: {old['name']} ({old['what']}). The user does not like that one; their note: \"{note}\". Draw a clearly DIFFERENT idea for the same moment, not a repaint." if old else f"A small new picture the user asks for: {want}. Their note: \"{note}\"."))
    spec = {"id": ident, "kind": "note", "what": what, "states": [("first", "the thing, whole and clear"), ("second", "the same thing a moment later: something on it has visibly moved, grown or opened")], "moves": "one clear movement from the first state to the second", "needs": "none (no inputs, no words)", "A": {}, "B": {}}
    # the video's own colours
    ground = next((r["colours"][0] for r in rows if r["kind"] == "background" and r["colours"]), v.job.design.get("colours", {}).get("ground", "#101014"))
    ground = v.job.design.get("colours", {}).get("ground") or ground
    if ground in ("#000000",) and v.name in ("paper", "bees"): ground = next((r["colours"][0] for r in rows if r["kind"] == "background" and r["born"] <= (at or 0) < r["gone"] + 99 and r["colours"]), ground)
    cols = [r["colours"][0] for r in rows if r["kind"] not in ("background",) and r["colours"]]
    good = list(dict.fromkeys([x for x in cols if contrast(x, ground) > .2 and hls(x)[2] > .4] + ["#ffd23f", "#e0402a", "#2f62ff", "#f4f1e8"]))
    pal = {"ground": ground, "ink": "#16161a", "paper": "#f4f1e8", "accent": good[0], "second": next((x for x in good[1:] if contrast(x, good[0]) > .1 and contrast(x, ground) > .15), "#2e7d6b"), "third": "#ff9e6b"}
    d = f"{run}/draw {name}"; os.makedirs(f"{d}/pieces", exist_ok=True); order = form.order("h", [spec]).replace("example inputs of one video: {}", "no inputs")
    code, faults, t = "", [], ""
    for n in (1, 2):
        p = order + (f"\n\nYOUR CODE BEFORE:\n{code}\n\nCode ran it on every frame and found:\n" + "\n".join(f"- {k} {w}: {m}" for k, w, m in faults) + "\nMend these, keep the rest. Answer with the whole corrected piece." if faults else "")
        r = role_run.call(run, f"drawer|{name}", "sonnet", p, f"{d}/answer{n}.txt", timeout=600); new = piece_of(r["text"], ident)
        if not new: faults = faults or [("LOAD", "", "no KINDS piece in the answer")]; continue
        open(f"{d}/pieces/{ident}.js", "w", encoding="utf-8", newline="\n").write(new)
        with _draw_lock:
            check.PAL["A"] = pal; frames, settled = check.timeline(spec, "A"); check.build(d, [ident])
            R_ = check.shoot(d, [{"id": ident, "tag": "A", "frames": frames, "shots": settled}], "the fix 2: check a new drawing")
            F, _ = check.analyse(spec, "A", R_[0])
        for x in ("frames.json", "jobs.json", "page.html"): os.path.exists(f"{d}/{x}") and os.remove(f"{d}/{x}")
        if code and len({x[0] for x in F}) > len({x[0] for x in faults}): break              # a worse second try is not taken
        code, faults = new, F
        if not faults: break
    if not code or any(k in ("LOAD", "CRASH") for k, _, _ in faults): raise Nothing("the new picture could not be drawn")
    t0 = at or 0; here = [r for r in rows if r["born"] <= t0 < r["gone"] and r["kind"] not in ("background", "map")]
    if old: box, born, gone = old["box"], old["born"], old["gone"]
    else:
        s = .3 * v.W; spots = [(x * v.W, y * v.H) for x in (.2, .5, .8) for y in (.16, .34, .55, .74)]
        x, y = min(spots, key=lambda p: (sum(inter([p[0] - s / 2, p[1] - s / 2, p[0] + s / 2, p[1] + s / 2], r["box"]) for r in here), abs(p[0] - v.W / 2)))
        box = [x - s / 2, y - s / 2, x + s / 2, y + s / 2]; born, gone = max(0, v.words["words"][moment[0]]["s"]), min(v.length, v.words["words"][moment[-1]]["e"] + .8)
    side = max(300, min(v.W * .9, max(box[2] - box[0], box[3] - box[1])))
    cx = max(side / 2, min(v.W - side / 2, (box[0] + box[2]) / 2)); cy = max(side / 2, min(v.H - side / 2, (box[1] + box[3]) / 2))
    fix = {"op": "add", "id": ident, "ids": [ident], "kind": ident, "code": code, "at": born, "gone": gone, "how": "pop", "props": {"x": round(cx), "y": round(cy), "w": round(side), "h": round(side), "s": 0, "t": 0, "col": pal, "z": 20},
           "keys": [{"p": {"s": 1}, "t": born + .5, "d": max(.6, min(2.0, (gone - born) / 2))}], "left": [f"{k} {w}" for k, w, _ in faults]}
    return fix, {}, (f"drew a new picture instead of {short(old)}; the old one is kept" if old else "added a new picture") + (" (my checks still find a fault in it)" if faults else "")

# ---------- (e) the drawn check ----------
def times_for(v, a, b, fine):
    a, b = max(0, a - .3), min(v.length - .05, b + .3); step = .1 if fine or b - a < 12 else .2 if b - a < 25 else .35
    return [round(a + i * step, 2) for i in range(int((b - a) / step) + 1)]
def still_times(v, a, b, at):
    L = [a - .25, a + .2, a + (b - a) * .4, a + (b - a) * .75, b - .15]
    if at is not None and a - 1 <= at <= b + 1: L.append(at)
    return sorted({round(max(0, min(v.length - .05, t)), 2) for t in L})
def as_map(res): return {r["t"]: {x[0]: x[1:] for x in r["items"]} for r in res["boxes"]}

def check(v, B, A, ims_b, ims_a, ts, allowed, flags, added):
    """B, A: {t: {id: [box, alpha, colours, text, size]}} -> fault or ''"""
    W, H = v.W, v.H
    changed_boxes = any(B[t] != A.get(t) for t in B)
    diffs = [(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).sum(2) > 40) for a, b in zip(ims_b, ims_a)]
    if not any(d.mean() > .0012 for d in diffs) and not flags["move"]: return "nothing anyone could see changes on screen"
    if not changed_boxes: return "there is no bounce in it to take away" if any(m[0] == "bounce" for m in flags["move"]) else "nothing on screen changes"
    # outside what was asked: by the pieces' own boxes
    other = {}
    for t in B:
        if flags["allow_all"] or flags["text"]: break
        for i in set(B[t]) | set(A[t]):
            if i in allowed: continue
            x, y = B[t].get(i), A[t].get(i)
            if x is None or y is None or max(abs(p - q) for p, q in zip(x[0], y[0])) > 3 or abs(x[1] - y[1]) > .06 or x[2] != y[2] or x[3] != y[3]: other[i] = other.get(i, 0) + 1
    other = [i for i, n in other.items() if n > 2]
    if other: return f"things that were not asked about would change too ({', '.join(other[:3])})"
    # off the screen, below the least size, words pushed under a thing
    def over(b): return (max(0, -b[0]) + max(0, b[2] - W)) / max(1, b[2] - b[0]) + (max(0, -b[1]) + max(0, b[3] - H)) / max(1, b[3] - b[1])
    off, tiny, under = {}, {}, {}
    entering = any(m[0] == "from" for m in flags["move"])
    for t in A:
        was = B.get(t, {})
        worst_was = max([over(x[0]) for i, x in was.items() if i in allowed and x[1] > .5] or [0])
        for i, x in A[t].items():
            if x[1] < .5 or size_of(x[0]) <= 0: continue
            y = was.get(i)
            if i in allowed and not entering:
                if (x[0][2] - x[0][0]) < 1.05 * W and over(x[0]) > max(.06, (over(y[0]) if y and y[1] > .5 else worst_was) + .05): off[i] = off.get(i, 0) + 1
            if x[3] and i in allowed and x[4] and x[4] < .016 * H and (not y or x[4] < y[4] - 1): tiny[i] = tiny.get(i, 0) + 1
            if x[3]:                                                     # a word
                def lies(S, bx): return min(1, sum(inter(bx, z[0]) for j, z in S.items() if j != i and not z[3] and z[1] >= .5 and size_of(z[0]) <= .6 * W * H and (i in allowed or j in allowed)) / max(1, size_of(bx)))
                if lies(A[t], x[0]) > .35 and (not y or lies(was, y[0]) < .15): under[i] = under.get(i, 0) + 1
    n = max(2, int(.04 * len(A)))
    if any(c > n for c in off.values()): return "something would run off the screen"
    if any(c > 2 for c in tiny.values()): return "words would become too small to read"
    if any(c > n + 2 for c in under.values()): return "words would end up lying on a picture"
    # two words on each other
    clash = 0
    for t in A:
        ws = [(i, x) for i, x in A[t].items() if x[3] and x[1] > .7]
        for i, x in ws:
            for j, y in ws:
                if i < j and (i in allowed or j in allowed) and inter(x[0], y[0]) > .3 * min(size_of(x[0]), size_of(y[0])):
                    o, p = B.get(t, {}).get(i), B.get(t, {}).get(j)
                    if not (o and p and inter(o[0], p[0]) > .2 * min(size_of(o[0]), size_of(p[0]))): clash += 1
    if clash > n + 2: return "words would lie on other words"
    # outside the allowed boxes, by pixels (for what the boxes cannot tell)
    if not flags["allow_all"] and not flags["text"]:
        for t_i, (t, d) in enumerate(zip(ts, diffs)):
            k = d.shape[1] / W; key = min(A, key=lambda q: abs(q - t))
            if abs(key - t) > .06: continue
            mask = np.zeros(d.shape, bool)
            for S in (B[key], A[key]):
                for i, x in S.items():
                    if i in allowed:
                        x0, y0, x1, y1 = [q * k for q in x[0]]; mask[max(0, int(y0) - 8):max(0, int(y1) + 9), max(0, int(x0) - 8):max(0, int(x1) + 9)] = True
            if (d & ~mask).mean() > .01: return "the picture would change outside the things asked about"
    # movement: measured on the boxes
    for m in flags["move"]:
        tg = flags["target"]; kind = m[0]
        if kind in ("speed", "energy") and flags.get("warp"):          # a recorded drawing: slower or faster by construction; it only has to show
            if not any(d.mean() > .0012 for d in diffs): return "the movement there is too small for the change to be seen"
            continue
        def moving(S):
            T = sorted(S); n_ = 0
            for p, q in zip(T, T[1:]):
                if any(i in S[p] and i in S[q] and (max(abs(a - b) for a, b in zip(S[p][i][0], S[q][i][0])) > 2 or abs(S[p][i][1] - S[q][i][1]) > .04) for i in tg): n_ += 1
                elif any((i in S[p]) != (i in S[q]) for i in tg): n_ += 1
            return n_
        def path(S):
            T = sorted(S); d_ = 0.0
            for p, q in zip(T, T[1:]):
                d_ += sum(sum(abs(a - b) for a, b in zip(S[p][i][0], S[q][i][0])) for i in tg if i in S[p] and i in S[q])
            return d_
        def first(S): return next((t for t in sorted(S) if any(i in S[t] and S[t][i][1] > .5 for i in tg)), None)
        if kind == "speed":
            a_, b_ = moving(B), moving(A)
            if not a_: return "this thing does not move, so it cannot be made slower or faster"
            if m[1] > 0 and b_ < a_ * 1.15 or m[1] < 0 and b_ > a_ * .87: return "the movement would be no " + ("slower" if m[1] > 0 else "faster") + " (it is fixed by how it was made)"
        if kind == "energy":
            if moving(B) == 0: return "this thing does not move, so it cannot be calmer or livelier"
            if abs(moving(A) - moving(B)) < max(2, .12 * moving(B)) and abs(path(A) - path(B)) < .08 * max(1, path(B)): return "the movement would look the same"
        if kind == "bounce":
            if m[1] < 0 and path(A) > path(B) * .97 or m[1] > 0 and path(A) < path(B) * 1.02: return "there is no bounce in it to take away" if m[1] < 0 else "it would not bounce more"
        if kind == "time":
            a_, b_ = first(B), first(A)
            def change(S): return [t for t in sorted(S) if S[t] and any(S[t].get(i) != B.get(t, {}).get(i) for i in tg)]
            if not change(A): return "nothing would happen at another second"
        if kind == "from":
            t_ = first(A)
            if t_ is None: return "it would not be seen"
            later = next((t for t in sorted(A) if t >= t_ + .8), max(A))
            i = next((i for i in tg if i in A[t_] and i in A[later]), None)
            if i:
                p, q = A[t_][i][0], A[later][i][0]; ax, s_ = {"left": (0, -1), "right": (0, 1), "top": (1, -1), "bottom": (1, 1)}[m[1]]
                if (p[ax] - q[ax]) * s_ < 80: return f"it would not be seen coming from the {m[1]}"
    return ""

# ---------- the whole path ----------
def apply_and_check(v, rows, changes, note, at, run, name, do_check=True, extra=None):
    """-> dict(fixes, words, drawings, says, fault, sec_check, stills_before, stills_after, stills_t)"""
    base = v.job.o("page.html"); ws = v.words["words"]
    ids_all, lo, hi = [], [], []
    for c in changes:
        try: L = chosen(v, rows, c, at)
        except Nothing: continue
        if L and c["kind"] not in ("add",): a, b = window_of(v, c, at, L); lo.append(a); hi.append(b)
        if c["kind"] in ("add", "simpler") or not L: lo.append(max(0, (at or 0) - 3)); hi.append(min(v.length, (at or 0) + 4))
    a, b = (min(lo), max(hi)) if lo else (max(0, (at or 0) - 3), min(v.length, (at or 0) + 4))
    if any(c["kind"] in ("longer", "time", "text") for c in changes): b = min(v.length, b + 4); a = max(0, a - 3)
    fine = any(c["kind"] in ("speed", "bounce", "from", "energy") for c in changes) and b - a < 25
    ts = times_for(v, a, b, fine); st = still_times(v, a, b, at); secs = 0.0; wait = 0.0
    bx = sorted(set(ts) | set(st))
    (rb,), s, w = see.look([{"page": base, "boxes": bx, "stills": st}], "drawn check: before"); secs += s; wait += w
    B = as_map(rb); t0 = time.time()
    try:
        fixes, allowed, words, drawings, says, flags = plan(v, rows, changes, note, at, B, run, name, None)
    except Nothing as e: return {"fault": str(e), "plain": True, "sec_check": secs}
    draw_s = 0
    if not fixes and not words and any(c["kind"] == "bounce" for c in changes): return {"fault": "there is no bounce in it to take away", "plain": True, "sec_check": secs}
    if not fixes and not words: return {"fault": "there is nothing to change for that", "plain": True, "sec_check": secs}
    warps = [f for f in fixes if f["op"] == "warp"]
    if warps:
        flags["warp"] = True; st = sorted(set(st) | {round(min(v.length - .05, f["a"] + (f["b"] - f["a"]) * q), 2) for f in warps[:2] for q in (.35, .7)}); bx = sorted(set(ts) | set(st))
        (rb,), s, w = see.look([{"page": base, "boxes": bx, "stills": st}], "drawn check: before again"); secs += s; wait += w; B = as_map(rb)
    t0 = time.time(); after = v.page(f"after {re.sub(r'[^\w]+', '_', run[-20:] + name)}.html", fixes, words, drawings); secs += time.time() - t0
    (ra,), s, w = see.look([{"page": after, "boxes": bx, "stills": st}], "drawn check: after"); secs += s; wait += w
    A = as_map(ra); os.remove(after); t0 = time.time()
    ims_b = [see.image(x) for x in rb["stills"]]; ims_a = [see.image(x) for x in ra["stills"]]
    fault = ""
    if ra["faults"] and ra["faults"] != rb["faults"]: fault = "the page breaks: " + str(ra["faults"][-1])[:100]
    if not fault and do_check: fault = check(v, B, A, ims_b, ims_a, st, allowed, flags, drawings)
    secs += time.time() - t0
    # the two seconds that differ most, for the judge
    d = [float((np.abs(np.asarray(x, np.int16) - np.asarray(y, np.int16)).sum(2) > 40).mean()) for x, y in zip(ims_b, ims_a)]
    pick = sorted(sorted(range(len(st)), key=lambda i: -d[i])[:2])
    return {"fixes": fixes, "words": words, "drawings": drawings, "says": says, "fault": fault, "sec_check": secs, "wait": wait, "stills": [[st[i] for i in pick], [rb["stills"][i] for i in pick], [ra["stills"][i] for i in pick]], "move": flags["move"], "allowed": sorted(allowed)[:50]}
def read(v, rows, note, at, run, name, n, fault=""):
    out = f"{run}/{name} read{n}.txt"
    if os.path.exists(out): return open(out, encoding="utf-8").read(), 0.0
    r = role_run.call(run, f"read|{name}", "haiku", read_prompt(v, rows, note, at, fault), out, effort="low", timeout=300)
    return r["text"], r["seconds"]
def run_note(v, rows, note, at, run, name):
    """-> verdict parts: refused (sentence) or applied; seconds model and check"""
    fault, sec_m, sec_c, wait, res, form = "", 0.0, 0.0, 0.0, None, {}
    for n in (1, 2):
        t, s = read(v, rows, note, at, run, name, n, fault); sec_m += s
        try: form = parse(t); changes = [dict(c, kind=str(c.get("kind", "")).lower()) for c in form.get("changes") or [] if str(c.get("kind", "")).lower() != "nothing"]
        except Exception: fault = "that was not the JSON form."; continue
        if not changes: return {"refused": True, "says": form.get("assumed") or "I found nothing on screen to change for that, so the video is as it was.", "form": form, "sec_model": sec_m, "sec_check": sec_c, "why": "nothing", "tries": n}
        t1 = time.time(); dm = 0
        res = apply_and_check(v, rows, changes, note, at, run, name)
        sec_c += res.get("sec_check", 0); wait += res.get("wait", 0); fault = res["fault"]
        if not fault: break
        fault = fault + "."
    out = {"form": form, "sec_model": sec_m, "sec_check": sec_c, "wait": wait, "tries": n}
    if fault: return dict(out, refused=True, why=fault, says=f"I could not do that without harming the video, so nothing was changed: {fault}")
    said = "; ".join(res["says"]); said = said[0].upper() + said[1:] + "." + (f" I assumed: {form['assumed']}" if form.get("assumed") else "")
    return dict(out, refused=False, says=said, **{k: res[k] for k in ("fixes", "words", "stills", "move", "drawings")})
