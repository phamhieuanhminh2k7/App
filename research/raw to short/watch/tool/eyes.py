# SEEING WITHOUT WORDS: a video in which nobody (or hardly anybody) speaks -> stretches with a name, by what happens in the picture. All times are seconds of the RAW film.
#   python eyes.py look raw.mp4 OUT [--body | --place] [--stills 60] [--from 0 --to 100]     code only: movement, stillness, blur, shot changes, sound; picks the stills worth looking at -> OUT/stills/sheet N.jpg and ASK.md
#   python eyes.py said OUT said.txt      what whoever looked at the sheets wrote -> OUT/watch.txt (READ THIS) and watch.json: stretches, moments, where the subject is at each second
#   python eyes.py close OUT a b [step]   a finer sheet of one stretch (a still every 0.5 s), to find the exact second in and out -> OUT/close a-b.jpg
#   python eyes.py holds OUT              only for a camera that stands: when the body moves and when it holds still, by code alone
#   python eyes.py hear OUT               only when somebody does speak in it: the words with their seconds -> OUT/words.json (and at the end of watch.txt)
import os, sys, re, json, math, bisect
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"); sys.path.insert(0, KIT)
from core import *
RATE = 5                                                                       # looks a second
DOING = ("nothing", "going", "coming", "looking", "touching", "doing", "holding", "resting", "unclear", "apart", "ready", "position", "tool", "wide", "near", "moving", "turning")
arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
jpg = lambda a, q=86: cv2.imencode(".jpg", a, [cv2.IMWRITE_JPEG_QUALITY, q])[1]
unjpg = lambda b: cv2.imdecode(np.asarray(b, np.uint8), 1)
def smooth(x, n): k = np.ones(n) / n; p = np.pad(np.asarray(x, float), (n // 2, n - 1 - n // 2), "edge"); return np.convolve(p, k, "valid")

def measure(raw, a=0., b=None):
    p = probe(raw); b = min(b or p["long"], p["long"]); up = p["h"] > p["w"]; w = 324 if up else 480; h = round(w * p["h"] / p["w"] / 2) * 2; n = int((b - a) * RATE)
    pics, R, last, lastp = [], [], None, None
    for c in frames(raw, w, h, a, n, RATE, hdr=p["hdr"]):
        g = cv2.cvtColor(cv2.resize(c, (w // 2, h // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); blur = cv2.Laplacian(g, cv2.CV_64F).var() / (g.var() + 20); cam, own, at = 0., 0., None
        if last is not None:
            q = cv2.goodFeaturesToTrack(last, 160, .01, 6); M = None
            if q is not None and len(q) > 8:
                r, ok, _ = cv2.calcOpticalFlowPyrLK(last, g, q, None, winSize=(21, 21), maxLevel=3); ok = ok[:, 0] == 1
                if ok.sum() > 8: M, inl = cv2.estimateAffinePartial2D(q[ok], r[ok], ransacReprojThreshold=2)
            M = M if M is not None else np.float64([[1, 0, 0], [0, 1, 0]]); mid = np.array([g.shape[1] / 2, g.shape[0] / 2, 1]); cam = float(np.hypot(*(M @ mid - mid[:2]))) / g.shape[1] * RATE + abs(math.hypot(M[0, 0], M[1, 0]) - 1) * RATE
            still = np.hypot(*(M @ mid - mid[:2])) < .6; W0 = last if still else cv2.warpAffine(last, M, g.shape[::-1], borderMode=cv2.BORDER_REPLICATE); D = cv2.absdiff(cv2.GaussianBlur(g, (5, 5), 0), cv2.GaussianBlur(W0, (5, 5), 0)) > 14; own = float(D.mean()) * 100
            if D.any(): y, x = np.nonzero(D); at = [round(float(np.median(x)) / g.shape[1], 3), round(float(np.median(y)) / g.shape[0], 3)]
        R.append({"t": round(a + len(R) / RATE, 2), "cam": round(cam, 3), "own": round(own, 2), "sharp": round(float(blur), 4), "at": at}); pics.append(jpg(c)); last = g
    return p, R, pics, b
def changes(R, pics):
    """seconds at which the picture becomes another one: the second before against the second after, in place, movement and stillness"""
    T = np.array([cv2.resize(cv2.cvtColor(unjpg(x), cv2.COLOR_BGR2LAB), (12, 12), interpolation=cv2.INTER_AREA).astype(np.float32).ravel() / 25 for x in pics]); cam, own = np.log1p(np.array([r["cam"] for r in R]) * 8), np.log1p(np.array([r["own"] for r in R])); k = RATE; S = np.zeros(len(R))
    for i in range(k, len(R) - k): S[i] = np.abs(T[i:i + k].mean(0) - T[i - k:i].mean(0)).mean() + .8 * abs(cam[i:i + k].mean() - cam[i - k:i].mean()) + .8 * abs(own[i:i + k].mean() - own[i - k:i].mean())
    peaks = [i for i in range(1, len(S) - 1) if S[i] == S[max(0, i - k):i + k + 1].max() and S[i] > 0]; return S, sorted(peaks, key=lambda i: -S[i])
def pick(R, S, peaks, n, long):
    """which stills are worth looking at: none further apart than `far`, the rest where most changes; always the sharpest picture near the wanted second"""
    N = len(R); far = max(2, int(N / n * 1.7)); got = sorted({min(N - 1, 2), max(0, N - 3)})
    for i in peaks:
        if len(got) >= n * .6: break
        j = min(N - 1, i + 3)
        if all(abs(j - g) >= max(5, far * .35) for g in got): bisect.insort(got, j)
    while len(got) < n:
        gaps = [(b - a, a, b) for a, b in zip(got, got[1:])]; d, a, b = max(gaps)
        if d < 6: break
        bisect.insort(got, (a + b) // 2)
    out = []
    for j in got:
        a, b = max(0, j - 2), min(N, j + 3); k = max(range(a, b), key=lambda i: R[i]["sharp"] - (0 if i not in out else 9)); out.append(k)
    return sorted(set(out))
def grid(pics, names, f, up):
    """stills with their number and a scale of tenths along the edges, so that a place can be named"""
    w = 256 if up else 384; ac = 6 if up else 4; T = []
    for c, n in zip(pics, names):
        c = cv2.resize(c, (w, round(c.shape[0] * w / c.shape[1])), interpolation=cv2.INTER_AREA); h = c.shape[0]; o = np.full((h + 34, w + 26, 3), 255, np.uint8); o[24:24 + h, 20:20 + w] = c
        cv2.putText(o, n, (22, 17), cv2.FONT_HERSHEY_SIMPLEX, .52, (0, 0, 200), 2, cv2.LINE_AA)
        for k in range(1, 10): cv2.putText(o, str(k), (20 + w * k // 10 - 4, h + 33), cv2.FONT_HERSHEY_SIMPLEX, .3, (90, 90, 90), 1, cv2.LINE_AA); cv2.putText(o, str(k), (8, 28 + h * k // 10), cv2.FONT_HERSHEY_SIMPLEX, .3, (90, 90, 90), 1, cv2.LINE_AA)
        T.append(o)
    H_, W_ = T[0].shape[:2]; rows = math.ceil(len(T) / ac); S = np.full((rows * H_, ac * W_, 3), 255, np.uint8)
    for k, t in enumerate(T): S[k // ac * H_:(k // ac + 1) * H_, k % ac * W_:(k % ac + 1) * W_] = t
    jpg(S, 90).tofile(f)
WORDS = {"watch": """word = exactly one of these:
nothing (no subject in it) | going (you see its back, tail or behind: it moves away) | coming (you see its face AND chest, it moves toward the camera) | looking (it stands, sits or lies still and its face is turned to the camera) | touching (a hand touches it, or it gets something) | doing (busy with something: eats, digs, sniffs, plays, works) | resting (sits, lies or stands still, the face not turned to the camera) | unclear (blurred)
Small and far off is still the subject: say going, coming or looking, not nothing. When you cannot tell front from back, it is going.""", "body": """word = exactly one of these:
position (the exercise itself: the weight is carried by the hands or arms, the back round or straight, the head forward over or past the hands; feet may still touch with the toes) | ready (in the starting place: hands set down, but the feet carry the body and the head is behind the hands) | tool (takes, holds up or ties a block, strap or band) | apart (sits, squats or kneels upright and talks or shows something with the arms) | nothing (nobody there) | unclear (blurred)""", "place": """word = exactly one of these (there is no figure in this film: the place itself is the subject; x y h = the one thing the eye goes to, the sun, the wave, the tree):
wide (a far view) | near (one thing close by) | moving (something in it visibly moves by itself: water, smoke, an animal, a person) | turning (the camera swings, nothing can be looked at) | unclear (blurred)
In "what is seen" begin with the place in one or two words (creek, tree crowns, cave), the same words when it is the same place."""}
ASK = """Each still has a red number, then its second. The small figures along its edges are tenths: 0 to 10 from left to right, 0 to 10 from top to bottom.
There is ONE subject: {subject}. Write one line for each still, nothing else:

number | x y h | word | what is seen
for example:  7 | 5.5 4 2.5 | WORD | a dog from behind on a path        and with nothing there:  8 | - | nothing | an empty path

x y = the middle of the subject in tenths (5 5 = the middle of the still), h = how tall it is in tenths of the still's height. No subject to be seen: - in place of the three numbers.
{words}
what is seen: at most 14 words, only what is in THIS still. Words written on the picture: in "quotes".
Look at each still by itself; do not make a story of it."""
def look(raw, out, a, b, n):
    os.makedirs(os.path.join(out, "stills"), exist_ok=True); [os.remove(os.path.join(out, "stills", x)) for x in os.listdir(os.path.join(out, "stills"))]
    p, R, pics, b = measure(raw, a, b); S, peaks = changes(R, pics); n = n or int(clamp((b - a) / 5, 16, 72)); K = pick(R, S, peaks, n, b - a); up = p["h"] > p["w"]; per = 12 if up else 16
    x = sound(raw, 16000); L = levels(x, 16000, 1 / RATE, 1 / RATE) if len(x) else np.full(len(R) + int(a * RATE) + 9, -120.); L = L[int(a * RATE):]
    for i, r in enumerate(R): r["db"] = round(float(L[min(i, len(L) - 1)]), 1); r["change"] = round(float(S[i]), 3)
    for s in range(0, len(K), per): grid([unjpg(pics[k]) for k in K[s:s + per]], [f"{s + i + 1}   {R[k]['t']:.1f} s" for i, k in enumerate(K[s:s + per])], os.path.join(out, "stills", f"sheet {s // per + 1}.jpg"), up)
    with open(os.path.join(out, "stills", "ASK.md"), "w", encoding="utf-8") as h: h.write(ASK.replace("{words}", WORDS["body" if "--body" in sys.argv else "place" if "--place" in sys.argv else "watch"]))
    np.savez_compressed(os.path.join(out, "pics.npz"), **{str(i): np.asarray(x).ravel() for i, x in enumerate(pics)})
    cuts = [R[i]["t"] for i in peaks if S[i] > 1.2 and R[i]["own"] > 25 and R[i]["own"] > 2.5 * np.median([r["own"] for r in R[max(0, i - 5):i + 6]])]
    d = {"raw": os.path.abspath(raw).replace("\\", "/"), **p, "from": a, "until": b, "R": R, "peaks": [R[i]["t"] for i in peaks], "stills": [R[k]["t"] for k in K], "cuts": sorted(cuts), "stands": bool(np.median([r["cam"] for r in R]) < .012)}; save(os.path.join(out, "code.json"), d)
    kb = sum(os.path.getsize(os.path.join(out, "stills", x)) for x in os.listdir(os.path.join(out, "stills"))) // 1024
    print(f"DONE {b - a:.0f} s looked at {len(R)} times; {len(K)} stills on {math.ceil(len(K) / per)} sheets ({kb} KB); the camera {'stands' if d['stands'] else 'moves'}; sound middle {np.median([r['db'] for r in R]):.0f} dB, loudest {max(r['db'] for r in R):.0f}")
class Pics:
    def __init__(s, out): s.z = np.load(os.path.join(out, "pics.npz"))
    def __getitem__(s, i): return unjpg(s.z[str(i)])
def lines(t):
    """a line for each still, however the eyes set their strokes: the first number is the still, the last three numbers before the word are its place; no word and no place = nothing there"""
    out = {}
    for l in t.splitlines():
        F = [x.strip() for x in l.strip(" -*|").split("|")]
        if len(F) < 3 or not re.fullmatch(r"\d+", F[0]): continue
        j = next((i for i, x in enumerate(F[1:], 1) if x.lower().strip(" .*") in DOING), None); v = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", " ".join(F[1:j if j else 2]))][-3:]
        out[int(F[0])] = {"at": [round(clamp(q / 10), 3) for q in v] if len(v) == 3 else None, "do": F[j].lower().strip(" .*") if j else "nothing" if len(v) < 3 and "-" in F[1:3] else "unclear", "what": " | ".join(F[j + 1:] if j else F[-1:]).strip()}
    return out
def follow(out, d, Q):
    """the subject between two stills: its colours, learned where the eyes saw it, looked for again in the pictures between. -> for each look [x, y, h, sure] or None"""
    P, R, W0 = Pics(out), d["R"], [None] * len(d["R"]); t0 = d["from"]; idx = {n: round((d["stills"][n - 1] - t0) * RATE) for n in Q if 0 < n <= len(d["stills"])}; N = sorted(idx)
    hs = lambda c: cv2.cvtColor(cv2.GaussianBlur(c, (5, 5), 0), cv2.COLOR_BGR2LAB)
    def model(n):
        x, y, h = Q[n]["at"]; c = hs(P[idx[n]]); Hh, Ww = c.shape[:2]; r = max(5, h * Hh * .3); m = np.zeros((Hh, Ww), np.uint8); cv2.circle(m, (int(x * Ww), int(y * Hh)), int(r), 255, -1); far = np.full((Hh, Ww), 255, np.uint8); cv2.circle(far, (int(x * Ww), int(y * Hh)), int(r * 2.6), 0, -1)
        f = lambda k: cv2.GaussianBlur(cv2.calcHist([c], [0, 1, 2], k, [8, 24, 24], [0, 256, 80, 200, 80, 200]), (3, 3), 0); a, b = f(m), f(far); a, b = a / (a.sum() + 1e-6), b / (b.sum() + 1e-6); return a / (a + b * 3 + 1e-5)
    for n in N:
        if Q[n]["at"]: W0[idx[n]] = [*Q[n]["at"], 1.]
    for a, b in zip(N, N[1:]):
        if not Q[a]["at"] or not Q[b]["at"]: continue
        ma, mb, pa, pb = model(a), model(b), Q[a]["at"], Q[b]["at"]; prev = pa
        for i in range(idx[a] + 1, idx[b]):
            u = (i - idx[a]) / (idx[b] - idx[a]); c = hs(P[i]); Hh, Ww = c.shape[:2]; q = np.stack([np.clip(c[..., 0] // 32, 0, 7), np.clip((c[..., 1].astype(int) - 80) // 5, 0, 23), np.clip((c[..., 2].astype(int) - 80) // 5, 0, 23)], -1)
            B = ma[q[..., 0], q[..., 1], q[..., 2]] * (1 - u) + mb[q[..., 0], q[..., 1], q[..., 2]] * u; hh = pa[2] * (1 - u) + pb[2] * u; gx, gy = [prev[k] * .7 + (pa[k] * (1 - u) + pb[k] * u) * .3 for k in (0, 1)]; Y, X = np.mgrid[0:Hh, 0:Ww]; reach = max(.14, hh * .6)
            B = cv2.blur(B, (max(3, int(hh * Hh * .25) | 1),) * 2) * np.exp(-(((X / Ww - gx) / reach) ** 2 + ((Y / Hh - gy) / reach) ** 2) / 2); k = int(B.argmax()); y, x = divmod(k, Ww); s = float(B.max()); m = B > s * .6; x, y = (float((X * B * m).sum() / (B * m).sum()), float((Y * B * m).sum() / (B * m).sum())) if s > 0 else (gx * Ww, gy * Hh)
            prev = [x / Ww, y / Hh]; W0[i] = [round(prev[0], 3), round(prev[1], 3), round(hh, 3), round(min(1, s * 1.6), 2)]
    return W0
def named(out, d, Q, idx):
    """a camera that stands: the eyes name positions, the code says when. Each look gets the name of the still that resembles it most, the empty room taken away"""
    P, N = Pics(out), len(d["R"]); sm = lambda c: cv2.GaussianBlur(cv2.resize(c, (64, 36) if c.shape[1] > c.shape[0] else (36, 64), interpolation=cv2.INTER_AREA), (3, 3), 0).astype(np.float32); T = np.stack([sm(P[i]) for i in range(N)]); room = np.median(T[::5], 0); F = np.abs(T - room).max(-1); F = np.where(F > 14, 1., 0.) * .6 + np.minimum(F, 90) / 90 * .4; F = F.reshape(N, -1); F /= np.linalg.norm(F, axis=1, keepdims=True) + 1e-6
    S = [n for n in sorted(Q) if Q[n]["do"] != "unclear"]; C = F @ F[[idx[n] for n in S]].T; K = sorted({Q[n]["do"] for n in S}); V = np.stack([np.sort(C[:, [i for i, n in enumerate(S) if Q[n]["do"] == k]], 1)[:, -2:].mean(1) for k in K], 1); V = np.stack([smooth(V[:, j], 5) for j in range(len(K))], 1); near = C.argmax(1); return [K[j] for j in V.argmax(1)], [S[j] for j in near]
def far(at): return "not in the picture" if not at else "fills the picture" if at[2] >= .6 else "large" if at[2] >= .35 else "middling" if at[2] >= .18 else "small, far off"
def side(at): return "" if not at else ("left" if at[0] < .36 else "right" if at[0] > .64 else "middle") + (", high" if at[1] < .3 else ", low" if at[1] > .7 else "")
def said(out, txt):
    d = load(os.path.join(out, "code.json"))
    with open(txt, encoding="utf-8") as h: Q = lines(h.read())
    miss = [n for n in range(1, len(d["stills"]) + 1) if n not in Q]
    if len(miss) > len(d["stills"]) * .1: raise Wrong(f"no line for the stills {miss}")
    dim = [n for n in Q if Q[n]["do"] == "unclear"]
    if len(dim) > max(4, len(Q) * .35): raise Wrong(f"{len(dim)} of {len(Q)} stills have no word of the form (or are all called unclear): {dim[:20]}; look at the form and at the lines once more")
    R, t0 = d["R"], d["from"]; w0 = follow(out, d, Q); db = np.array([r["db"] for r in R]); mid = float(np.median(db)); peaks = [round((p - t0) * RATE) for p in d["peaks"]]; ch = np.array([r["change"] for r in R]); N = sorted(Q); st, cur = [], None
    at = lambda n: round((d["stills"][n - 1] - t0) * RATE)
    for n in N:                                                                # equal words side by side make one stretch; its edge is where the picture changes most between the two stills
        q = Q[n]; key = (q["do"], " ".join(re.findall(r"\w+", q["what"].lower())[:1]) if q["do"] in ("wide", "near", "moving") else far(q["at"]) if q["do"] != "nothing" else "")
        if cur and cur["key"] == key: cur["n"].append(n); continue
        if cur: a, b = at(cur["n"][-1]) + 1, at(n); e = a + int(ch[a:b + 1].argmax()) if b > a else b; cur["b"] = e
        cur = {"key": key, "a": cur["b"] if cur else 0, "b": len(R), "n": [n]}; st.append(cur)
    if d["stands"]:
        K_, near = named(out, d, Q, {n: at(n) for n in N}); st = []
        for i, k in enumerate(K_):
            if st and st[-1]["key"][0] == k: st[-1]["b"] = i + 1
            else: st.append({"key": (k, ""), "a": i, "b": i + 1})
        while len(st) > 1 and (w := min(range(len(st)), key=lambda j: st[j]["b"] - st[j]["a"])) is not None and st[w]["b"] - st[w]["a"] < 4:      # nothing under 0.8 s is a stretch: the longer neighbour takes it
            j = w - 1 if w and (w == len(st) - 1 or st[w - 1]["b"] - st[w - 1]["a"] >= st[w + 1]["b"] - st[w + 1]["a"]) else w + 1; st[j]["a"], st[j]["b"] = min(st[j]["a"], st[w]["a"]), max(st[j]["b"], st[w]["b"]); del st[w]
            st = [x for i, x in enumerate(st) if not (i and st[i - 1]["key"][0] == x["key"][0] and not st[i - 1].update(b=x["b"]))]
        for x in st: inside = [n for n in N if x["a"] <= at(n) < x["b"]]; L_ = near[x["a"]:x["b"]]; x["n"] = inside or [max(set(L_), key=L_.count)]; x["like"] = not inside
    out_, T = [], []
    for k, s in enumerate(st, 1):
        r = R[s["a"]:max(s["b"], s["a"] + 1)]; ats = [Q[n]["at"] for n in s["n"] if Q[n]["at"]]; m = [float(np.median([a[i] for a in ats])) for i in range(3)] if ats else None; cam, own, l = np.median([x["cam"] for x in r]), np.median([x["own"] for x in r]), np.median([x["db"] for x in r]); loud = max(x["db"] for x in r)
        o = {"n": k, "from": R[s["a"]]["t"], "to": round(t0 + s["b"] / RATE, 2), "do": s["key"][0], "size": far(m) if s["key"][0] != "nothing" else "", "side": side(m), "what": [("like still %d: " % n if s.get("like") else "") + Q[n]["what"] for n in s["n"]], "stills": s["n"], "camera": "stands" if cam < .012 else "calm" if cam < .12 else "walks" if cam < .5 else "wild", "own": round(float(own), 1), "db": round(float(l), 1), "loud": round(float(loud), 1), "burnt": sorted({x for n in s["n"] for x in re.findall(r'"([^"]+)"', Q[n]["what"])})}; out_.append(o)
        T.append(f"{o['from']:6.1f} - {o['to']:6.1f} ({o['to'] - o['from']:4.1f} s) | {o['do']:8} | {o['size']}{', ' + o['side'] if o['side'] else ''} | camera {o['camera']} | sound {'loud' if l > mid + 6 else 'quiet' if l < mid - 6 else 'as usual'}{f', a peak at {max(r, key=lambda x: x[chr(100) + chr(98)])[chr(116)]:.1f}' if loud > l + 12 else ''} | " + " / ".join(dict.fromkeys(o["what"])))
    save(os.path.join(out, "watch.json"), {**{k: v for k, v in d.items() if k != "R"}, "rate": RATE, "where": w0, "stretches": out_, "db": [r["db"] for r in R], "own": [r["own"] for r in R], "cam": [r["cam"] for r in R], "missing": miss})
    H_ = [h for h in holds(d)] if d["stands"] else []; head = f"WITHOUT WORDS: {os.path.basename(d['raw'])[:8]}, {d['w']}x{d['h']}, looked at {t0:.0f} to {d['until']:.0f} s; {len(N)} stills seen by eyes{', not said: ' + str(miss) if miss else ''}; the camera {'stands' if d['stands'] else 'moves'}; the place's sound {mid:.0f} dB\nseconds | what the subject does | how large, where | camera | sound | what the stills showed\n"
    t = head + "\n".join(T) + ("\n\nBY CODE, the camera stands: when the body holds still\n" + "\n".join(f"{a:6.1f} - {b:6.1f} still for {b - a:.1f} s" for a, b in H_) if H_ else "") + "\n"
    wf = os.path.join(out, "words.json"); W_ = load(wf) if os.path.isfile(wf) else []; t += "\nWHAT IS SPOKEN (heard by a machine)\n" + spoken(W_) + "\n" if W_ else ""
    with open(os.path.join(out, "watch.txt"), "w", encoding="utf-8") as h: h.write(t)
    print(t if "--print" in sys.argv else f"DONE {len(out_)} stretches -> {out}/watch.txt")
def holds(d, least=1.2):
    """a camera that stands: stretches in which hardly anything in the picture moves, however the noise of this film lies"""
    own = smooth([r["own"] for r in d["R"]], 3); quiet = float(np.percentile(own, 12)); lim = max(quiet * 2.2, quiet + .25); H_, a = [], None
    for i, v in enumerate(list(own) + [99]):
        if v <= lim and a is None: a = i
        if v > lim and a is not None:
            if (i - a) / RATE >= least: H_.append((d["R"][a]["t"], round(d["from"] + i / RATE, 1)))
            a = None
    return H_
def hear(out):
    sys.path.append(os.path.join(APP, "engine")); import see; d = load(os.path.join(out, "code.json")); T = see.hear(d["raw"], sound(d["raw"], 16000)); save(os.path.join(out, "words.json"), T); print("DONE", len(T), "words"); print(spoken(T))
def spoken(T):
    G = []
    for w in T:
        if G and w["s"] - G[-1][-1]["e"] < .7: G[-1].append(w)
        else: G.append([w])
    return "\n".join(f"{g[0]['s']:6.1f} - {g[-1]['e']:6.1f} | " + " ".join(w["w"] for w in g) for g in G)
def close(out, a, b, step=.5):
    d = load(os.path.join(out, "code.json")); P = Pics(out); t0 = d["from"]; I = [round((a + k * step - t0) * RATE) for k in range(int((b - a) / step) + 1)]; I = [i for i in I if 0 <= i < len(d["R"])]
    if len(I) > 48: raise Wrong(f"that would be {len(I)} stills: at most 48 on one sheet")
    f = os.path.join(out, f"close {a:g}-{b:g}.jpg"); grid([P[i] for i in I], [f"{d['R'][i]['t']:.1f} s" for i in I], f, d["h"] > d["w"]); print("DONE", len(I), "stills ->", f)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); v = sys.argv[1:]
    try:
        if v[0] == "look": look(v[1], v[2], float(arg("--from", 0)), float(arg("--to", 0)) or None, int(arg("--stills", 0)))
        elif v[0] == "said": said(v[1], v[2])
        elif v[0] == "close": close(v[1], float(v[2]), float(v[3]), float(v[4]) if len(v) > 4 and v[4][0] != "-" else .5)
        elif v[0] == "hear": hear(v[1])
        elif v[0] == "holds": [print(f"{a:.1f} - {b:.1f}  {b - a:.1f} s") for a, b in holds(load(os.path.join(v[1], "code.json")))]
    except (Wrong, IndexError, OSError) as e: print("WRONG:", str(e) or "see the first lines of eyes.py"); sys.exit(1)
