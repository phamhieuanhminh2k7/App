# WORDS D: words on screen with ONE CARRIED THING.  Opus plans once (table), Sonnet draws the thing once, Haiku fills, code does the rest.
#   python flow.py make RUN TIMES.json     | build RUN | check RUN | look RUN out.png [seconds,..] | video RUN out.mp4 | fix RUN NEWRUN "note"
import sys, os, json, re, shutil, time, math, copy
HERE = os.path.dirname(os.path.relpath(__file__)) or "."
sys.path.insert(0, "tools"); sys.path.insert(0, "engine"); sys.path.insert(0, HERE)
import role_run, safe, stage, kin
import numpy as np
from concurrent.futures import ThreadPoolExecutor
plain, LITTLE, FPS = kin.plain, kin.LITTLE, 30
TEXT = {"paper": ("#16161A", "#D9301A"), "night": ("#F2EEE6", "#FF6A45"), "blue": ("#FFFFFF", "#FFD84A"), "green": ("#F4EFD9", "#FFB52E"), "black": ("#FFFFFF", "#FFC400"),
        "cream": ("#3A1D10", "#C8431A"), "brown": ("#FFF1DC", "#FF9A3C"), "orange": ("#FFF6E8", "#FFE08A"), "wine": ("#FFEFE2", "#FFB347"), "sky": ("#12131A", "#B3261E")}
CATALOGUE = {
 "CARRIER": "holds ONE thing through the whole video (it never leaves or jumps): its form at each phrase, changing on a spoken word; true-size things standing beside it; a word printed on it; a word that lands on it and presses it, it springs, shakes or is hit",
 "LAYOUT": "groups the words of a phrase into lines (code does sizes and places)",
 "WORDS": "one act on the key word that shows the meaning: strike (denied), punch (a beat), split (cut apart), lift (rises), lean (gives way)"}
def jdump(x, f): os.makedirs(os.path.dirname(f) or ".", exist_ok=True); json.dump(x, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def jload(f): return json.load(open(f, encoding="utf-8"))
def parse(t):
    t = re.sub(r"```\w*", "", t).strip(); a = min([i for i in (t.find("{"), t.find("[")) if i >= 0] or [0]); return json.JSONDecoder().raw_decode(t[a:])[0]
def units(W):
    U, cur = [], []
    for i, w in enumerate(W):
        cur.append(i); n = W[i + 1] if i + 1 < len(W) else None
        if n is None or (re.search(r"[.!?:,;]$", w["w"]) and n["s"] - w["s"] >= .4 and n["s"] - W[cur[0]]["s"] >= .6): U.append(cur); cur = []
    return U

class Run:
    def __init__(s, name, times=None):
        s.dir = f"{HERE}/runs/{name}"; os.makedirs(s.dir, exist_ok=True)
        if times: jdump({"times": os.path.relpath(times, s.dir).replace("\\", "/")}, f"{s.dir}/meta.json")
        s.times_rel = jload(f"{s.dir}/meta.json")["times"]; s.T = jload(os.path.join(s.dir, s.times_rel)); s.W = s.T["words"]; s.U = units(s.W); s.n = math.ceil(s.T["length"] * FPS)
    def ask(s, role, model, msg, name=None, **k):
        r = role_run.call(s.dir, role, model, msg, f"{s.dir}/{name or role}.txt", timeout=600, **k)
        if not r["ok"]: raise SystemExit(f"{role}: {r['error']}")
        return r["text"]
    def text(s, ids): return " ".join(s.W[i]["w"] for i in ids)

    # ---------- 1. the orchestrator: one call ----------
    def plan(s):
        U = "\n".join(f"{i+1}. {s.text(u)}" for i, u in enumerate(s.U))
        msg = f"""You direct a "words on screen" short, upright: the narrator's words are the picture, and ONE CARRIED THING lives under them through the whole video. You do this ONCE; cheap workers and code carry out your table.
THE SCRIPT, cut into units:
{U}

AGENTS (an agent not called costs nothing):
{chr(10).join('- ' + k + ': ' + v for k, v in CATALOGUE.items())}

DECIDE FIRST: is there one thing the whole story can live on (it changes form, grows, shrinks, is acted on)? If yes, name it, and the true sizes of the few things that will stand beside it, so that size is FELT. A drawing of it will be made from your lines, so your lines must say every form it takes. Then, phrase by phrase, what it IS: visible, checkable states, changing on a named word. It only changes form, never becomes an unrelated object, and the story's picture should be in IT (not in the words). Where a later moment calls back an earlier one, give it that form again. Give away nothing before it is said. The last phrase rests.

RULES OF THIS KIND:
- One thing per film. Its colour, unit of size, the few real things beside it with TRUE sizes. It never becomes an unrelated object; a callback gives it an earlier form.
- A column is never thinner than a quarter of its height. A neighbour comes in only as the thing grows toward its size.
- Print on the thing, big, what would otherwise be printed large (a number or a word). A word printed on it or acting on it belongs to it alone, not to the words.
- A number that matters: alone first and big. Not / wrong: struck through just after it is heard, on the denying word. Gives up, fails: lean (never take the key word off screen). The biggest moment: a still hold before it, then cut or flood ON the word. But / yet: cut to the other ground. The last thought: the first look comes back, few words, still.
- A new ground only at a turn. Never the same act twice in a row. A state never says the opposite of the voice; it stays at least 1 s. Give nothing away before it is said.

ANSWER with ONLY these lines:
THING: short name | one sentence: what it is and every form it takes | colour ({", ".join(stage.COLOURS)}) | unit of size
BESIDE: name=height in that unit ; name=height   (only real things the script names or that make a size felt; few)
then one line per phrase (a phrase = one or more units joined with +, 2 to 9 words, every unit once, in order):
units|KEY word|ground|place|what the thing is and does, on which word; a word or number printed on it if any|beside names or -|act
ground: {", ".join(stage.GROUNDS)} (change only at the story's turns; the first returns at the end)
place of the thing: low (words above) | high (words below) | left (tall thing at the left, words right) | right | small (tiny, words huge) | full (fills the picture, words ON it) | off (gone)
act: - , or one of: press WORD (that word falls on the thing and presses it) | spring WORD (the thing jumps and throws off what lies on it) | hit WORD | shake WORD | strike WORD | punch WORD | split WORD | lift WORD | lean WORD"""
        t = s.ask("orchestrator", "sonnet", msg)
        s.read_plan(t)
    def read_plan(s, t):
        d = {"phrases": [], "beside": {}}; got = 0
        for ln in t.splitlines():
            ln = ln.strip().strip("`")
            if ln.startswith("THING:"): f = [v.strip() for v in ln[6:].split("|")]; d.update(thing=f[0], what=f[1], colour=f[2].split()[0] if f[2] else "cream", unit=f[3] if len(f) > 3 else ""); continue
            if ln.startswith("BESIDE:"):
                for part in ln[7:].split(";"):
                    if "=" in part: k, v = part.split("=", 1); d["beside"][re.sub(r"\W+", "_", k.strip().lower())] = v.strip()
                continue
            f = [v.strip() for v in ln.split("|")]
            if len(f) < 5 or not re.match(r"[\d+ ,-]+$", f[0]): continue
            nums = [int(x) for x in re.findall(r"\d+", f[0])]; us = [u for u in nums if u > got]
            if not us: continue
            us = list(range(got + 1, max(us) + 1)); got = us[-1]
            f += ["-"] * (7 - len(f))
            d["phrases"].append({"units": us, "key": f[1], "ground": f[2] if f[2] in stage.GROUNDS else "paper", "place": f[3] if f[3] in stage.PLACES else "low", "line": f[4],
                                 "beside": [b for b in (re.sub(r"\W+", "_", v.strip().lower()) for v in re.split(r"[;,]", f[5])) if b in d["beside"]], "act": f[6]})
        if got < len(s.U): d["phrases"].append({"units": list(range(got + 1, len(s.U) + 1)), "key": "", "ground": d["phrases"][-1]["ground"], "place": "low", "line": "rests", "beside": [], "act": "-"})
        jdump(d, f"{s.dir}/plan.json")
    def phrases(s):
        d = jload(f"{s.dir}/plan.json")
        for n, p in enumerate(d["phrases"], 1):
            p["n"] = n; p["ids"] = [i for u in p["units"] for i in s.U[u - 1]]; p["text"] = s.text(p["ids"])
            if p["beside"] and p["place"] in ("left", "right"): p["place"] = "low"            # neighbours need the floor's width
        return d

    # ---------- 2. the drawing of the thing, made once ----------
    def drawing(s): return f"{HERE}/drawings/{re.sub(r'[^a-z]+', '_', s.phrases()['thing'].lower()).strip('_')}.py"
    def draw_once(s, faults=None):
        d = s.phrases(); path = s.drawing()
        if os.path.exists(path) and not faults: return path
        lines = "\n".join(f"{p['n']}. [{p['place']}] {p['line']}" + (f"  (beside: {', '.join(p['beside'])})" if p["beside"] else "") for p in d["phrases"])
        msg = f"""Write ONE Python file: the drawing of a carried thing for a video. It is drawn by code over the whole video, smoothly passing from form to form, so every number must be CONTINUOUS: a form in between two states must be a sensible in-between picture (no sudden appearing or vanishing of parts when a number crosses a value: fade with alpha or grow from zero instead). One exception: a fold or split may be a moving flap.

THE THING: {d['thing']}. {d['what']}
UNIT OF SIZE: {d['unit']}
ITS STATES IN ORDER:
{lines}
THINGS THAT STAND BESIDE IT (name = true height in the unit): {', '.join(f'{k}={v}' for k, v in d['beside'].items()) or 'none'}

THE FORM OF THE FILE (nothing else; no imports but math):
import math
KNOBS = {{"name": {{"min": 0, "max": 10, "start": 0, "say": "what it means, with the value for each form"}}, ...}}   # 2 to 5 numbers that together make every state above
def size(k): return (width, height)    # the thing's size in units for knob values k (a dict); continuous, always > 0. Code fits it into its place and draws neighbours at TRUE scale from height.
def draw(d, k, x, base, s): ...        # draw it standing with its middle at x and its foot at y = base, s = picture pixels per unit (so it is size(k)[0]*s wide and size(k)[1]*s tall).
                                        # return (cx, cy, w, h) of the flat face on which code prints a word (or None). Never draw text yourself.
BESIDE = {{"name": {{"size": (width, height), "say": "SHORT LABEL"}}, ...}}   # exactly the names above, sizes in units
def draw_beside(d, name, x, base, s): ...   # draw that thing, middle x, foot base

WHAT d OFFERS (all in picture pixels, y grows downward, picture 1080 x 1920; colours are (r,g,b) or "#rrggbb"):
d.main (the thing's colour: use it and tones of it, never another colour for the body)   d.tone(colour, a) a<0 darker, a>0 lighter
d.ink (reads on the ground)  d.dark (reads on d.main)  d.turn (-1..1, slowly swinging: use it for a slight turn)  d.t (seconds)
d.slab(cx, base, w, h, colour, depth=None) solid box with top and side faces, returns the front face (cx,cy,w,h)
d.ball(cx, cy, r, colour) shaded round solid     d.shadow(x, base, w) soft contact shadow (code already draws one under the thing)
d.poly([(x,y),...], colour, alpha)  d.rect(cx, cy, w, h, colour, round=0, alpha=1, turn=0)  d.circle(x,y,r,colour,alpha)  d.ring(x,y,rx,ry,thick,colour,alpha)  d.line(x1,y1,x2,y2,thick,colour,alpha)
LOOK: depth, not flat. Every solid has at least two tones of its colour (lit top, darker side), an edge or surface detail (lines of layers, texture dots, a highlight), and a slight life from d.turn or d.t. Neighbours are simple but recognisable silhouettes in warm yellow (#FFD23F) with a darker side tone. Guard against huge or tiny s: draw nothing smaller than 2 px, at most ~200 small details (skip details when they would be under 3 px apart).
ANSWER with only the file."""
        if faults: msg += "\n\nYOUR EARLIER FILE:\n" + open(path, encoding="utf-8").read() + "\n\nCODE TRIED IT AND FOUND:\n" + "\n".join(faults) + "\nAnswer with the whole corrected file."
        t = s.ask("drawer" if not faults else "drawer.again", "sonnet", msg, effort="low")
        t = re.sub(r"^```\w*\s*|```\s*$", "", t.strip())
        if re.search(r"\b(import (?!math)|open\(|exec\(|eval\(|__)", t): raise SystemExit("the drawing asks for more than drawing: not run")
        os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "w", encoding="utf-8", newline="\n").write(t + "\n"); return path
    def sweep(s):
        """every knob walked in steps: breaks, empties, sudden changes, a wrong size -> faults in words"""
        d = s.phrases(); out = []
        try: m = stage._load("try_" + str(time.time_ns()), s.drawing())
        except Exception as e: return [f"the file does not load: {e!r}"]
        base = {k: v["start"] for k, v in m.KNOBS.items()}
        for b in d["beside"]:
            if b not in m.BESIDE: out.append(f"BESIDE lacks '{b}'")
        def pic(k):
            kit = kin.Kit({"colours": {}, "font": "impact"}, .25); kit.fill("#1E37D8"); D = stage.D(kit, d["colour"], (30, 55, 216), (242, 238, 230), 0, 0)
            w, h = m.size(k); sc = min(880 / w, 700 / h); m.draw(D, k, 540, 1430, sc); diff = np.abs(kit.a - np.array((30, 55, 216), np.float32)).sum(2) > 24
            return kit.a, diff, (w * sc * .25, h * sc * .25)
        for name, v in m.KNOBS.items():
            prev, diffs = None, []
            for i in range(41):
                k = dict(base); k[name] = v["min"] + (v["max"] - v["min"]) * i / 40
                try: a, mask, (ww, hh) = pic(k)
                except Exception as e: out.append(f"draw() breaks at {name}={k[name]:.2f}: {e!r}"); break
                ys, xs = np.nonzero(mask)
                if len(ys) < 12: out.append(f"nothing is seen at {name}={k[name]:.2f}"); break
                bw, bh = xs.max() - xs.min(), ys.max() - ys.min()
                if i % 10 == 0 and (bh > hh * 1.6 + 25 or bh < hh * .5 - 4 or bw > ww * 1.6 + 25 or bw < ww * .5 - 4): out.append(f"at {name}={k[name]:.2f} the picture is {bw*4}x{bh*4} px but size() says {ww*4:.0f}x{hh*4:.0f}")
                if prev is not None: diffs.append((float(np.abs(a - prev).mean()), k[name]))
                prev = a
            if diffs:
                med = float(np.median([x for x, _ in diffs])); big = [(x, at) for x, at in diffs if x > 14 and x > 4 * med + 3]
                if big and name.lower().find("fold") < 0: out.append(f"the picture jumps when {name} passes " + ", ".join(f"{at:.2f}" for _, at in big[:4]))
        for b in m.BESIDE:
            try: kit = kin.Kit({"colours": {}, "font": "impact"}, .25); m.draw_beside(stage.D(kit, d["colour"], (0, 0, 0), (255, 255, 255), 0, 0), b, 540, 1400, 600 / m.BESIDE[b]["size"][1])
            except Exception as e: out.append(f"draw_beside('{b}') breaks: {e!r}")
        return out[:8]

    # ---------- 3. the one worker that holds the thing ----------
    def carrier(s):
        d = s.phrases(); m = stage._load("k", s.drawing())
        knobs = "\n".join(f"- {k}: {v['min']} to {v['max']}, starts {v['start']}. {v['say']}" for k, v in m.KNOBS.items())
        lines = "\n".join(f"{p['n']}. words: \"{p['text']}\" -- director: {p['line']}" for p in d["phrases"])
        msg = f"""You are the CARRIER worker: you hold ONE thing, {d['thing']}, through the whole video. It is drawn from these numbers:
{knobs}

PHRASES, with the director's line for the thing:
{lines}

For EVERY phrase give its steps: each step is a spoken word of THAT phrase (copied letter for letter) and the knob values the thing takes when that word is heard. Only give knobs that change; a knob keeps its value until changed. When the line names a count, first list the counted changes to yourself, then answer. On a time word you may act on your word or also later than your moment. Count carefully (one step per counted change, each on its own word). "label" = the word or number the director wants printed on the thing in that phrase, "" if none (it stays until you change it, so write "" when it should go). "speed": "slow" for a long journey, "snap" for a hit, else leave it out.
ANSWER with only one JSON object: {{"1":{{"label":"","steps":[{{"on":"word","knobs":{{"name":0}},"speed":"slow"}}]}}, "2":{{...}}}}"""
        def get(msg, name):
            for i in (1, 2):
                try: r = parse(s.ask(name, "haiku", msg, effort="low")); assert isinstance(r, dict); return r
                except (ValueError, AssertionError): pass
            return {}
        def faults(r):
            F = []
            for p in d["phrases"]:
                e = r.get(str(p["n"]))
                if not isinstance(e, dict): F.append(f"phrase {p['n']}: no entry"); continue
                for st in e.get("steps", []):
                    if plain(str(st.get("on", ""))) not in [plain(w) for w in p["text"].split()]: F.append(f"phrase {p['n']}: '{st.get('on')}' is not a word of it")
                    for k, v in (st.get("knobs") or {}).items():
                        if k not in m.KNOBS: F.append(f"phrase {p['n']}: there is no knob '{k}'")
                        elif not isinstance(v, (int, float)) or not m.KNOBS[k]["min"] <= v <= m.KNOBS[k]["max"]: F.append(f"phrase {p['n']}: {k}={v} is out of range")
            return F
        r = get(msg, "carrier"); F = faults(r)
        rev = f"""You review the CARRIER worker. The thing: {d['thing']}. Its knobs:
{knobs}
A knob keeps its value until a later step changes it.
""" + "\n".join(f"{p['n']}. words \"{p['text']}\" | director: {p['line']} | worker: {json.dumps(r.get(str(p['n'])), ensure_ascii=False)}" for p in d["phrases"]) + """
Report only CLEAR failures: the form at a phrase contradicts the director's line, a count is wrong, a printed word is missing or extra. (Colours, places, things beside, words falling on it are done by others: ignore.)
ANSWER with only JSON: {"faults":[{"phrase":3,"what":"..."}]}"""
        R = get(rev, "carrier.review").get("faults", []); F += [f"phrase {x.get('phrase')}: {x.get('what')}" for x in R if isinstance(x, dict)]
        if F:
            r2 = get(msg + "\n\nYour earlier answer:\n" + json.dumps(r, ensure_ascii=False) + "\nFaults found:\n" + "\n".join(F) + "\nAnswer with the whole corrected object.", "carrier.again")
            if len(faults(r2)) <= len(faults(r)) and r2: r = r2
        jdump(r, f"{s.dir}/carrier.json"); jdump(F, f"{s.dir}/carrier.faults.json")
    def layout(s):
        d = s.phrases()
        msg = 'You are the LAYOUT worker of a words-on-screen video. For each phrase group its words into lines, top to bottom. Every word once, in order, letter for letter. 1 or 2 words a line (3 only if tiny). 2 to 4 lines best. A little word (a, the, of, to, it, is) never stands alone. Never part a number from its noun.\n' + "\n".join(f"{p['n']}. {p['text']}" for p in d["phrases"]) + '\nANSWER with only one JSON object: {"1":["line","line"],"2":[...]} for EVERY phrase.'
        try: r = parse(s.ask("layout", "haiku", msg, effort="low"))
        except ValueError: r = {}
        jdump(r, f"{s.dir}/layout.json")

    # ---------- 4. code: the tables become the track and the score ----------
    def build(s):
        d = s.phrases(); W = s.W; C = jload(f"{s.dir}/carrier.json"); L = jload(f"{s.dir}/layout.json"); m = stage._load("b", s.drawing())
        frame = lambda i: round(W[i]["s"] * FPS)
        states, acts, screens = [], [], []; label = ""; colour = d["colour"] if d["colour"] in stage.COLOURS else "cream"
        for i, p in enumerate(d["phrases"]):
            n = p["n"]; raw = [W[j]["w"] for j in p["ids"]]; pl = [plain(w) for w in raw]; e = C.get(str(n)) or {}
            start = 0 if i == 0 else max(0, frame(p["ids"][0]) - 2); nxt = frame(d["phrases"][i + 1]["ids"][0]) if i + 1 < len(d["phrases"]) else s.n
            def find(w):
                w = plain(str(w or "")); return pl.index(w) if w in pl else None
            ground = p["ground"]
            if sum((a - b) ** 2 for a, b in zip(stage.rgb(stage.GROUNDS[ground]), stage.rgb(colour))) < 90 ** 2: ground = "night" if stage.lum(stage.rgb(colour)) > .25 else "paper"    # the thing must be seen
            base = {"at": start, "place": p["place"], "ground": ground, "beside": [b for b in p["beside"] if b in m.BESIDE], "speed": p.get("speed", "normal")}
            lab = str(e.get("label", label) or ""); painted = {}
            steps = [st for st in e.get("steps", []) if isinstance(st, dict)]
            if lab != label:
                j = find(lab.split()[0]) if len(lab.split()) == 1 else None
                if j is not None: painted[j] = "label"                                   # the thing prints it: the words leave it out (one owner for a word)
                base["label_"] = (lab.upper(), frame(p["ids"][j]) if j is not None else start)
            label = lab
            st0 = dict(base); at_label = st0.pop("label_", None)
            if at_label and at_label[1] <= start + 2: st0["label"] = at_label[0]
            states.append(st0)
            if at_label and at_label[1] > start + 2: states.append({**{k: v for k, v in st0.items() if k != "speed"}, "at": at_label[1] - 1, "label": at_label[0]})
            for st in steps:
                j = find(st.get("on")); at = max(start, frame(p["ids"][j if j is not None else 0]) - 4) if i else (0 if (j or 0) == 0 else frame(p["ids"][j or 0]) - 4)
                q = {"at": at, "knobs": {k: v for k, v in (st.get("knobs") or {}).items() if k in m.KNOBS and isinstance(v, (int, float))}}
                if p.get("speed") or st.get("speed") in stage.SPEED: q["speed"] = p.get("speed") or st["speed"]
                states.append(q)
            act = str(p.get("act", "-")).split(None, 1); word_act = None
            if len(act) == 2 and (j := find(act[1].split()[0])) is not None:
                if act[0] in ("press", "spring", "hit", "shake"):
                    a = {"do": act[0], "at": frame(p["ids"][j]) + 1, "until": nxt - 1}
                    if act[0] == "press": a.update(word=raw[j].upper().strip(".,:;!?"), colour=TEXT[ground][1]); painted[j] = "press"
                    acts.append(a)
                    if act[0] == "spring":
                        for b in acts:
                            if b["do"] == "press" and b["until"] >= a["at"] - 1: b["thrown"] = a["at"]; b["until"] = a["at"] + 25
                elif act[0] in ("strike", "punch", "split", "lift", "lean"): word_act = (act[0], j)
            # words
            on_full = p["place"] == "full"; tx, ac = TEXT[ground]
            if on_full: light = stage.lum(stage.rgb(colour)) > .45; tx, ac = ("#16161A", "#C8271A") if light else ("#FFFFFF", "#FFD84A")
            key = find(p["key"].split()[0] if p.get("key") else "")
            if key is None or pl[key] in LITTLE or key in painted: key = next((k for k in range(len(raw) - 1, -1, -1) if pl[k] not in LITTLE and len(pl[k]) > 3 and k not in painted), None)
            groups = None; g = L.get(str(n))
            if isinstance(g, list) and [plain(w) for l in g for w in str(l).split() if plain(w)] == pl:
                groups, k = [], 0
                for l in g:
                    c = len([w for w in str(l).split() if plain(w)])
                    if c: groups.append(list(range(k, k + c))); k += c
            if groups is None:
                groups, cur = [], []
                for k, w in enumerate(pl):
                    cur.append(k)
                    if w not in LITTLE or k == len(pl) - 1: groups.append(cur); cur = []
            out = []
            for gr in groups:
                gr = [k for k in gr if k not in painted]
                if not gr: continue
                if key in gr and len(gr) > 1: out += [x for x in (gr[:gr.index(key)], [key], gr[gr.index(key) + 1:]) if x]
                elif len(gr) > 1 and len(" ".join(raw[k] for k in gr)) > 13: h = len(gr) // 2; out += [gr[:h], gr[h:]]
                else: out.append(gr)
            j = 0
            while j < len(out):
                if len(out) > 1 and len(out[j]) == 1 and pl[out[j][0]] in LITTLE and out[j][0] != key:
                    if j + 1 < len(out) and key not in out[j + 1]: out[j + 1] = out[j] + out[j + 1]; del out[j]; continue
                    if j and key not in out[j - 1]: out[j - 1] += out[j]; del out[j]; continue
                j += 1
            x0, y0, x1, y1 = stage.PLACES[p["place"]][1]
            if any(v == "press" for v in painted.values()): y1 = min(y1, 560)          # room for the word that lands on the thing
            while len(out) > max(4 if y1 - y0 > 380 else 2, (y1 - y0) // 115):                                  # not more lines than the room holds
                j = min(range(len(out) - 1), key=lambda j: (key in out[j] + out[j + 1], sum(len(raw[k]) for k in out[j] + out[j + 1]))); out[j] += out[j + 1]; del out[j + 1]
            inn = ["pop", "rise", "stretch", "pop", "rise", "stretch", "pop"][n % 7]
            lines = []
            for gr in out:
                toks = [f"*{raw[k]}*" if k == key else raw[k] for k in gr]
                lines.append({"say": " ".join(toks), "colour": ac if key in gr else tx, "in": inn if key in gr else "pop"})
            # painted words keep their place in the voice's order
            seq, used = [], 0
            for line, gr in zip(lines, out):
                for k in sorted(painted):
                    if k < gr[0] and k >= used: seq.append({"say": raw[k], "painted": True, "xy": [540, 700], "size": 100}); used = k + 1
                inside = [k for k in painted if gr[0] < k < gr[-1]]
                if inside:
                    cut = [k for k in gr if k < inside[0]], [k for k in gr if k > inside[0]]
                    for c, piece in enumerate(cut):
                        if piece: seq.append({**line, "say": " ".join(f"*{raw[k]}*" if k == key else raw[k] for k in piece), "colour": ac if key in piece else tx})
                        if c == 0: seq.append({"say": raw[inside[0]], "painted": True, "xy": [540, 700], "size": 100})
                else: seq.append(line)
                used = max(used, gr[-1] + 1)
            for k in sorted(painted):
                if k >= used: seq.append({"say": raw[k], "painted": True, "xy": [540, 700], "size": 100})
            q = {"poster": True, "enter": "cut", "ground": stage.GROUNDS[ground], "text": tx, "gap": 34, "zone": [x0, y0, x1, y1], "lines": seq, "paint": "carried", "note": {"track": os.path.relpath(f"{s.dir}/track.json", HERE).replace("\\", "/")}}
            if word_act and word_act[1] not in painted and (word_act[0] not in ("lift", "lean") or any(l.get("say", "").strip("*") == raw[word_act[1]] for l in seq)):
                do, j = word_act; a = {"do": do, "of": raw[j], "at": f"{raw[j]}+6"}
                if do == "lift": a["dy"] = -40
                if do == "lean": a["turn"] = -6
                if do == "strike": a["colour"] = tx if j == key else ac
                q["acts"] = [a]
            seen = {}                                                                   # the same word never stands twice: the earlier one goes as the next is said
            for k, w in enumerate(pl):
                if w in LITTLE or k in painted: continue
                if w in seen: q.setdefault("acts", []).append({"do": "fade", "of": f"{raw[seen[w][0]]}#{seen[w][1]}", "at": f"{raw[k]}#{seen[w][1] + 1}-5", "over": 4})
                seen[w] = (k, seen.get(w, (0, 0))[1] + 1)
            screens.append(q)
        jdump({"frames": s.n, "drawing": os.path.relpath(s.drawing(), s.dir).replace("\\", "/"), "colour": colour, "states": states, "acts": acts}, f"{s.dir}/track.json")
        jdump({"title": "carried", "times": s.times_rel, "code": os.path.relpath(f"{HERE}/stage.py", s.dir).replace("\\", "/"),
               "look": {"font": "impact", "colours": {"accent": "#FFD84A", "ink": "#16161A", "paper": "#F3EEE2"}, "ground": "#F3EEE2", "text": "ink"}, "screens": screens}, f"{s.dir}/score.json")

    # ---------- 5. every frame is looked at by code ----------
    def check(s):
        stage._T.clear(); F = kin.Film(f"{s.dir}/score.json"); bad, tell = F.check(); tr = stage.track(f"{s.dir}/track.json"); sc = .25
        kit = kin.Kit(F.look, sc); found = {"blank": [], "lone_open": [], "twice": [], "word_on_word": [], "thing_jump": [], "word_on_thing": [], "no_word": []}
        prev = None; diffs = []
        for f in range(F.frames):
            i = max(k for k, x in enumerate(F.screens) if x.t0 <= f or k == 0); x = F.screens[i]
            kit.M = kin.S(sc); stage._ground(kit, tr, f); bg = kit.a.copy(); box = stage.thing(kit, tr, f); layer = kit.a - bg
            mask = np.abs(layer).sum(2) > 30; area = float(mask.mean())
            vis = []
            for t in x.things:
                if t.kind != "word" or t.painted: continue
                z = F.state(t, f, kit)
                if z and z["alpha"] > .5:
                    w, h = t.w * z["scale"] * z["sx"], t.h * z["scale"] * z["sy"]; vis.append((t, (z["x"] - w / 2, z["y"] - h / 2, z["x"] + w / 2, z["y"] + h / 2)))
            if box is not None and area < .0015: found["blank"].append(f)
            if box is None and not vis: found["blank"].append(f)
            if not vis: found["no_word"].append(f)
            names = [plain(t.text) for t, _ in vis]; lab = tr.label[f]
            if lab and box is not None: names += [plain(w) for w in lab.split()]
            for nm in set(names):
                if nm and names.count(nm) > 1 and nm not in LITTLE and sum(plain(t.text) == nm for t, _ in vis) >= 1: found["twice"].append(f"{f}:{nm}")
            for a, (t, p) in enumerate(vis):
                for u, q in vis[a + 1:]:
                    ox, oy = min(p[2], q[2]) - max(p[0], q[0]), min(p[3], q[3]) - max(p[1], q[1])
                    if ox > 10 and oy > 10 and ox * oy > .08 * min((p[2] - p[0]) * (p[3] - p[1]), (q[2] - q[0]) * (q[3] - q[1])) and not (f - t.born < 4 or f - u.born < 4): found["word_on_word"].append(f"{f}:{t.text}/{u.text}")
                if box is not None and tr.d["states"] and x.q["zone"] != list(stage.PLACES["full"][1]) and f - x.t0 > 10:
                    u0, v0, u1, v1 = [max(0, int(v * sc)) for v in p]; part = mask[v0:v1, u0:u1]
                    if part.size and part.mean() > .12: found["word_on_thing"].append(f"{f}:{t.text}")
            if prev is not None: diffs.append(float(np.abs(layer - prev).mean()))
            prev = layer
            if f == x.t0 + 4 and not (vis and (len(vis) >= 2 or any(t.star for t, _ in vis) or len(plain(vis[0][0].text)) >= 6)): found["lone_open"].append(f"screen {x.n}: {[t.text for t, _ in vis]}")
        d = np.array(diffs)
        for f in range(2, len(d) - 2):
            around = np.median(d[max(0, f - 6):f + 7])
            if d[f] > 9 and d[f] > 3.5 * around + 2 and not any(abs(f + 1 - a["at"]) <= 2 for a in tr.d["acts"]): found["thing_jump"].append(f + 1)
        jdump({"wrong": bad, "found": found, "max_change": float(d.max()) if len(d) else 0, "frames": F.frames}, f"{s.dir}/checks.json")
        print("\n".join(bad) or "tool: none"); print({k: (len(v), v[:6]) for k, v in found.items()}); return bad, found

    def cost(s):
        rows = [json.loads(l) for l in open(f"{s.dir}/ledger.jsonl", encoding="utf-8")]; seat = {}
        for r in rows: q = seat.setdefault(r["role"] + " (" + r["model"] + ")", [0, 0, 0]); q[0] += 1; q[1] += r["dollars"]; q[2] += r["seconds"]
        total = sum(r["dollars"] for r in rows); once = sum(r["dollars"] for r in rows if r["role"].startswith("drawer"))
        print("\n".join(f"{k:<34}{v[0]} calls ${v[1]:.4f} {v[2]:6.1f}s" for k, v in seat.items()))
        print(f"TOTAL ${total:.4f} of which drawing once ${once:.4f}; a video ${total - once:.4f} = ${(total - once) / s.T['length'] * 60:.3f} per video minute; model time {sum(r['seconds'] for r in rows):.0f} s")

    def make(s):
        t = time.time()
        if not os.path.exists(f"{s.dir}/plan.json"): s.plan()
        s.draw_once(); F = s.sweep(); print("drawing:", F or "no fault")
        if F and not os.path.exists(f"{s.dir}/drawer.again.txt"): s.draw_once(F); print("after one repair:", s.sweep())
        with ThreadPoolExecutor(2) as ex:
            a = None if os.path.exists(f"{s.dir}/carrier.json") else ex.submit(s.carrier); b = None if os.path.exists(f"{s.dir}/layout.json") else ex.submit(s.layout)
            [x.result() for x in (a, b) if x]
        s.build(); print(f"models and build {time.time() - t:.0f} s")
        with safe.heavy("fresh trial t1b: check"): s.check()
        s.cost()

def look(s, out, secs=None, width=200, cols=8):
    with safe.heavy(f"fresh trial t1b: stills"):
        stage._T.clear(); F = kin.Film(f"{s.dir}/score.json"); secs = secs or [i + .5 for i in range(int(s.T["length"]))]
        kin.sheet([(F.picture(min(F.frames - 1, round(v * FPS)), .3, blur=False), f"{v:g}") for v in secs], cols, out, width)
def video(s, out):
    with safe.heavy("fresh trial t1b: film"):
        t = time.time(); F = kin.Film(f"{s.dir}/score.json"); print(kin.make(F, out, procs=4)); print(f"render {time.time() - t:.0f} s -> {out}")

def fix(old, new, note):
    t = time.time(); o = Run(old); nd = f"{HERE}/runs/{new}"; os.makedirs(nd, exist_ok=True)
    for f in ("meta.json", "plan.json", "carrier.json", "layout.json"): shutil.copy(f"{o.dir}/{f}", f"{nd}/{f}")
    r = Run(new); d = r.phrases(); C = jload(f"{r.dir}/carrier.json")
    rows = "\n".join(f"{p['n']}. \"{p['text']}\" place={p['place']} speed={p.get('speed', 'normal')} thing: {json.dumps(C.get(str(p['n'])), ensure_ascii=False, separators=(',', ':'))}" for p in d["phrases"])
    msg = f"""A user of a video wrote this note: "{note}"
The video carries one thing ({d['thing']}) through all phrases. You may change only the table below, never the drawing.
Thing colour now: {d['colour']}. Colours: {', '.join(stage.COLOURS)}.
Phrases:
{rows}
ANSWER with only one JSON object holding only what the note needs, of these:
"colour": a colour name for the thing
"gone_after": N   (the thing leaves after phrase N and the words take the whole picture)
"slower": [phrase numbers where its changes must be gentler]   (code then makes those changes slow)
"steps": {{"N": {{"label":"","steps":[...]}}}}   only to change what the thing IS in phrase N (same form as above)
"place": {{"N": "low|high|left|right|small|full|off"}}"""
    c = parse(r.ask("router", "haiku", msg, effort="low")); print("change:", json.dumps(c, ensure_ascii=False))
    P = jload(f"{r.dir}/plan.json")
    if c.get("colour") in stage.COLOURS: P["colour"] = c["colour"]
    said = re.search(r"after the (first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)", note, re.I)   # code reads "the third phrase" itself
    ga = "first second third fourth fifth sixth seventh eighth ninth tenth".split().index(said[1].lower()) + 1 if said and c.get("gone_after") else c.get("gone_after")
    for n, p in enumerate(P["phrases"], 1):
        if ga and n > int(ga): p.update(place="off", beside=[], act="-" if str(p["act"]).split()[0] in ("press", "spring", "hit", "shake") else p["act"])
        if n in [int(v) for v in c.get("slower", [])]: p["speed"] = "slow"
        if str(n) in c.get("place", {}) and c["place"][str(n)] in stage.PLACES: p["place"] = c["place"][str(n)]
    if ga:
        for n in C:
            if int(n) > int(ga): C[n]["label"] = ""
    for n, v in (c.get("steps") or {}).items():
        if isinstance(v, dict): C[n] = v
    jdump(P, f"{r.dir}/plan.json"); jdump(C, f"{r.dir}/carrier.json"); r.build()
    a, b = jload(f"{o.dir}/track.json"), jload(f"{r.dir}/track.json"); ch = sorted({x["at"] for x in b["states"] if x not in a["states"]})
    rows = [json.loads(l) for l in open(f"{r.dir}/ledger.jsonl", encoding="utf-8")]
    print(f"fix ${sum(x['dollars'] for x in rows):.5f}, {time.time() - t:.0f} s; colour {a['colour']}->{b['colour']}; states changed from frame {ch[:1]}, {len(ch)} states")

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if a[0] == "make": Run(a[1], a[2]).make()
    elif a[0] == "build": r = Run(a[1]); r.build(); r.check(); r.cost()
    elif a[0] == "check": Run(a[1]).check()
    elif a[0] == "look": look(Run(a[1]), a[2], [float(v) for v in a[3].split(",")] if len(a) > 3 else None)
    elif a[0] == "video": video(Run(a[1]), a[2])
    elif a[0] == "fix": fix(a[1], a[2], a[3])
