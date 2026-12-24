# The workflow: one Opus plan -> the called agents at the same time (Haiku fills, code draws and checks, Haiku reviews) -> code joins and checks the joins.
#   python "research/night of roles/words A orchestrator/pipe.py" plan|build|stills|video <run> [...]     (run from the app's folder)
import sys, os, json, re, math, time, glob, importlib.util, subprocess
from concurrent.futures import ThreadPoolExecutor
A = "research/night of roles/words A orchestrator"; KIN = "research/kinds by skill/words on screen"
for p in ("tools", "engine", KIN + "/tool", A + "/catalogue"): sys.path.insert(0, os.path.abspath(p))
import numpy as np
import kinetic as K
from role_run import call
import _base
sys.stdout.reconfigure(encoding="utf-8")
FPS = K.FPS
def read(p): return json.load(open(p, encoding="utf-8"))
def write(p, o): open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(o, ensure_ascii=False, indent=1))
def catalogue():
    out = {}
    for f in sorted(glob.glob(glob.escape(A) + "/catalogue/*.py")):
        n = os.path.basename(f)[:-3]
        if n.startswith("_"): continue
        sp = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); out[n] = m
    return out
CAT = catalogue()
import pics
PICS = pics.PIECES; CODE = os.path.abspath(A + "/pics.py")
BESIDE_A_PICTURE = "build_poster slam_huge quiet_line number_hero strike_out circle_point shake_word stretch_word split_word final_hold flood_hit sink_small".split()
def key_fault(k, v, x, n):
    if x is None: return f'"{k}" is missing'
    if isinstance(v, list): return None if x in v else f'"{k}" must be one of {v}'
    if v == "number": return None if isinstance(x, (int, float)) else f'"{k}" must be a number'
    if v == "0..1": return None if isinstance(x, (int, float)) and 0 <= x <= 1 else f'"{k}" must be 0..1'
    if v == "short text": return None if isinstance(x, (str, int, float)) and len(str(x)) <= 16 else f'"{k}" must be at most 16 characters'
    if v in ("tag", "sign"): m_ = 9 if v == "tag" else 4; return None if isinstance(x, (str, int, float)) and 0 < len(str(x)) <= m_ else f'"{k}" must be at most {m_} characters'
    if v == "word number": return None if isinstance(x, int) and 0 <= x < n else f'"{k}" must be a word number 0..{n - 1}'
    if v == "list of word numbers": return None if isinstance(x, list) and x and all(isinstance(i, int) and 0 <= i < n for i in x) and x == sorted(set(x)) else f'"{k}" must be a rising list of word numbers 0..{n - 1}'
    if v == "list of [text, word number]":
        ok = isinstance(x, list) and 2 <= len(x) <= 4 and all(isinstance(q, list) and len(q) == 2 and len(str(q[0])) <= 6 and isinstance(q[1], int) and 0 <= q[1] < n for q in x) and [q[1] for q in x] == sorted({q[1] for q in x}) and len({str(q[0]).lower() for q in x}) == len(x)
        return None if ok else f'"{k}" must be 2 to 4 pairs [text of at most 6 letters, word number], numbers rising, every pair another number and another text'
    return None
NUMBERS = dict(zip("one two three four five six seven eight nine ten eleven twelve".split(), "1 2 3 4 5 6 7 8 9 10 11 12".split()), half="2", third="3", quarter="4", tenth="10", twelfth="12", hundred="100", thousand="1000", million="1000000")
def invented(st, m):
    """a figure written on a picture that neither the words nor the director said"""
    said = (" ".join(w["w"] for w in m["words"]) + " " + m["q"].get("says", "")).lower(); ok = set(re.findall(r"\d+", said)) | {v for k, v in NUMBERS.items() if k in said}
    bad = [str(v) for k, v in st.items() if k in ("label", "text", "rate_text", "name") and any(d not in ok for d in re.findall(r"\d+", str(v).replace(",", "")))]
    return [f"'{b}' holds a number nobody said" for b in bad]
def picture_agent(run, m, note=None, old=None):
    """the small worker of one picture: fills the piece's settings from the assignment; code checks each"""
    q = m["q"]; A_ = PICS[q["pic"]]; faults = [note] if note else []; st = old
    for k in range(3):
        keys = ", ".join(f'"{k_}": <{"|".join(v) if isinstance(v, list) else v}>' for k_, v in A_["KEYS"].items())
        s = f"""You set ONE small picture under the words of a "words on screen" video. The picture ACTS OUT what is said.
THE WORDS OF THIS MOMENT (number: word): {', '.join(f'{i}: {w["w"]}' for i, w in enumerate(m['words']))}
THE PICTURE: {A_['LINE']}
THE DIRECTOR SAYS: {q.get('says', '')}
{('IT CONTINUES from the screen before, where the number stood at ' + str(m['before'])) if m.get('before') is not None else ''}
{A_['ASK']}
Use only facts that the words or the director give. Answer with ONLY JSON: {{{keys}}}"""
        if faults: s += f"\nYOUR LAST ANSWER: {json.dumps(st)}\nFaults: {'; '.join(faults)}\nAnswer with the whole JSON, changing only what is needed."
        r = call(run, "picture:" + q["pic"], "haiku", s, None, effort="low", timeout=200)
        try: st = json_of(r["text"])
        except Exception: faults = ["the answer was not JSON"]; continue
        faults = [x for x in (key_fault(k_, v, st.get(k_), m["n"]) for k_, v in A_["KEYS"].items()) if x]
        faults = faults or invented(st, m)
        if not faults: return st, k + 1
    return None, 3
def with_picture(d, m, st):
    """the words move to the top, the picture takes the lower part"""
    d = dict(d); d["poster"] = True; d["zone"] = [90, 250, 950, 750]
    for k in ("shapes", "place", "gap"): d.pop(k, None)
    L = [dict(x) for x in d["lines"]]
    while len(L) > 3:                                                      # over a picture: three lines, if two short neighbours can be one
        can = [k for k in range(len(L) - 1) if len((L[k]["say"] + " " + L[k + 1]["say"]).split()) <= 4 and "*" not in L[k]["say"] + L[k + 1]["say"]]
        if not can: break
        k = min(can, key=lambda k: len(L[k]["say"] + L[k + 1]["say"]))
        L[k]["say"] += " " + L[k + 1]["say"]; L[k].setdefault("colour", L[k + 1].get("colour", m["text"])); L.pop(k + 1)
    d["lines"] = L
    n = {"piece": m["q"]["pic"], "set": dict(st), "ink": m["text"], "key": m["key"], "refs": [_base.ref(m, i) for i in range(m["n"])], "live": m.get("live", False), "land": _base.ref(m, m["n"] - 1)}
    if m.get("before") is not None and "from" in n["set"]: n["set"]["from"] = m["before"]
    d.update(paint="picture", note=n); return d
_poster = K.Film._poster
def poster_keeps_the_carry(s, x):
    _poster(s, x)                                                             # the tool's poster layout overrides a carried word's flight: take that one step away for it
    for t in x.things:
        for a in t.fx:
            if a["do"] == "room" and not a.get("first"): a["at"] -= 5           # make room BEFORE the next word lands on the old line
    for t in x.things:
        if t.carried and t.carried is not True: t.fx = [a for a in t.fx if a["do"] != "room"]
K.Film._poster = poster_keeps_the_carry
def json_of(text):
    t = re.sub(r"^```\w*|```$", "", text.strip(), flags=re.M); return json.loads(t[t.find("{"): t.rfind("}") + 1])
ENTERS = {"cut": {"how": "cut"}, "clear": {"how": "clear"}, "push_up": {"how": "push", "to": "up"}, "push_left": {"how": "push", "to": "left"}, "flood": {"how": "flood"}, "wipe_up": {"how": "wipe", "to": "up"}, "zoom": {"how": "zoom"}}
LOOK = {"font": "impact", "colours": {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", "night": "#12131A", "hot": "#FF5A36", "blue": "#1E37D8", "sun": "#FFD23F", "white": "#FFFFFF"}}

# ---------- 1. the plan: the one dear call ----------
def marked(words):
    return " ".join(f"{i}:{w['w']}" + (f" |{round(words[i + 1]['s'] - w['e'], 2)}| " if i + 1 < len(words) and words[i + 1]["s"] - w["e"] >= .2 else "") for i, w in enumerate(words))
def plan_prompt(t):
    W = t["words"]
    return f"""You are the orchestrator of a "words on screen" video (upright 1080x1920): the narrator's words themselves are the picture. It flows as one piece.
THE SCRIPT, word number:word ; |0.3| = a pause of the voice of that many seconds. The video is {t['length']:.1f} s long.
{marked(W)}

THE AGENTS you may call (name: what it does). Call the ones a moment needs; most stay uncalled:
""" + "\n".join(f"- {n}: {m.LINE}" for n, m in CAT.items()) + """

Cut the script into moments (screens): one thought = one moment, usually 3 to 8 words, 1.2 to 3 s. A moment ends at a sentence end or a pause. Never leave a single short word alone unless it is the hit itself. Every word belongs to exactly one moment, in order.
For each moment give:
- "first", "last": word numbers
- "agent": one name from the list. Never the same agent in two moments one after another, except build_poster (and even that not more than twice running).
- "hero": the number of the ONE word of this moment that carries the sentence (it will be the biggest, in the key colour)
- "ground": the screen colour. Change it only at the 2 to 4 turns of the story, not every moment.
- "enter": how it takes over from the moment before (the HANDOVER): "clear" (old words fade while new come; the usual), "cut" (a hit or contradiction), "push_up" / "push_left" (both screens travel together, a next step; needs a pause before), "flood" (a colour grows out of a word of the previous moment; only with a ground change; give "from_word"), "wipe_up" (something fills; only with a ground change), "zoom" (camera dives into "from_word" of the previous moment)
- "drift": the camera creeps in during the moment, 0 (still) to 0.05 (alive). Use 0 when the next moment enters by clear or cut.
- "carry": null, or the number of a word of the PREVIOUS moment that should stay and fly into this one (only with enter "clear"; for a hero word that comes back)
- "show": 2 or 3 short lines a checker can verify from a description of the screen, about what THIS moment must show (which word is biggest, how many lines at most, what acts, what colour ground). Do not ask for anything the chosen agent cannot do (it sets the words on screen and does exactly the one thing its line says).
Plan like a director: vary the pictures so no two neighbours look alike, choose the agent by what the words MEAN, keep loud treatments for the loud moments, and end quiet and still.
Also give the sheet of the look: "look": {"colours": {name: "#hex", ...}, "grounds": {ground name: {"text": colour name, "key": colour name}}} with 3 or 4 grounds; text and key must both read strongly on their ground.
Answer with ONLY this JSON: {"look": {...}, "moments": [{"first":0,"last":4,"agent":"...","hero":2,"ground":"...","enter":"clear","drift":0,"carry":null,"show":["..."]}, ...]}"""
def lum(c): return sum(k * (v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), [q / 255 for q in K.rgb(c)]))
def contrast(a, b): return (max(lum(a), lum(b)) + .05) / (min(lum(a), lum(b)) + .05)
def mend_plan(p, t):
    """code's part of the plan: coverage, names, grounds, contrast, no treatment twice"""
    faults = []; n = len(t["words"]); M = p["moments"]; C = p["look"].setdefault("colours", {})
    for k, v in LOOK["colours"].items(): C.setdefault(k, v)
    G = p["look"].setdefault("grounds", {})
    for g, d in G.items():
        if d["text"] not in C or contrast(C[d["text"]], C[g]) < 4.5: d["text"] = max(C, key=lambda c: contrast(C[c], C[g])); faults.append(f"ground {g}: text colour replaced")
        if d["key"] not in C or contrast(C[d["key"]], C[g]) < 3: d["key"] = max((c for c in ("accent", "hot", "sun", "ink", "paper") if c != d["text"]), key=lambda c: contrast(C[c], C[g])); faults.append(f"ground {g}: key colour replaced")
    want = 0
    for i, m in enumerate(M):
        if m["first"] != want: faults.append(f"moment {i}: starts at {m['first']}, moved to {want}"); m["first"] = want
        want = m["last"] + 1
        if m["agent"] not in CAT: faults.append(f"moment {i}: no agent {m['agent']}"); m["agent"] = "build_poster"
        if i and m["agent"] == M[i - 1]["agent"] != "build_poster": faults.append(f"moment {i}: {m['agent']} twice running"); m["agent"] = "build_poster"
        if not m["first"] <= m.get("hero", -1) <= m["last"]: faults.append(f"moment {i}: hero outside"); m["hero"] = m["last"]
        if m["ground"] not in G: faults.append(f"moment {i}: no ground {m['ground']}"); m["ground"] = next(iter(G))
        if m.get("enter") not in ENTERS: m["enter"] = "clear"
        if m["enter"] in ("flood", "wipe_up") and i and m["ground"] == M[i - 1]["ground"]: faults.append(f"moment {i}: {m['enter']} without a ground change"); m["enter"] = "clear"
        if m.get("carry") is not None and (not i or not M[i - 1]["first"] <= m["carry"] <= M[i - 1]["last"]): faults.append(f"moment {i}: carry not on the screen before"); m["carry"] = None
        if m.get("carry") is not None: m["enter"] = "clear"
    if want != n: faults.append(f"the plan stops at word {want} of {n}"); M[-1]["last"] = n - 1
    return faults
def do_plan(run):
    t = read(run + "/times.json"); start = time.time()
    r = call(run, "orchestrator", "opus", plan_prompt(t), run + "/plan raw.txt", timeout=900)
    if not r["ok"]: raise SystemExit("opus failed: " + r["error"])
    p = json_of(r["text"]); f = mend_plan(p, t); p["code_mended"] = f; write(run + "/plan.json", p)
    print(f"plan: {len(p['moments'])} moments, ${r['dollars']:.4f}, {time.time() - start:.0f} s; code mended: {f}")

# ---------- 2. one agent: Haiku fills, code draws and checks, Haiku reviews ----------
def moment(p, t, i):
    q = p["moments"][i]; W = t["words"][q["first"]:q["last"] + 1]; g = p["look"]["grounds"][q["ground"]]
    m = {"i": i, "words": W, "n": len(W), "hero": q["hero"] - q["first"], "ground": q["ground"], "text": g["text"], "key": g["key"], "q": q}
    if i and q.get("pic") and p["moments"][i - 1].get("pic") in (q["pic"], "column", "beside", "space") and q["pic"] in ("column", "beside", "space", "moon", "block", "container"): m["live"] = p["moments"][i - 1]["pic"] == q["pic"]; m["before"] = p["moments"][i - 1].get("to")
    return m
def fill_prompt(m, p, faults=None, old=None):
    A_ = CAT[m["q"]["agent"]]; keys = "".join(f', "{k}": <{v}>' for k, v in A_.KEYS.items())
    s = f"""You set ONE screen of a "words on screen" video. The words are the picture.
THE SCREEN'S WORDS (number: word): {', '.join(f'{i}: {w["w"]}' for i, w in enumerate(m['words']))}
THE HERO WORD (the biggest): number {m['hero']}
THE TREATMENT: {A_.LINE}
THE SCREEN MUST SHOW: {' / '.join(m['q']['show'])}
Give:
"lines": the words set into 1 to 4 lines, top to bottom, as lists of word numbers. Every number 0 to {m['n'] - 1} once, in order. 1 to 3 words a line (4 at most). A little word (a, an, the, and, of, to, it, is, so, on, in, at, your) never stands alone on a line. The hero word's line holds as few other words as possible.
"stress": [the hero word's number], plus at most one neighbour on the same line.
{A_.ASK}
Check every rule before you answer. Answer with ONLY JSON: {{"lines": [[0,1],[2]], "stress": [2]{keys}}}"""
    if faults: s += f"\nYOUR LAST ANSWER: {json.dumps(old)}\nIt has these faults: {'; '.join(faults)}\nChange only what they need; answer with the whole JSON."
    return s
def settings_faults(m, st):
    A_ = CAT[m["q"]["agent"]]; f = []; n = m["n"]
    L = st.get("lines"); S = st.get("stress")
    if not isinstance(L, list) or [i for x in L for i in x] != list(range(n)): return [f"lines must hold 0..{n - 1} once each, in order"]
    if len(L) > 4 and m["q"]["agent"] != "list_stack": f.append("more than 4 lines")
    if any(len(x) > 4 for x in L): f.append("a line has more than 4 words")
    for x in L:
        if len(x) == 1 and _base.plain(m["words"][x[0]]["w"]) in K.LITTLE and x[0] != m["hero"]: f.append(f"word {x[0]} is a little word alone on a line")
    if not isinstance(S, list) or not S or any(not isinstance(i, int) or not 0 <= i < n for i in S): f.append("stress must be a list of word numbers")
    elif sum(any(i in S for i in x) for x in L) > 1: f.append("the stress words must be on one line")
    for k, v in A_.KEYS.items():
        x = st.get(k)
        if x is None: f.append(f'"{k}" is missing'); continue
        if isinstance(v, list) and x not in v: f.append(f'"{k}" must be one of {v}')
        if isinstance(v, str) and v.startswith("word number") and not (isinstance(x, int) and 0 <= x < n): f.append(f'"{k}" must be a word number 0..{n - 1}')
        if v == "list of word numbers" and not (isinstance(x, list) and x and all(isinstance(i, int) and 0 <= i < n for i in x) and x == sorted(set(x))): f.append(f'"{k}" must be a rising list of word numbers 0..{n - 1}')
    return f
def recolour(o, m, key=None):
    """'accent' and 'text' in a drawn screen mean: this ground's key colour, this ground's text colour"""
    if isinstance(o, dict): return {k: (v if k in ("say", "show") else recolour(v, m, k)) for k, v in o.items()}
    if isinstance(o, list): return [recolour(v, m, key) for v in o]
    return m["key"] if o == "accent" else m["text"] if o == "text" and key != "say" else o
def screen(m, st):
    q = m["q"]; d = CAT[q["agent"]].draw(m, st)
    for ln in d["lines"]:
        if isinstance(ln, dict) and "*" in ln.get("say", ""): ln.setdefault("colour", "accent")
    e = dict(ENTERS[q["enter"]]) if m["i"] else {"how": "cut"}
    d = recolour(d, m); d.update(enter=e, ground=m["ground"], text=m["text"])
    if q.get("drift"): d["creep"] = min(.05, float(q["drift"]))
    return d
def score_of(p, screens, times="times.json"):
    return {**({"code": CODE} if any(x.get("paint") == "picture" for x in screens) else {}), "title": "words A", "times": times, "look": {"font": "impact", "ground": p["moments"][0]["ground"], "text": "ink", "accent": "accent", "colours": p["look"]["colours"]}, "screens": screens}
def hue(c):
    import colorsys
    r, g, b = (v / 255 for v in K.rgb(c)); h, l, sat = colorsys.rgb_to_hls(r, g, b)
    if l < .2: return "near black or very dark navy"
    if l > .85: return "cream / off-white"
    n = ["red", "orange", "yellow", "yellow", "green", "green", "green", "cyan", "blue", "blue", "purple", "pink", "red"][int(h * 12 + .5)]
    return ("dark " if l < .35 else "bright " if l > .5 else "") + n
def mini(run, m, d):
    """this moment alone on its own words and seconds: faults and a description, before anything is joined"""
    base = f"{run}/work/m{m['i']}"; W = m["words"]; d = dict(d, enter={"how": "cut"})
    write(base + " times.json", {"words": W, "length": W[-1]["e"] + .9, "audio": None})
    write(base + ".json", {**({"code": CODE} if d.get("paint") == "picture" else {}), "title": "m", "times": os.path.basename(base) + " times.json", "look": {"font": "impact", "ground": d["ground"], "text": "ink", "accent": "accent", "colours": m["colours"]}, "screens": [d]})
    F = K.Film(base + ".json"); bad, _ = F.check(); x = F.screens[0]; bad = [b.split(": ", 1)[-1] for b in bad if "gone" not in b]
    names = {tuple(K.rgb(v)): k for k, v in m["colours"].items()}; kit = K.Kit(F.look, .1); words = [t for t in x.things if t.kind == "word"]
    rows = []
    for r in x.rows + [dict(T=[t], ln=t.ln) for t in words if "xy" in t.ln]:
        T_ = r["T"]; t0 = T_[0]
        if t0.kind != "word": rows.append(f"a {t0.kind} row"); continue
        rows.append(f"'{' '.join(t.text for t in T_)}' letters {round(t0.px * t0.tall)} points tall, colour {names.get(tuple(kit.colour(t0.colour)), t0.colour)}")
    hero = [t for t in words if t.spoken == m["hero"]]
    if hero and d.get("paint") in (None, "picture"):
        big = max(t.px * t.tall for t in words)
        if hero[0].px * hero[0].tall < .6 * big: bad.append(f"the hero word '{hero[0].text}' is much smaller than another word; give it its own line and stress it")
    act = [f"{a['do']} on '{t.text}'" for t in words for a in t.fx if a["do"] != "room"] + [f"{mk['do']} on '{' '.join(t.text for t in mk['T'])}'" for mk in x.marks] + [f"a {s.m['kind']} shape" for s in x.shapes] + ([f"camera {c.get('do', 'move')}" for c in x.cam]) + ([f"a drawn effect: {CAT[m['q']['agent']].LINE}"] if d.get("paint") and d["paint"] != "picture" else []) + ([f"below the words a drawing: {PICS[d['note']['piece']]['LINE']}; its settings {json.dumps(d['note']['set'])}"] if d.get("paint") == "picture" else []) + [f"words enter by {t.how}" for t in words if t.how != "pop"][:2]
    desc = f"Ground colour: {d['ground']} (that is {hue(m['colours'][d['ground']])}); colour names: {', '.join(f'{k} = {hue(v)}' for k, v in m['colours'].items())}. Words arrive one by one as spoken and then stand still unless an action is listed. Lines from top to bottom: " + "; ".join(rows) + f". What happens: {', '.join(act) or 'the lines appear as they are spoken'}."
    return bad, desc
def review(run, m, desc):
    s = f"""You check one screen of a words-on-screen video against its order. Judge ONLY from the description; what it cannot tell, count as met.
THE SCREEN: {desc}
THE ORDER, line by line:
""" + "\n".join(f"{k + 1}. {x}" for k, x in enumerate(m["q"]["show"])) + """
Answer with ONLY JSON: {"results": [{"line": 1, "ok": true, "why": ""}, ...]}. "why" (only when false): what to change, in a few words."""
    r = call(run, "review", "haiku", s, None, effort="low")
    try: return [f"order line {x['line']}: {x['why']}" for x in json_of(r["text"])["results"] if not x["ok"]]
    except Exception: return []
def fallback(m):
    L = [[]]
    for i in range(m["n"]):
        if i == m["hero"]:
            if L[-1]: L.append([])
            L[-1].append(i); L.append([])
        else:
            if len(L[-1]) >= 2: L.append([])
            L[-1].append(i)
    return {"lines": [x for x in L if x], "stress": [m["hero"]]}
def agent(run, p, t, i, note=None, old=None):
    """one called agent from its assignment to a checked screen. -> {screen, settings, tries, caught...}"""
    m = moment(p, t, i); m["colours"] = p["look"]["colours"]; pic = None
    if m["q"].get("pic"):
        pic, tries = picture_agent(run, m, note=note, old=(old or {}).get("picture") if isinstance(old, dict) else None)
    faults = [note] if note else None; st = old; log = {"i": i, "agent": m["q"]["agent"], "code_faults": [], "review_faults": [], "tries": 0}; best = None; start = time.time()
    for k in range(3):
        r = call(run, "fill:" + m["q"]["agent"], "haiku", fill_prompt(m, p, faults, st), None, effort="low", timeout=200); log["tries"] += 1
        try: st = json_of(r["text"])
        except Exception: faults = ["the answer was not JSON"]; continue
        if isinstance(st.get("stress"), list) and m["hero"] not in st["stress"]: st["stress"] = [m["hero"]]
        faults = settings_faults(m, st)
        if not faults:
            try: d = screen(m, st); d = with_picture(d, m, pic) if pic is not None else d; faults, desc = mini(run, m, d)
            except Exception as e: faults = [str(e)]
        if faults: log["code_faults"] += faults; continue
        rv = review(run, m, desc); log["review_faults"] += rv; best = (st, d, desc)
        if not rv or k == 2: break
        faults = rv
    if not best:
        m2 = dict(m, q=dict(m["q"], agent="build_poster")); st = fallback(m); d = screen(m2, st); best = (st, d, "fallback"); log["fallback"] = True
    if pic is not None:
        best[0]["picture"] = pic
        if best[1].get("paint") != "picture": best = (best[0], with_picture(best[1], m, pic), best[2])
    elif m["q"].get("pic"): log["picture_failed"] = m["q"]["pic"]
    log.update(settings=best[0], screen=best[1], desc=best[2], seconds=round(time.time() - start, 1)); return log

# ---------- 3. join: carries, code repairs, the checks over the whole film and over every join ----------
MOVES = ["rise", "left", "pop", "letters", "right", "stretch", "grow"]        # never a way that flies across another line
def movement(S):
    """no two neighbours bring their words in the same way; a screen that already says how (a slam) keeps it"""
    for i, q in enumerate(S):
        way = MOVES[i % len(MOVES)]
        if not any(isinstance(ln, dict) and ln.get("in") for ln in q["lines"]):
            for k, ln in enumerate(q["lines"]):
                if "say" in ln: ln["in"] = {"left": "right", "right": "left"}.get(way, way) if k % 2 and way in ("left", "right") else way
        if not q.get("camera") and i % 3 == 1: q["creep"] = .035
def join(run, p, t, logs):
    S = [json.loads(json.dumps(x["screen"])) for x in logs]; mended = []
    movement(S)
    for i, q in enumerate(p["moments"]):
        if q.get("carry") is not None:
            w = t["words"][q["carry"]]["w"]; core, _ = _base.split(w)
            own = next((ln for ln in S[i]["lines"] if isinstance(ln, dict) and any(_base.plain(x) == _base.plain(core) for x in ln.get("say", "").split())), None)
            if own:                                                               # the screen says the word itself: the old one flies into that place
                W_ = own["say"].split(); k = next(k for k, x in enumerate(W_) if _base.plain(x) == _base.plain(core)); c, tail = _base.split(W_[k].strip("*")); W_[k] = "{" + ("*" + c.rstrip("*") + "*" if "*" in W_[k] else c) + "}" + tail; own["say"] = " ".join(W_)
            elif "paint" not in S[i] and len(S[i]["lines"]) < 4: S[i]["lines"].insert(0, {"say": f"[{core}]", "weight": .45}); S[i]["poster"] = True
            else: mended.append(f"moment {i}: carry dropped (no room)")
    for _ in range(4):
        for k in range(len(S) - 1):
            if S[k + 1]["enter"]["how"] in ("cut", "clear") and S[k].get("creep"): S[k].pop("creep"); mended.append(f"screen {k + 1}: no creep, the next comes without travelling")
        write(run + "/score.json", score_of(p, S)); F = K.Film(run + "/score.json"); bad, tell = F.check(); again = False
        for b in bad:
            x = re.match(r"screen (\d+): (.*)", b)
            if not x: continue
            n = int(x[1]) - 1
            if "is gone" in x[2] and n + 1 < len(S) and S[n + 1]["enter"]["how"] != "cut": S[n + 1]["enter"] = {"how": "cut"}; again = True; mended.append(f"screen {n + 2}: comes by a cut, so the last word before it is seen long enough")
            elif "lie on each other" in x[2] and S[n].get("poster") is not True: S[n]["poster"] = True; again = True; mended.append(f"screen {n + 1}: words overlapped, set as a poster")
            elif "points tall" in x[2] and S[n].get("zone"): S[n]["zone"] = [90, 288, 950, 820]; again = True; mended.append(f"screen {n + 1}: words too small, more room")
            elif "outside the picture" in x[2] and S[n].get("creep"): S[n].pop("creep"); again = True; mended.append(f"screen {n + 1}: creep removed (words to the edge)")
            elif "can hardly be read" in x[2] and S[n].get("paint") == "level": S[n]["note"]["height"] = 900; again = True
        if not again: break
    return F, S, bad, mended
def joins(F, p):
    """the handover table: for every boundary what is on screen just before and just after, where, how big, its colour and how fast; and the faults of the joins"""
    names = {tuple(K.rgb(v)): k for k, v in F.look["colours"].items()}; kit = K.Kit(F.look, .1); table, faults = [], []
    def things(x, f):
        out = {}
        for t in x.things:
            if t.kind != "word": continue
            a, b = F.state(t, f, kit), F.state(t, f - 1, kit)
            if not a or a["alpha"] < .2: continue
            C, C1 = F.camera(x, f), F.camera(x, f - 1); P = C @ np.array([a["x"], a["y"], 1]); Q = C1 @ np.array([(b or a)["x"], (b or a)["y"], 1])
            out[t.text] = {"x": round(float(P[0])), "y": round(float(P[1])), "size": round(float(t.px * t.tall * a["scale"] * math.hypot(C[0, 0], C[1, 0]))), "colour": names.get(tuple(round(v) for v in a["colour"]), "mixed"), "vx": round(float(P[0] - Q[0]) * FPS), "vy": round(float(P[1] - Q[1]) * FPS)}
        return out
    for i in range(1, len(F.screens)):
        o, x = F.screens[i - 1], F.screens[i]; f = x.t0; e = x.enter; before = things(o, f - 1)
        row = {"boundary": i, "frame": f, "second": round(f / FPS, 2), "how": e["how"], "to": e.get("to"), "over_frames": e["over"], "ground": [o.ground, x.ground], "camera_before": round(float(math.hypot(*F.camera(o, f - 1)[0:2, 0])), 3), "camera_after": round(float(math.hypot(*F.camera(x, f)[0:2, 0])), 3), "leaving": before, "arriving": things(x, min(x.t1 - 1, f + e["over"] + 3))}
        for t in x.things:
            if t.carried and t.carried is not True:
                a = things(o, f - 1).get(t.carried.text); z = F.state(t, f, kit)
                if a and z:
                    d = math.hypot(z["x"] - a["x"], z["y"] - a["y"]); row["carried"] = {"word": t.text, "from": [a["x"], a["y"], a["size"]], "jump_px": round(d)}
                    if d > 60: faults.append(f"join {i}: the carried word '{t.text}' jumps {d:.0f} px")
        if e["how"] in ("clear", "cut") and abs(row["camera_before"] - row["camera_after"]) > .02: faults.append(f"join {i}: the camera jumps from {row['camera_before']} to {row['camera_after']}")
        if e["how"] == "cut" and not before: faults.append(f"join {i}: nothing on screen before the cut")
        table.append(row)
    return table, faults
COPIES = ("double_words", "burst", "picture_parade")
def every_frame(F, step=1):
    """draws every frame small and writes down each word as it is laid: where, how big, how strong, from which screen. -> faults"""
    seen = []; word, draw = K.Kit.word, K.Film.draw_screen
    def laid(kit, text, size, colour, M, name="black", track=-.01, alpha=1.0):
        T_ = kit.M @ M; l, t_, r, b = K.ink(text, name, track); pts = T_ @ np.array([[l * size, r * size, l * size, r * size], [t_ * size, t_ * size, b * size, b * size], [1, 1, 1, 1]])
        box = (pts[0].min() / kit.k, pts[1].min() / kit.k, pts[0].max() / kit.k, pts[1].max() / kit.k); al = alpha * kit.alpha
        if al > .3 and len(text) > 1 and box[2] - box[0] > 60: seen.append((text, box, al, now[0]))
        return word(kit, text, size, colour, M, name, track, alpha)
    def screen_(s, kit, x, f, M, alpha=1.0): now[0] = x.n; return draw(s, kit, x, f, M, alpha)
    now = [0]; K.Kit.word, K.Film.draw_screen = laid, screen_; found = {}
    try:
        for f in range(0, F.frames, step):
            seen.clear(); F.moment(f, .12); x = [y for y in F.screens if y.t0 <= f or y.n == 1][-1]
            if x.q.get("paint") in COPIES or any(a["do"] == "repeat" for t in x.things for a in t.fx) or (x.q.get("note") or {}).get("piece") == "parade": continue
            for i, (a, A_, al, sa) in enumerate(seen):
                for b, B_, bl, sb in seen[i + 1:]:
                    ox, oy = min(A_[2], B_[2]) - max(A_[0], B_[0]), min(A_[3], B_[3]) - max(A_[1], B_[1]); small = min((A_[2] - A_[0]) * (A_[3] - A_[1]), (B_[2] - B_[0]) * (B_[3] - B_[1]))
                    share = ox * oy / small if ox > 0 and oy > 0 else 0
                    if a.lower() == b.lower() and sa == sb and abs(A_[0] - B_[0]) + abs(A_[1] - B_[1]) > 4 and share > .2: kind = "the same word twice"
                    elif sa != sb and share > .15 and F.screens[x.n - 1].enter['how'] in ('clear', 'cut'): kind = "a leftover of the screen before lies under"
                    elif sa == sb and share > .25 and a != b: kind = "two words on each other"
                    else: continue
                    found.setdefault((x.n, kind, a, b), []).append(f)
    finally: K.Kit.word, K.Film.draw_screen = word, draw
    return [f"screen {n}: {kind} '{a}' / '{b}', frames {v[0]}-{v[-1]} ({len(v)})" for (n, kind, a, b), v in found.items() if len(v) >= 3]
def shapes_on_words(F):
    out = []
    for x in F.screens:
        for s in x.shapes:
            if s.m["kind"] not in ("rect", "circle"): continue
            for t in x.things:
                if t.kind == "word" and abs(t.x - s.x) < (t.w + s.w) / 2 - 6 and abs(t.y - s.y) < (t.h + s.h) / 2 - 6: out.append(f"screen {x.n}: a {s.m['kind']} lies on '{t.text}'"); break
    return out
def build(run, only=None, note=None):
    p, t = read(run + "/plan.json"), read(run + "/times.json"); os.makedirs(run + "/work", exist_ok=True); start = time.time()
    with ThreadPoolExecutor(6) as pool: logs = list(pool.map(lambda i: agent(run, p, t, i), range(len(p["moments"]))))
    write(run + "/agents.json", logs); return finish(run, p, t, logs, time.time() - start)
def finish(run, p, t, logs, took=0):
    F, S, bad, mended = join(run, p, t, logs)
    for turn in range(3):
        ef = every_frame(F); ids = sorted({int(x.split()[1][:-1]) - 1 for x in ef})
        if not ids or turn == 2: break
        for i in ids:                                                          # code repairs what the every-frame look found
            q = S[i]; h = q["enter"]["how"]
            if turn == 0:
                for ln in q["lines"]: ln.pop("in", None)
                if h == "clear": q["enter"] = {"how": "cut"}
                mended.append(f"screen {i + 1}: words came across each other: they pop, and the screen before is cut away")
            elif q.get("poster"):
                q.pop("poster"); 
                for ln in q["lines"]:
                    if "say" in ln: ln["size"] = "fill" if "*" in ln["say"] else 150
                mended.append(f"screen {i + 1}: still crossing: a layout that does not move")
        write(run + "/score.json", score_of(p, S)); F = K.Film(run + "/score.json"); bad = F.check()[0]
    table, jf = joins(F, p); write(run + "/handover.json", table); sw = shapes_on_words(F)
    A_ = [q["agent"] for q in p["moments"]]
    rep = {"agents_seconds": round(took, 1), "called": sorted(set(A_)), "unused": sorted(set(CAT) - set(A_)), "faults_whole_film": bad, "join_faults": jf, "shapes_on_words": sw, "code_mended_at_join": mended,
           "every_frame_faults": ef, "tries": sum(x["tries"] for x in logs), "fallbacks": [x["i"] for x in logs if x.get("fallback")], "code_caught": [(x["i"], x["agent"], x["code_faults"]) for x in logs if x["code_faults"]], "reviewer_caught": [(x["i"], x["agent"], x["review_faults"]) for x in logs if x["review_faults"]]}
    write(run + "/build.json", rep)
    for k, v in rep.items(): print(k, ":", v)
    return rep

def redraw(run):
    """the drawing code changed: draw every screen again from the settings the workers gave; no model is called"""
    p, t = read(run + "/plan.json"), read(run + "/times.json"); logs = read(run + "/agents.json")
    for x in logs:
        m = moment(p, t, x["i"]); m["colours"] = p["look"]["colours"]
        if not x.get("fallback"):
            x["screen"] = screen(m, x["settings"])
            if x["settings"].get("picture") is not None: x["screen"] = with_picture(x["screen"], m, x["settings"]["picture"])
    write(run + "/agents.json", logs); return finish(run, p, t, logs)
def recall(run, ids, notes=None):
    """call the agents of some moments again (with a note), leave every other screen as it is"""
    p, t = read(run + "/plan.json"), read(run + "/times.json"); logs = read(run + "/agents.json"); start = time.time()
    with ThreadPoolExecutor(6) as pool: new = list(pool.map(lambda i: agent(run, p, t, i, note=(notes or {}).get(i), old=logs[i]["settings"] if notes else None), ids))
    for x in new: logs[x["i"]] = x
    write(run + "/agents.json", logs); return finish(run, p, t, logs, time.time() - start)

# ---------- 4. looking, and the film ----------
def stills(run, frames, name="stills"):
    """at most 8 small pictures. frames: screen numbers (end of that screen) or 'f123'"""
    import safe
    with safe.heavy("words A stills"):
        F = K.Film(run + "/score.json"); P = []
        for a in frames[:8]:
            f = int(a[1:]) if a.startswith("f") else F.screens[int(a) - 1].t1 - 2
            P.append((F.picture(f, .4), a if a.startswith("f") else f"{a} {F.screens[int(a) - 1].q.get('paint') or p_agent(run, int(a) - 1)}"))
        K.sheet(P, 4, f"{run}/{name}.png", 270)
def p_agent(run, i): return read(run + "/plan.json")["moments"][i]["agent"][:11]
def video(run, out):
    import safe
    from multiprocessing import Pool
    with safe.heavy("words A film"):
        start = time.time(); F = K.Film(run + "/score.json"); part = out + ".part.mp4"
        snd = ["-i", F.audio, "-c:a", "aac", "-b:a", "192k"] if F.audio else []
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-", *snd, "-t", f"{F.frames / FPS:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-threads", "6", part], stdin=subprocess.PIPE); small = []
        from PIL import Image
        with Pool(4) as pool:
            for b in pool.imap(K._one, [(F.file, f, 1.0) for f in range(F.frames)], 6):
                p.stdin.write(b); small.append(np.asarray(Image.fromarray(np.frombuffer(b, np.uint8).reshape(1920, 1080, 3)).convert("L").resize((270, 480), Image.BOX), np.float32))
        p.stdin.close()
        if p.wait(): raise SystemExit("ffmpeg failed")
        os.replace(part, out); m = K.measured(F, small); write(run + "/measured.json", m)
        print(f"film {out}: {F.frames / FPS:.1f} s, made in {time.time() - start:.0f} s; measured: {m or 'every word is seen when heard'}")
if __name__ == "__main__":
    what, run = sys.argv[1], A + "/runs/" + sys.argv[2]
    if what == "plan": do_plan(run)
    elif what == "build": build(run)
    elif what == "redraw": redraw(run)
    elif what == "frames": print("\n".join(every_frame(K.Film(run + "/score.json"))) or "no word twice, no leftover")
    elif what == "recall": recall(run, [int(v) for v in sys.argv[3].split(",")])
    elif what == "stills": stills(run, sys.argv[3].split(","), sys.argv[4] if len(sys.argv) > 4 else "stills")
    elif what == "video": video(run, A + "/" + sys.argv[3])
    elif what == "all": build(run)
