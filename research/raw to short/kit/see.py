# SEEING: one raw video -> one file that every later agent reads instead of the video.
#   python see.py raw.mp4 out_folder [--fast]     writes seen.json (for code), seen.txt (for agents: a line a second, then the sentences), stills\sheet 1.jpg ... and stills\ASK.md
#   python see.py said out_folder words.txt       puts the words of whoever looked at the stills ("7 | a man holds a fan up to the lens") into both files
#   python see.py join raw.mp4 a.mp4 b.mp4 ...    several clips -> one raw film first
# No model but the two small ones on this PC (speech, faces). --fast: the small speech model.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
sys.path.append(os.path.join(APP, "engine"))
HARD = {"um", "uh", "er", "erm", "uhm", "umm", "uhh", "mm", "hmm", "ah", "eh", "mhm"}; SOFT = [("you", "know"), ("i", "mean"), ("sort", "of"), ("kind", "of"), ("like",), ("basically",), ("actually",), ("literally",), ("so",), ("okay",), ("right",), ("well",)]
SMALL = set("a an the and or but of to in on at is it its i im you your he she we they this that these those for with as was were be been are am so if my me do does did not no yes just like then than there here what when who how have has had can could will would about from up out by all one get got go".split())

# ---------- the words ----------
_ears = {}
def hear(f, x, small=False):
    """the words of the film with their seconds, corrected on the sound's own pauses (engine/measure.py) -> [{w, s, e, p}]"""
    import measure as M; name = "small.en" if small else "medium.en"
    if name not in _ears: from faster_whisper import WhisperModel; _ears[name] = WhisperModel(name, device="cpu", compute_type="int8", local_files_only=True)
    if len(x) < 8000 or np.abs(x).max() < .003: return []
    S, _ = _ears[name].transcribe(np.asarray(x, np.float32), language="en", word_timestamps=True, vad_filter=True, vad_parameters={"min_silence_duration_ms": 1500}, condition_on_previous_text=False, initial_prompt="Um, uh, so, like, er, I- I mean, you know, okay, so, um...")
    G = [(w.word.strip(), float(w.start), float(w.end), float(w.probability)) for s in S if s.no_speech_prob < .8 or s.avg_logprob > -.7 for w in s.words if plain(w.word)]
    if not G: return []
    J = []                                                                     # "£1" ".73", "USB" "-C", "P" ".O": one word written in two pieces
    for g in G:
        if J and re.match(r"[-.%,'\u2019][\w]|%", g[0]) and g[1] - J[-1][2] < .25: J[-1] = (J[-1][0] + g[0], J[-1][1], g[2], min(J[-1][3], g[3]))
        else: J.append(g)
    G = J; P = M.placed([g[0] for g in G], [g[:3] for g in G], M.quiet_spans(x), len(x) / 16000); return [{"w": p["w"], "s": p["s"], "e": p["e"], "p": round(g[3], 2)} for p, g in zip(P, G)]
def marked(T, x, rate=16000):
    """adds to every word: the pause after it, how loud, "stress", "filler" (hard: um; soft: like), "again" (it is said once more right after: a repeat or a false start), its sentence number"""
    lev = levels(x, rate); L = lambda a, b: float(np.percentile(lev[int(a * 100):max(int(a * 100) + 1, int(b * 100))], 80)) if int(a * 100) < len(lev) else -90.; n = 1
    for i, w in enumerate(T): w["db"] = round(L(w["s"], w["e"]), 1); w["gap"] = round((T[i + 1]["s"] if i + 1 < len(T) else len(x) / rate) - w["e"], 2); w["n"] = n; n += bool(re.search(r"[.!?][\"')]*$", w["w"]) and not w["w"].endswith("...") or w["gap"] > 1.0 or w["gap"] > .45 and i - next((k for k in range(i + 1) if T[k]["n"] == n), i) > 12)
    P = [plain(w["w"]) for w in T]
    for i, p in enumerate(P):
        if p in HARD: T[i]["filler"] = "hard"
        for q in SOFT:
            if tuple(P[i:i + len(q)]) == q and (T[i]["w"] + T[min(i + len(q) - 1, len(T) - 1)]["w"]).count(",") and (T[i + len(q) - 1]["gap"] > .12 or i and T[i - 1]["gap"] > .12):
                for k in range(len(q)): T[i + k].setdefault("filler", "soft")
    i = 0
    while i < len(P):                                                          # "I went, I went to": the first is dropped; not for a word said twice on purpose (very, no, bye)
        for k in range(min(7, (len(P) - i) // 2), 0, -1):
            j = next((j for j in range(i + k, min(i + k + 3, len(P) - k + 1)) if P[i:i + k] == P[j:j + k] and all(a in HARD for a in P[i + k:j])), None)
            if j is not None and not (k == 1 and P[i] in {"very", "no", "yes", "yeah", "bye", "really", "so", "much", "ha", "okay", "go", "many", "long", "that", "had"}):
                for q in range(i, j): T[q]["again"] = j
                i = j - 1; break
        i += 1
    S = {}
    for i, w in enumerate(T): S.setdefault(w["n"], []).append(i)
    N = sorted(S)
    for a, b in zip(N, N[1:]):                                                 # a sentence begun, left, and begun again with the same words
        A, B = S[a], S[b]; k = next((k for k in range(min(len(A), len(B), 8), 0, -1) if P[A[0]:A[0] + k] == P[B[0]:B[0] + k]), 0)
        if k >= 3 and len(A) <= k + 3 and len(B) > len(A):
            for q in A: T[q]["again"] = B[0]
    for i, w in enumerate(T):                                                  # the stressed words: louder and longer than their neighbours
        R = T[max(0, i - 14):i + 15]; ld = np.array([r["db"] for r in R]); lg = np.array([(r["e"] - r["s"]) / (len(plain(r["w"])) + 2) for r in R]); me = (w["e"] - w["s"]) / (len(P[i]) + 2)
        w["force"] = round(float((w["db"] - ld.mean()) / max(1.5, ld.std()) + .8 * (me - lg.mean()) / max(.008, lg.std()) + .4 * (w["gap"] > .25)) - (2.5 if P[i] in SMALL or P[i] in HARD else 0), 2)
    for ix in S.values():
        for a in range(0, len(ix), 9):
            k = max(ix[a:a + 9], key=lambda i: T[i]["force"])
            if T[k]["force"] > .9: T[k]["stress"] = True
    return T

# ---------- the picture ----------
def finder(kind, **k):
    from mediapipe.tasks import python as mp; from mediapipe.tasks.python import vision as V
    o = {"base_options": mp.BaseOptions(model_asset_buffer=open(os.path.join(BIG, "models", {"face": "face_landmarker.task", "hand": "hand_landmarker.task", "person": "selfie_segmenter.tflite"}[kind]), "rb").read())}
    if kind == "face": return V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(**o, num_faces=3, output_face_blendshapes=True, output_facial_transformation_matrixes=True, min_face_detection_confidence=.45, **k))
    if kind == "hand": return V.HandLandmarker.create_from_options(V.HandLandmarkerOptions(**o, num_hands=2, min_hand_detection_confidence=.5, **k))
    return V.ImageSegmenter.create_from_options(V.ImageSegmenterOptions(**o, output_confidence_masks=True, output_category_mask=False, **k))
def picture(bgr):
    import mediapipe as mp; return mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
def faces(finder_, bgr):
    """[{box (0-1: x0, y0, x1, y1, hair line to chin), yaw, pitch (degrees, head and eyes together), mouth (0-1 open)}], the largest first"""
    r = finder_.detect(picture(bgr)); out = []
    for k, lm in enumerate(r.face_landmarks):
        x, y = np.array([p.x for p in lm]), np.array([p.y for p in lm]); h = y.max() - y.min(); M = np.array(r.facial_transformation_matrixes[k])[:3, :3]; b = {c.category_name: c.score for c in r.face_blendshapes[k]}
        yaw, pitch = math.degrees(math.atan2(M[0, 2], M[2, 2])), math.degrees(math.asin(clamp(-M[1, 2], -1, 1))); ex = (b["eyeLookOutLeft"] + b["eyeLookInRight"] - b["eyeLookInLeft"] - b["eyeLookOutRight"]) / 2; ey = (b["eyeLookDownLeft"] + b["eyeLookDownRight"] - b["eyeLookUpLeft"] - b["eyeLookUpRight"]) / 2
        out.append({"box": [round(float(v), 4) for v in (x.min(), y.min() - .12 * h, x.max(), y.max())], "yaw": round(yaw + 28 * ex, 1), "pitch": round(pitch + 25 * ey, 1), "head": [round(yaw, 1), round(pitch, 1)], "mouth": round(b["jawOpen"], 2), "smile": round((b["mouthSmileLeft"] + b["mouthSmileRight"]) / 2, 2)})
    return sorted(out, key=lambda q: -area(q["box"]))
RATE = 15                                                                      # pictures a second that are looked at; faces on every second one, hands on every fifth
def look_through(f, I):
    """walks once through the film -> track {t: [...], face, hand, jitter, pan, cut, dark, sharp}"""
    k = 960 / max(I["w"], I["h"]); w, h = (round(I["w"] * k / 2) * 2, round(I["h"] * k / 2) * 2) if k < 1 else (I["w"] // 2 * 2, I["h"] // 2 * 2); gw, gh = w // 3, h // 3; F, Hn = finder("face"), finder("hand"); R = []; was = hist = None; last = None
    for n, a in enumerate(frames(f, w, h, fps=RATE, hdr=I["hdr"])):
        g = cv2.resize(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (gw, gh), interpolation=cv2.INTER_AREA); hs = cv2.calcHist([cv2.resize(a, (96, 96))], [0, 1, 2], None, [6, 6, 6], [0, 256] * 3).ravel(); hs /= hs.sum(); q = {"t": round(n / RATE, 3), "dark": round(float(g.mean()), 1), "sharp": round(float(cv2.Laplacian(g, cv2.CV_32F).var()), 1)}
        if n % 2 == 0: last = faces(F, a)
        q["face"] = last
        if n % 5 == 0:
            r = Hn.detect(picture(a)); q["hand"] = [[round(float(v), 3) for v in (min(p.x for p in l), min(p.y for p in l), max(p.x for p in l), max(p.y for p in l))] for l in r.hand_landmarks]
        dx = dy = 0.; moved = 0.
        if was is not None:
            d = float(np.abs(hs - hist).sum() / 2); mask = np.full(g.shape, 255, np.uint8)
            for z in last or []: b = grown(z["box"], .5); mask[int(max(0, b[1]) * gh):int(max(0, b[3] + .5) * gh), int(max(0, b[0]) * gw):int(max(0, b[2]) * gw)] = 0
            P = cv2.goodFeaturesToTrack(was, 120, .01, 7, mask=mask); ok = 0
            if P is not None and len(P) > 7:
                Q, st, _ = cv2.calcOpticalFlowPyrLK(was, g, P, None, winSize=(17, 17), maxLevel=3); st = st.ravel() == 1; ok = st.mean()
                if st.sum() > 6: M, inl = cv2.estimateAffinePartial2D(P[st], Q[st], ransacReprojThreshold=1.5); ok *= inl.mean() if M is not None else 0; dx, dy = (float(M[0, 2] + (M[0, 0] - 1) * gw / 2 + M[0, 1] * gh / 2), float(M[1, 2] + M[1, 0] * gw / 2 + (M[1, 1] - 1) * gh / 2)) if M is not None else (0., 0.)
            diff = float(cv2.absdiff(g, was).mean()); moved = diff
            if d > .5 or d > .28 and (ok < .3 or diff > 38): q["cut"] = True; dx = dy = 0.
        q["dx"], q["dy"], q["moved"] = round(dx / gw, 5), round(dy / gw, 5), round(moved, 1); was, hist = g, hs; R.append(q)
    F.close(); Hn.close(); return R
def main_face(R):
    """the person: the face that is largest most of the time; a picture without it keeps None. Short holes (under 0.4 s) are filled"""
    out = []
    for q in R:
        F = q["face"] or []; prev = next((o for o in reversed(out[-8:]) if o), None)
        pick = min(F, key=lambda z: abs(z["box"][0] - prev["box"][0]) + abs(z["box"][1] - prev["box"][1]) - 2 * area(z["box"])) if F and prev else F[0] if F else None; out.append(pick)
    for i in range(len(out)):
        if out[i] is None and i and out[i - 1]:
            j = next((j for j in range(i, min(len(out), i + 6)) if out[j]), None)
            if j is not None and not any(q.get("cut") for q in R[i:j + 1]): out[i] = out[i - 1]
    return out
def shaky(R):
    """how the camera is held at every looked-at picture: "stands", "by hand", "moves" (a pan, a walk), "shakes" + the trembling in thousandths of the width"""
    p = np.cumsum([[q["dx"], q["dy"]] for q in R], 0) if R else np.zeros((0, 2)); k = RATE // 2 * 2 + 1; pad = np.pad(p, ((k // 2, k // 2), (0, 0)), "edge"); sm = np.stack([np.convolve(pad[:, i], np.ones(k) / k, "valid") for i in (0, 1)], 1); hi = np.hypot(*(p - sm).T) if len(p) else np.zeros(0); out = []
    for i in range(len(R)):
        a, b = max(0, i - k // 2), min(len(R), i + k // 2 + 1); j = float(np.sqrt((hi[a:b] ** 2).mean())) * 1000; v = float(np.hypot(*(sm[b - 1] - sm[a]))) / max(.1, (b - a) / RATE)
        out.append(("moves" if v > .12 else "shakes" if j > 6 else "by hand" if j > .8 or v > .02 else "stands", round(j, 1)))
    return out

# ---------- together ----------
def where(b):
    x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; return ("left" if x < .38 else "right" if x > .62 else "middle") + (" high" if y < .33 else " low" if y > .62 else "")
def stills(f, I, R, out, most=24):
    """a few pictures for somebody who can look: the start of every shot, then the longest stretches in between"""
    end = R[-1]["t"] if R else 0; cuts = [0.] + [q["t"] for q in R if q.get("cut")] + [end]; pick = [a + min(.5, (b - a) / 2) for a, b in zip(cuts, cuts[1:]) if b - a > .4][:most]
    while len(pick) < most and pick:
        q = sorted(pick + [end]); g, a = max((b - a, a) for a, b in zip(q, q[1:]))
        if g < 5: break
        pick.append(a + g / 2)
    pick = sorted(pick); k = 512 / max(I["w"], I["h"]); w, h = round(I["w"] * k), round(I["h"] * k); P, T = [], []
    for t in pick:
        near = max((q for q in R if abs(q["t"] - t) < .5), key=lambda q: q["sharp"], default=R[0])["t"]; a = next(frames(f, w, h, start=near, n=1, hdr=I["hdr"]), None)
        if a is not None: P.append(a); T.append(round(near, 2))
    per = 6 if I["h"] > I["w"] else 8
    for old in [x for x in os.listdir(out) if x.endswith(".jpg")] if os.path.isdir(out) else []: os.remove(os.path.join(out, old))
    for s in range(0, len(P), per): sheet(P[s:s + per], [f"{s + i + 1}   at {t}" for i, t in enumerate(T[s:s + per])], os.path.join(out, f"sheet {s // per + 1}.jpg"), 3 if per == 6 else 2, 360 if per == 6 else 512)
    n = math.ceil(len(P) / per)
    with open(os.path.join(out, "ASK.md"), "w", encoding="utf-8") as h_: h_.write(f"Look at the {n} sheets beside this file (sheet 1.jpg ...). {len(P)} numbered stills from one raw phone video.\nAnswer with one line for each still and nothing else:\nnumber | what is seen: who, doing what, what is held or shown and where in the picture, the place; words that can be read | what a viewer would look at first (left, middle, right; high, low)\nPlain words, at most 25 a line. Only what is seen; if it is not clear, write \"not clear\".\n")
    return [{"n": i + 1, "t": t} for i, t in enumerate(T)], n
def clockk(t): t = round(t, 1); return f"{int(t // 60)}:{t % 60:04.1f}"
def told(d):
    """seen.txt: what agents read"""
    T, I = d["words"], d["film"]; P = [w["gap"] for w in T if w["gap"] > .15]; F = [q for q in d["seconds"] if q["face"]]; n = max(1, len(d["seconds"]))
    out = [f"RAW VIDEO {os.path.basename(d['source'])}: {clockk(I['long'])} long, {I['w']} x {I['h']}{' (HDR)' if I['hdr'] else ''}, {I['fps']:.0f} pictures a second.",
           f"{len(T)} words, {len(T) / max(1, sum(w['e'] - w['s'] + min(w['gap'], 1) for w in T)) * 60:.0f} a minute while speaking; {sum(1 for w in T if w['gap'] > .5)} pauses over half a second, {sum(max(0, w['gap'] - .3) for w in T):.0f} s of dead air; {sum(w.get('filler') == 'hard' for w in T)} um/uh; {len({w['again'] for w in T if 'again' in w})} repeats or false starts.",
           f"A face is there in {len(F)} of {n} seconds; it looks at the lens in {sum(q['lens'] for q in F)} of them. The camera: " + ", ".join(f"{k} {sum(q['camera'] == k for q in d['seconds'])} s" for k in ("stands", "by hand", "moves", "shakes") if any(q["camera"] == k for q in d["seconds"])) + f". Shot changes: {len(d['cuts'])}.", "",
           "SENTENCES (number, from, to: words. A pause over 0.35 s is written (0.6). um = ~um~. A word said louder and longer = *word*. {said again right after} = a repeat or a false start.)"]
    S = {}
    for w in T: S.setdefault(w["n"], []).append(w)
    for k, W_ in S.items():
        t, on = "", False
        for w in W_: ag = "again" in w; t += ("} " if on and not ag else "") + (" {" if ag and not on else " ") + ("*" + w["w"] + "*" if w.get("stress") else "~" + w["w"] + "~" if w.get("filler") else w["w"]) + (f" ({w['gap']:.1f})" if w["gap"] > .35 else ""); on = ag
        out.append(f"[{k}] {clockk(W_[0]['s'])} to {clockk(W_[-1]['e'])}:{t}{'}' if on else ''}")
    out += ["", "SECOND BY SECOND (second | words | sound | face: where, how high in % of the picture, looking | hands | camera | what was seen in a still)"]
    for q in d["seconds"]:
        s = next((x for x in d["stills"] if int(x["t"]) == q["t"] and x.get("said")), None)
        out.append(f"{q['t']} | {q['words'] or '-'} | {q['sound']} | " + (f"{where(q['face'])}, {round((q['face'][3] - q['face'][1]) * 100)}%, {q['looks']}" if q["face"] else "no face") + f" | {'hands ' + where(q['hands']) if q['hands'] else '-'} | {q['camera']}{', SHOT CHANGE' if q['cut'] else ''}{', dark' if q['dark'] else ''}{', blurred' if q['blur'] else ''} | {s['said'] if s else ''}")
    return "\n".join(out) + "\n"
def see(f, out, fast=False, tell=print):
    import time; t0 = time.time(); os.makedirs(out, exist_ok=True); I = probe(f); x = sound(f, 16000) if I["sound"] else np.zeros(16000, np.float32); tell(f"film {I['w']} x {I['h']}, {I['long']:.0f} s"); T = marked(hear(f, x, fast), x); t1 = time.time(); tell(f"{len(T)} words in {t1 - t0:.0f} s"); R = look_through(f, I); t2 = time.time(); tell(f"{len(R)} pictures looked at in {t2 - t1:.0f} s")
    F = main_face(R); C = shaky(R); lev = levels(x, 16000); talk = np.percentile(lev, 90) if len(lev) else -90; sec = []; sh = np.median([q["sharp"] for q in R]) if R else 0
    yaw = [z["yaw"] for z in F if z]; pit = [z["pitch"] for z in F if z]; home = [0., float(np.median(pit)) if pit else 0.]           # a phone's lens is above or beside its screen: up and down is measured from where this person looks most
    for z in F:
        if z: z["lens"] = abs(z["yaw"] - home[0]) < 14 and abs(z["pitch"] - home[1]) < 12
    for s in range(int(math.ceil(I["long"]))):
        ix = [i for i, q in enumerate(R) if s <= q["t"] < s + 1]; l = lev[s * 100:s * 100 + 100]
        if not ix: continue
        G = [F[i] for i in ix if F[i]]; b = [round(float(np.median([g["box"][k] for g in G])), 3) for k in range(4)] if len(G) * 2 >= len(ix) else None; hb = union([h for i in ix for h in R[i].get("hand") or []]); lens = sum(g["lens"] for g in G) * 2 > len(G) if G else False; my, mp_ = (np.median([g["yaw"] for g in G]), np.median([g["pitch"] for g in G]) - home[1]) if G else (0, 0)
        cam = [C[i][0] for i in ix]; m = float(np.median(l)) if len(l) else -90
        sec.append({"t": s, "words": " ".join(w["w"] for w in T if s <= w["s"] < s + 1), "db": round(float(np.percentile(l, 90)), 1) if len(l) else -90, "sound": "silent" if len(l) == 0 or np.percentile(l, 90) < talk - 26 else "loud" if np.percentile(l, 90) > talk + 4 else "quiet" if np.percentile(l, 90) < talk - 12 else "talk" if any(w["s"] < s + 1 and w["e"] > s for w in T) else "sound, no words",
                    "face": b, "lens": bool(lens), "looks": "at the lens" if lens else "away " + ("down" if mp_ > 12 else "up" if mp_ < -12 else "to the right" if my > 0 else "to the left"), "hands": [round(v, 3) for v in hb] if hb else None, "camera": max(set(cam), key=cam.count), "cut": any(R[i].get("cut") for i in ix), "dark": float(np.mean([R[i]["dark"] for i in ix])) < 45, "blur": float(np.median([R[i]["sharp"] for i in ix])) < .3 * sh})
    st, ns = stills(f, I, R, os.path.join(out, "stills"))
    d = {"source": os.path.abspath(f).replace("\\", "/"), "film": I, "words": T, "talk_db": round(float(talk), 1), "home": home, "cuts": [q["t"] for q in R if q.get("cut")], "seconds": sec, "stills": st, "track": {"rate": RATE, "face": [z["box"] if z else None for z in F], "lens": [int(z["lens"]) if z else None for z in F], "mouth": [z["mouth"] if z else None for z in F], "gaze": [[z["yaw"], z["pitch"]] if z else None for z in F], "hand": [union(q.get("hand") or []) for q in R[::5]], "camera": [c[0] for c in C], "jitter": [c[1] for c in C], "moved": [q["moved"] for q in R]}, "took": {"words": round(t1 - t0), "picture": round(t2 - t1)}}
    save(os.path.join(out, "seen.json"), d)
    with open(os.path.join(out, "seen.txt"), "w", encoding="utf-8") as h: h.write(told(d))
    tell(f"{len(st)} stills on {ns} sheets for eyes; done in {time.time() - t0:.0f} s"); return d
def join(files, out):
    """several clips -> one raw film, in the order given, in the size of most of them (one that stands the other way is cut to fit: said in the answer)"""
    I = [probe(f) for f in files]; up = sum(i["h"] >= i["w"] for i in I) * 2 >= len(I); same = [i for i in I if (i["h"] >= i["w"]) == up]; w, h = max(((i["w"], i["h"]) for i in same), key=lambda q: q[0] * q[1]); k = min(1, 1920 / max(w, h)); w, h = int(w * k) // 2 * 2, int(h * k) // 2 * 2; P = []; F = []; a = []
    for n, (f, i) in enumerate(zip(files, I)): a += ["-i", f]; F.append(f"[{n}:v:0]" + ("zscale=t=linear:npl=203,tonemap=mobius,zscale=p=bt709:t=bt709:m=bt709:r=tv,format=yuv420p," if i["hdr"] else "") + f"fps=30,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,format=yuv420p[v{n}];" + (f"[{n}:a:0]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{i['long']}[a{n}];" if i["sound"] else f"anullsrc=r=48000:cl=stereo,atrim=0:{i['long']}[a{n}];")); P.append(f"[v{n}][a{n}]")
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *a, "-filter_complex", "".join(F) + "".join(P) + f"concat=n={len(files)}:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-c:a", "aac", "-b:a", "256k", out], capture_output=True, text=True, **QUIET)
    if r.returncode: raise Wrong("the clips could not be joined: " + r.stderr[-300:])
    t = 0; R = []
    for f, i in zip(files, I): R.append(f"{t:.2f} s: {os.path.basename(f)}" + ("" if (i["h"] >= i["w"]) == up else " (it stands the other way: cut to fit)")); t += i["long"]
    return R
def said(out, text):
    d = load(os.path.join(out, "seen.json"))
    for m in re.finditer(r"^\W*(\d+)\s*\|\s*(.+)$", text, re.M):
        for s in d["stills"]:
            if s["n"] == int(m[1]): s["said"] = m[2].strip()
    save(os.path.join(out, "seen.json"), d)
    with open(os.path.join(out, "seen.txt"), "w", encoding="utf-8") as h: h.write(told(d))
    return sum("said" in s for s in d["stills"]), len(d["stills"])
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--fast"]
    if len(a) > 3 and a[0] == "join": print("\n".join(join(a[2:], a[1])))
    elif len(a) == 3 and a[0] == "said": print("%d of %d stills have words now" % said(a[1], open(a[2], encoding="utf-8").read()))
    elif len(a) == 2: see(a[0], a[1], "--fast" in sys.argv)
    else: print(open(__file__, encoding="utf-8").read().split("\nimport")[0])
