# THE VIDEO AS SHEETS. Each of tonight's three workflows gives the same rows (read from its own built files, never changed);
# code expands the rows to every frame (the trace) and draws stills with the workflow's own renderer. No model here.
import os, sys, json, re, copy, math, importlib.util
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.relpath(os.path.abspath(__file__))) or "."
N = os.path.dirname(HERE) or ".."                      # research/night of roles
FPS = 10                                                # the trace: ten pictures a second, every one compared
J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
D, R, E = f"{N}/words D carried", f"{N}/the drawer", f"{N}/example kind"
NAMES = {"D": "a sheet of paper that folds and grows (words on screen, one carried thing)", "R": "bees and honey (words on screen with small drawings)", "E": "a man talking about questions he answers, with a picture for every named thing"}
strip = lambda w: w.strip(".,:;!?").lower()

def word_row(n, a, b, W, colour="ink", key="", enter="pop", act="none"):
    return {"id": f"w{n}", "n": n, "text": " ".join(w["w"] for w in W[a:b + 1]), "key": key, "colour": colour, "size": 1.0, "dx": 0, "dy": 0, "enter": enter, "act": act, "show": True}
def thing(id, n, name, a, b, place, colour, shows="", states=None, beside=None, label="", act="none"):
    return {"id": id, "n": n, "name": name, "shows": shows, "from": a, "to": b, "place": place, "size": 1.0, "dx": 0, "dy": 0, "colour": colour, "speed": "normal", "act": act, "label": label, "states": states or [], "beside": beside or [], "show": True}

def base_D():
    plan = J(D, "runs/y1/plan.json"); C = J(D, "runs/y1/carrier.json"); sc = J(D, "runs/y1/score.json"); tr = J(D, "runs/y1/track.json"); T = J(D, "times yesterday.json"); W = T["words"]
    U, cur = [], []
    for i, w in enumerate(W):
        cur.append(i); nx = W[i + 1] if i + 1 < len(W) else None
        if nx is None or (re.search(r"[.!?:,;]$", w["w"]) and nx["s"] - w["s"] >= .4 and nx["s"] - W[cur[0]]["s"] >= .6): U.append(cur); cur = []
    V = {"moments": [], "look": {"grounds": {}, "roundness": "normal"}, "words": [], "things": []}
    for n, p in enumerate(plan["phrases"], 1):
        ids = [i for u in p["units"] for i in U[u - 1]]; a, b = ids[0], ids[-1]; q = sc["screens"][n - 1]; act = p.get("act", "-").split()[0]
        V["moments"].append({"n": n, "a": a, "b": b, "s": W[a]["s"], "e": W[ids[-1] + 1]["s"] if b + 1 < len(W) else T["length"], "words": " ".join(W[i]["w"] for i in ids)})
        V["look"]["grounds"][str(n)] = p["ground"]
        V["words"].append(word_row(n, a, b, W, "accent", p.get("key", ""), q["lines"][-1].get("in", "pop"), act if act != "-" else "none"))
        e = C.get(str(n)) or {}; pl = [strip(W[i]["w"]) for i in ids]
        states = [{"on": ids[pl.index(strip(s["on"]))] if strip(s["on"]) in pl else a, "state": ", ".join(f"{k}={v}" for k, v in (s.get("knobs") or {}).items()) or "same"} for s in e.get("steps", [])]
        V["things"].append(thing(f"t{n}", n, "paper", a, b, p["place"], plan["colour"], p["line"], states, [x for x in p.get("beside", [])], e.get("label", "")))
    return {"key": "D", "about": NAMES["D"], "canvas": [1080, 1920], "length": T["length"], "W": W, "V": V}

def base_R():
    import itertools
    P = J(R, "plans/bees.json"); T = J(R, "plans/bees times.json"); W = T["words"]; sc = J(R, "videos/bees/score.json"); st = J(R, "videos/bees/stage.json")
    V = {"moments": [], "look": {"grounds": {}, "roundness": "normal", "palette": "warm"}, "words": [], "things": []}; i = 0
    for n, q in enumerate(sc["screens"], 1):
        cnt = sum(len(l["say"].split()) for l in q["lines"]); a, b = i, i + cnt - 1; i = b + 1
        V["moments"].append({"n": n, "a": a, "b": b, "s": W[a]["s"], "e": W[b + 1]["s"] if b + 1 < len(W) else T["length"], "words": " ".join(w["w"] for w in W[a:b + 1])})
        V["look"]["grounds"][str(n)] = "orange"; key = next((w.strip("*") for l in q["lines"] for w in l["say"].split() if w.startswith("*")), "")
        V["words"].append(word_row(n, a, b, W, "paper", key))
    near = lambda f: min(range(len(W)), key=lambda k: abs(W[k]["s"] * 30 - 3 - f))
    mom = lambda w: next(m["n"] for m in V["moments"] if m["a"] <= w <= m["b"])
    for k, sh in enumerate(st["shots"], 1):
        a, b = near(sh["from"]), (near(sh["to"]) - 1 if sh["to"] < T["length"] * 30 - 5 else len(W) - 1)
        d = next(x for x in P["drawings"] if x["name"] == sh["name"]); goes = st["drawings"][sh["name"]]["goes"]
        states = [{"on": near(f), "state": d["states"][s]["name"]} for f, s in goes if sh["from"] <= f < sh["to"]]
        t = thing(f"t{k}", mom(a), sh["name"], a, b, sh["place"], "gold", d["states"][0]["seen"], states); t["all_states"] = [x["name"] for x in d["states"]]; V["things"].append(t)
    return {"key": "R", "about": NAMES["R"], "canvas": [1080, 1920], "length": T["length"], "W": W, "V": V}

def base_E():
    job = J(E, "runs/a_opus/job.json"); W = job["words"]; L = W[-1]["e"] + .2
    V = {"moments": [], "look": {"grounds": {}, "roundness": "normal"}, "words": [], "things": []}
    FOOT = {"talk", "punch_in", "word_behind", "face_brackets", "head_labels", "speaker_page", "words_beside"}
    for n, m in enumerate(job["moments"], 1):
        a, b = m["from"], m["to"]
        V["moments"].append({"n": n, "a": a, "b": b, "s": m["s"], "e": m["e"], "words": " ".join(w["w"] for w in W[a:b + 1])})
        V["look"]["grounds"][str(n)] = "room" if m["agent"] in FOOT else "lightpage"
        key = m["set"].get("word") or (W[m["big"]]["w"] if m.get("big") is not None else W[m["slant"]]["w"] if m.get("slant") is not None else "")
        V["words"].append(word_row(n, a, b, W, "white" if m["agent"] in FOOT else "ink", strip(key), m["in"]))
        if m["agent"] not in ("talk", "punch_in", "words_beside"):
            s = m["set"]; name = s.get("obj") or {"word_behind": "giant word", "face_brackets": "brackets", "head_labels": "labels", "speaker_page": "black-and-white speaker", "shape_of_many": "crowd shape", "counting_card": "counting card"}.get(m["agent"], m["agent"])
            items = s.get("labels") or []; states = [{"on": x["on"], "state": "label " + x["text"]} for x in items] or ([{"on": s["on"], "state": "appears"}] if "on" in s else [])
            label = s.get("label") or s.get("number") or (s.get("word") if m["agent"] == "word_behind" else "") or ", ".join(x["text"] for x in items)
            t = thing(f"t{n}", n, name, a, b, m["at"], "blue" if m["agent"] != "word_behind" else "white", m["agent"].replace("_", " "), states, [], str(label), s.get("act") if s.get("act") not in (None, "none") else "none")
            if s.get("count"): t["count"] = s["count"]
            V["things"].append(t)
    return {"key": "E", "about": NAMES["E"], "canvas": [1920, 1080], "length": L, "W": W, "V": V}

_B = {}
def base(k):
    if k not in _B: _B[k] = {"D": base_D, "R": base_R, "E": base_E}[k]()
    return copy.deepcopy(_B[k])

# ---------- the trace: every frame, every visible item with all that can be seen of it. Dependencies are by construction ----------
PLACE = {  # centre x, centre y, width, height
 "D": {"low": (540, 1125, 960, 650), "high": (540, 650, 960, 700), "left": (250, 880, 400, 1100), "right": (830, 880, 400, 1100), "small": (540, 1285, 400, 310), "full": (540, 860, 960, 1200), "off": (540, 2300, 280, 300)},
 "R": {"big": (540, 745, 860, 860), "low": (540, 1125, 640, 640), "top": (540, 630, 660, 660), "small": (330, 1290, 340, 340), "off": (540, 2300, 300, 300)},
 "E": {"left": (1370, 580, 860, 800), "right": (550, 580, 860, 800), "top": (960, 700, 1100, 650), "bottom": (960, 420, 1100, 600), "off": (960, 1600, 400, 400)}}
WORDS = {  # the words' room: centre x, centre y, width, height
 "D": {"low": (520, 525, 860, 450), "high": (520, 1245, 860, 390), "left": (727, 870, 455, 1060), "right": (335, 870, 490, 1060), "small": (520, 685, 860, 770), "full": (540, 910, 740, 700), "off": (520, 870, 860, 1100)},
 "R": {"big": (520, 1320, 860, 240), "low": (520, 535, 860, 490), "top": (520, 1220, 860, 440), "small": (520, 685, 860, 790), "off": (520, 880, 860, 1040)},
 "E": {"left": (450, 540, 720, 420), "right": (1470, 540, 720, 420), "top": (960, 220, 1600, 260), "bottom": (960, 880, 1500, 260), "off": (960, 540, 1400, 500)}}
SPEEDS = {"slow": .5, "normal": 1.0, "fast": 2.0}
def seconds(B, i, end=False): W = B["W"]; i = max(0, min(len(W) - 1, int(i))); return (W[i + 1]["s"] if i + 1 < len(W) else B["length"]) if end else W[i]["s"]
def places_of(B, V, n):
    """where the words stand in moment n: the room the thing on screen leaves"""
    m = next(x for x in V["moments"] if x["n"] == n)
    t = next((t for t in V["things"] if t["show"] and t["from"] <= m["a"] <= t["to"]), None)
    p = t["place"] if t else "off"
    if B["key"] == "E": p = {"left": "left", "right": "right", "top": "bottom", "bottom": "top"}.get(t["place"], "bottom") if t else "bottom"; p = {"left": "left", "right": "right"}.get(p, p)
    return WORDS[B["key"]].get(p) or next(iter(WORDS[B["key"]].values()))
def box_thing(B, t):
    if t.get("box"): cx, cy, w, h = t["box"]; return (cx + float(t["dx"]), cy + float(t["dy"]), w * float(t["size"]), h * float(t["size"]))
    cx, cy, w, h = PLACE[B["key"]].get(t["place"]) or next(iter(PLACE[B["key"]].values()))
    k = float(t["size"]); return (cx + float(t["dx"]), cy + float(t["dy"]), w * k, h * k)
def box_words(B, V, row):
    cx, cy, w, h = places_of(B, V, row["n"]); k = float(row["size"]); return (cx + float(row["dx"]), cy + float(row["dy"]), w * k, h * k)
def trace(B, V=None):
    """-> list per frame of {item id: {attribute: value}}"""
    V = V or B["V"]; n = int(B["length"] * FPS); out = [dict() for _ in range(n)]; look = V["look"]
    def put(key, a, b, d):
        for f in range(max(0, int(round(a * FPS))), min(n, int(round(b * FPS)))): out[f].setdefault(key, {}).update(d(f / FPS) if callable(d) else d)
    for m in V["moments"]:
        put("ground", m["s"], m["e"], {"colour": look["grounds"].get(str(m["n"])), })
    for w in V["words"]:
        m = next(x for x in V["moments"] if x["n"] == w["n"])
        if not w.get("show", True): continue
        x, y, ww, hh = box_words(B, V, w)
        put(f"words:{w['n']}", m["s"], m["e"], {**{k: w[k] for k in ("text", "key", "colour", "enter", "act", "size")}, "x": round(x), "y": round(y), "w": round(ww), "h": round(hh)})
    for t in V["things"]:
        if not t.get("show", True): continue
        s0, s1 = seconds(B, t["from"]), seconds(B, t["to"], True); x, y, w, h = box_thing(B, t)
        states = sorted(t.get("states") or [], key=lambda q: q["on"])
        def at(sec, t=t, states=states, x=x, y=y, w=w, h=h, s0=s0):
            now = "first"
            for q in states:
                if sec >= seconds(B, q["on"]) - .05: now = q["state"]
            return {"name": t["name"], "art": t.get("art", ""), "colour": t["colour"], "speed": t["speed"], "act": t["act"], "state": now, "x": round(x), "y": round(y), "w": round(w), "h": round(h), "size": t["size"]}
        put(f"thing:{t['name']}", s0, s1, at)
        if t.get("label"): put("label", seconds(B, t["label_from"]) if t.get("label_from") is not None else s0, s1, {"text": t["label"], "on": t["name"], "x": round(x), "y": round(y), "size": t.get("label_size") or t["size"], "colour": t.get("label_colour", "auto")})   # printed ON the thing: it follows it
        if t.get("count"): put("count", s0, s1, {"n": t["count"]})
        for name in t.get("beside") or []: put(f"beside:{name}", s0, s1, {"x": round(x + w / 2 + 120), "y": round(y), "size": t["size"], "colour": "yellow"})    # stands beside it, at its scale
    return out

# ---------- stills: the workflow's own renderer, the rows laid over it ----------
def _mod(name, path):
    if name in sys.modules: return sys.modules[name]
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); sys.modules[name] = m; s.loader.exec_module(m); return m
def rel(p, start): return os.path.relpath(p, start).replace("\\", "/")
COL = {"gold": "#E9B22E", "ink": "#16161A", "paper": "#FBF0DC", "white": "#F4F0E6", "cream": "#F4E9CC", "yellow": "#FFD23F", "orange": "#F2771F", "red": "#E0402A", "blue": "#2F62FF", "lightblue": "#6FB7FF", "green": "#2FA35A", "brown": "#8A5A32", "grey": "#9BA0AA", "black": "#20222B", "snow": "#EAF3FF",
       "night": "#12131A", "wine": "#6B1526", "sky": "#8FC7FF", "pink": "#FF6FA5", "purple": "#7A4BD6"}
def still(B, V, secs, out):
    """one small picture per second asked, side by side; words D and the drawer only (their own words tool). Call inside the lock."""
    from PIL import Image
    k = B["key"]; folder = D if k == "D" else R; sys.path[:0] = [p for p in (folder,) if p not in sys.path]
    d = f"{HERE}/runs/_still"; os.makedirs(d, exist_ok=True)
    kin = _mod("kinD", f"{D}/kin.py") if k == "D" else _mod("kinetic", f"{N}/../kinds by skill/words on screen/tool/kinetic.py")
    base = B["V"]
    if k == "D": sc = J(D, "runs/y1/score.json"); times = f"{D}/times yesterday.json"; code = f"{D}/stage.py"
    else: sc = J(R, "videos/bees/score.json"); times = f"{R}/plans/bees times.json"; code = f"{R}/videos/bees/stage.py"
    sc["times"] = rel(times, d); sc["code"] = rel(code, d)
    for q, w, w0 in zip(sc["screens"], V["words"], base["words"]):
        x0, y0, x1, y1 = q["zone"]; kk = w["size"]; cx, cy = (x0 + x1) / 2 + w["dx"], (y0 + y1) / 2 + w["dy"]; q["zone"] = [round(cx - (x1 - x0) * kk / 2), round(cy - (y1 - y0) * kk / 2), round(cx + (x1 - x0) * kk / 2), round(cy + (y1 - y0) * kk / 2)]
        if w["text"] != w0["text"] or not w["show"]: q["lines"] = [{"say": w["text"] if w["show"] else " "}]
        if w["colour"] != w0["colour"]:
            for l in q["lines"]: l["colour"] = COL.get(w["colour"], w["colour"])
        g = V["look"]["grounds"].get(str(w["n"]))
        if g != base["look"]["grounds"].get(str(w["n"])): q["ground"] = COL.get(g, g)
    if k == "D":
        tr = J(D, "runs/y1/track.json"); tr["drawing"] = rel(os.path.join(D, "drawings/folded_sheet.py"), d); json.dump(tr, open(f"{d}/track.json", "w", encoding="utf-8"))
        for q in sc["screens"]: q["note"] = {"track": rel(f"{d}/track.json", folder)}
    json.dump(sc, open(f"{d}/score.json", "w", encoding="utf-8"), ensure_ascii=False)
    F = kin.Film(os.path.abspath(f"{d}/score.json")); shots = []
    for s in secs:
        f = min(F.frames - 1, round(s * 30))
        cur = next((t for t in V["things"] if t["show"] and seconds(B, t["from"]) <= s < seconds(B, t["to"], True)), None)
        if k == "D":
            st = F.code; T = st.track(os.path.join(st.HERE, F.screens[0].q["note"]["track"]))
            fresh = st._T; fresh.clear(); T = st.track(os.path.join(st.HERE, F.screens[0].q["note"]["track"]))
            if cur is None: T.box[:] = st.PLACES["off"][0]
            else:
                x0, y0, x1, y1 = T.box[f]; cx, cy = (x0 + x1) / 2 + cur["dx"], (y0 + y1) / 2 + cur["dy"]
                if cur["place"] != base["things"][int(cur["id"][1:]) - 1]["place"] if cur["id"][1:].isdigit() else False: x0, y0, x1, y1 = st.PLACES[cur["place"]][0]; cx, cy = (x0 + x1) / 2 + cur["dx"], (y0 + y1) / 2 + cur["dy"]
                kk = cur["size"]; T.box[f] = (cx - (x1 - x0) * kk / 2, cy - (y1 - y0) * kk / 2, cx + (x1 - x0) * kk / 2, cy + (y1 - y0) * kk / 2)
                T.main = cur["colour"]; T.label[f] = cur["label"].upper() if cur.get("label_from") is None or seconds(B, cur["label_from"]) <= s else ""
                if not hasattr(st.D, "text0"): st.D.text0 = st.D.text
                ls, lc = (cur.get("label_size") or 1.0), cur.get("label_colour")
                st.D.text = lambda d, t_, x_, y_, size, colour=None, maxw=None, alpha=1.0, turn=0, ls=ls, lc=lc, lab=cur["label"].upper(), st=st: st.D.text0(d, t_, x_, y_, size * ls if t_ == lab else size, (COL.get(lc, lc) if lc and t_ == lab else colour), maxw * ls if maxw and t_ == lab else maxw, alpha, turn)
                for b in T.beside: T.beside[b][f] = 1.0 if b in cur["beside"] else 0.0
                if cur.get("art"): T.box[f] = st.PLACES["off"][0]
            m_ = next((m for m in V["moments"] if m["s"] <= s < m["e"]), V["moments"][-1]); g_ = V["look"]["grounds"].get(str(m_["n"]))
            if g_ in st.GROUNDS and g_ != base["look"]["grounds"].get(str(m_["n"])): T.ground[max(0, f - 8):f + 1] = [g_] * (f + 1 - max(0, f - 8))
        else:
            st = F.code; st.ST["shots"] = []; 
            if cur is not None:
                st.PLACES[cur["id"]] = (box_thing(B, cur)[0], box_thing(B, cur)[1], box_thing(B, cur)[2])
                orig = J(R, "videos/bees/stage.json"); dr = orig["drawings"].get(cur["name"])
                if not dr and cur.get("art"): dr = {"label": "", "goes": [], "path": cur["art"]}
                if dr and cur.get("all_states"):
                    dr = dict(dr, goes=[[max(0, round(B["W"][q["on"]]["s"] * 30) - 3), cur["all_states"].index(q["state"])] for t in V["things"] if t["name"] == cur["name"] and t["show"] for q in t["states"] if q["state"] in cur["all_states"]])
                    dr["goes"].sort()
                if dr:
                    st.ST["drawings"][cur["name"]] = dr; st.ST["shots"] = [{"from": 0, "to": 10 ** 6, "place": cur["id"], "name": cur["name"]}]
                    if cur.get("art"): st.FN[cur["name"]] = st.D.load_drawing(cur["art"])
                    else: st.FN[cur["name"]] = st.D.load_drawing(os.path.join(st.H, dr["path"]))
        arr = F.picture(f, .25, blur=False)
        for t in V["things"]:
            if t.get("art") and (t.get("box") or k == "D") and t["show"] and seconds(B, t["from"]) <= s < seconds(B, t["to"], True):      # a thing added by a note
                dr = _mod("drawer", f"{R}/drawer.py"); kit = dr.K.Kit({"colours": dr.colours("warm"), "font": "impact"}, .25); kit.a = arr.astype("float32")
                bx = box_thing(B, t); dr.put(kit, dr.load_drawing(t["art"]), bx[0], bx[1], min(bx[2], bx[3]), 1.0, 0.4, dr.colours("warm", "")); arr = kit.a.clip(0, 255).astype("uint8")
        im = Image.fromarray(arr); shots.append(im)
    W_ = sum(i.width for i in shots) + 6 * (len(shots) - 1); sheet = Image.new("RGB", (W_, shots[0].height), (255, 0, 255)); x = 0
    for i in shots: sheet.paste(i, (x, 0)); x += i.width + 6
    sheet.save(out)
