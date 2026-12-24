# CUTTING: the raw film + what was seen + a plan -> an upright film of the wanted length, its facts (base.json: words with their new seconds, faces, joins) and a log of what went and why.
#   python cut.py seen_folder plan.json base.mp4         (plan.json may be {}: then only dead air, um and repeats go)
#   python cut.py check seen_folder plan.json            how long it gets, piece by piece, and what goes; nothing is drawn
#   python cut.py again base.mp4                         listens to the cut film once more and compares: are all words whole?
# plan.json: {"pace": "breaths" | "natural" | "tight",  "keep": [{"from": "words", "to": "words", "near": second, "why": "..."}, {"at": [12.0, 15.5], "why": "shows the fan"}],   in the order they shall come; left out = everything
#             "drop": [{"from": "...", "to": "...", "near": s, "why": "..."}],  "leave": ["um#2"] (not taken out),  "hold": ["word"] (the pause BEFORE this word stays whole),
#             "speed": [{"from": .., "to": .., "by": 3} or {"at": [a, b], "by": 4}],  "frame": "auto" (usual) | "window" (a wide picture stands on a ground of the look, with room for words below it) | "follow" | "still" | "whole" | 0.35 (the middle of the upright frame in a wide picture, 0 left to 1 right),  "fillers": true, "repeats": true}
#             "frame": "bars" with "bars": {"top": 360, "high": 810, "colour": "#22303A"}: a wide picture stands between two plain bars of one colour (608 high = the whole width); a piece may be named by its words' numbers: "words": [12, 40]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
PACE = {"breaths": (.95, .55), "natural": (.45, .28), "tight": (.2, .1)}        # a pause longer than the first is cut down to the second
CLEAN = 17                                                                     # dB under the talk: only there a cut is not heard
TAIL = 12                                                                      # pictures kept beyond each cut, so that a soft transition has moving pictures on both sides
FADE = .006

class Source:
    def __init__(s, seen): s.d = load(os.path.join(seen, "seen.json")); s.T, s.I, s.f = s.d["words"], s.d["film"], s.d["source"]; s.x = sound(s.f, SR, 2) if s.I["sound"] else np.zeros((int(s.I["long"] * SR), 2), np.float32); s.lev = np.convolve(levels(s.x.mean(1), SR, .005, .02), np.ones(3) / 3, "same"); s.talk = float(np.percentile(s.lev, 90)); s.long = min(s.I["long"], len(s.x) / SR) if s.I["sound"] else s.I["long"]; s.floor = float(np.percentile(s.lev, 5))
    def level(s, t): return float(s.lev[clampi(t / .005, 0, len(s.lev) - 1)])
    def quietest(s, a, b):
        """the quietest moment between a and b -> (second, dB)"""
        i, j = clampi(a / .005, 0, len(s.lev) - 1), clampi(b / .005, 1, len(s.lev)); j = max(i + 1, j); k = i + int(np.argmin(s.lev[i:j])); return k * .005 + .01, float(s.lev[k])
    def settle(s, t, way, limit):
        """a cut in a tight rhythm must not take the last sound of a word: it moves on (way 1 = later, -1 = earlier) until 40 ms beside it are quiet, at most to `limit`; if it never gets quiet, the quietest place on the way"""
        best = (99., t); u = t
        while u == t or (u - limit) * way <= 0:
            d = max(s.level(u - k * .01 * way) for k in range(5)); best = min(best, (d, u))
            if s.clean(d): return u, d
            u += .01 * way
        return best[1], best[0]
    def clean(s, d): return d < s.talk - CLEAN or d < s.floor + 5
def ranges(S, plan):
    """what is kept, in order -> [(from, to, first word, last word, why)]"""
    out = []
    for n, k in enumerate(plan.get("keep") or [{"at": [0, S.long], "why": "everything"}], 1):
        if k.get("at"): a, b = max(0., k["at"][0]), min(S.long, k["at"][1]); ix = [i for i, w in enumerate(S.T) if w["s"] >= a - .02 and w["e"] <= b + .05]; out.append((a, b, ix[0] if ix else None, ix[-1] if ix else None, k.get("why", ""), True))
        else: a, b = span(S.T, k, f"keep {n}"); out.append((S.T[a]["s"], S.T[b]["e"], a, b, k.get("why", ""), False))
    return out
def pieces(S, plan):
    """-> ([{a, b (seconds of the raw film), words: [...], by, why}], [log rows])"""
    T = S.T; own = sorted(w["gap"] for w in T if .12 < w["gap"] < .8); over_, to_ = plan["pace"] if isinstance(plan.get("pace"), list) else PACE[plan.get("pace", "natural")]
    if plan.get("pace", "natural") == "natural" and len(own) > 15: to_ = clamp(float(np.median(own)), .18, .4); over_ = to_ + .17                      # the person's own usual pause is the measure
    away, log, hold = {}, [], set(); leave = [i for p in plan.get("leave") or [] for a in [find(T, p)] if a is not None for i in range(a, a + len(p.split()))]
    for p in plan.get("hold") or []:
        i = find(T, p)
        if i is None: raise Wrong(f"hold: \"{p}\" is not said")
        hold.add(i)
    for i, w in enumerate(T):
        if i in leave: continue
        if plan.get("fillers", True) and w.get("filler") == "hard": away[i] = "um"
        if plan.get("repeats", True) and "again" in w: away[i] = "said again right after"
    for n, d in enumerate(plan.get("drop") or [], 1):
        a, b = span(T, d, f"drop {n}")
        for i in range(a, b + 1): away[i] = d.get("why") or "not wanted"
    out = []
    for r, (t0, t1, a, b, why, whole) in enumerate(ranges(S, plan)):
        if a is None: out.append({"a": t0, "b": t1, "w": [], "why": why, "new": True}); continue
        here = [i for i in range(a, b + 1)]; run = []                          # runs of words that stay together
        for i in here:
            if i in away: continue
            g = T[i]["s"] - T[run[-1][-1]]["e"] if run else 9; between = [j for j in range(run[-1][-1] + 1, i)] if run else []
            if run and not between and (g <= over_ or i in hold): run[-1].append(i)
            else: run.append([i])
        start = None
        for q, ix in enumerate(run):                                           # the cut before each run, and after it
            i, j = ix[0], ix[-1]; before = T[i - 1]["e"] if i else 0.; after = T[j + 1]["s"] if j + 1 < len(T) else S.long
            lo = max(before - .01, T[i]["s"] - (to_ * .45 if q else .12)); ca, da = (max(lo, T[i]["s"] - .4), S.level(max(lo, 0))) if T[i]["s"] - before > .05 and S.clean(S.level(max(lo, 0))) else S.quietest(max(0, min(before - .02, T[i]["s"] - .02), T[i]["s"] - NEAR), T[i]["s"] + .02)
            hi = min(after + .01, T[j]["e"] + (to_ * .55 if q + 1 < len(run) else .3)); cb, dd = (hi, S.level(hi)) if after - T[j]["e"] > .05 and S.clean(S.level(hi)) else S.quietest(T[j]["e"] - .02, max(after + .02, T[j]["e"] + .02)) if after - T[j]["e"] < .3 else S.quietest(T[j]["e"], min(hi, T[j]["e"] + NEAR))
            if T[i]["s"] - before > .1: ca, da = S.settle(ca, -1, max(before + .03, T[i]["s"] - .35))
            if after - T[j]["e"] > .1: cb, dd = S.settle(cb, 1, min(after - .03, T[j]["e"] + .4))
            out.append({"a": ca, "b": max(cb, ca + .1), "da": da, "dd": dd, "w": ix, "why": why, "new": q == 0})
        if whole: out[-len(run)]["a"] = min(out[-len(run)]["a"], t0) if run and T[run[0][0]]["s"] - t0 < .8 else out[-len(run)]["a"] if run else t0
    good = []                                                                  # a cut that would be heard is not made: the pieces stay together (an um that is grown into its neighbour stays)
    for p in out:
        o = good[-1] if good else None
        if o and not p["new"]:
            p["a"] = max(p["a"], o["b"]); p["b"] = max(p["b"], p["a"] + .1)
            if p["a"] - o["b"] > .3 and max(o.get("dd", 0), p.get("da", 0)) < S.talk - 8: o["noisy"] = p["noisy"] = True     # a noisy place (a street): nobody speaks there, only the place is heard; said openly in the log
        if o and not p["new"] and p["w"] and o["w"] and not (o.get("noisy") and p.get("noisy") and o["b"] < p["a"] - .3) and (not S.clean(o["dd"]) or not S.clean(p["da"])) and 0 <= p["a"] - o["b"] < 1.2 and not any(away.get(i, "").startswith("not") or away.get(i) not in ("um", "said again right after") for i in range(o["w"][-1] + 1, p["w"][0])):
            mid = range(o["w"][-1] + 1, p["w"][0]); log.append({"from": o["b"], "to": p["a"], "words": " ".join(T[i]["w"] for i in mid), "why": "LEFT IN: a cut here would be heard inside the voice"}); o["b"], o["dd"] = p["b"], p["dd"]; o["w"] = o["w"] + list(mid) + p["w"]
        else: good.append(dict(p))
    for p in good:
        for i in p["w"]: away.pop(i, None)
    order = sorted((p["a"], p["b"]) for p in good); t = 0.
    for a, b in order + [(S.long, S.long)]:
        if a - t > .04:
            ws = [i for i, w in enumerate(T) if t - .05 <= w["s"] and w["e"] <= a + .05]; whys = list(dict.fromkeys(away.get(i, "not among what is kept") for i in ws)); log.append({"from": t, "to": a, "words": " ".join(T[i]["w"] for i in ws), "why": ", ".join(whys) if ws else "dead air"})
        t = max(t, b)
    cut = []                                                                   # speed: a piece is parted where another speed begins
    for p in good:
        marks = []
        for n, s in enumerate(plan.get("speed") or [], 1):
            if s.get("at"): q = s["at"]
            else: i, j = span(T, s, f"speed {n}"); q = [T[i]["s"] - .02, T[j]["e"] + .02]
            if q[0] < p["b"] and q[1] > p["a"]: marks.append((max(p["a"], q[0]), min(p["b"], q[1]), s["by"]))
        t = p["a"]
        for a, b, by in sorted(marks): cut += [{**p, "a": t, "b": a, "by": 1}] * (a - t > .05) + [{**p, "a": a, "b": b, "by": by}]; t = b
        if p["b"] - t > .05 or not marks: cut.append({**p, "a": t, "b": p["b"], "by": 1})
    return cut, sorted(log, key=lambda r: r["from"])
def track(S, name): return S.d["track"][name], S.d["track"]["rate"]
NEAR = .7                                                                      # in a loud place (sea, wind) the quietest moment is looked for this near to the word, not seconds away
WINDOW = 1180                                                                  # height of the picture when a wide film stands as a window on a ground: the ground below is room for words and things
def wanted(S, P, how):
    """"auto": a wide film in which the cut-out face would be over 28 % of the height gets a window, else the full upright frame"""
    if how not in ("auto", "window", "bars") or S.I["w"] / S.I["h"] <= W / H * 1.3: return "follow" if how in ("auto", "window", "bars") else how
    if how == "bars": return how
    F = [b[3] - b[1] for p in P for b in S.d["track"]["face"][int(p["a"] * S.d["track"]["rate"]):int(p["b"] * S.d["track"]["rate"])] if b]; return "window" if how == "window" or F and np.median(F) > .28 else "follow"
def framed(S, p, how, high=H):
    """the middle (0-1 of the width) of the upright frame at every looked-at moment of a piece: it stands still unless what it follows walks away"""
    F, rate = track(S, "face"); ix = range(clampi(p["a"] * rate, 0, len(F) - 1), clampi(p["b"] * rate, 0, len(F) - 1) + 1); share = S.I["h"] * W / high / S.I["w"]
    if share >= .999: return np.full(len(ix), .5), "the whole width"
    if isinstance(how, (int, float)): return np.full(len(ix), clamp(how, share / 2, 1 - share / 2)), f"set to {how}"
    x = [(F[i][0] + F[i][2]) / 2 if F[i] else None for i in ix]; what = "the face"
    if sum(v is not None for v in x) < len(x) * .3: Hd = S.d["track"]["hand"]; x = [(h[0] + h[2]) / 2 if (h := Hd[min(len(Hd) - 1, i // 5)]) else None for i in ix]; what = "the hands"
    ok = [i for i, v in enumerate(x) if v is not None]
    if not ok: return np.full(len(ix), .5), "nothing to follow: the middle"
    x = np.interp(range(len(x)), ok, [x[i] for i in ok]); m = float(np.median(x)); room = share * .16
    if how == "still" or np.percentile(np.abs(x - m), 95) < room: return np.full(len(x), clamp(m, share / 2, 1 - share / 2)), what + ", standing"
    c, out = float(np.median(x[:rate])), []
    for v in x:                                                                # a dead zone: the frame moves only when the face leaves the middle of it
        if abs(v - c) > room: c += (abs(v - c) - room) * np.sign(v - c)
        out.append(c)
    k = rate | 1; out = np.convolve(np.pad(out, k // 2, "edge"), np.ones(k) / k, "valid"); return np.clip(out, share / 2, 1 - share / 2), what + ", followed"
def cut(seen, plan, out, tell=print):
    S = Source(seen); I = S.I; P, log = pieces(S, plan); how = wanted(S, P, plan.get("frame", "auto")); whole = how == "whole"; B = plan.get("bars") or {}; bars = how == "bars"; window = how == "window" or bars; T0 = int(B.get("top", 360) * SMALL) // 2 * 2 if bars else 0; ground = np.array([int((B.get("colour") or "#101010").lstrip("#")[i:i + 2], 16) for i in (4, 2, 0)], np.uint8); hh = int(clampi(B.get("high", 810), 400, 1400) * SMALL) // 2 * 2 if bars else clampi(plan.get("window") or WINDOW, 608, WINDOW) // 2 * 2 if window else H; F, rate = track(S, "face"); T, words, face, joins, snd, rows, N = S.T, [], [], [], [], [], 0; tails = []
    if not P: raise Wrong("nothing is left after the cut")
    for f in (out, out[:-4] + ".json"): os.path.isfile(f) and os.remove(f)     # an older or half-made film must never be taken for this one
    sw, sh = (W, round(I["h"] * W / I["w"] / 2) * 2) if whole or I["w"] / I["h"] < W / H else (round(I["w"] * hh / I["h"] / 2) * 2, hh); share = min(1., W / sw)
    tl = Film(out[:-4] + ".tails.mp4", crf=16) if len(P) > 1 else None; z = np.zeros((H, W, 3), np.uint8)      # for each join: TAIL pictures after the outgoing cut, then TAIL before the incoming one
    with Film(out + ".silent.mp4", crf=14, key=15) as o:
        for k, p in enumerate(P):
            by = p["by"]; n = max(2, int((p["b"] - p["a"]) * FPS / by + .3)); mid, what = framed(S, p, .5 if whole else "follow" if window else how, hh); lead = 0 if k == 0 else min(TAIL, int(p["a"] * FPS)); after = TAIL if k + 1 < len(P) else 0
            at = lambda i: int(round(float(np.interp((i / FPS * by) * rate, np.arange(len(mid)), mid)) * sw - W / 2)) if not whole else 0
            off = T0 if window else (H - sh) // 2; still = not whole and sh == hh and sw > W and float(np.ptp(mid)) < .002; x0 = clampi(at(0), 0, sw - W); cw = I["h"] * W / hh; crop = f"crop={cw:.0f}:{I['h']}:{x0 / sw * I['w']:.0f}:0" if still else None
            head, tail, last = [], [], None; vf = frames(S.f, W if still else sw, sh, crop=crop, start=max(0., p["a"] - lead / FPS * by), fps=FPS / by, hdr=I["hdr"], n=lead + n + after)
            for i, a in enumerate(vf):
                i -= lead
                if window: x = x0 if still else clampi(at(clampi(i, 0, n - 1)), 0, sw - W); a = a if still else a[:, x:x + W]; pic = np.zeros((H, W, 3), np.uint8); pic[T0:T0 + hh] = a
                if bars: pic[:T0] = ground; pic[T0 + hh:] = ground
                elif window: pic[hh:] = (cv2.GaussianBlur(cv2.resize(cv2.resize(a, (54, 37)), (W, H - hh)), (0, 0), 14) * .4).astype(np.uint8)
                elif whole or sh != H: top = (H - sh) // 2 if sh <= H else 0; big = cv2.GaussianBlur(cv2.resize(cv2.resize(a, (W // 8, H // 8)), (W, H)), (0, 0), 14) if sh < H else None; pic = (big * .55).astype(np.uint8) if big is not None else a[(sh - H) // 2:(sh - H) // 2 + H]; pic[top:top + sh] = a if big is not None else pic[top:top + sh]; x = 0
                else: x = x0 if still else clampi(at(clampi(i, 0, n - 1)), 0, sw - W); pic = a if still else a[:, x:x + W]
                if i < 0: head.append(pic.copy()); continue
                if i >= n: tail.append(pic.copy()); continue
                o.add(pic); last = pic; b = F[clampi((p["a"] + i / FPS * by) * rate, 0, len(F) - 1)]
                face.append([round(b[0] * sw - x, 1), round(b[1] * sh + off, 1), round(b[2] * sw - x, 1), round(b[3] * sh + off, 1)] if b else None)
            while len(face) < N + n: o.add(last); face.append(face[-1])        # the raw film ended a picture early
            a0 = int(p["a"] * SR); x = S.x[a0:a0 + int(round(n / FPS * by * SR))]
            if by != 1:
                wav(out + ".t.wav", x); t = "atempo=" + ",atempo=".join([f"{by ** (1 / (m := max(1, math.ceil(math.log(max(by, 1 / by), 2))))):.5f}"] * m); subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", out + ".t.wav", "-af", t, out + ".u.wav"], check=True, **QUIET); x = sound(out + ".u.wav", SR, 2) * (.3 if by > 1.6 else 1.); os.remove(out + ".t.wav"); os.remove(out + ".u.wav")
            want = int(round((N + n) / FPS * SR)) - sum(len(s) for s in snd); x = np.concatenate([x, np.zeros((max(0, want - len(x)), 2), np.float32)])[:want].copy(); q = int(FADE * SR); x[:q] *= np.linspace(0, 1, q)[:, None]; x[-q:] *= np.linspace(1, 0, q)[:, None]; snd.append(x)
            words += [{**{z: T[i][z] for z in ("w", "db", "force", "stress", "filler") if z in T[i]}, "s": round(clamp(N / FPS + (T[i]["s"] - p["a"]) / by, N / FPS, (N + n) / FPS), 3), "e": round(clamp(N / FPS + (T[i]["e"] - p["a"]) / by, N / FPS, (N + n) / FPS), 3), "src": T[i]["s"]} for i in p["w"] if p["a"] - .05 <= (T[i]["s"] + T[i]["e"]) / 2 < p["b"] + .02]
            if k: gone = p["a"] - P[k - 1]["b"]; joins.append({"f": N, "kind": "jump" if 0 <= gone < 6 and not p["new"] else "speed" if abs(gone) < .001 else "take", "gone": round(gone, 2), "why": p["why"], "noisy": bool(p.get("noisy") and P[k - 1].get("noisy")), "clean": bool(S.clean(P[k - 1].get("dd", -90)) and S.clean(p.get("da", -90))), "db": [round(P[k - 1].get("dd", -90) - S.talk, 1), round(p.get("da", -90) - S.talk, 1)]})
            if k:
                a, b = tails or [z], head or [z]
                for i in range(TAIL): tl.add(a[min(i, len(a) - 1)])
                for i in range(TAIL): tl.add(b[max(0, len(b) - TAIL + i)] if len(b) >= TAIL else b[min(len(b) - 1, max(0, i - TAIL + len(b)))])
            tails = tail; rows.append(f"{N / FPS:6.2f} to {(N + n) / FPS:6.2f} s  =  raw {p['a']:.2f} to {p['b']:.2f}" + (f" ({by} times as fast)" if by != 1 else "") + f"  | {' '.join(T[i]['w'] for i in p['w'])[:110] or '(no words)'} | frame: {what}" + (f" | {p['why']}" if p["why"] and p["new"] else "")); N += n
            if k % 10 == 9: tell(f"{k + 1} of {len(P)} pieces")
    if tl: tl.__exit__(None)
    wav(out + ".wav", np.concatenate(snd)); subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", out + ".silent.mp4", "-i", out + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True, **QUIET); os.remove(out + ".silent.mp4"); os.remove(out + ".wav")
    for a, b in zip(words, words[1:]): a["gap"] = round(b["s"] - a["e"], 2)
    if words: words[-1]["gap"] = round(N / FPS - words[-1]["e"], 2)
    if SMALL != 1: face = [[round(v / SMALL, 1) for v in b] if b else None for b in face]
    d = {"n": N, "long": round(N / FPS, 2), "words": words, "joins": joins, "face": face, "source": S.f, "talk_db": S.talk, "whole": whole, "window": hh if window and not bars else None, "bars": [round(T0 / SMALL), round((T0 + hh) / SMALL), B.get("colour") or "#101010"] if bars else None, "cuts": S.d["cuts"], "film": I}; save(out[:-4] + ".json", d); bad = [j for j in joins if not j["clean"] and not j["noisy"]]; loud = [j for j in joins if not j["clean"] and j["noisy"]]
    t = [f"CUT: {I['long']:.1f} s raw -> {N / FPS:.1f} s. {len(P)} pieces, {len(joins)} joins; {len(joins) - len(bad) - len(loud)} of them lie in silence (at least {CLEAN} dB under the voice)" + (f"; {len(loud)} lie between words, but the place itself is loud there (8 to {CLEAN} dB under the voice): the noise may jump at {', '.join(f'{j['f'] / FPS:.2f}' for j in loud)} s" if loud else "") + ("" if not bad else "; IN OR NEAR A VOICE, listen: " + ", ".join(f"{j['f'] / FPS:.2f} s ({max(j['db']):.0f} dB)" for j in bad)), "", "THE FILM NOW", *rows, "", "WHAT WENT, AND WHY (raw seconds)", *[f"{r['from']:7.2f} to {r['to']:7.2f}  {r['to'] - r['from']:5.2f} s  {r['why']}" + (f": \"{r['words'][:140]}\"" if r["words"] else "") for r in log if r["to"] - r["from"] > .1 or r["words"]], "", "THE WORDS NOW (second of each)", " ".join(f"{w['w']}{'*' if w.get('stress') else ''}@{w['s']:.2f}" for w in words)]
    with open(out[:-4] + ".cut.txt", "w", encoding="utf-8") as h: h.write("\n".join(t) + "\n")
    tell(t[0]); return d
def again(base, tell=print):
    """listens to the cut film and compares with what should be in it: the words at each join must be heard whole"""
    import difflib, see; d = load(base[:-4] + ".json"); G = see.hear(base, sound(base, 16000)); A, B = [plain(w["w"]) for w in d["words"]], [plain(w["w"]) for w in G]; ok = set()
    for i, j, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks(): ok |= set(range(i, i + n))
    rows = []
    for j in d["joins"]:
        t = j["f"] / FPS; near = [i for i, w in enumerate(d["words"]) if abs(w["s"] - t) < .35 or abs(w["e"] - t) < .35]; miss = [d["words"][i]["w"] for i in near if i not in ok]
        if miss: rows.append(f"join at {t:.2f} s: not heard again as written: {' '.join(miss)} | heard there: " + " ".join(w["w"] for w in G if abs(w["s"] - t) < 1))
    r = {"words": len(A), "same": round(len(ok) / max(1, len(A)), 3), "joins": len(d["joins"]), "doubtful": rows}; tell(f"heard again: {len(ok)} of {len(A)} words the same ({r['same']:.0%}); {len(rows)} of {len(d['joins'])} joins doubtful"); [tell(x) for x in rows]; return r
if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if len(a) == 2 and a[0] == "again": again(a[1])
        elif len(a) == 3 and a[0] == "check":
            S = Source(a[1]); P, log = pieces(S, load(a[2])); t = 0
            for p in P: d = (p["b"] - p["a"]) / p["by"]; print(f"{t:6.2f}  raw {p['a']:.2f} to {p['b']:.2f}  " + " ".join(S.T[i]["w"] for i in p["w"])); t += d
            print(f"TOGETHER {t:.1f} s in {len(P)} pieces; gone:", *[f"  {r['from']:.1f} to {r['to']:.1f} {r['why']}: {r['words'][:90]}" for r in log if r["words"] and r["why"] != "not among what is kept"], sep="\n")
        elif len(a) == 3: cut(a[0], load(a[1]), a[2])
        else: print(open(__file__, encoding="utf-8").read().split("\nimport")[0])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
