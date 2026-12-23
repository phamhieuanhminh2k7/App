# WORDS AS A PART: words that take a few PLACES in somebody else's finished picture, on that video's own voice. Built on kinetic.py (words on screen), which draws the words.
#   python "<this file>" free   base.mp4 times.json                                   for whoever allocates: where the main picture waits, where it is calm
#   python "<this file>" ground base.mp4 times.json places.json out_folder            measures each place: seconds, words, colours of the picture there, where it is calm; a sheet
#   python "<this file>" check  base.mp4 times.json places.json words.json work        what is wrong with the Words agent's answer (no film needed)
#   python "<this file>" look   base.mp4 times.json places.json words.json work        a sheet for each place: the picture before, every new word, the picture after
#   python "<this file>" join   base.mp4 times.json places.json words.json work out.mp4   the base with the words in it, the log of places, the list of hits
#   python "<this file>" sound  film.mp4 request.json sounds_folder out.mp4             places and levels the owner's own sounds (it never makes one), and measures
#   python "<this file>" pairs  old.mp4 new.mp4 out.png                                 old above new, a picture every two seconds
# places.json (from whoever allocates): {"places": [{"id": "w1", "line": 1, "from": "They were", "to": "even close", "how": "insert", "why": "..."}]}
#   insert = the words are the whole picture for that time; over = the words lie on the picture, in "zone" [x0, y0, x1, y1] (left out: the calmest box, measured)
# words.json (from the Words agent): {"look": {...}, "places": [{"id": "w1", "screens": [...], "sounds": {"close": "..."}}]}: the screens are those of kinetic's card
# The base film is never changed outside a place; its sound is copied untouched.
import json, math, os, re, subprocess, sys, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); WS = os.path.join(APP, "research", "kinds by skill", "words on screen", "tool")
WS in sys.path or sys.path.append(WS)
import kinetic as Q
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = Q.W, Q.H, Q.FPS; QUIET = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}
SHARE, MANY, SHORT, LONG = .35, 6, 0.9, 5.0                                    # inserts take at most this share of a film; places; seconds of one place
class Wrong(Exception): pass
plain = Q.plain
def load(f):
    with open(f, encoding="utf-8") as h: return json.load(h)

# ---------- words, places ----------
def times_of(d):
    """word times in any form this app has -> [{w, s, e, line}]"""
    if d.get("lines"): return [{"w": w["w"], "s": w["s"], "e": w["e"], "line": i} for i, l in enumerate(d["lines"], 1) for w in l["words"]]
    out, n = [], 1
    for w in d["words"]: out.append({"w": w["w"], "s": w["s"], "e": w["e"], "line": n}); n += bool(re.search(r"[.!?]\W*$", w["w"]))
    return out
def heard(video, T):
    """word times corrected by the silences of the film's own sound: a listening machine lets a word after a pause begin in the pause (up to 1.5 s early), and then one small word stands alone in an empty picture"""
    import importlib as I; V = os.path.join(os.path.dirname(WS), "voice"); V in sys.path or sys.path.append(V); M = I.import_module("make_voice"); x = samples(video)
    if not len(x) or np.abs(x).max() < 1e-4: return T
    S = M.silences(x.mean(1), SR); out = M.true_times(T, S)
    for k in range(1, len(out)):                                              # the first scrap of a word may be the tail of the one before: then the word begins after the silence that follows at once
        w = out[k]; nxt = out[k + 1]["s"] if k + 1 < len(out) else 1e9
        for u, v in S:
            if not (v - u >= .2 and (u - .12 <= w["s"] < v or u - .12 <= T[k]["s"] < v) and v <= nxt + .12): continue
            if nxt - v < .15 and not re.search(r"[.,!?;:]\W*$", T[k - 1]["w"]): w["s"], w["e"] = max(out[k - 1]["s"] + .04, u - .16), u      # no sign before it: it was the last word before the silence
            else: out[k - 1]["e"] = max(out[k - 1]["e"], u); w["s"] = min(v, nxt - .06); w["e"] = max(w["e"], w["s"] + .06)
    for k, (w, was) in enumerate(zip(out, T)):                                 # a correction that would put a word before the one in front of it, or after the next one, is not taken; the others are
        if k and w["s"] <= out[k - 1]["s"] or k + 1 < len(T) and w["s"] >= max(T[k + 1]["s"], out[k + 1]["s"]): w["s"] = max(was["s"], out[k - 1]["s"] + .04 if k else 0); w["e"] = max(was["e"], w["s"] + .05)
    return [{**w, "s": round(w["s"], 3), "e": round(w["e"], 3)} for w in out]
def find(T, words, start=0, line=None):
    q = [plain(x) for x in str(words).split() if plain(x)]
    if not q: return None
    return next((i for i in range(start, len(T) - len(q) + 1) if (line is None or T[i]["line"] == line) and [plain(x["w"]) for x in T[i:i + len(q)]] == q), None)
def places_of(P, T, end):
    """the allocator's places as frames and words -> (places, what is wrong)"""
    out, bad = [], []; L = P.get("places")
    if not isinstance(L, list) or not L: return [], ["there is no list \"places\""]
    for p in L:
        i = p.get("id") or f"w{len(out) + 1}"; a = find(T, p.get("from", ""), 0, p.get("line")); q = len([x for x in str(p.get("to", "")).split() if plain(x)])
        if a is None: bad.append(f"{i}: the words \"{p.get('from')}\" do not begin anywhere in line {p.get('line')}"); continue
        b = find(T, p.get("to", ""), a)
        if b is None or b + q - 1 - a > 16: bad.append(f"{i}: the words \"{p.get('to')}\" do not follow within 16 words"); continue
        b += q - 1; how = p.get("how", "insert")
        if how not in ("insert", "over"): bad.append(f"{i}: how is \"insert\" or \"over\""); continue
        f0 = max(0, round(T[a]["s"] * FPS) - 3); f0 = 0 if a == 0 and f0 < 18 else f0; nxt = round(T[b + 1]["s"] * FPS) - 2 if b + 1 < len(T) else end; f1 = min(nxt, round(T[b]["e"] * FPS) + 45, end) if b + 1 < len(T) else end
        out.append({"id": i, "how": how, "f0": f0, "f1": f1, "a": a, "b": b, "words": T[a:b + 1], "why": p.get("why", ""), "zone": p.get("zone"), "line": T[a]["line"]})
        s = (f1 - f0) / FPS
        if s < SHORT: bad.append(f"{i}: only {s:.1f} s long; at least {SHORT}. Take more words, or a place before a silence")
        if s > LONG: bad.append(f"{i}: {s:.1f} s long; at most {LONG}. Take fewer words")
    out.sort(key=lambda p: p["f0"])
    for p, q in zip(out, out[1:]):
        if q["a"] <= p["b"]: bad.append(f"{p['id']} and {q['id']} want the same words")
        elif p["how"] == q["how"] == "insert" and q["f0"] - p["f1"] < 45: bad.append(f"{p['id']} and {q['id']}: less than 1.5 s of the main picture between two inserts: it only flashes up")
    t = sum(p["f1"] - p["f0"] for p in out if p["how"] == "insert") / max(1, end)
    if t > SHARE: bad.append(f"the inserts take {t:.0%} of the film; at most {SHARE:.0%}, or the main picture is no longer the main picture")
    if len(out) > MANY: bad.append(f"{len(out)} places; at most {MANY}")
    return out, bad

# ---------- the base film ----------
def frames_of(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration", "-of", "json", video], capture_output=True, text=True, **QUIET); s = json.loads(r.stdout)["streams"][0]
    if (s["width"], s["height"]) != (W, H) or s["r_frame_rate"] != "30/1": raise Wrong(f"the base film is {s['width']} x {s['height']}, {s['r_frame_rate']}; this tool takes {W} x {H} at 30")
    return int(s.get("nb_frames") or round(float(s["duration"]) * FPS))
def colours_of(video):
    """how the base writes its colours: the new film writes them the same way, or every cream turns a little green (seen in the first combined film)"""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=color_space", "-of", "csv=p=0", video], capture_output=True, text=True, **QUIET); m = "bt709" if "709" in r.stdout else "bt601"
    return ["-vf", f"scale=out_color_matrix={m}:out_range=tv", *(["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"] if m == "bt709" else [])]
def read(video, f0=0, n=None, w=W, h=H):
    """pictures of a film, one after another. Cut by picture number, not by second: seeking by seconds lands a picture off"""
    cut = f"trim=start_frame={f0}" + (f":end_frame={f0 + n}" if n else "") + ",setpts=PTS-STARTPTS"; p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"{cut},scale={w}:{h}:flags=area" if (w, h) != (W, H) else cut, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, **QUIET); size = w * h * 3
    try:
        while len(b := p.stdout.read(size)) == size: yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    finally: p.kill(); p.stdout.close(); p.wait()
def some(video, want, w=W, h=H):
    """the pictures with these numbers -> {number: picture}"""
    want = sorted(set(want)); e = "+".join(f"eq(n,{n})" for n in want); r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"select='{e}',scale={w}:{h}:flags=area", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, **QUIET); a = np.frombuffer(r.stdout, np.uint8); k = w * h * 3
    if len(a) != k * len(want): raise Wrong(f"the pictures {want} could not all be read from the film: " + r.stderr.decode("utf-8", "replace")[-200:])
    return {n: a[i * k:(i + 1) * k].reshape(h, w, 3) for i, n in enumerate(want)}
def calm_box(small, least=(330, 170)):
    """the largest box in which the picture neither has edges nor moves during the place -> [x0, y0, x1, y1] in points, share of the picture"""
    a = np.stack([s.astype(np.float32) for s in small]); k = W / a.shape[2]; g = a.mean(3); edge = np.zeros(g.shape[1:], bool)
    for f in g[:: max(1, len(g) // 12)]: gy, gx = np.gradient(f); edge |= np.hypot(gx, gy) > 7
    edge |= np.ptp(g, 0) > 16; edge = np.asarray(Image.fromarray(edge).filter(ImageFilter.MaxFilter(3))) if edge.any() else edge
    edge = edge.copy(); edge[:int(120 / k)] = edge[int(1400 / k):] = True; edge[:, :int(50 / k)] = edge[:, int(1000 / k):] = True; best = (0, None); high = np.zeros(edge.shape[1], int)
    for y in range(edge.shape[0]):
        high = np.where(edge[y], 0, high + 1); st = []
        for x in range(len(high) + 1):
            v, s = (high[x] if x < len(high) else 0), x
            while st and st[-1][1] >= v:
                s, hh = st.pop(); wd = x - s
                if wd * k >= least[0] and hh * k >= least[1] and wd * hh > best[0]: best = (wd * hh, [s * k, (y - hh + 1) * k, x * k, (y + 1) * k])
            st.append((s, v))
    return ([round(v) for v in best[1]], best[0] / edge.size) if best[1] else (None, 0)
hexa = lambda c: "#" + "".join(f"{int(round(v)):02X}" for v in c)
def main_colours(a, n=4):
    im = Image.fromarray(a).resize((90, 160), Image.BOX).quantize(n + 3, kmeans=2); P = im.getpalette(); return [(hexa(P[3 * i:3 * i + 3]), c / 14400) for c, i in sorted(im.getcolors(), reverse=True)[:n] if c / 14400 > .015]
def settled(video, f):
    """an insert ends just when the main picture changes? Then it stays until the new picture stands (at most half a second): else the old one flashes up for a moment"""
    S = [a.astype(int) for a in read(video, f, 16, 90, 160)]; d = [float(np.abs(b - a).mean()) for a, b in zip(S, S[1:])]
    if len(S) < 16 or float((np.abs(S[-1] - S[0]).max(2) > 24).mean()) < .4: return 0      # not a new picture but something that happens in it: that must be seen
    return next((i for i in range(1, 15) if float(np.abs(S[i] - S[-1]).mean()) < 6 or (max(d[:i]) > 4 and max(d[i:i + 3]) < 1.2)), 14)
def spans(T, longest=2.6):
    """the voice in stretches of one breath: they end at a sign or a silence -> [(first word, last word)]"""
    out, a = [], 0
    for i, w in enumerate(T):
        gap = T[i + 1]["s"] - w["e"] if i + 1 < len(T) else 9
        if re.search(r"[.!?;:]\W*$", w["w"]) or i + 1 == len(T) or T[i + 1]["line"] != w["line"] or (re.search(r",\W*$", w["w"]) and w["e"] - T[a]["s"] > .8) or (gap > .3 and w["e"] - T[a]["s"] > .8): out.append((a, i)); a = i + 1
    return out
def free(video, T):
    """for whoever allocates: at every breath of the voice, what the main picture does by measure -> rows"""
    end = frames_of(video); S = [f.copy() for f in read(video, 0, None, 180, 320)]; rows = []; cut = int(1240 / 6)
    for a, b in spans(T):
        f0, f1 = max(0, round(T[a]["s"] * FPS) - 3), (round(T[b + 1]["s"] * FPS) - 2 if b + 1 < len(T) else end); X = S[f0:f1]; g = [x[:cut].astype(int) for x in X]; m = [float(np.abs(q - p).mean()) for p, q in zip(g, g[1:])] or [0]; still = best = 0
        for v in m: still = still + 1 if v < .35 else 0; best = max(best, still)
        box, _ = calm_box(X); rows.append({"line": T[a]["line"], "words": " ".join(w["w"] for w in T[a:b + 1]), "from": round(f0 / FPS, 1), "to": round(f1 / FPS, 1), "still": round(best / FPS, 1), "moves": round(float(np.mean(m)), 2), "calm": box, "silence": round((T[b + 1]["s"] if b + 1 < len(T) else end / FPS) - T[b]["e"], 1)})
    return rows
def free_text(R): return "\n".join(f"line {r['line']}, {r['from']:.1f} to {r['to']:.1f} s: \"{r['words']}\" | silence after it {r['silence']:.1f} s | the picture stands still for {r['still']:.1f} s" + (" (IT WAITS)" if r["still"] >= 1.2 else "") + (f" | calm box {r['calm'][2] - r['calm'][0]} x {r['calm'][3] - r['calm'][1]}" if r["calm"] else " | no calm box: nothing can lie over it") for r in R)
def ground(video, T, P, out):
    """what the Words agent has to know about each place, measured on the finished base"""
    end = frames_of(video); L, bad = places_of(P, T, end); os.makedirs(out, exist_ok=True); rows, S = [], []
    for p in L:
        if p["how"] == "insert" and p["f1"] < end - 20: p["f1"] += settled(video, p["f1"])
        small = [f.copy() for f in read(video, p["f0"], p["f1"] - p["f0"], 180, 320)]; box, share = calm_box(small); p["calm"] = box; p["moves"] = round(float(np.mean([np.abs(a.astype(int) - b).mean() for a, b in zip(small, small[1:])] or [0])), 2)
        mid = small[len(small) // 2]; p["colours"] = [c for c, _ in main_colours(mid)]
        if p["how"] == "over":
            z = p["zone"] = p["zone"] or box
            if not z: bad.append(f"{p['id']}: nothing may lie over the picture there: it has no calm box of 330 x 170. Make it an insert, or take other words"); continue
            k = 180 / W; x0, y0, x1, y1 = [int(v * k) for v in z]; q = mid[y0:max(y0 + 1, y1), x0:max(x0 + 1, x1)].reshape(-1, 3); p["under"] = hexa(np.median(q, 0)); p["busy"] = round(float(q.astype(float).std(0).mean()), 1)
        N = [max(0, p["f0"] - 2), p["f0"], (p["f0"] + p["f1"]) // 2, p["f1"] - 1, min(end - 1, p["f1"] + 8)]; S.append((p, some(video, N, 270, 480), N))
    im = Image.new("RGB", (5 * 276, max(1, len(S)) * 514), (120, 120, 120)); d = ImageDraw.Draw(im); f = ImageFont.truetype("arialbd.ttf", 18)
    for r, (p, F, N) in enumerate(S):
        d.text((6, r * 514 + 4), f"{p['id']} {p['how']}: " + " ".join(w["w"] for w in p["words"]), font=f, fill=(255, 255, 255))
        for c, n in enumerate(N):
            im.paste(Image.fromarray(F[n]), (c * 276, r * 514 + 28)); d.text((c * 276 + 6, r * 514 + 32), ["before", "begins", "middle", "last", "after"][c] + f" {n / FPS:.1f}", font=f, fill=(255, 230, 0), stroke_width=3, stroke_fill=(0, 0, 0))
            z = p.get("zone")
            if z and p["how"] == "over" and 0 < c < 4: d.rectangle([c * 276 + z[0] / 4, r * 514 + 28 + z[1] / 4, c * 276 + z[2] / 4, r * 514 + 28 + z[3] / 4], outline=(255, 0, 255), width=3)
    im.save(os.path.join(out, "ground.png")); return L, bad
def told(L, T):
    """the ground in words, for an agent that sees nothing"""
    out = []
    for p in L:
        g = lambda i: T[i + 1]["s"] - T[i]["e"] if i + 1 < len(T) else 9; t = p["f0"] / FPS
        ws = " ".join(f"{w['w']}({w['s'] - t:.1f})" + (f" <silence {g(p['a'] + i):.1f}>" if g(p["a"] + i) > .25 else "") for i, w in enumerate(p["words"]))
        out.append(f"PLACE {p['id']}, {p['how']}, {t:.1f} to {p['f1'] / FPS:.1f} s, {(p['f1'] - p['f0']) / FPS:.1f} s long. Why: {p['why']}\n  its words (second inside the place): {ws}\n  before it the voice says: {' '.join(w['w'] for w in T[max(0, p['a'] - 6):p['a']]) or '(nothing: the film begins)'}; after it: {' '.join(w['w'] for w in T[p['b'] + 1:p['b'] + 7]) or '(nothing: the film ends)'}\n  the main picture there: colours, the largest first: {', '.join(p.get('colours', []))}"
                   + (f"\n  the words may lie in the box {p['zone']} (x0, y0, x1, y1), {p['zone'][2] - p['zone'][0]} wide and {p['zone'][3] - p['zone'][1]} high; the colour under it is {p['under']}" if p["how"] == "over" and p.get("zone") else ""))
    return "\n".join(out)

# ---------- the Words agent's answer ----------
def scores(D, L, T, work):
    """one kinetic score a place, in files -> {id: file}. An insert shows every word of its place; an over may leave words out (the video's own subtitles have them)"""
    os.makedirs(work, exist_ok=True); X = {str(p.get("id")): p for p in D.get("places", []) if isinstance(p, dict)}; bad = []; out = {}
    if set(X) - {p["id"] for p in L}: bad.append("no such place: " + ", ".join(sorted(set(X) - {p["id"] for p in L})))
    for k in D:
        if k not in ("look", "places", "note"): bad.append(f"there is no '{k}' beside look and places")
    for p in L:
        x = X.get(p["id"])
        if not x: bad.append(f"{p['id']}: nothing was written for this place"); continue
        if not isinstance(x.get("screens"), list) or not x["screens"]: bad.append(f"{p['id']}: \"screens\" is missing"); continue
        W_ = [{**w, "s": max(0, w["s"] - p["f0"] / FPS), "e": max(.05, w["e"] - p["f0"] / FPS)} for w in p["words"]]; look = json.loads(json.dumps({**D.get("look", {}), **x.get("look", {})})); S = json.loads(json.dumps(x["screens"]))
        if any(isinstance(s, dict) and s.get("paint") and s["paint"] in ("code",) for s in S): bad.append(f"{p['id']}: no code"); continue
        if p["how"] == "insert" and len(W_) > 2 and W_[1]["s"] - W_[0]["s"] <= .45: W_[1]["s"] = W_[0]["s"] + 1 / FPS      # the first two words come together: a lone "So" in an empty picture is a hole
        if p["how"] == "over":
            said = [re.sub(r"[\[\]{}*]", "", t).partition("=")[0] for s in S for ln in s.get("lines", []) for t in (ln if isinstance(ln, str) else ln.get("say") or "").split() if not t.startswith("[")]; said = [t for t in said if plain(t)]; keep, i = [], 0
            for t in said:
                j = next((j for j in range(i, len(W_)) if plain(W_[j]["w"]) == plain(t)), None)
                if j is None: bad.append(f"{p['id']}: '{t}' is not said there, or not in this order"); break
                keep.append(W_[j]); i = j + 1
            else: W_ = keep
            if not W_: continue
            C = look.setdefault("colours", {}); C["under_"] = p["under"]; look["ground"] = "under_"; look["zone"] = p["zone"]; look["blur"] = False
            if "text" not in look: look["text"] = "paper"
            for s in S:
                if s.get("ground") or (s.get("enter") or "clear") not in ("clear", "cut"): bad.append(f"{p['id']}: words over a picture have no ground of their own and come only by clear or cut")
                s.pop("ground", None)
        n = (p["f1"] - p["f0"]) / FPS; tf = f"times {p['id']}.json"
        with open(os.path.join(work, tf), "w", encoding="utf-8") as h: json.dump({"source": "voice", "audio": None, "length": n, "words": W_}, h, ensure_ascii=False)
        f = os.path.join(work, f"score {p['id']}.json"); json.dump({"title": p["id"], "times": tf, "look": look, "screens": S}, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1); out[p["id"]] = f
    return out, bad
def check(D, L, T, work, base=None):
    F, bad = scores(D, L, T, work); tell, X = [], {str(p.get("id")): p for p in D.get("places", []) if isinstance(p, dict)}
    for p in L:
        if p["id"] not in F: continue
        try: film = Q.Film(F[p["id"]]); b, t = film.check()
        except (Q.Wrong, ValueError, KeyError, TypeError, IndexError, AttributeError) as e: bad.append(f"{p['id']}: " + (str(e) if isinstance(e, (Q.Wrong, ValueError)) else f"cannot be read: {type(e).__name__} {e}")); F.pop(p["id"]); continue
        edge = (lambda s: "outside the picture or at its edge" in s and p["how"] == "over" and max(p["zone"][3] - 1400, 0) == 0 and p["zone"][0] >= 30 and p["zone"][2] <= W - 30)
        bad += [f"{p['id']}, {s}" for s in b if not edge(s)]; tell += [f"{p['id']}, {s}" for s in t if not re.match(r"\d+ screens", s) and "act their meaning" not in s]
        for s in film.screens:
            z = p["zone"] if p["how"] == "over" else None
            for th in s.things:
                if th.kind == "word" and z:
                    st = film.state(th, s.t1 - 1, Q.Kit(film.look, .1))
                    if st and st["alpha"] > .3 and (st["x"] - th.w * st["scale"] / 2 < z[0] - 12 or st["x"] + th.w * st["scale"] / 2 > z[2] + 12 or st["y"] - th.h / 2 < z[1] - 12 or st["y"] + th.h / 2 > z[3] + 12): bad.append(f"{p['id']}: '{th.text}' leaves the box it was given")
        if p["how"] == "over" and any(k in s.q for s in film.screens for k in ("camera", "creep")): bad.append(f"{p['id']}: no camera over somebody else's picture")
        if not hits_of(film, p) and not any(s.q.get(k) for s in film.screens for k in ("acts", "marks", "shapes")): tell.append(f"{p['id']}: nothing in it acts; words that only stand there are a subtitle")
        for w in (X[p["id"]].get("sounds") or {}):
            if not any(plain(w) == plain(v["w"]) for v in p["words"]): bad.append(f"{p['id']}, sounds: '{w}' is not one of its words")
    return bad, tell, F

# ---------- drawing ----------
_F = {}
def _film(f, ground=None):
    k = (f, ground)
    if k not in _F:
        x = Q.Film(f)
        if ground: x.look["colours"]["under_"] = ground
        _F[k] = x
    return _F[k]
def _layer(a):
    """one picture of a place -> (colour, how much it covers). Over: drawn on black and on white, the difference tells how much shows through"""
    f, n, over, scale = a
    if not over: return _film(f).picture(n, scale), None
    k, w = (_film(f, g).picture(n, scale, False).astype(np.float32) for g in ("#000000", "#FFFFFF")); al = np.clip(1 - (w - k).mean(2) / 255, 0, 1); return np.clip(k / np.maximum(al, .004)[..., None], 0, 255).astype(np.uint8), al.astype(np.float32)
def halo(al, under):
    """a soft edge in the colour of the ground, so that letters stay readable where the picture comes near"""
    im = Image.fromarray((al * 255).astype(np.uint8)); s = max(1, al.shape[1] // 108); q = im.resize((im.width // 4, im.height // 4)).filter(ImageFilter.GaussianBlur(s * .9)).resize(im.size); return np.clip(np.asarray(q, np.float32) / 255 * 1.5, 0, .85)
def laid(base, layer, p, n):
    """the picture of the film at place p, its n-th"""
    im, al = layer
    if al is None: return im
    left = p["f1"] - p["f0"] - n; al = al * min(1, left / 5); u = np.array(Q.rgb(p["under"]), np.float32); h = (halo(al, u) * min(1, left / 5))[..., None]; b = base.astype(np.float32); b += (u - b) * h; return np.clip(b + (im - b) * al[..., None] + .5, 0, 255).astype(np.uint8)
def moments(film, p):
    N = sorted({min(x.t1 - 1, t.born + 8) for x in film.screens for t in x.things if t.born is not None} | {x.t1 - 1 for x in film.screens}); return [n for i, n in enumerate(N) if i == len(N) - 1 or N[i + 1] - n > 3]
def look(video, D, L, T, F, out, notes=()):
    """a sheet for each place -> files"""
    os.makedirs(out, exist_ok=True); end = frames_of(video); files = []
    for p in L:
        if p["id"] not in F: continue
        film = _film(F[p["id"]]); M = moments(film, p)[-10:]; N = [max(0, p["f0"] - 20), max(0, p["f0"] - 1)] + [p["f0"] + m for m in M] + [min(end - 1, p["f1"] + 3), min(end - 1, p["f1"] + 25)]; B = some(video, N, 360, 640); P = []
        for i, n in enumerate(N):
            q = 1 < i < len(N) - 2; a = B[n]
            if q: a = laid(a, _layer((F[p["id"]], n - p["f0"], p["how"] == "over", 1 / 3)), p, n - p["f0"])
            said = " ".join(w["w"] for w in T if n / FPS - 1.2 < w["s"] <= n / FPS + .05)[-34:]; P.append((a, f"{'WORDS' if q else 'main picture'} {n / FPS:.1f} s", said))
        w, h = 270, 480; cols = 7; rows = -(-len(P) // cols); mine = [l for l in notes if l.startswith(p["id"])]; S = json.dumps(next(x for x in D["places"] if str(x["id"]) == p["id"])["screens"], ensure_ascii=False); lines = [f"PLACE {p['id']} ({p['how']}): " + " ".join(x["w"] for x in p["words"])] + [S[i:i + 200] for i in range(0, len(S), 200)] + ["CODE: " + l[:190] for l in mine]
        im = Image.new("RGB", (cols * (w + 6), rows * (h + 32) + 24 * len(lines) + 14), (110, 110, 110)); d = ImageDraw.Draw(im); f = ImageFont.truetype("arial.ttf", 18); b = ImageFont.truetype("arialbd.ttf", 18); d.rectangle([0, rows * (h + 32), im.width, im.height], fill=(245, 245, 240))
        for i, (a, t, s) in enumerate(P): x, y = i % cols * (w + 6), i // cols * (h + 32); im.paste(Image.fromarray(np.ascontiguousarray(a)).resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 6, y + 4), t, font=b, fill=(255, 230, 0), stroke_width=3, stroke_fill=(0, 0, 0)); d.text((x + 4, y + h + 5), s, font=f, fill=(255, 255, 255))
        for i, l in enumerate(lines): d.text((8, rows * (h + 32) + 7 + 24 * i), l, font=f, fill=(150, 0, 0) if l.startswith("CODE") else (15, 15, 15))
        g = os.path.join(out, f"place {p['id']} {hashlib.sha256(im.tobytes()).hexdigest()[:8]}.png"); im.save(g); files.append(g)
    return files
def join(video, D, L, F, out, tell=None):
    """the base film with the words in their places; outside them each picture is the base's, the sound is copied"""
    from multiprocessing import Pool
    end = frames_of(video); at = {p["f0"] + n: (p, n) for p in L if p["id"] in F for n in range(p["f1"] - p["f0"])}; part = out + ".part.mp4"
    w = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", video, "-map", "0:v", "-map", "1:a?", "-c:a", "copy", *colours_of(video), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", part], stdin=subprocess.PIPE, **QUIET); n = 0
    with Pool(max(2, min(6, (os.cpu_count() or 4) // 2))) as pool:
        G = pool.imap(_layer, [(F[p["id"]], k, p["how"] == "over", 1.0) for _, (p, k) in sorted(at.items())], 4)
        for f, a in enumerate(read(video)):
            if f in at: p, k = at[f]; a = laid(a, next(G), p, k)
            w.stdin.write(np.ascontiguousarray(a).tobytes()); n += 1
            if tell and f % 60 == 0: tell(f / end)
    w.stdin.close()
    if w.wait() or n < end - 1: raise Wrong(f"the film was not written: {n} of {end} pictures")
    os.replace(part, out); return n
def same_outside(old, new, L):
    """proof that nothing outside the places was touched: the mean difference of small pictures inside and outside"""
    ins, outs = [], []
    for f, (a, b) in enumerate(zip(read(old, w=90, h=160), read(new, w=90, h=160))): (ins if any(p["f0"] <= f < p["f1"] for p in L) else outs).append(float(np.abs(a.astype(int) - b).mean()))
    return {"inside": round(float(np.mean(ins or [0])), 2), "outside": round(float(np.mean(outs or [0])), 2), "outside, the worst picture": round(max(outs or [0]), 2)}

# ---------- what it hands on ----------
HOW = {"slam": "a word lands hard", "drop": "a word drops", "shake": "a word shakes", "punch": "a word jumps", "fall": "a word falls", "scatter": "a word breaks apart", "split": "a word splits in two", "strike": "a word is struck out", "press": "a word is pressed flat", "repeat": "a word multiplies", "lean": "a word tips over", "stretch": "a word is drawn out", "lift": "a word rises"}
def hits_of(film, p):
    """the moments something strikes, falls, sweeps in this place, read out of the score by code -> [{at (second of the film), word, what, strong}]"""
    out = []; add = lambda f, w, what, k: out.append({"at": round((p["f0"] + max(0, f)) / FPS, 2), "place": p["id"], "word": w, "what": what, "strong": k})
    for i, x in enumerate(film.screens):
        first = min((t for t in x.things if t.on is not None), key=lambda t: t.on); e = x.enter["how"]
        if i and e in ("cut", "push", "turn", "zoom", "flood", "wipe"): add(x.t0, first.text0, {"cut": "the picture changes at once", "flood": "a colour takes the whole picture"}.get(e, f"the picture moves on ({e})"), 2 if e in ("cut", "flood") else 1)
        for t in x.things:
            if t.how in ("slam", "drop") and t.on is not None: add(t.on, t.text0, HOW[t.how], 3 if t.how == "slam" else 2)
            for a in t.fx:
                if a["do"] in HOW and not a.get("first"): add(a["at"], t.text0 or t.id, HOW[a["do"]], 3 if a["do"] in ("fall", "scatter", "split", "strike") else 2)
            if t.kind == "count": add(x.at(t.ln.get("until"), t.born), first.text0, "a number arrives", 2)
        for m in x.marks: add(m["at"], m["T"][0].text0, {"strike": "a word is struck out", "underline": "a line is drawn", "ring": "a ring is drawn", "box": "a box closes"}[m["do"]], 3 if m["do"] == "strike" else 1)
    return sorted(out, key=lambda h: (h["at"], -h["strong"]))
def handed(D, L, F):
    """-> the log of places (so nobody else sits there) and the hits (for whoever does the sound)"""
    X = {str(x["id"]): x for x in D["places"]}; log, hits = [], []
    for p in L:
        if p["id"] not in F: continue
        z = [0, 0, W, H] if p["how"] == "insert" else p["zone"]; log.append({"place": p["id"], "how": p["how"], "from": round(p["f0"] / FPS, 2), "to": round(p["f1"] / FPS, 2), "box": z, "words": " ".join(w["w"] for w in p["words"])})
        if p["how"] == "insert":
            if p["f0"]: hits.append({"at": round(p["f0"] / FPS, 2), "place": p["id"], "word": p["words"][0]["w"], "what": "the words take the whole picture", "strong": 2})
            hits.append({"at": round(p["f1"] / FPS, 2), "place": p["id"], "word": "", "what": "the main picture comes back", "strong": 1})
        hits += hits_of(_film(F[p["id"]]), p)
        for w, t in (X[p["id"]].get("sounds") or {}).items():
            v = next((v for v in p["words"] if plain(v["w"]) == plain(w)), None); v and hits.append({"at": round(v["s"], 2), "place": p["id"], "word": v["w"], "what": "the Words agent: " + str(t)[:120], "strong": 3})
    return log, sorted(hits, key=lambda h: h["at"])
def log_text(log, hits):
    t = lambda s: f"{s:.2f}"; return ("Taken by the words (nobody else puts anything there):\n" + "\n".join(f"- {t(x['from'])} to {t(x['to'])} s, {'the whole picture' if x['how'] == 'insert' else 'the box ' + str(x['box'])}: \"{x['words']}\" ({x['place']})" for x in log)
        , "What strikes or moves in the words' places, by second (strength 1 to 3):\n" + "\n".join(f"- {t(h['at'])} s, at \"{h['word']}\", {h['what']} ({h['strong']})" for h in hits))
def pairs(old, new, png, every=2, w=132, L=()):
    n = min(frames_of(old), frames_of(new)); N = sorted({*range(FPS // 2, n, every * FPS), *(p["f1"] - 4 for p in L if p["f1"] - 4 < n)});      # and each place when all its words stand: by chance alone one sees only its first word (a judge called two places empty for that)
    h = w * 16 // 9; A, B = some(old, N, w, h), some(new, N, w, h); cols = 14; rows = -(-len(N) // cols); im = Image.new("RGB", (cols * (w + 4), rows * (2 * h + 34)), (120, 120, 120)); d = ImageDraw.Draw(im); f = ImageFont.truetype("arialbd.ttf", 14)
    for i, k in enumerate(N):
        x, y = i % cols * (w + 4), i // cols * (2 * h + 34); hit = any(p["f0"] <= k < p["f1"] for p in L); im.paste(Image.fromarray(A[k]), (x, y + 18)); im.paste(Image.fromarray(B[k]), (x, y + 22 + h)); d.text((x + 4, y + 1), f"{k / FPS:.1f} s" + ("  WORDS" if hit else ""), font=f, fill=(255, 230, 0) if hit else (255, 255, 255))
    im.save(png)

# ---------- the sound: placed and levelled, never made ----------
LOUD = {"soft": -14.0, "middle": -9.0, "strong": -5.0}; MUSIC = -20.0; KINDS = (".wav", ".mp3", ".m4a", ".ogg", ".flac", ".aac", ".opus"); SR = 48000      # dB of an effect's loudest tenth of a second against the voice's usual level; the music under the voice
def request_faults(R, T, end):
    """is the sound request one that can be carried out? R = {"moments": [{id, at (second), kind, long, loud, why}], "music": [{id, from, to, kind}]}"""
    bad = []; M = R.get("moments"); U = R.get("music", [])
    if not isinstance(M, list) or not isinstance(U, list): return ["the request needs \"moments\": [...] and \"music\": [...]"]
    ids = [str(x.get("id")) for x in M + U]
    if len(set(ids)) < len(ids) or not all(re.fullmatch(r"[sm]\d+", i) for i in ids): bad.append("every row has an id of its own: s1, s2 ... for moments, m1 ... for music")
    for x in M:
        i = x.get("id")
        if not isinstance(x.get("at"), (int, float)) or not 0 <= x["at"] < end: bad.append(f"{i}: \"at\" is a second of the film (0 to {end:.1f})"); continue
        if x.get("loud") not in LOUD: bad.append(f"{i}: \"loud\" is soft, middle or strong")
        if not isinstance(x.get("long"), (int, float)) or not .05 <= x["long"] <= 6: bad.append(f"{i}: \"long\" is the length in seconds, 0.05 to 6")
        if len(str(x.get("kind", "")).split()) < 2: bad.append(f"{i}: say in plain words what one hears")
        if isinstance(x.get("long"), (int, float)) and x.get("loud") in ("middle", "strong") and x["long"] > 1.2 and sum(w["s"] < x["at"] + x["long"] and w["e"] > x["at"] + .4 for w in T) > 3: bad.append(f"{i}: a {x['loud']} sound of {x['long']} s lies over the voice; make it soft or shorter")
    M = sorted((x for x in M if isinstance(x.get("at"), (int, float))), key=lambda x: x["at"])
    for a, b in zip(M, M[1:]):
        if b["at"] - a["at"] < .35: bad.append(f"{a['id']} and {b['id']} are only {b['at'] - a['at']:.2f} s apart: one of them is enough")
    if len(M) > max(4, end / 4): bad.append(f"{len(M)} sounds in {end:.0f} s: at most {int(max(4, end / 4))}; a sound on everything is a sound on nothing")
    for x in U:
        if not (isinstance(x.get("from"), (int, float)) and isinstance(x.get("to"), (int, float)) and 0 <= x["from"] < x["to"] <= end + .5): bad.append(f"{x.get('id')}: \"from\" and \"to\" are seconds of the film")
    return bad
def request_text(R):
    return ("SOUNDS\n" + "\n".join(f"- {x['id']} at {x['at']:.2f} s: {x['kind']}, about {x['long']} s, {x['loud']}. {x.get('why', '')}" for x in R["moments"]) + "\nMUSIC\n" + ("\n".join(f"- {x['id']} from {x['from']:.1f} to {x['to']:.1f} s: {x['kind']}. {x.get('why', '')}" for x in R["music"]) or "- none") + "\nName each file by its row (\"s1 thud.wav\", \"m1 slow piano.mp3\"), give what you have, leave out the rest.")
def samples(f, start=None, long=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, **QUIET); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
db = lambda v: 20 * math.log10(max(v, 1e-9))
def windows(x, sec=.1):
    n = int(SR * sec); m = (x ** 2).mean(1); k = len(m) // n; return np.sqrt(m[:k * n].reshape(k, n).mean(1)) if k else np.array([math.sqrt(m.mean()) if len(m) else 0.0])
def loud_of(x, part=90): v = windows(x); return float(np.percentile(v, part)) if len(v) else 0.0
def onset(x):
    """where a sound really begins: the first moment over a tenth of its loudest"""
    a = np.abs(x).max(1); m = a.max() if len(a) else 0; return int(np.argmax(a > m * .1)) if m > 1e-5 else 0
def place_sounds(film, R, files, out):
    """the owner's own files on the moments of the request, levelled against the voice. A row without a file stays silent, a file without a row is named. -> report"""
    v = samples(film); V = windows(v); talk = V[V > np.percentile(V, 90) * 10 ** (-23 / 20)] if len(V) and V.max() > 1e-5 else V[:0]; voice = float(np.median(talk)) if len(talk) else 0.0; mix = np.zeros_like(v); rep = {"voice level dB": round(db(voice), 1), "placed": [], "without a file": [], "not usable": [], "files without a row": []}; used = set()
    if not files: rep["without a file"] = [x["id"] for x in R.get("moments", []) + R.get("music", [])]; rep["note"] = "no file was given: the film is as it was"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-c", "copy", out], check=True, **QUIET); return rep, mix
    if not voice: raise Wrong("the film has no voice to level against")
    def file_of(i):
        f = next((f for f in files if re.match(rf"{i}(?!\d)", os.path.basename(f), re.I)), None); f and used.add(f); return f
    speaks = np.repeat((V > np.percentile(V, 90) * 10 ** (-23 / 20)).astype(float), int(SR * .1)); speaks = np.pad(speaks, (0, max(0, len(v) - len(speaks))))[:len(v)]
    for x in R.get("music", []):
        f = file_of(x["id"])
        if not f: rep["without a file"].append(x["id"]); continue
        a = samples(f); n = int((x["to"] - x["from"]) * SR); o = int(x["from"] * SR); n = min(n, len(v) - o); lv = loud_of(a, 50) if len(a) else 0
        if lv < 1e-4: rep["not usable"].append(f"{x['id']}: {os.path.basename(f)} is silent"); continue
        short = len(a) < n; a = a[:n].copy(); k = np.ones(int(SR * .25)) / int(SR * .25); duck = 1 - .5 * np.convolve(speaks[o:o + len(a)], k, "same"); a *= duck[:, None]; z = speaks[o:o + len(a)] > 0; a *= voice * 10 ** (MUSIC / 20) / max(1e-6, math.sqrt(float((a[z] ** 2).mean()))) if z.any() else voice * 10 ** (MUSIC / 20) * 2 / lv; e = min(len(a) // 2, int(SR * .8)); a[:e] *= np.linspace(0, 1, e)[:, None]; a[-e:] *= np.linspace(1, 0, e)[:, None]; mix[o:o + len(a)] += a
        rep["placed"].append({"id": x["id"], "file": os.path.basename(f), "from": x["from"], "to": round(x["from"] + len(a) / SR, 2), "under the voice dB": round(db(math.sqrt(float((a[speaks[o:o + len(a)] > 0] ** 2).mean()))) - db(voice), 1) if (speaks[o:o + len(a)] > 0).any() else None, **({"note": "shorter than asked; it was not repeated"} if short else {})})
    for x in R.get("moments", []):
        f = file_of(x["id"])
        if not f: rep["without a file"].append(x["id"]); continue
        a = samples(f); s = onset(a); most = int(max(x["long"] * 1.5, .15) * SR); a = a[max(0, s - int(.005 * SR)):][:most].copy(); lv = float(windows(a, min(.1, max(.02, len(a) / SR))).max()) if len(a) else 0
        if lv < 1e-4: rep["not usable"].append(f"{x['id']}: {os.path.basename(f)} is silent"); continue
        a *= voice * 10 ** (LOUD[x["loud"]] / 20) / lv; e = min(len(a) // 3, int(.06 * SR)); e and a.__setitem__(slice(-e, None), a[-e:] * np.linspace(1, 0, e)[:, None]); o = max(0, int(x["at"] * SR) - int(.005 * SR)); n = min(len(a), len(v) - o); mix[o:o + n] += a[:n]
        y = np.abs(mix[max(0, o - SR // 10):o + SR // 5]).max(1); rep["placed"].append({"id": x["id"], "file": os.path.basename(f), "asked at": x["at"], "against the voice dB": round(db(float(windows(a, min(.1, max(.02, len(a) / SR))).max())) - db(voice), 1), "long": round(len(a) / SR, 2)})
    rep["files without a row"] = [os.path.basename(f) for f in files if f not in used]
    y = v + mix; pk = float(np.abs(y).max()); g = min(1.0, .891 / pk) if len(rep["placed"]) else 1.0; y = y * g; rep["turned down as a whole dB"] = round(db(g), 1); rep["loudest point dB"] = round(db(float(np.abs(y).max())), 1); rep["voice untouched where no sound lies"] = bool(np.allclose(y[(mix == 0).all(1)], v[(mix == 0).all(1)] * g))
    if not rep["placed"]: rep["note"] = "no file fits a row: the film is as it was"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-c", "copy", out], check=True, **QUIET); return rep, mix
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], input=y.astype(np.float32).tobytes(), capture_output=True, **QUIET)
    if p.returncode: raise Wrong("the film with its sounds was not written: " + p.stderr.decode("utf-8", "replace")[-200:])
    return rep, mix

def main(a):
    sys.stdout.reconfigure(encoding="utf-8"); js = lambda x: json.dumps(x, ensure_ascii=False, indent=1)
    try:
        if a[0] == "pairs": pairs(a[1], a[2], a[3]); return 0
        if a[0] == "sound": R = load(a[2]); d = a[3]; print(js(place_sounds(a[1], R, [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith(KINDS)], a[4])[0])); return 0
        T = heard(a[1], times_of(load(a[2])))
        if a[0] == "free": print(free_text(free(a[1], T))); return 0
        P = load(a[3]); out = a[4] if a[0] == "ground" else a[5]; L, bad = ground(a[1], T, P, out); print(told(L, T)) if a[0] == "ground" else None
        if bad: print("\n".join("WRONG: " + b for b in bad)); return 1
        if a[0] == "ground": return 0
        D = load(a[4]); bad, tell, F = check(D, L, T, out); print("\n".join(["WRONG: " + b for b in bad] + ["note: " + t for t in tell]) or "no fault found by code")
        if bad: return 1
        if a[0] == "look": print("\n".join(look(a[1], D, L, T, F, out, tell)))
        if a[0] == "join":
            join(a[1], D, L, F, a[6]); log, hits = handed(D, L, F); A, B = log_text(log, hits); print(A + "\n" + B); s = os.path.splitext(a[6])[0]; open(s + " log.json", "w", encoding="utf-8").write(js({"log": log, "hits": hits})); print("how much changed:", same_outside(a[1], a[6], L)); pairs(a[1], a[6], s + " old above new.png", L=L)
        return 0
    except (Wrong, Q.Wrong) as e: print("WRONG:", e); return 2
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
