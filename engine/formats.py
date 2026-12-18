# Formats: one kind of video of one channel (say "meme Shorts from my game"), automated from a few videos a flagship model made.
# A format is a folder of plain files, formats/<name>/:
#   format.json      what it is, its examples, the workflow version in use
#   style.md         what this kind of video is (written from the examples, or by the video reader: cache/reader/style/<channel>/)
#   examples/<n>/    an accepted video: input.md (the idea and what happens), media.json, project.json, cutlist.json (the video as a
#                    short list, made by code), session.jsonl (the diary lines of the chat that made it), notes.json (the owner's words), cost.json
#   jobs.json        the take-apart: the kinds of job, fixed or variable, what each owns in the video and what it waits for
#   workflow.json    the automation in use: for each job who does it (code, haiku, sonnet, opus), how much instruction, the text, and the
#                    measured numbers that justify it; versions/v<k>.json keeps every earlier one, so an update can be undone
#   learned.json     every rule learnt after the start: from which note on which video, "this video only" or "from now on", sure or not
#   replay/<job>.json the replay tests: each candidate's price and score against the accepted video
# The workflow runs on the crew runner as it is (engine/crew.py, a plan): code here only writes the plan and the exact calls.
import os, re, json, time, glob, shutil, random
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); FORMATS = os.path.join(APP, "formats")
NOISE = 0.6                                                                  # a difference in score smaller than this is not trusted (one run per cell)

# ---------- files ----------
def home(fmt, *p): return os.path.join(FORMATS, fmt, *p)
def read(fmt, name, empty=None):
    f = home(fmt, name)
    if not os.path.exists(f): return empty
    with open(f, encoding="utf-8") as h: return json.load(h) if f.endswith(".json") else h.read()
def write(fmt, name, data):
    f = home(fmt, name); os.makedirs(os.path.dirname(f), exist_ok=True); new = f + ".new"
    with open(new, "w", encoding="utf-8") as h:
        if f.endswith(".json"): json.dump(data, h, ensure_ascii=False, indent=1)
        else: h.write(data)
    os.replace(new, f); return f
def create(fmt, channel, about):
    if not re.fullmatch(r"[a-z0-9_]+", fmt): raise ValueError("a format's name is lower case letters, digits and _")
    if not read(fmt, "format.json"): write(fmt, "format.json", {"name": fmt, "channel": channel, "about": about, "created": time.strftime("%Y-%m-%d"), "examples": [], "workflow": None})
    for f, d in (("learned.json", {"rules": []}),): read(fmt, f) is None and write(fmt, f, d)
    return read(fmt, "format.json")
def examples(fmt): return sorted((os.path.basename(d) for d in glob.glob(home(fmt, "examples", "*")) if os.path.isdir(d)), key=lambda x: (len(x), x))

# ---------- an accepted video becomes an example ----------
PRICE = {"fable": (8, 16, 0.2, 40), "opus": (4, 8, 0.2, 20), "sonnet": (2, 4, 0.1, 10), "haiku": (0.1, 0.2, 0.01, 0.5)}      # as engine/diary.py: new, kept, read again, written; per million tokens
def worth(models):
    return sum(p[0] * u.get("inputTokens", 0) + p[1] * u.get("cacheCreationInputTokens", 0) + p[2] * u.get("cacheReadInputTokens", 0) + p[3] * u.get("outputTokens", 0) for m, u in (models or {}).items() for k, p in PRICE.items() if k in m) / 1e6
def session(logs, video):
    """every diary line of the chats about one video (by its folder name), in order"""
    out = []
    for f in sorted(glob.glob(os.path.join(logs, "*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            try: o = json.loads(l)
            except ValueError: continue
            if os.path.basename(str(o.get("video") or "")) == video: out.append(o)
    return out
def notes_of(lines):
    """the owner's messages in order: the first is the brief, the others are notes; with what each answer cost"""
    out, cur = [], None
    for o in lines:
        if o["what"] == "owner": cur = {"at": o["at"], "text": o.get("text", ""), "worth": 0.0, "seconds": 0}; out.append(cur)
        elif o["what"] == "done" and cur is not None:
            m = o.get("models") if isinstance(o.get("models"), dict) else {}
            cur["worth"] = round(cur["worth"] + worth(m), 3); cur["seconds"] += int(o.get("seconds") or 0)
    return out
def add_example(fmt, n, project_dir, logs, input_file, media, accepted=True):
    """copies an accepted video and the record of the chat that made it into formats/<fmt>/examples/<n>/"""
    d = home(fmt, "examples", str(n)); os.makedirs(d, exist_ok=True)
    for f in ("project.json", "measured.json"): shutil.copyfile(os.path.join(project_dir, f), os.path.join(d, f))
    shutil.copyfile(input_file, os.path.join(d, "input.md"))
    lines = session(logs, os.path.basename(project_dir.rstrip("/\\")))
    with open(os.path.join(d, "session.jsonl"), "w", encoding="utf-8") as h: h.writelines(json.dumps(o, ensure_ascii=False) + "\n" for o in lines)
    notes = notes_of(lines); write(fmt, f"examples/{n}/notes.json", {"brief": notes[0] if notes else None, "notes": notes[1:], "accepted": accepted})
    write(fmt, f"examples/{n}/cost.json", {"flagship": round(sum(x["worth"] for x in notes), 3), "first_build": notes[0]["worth"] if notes else 0, "notes": round(sum(x["worth"] for x in notes[1:]), 3), "seconds": sum(x["seconds"] for x in notes)})
    write(fmt, f"examples/{n}/media.json", media); write(fmt, f"examples/{n}/where.json", {"project": os.path.abspath(project_dir).replace("\\", "/")}); p = json.load(open(os.path.join(d, "project.json"), encoding="utf-8")); write(fmt, f"examples/{n}/cutlist.json", cutlist(p))
    F = read(fmt, "format.json"); F["examples"] = sorted(set(F["examples"]) | {str(n)}, key=lambda x: (len(x), x)); write(fmt, "format.json", F); return d

# ---------- a style read by the video reader (engine/reader.py: cache/reader/style/<channel>/) ----------
def take_style(fmt, folder):
    """the reader's style.md / style.json / workflow.json come in beside the format's own style: its findings keep their sure/unsure
    marks and become the open questions to try (unsure) or the rules the take-apart must respect (sure). Nothing is overwritten"""
    d = json.load(open(os.path.join(folder, "style.json"), encoding="utf-8")); F = d.get("findings", [])
    write(fmt, "reader/style.json", d); shutil.copyfile(os.path.join(folder, "style.md"), home(fmt, "reader", "style.md"))
    if os.path.exists(os.path.join(folder, "workflow.json")): shutil.copyfile(os.path.join(folder, "workflow.json"), home(fmt, "reader", "workflow.json"))
    sure = [f for f in F if f.get("sure") is True or str(f.get("sure", "")).lower().startswith("sure")]; X = read(fmt, "format.json"); X["reader_style"] = {"from": folder.replace("\\", "/"), "findings": len(F), "sure": len(sure), "taken": time.strftime("%Y-%m-%d %H:%M")}; write(fmt, "format.json", X)
    return {"findings": len(F), "sure": len(sure)}

# ---------- the video as a short list (code, from project.json) ----------
def tnum(x, d=0.0):
    try: return float(x)
    except (TypeError, ValueError): return d
def cutlist(p):
    """shots (time, source, camera, effects, way in, cut-outs), captions, sounds: what the jobs make, without the rest of the file"""
    shots, texts, sounds = [], [], []
    pic = next((t["items"] for t in p["tracks"] if t["id"] == "picture"), [])
    starts = [tnum(i.get("start")) for i in pic] + [tnum(p.get("end"), 0)]
    for k, i in enumerate(pic):
        a, b = starts[k], starts[k + 1] if k + 1 < len(starts) else tnum(p.get("end"))
        src = i.get("source") or {}; v = i.get("view") or []
        shots.append({"id": i["id"], "a": round(a, 2), "b": round(b, 2), "src": [src.get("from"), src.get("to")] if "from" in src else {"hold": src.get("hold")},
                      "view": [[round(k_[0], 2), k_[1], k_[2], k_[3]] for k_ in v], "effects": [{"type": e["type"], **({"at": round(tnum(e.get("start"), a) - a, 2)} if "start" in e else {})} for e in i.get("effects", [])],
                      "enter": i.get("enter"), "cutouts": [{"id": c["id"], "src": c.get("source"), "crop": c.get("crop"), "width": c.get("width"), "place": c.get("place"), "at": round(tnum(c.get("start"), a) - a, 2)} for c in i.get("parts", []) if c.get("kind") == "cutout"]})
    for t in p["tracks"]:
        for i in t["items"] + [c for x in t["items"] for c in x.get("parts", [])]:                     # words on a shot count as captions too
            if i.get("kind") == "text": texts.append({"id": i["id"], "a": round(tnum(i.get("start")), 2), "b": round(tnum(i.get("end"), tnum(i.get("start")) + 1), 2), "text": i.get("text"), "style": i.get("style"), "place": i.get("place"), "size": i.get("size")})
            if i.get("kind") == "sound": sounds.append({"id": i["id"], "a": round(tnum(i.get("start")), 2), "resource": i.get("resource")})
    return {"total": tnum(p.get("end")), "styles": p.get("styles", {}), "shots": shots, "texts": texts, "sounds": sounds}

# ---------- what each kind of job owns, and how a copy is made without it ----------
OWNS = {"cut": "which seconds of the source, in which order and how long (the shots themselves)",
        "aim": "where the camera looks and zooms in each shot, and the cut-outs that enlarge a piece of the picture",
        "captions": "the words on screen: what they say, when, where, how they come in",
        "fx": "effects on the shots (dim, shake, flash, vignette...) and the way into each shot (whip, zoom, dissolve)",
        "sound": "the sound effects: which file, when"}
def strip_calls(cl, owns):
    """edit calls that take out what these owns made, keeping everything else: the starting point of a replay"""
    calls = []
    if "captions" in owns: calls += [{"do": "remove", "items": t["id"]} for t in cl["texts"]]
    if "sound" in owns: calls += [{"do": "remove", "items": s["id"]} for s in cl["sounds"]]
    for s in cl["shots"]:
        if "aim" in owns:
            calls += [{"do": "remove", "items": c["id"]} for c in s["cutouts"]]
            if s["view"]: k = s["view"][0]; calls.append({"do": "set", "items": s["id"], "view": [[0, 960, 540, 1]]})
        if "fx" in owns:
            if s["effects"]: calls.append({"do": "set", "items": s["id"], "effects": None})
            if s["enter"]: calls.append({"do": "set", "items": s["id"], "enter": None})
    return calls

# ---------- scores by code: 0 to 5, against the accepted video ----------
def words(t): return re.findall(r"[a-z0-9]+", str(t or "").lower())
def near(a, b, tol): return max(0.0, 1 - abs(a - b) / tol)
def match(ref, got, key, tol):
    """each accepted thing paired with the best unpaired one made: (pairs, how well each fits 0..1)"""
    used, out = set(), []
    for r in ref:
        best = max(((key(r, g), k) for k, g in enumerate(got) if k not in used), default=(0, None))
        if best[1] is not None and best[0] > 0: used.add(best[1])
        out.append(best[0])
    return out, len(got) - len(used)
def at_t(view, f):
    """the camera of a shot at its fraction f: (x, y, zoom)"""
    if not view: return (960, 540, 1)
    v = sorted(view); prev = v[0]
    for k in v:
        if k[0] >= f:
            if k[0] == prev[0]: return tuple(k[1:4])
            u = (f - prev[0]) / (k[0] - prev[0]); return tuple(prev[i] + (k[i] - prev[i]) * u for i in (1, 2, 3))
        prev = k
    return tuple(v[-1][1:4])
def iou(a, b):
    if not a or not b: return 0.0
    w = max(0, min(a[2], b[2]) - max(a[0], b[0])); h = max(0, min(a[3], b[3]) - max(a[1], b[1])); i = w * h
    return i / max(1, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - i)
def score(ref, got, base, owns):
    """(0..5, why). What the job owns is compared with the accepted video; what it does not own must be as it was (base)"""
    parts, why = [], []
    def add(name, fit, extra, n):
        s = (sum(fit) / max(1, len(fit))) * (1 - min(0.5, 0.1 * extra)) if n else 1.0; parts.append(s); why.append(f"{name} {s:.2f} ({len(fit)} accepted, {extra} extra)")
    if "captions" in owns:
        f, x = match(ref["texts"], got["texts"], lambda r, g: (0.5 + 0.5 * len(set(words(r["text"])) & set(words(g["text"]))) / max(1, len(set(words(r["text"]))))) * near(r["a"], g["a"], 1.2) * (1 if abs(tnum((r["place"] or {}).get("y"), 0) - tnum((g["place"] or {}).get("y"), 0)) < 200 else 0.7), 1.2)
        add("captions", f, x, len(ref["texts"]))
    if "sound" in owns:
        fam = lambda r: re.sub(r"\d+$", "", r or "").split("_")[0]
        f, x = match(ref["sounds"], got["sounds"], lambda r, g: (1 if fam(r["resource"]) == fam(g["resource"]) else 0.3) * near(r["a"], g["a"], 0.4), 0.4)
        add("sounds", f, x, len(ref["sounds"]))
    if "cut" in owns:
        def fit(r, g):
            rs, gs = r["src"], g["src"]
            if isinstance(rs, dict) or isinstance(gs, dict): same = 1 if isinstance(rs, dict) and isinstance(gs, dict) and abs(tnum(rs.get("hold")) - tnum(gs.get("hold"))) < 1.0 else 0.2
            else: same = max(0, min(rs[1], gs[1]) - max(rs[0], gs[0])) / max(0.1, rs[1] - rs[0])
            return same * near(r["a"], g["a"], 2.0)
        f, x = match(ref["shots"], got["shots"], fit, 2.0); add("shots", f, x, len(ref["shots"]))
    if "aim" in owns or "fx" in owns:
        f_aim, f_fx = [], []
        for r in ref["shots"]:
            g = next((g for g in got["shots"] if abs(g["a"] - r["a"]) < 0.3), None)
            if not g: f_aim.append(0); f_fx.append(0); continue
            z = [1 - min(1, abs(at_t(r["view"], u)[2] - at_t(g["view"], u)[2]) / max(0.3, at_t(r["view"], u)[2] - 0.7)) * (1 - min(1, (abs(at_t(r["view"], u)[0] - at_t(g["view"], u)[0]) + abs(at_t(r["view"], u)[1] - at_t(g["view"], u)[1])) / 700)) for u in (0, 0.5, 1)]
            c = [max((iou(rc["crop"], gc["crop"]) for gc in g["cutouts"]), default=0) for rc in r["cutouts"]]
            f_aim.append(0.5 * sum(z) / 3 + (0.5 * sum(c) / len(c) if c else 0.5 * (1 if not g["cutouts"] else 0.5)))
            rt, gt = {e["type"] for e in r["effects"]}, {e["type"] for e in g["effects"]}
            f_fx.append(0.6 * (len(rt & gt) / len(rt | gt) if rt | gt else 1) + 0.4 * (1 if (r["enter"] or {}).get("how") == (g["enter"] or {}).get("how") else 0))
        if "aim" in owns: add("aim", f_aim, 0, 1)
        if "fx" in owns: add("fx", f_fx, 0, 1)
    if base is not None:                                                     # nothing else changed
        keep = []
        if "captions" not in owns: keep.append(len(base["texts"]) == len(got["texts"]))
        if "sound" not in owns: keep.append(len(base["sounds"]) == len(got["sounds"]))
        if "cut" not in owns: keep.append([round(s["a"], 1) for s in base["shots"]] == [round(s["a"], 1) for s in got["shots"]])
        s = sum(keep) / max(1, len(keep)); parts.append(s); why.append(f"nothing else changed {s:.2f}")
    return round(5 * sum(parts) / max(1, len(parts)), 2), "; ".join(why)

# ---------- the three verdicts ----------
def verdict(rows, base="opus"):
    """rows: [{who, level, price, score}] for one job. The yardstick is the flagship doing the same job again (it never scores 10:
    another good answer differs from the accepted one). -> the cheapest that holds, and one of three verdicts"""
    ref = [r for r in rows if r["who"] == base] or rows; top = max(r["score"] for r in ref); top_price = min(r["price"] for r in ref if r["score"] == top) or 0.001
    ok = sorted((r for r in rows if r["score"] >= top - NOISE), key=lambda r: (r["price"], -r["score"]))
    pick = ok[0]; much = sorted((r for r in rows if r["price"] <= top_price / 5 and r["score"] < top - NOISE), key=lambda r: -r["score"])
    if pick["price"] <= top_price / 2.5: v = f"comes down a lot at the same quality ({pick['who']} {pick['level']}, {top_price / max(pick['price'], 1e-4):.0f}x cheaper)"
    elif pick is not ok[-1] or pick["price"] < top_price: v = f"comes down a little at the same quality ({pick['who']} {pick['level']}, {top_price / max(pick['price'], 1e-4):.1f}x cheaper)"
    else: v = "stays with the strong model"
    if much and much[0]["score"] >= top - 2.5: v += f"; much cheaper loses quality: {much[0]['who']} {much[0]['level']} is {top_price / max(much[0]['price'], 1e-4):.0f}x cheaper and {top - much[0]['score']:.1f} of 10 points lower"
    return {"pick": pick, "verdict": v, "yardstick": {"who": base, "score": top, "price": top_price}}

# ---------- versions of the workflow, and what was learnt ----------
def save_workflow(fmt, wf, why):
    """writes workflow.json and keeps a numbered copy: undo goes back to the one before"""
    V = sorted(glob.glob(home(fmt, "versions", "v*.json")), key=lambda f: int(re.findall(r"\d+", os.path.basename(f))[0])); n = len(V) + 1
    wf = {**wf, "version": n, "why": why, "saved": time.strftime("%Y-%m-%d %H:%M")}; write(fmt, f"versions/v{n}.json", wf); write(fmt, "workflow.json", wf)
    F = read(fmt, "format.json"); F["workflow"] = n; write(fmt, "format.json", F); return n
def undo(fmt):
    V = sorted(glob.glob(home(fmt, "versions", "v*.json")), key=lambda f: int(re.findall(r"\d+", os.path.basename(f))[0]))
    if len(V) < 2: raise ValueError("there is no earlier version")
    wf = json.load(open(V[-2], encoding="utf-8")); return save_workflow(fmt, {k: v for k, v in wf.items() if k not in ("version", "why", "saved")}, f"back to v{wf['version']}")
def learn(fmt, note, scope, jobs, sure, source):
    """scope: "this video" or "from now on". Only "from now on" changes the workflow (the jobs it touches)"""
    L = read(fmt, "learned.json", {"rules": []}); r = {"id": f"r{len(L['rules']) + 1}", "rule": note, "scope": scope, "jobs": jobs, "sure": sure, "source": source, "added": time.strftime("%Y-%m-%d %H:%M"), "active": True}
    L["rules"].append(r); write(fmt, "learned.json", L); return r
def rules_for(fmt, job):
    return [r["rule"] for r in read(fmt, "learned.json", {"rules": []})["rules"] if r["active"] and r["scope"] == "from now on" and job in r["jobs"]]

# ---------- from the edit list to calls (the fixed part: code, no model) ----------
def shot_calls(edl, clip="clip"):
    """the shots, their effects and ways in, from the edit list. Times are summed up from the lengths"""
    calls, t = [], 0.0
    for k, s in enumerate(edl["shots"]):
        sid = f"s{k + 1:02d}"; src = s["src"]; d = float(s["dur"])
        it = {"do": "add", "to": "picture", "kind": "clip", "id": sid, "start": round(t, 2), "resource": clip,
              "source": {"hold": float(src["hold"])} if isinstance(src, dict) else {"from": float(src[0]), "to": float(src[1])}, "own_sound": {"volume": 1}}
        fx, role = [], s.get("role", "story")
        main = k == edl.get("reveal") or (edl.get("reveal") is None and role == "reveal")          # only THE reveal; a shot after it (the Victory screen) stays bright
        if s.get("dim") or (main and not s.get("vignette")): fx.append({"type": "dim", "strength": 0.55 if not main else 0.85})
        if main or s.get("hit") == "boom": fx += [{"type": "flash", "strength": 0.9, "start": round(t, 2), "length": 0.25}, {"type": "shake", "strength": 28, "start": round(t, 2), "length": 0.6}]
        elif role == "results": fx.append({"type": "shake", "strength": 18, "start": round(t + 0.7, 2), "length": 0.3})
        elif s.get("hit") == "hit": fx.append({"type": "shake", "strength": 18, "start": round(t + 0.1, 2), "length": 0.3})
        if s.get("vignette") or role == "text" or (role == "eject" and k and edl["shots"][k - 1].get("role") == "eject"): fx.append({"type": "vignette", "strength": 0.6})
        if fx: it["effects"] = fx
        en = (s.get("enter") or {"results": "zoom", "eject": "dissolve" if not (k and edl["shots"][k - 1].get("role") == "eject") else ""}.get(role, "")).split()
        if en and k: it["enter"] = {"how": en[0], "length": {"whip": 0.2, "zoom": 0.4, "dissolve": 0.4}.get(en[0], 0.3), **({"from": en[1]} if len(en) > 1 else {})}
        calls.append(it); t += d
    calls.append({"do": "end", "at": round(t, 2)}); return calls, round(t, 2)
MEME_TEXT = {"font": "Impact", "size": 125, "color": [255, 255, 255], "outline": True, "label_box": {"color": [0, 0, 0], "opacity": 0.85, "corners": 14}, "y": 250}      # the look of meme 1 after the owner's note; every caption job sends the style call first (the same values: no order needed between parts)
def caption_calls(edl, style=None):
    """the captions: one per shot that has one, all in one style and one place (the owner's note on meme 1). "TOP / LOWER" = a top line and a
    lower boxed line 1.4 s later (the reveal's set-up for the callback). A long top line gets smaller, the reveal's bigger (the take-apart's rule)"""
    st = {**MEME_TEXT, **(style or {})}; calls, t = [{"do": "style", "name": "meme", **{x: v for x, v in st.items() if x not in ("y", "style")}},
                                                    {"do": "style", "name": "meme_box", "font": st["font"], "color": st["color"], "size": 80, "label_box": st["label_box"]}], 0.0
    for k, s in enumerate(edl["shots"]):
        d = float(s["dur"]); top, _, low = str(s.get("caption") or "").partition(" / "); top, low = top.strip(), low.strip()
        if top:
            size = 150 if (k == edl.get("reveal") or s.get("role") == "reveal") and len(top) <= 14 else st["size"] if len(top) <= 12 else max(90, int(st["size"] * 12 / len(top) * 1.1))
            calls.append({"do": "add", "to": "over_frame", "kind": "text", "id": f"t{k + 1:02d}", "style": "meme", "text": top, "place": {"x": 540, "y": st["y"]}, "start": round(t + 0.05, 2), "end": round(t + d, 2), "enter": {"how": "pop", "length": 0.12}, **({"size": size} if size != st["size"] else {})})
        if low and d > 1.6:
            calls.append({"do": "add", "to": "over_frame", "kind": "text", "id": f"t{k + 1:02d}b", "style": "meme_box", "text": low, "place": {"x": 540, "y": 1280}, "start": round(t + 1.4, 2), "end": round(t + d, 2), "enter": {"how": "pop", "length": 0.15}})
        t += d
    return calls
def sound_calls(edl, have):
    """the take-apart's sound rule: a whoosh on every cut (a long one into the results and the ejection), deep hits on the first caption, a punchline
    and the results, the vote sound on the vote, at the reveal the vine boom, a hit with the callback and the win jingle"""
    fam = lambda w: next((h for h in sorted(have) if w in h), None); calls, t = [], 0.0
    def add(n, res, at):
        if res: calls.append({"do": "add", "to": "sounds", "kind": "sound", "id": n, "resource": res, "start": round(max(0, at), 2)})
    for k, s in enumerate(edl["shots"]):
        d = float(s["dur"]); role = s.get("role", "story"); prev = edl["shots"][k - 1].get("role") if k else None
        if k: add(f"w{k + 1:02d}", fam("whoosh_long") if role in ("results", "eject") and prev != "eject" else fam("whoosh_short"), t - (0.5 if role in ("results", "eject") and prev != "eject" else 0.22))
        if k == 0 and s.get("caption"): add("h_first", fam("hit"), t + 0.1)
        if role == "reveal" or k == edl.get("reveal"): add(f"b{k + 1:02d}", fam("vine"), t); add(f"h{k + 1:02d}", fam("hit"), t + 1.4); add(f"win{k + 1:02d}", fam("win"), t + 1.6)
        elif role == "results": add(f"h{k + 1:02d}", fam("hit"), t + 0.7)
        elif s.get("hit") == "hit": add(f"h{k + 1:02d}", fam("hit"), t + 0.1)
        if role == "vote": add(f"v{k + 1:02d}", fam("vote"), t + 0.3)
        if s.get("sound") and s["sound"] in have: add(f"g{k + 1:02d}", s["sound"], t)
        t += d
    return calls
def roles(cl, out):
    """the part each shot plays in an accepted video (read by code): story, vote, results, eject, text, reveal"""
    rv = next((k for k, x in enumerate(out) if x["hit"] == "boom"), len(out) - 1); res = next((k for k, s in enumerate(cl["shots"]) if (s["enter"] or {}).get("how") == "zoom"), None)
    res = res if res is not None else next((k for k, x in enumerate(out) if re.search(r"\d+\s*VOTES", x["caption"].upper())), None)
    for k, (s, x) in enumerate(zip(cl["shots"], out)):
        x["role"] = "reveal" if k == rv else "results" if k == res else "eject" if res is not None and res < k < rv - 1 else "text" if res is not None and k == rv - 1 else "vote" if any("vote" in (y["resource"] or "") and s["a"] - 0.2 <= y["a"] < s["b"] for y in cl["sounds"]) else "story"
    return out
def edl_of(cl):
    """the edit list an accepted video stands for (by code): the yardstick of the job that writes edit lists"""
    out = []; caps = cl["texts"]; snd = cl["sounds"]
    for s in cl["shots"]:
        c = [t for t in caps if s["a"] - 0.15 <= t["a"] < s["b"] - 0.1]; T = {e["type"] for e in s["effects"]}
        hit = "boom" if any(x["resource"] == "vine_boom" and s["a"] - 0.15 <= x["a"] < s["b"] for x in snd) else "hit" if "shake" in T else None
        out.append({"src": s["src"], "dur": round(s["b"] - s["a"], 2), "caption": " / ".join(t["text"] for t in c), "enter": " ".join(x for x in [(s["enter"] or {}).get("how"), (s["enter"] or {}).get("from")] if x), "dim": "dim" in T, "hit": hit, "zoom": max((k[3] for k in s["view"]), default=1) > 1.2, "cutouts": len(s["cutouts"])})
    rv = next((k for k, x in enumerate(out) if x["hit"] == "boom"), None); return {"shots": roles(cl, out), "reveal": rv}
def edl_clean(d):
    """an edit list as an agent wrote it -> the same with only well-formed shots (a held frame, or [from, to]); raises ValueError when none is left"""
    S = []
    for x in (d.get("shots") or []) if isinstance(d, dict) else []:
        if not isinstance(x, dict): continue
        src = x.get("src"); dur = tnum(x.get("dur"), 0)
        if isinstance(src, dict) and "hold" in src: src = {"hold": tnum(src["hold"])}
        elif isinstance(src, (list, tuple)) and len(src) == 2: src = [tnum(src[0]), tnum(src[1])]
        else: continue
        if dur > 0: S.append({**x, "src": src, "dur": dur})
    if not S: raise ValueError("no shot in a form code can read")
    rv = d.get("reveal"); rv = rv if isinstance(rv, int) and 0 <= rv < len(S) else None
    return {"shots": S, "reveal": rv}
def edl_score(ref, got, total_range=(20, 30)):
    """0..5 for an edit list against the accepted one, by code: the same moments of the source, the reveal on the same moment, the pace, caption length"""
    got = edl_clean(got)
    def secs(e): return [(s["src"]["hold"], s["src"]["hold"] + 0.5) if isinstance(s["src"], dict) else tuple(s["src"]) for s in e["shots"]]
    R, G = secs(ref), secs(got); cover = sum(max((max(0, min(b, d) - max(a, c)) for c, d in G), default=0) / max(0.3, b - a) for a, b in R) / max(1, len(R))
    rv = lambda e: secs(e)[e["reveal"]] if e.get("reveal") is not None and e["reveal"] < len(e["shots"]) else None
    rr, gr = rv(ref), rv(got); reveal = 1.0 if rr and gr and abs(rr[0] - gr[0]) < 1.5 else 0.0
    tot = sum(float(s["dur"]) for s in got["shots"]); pace = sum(1 for s in got["shots"] if 0.6 <= float(s["dur"]) <= 2.6 or (got.get("reveal") is not None and s is got["shots"][got["reveal"]])) / max(1, len(got["shots"]))
    length = 1.0 if total_range[0] <= tot <= total_range[1] else 0.5 if total_range[0] - 4 <= tot <= total_range[1] + 4 else 0
    caps = [s.get("caption") or "" for s in got["shots"]]; short = sum(1 for c in caps if len(c.split()) <= 4) / max(1, len(caps)); n = min(len(G), len(R)) / max(len(G), len(R), 1)
    s = 1.5 * cover + 1.0 * reveal + 0.75 * pace + 0.5 * length + 0.5 * short + 0.75 * n
    return round(s, 2), f"source moments {cover:.2f}, reveal {reveal:.0f}, pace {pace:.2f}, length {tot:.1f} s, captions short {short:.2f}, shots {len(G)} vs {len(R)}"

# ---------- a clip as one picture: what the edit list writer sees (the take-apart: "exact source seconds come from looking") ----------
def sheet(clip, every=1.0, w=300, cols=6):
    """one frame a second of the clip, side by side, each with its second -> JPEG bytes. Small ffmpeg job (a few seconds)"""
    import subprocess, tempfile, io
    from PIL import Image, ImageDraw
    with tempfile.TemporaryDirectory(dir=os.path.join(APP, "cache")) as d:
        subprocess.run(["ffmpeg", "-v", "error", "-i", clip, "-vf", f"fps={1 / every},scale={w}:-2", os.path.join(d, "f%03d.jpg")], check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        F = sorted(glob.glob(os.path.join(d, "f*.jpg"))); ims = [Image.open(f).convert("RGB") for f in F]; h = ims[0].height + 20
        out = Image.new("RGB", (cols * w, -(-len(ims) // cols) * h), (16, 16, 16)); dr = ImageDraw.Draw(out)
        for k, im in enumerate(ims): x, y = k % cols * w, k // cols * h; out.paste(im, (x, y + 20)); dr.text((x + 4, y + 3), f"{k * every:.0f} s", fill=(255, 220, 60))
        b = io.BytesIO(); out.save(b, "JPEG", quality=80); return b.getvalue()

# ---------- the workflow as a crew plan ----------
def crew_plan(fmt, edl, media, title, wf=None):
    """the plan the crew runner takes (crew-director form): parts of a few shots each; the fixed jobs come as exact calls in the briefs,
    the variable ones (aiming) as the workflow's instruction text and the edit list's words"""
    wf = wf or read(fmt, "workflow.json"); J = {j["id"]: j for j in wf["jobs"]}
    clip = next((re.sub(r"[^a-z0-9_]+", "_", os.path.splitext(os.path.basename(f))[0].lower()).strip("_") for f in media if f.lower().endswith((".mp4", ".mov", ".mkv"))), "clip")
    calls, total = shot_calls(edl, clip); caps = caption_calls(edl, wf.get("caption_style")); have = {os.path.splitext(os.path.basename(f))[0].lower() for f in media}
    snd = sound_calls(edl, have); shots = [c for c in calls if c["do"] == "add"]; parts, k, n, exact = [], 0, 1, {}
    while k < len(shots):                                                    # 3 to 4 shots a part, so each aimer has a few seconds
        grp = shots[k:k + 4] if len(shots) - k != 5 else shots[k:k + 3]; a = grp[0]["start"]; b = shots[k + len(grp)]["start"] if k + len(grp) < len(shots) else total
        S = edl["shots"][k:k + len(grp)]; pid = f"p{n}"
        mine = [dict(c, start=round(c["start"] - 0, 2)) for c in grp]
        plain = lambda x: re.sub(r"[\"'“”‘’]", "", str(x))                     # a brief is read by the runner's promise check: quoted words would become texts it looks for
        exact[f"{pid}.footage"] = [{"do": "remove", "items": f"todo_{pid}"}] + mine
        foot = (f"First send the exact calls listed under {pid}.footage in the editing notes, as they are, in ONE edit. THEN AIM: " + " | ".join(f"{c['id']}: {plain(s.get('show') or 'the whole picture')}{' (punch in)' if s.get('zoom') else ''}{' (cut-out of it, big)' if s.get('cutouts') else ''}" for c, s in zip(grp, S)) +
                "\nHow to aim: the AIM INSTRUCTIONS in the editing notes." + "".join(f"\nRULE: {plain(r)}" for r in rules_for(fmt, "aim")))
        exact[f"{pid}.text_over"] = [c for c in caps if c["do"] == "style" or a - 1e-3 <= c["start"] < b]
        text = f"Send the exact calls listed under {pid}.text_over in the editing notes, as they are, in one edit; change nothing." + "".join(f"\nRULE: {plain(r)}" for r in rules_for(fmt, "captions"))
        parts.append({"id": pid, "a": round(a, 2), "b": round(b, 2), "branch": "footage", "beats": [[round(c["start"], 2), plain(s.get("caption") or s.get("show") or c["id"])] for c, s in zip(grp, S)], "brief": {"footage": foot, "text_over": text}})
        k += len(grp); n += 1
    # the first part's placeholder starts at 0; the shots of later parts replace theirs
    plan = {"title": title, "by": "opus", "media": media, "parts": parts, "between": {f"{x['id']}>{y['id']}": False for x, y in zip(parts, parts[1:])},
            "sound": "Send the exact calls listed under sound in the editing notes, as they are, in one edit.", "check": wf.get("check", False), "review": wf.get("review", False),
            "who": {kind: J[j]["who"] for kind, j in (("footage", "aim"), ("text_over", "captions"), ("sound", "sound")) if j in J and J[j]["who"] in ("haiku", "sonnet", "opus", "fable")},
            "level": {"footage": "L1", "text_over": "L1", "sound": "L1"}, "layers": [],                 # the app's own cards at L1; the format's level is in its own text (as in the replay)
            "notes": (wf.get("notes", "") + "\n" if wf.get("notes") else "") + ("AIM INSTRUCTIONS (for the footage jobs)\n" + J["aim"]["text"] + "\n\n" if J.get("aim", {}).get("text") else "") + "EXACT CALLS MADE BY CODE, BY JOB (send only your own):\n" + "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in {**exact, "sound": snd}.items())}
    for kind, j in (("text_over", "captions"), ("sound", "sound")):          # a job that is code: the cheapest model only sends the calls
        if J.get(j, {}).get("who") == "code": plan["who"][kind] = "haiku"; plan["level"][kind] = "L1"
    return plan
