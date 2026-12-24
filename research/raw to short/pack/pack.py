# THE PACK: raw footage -> clean cuts and subtitles. Almost all of it is code; each command is one step.
#   python pack.py settings "pace: tight; subtitles: big, yellow, top; animation: little"       what the words mean, as data
#   python pack.py plan SEEN keep.txt settings.json plan.json       the agent's KEEP lines -> the plan of the cut (cut.py), its length; WRONG lines
#   python pack.py edit base.mp4 plan.json settings.json edit.json  the subtitles (and "little" animation) -> the edit (make.py)
#   python pack.py loud short.mp4                                  the person's own sound, lifted to what the phone apps play
#   python pack.py marked SEEN out.png [from to]                    the script as a picture, each piece coloured by its mark
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reading as R; from core import *
NAMES = {"white": "#FFFFFF", "yellow": "#FFD84A", "green": "#7BE07B", "blue": "#7FB8FF", "red": "#FF6B5E", "pink": "#FF9AC4", "orange": "#FFA94D", "black": "#141414", "cream": "#F6EBD3", "grey": "#C9CDD2"}
FACES = {"clean": "clean", "plain": "clean", "thin": "clean thin", "hand": "hand", "handwritten": "hand", "serif": "serif bold", "book": "serif bold", "black": "black", "heavy": "black", "narrow": "narrow", "round": "round", "typewriter": "courbd.ttf"}
SIZES = {"small": 54, "medium": 70, "normal": 70, "big": 80, "bigger": 80, "large": 80, "huge": 98}
PACES = {"tight": "tight", "fast": "tight", "quick": "tight", "natural": "natural", "normal": "natural", "breaths": "breaths", "breathing": "breaths", "calm": "breaths", "slow": "breaths", "kept": "breaths"}
USUAL = {"pace": "natural", "font": "clean", "size": 70, "colour": "#FFFFFF", "where": "bottom", "box": False, "animation": "none", "picture": "auto", "length": 60}
def settings(text):
    """the person's own words -> the settings; what is not understood is said, never guessed"""
    d, odd = dict(USUAL), []
    for row in re.split(r"[\n;]+", str(text or "")):
        row = row.strip(" -*\t.").lower()
        if not row: continue
        k, _, v = row.partition(":") if ":" in row else ("", "", row); words = re.findall(r"#[0-9a-f]{6}|[a-z]+|\d+", v); hit = False
        if re.search(r"pace|cut|breath", k): p = next((PACES[w] for w in words if w in PACES), None); d["pace"], hit = p or d["pace"], bool(p)
        elif re.search(r"anim|move", k): p = "little" if re.search(r"little|few|some|yes", v) else "more" if "more" in words else "none" if re.search(r"no|none|off", v) else None; d["animation"], hit = p or d["animation"], bool(p)
        elif re.search(r"length|long", k): n = re.search(r"\d+", v); d["length"], hit = (int(clamp(int(n[0]), 10, 180)), True) if n else (d["length"], False)
        elif re.search(r"picture|frame", k): p = "fill" if re.search(r"fill|full|crop", v) else "bars" if re.search(r"whole|bars|wide", v) else None; d["picture"], hit = p or d["picture"], bool(p)
        else:                                                                  # subtitles: words in any order
            for n, w in enumerate(words):
                if w[0] == "#": d["colour"] = w.upper(); hit = True
                elif w == "black" and re.search(r"font|letters", v): d["font"] = "black"; hit = True
                elif w in NAMES: d["colour"] = NAMES[w]; hit = True
                elif w in SIZES: d["size"] = SIZES[w]; hit = True
                elif w in FACES: d["font"] = FACES[w]; hit = True
                elif w in ("top", "middle", "bottom"): d["where"] = w; hit = True
                elif w == "box": d["box"] = "no" not in words[max(0, n - 2):n]; hit = True
                elif w.isdigit() and 48 <= int(w) <= 140: d["size"] = int(w); hit = True
        if not hit: odd.append(row)
    return {**d, "not understood": odd}

# ---------- the plan of the cut ----------
def lab(c): return cv2.cvtColor(np.uint8([[c]]), cv2.COLOR_RGB2LAB)[0, 0].astype(float)
def ground(seen):
    """the colour of the bars: the one that is most the film's own (much of it, and with some colour in it), made dark and quiet so that the picture stays the brightest thing"""
    P = []
    for f in sorted(x for x in os.listdir(os.path.join(seen, "reading")) if x.startswith("sheet ")) if os.path.isdir(os.path.join(seen, "reading")) else []:
        a = cv2.imdecode(np.fromfile(os.path.join(seen, "reading", f), np.uint8), cv2.IMREAD_COLOR)[::9, ::9].reshape(-1, 3); P.append(a[np.abs(a.astype(int) - 24).max(1) > 6])
    if not P: return "#1E2226"
    L = cv2.cvtColor(np.concatenate(P)[None], cv2.COLOR_BGR2LAB)[0].astype(np.float32); cv2.setRNGSeed(3); _, k, C = cv2.kmeans(L, 7, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 1.), 2, cv2.KMEANS_PP_CENTERS); n = np.bincount(k.ravel(), minlength=7) / len(k); ch = np.hypot(C[:, 1] - 128, C[:, 2] - 128)
    q = C[int(np.argmax(n * (4 + np.minimum(ch, 40))))]; a, b = q[1] - 128, q[2] - 128; m = max(1e-3, math.hypot(a, b)); z = min(1., 15 / m); o = cv2.cvtColor(np.uint8([[[40, clamp(128 + a * z, 0, 255), clamp(128 + b * z, 0, 255)]]]), cv2.COLOR_LAB2RGB)[0, 0]; return "#%02X%02X%02X" % tuple(int(v) for v in o)
def frame(d, spans, share_shown, want="auto"):
    """how a wide film gets upright. A talking head fills the phone (the crop follows the face). Everything else keeps its picture between two plain bars:
    a crop would cut off the very thing it is about (hands, the bench, the view). -> (keys of the plan, why)"""
    I = d["film"]
    if I["w"] / I["h"] <= W / H * 1.3: return {"frame": "follow"}, "the film stands upright already"
    r = d["track"]["rate"]; F = [b for a, b_ in spans for b in d["track"]["face"][int(a * r):int(b_ * r) + 1]]; G = [b for b in F if b]; there = len(G) / max(1, len(F)); high = float(np.median([b[3] - b[1] for b in G])) if G else 0; least = math.ceil(W * I["h"] / I["w"] / 2) * 2
    fill = want == "fill" or want == "auto" and there >= .75 and .13 <= high <= .5 and share_shown <= .2
    if fill: return {"frame": "follow"}, f"a face is there {there:.0%} of the time ({high:.0%} of the height): the frame follows it and fills the phone"
    hh = max(least, 960 if there >= .4 and share_shown <= .35 else 810); return {"frame": "bars", "bars": {"high": hh}}, f"a face is there {there:.0%} of the time, {share_shown:.0%} of the talk is about things in the picture: the picture is kept, between plain bars"
def lay(high, where): return (lambda t: (t, (t + high + 36 + 90) / H) if where != "top" else (t + 216, (t + 90) / H))(int(max(SAFE[1], (SAFE[1] + SAFE[3] - high - 216) / 2)))
def plan(seen, answer, st, tell=print):
    d = load(os.path.join(seen, "seen.json")); r = load(os.path.join(seen, "reading", "reading.json")); P = {p["n"]: p for p in r["pieces"]}; T = d["words"]; keep, wrong = [], []; drop = set()
    for l in answer.splitlines():
        m = re.match(r"\W*(KEEP|DROP)\W+(.+?)\s*(?:\|\s*(.*))?$", l, re.I)
        if not m: continue
        for a, b in re.findall(r"(\d+)(?:\s*(?:-|to|\u2013)\s*(\d+))?", m[2]):
            a, b = int(a), int(b or a)
            if a not in P or b not in P or b < a: wrong.append(f"there are no pieces {a}-{b}; the pieces are 1 to {max(P, default=0)}"); continue
            drop.update(range(a, b + 1)) if m[1].upper() == "DROP" else keep.append((a, b, (m[3] or "").strip()))
    if drop and not keep:
        L = [n for n in P if n not in drop]; keep = [(n, n, "") for n in L]
    keep.sort(); K = []
    for a, b, why in keep:
        if K and a <= K[-1][1] + 1: K[-1] = (K[-1][0], max(b, K[-1][1]), K[-1][2] or why)
        else: K.append((a, b, why))
    if not K: raise Wrong("\n".join(wrong) or "no KEEP line was found; write them as: KEEP 3-9 | what it is for")
    mine = [P[n] for a, b, _ in K for n in range(a, b + 1)]; shown = [p for p in mine if p["mark"] == "shown"]; t = lambda L: sum(p["e"] - p["s"] for p in L)
    q = {"pace": st["pace"], "keep": [{"words": [P[a]["a"], P[b]["b"]], "why": why[:80]} for a, b, why in K]}; f, why = frame(d, [(p["s"], p["e"]) for p in mine], t(shown) / max(.1, t(mine)), st.get("picture", "auto"))
    if f.get("bars"): f["bars"]["top"], place = lay(f["bars"]["high"], st["where"]); f["bars"]["colour"] = ground(seen); f["place"] = round(place, 3)
    q.update(f, **{"why this frame": why}); import cut; S = cut.Source(seen); C, _ = cut.pieces(S, q); long = sum((p["b"] - p["a"]) / p["by"] for p in C); most = st["length"]
    if long > most * 1.08 + 1: wrong.append(f"what you keep is {long:.0f} seconds long, at most {most} are wanted: leave out whole stretches worth {long - most:.0f} seconds or more. Seconds of each: " + ", ".join(f"{a}-{b}: {t([P[n] for n in range(a, b + 1)]):.0f}" for a, b, _ in K))
    elif long < min(20, most * .5) and t(P.values()) > 2 * long + 10: wrong.append(f"what you keep is only {long:.0f} seconds long, and there is more to tell: up to {most} seconds are allowed")
    for a, b, _ in K:
        e = plain(T[P[b]["b"]]["w"])
        if e in ("and", "but", "because", "so", "the", "a", "to", "of", "or", "if", "when", "that") and b + 1 in P: wrong.append(f"piece {b} ends on \"{e}\": end the stretch at a whole sentence (piece {b - 1} or {b + 1})")
        elif b + 1 in P and T[P[b]["b"]].get("gap", 9) < .3 and not re.search(r"[.!?][\"')]*$", T[P[b]["b"]]["w"]): wrong.append(f"piece {b} runs on without a pause into piece {b + 1} (\"... {' '.join(P[b]['text'].split()[-3:])} | {' '.join(P[b + 1]['text'].split()[:3])} ...\"): end the stretch at {b + 1}, or earlier at a whole sentence")
        if a - 1 in P and T[P[a]["a"] - 1].get("gap", 9) < .3 and not re.search(r"[.!?,][\"')]*$", T[P[a]["a"] - 1]["w"]): wrong.append(f"piece {a} begins in the middle of a sentence that starts in piece {a - 1}: begin at {a - 1}, or at a whole sentence")
    tell(f"TOGETHER {long:.1f} s of {d['film']['long']:.0f} s, {len(K)} stretches, {len(C)} pieces after the pauses are out. Frame: {why}."); return q, wrong

# ---------- the subtitles, and "very little" animation ----------
def little(base, r, how, most=None):
    """the few things that may happen, chosen by the reading: a number taped on when it is said, a small push-in on a stressed word, one underline by hand. Never in the first 3 s, never where the reading says leave, never two within 9 s"""
    T = base["words"]; at = {round(w["src"], 2): i for i, w in enumerate(T)}; long = base["long"]; many = how == "more"; C = []
    for p in r["pieces"]:
        ix = [i for i, w in enumerate(T) if p["s"] - .02 <= w["src"] <= p["e"]]
        if not ix or p["leave"] or p["mark"] == "aside": continue
        o, s = (at.get(round(p[k], 2)) if p[k] is not None else None for k in ("on_at", "stress_at")); num = re.search(r"[$\u00a3\u20ac]?\d[\d,.]*\s?(?:%|[a-zA-Z\u00b0]{1,3}\b)?", p["what"]) if p["kind"] == "number" else None
        if o is not None and num: C.append((3., T[o]["s"], {"thing": "number", "words": [o, min(ix[-1], o + 3)], "value": num[0].strip(), "size": .6 if not many else .66, "where": [870, base["bars"][0] + 40] if base.get("bars") else "top", "hold": .5}))      # taped over the upper edge of the picture
        if s is not None and p["mark"] in ("talk", "shown", "picture"):
            f = T[s].get("force", 0); C.append((1 + min(f, 3) / 4 + (p["mark"] == "shown") * .3, T[s]["s"], {"do": "punch", "words": [s, ix[-1]], "by": 1.09 if not many else 1.24})); C.append((1.1 + min(f, 3) / 4, T[s]["s"], {"underline": s}))
        if many: C += [(.9 + min(T[i].get("force", 0), 3) / 9 + .02 * k, T[i]["s"], {"underline": i} if k % 2 else {"do": "punch", "words": [i, min(ix[-1], i + 3)], "by": 1.24}) for k, i in enumerate(i for i in ix if T[i].get("stress") and i != s)]
    C = [c for c in C if 3 <= c[1] <= long - 1.4]
    most = most or max(1, round((3.5 if not many else 14) * long / 60)); gap = 2. if many else 9. if long > 40 else 5.5; got = []; kinds = {}
    for w, t, x in sorted(C, key=lambda c: -c[0]):
        k = "number" if "thing" in x else "underline" if "underline" in x else "push"
        if len(got) >= most or any(abs(t - u) < gap for u, _ in got) or kinds.get(k, 0) >= math.ceil(most * (.5 if k != "number" else .7)): continue
        got.append((t, x)); kinds[k] = kinds.get(k, 0) + 1
    got.sort(key=lambda g: g[0]); return [x for _, x in got if "do" in x], [x for _, x in got if "thing" in x], [x["underline"] for _, x in got if "underline" in x]
def burnt(seen, base, long=1.8):
    """words that somebody laid over the film before (the eyes say where): the subtitles keep out of their band while they stand there -> rows for "avoid" """
    f = os.path.join(seen, "reading", "stills.json"); S = load(f) if os.path.isfile(f) else []; T = base["words"]; out = []
    for s in S:
        m = re.search(r"\[WORDS (top|middle|low)\]", s.get("said", ""), re.I)
        if not m or not T: continue
        w = min(T, key=lambda w: abs(w["src"] - s["t"]))
        if abs(w["src"] - s["t"]) < 2.5: t = w["s"] + s["t"] - w["src"]; out.append([0, *{"top": (0, .1, .34), "middle": (0, .36, .62), "low": (0, .6, .86)}[m[1].lower()][1:2], 1, {"top": .34, "middle": .62, "low": .86}[m[1].lower()], round(max(0, t - long), 2), round(t + long, 2)])
    return out
def edit(base_file, p, st):
    b = load(base_file[:-4] + ".json"); f = os.path.join(p.get("seen") or "", "reading", "reading.json"); r = load(f) if os.path.isfile(f) else {"pieces": [], "fix": {}}; bars = b.get("bars"); on_dark = bars and not st["box"]
    dark = sum(rgb(st["colour"])) < 300; mv, th, un = little(b, r, st["animation"], st.get("things")) if st["animation"] != "none" else ([], [], [])
    cap = {"font": st["font"], "size": st["size"], "ground": "card" if st["box"] else "none", "edge": .1 if not dark else .12, "place": p.get("place") or {"bottom": .7, "middle": .5, "top": .2}[st["where"]], "fix": r.get("fix") or {}, "keep": True, **({"underline": un} if un else {}), **({"avoid": av} if not bars and (av := burnt(p.get("seen") or "", b)) else {})}
    return {"look": os.path.join(R.PACK, "looks", "plain.json").replace("\\", "/"), "adjust": {"colours": {"text": st["colour"], "edge": "#F4F4F4" if dark else "#101010"}}, "moves": mv, "things": th, "turns": [], "captions": cap}

def loud(film, want=-15.):
    """a phone's own sound is often far too quiet beside other shorts: the same sound, lifted (at most 20 dB) or lowered to what the apps play, its highest tops held under the limit. Nothing else is done to it"""
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", film, "-map", "0:a", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace", **QUIET); m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr); now = float(m[-1]) if m else -70.
    by = clamp(want - now, -20, 20)
    if now < -60 or abs(by) < 1.5: return now, 0.
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", film, "-c:v", "copy", "-af", f"volume={by:.1f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", film + ".loud.mp4"], capture_output=True, text=True, **QUIET)
    if r.returncode: raise Wrong("the sound could not be lifted: " + r.stderr[-200:])
    os.replace(film + ".loud.mp4", film); return now, by

# ---------- the script as a picture ----------
INK = {"talk": ("#5B6168", "just talk: only subtitles"), "shown": ("#1F7A4D", "already in the picture: nothing to add"), "picture": ("#C2470F", "wants a picture"), "aside": ("#A9A9A9", "not for the viewer: cut first")}
WASH = {"talk": "#F1F1EE", "shown": "#D8F0DF", "picture": "#FFE0C7", "aside": "#FFFFFF"}
def marked(seen, png, t0=0., t1=1e9, wide=1500, r=None):
    r = r or load(os.path.join(seen, "reading", "reading.json")); P = [p for p in r["pieces"] if p["e"] > t0 and p["s"] < t1]; f, fb, fs, ft = font("clean thin", 33), font("clean", 33), font("clean", 23), font("clean thin", 23); X, Y0, side = 150, 150, 1010; rows, y = [], Y0; T = load(os.path.join(seen, "seen.json"))["words"]
    for p in P:
        W_ = [(r["fix"].get(T[i]["w"].strip(".,!?"), T[i]["w"].strip(".,!?")) + re.search(r"[.,!?]*$", T[i]["w"])[0], T[i]["s"] == p["stress_at"]) for i in range(p["a"], p["b"] + 1)]; L, x = [[]], X + 20
        for w, s in W_:
            n = (fb if s else f).getlength(w + " ")
            if x + n > side - 20: L.append([]); x = X + 20
            L[-1].append((x, w, s, n)); x += n
        note = {"picture": f"{WHAT.get(p['kind'], '')}: {p['what']}", "shown": "", "talk": "", "aside": ""}[p["mark"]] + (("   " if p["mark"] == "picture" else "") + "leave it alone: " + {"start": "the beginning", "feeling": "a feeling", "joke": "a joke"}[p["leave"]] if p["leave"] else ""); N = []
        for w in note.split():
            if N and ft.getlength(N[-1] + " " + w) < wide - side - 60: N[-1] += " " + w
            else: N.append(w)
        h = max(len(L) * 44 + 22, len(N) * 30 + 22); rows.append((y, h, p, L, N)); y += h + 9
    im = Image.new("RGB", (wide, y + 30), "#FFFFFF"); d = ImageDraw.Draw(im); x = X
    d.text((X, 28), "What does each sentence want?", font=font("clean", 40), fill="#1B1B1F")
    for m in MARKS_: d.rounded_rectangle((x, 92, x + 26, 118), 6, fill=WASH[m], outline=INK[m][0], width=2); d.text((x + 36, 90), INK[m][1], font=ft, fill="#1B1B1F"); x += 62 + ft.getlength(INK[m][1])
    for y, h, p, L, N in rows:
        c = INK[p["mark"]][0]; d.text((X - 20, y + 14), R.mss(p["s"])[:-2], font=ft, fill="#8A8F95", anchor="ra"); d.rounded_rectangle((X, y, side, y + h), 10, fill=WASH[p["mark"]]); d.rectangle((X, y + 8, X + 6, y + h - 8), fill=c)
        for k, l in enumerate(L):
            for x, w, s, n in l:
                d.text((x, y + 10 + k * 44), w, font=fb if s else f, fill="#9A9A9A" if p["mark"] == "aside" else "#1B1B1F")
                if s: d.line((x, y + 52 + k * 44, x + n - 9, y + 52 + k * 44), fill=c, width=3)
        for k, l in enumerate(N): d.text((side + 24, y + 11 + k * 30), l, font=fs if p["mark"] == "picture" else ft, fill=c)
    im.save(png); return png
WHAT = {"number": "a number", "comparison": "this against that", "place": "a place", "how": "how it works", "source": "a source", "thing": "something not shown"}
MARKS_ = ("talk", "shown", "picture", "aside")
if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if len(a) == 2 and a[0] == "settings": print(json.dumps(settings(a[1]), ensure_ascii=False))
        elif len(a) == 5 and a[0] == "plan":
            q, w = plan(a[1], R.text_of(a[2]), load(a[3])); q["seen"] = os.path.abspath(a[1]).replace("\\", "/"); save(a[4], q)
            if w: raise Wrong("\n".join(w))
        elif len(a) == 5 and a[0] == "edit": save(a[4], edit(a[1], load(a[2]), load(a[3]))); print("written")
        elif len(a) == 2 and a[0] == "loud": print("the sound was %.1f LUFS; changed by %.1f dB" % loud(a[1]))
        elif len(a) in (3, 5) and a[0] == "marked": print(marked(a[1], a[2], *map(float, a[3:])))
        else: print(open(__file__, encoding="utf-8").read().split("\nimport")[0])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
