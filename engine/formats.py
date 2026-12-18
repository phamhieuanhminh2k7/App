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
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); FORMATS = os.environ.get("FORMATS_HOME") or os.path.join(APP, "formats")
import safe
NOISE = 0.6                                                                  # a difference in score smaller than this is not trusted (one run per cell)

# ---------- files ----------
def home(fmt, *p): return os.path.join(FORMATS, fmt, *p)
def read(fmt, name, empty=None):
    f = home(fmt, name)
    if not os.path.exists(f): return empty
    with open(f, encoding="utf-8") as h: return json.load(h) if f.endswith(".json") else h.read()
def write(fmt, name, data):
    """whole or not at all (engine/safe.py): written beside under a unique name, then put in place; a full disk says so and leaves no half file"""
    f = home(fmt, name)
    return safe.write_json(f, data) if f.endswith(".json") else safe.write_text(f, data)
def _qlock(fmt): return safe.Lock(home(fmt, ".queue.lock"), f"queue of {fmt}")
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
    out, cur, seen = [], None, {}
    for o in lines:
        if o["what"] == "owner": cur = {"at": o["at"], "text": o.get("text", ""), "worth": 0.0, "seconds": 0}; out.append(cur)
        elif o["what"] == "done":
            m = o.get("models") if isinstance(o.get("models"), dict) else {}
            now, before = worth(m), seen.get(o.get("session"), 0.0); seen[o.get("session")] = now      # the program counts from its own start: each answer is the growth since the last one
            if cur is not None: cur["worth"] = round(cur["worth"] + (now - before if now >= before else now), 3); cur["seconds"] += int(o.get("seconds") or 0)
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
              "source": {"hold": float(src["hold"])} if isinstance(src, dict) else {"from": float(src[0]), "to": float(src[1])}, **({} if isinstance(src, dict) else {"own_sound": {"volume": 1}})}      # a still frame has no sound of its own
        fx, role = [], s.get("role", "story")
        main = k == edl.get("reveal") or (edl.get("reveal") is None and role == "reveal")          # only THE reveal; a shot after it (the Victory screen) stays bright
        if s.get("dim") or (main and not s.get("vignette")): fx.append({"type": "dim", "strength": 0.55 if not main else 0.85})
        if main or s.get("hit") == "boom": fx += [{"type": "flash", "strength": 0.9, "start": round(t, 2), "length": 0.25}, {"type": "shake", "strength": 28, "start": round(t, 2), "length": 0.6}]
        elif role == "results": fx.append({"type": "shake", "strength": 18, "start": round(t + 0.7, 2), "length": 0.3})
        elif s.get("hit") == "hit": fx.append({"type": "shake", "strength": 18, "start": round(t + 0.1, 2), "length": 0.3})
        if s.get("vignette") or role == "text" or (role == "eject" and k and edl["shots"][k - 1].get("role") == "eject"): fx.append({"type": "vignette", "strength": 0.6})
        if fx: it["effects"] = fx
        if s.get("view_rule"): it["view"] = s["view_rule"]
        if s.get("cut"):                                                       # found cut-outs lie ABOVE the shot (over_picture): the shot's dim must not darken them
            it["cuts"] = [{"do": "add", "to": "over_picture", "kind": "cutout", "id": f"{sid}_c{n + 1}", "resource": clip, "source": {"hold": c["hold"]}, "crop": c["crop"], "width": c["width"], "place": {"x": 540, "y": c["y"]},
                           "start": round(t + 0.02 + c.get("after", 0), 2), "end": round(t + d, 2), "enter": {"how": "pop", "length": 0.15}} for n, c in enumerate(s["cut"])]
        en = (s.get("enter") or {"results": "zoom", "eject": "dissolve" if not (k and edl["shots"][k - 1].get("role") == "eject") else ""}.get(role, "")).split()
        if en and k: it["enter"] = {"how": en[0], "length": {"whip": 0.2, "zoom": 0.4, "dissolve": 0.4}.get(en[0], 0.3), **({"from": en[1]} if len(en) > 1 else {})}
        calls.append(it); t += d
    calls.append({"do": "end", "at": round(t, 2)}); return calls, round(t, 2)
QUOTED = re.compile(r"(?<![A-Za-z])['‘\"“](.+?)['’\"”](?![A-Za-z])")
def find_cuts(edl, clip_file):
    """code finds each cut-out the edit list names (the words quoted in "show") on screen (engine/find.py) and lays it: shot["cut"] =
    [{hold, crop, width, y, after}]. The layout is the flagship's (meme 1-2): a chat line whole strip, "only 'words'" those words, the
    reveal text big at y 960, a second line in the reveal as the callback below at +1.4 s. Shots whose words are not found keep their aimer."""
    import find as F
    edl = json.loads(json.dumps(edl)); total = 0.0; told = []
    for k, s in enumerate(edl["shots"]):
        n = int(s.get("cutouts") or 0); Q = QUOTED.findall(str(s.get("show") or ""))[:max(n, 0)]
        if not n or not Q: continue
        src = s["src"]; still = isinstance(src, dict); a, b = (src["hold"], src["hold"]) if still else (float(src[0]), float(src[1]))
        reveal = s.get("role") == "reveal" or k == edl.get("reveal"); only = "only" in str(s.get("show")).lower(); cuts = []
        for j, q in enumerate(Q):
            if reveal and j > 0:                                               # the callback: the line from earlier in the clip
                r = F.find(clip_file, q, 0, max(1.0, a)); c = r["found"] and F.cut(clip_file, q, r["at"], "words" if len(q.split()) <= 4 else "card")
                if c: cuts.append({**c, "width": 860, "y": 1420, "after": 1.4})
                continue
            t = a if still else min(b, a + 0.6); c = F.cut(clip_file, q, t, "words" if only else "card", around=(-1.0 if still else a - t - 0.5, 1.0 if still else b - t + 1.0))
            if not c and a > 1:                                                # not on screen there (the chat moved on): where it was readable before
                r = F.find(clip_file, q, 0, a); c = r["found"] and F.cut(clip_file, q, r["at"], "words" if only else "card")
            if c: cuts.append({**c, "width": 1040 if reveal else 1000, "y": 960 if reveal else 980 + 170 * len(cuts)})
        if cuts: s["cut"] = cuts; told.append(f"shot {k + 1}: " + "; ".join(f"'{c['text'][:40]}' at {c['hold']} s" for c in cuts))
    return edl, told
def rule_views(edl, clip_file):
    """the camera of every shot by code, as the meme 3-4 flagship videos hold it (no aimer): the meeting zoomed out under a cut-out,
    a line without a cut-out centred and pushed in (found by engine/find.py), results, ejection, text and Victory by their role"""
    import find as F
    edl = json.loads(json.dumps(edl)); after = False
    for k, s in enumerate(edl["shots"]):
        role = s.get("role", "story"); src = s["src"]; a = src["hold"] if isinstance(src, dict) else float(src[0]); Q = QUOTED.findall(str(s.get("show") or ""))
        if role == "reveal" or k == edl.get("reveal"): after = True; continue
        if role == "eject": continue
        v = {"vote": [[0, 840, 690, 0.55], [1, 840, 690, 0.65]], "results": [[0, 957, 540, 0.4], [0.35, 957, 540, 0.55], [1, 957, 540, 0.6]], "text": [[0, 957, 568, 0.85]]}.get(role)
        if not v and after: v = [[0, 957, 540, 0.72], [1, 957, 540, 0.8]]
        if not v and s.get("cut"): v = [[0, 860, 480, 0.4], [1, 860, 480, 0.46]]
        if not v and Q and s.get("zoom"):
            r = F.find(clip_file, Q[0], max(0, a - 0.5), a + 2.0)
            if r["found"]: b = r["box"]; cx, cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2; v = [[0, cx, cy, 1.25], [1, cx, cy, 1.33]]
        s["view_rule"] = v or [[0, 960, 540, 0.4], [1, 960, 540, 0.46]]
    return edl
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

# ---------- a second kind of format: text-and-shape explainers (scenes of words and pictures, no footage) ----------
# The edit list of such a video is a BEAT LIST: {"parts": [{"id", "role": hook|name|steps|end, "a", "b", "bg", "beats": [{"at", "text", "kind", "emph"}],
# "pics": [{"resource", "move", "beat"}]}]}. Code reads it out of an accepted video (fact_edl_of) and code builds the scenes from it (fact_calls).
FACT_ROLES = ["hook", "name", "steps", "end"]
FACT_MOVES = {"drop": "falls in from above the frame", "drop_turn": "falls in upside down and turns upright on the next beat", "drop_wobble": "falls in and wobbles",
              "drop_glow": "falls in, then glows (breathes bigger and back twice)", "pulse": "pops in behind the emphasised words and pulses twice",
              "pop": "pops in", "turn_steps": "upside down, turns a bit more with each step (90, then 0 degrees)", "grow_steps": "grows a third with each step",
              "stretch": "stretches out from nothing to full size", "glow": "pops in and glows"}
FACT_HEIGHT = {"cat": 400, "circle": 360, "clock": 300, "ring": 800, "bar": 60}
def fact_time(x, marks, d=0.0):
    """a time of the app (a number, "marker(m)", "marker(m) + 0.6") -> seconds"""
    if isinstance(x, (int, float)): return float(x)
    m = re.fullmatch(r"\s*marker\((\w+)\)\s*(?:([+-])\s*([\d.]+))?\s*", str(x or ""))
    if not m: return tnum(x, d)
    t = tnum((marks.get(m[1]) or {}).get("at"), d); return t + (float(m[3]) * (1 if m[2] == "+" else -1) if m[2] else 0)
def fact_items(p):
    """every scene and every part on it, times in seconds: [{scene, a, b, ...part}]"""
    marks = p.get("markers", {}); pic = sorted(next((t["items"] for t in p["tracks"] if t["id"] == "picture"), []), key=lambda i: fact_time(i.get("start"), marks)); out = []
    for k, s in enumerate(pic):
        a = fact_time(s.get("start"), marks); b = fact_time(pic[k + 1].get("start"), marks) if k + 1 < len(pic) else tnum(p.get("end"))
        for x in s.get("parts", []):
            ch = [{**c, "at": round(fact_time(c.get("at"), marks, a), 2)} for c in x.get("changes", [])]
            out.append({**x, "scene": s["id"], "scene_n": k, "a": round(a, 2), "b": round(b, 2), "bg": s.get("background"), "t": round(fact_time(x.get("start"), marks, a), 2), "changes": ch})
    return out
def fact_move(x, beats):
    ch = x.get("changes", []); S = lambda key: [c["set"][key] for c in ch if key in (c.get("set") or {})]; ys, rots, scs = S("y"), S("rotation"), S("scale")
    if any(y < 0 for y in ys):
        if tnum(x.get("rotation")) >= 90 and 0 in rots: return "drop_turn"
        if len(rots) >= 2: return "drop_wobble"
        return "drop_glow" if scs else "drop"
    if len(rots) >= 2 or (tnum(x.get("rotation")) and rots): return "turn_steps"
    if scs and scs[0] < 0.5: return "grow_steps" if len(scs) >= 3 else "stretch"
    if scs and x.get("enter"): return "pulse" if sum(1 for s in scs if s > 1.05) >= 2 else "glow"
    return "pop" if x.get("enter") else "still"
def fact_edl_of(p):
    """the beat list an accepted explainer stands for (by code)"""
    I = fact_items(p); parts = []
    for n in sorted({i["scene_n"] for i in I}):
        P = [i for i in I if i["scene_n"] == n]; T = sorted((i for i in P if i["kind"] == "text"), key=lambda i: (i["t"], i["place"]["y"])); beats, used = [], set()
        for i in T:
            if i["id"] in used: continue
            mate = next((j for j in T if j["id"] != i["id"] and abs(j["t"] - i["t"]) < 0.05 and j["id"] not in used), None) if re.fullmatch(r"\d+", i["text"].strip()) else None
            if mate: used |= {i["id"], mate["id"]}; beats.append({"at": i["t"], "text": f"{i['text'].strip()}. " + re.sub(r"\s*\n\s*", " ", mate["text"]), "kind": "step"}); continue
            used.add(i["id"]); big = any("scale" in (c.get("set") or {}) for c in i["changes"])
            beats.append({"at": i["t"], "text": re.sub(r"\s*\n\s*", " ", i["text"]).replace("- ", "-"), "kind": i["style"], "emph": big or (i["style"] == "headline" and n in (1, 3)), "reveal": (i.get("reveal") or {}).get("how") or (i.get("enter") or {}).get("how")})
        beats.sort(key=lambda b: b["at"]); role = FACT_ROLES[n] if n < 4 else "extra"
        pics = []
        for i in (i for i in P if i["kind"] == "image"):
            t0 = min([i["t"]] + [c["at"] for c in i["changes"]]); k = max([k for k, b in enumerate(beats) if b["at"] <= t0 + 0.05] or [0])
            pics.append({"resource": i["resource"], "move": fact_move(i, beats), "beat": k})
        parts.append({"id": f"p{n + 1}", "role": role, "a": P[0]["a"], "b": P[0]["b"], "bg": P[0]["bg"], "beats": beats, "pics": pics})
    return {"parts": parts, "total": tnum(p.get("end"))}
def fact_words(md):
    """the words job by code: the beats of the input's table, kind and emphasis by position (the same in both examples)"""
    parts = []
    for row in re.findall(r"^\|\s*p(\d)\s+(\w+)\s*\|\s*([\d.]+)\s*-\s*([\d.]+)\s*\|(.*)\|\s*$", md, re.M):
        n, role, a, b, cell = int(row[0]) - 1, row[1], float(row[2]), float(row[3]), row[4]
        B = [(float(m[0]), m[1].strip()) for m in re.findall(r"(\d+(?:\.\d+)?)\s+(.+?)(?=\s+/\s+\d+(?:\.\d+)?\s|\s*$)", cell.strip())]
        beats = []
        for k, (t, x) in enumerate(B):
            if role == "steps": beats.append({"at": t, "text": x, "kind": "step"}); continue
            kind = {"hook": ["headline"] * 3, "name": ["body", "headline", "body"], "end": ["body", "headline", "label"]}.get(role, ["body"] * 3)[min(k, 2)]
            beats.append({"at": t, "text": x, "kind": kind, "emph": (role == "hook" and k == len(B) - 1) or (role in ("name", "end") and k == 1)})
        parts.append({"id": f"p{n + 1}", "role": role, "a": a, "b": b, "beats": beats, "pics": []})
    return {"parts": parts, "total": max((p["b"] for p in parts), default=24.0)}
def _wrap(text, n):
    out, line = [], ""
    for w in text.split():
        if line and len(line) + 1 + len(w) > n: out.append(line); line = w
        else: line = (line + " " + w).strip()
    return "\n".join(out + [line])
def _split2(text):
    """a long emphasised name on two lines, at the space or hyphen nearest the middle"""
    if len(text) <= 12: return text
    cut = [k for k, c in enumerate(text) if c in " -"]
    if not cut: return text
    k = min(cut, key=lambda k: abs(k - len(text) / 2)); return (text[:k + 1].rstrip() + "\n" + text[k + 1:].lstrip()) if text[k] == "-" else text[:k] + "\n" + text[k + 1:]
def _fit(text, base, per=0.72, width=900): return int(min(base, width / (per * max(len(l) for l in text.split("\n")))))
FACT_BG = {"hook": {"color": [14, 16, 24]}, "name": {"glow": [40, 50, 90], "strength": 0.5}, "steps": {"color": [14, 16, 24]}, "end": {"glow": [60, 40, 30], "strength": 0.4}}
def _pop(t, s=1.15): return [{"at": round(t, 2), "over": 0.12, "ease": "pop", "set": {"scale": s}}, {"at": round(t + 0.12, 2), "over": 0.12, "set": {"scale": 1}}]
def fact_pic(pid, k, pic, part, y):
    """one picture part with its move (FACT_MOVES), from its beat"""
    B = [b["at"] for b in part["beats"]]; t = B[min(pic.get("beat", 0), len(B) - 1)] if B else part["a"]; nxt = lambda j: B[j] if j < len(B) else t + 1.2 * (j - B.index(t) if t in B else 1)
    r = pic["resource"]; h = FACT_HEIGHT.get(r, 300); mv = pic.get("move", "pop")
    if part["role"] == "name" and r != "ring": h = min(h, 220)
    if part["role"] == "steps": h = min(h, 300)
    x = {"id": f"{pid}_pic{k + 1}", "kind": "image", "resource": r, "height": h, "place": {"x": 540, "y": y}, "start": round(t, 2)}
    i = B.index(t) if t in B else 0
    if mv.startswith("drop"):
        x["changes"] = [{"at": round(t, 2), "set": {"y": -200}}, {"at": round(t, 2), "over": 0.4, "ease": "pop", "set": {"y": y}}]
        if mv == "drop_turn": x["rotation"] = 180; x["changes"].append({"at": round(nxt(i + 1), 2), "over": 0.6, "ease": "smooth", "set": {"rotation": 0}})
        if mv == "drop_wobble": x["changes"] += [{"at": round(t + 0.4 + 0.15 * j, 2), "over": 0.15, "ease": "smooth", "set": {"rotation": v}} for j, v in enumerate((8, -6, 0))]
        if mv == "drop_glow": x["changes"] += [c for j in (0.8, 1.8) for c in ({"at": round(t + j, 2), "over": 0.4, "ease": "smooth", "set": {"scale": 1.1}}, {"at": round(t + j + 0.4, 2), "over": 0.4, "ease": "smooth", "set": {"scale": 1}})]
    elif mv in ("pulse", "pop", "glow"):
        x["enter"] = {"how": "pop", "length": 0.25, "from": 0}
        if r == "ring": x["opacity"] = 0.6
        if mv == "pulse": x["changes"] = _pop(t + 0.4) + _pop(t + 1.2)
        if mv == "glow": x["changes"] = [c for j in (0.5, 1.5) for c in ({"at": round(t + j, 2), "over": 0.4, "ease": "smooth", "set": {"scale": 1.1}}, {"at": round(t + j + 0.4, 2), "over": 0.4, "ease": "smooth", "set": {"scale": 1}})]
    elif mv == "turn_steps": x["rotation"] = 180; x["changes"] = [{"at": round(nxt(i + 1), 2), "over": 0.4, "ease": "smooth", "set": {"rotation": 90}}, {"at": round(nxt(i + 2), 2), "over": 0.4, "ease": "smooth", "set": {"rotation": 0}}]
    elif mv == "grow_steps": x["changes"] = [{"at": round(t, 2), "set": {"scale": 0.33}}, {"at": round(nxt(i + 1), 2), "over": 0.3, "ease": "smooth", "set": {"scale": 0.66}}, {"at": round(nxt(i + 2), 2), "over": 0.3, "ease": "smooth", "set": {"scale": 1}}]
    elif mv == "stretch": x["changes"] = [{"at": round(t, 2), "set": {"scale": 0.05}}, {"at": round(t, 2), "over": 0.8, "ease": "smooth", "set": {"scale": 1}}]
    return x
def fact_calls(edl, layout=None):
    """the layout job by code: one scene call per part (the look, places, sizes and ways in of both examples) -> {part id: [calls]}"""
    out = {}
    for part in edl["parts"]:
        pid, role, B = part["id"], part["role"], part["beats"]; P, pics = [], part.get("pics") or []
        pic_y = {"hook": 1280, "name": 880, "steps": 1500, "end": 820}.get(role, 1300)
        if role == "steps":
            for k, b in enumerate(B[:3]):
                m = re.match(r"\s*(\d+)[.)]\s*(.*)", b["text"]); num, rest = (m[1], m[2]) if m else (str(k + 1), b["text"]); lab, _, more = rest.partition(":"); y = 600 + 300 * k
                txt = f"{lab.strip()}:\n{_wrap(more.strip(), 20)}" if more else _wrap(rest, 20)
                P += [{"id": f"{pid}_n{k + 1}", "kind": "text", "style": "headline", "text": num, "size": 220, "place": {"x": 200, "y": y}, "start": b["at"], "enter": {"how": "pop", "length": 0.2}},
                      {"id": f"{pid}_s{k + 1}", "kind": "text", "style": "body", "text": txt, "size": 56 if max(len(l) for l in txt.split("\n")) <= 21 else 50, "align": "left", "place": {"x": 360, "y": y}, "start": b["at"], "enter": {"how": "pop", "length": 0.2}}]
        else:
            Y = {"hook": [520, 680, 860], "name": [380, 880, 1420], "end": [500, 1120, 1450]}.get(role, [500, 900, 1300])
            for k, b in enumerate(B[:3]):
                y = Y[min(k, 2)]; tx = b["text"]; it = {"id": f"{pid}_t{k + 1}", "kind": "text", "style": b.get("kind") or "body", "place": {"x": 540, "y": y}, "start": b["at"]}
                if b.get("emph") and role != "hook":
                    tx = _split2(tx) if role == "name" else tx; sz = _fit(tx, 110 if role == "name" else 130)
                    if role == "end" and re.search(r"\d", tx): it.update(reveal={"how": "count", "length": 0.8}, changes=_pop(b["at"] + 0.8))
                    else: it.update(enter={"how": "pop", "length": 0.2}, changes=_pop(b["at"] + 0.2))
                    it.update(text=tx, size=sz, style="headline")
                elif b.get("emph"):                                              # the hook's last line: a short word big, a longer line at headline size
                    big = len(tx) <= 6; it.update(text=tx, size=180 if big else _fit(tx, 104), style="headline")
                    it.update(enter={"how": "pop", "length": 0.2}, changes=_pop(b["at"] + 0.2)) if big else it.update(reveal={"how": "words", "length": 0.6}, changes=_pop(b["at"] + 0.6))
                elif it["style"] == "headline": it.update(text=tx, size=_fit(tx, 104), reveal={"how": "words", "length": 0.6})
                else: it.update(text=_wrap(tx, 32 if it["style"] == "body" else 34), reveal={"how": "words", "length": 0.8 if k == 0 else 1.0})
                if it["style"] == "headline" and it.get("size") == 104: it.pop("size")
                P.append(it)
        under = [fact_pic(pid, k, pc, part, pic_y) for k, pc in enumerate(pics) if pc.get("resource") == "ring"]
        over = [fact_pic(pid, k, pc, part, pic_y if not (role == "name" and pc.get("resource") != "ring") else 1180) for k, pc in enumerate(pics) if pc.get("resource") != "ring"]
        bg = part.get("bg") or (layout or FACT_BG).get(role, {"color": [14, 16, 24]})
        out[pid] = [{"do": "add", "to": "picture", "kind": "scene", "id": pid, "start": round(part["a"], 2), "background": bg, "parts": under + P + over}]
    return out
FACT_STYLES = [{"do": "style", "name": "headline", "font": "Arial Bold", "size": 104, "color": [255, 255, 255], "shadow": True}, {"do": "style", "name": "body", "font": "Arial", "size": 64, "color": [235, 235, 240], "shadow": True},
               {"do": "style", "name": "label", "font": "Arial Bold", "size": 52, "color": [255, 255, 255], "label_box": {"color": [16, 18, 26], "opacity": 0.9, "corners": 18}}, {"do": "style", "name": "caption", "font": "Arial", "size": 44, "color": [220, 220, 228]}]
def fact_moments(edl): return [round(b["at"] + 1.0, 2) for p in edl["parts"] for b in p["beats"]][:12]
def fact_score(ref, got, owns):
    """0..5 by code: two beat lists (words, pictures) or two videos read by fact_items (layout)"""
    parts, why = [], []
    if "words" in owns:
        R = [b for p in ref["parts"] for b in p["beats"]]; G = [b for p in got["parts"] for b in p["beats"]]; f = []
        for r in R:
            g = min(G, key=lambda g: abs(g["at"] - r["at"]), default=None)
            if not g: f.append(0); continue
            w = len(set(words(r["text"])) & set(words(g["text"]))) / max(1, len(set(words(r["text"])))); f.append(0.6 * w + 0.2 * near(r["at"], g["at"], 1.0) + 0.2 * (bool(r.get("emph")) == bool(g.get("emph"))))
        s = sum(f) / max(1, len(f)) * (1 - min(0.5, 0.1 * abs(len(G) - len(R)))); parts.append(s); why.append(f"words {s:.2f} ({len(R)} beats, {len(G)} made)")
    if "pictures" in owns:
        f, extra = [], 0
        for rp in ref["parts"]:
            gp = next((g for g in got["parts"] if g["id"] == rp["id"]), {"pics": []}); G = list(gp.get("pics") or []); extra += max(0, len(G) - len(rp["pics"]))
            if not rp["pics"]: f.append(1.0 if not G else 0.5); continue
            for r in rp["pics"]:
                fam = lambda m: str(m).split("_")[0]
                best = max((0.5 * (g.get("resource") == r["resource"]) + 0.3 * (1 if g.get("move") == r["move"] else 0.5 if fam(g.get("move")) == fam(r["move"]) else 0) + 0.2 * (g.get("beat") == r["beat"]) for g in G), default=0); f.append(best)
        s = sum(f) / max(1, len(f)) * (1 - min(0.5, 0.1 * extra)); parts.append(s); why.append(f"pictures {s:.2f} ({extra} extra)")
    if "layout" in owns:                                                     # ref, got: fact_items of two videos
        f = []
        for r in (x for x in ref if x["kind"] in ("text", "image")):
            same = [g for g in got if g["kind"] == r["kind"] and abs(g["t"] - r["t"]) < 0.3 and g["scene_n"] == r["scene_n"]]
            if not same: f.append(0); continue
            g = min(same, key=lambda g: abs(g["place"]["y"] - r["place"]["y"]) + abs(g["place"]["x"] - r["place"]["x"]))
            sz = lambda x: tnum(x.get("size") or x.get("height"), 64)
            f.append(0.4 * near(r["place"]["y"], g["place"]["y"], 300) + 0.2 * near(r["place"]["x"], g["place"]["x"], 300) + 0.2 * near(sz(r), sz(g), max(20, sz(r) * 0.5)) + 0.2 * (((r.get("reveal") or r.get("enter") or {}).get("how")) == ((g.get("reveal") or g.get("enter") or {}).get("how"))))
        s = sum(f) / max(1, len(f)); parts.append(s); why.append(f"layout {s:.2f} ({len(f)} things)")
    return round(5 * sum(parts) / max(1, len(parts)), 2), "; ".join(why)
def fact_check(items, edl):
    """what code can name as missing or wrong in a built explainer: a beat's words not on screen, a word outside the safe area, a picture missing"""
    bad = []; T = [x for x in items if x["kind"] == "text"]; seen = " ".join(w for x in T for w in words(x["text"]))
    for p in edl["parts"]:
        for b in p["beats"]:
            miss = [w for w in words(b["text"]) if w not in seen.split()]
            if miss: bad.append(f"{p['id']} {b['at']}: words missing {miss[:4]}")
        for pc in p.get("pics") or []:
            if not any(x["kind"] == "image" and x["resource"] == pc["resource"] and x["scene"] == p["id"] for x in items): bad.append(f"{p['id']}: picture {pc['resource']} missing")
    for x in items:
        y = x["place"]["y"]; h = (len(str(x.get("text", "")).split("\n")) * tnum(x.get("size"), 80) if x["kind"] == "text" else tnum(x.get("height"), 300)) / 2
        if x["kind"] == "text" and not (200 <= y - h and y + h <= 1720): bad.append(f"{x['id']} outside the safe area (y {y})")
    return bad
def fact_plan(edl, media, title, who="haiku", notes=""):
    """the crew plan: one text part per scene; the scene comes as exact calls in the notes, a cheap model sends them"""
    calls = fact_calls(edl); plain = lambda x: re.sub(r"[\"'“”‘’]", "", str(x)); parts, exact = [], {}
    for p in edl["parts"]:
        pid = p["id"]; exact[f"{pid}.text_anim"] = [{"do": "remove", "items": f"todo_{pid}"}] + calls[pid] + ([{"do": "end", "at": edl.get("total", 24.0)}] if p is edl["parts"][-1] else [])
        parts.append({"id": pid, "a": p["a"], "b": p["b"], "branch": "text", "beats": [[b["at"], plain(b["text"])] for b in p["beats"]],
                      "brief": {"text_anim": f"Send the exact calls listed under {pid}.text_anim in the editing notes, as they are, in ONE edit; change nothing. Then one look; report only."}})
    return {"title": title, "by": "opus", "media": media, "parts": parts, "between": {f"{x['id']}>{y['id']}": False for x, y in zip(parts, parts[1:])}, "check": False, "review": False,
            "who": {"text_anim": who}, "level": {"text_anim": "L1"}, "layers": [],
            "notes": (notes + "\n" if notes else "") + "EXACT CALLS MADE BY CODE, BY JOB (send only your own):\n" + "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in exact.items())}

# ---------- the workflow as a crew plan ----------
def crew_plan(fmt, edl, media, title, wf=None):
    """the plan the crew runner takes (crew-director form): parts of a few shots each; the fixed jobs come as exact calls in the briefs,
    the variable ones (aiming) as the workflow's instruction text and the edit list's words"""
    wf = wf or read(fmt, "workflow.json"); J = {j["id"]: j for j in wf["jobs"]}
    if wf.get("find") and not any(s.get("cut") for s in edl["shots"]):           # the cut-outs by code (engine/find.py), not by the aimer
        edl, _ = find_cuts(edl, next(f for f in media if f.lower().endswith((".mp4", ".mov", ".mkv"))))
    if wf.get("find") == "all" and not any(s.get("view_rule") for s in edl["shots"]): edl = rule_views(edl, next(f for f in media if f.lower().endswith((".mp4", ".mov", ".mkv"))))
    clip = next((re.sub(r"[^a-z0-9_]+", "_", os.path.splitext(os.path.basename(f))[0].lower()).strip("_") for f in media if f.lower().endswith((".mp4", ".mov", ".mkv"))), "clip")
    calls, total = shot_calls(edl, clip); caps = caption_calls(edl, wf.get("caption_style")); have = {os.path.splitext(os.path.basename(f))[0].lower() for f in media}
    snd = sound_calls(edl, have); shots = [c for c in calls if c["do"] == "add"]; parts, k, n, exact = [], 0, 1, {}
    while k < len(shots):                                                    # 3 to 4 shots a part, so each aimer has a few seconds
        grp = shots[k:k + 4] if len(shots) - k != 5 else shots[k:k + 3]; a = grp[0]["start"]; b = shots[k + len(grp)]["start"] if k + len(grp) < len(shots) else total
        S = edl["shots"][k:k + len(grp)]; pid = f"p{n}"
        mine = [{k: v for k, v in c.items() if k != "cuts"} for c in grp] + [x for c in grp for x in c.get("cuts", [])]
        plain = lambda x: re.sub(r"[\"'“”‘’]", "", str(x))                     # a brief is read by the runner's promise check: quoted words would become texts it looks for
        exact[f"{pid}.footage"] = [{"do": "remove", "items": f"todo_{pid}"}] + mine
        foot = ("AIM (the shots are laid already by code): " + " | ".join(f"{c['id']}: {plain(s.get('show') or 'the whole picture')}{' (punch in)' if s.get('zoom') else ''}{' (its cut-out is laid by code already: do not add, move or change cut-outs)' if s.get('cut') else ' (cut-out of it, big)' if s.get('cutouts') else ''}" for c, s in zip(grp, S)) +
                "\nHow to aim: the AIM INSTRUCTIONS in the editing notes." + "".join(f"\nRULE: {plain(r)}" for r in rules_for(fmt, "aim")))
        exact[f"{pid}.text_over"] = [c for c in caps if c["do"] == "style" or a - 1e-3 <= c["start"] < b]
        parts.append({"id": pid, "a": round(a, 2), "b": round(b, 2), "branch": "footage", "beats": [[round(c["start"], 2), plain(s.get("caption") or s.get("show") or c["id"])] for c, s in zip(grp, S)], "brief": {"footage": foot, "text_over": "exact calls (code)"}})
        k += len(grp); n += 1
    # the exact calls go in the plan's "calls": code sends them (engine/crew.py), no model passes them on and nothing in them is promise-checked
    E = wf.get("eyes") or {}
    plan = {"title": title, "by": "opus", "media": media, "parts": parts, "between": {f"{x['id']}>{y['id']}": False for x, y in zip(parts, parts[1:])}, "promise": False,
            "sound": "exact calls (code)", "calls": {**exact, "sound": snd}, "check": bool(E.get("check")), "review": bool(E.get("review")),
            "who": {**{f"{p['id']}.text_over": "code" for p in parts}, "sound": "code", "footage": J["aim"]["who"] if J.get("aim", {}).get("who") in ("haiku", "sonnet", "opus", "fable") else "haiku"},
            "level": {"footage": "L1"}, "layers": [],
            "notes": (wf.get("notes", "") + "\n" if wf.get("notes") else "") + ("AIM INSTRUCTIONS (for the footage jobs)\n" + J["aim"]["text"] if J.get("aim", {}).get("text") else "")}
    if E.get("check"): plan["check_by"] = E["check"]
    if E.get("review"): plan["review_by"] = E["review"]; plan["review_rounds"] = int(E.get("review_rounds", 1))
    if E.get("aim"): plan["who"]["footage"] = E["aim"]
    if wf.get("find") == "all": plan["who"].update({f"{p['id']}.footage": "code" for p in parts})     # no aimer at all: cut-outs found, camera by rule
    return plan

# ---------- the waiting-for-you list (queue.json; contract in formats/README.md) and try-outs (tryouts.json) ----------
def now(): return time.strftime("%Y-%m-%d %H:%M")
def names(): return sorted(os.path.basename(d) for d in glob.glob(os.path.join(FORMATS, "*")) if os.path.isfile(os.path.join(d, "format.json")))
def queue(fmt, waiting=False):
    Q = read(fmt, "queue.json", {"items": []})["items"]
    return [q for q in Q if q.get("answer") is None] if waiting else Q
def waiting():
    out = [{"format": f, "item": q} for f in names() for q in queue(f, waiting=True)]
    return sorted(out, key=lambda x: x["item"].get("made", ""))
def ask(fmt, kind, question, videos, moments=(), why="", choices=None, ref=None, **extra):
    """adds one item for the owner. kind: compare | tryout | taste | watch | question (a plain question, e.g. over the allowance) | listen (a stretch only ears can judge). videos: [{label, path}]"""
    if kind not in ("compare", "tryout", "taste", "watch", "question", "listen"): raise ValueError("kind is compare, tryout, taste, watch, question or listen")
    with _qlock(fmt): return _ask(fmt, kind, question, videos, moments, why, choices, ref, **extra)
def _ask(fmt, kind, question, videos, moments=(), why="", choices=None, ref=None, **extra):
    Q = read(fmt, "queue.json", {"items": []}); n = 1 + max([int(re.sub(r"\D", "", q["id"]) or 0) for q in Q["items"]] or [0])
    labels = [v["label"] for v in videos]
    it = {"id": f"q{n}", "kind": kind, "question": question, "videos": [{"label": v["label"], "path": str(v["path"]).replace("\\", "/")} for v in videos],
          "moments": [round(float(m), 1) for m in moments], "why": why, "made": now(),
          "choices": choices or (labels + (["same"] if kind == "compare" else ["neither"] if kind == "tryout" else [])),
          "scope_question": kind != "compare", "format": fmt, "ref": ref, "answer": None, **extra}
    Q["items"].append(it); write(fmt, "queue.json", Q); return it
def tryouts(fmt): return read(fmt, "tryouts.json", {"tryouts": []})["tryouts"]
def tryout(fmt, finding, variants, videos, moments=(), source="", question=None):
    """an unsure finding becomes two versions of one stretch (or a variant in the next video), and one plain question for the owner.
    variants: {label: what that version does}; videos: [{label, path}] in the same labels"""
    T = read(fmt, "tryouts.json", {"tryouts": []}); tid = f"t{len(T['tryouts']) + 1}"
    q = ask(fmt, "tryout", question or f"Which way do you like better? {' / '.join(f'{k}: {v}' for k, v in variants.items())}", videos, moments,
            why=f"unsure: {finding}", ref=f"tryouts/{tid}", tryout=tid)
    T["tryouts"].append({"id": tid, "finding": finding, "from": source, "variant": variants, "videos": q["videos"], "queue_id": q["id"], "state": "waiting", "made": now()})
    write(fmt, "tryouts.json", T); return T["tryouts"][-1]
def _set_finding(fmt, finding, sure):
    """marks a reader finding sure (or removed) in reader/style.json when its words match"""
    S = read(fmt, "reader/style.json")
    if not S: return False
    hit = False
    for f in S.get("findings", []):
        t = str(f.get("finding") or f.get("what") or f.get("text") or f.get("rule") or "")
        if t and (t[:60] in finding or finding[:60] in t): f["sure"] = sure; f["settled_by"] = "owner"; hit = True
    if hit: write(fmt, "reader/style.json", S)
    return hit
def answer(fmt, qid, choice, note="", scope=None, again=False):
    """records the owner's answer and does what follows from it (see formats/README.md). Returns {item, did}"""
    with _qlock(fmt): return _answer(fmt, qid, choice, note, scope, again)
def _answer(fmt, qid, choice, note="", scope=None, again=False):
    Q = read(fmt, "queue.json", {"items": []}); it = next((q for q in Q["items"] if q["id"] == qid), None)
    if it is None: raise KeyError(f"no item {qid} in {fmt}")
    if it.get("answer") and not again: return {"item": it, "did": "already answered"}
    if it.get("choices") and choice not in it["choices"]: raise ValueError(f"choice is one of {it['choices']}")
    scope = scope or ("from now on" if it["kind"] == "tryout" else "this video")
    it["answer"] = {"choice": choice, "note": note, "when": now(), "scope": scope}; did = "recorded"
    src = {"queue": qid, "video": ", ".join(v["path"] for v in it["videos"]), "how": it["kind"], "note": note}
    if it["kind"] == "tryout":
        T = read(fmt, "tryouts.json", {"tryouts": []}); t = next((x for x in T["tryouts"] if x["id"] == it.get("tryout") or x.get("queue_id") == qid), None)
        if t:
            if choice in t["variant"]:
                r = learn(fmt, f"{t['finding']} -> the owner chose: {t['variant'][choice]}" + (f" ({note})" if note else ""), scope, t.get("jobs") or ["edl"], "sure", src)
                t["state"], t["rule"] = "sure", r["id"]; _set_finding(fmt, t["finding"], "sure (owner)"); did = f"the finding is now sure: rule {r['id']} ({scope})"
            else:
                t["state"] = "removed"; _set_finding(fmt, t["finding"], "removed (owner)"); did = "the finding is removed: neither version"
                if note: r = learn(fmt, note, scope, t.get("jobs") or ["edl"], "unsure", src); did += f"; the note became rule {r['id']} (unsure)"
            t["settled"] = now(); write(fmt, "tryouts.json", T)
    elif it["kind"] == "compare":
        lost = it.get("crew") and choice not in (it["crew"], "same")
        if note: r = learn(fmt, note, scope, it.get("jobs") or [], "sure" if scope == "from now on" else "unsure", src); did = f"the note became rule {r['id']} ({scope})"
        if lost and it.get("ref"):
            J = home(fmt, it["ref"] + ".json") if not it["ref"].endswith(".json") else home(fmt, it["ref"])
            if os.path.exists(J): j = json.load(open(J, encoding="utf-8")); j["owner"] = it["answer"]; write(fmt, os.path.relpath(J, home(fmt)).replace("\\", "/"), j)
            did += "; the crew lost this pair in the owner's eyes: the judge record keeps it, the faults go to the jobs that own them"
        elif not note: did = "recorded" + ("; the crew holds in the owner's eyes" if it.get("crew") else "")
    else:
        if note: r = learn(fmt, note, scope, it.get("jobs") or [], "sure", src); did = f"the note became rule {r['id']} ({scope})"
    write(fmt, "queue.json", Q); return {"item": it, "did": did}

# ---------- a replay verdict is confirmed on a whole video before a job goes to a cheaper model (round 2) ----------
def unconfirmed(fmt, wf=None):
    """the jobs whose cheaper model was chosen by replay alone: their first whole video must be pair-judged against the flagship's"""
    wf = wf or read(fmt, "workflow.json") or {"jobs": []}
    return [j["id"] for j in wf["jobs"] if j.get("who") not in ("code", None) and not (j.get("confirmed") or {}).get("holds") and j.get("yardstick", {}).get("who") not in (None, j.get("who"))]
def confirm(fmt, job, judge_file, holds):
    """records the whole-video verdict on a job: holds = the pair judges could not tell the crew from the flagship (or preferred the crew).
    A job that does not hold goes back to its yardstick's model in a new workflow version"""
    wf = read(fmt, "workflow.json"); J = next(j for j in wf["jobs"] if j["id"] == job); J["confirmed"] = {"judge": judge_file, "holds": bool(holds), "when": now()}
    if not holds and J.get("yardstick", {}).get("who"): J["who_before"] = J["who"]; J["who"] = J["yardstick"]["who"]
    return save_workflow(fmt, {k: v for k, v in wf.items() if k not in ("version", "why", "saved")}, f"{job}: whole-video check {'holds' if holds else 'failed -> back to ' + J['who']} ({judge_file})")
