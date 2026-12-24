# THE CHECK: looks at the FINISHED film (not at what was planned) by numbers and stills, and says in plain words what is wrong and at which second.
#   python check.py film.mp4 [film.places.json] [out.jpg] [--listen]      writes film.check.json, film.check.txt and film.check.jpg (a strip of the whole time, then one still for every fault)
# --listen: the finished film is heard once more and compared with the words that should be in it (about a third of the film's length)
# FAULT = repair it.  LOOK AT = a person or a model with eyes should look at that still.  ok = measured and fine. Nobody has seen it move, and nobody has heard it.
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
from captions import light, ratio, LEAST
STEP = 6                                                                       # pictures between two looks for faces (0.2 s)
STILL = 12                                                                     # so many pictures alike in a row = the film stands (0.4 s)
UNSEEN = ("steady", "by hand")                                                 # moves nobody sees as a move
QUIET_TURNS = ("cut", "soft", "hold")                                          # "zoom cut" is seen
def runs(on, least=1):
    """stretches of True -> [(from, to)]"""
    out, a = [], None
    for i, v in enumerate([*on, False]):
        if v and a is None: a = i
        elif not v and a is not None:
            if i - a >= least: out.append((a, i))
            a = None
    return out
def cover(face, box): return over(face, box) / max(1, area(face))

class Check:
    def __init__(s, film, places=None, tell=print):
        s.film, s.tell, s.lines, s.stills, s.num = film, tell, [], [], {}; places = places or film[:-4] + ".places.json"
        if not os.path.isfile(places): raise Wrong(f"the log of places is missing: {places} (make.py film writes it)")
        s.p = p = load(places); s.first, s.n, s.L = p["first"], p["n"], p["look"]; s.base = p["base"]; s.d = load(s.base[:-4] + ".json"); s.I = probe(film)
        def own(r):                                                            # frames of the log -> frames of this film
            a, b = max(0, r["f0"] - s.first), min(s.n, r["f1"] - s.first); return {**r, "f0": a, "f1": b} if b > a else None
        s.log = [q for r in p["log"] if (q := own(r))]; s.caps = [q for r in p.get("captions") or [] if (q := own(r))]; s.turns = [q for r in p.get("turns") or [] if (q := own(r))]; s.turns = [q for q in s.turns if q["kind"] != "zoom cut"] + [{**q, "f1": min(q["f1"], q["f0"] + 3), "what": "join"} for r in p["log"] if r["what"] == "turn" and r["kind"] == "zoom cut" and r["f0"] >= s.first and (q := own(r))]      # a zoom cut is seen at its cut, not for as long as the camera stands closer
        s.joins = [{**j, "f": j["f"] - s.first} for j in s.d["joins"] if 0 < j["f"] - s.first < s.n]
        s.inserts = [r for r in s.log if r["what"] == "thing" and r.get("mode") == "insert"]; s.things = [r for r in s.log if r["what"] == "thing" and r.get("mode") != "insert" and r["box"] and r["kind"] != "words of a freeze"]; s.notes = [r for r in s.log if r["kind"] == "words of a freeze" and r["box"]]; s.moves = [r for r in s.log if r["what"] == "move"]
    def say(s, how, what, about, f=None, boxes=()):
        """one line of the verdict; f: the picture that shows it"""
        s.lines.append({"verdict": how, "about": about, "says": what, "at": round(f / FPS, 2) if f is not None else None})
        if f is not None and how != "ok": s.stills.append((clampi(f, 0, s.n - 1), how, about, [b for b in boxes if b]))
    def on(s, R, f): return [r for r in R if r["f0"] <= f < r["f1"]]
    def t(s, f): return f"{f / FPS:.1f} s"
    # ----- one walk through the film, one (small) through the base -----
    def walk(s):
        import see; F = see.finder("face"); w, h = 135, 240; small, base, s.face, s.crops = [], [], {}, {}
        want = {}                                                              # captions are read off the picture when all their words are there
        for k, r in enumerate(s.caps): last = max(r["f0"], r["f1"] - 6); fades = s.L["captions"].get("arrive") == "group fade"; want.setdefault(clampi(r["read_at"] - s.first if "read_at" in r else (r["f0"] + last * 3) // 4 if r["f1"] - r["f0"] > 12 and not fades else (r["f0"] + r["f1"]) // 2, 0, s.n - 1), []).append(k)
        for f, a in enumerate(frames(s.film, W, H)):
            if f >= s.n: break
            small.append(cv2.resize(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (w, h), interpolation=cv2.INTER_AREA))
            if f % STEP == 0: s.face[f] = [[b[0] * W, b[1] * H, b[2] * W, b[3] * H] for q in see.faces(F, cv2.resize(a, (W // 2, H // 2), interpolation=cv2.INTER_AREA)) for b in [q["box"]]]
            for k in want.get(f, []): s.crops[k] = s.letters(a, s.caps[k]); s.crops[k]["f"] = f
        s.got = len(small)
        for a in frames(s.base, w, h, start=max(0, s.first / FPS - .004), n=s.n, gray=True): base.append(a)
        while len(base) < len(small): base.append(base[-1] if base else small[len(base)])
        s.small, s.under = np.array(small, np.float32), np.array(base[:len(small)], np.float32); s.finder = F
    def free(s, f):
        """where the footage itself is to be seen at frame f (small picture): not under captions and things"""
        m = np.ones((240, 135), bool)
        for r in s.on(s.caps, f) + s.on(s.things, f) + s.on(s.notes, f): b = [v / 8 for v in grown(r["box"], .06)]; m[max(0, int(b[1])):int(b[3]) + 1, max(0, int(b[0])):int(b[2]) + 1] = False
        return m if m.sum() > 3000 else np.ones((240, 135), bool)
    def finished(s, c):
        """a colour (BGR) as the finish of the look leaves it"""
        q = s.L["finish"]; c = np.clip((c - 118) * q["contrast"] + 118, 0, 255); g = c @ np.array([.114, .587, .299], np.float32); return np.clip(g + (c - g) * q["saturation"], 0, 255).astype(np.float32)
    def leaks(s, m):
        """parts of the ground that have the letters' colour: they run out over the edge of the word's box; letters do not"""
        n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8); h, w = m.shape; bad = [i for i in range(1, n) if st[i][0] == 0 or st[i][1] == 0 or st[i][0] + st[i][2] >= w or st[i][1] + st[i][3] >= h]; return np.isin(lab, bad)
    def letters(s, a, r):
        """the letters of a caption as they stand in the picture: {contrast, high (px of the tallest), there (share of the words whose letters are found)}"""
        C, Hh, there = [], [], []; ink = [s.finished(np.array(c[::-1], np.float32)) for c in r.get("ink") or [[255, 255, 255]]]; pad = 3 + int(s.L["captions"].get("edge", 0) * r.get("size", 0) * .7)
        for b in r.get("word_boxes") or [r["box"]]:
            x0, y0, x1, y1 = [int(v) for v in (max(0, b[0] - pad), max(0, b[1] - 1 - pad // 2), min(W, b[2] + pad), min(H, b[3] + 1 + pad // 2))]
            if x1 - x0 < 6 or y1 - y0 < 6: there.append(False); continue
            c = a[y0:y1, x0:x1].astype(np.float32); l = light(c, True); near = np.min([np.abs(c - i).max(2) for i in ink], 0); m = near < 62                      # the planned colour, as the finish of the look and the film's packing leave it
            if m.mean() < .03:                                                 # another colour than planned: the two groups of light in the box
                v = np.clip(l ** .45 * 255, 0, 255).astype(np.uint8); _, o = cv2.threshold(v, 0, 1, cv2.THRESH_BINARY + cv2.THRESH_OTSU); m = o.astype(bool); m = m if m.mean() < .5 else ~m
            if m.mean() > .72 or m.mean() < .01: there.append(m.mean() > .72); C += [1.] if m.mean() > .72 else []; continue
            if (out := s.leaks(m)).sum() < .6 * m.sum() or m.sum() - out.sum() > .12 * m.size: m = m & ~out
            K = lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q)); u = m.astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(u, connectivity=8); rows = []; every = cv2.dilate(u, K(5)) > 0
            for i in range(1, n):                                              # letter by letter: how light it is, how light the rim of ground round it is
                if st[i][4] < max(30, .05 * m.sum()): continue
                x, y, w, h = st[i][:4]; c = np.s_[max(0, y - 8):y + h + 8, max(0, x - 8):x + w + 8]; o = (lab[c] == i).astype(np.uint8); ring = (cv2.dilate(o, K(13)) > 0) & ~every[c]; core_ = cv2.erode(o, K(3)) > 0; core_ = core_ if core_.sum() > 20 else o > 0; lc = l[c]
                if ring.sum() < 20: rows.append((1., st[i][4])); continue
                t, mid = float(np.median(lc[core_])), float(np.median(lc[ring])); worst = float(np.percentile(lc[ring], 85 if t > mid else 15)); rows.append((ratio(t, worst) if (t > worst) == (t > mid) else 1., st[i][4]))
            if not rows: there.append(False); continue
            rows.sort(); part = np.cumsum([q[1] for q in rows]); C.append(rows[int(np.searchsorted(part, .25 * part[-1]))][0]); ys = np.nonzero(m.sum(1) > 1)[0]; Hh.append(int(ys[-1] - ys[0] + 1)); there.append(True)
        return {"contrast": round(min(C), 1) if C else 0., "middle": round(float(np.median(C)), 1) if C else 0., "high": max(Hh) if Hh else 0, "there": round(sum(there) / max(1, len(there)), 2)}
    # ----- the lines -----
    def faces(s):
        bad = {}
        for f, F in s.face.items():
            if s.on(s.inserts, f): continue
            for r, what in [(r, "thing") for r in s.on(s.things + s.notes, f) if r.get("mode") != "behind"] + [(r, "caption") for r in s.on(s.caps, f)]:
                for k, b in enumerate(F):
                    c = cover(b, r["box"])
                    if c > .04: bad.setdefault((what, r["f0"], r.get("kind") or r["words"], k > 0), []).append((c, f, b, r["box"]))
        for (what, f0, name, other), L in sorted(bad.items(), key=lambda q: q[0][1]):
            c, f, b, x = max(L, key=lambda q: q[0]); many = len(L) > 1 or c > .3; s.say("FAULT" if c > .12 and many and not other else "LOOK AT", f"{s.t(f)}: the {what} \"{name}\" lies on {'another' if other else 'the'} face ({c:.0%} of it covered)", "face", f, [b, x])
        # a face the base film shows and the finished film does not: something lies on it, wherever the log says it lies
        gone = [f for f, F in s.face.items() if not F and s.d["face"][clampi(f + s.first, 0, len(s.d["face"]) - 1)] and not s.on(s.inserts, f) and not s.on(s.turns, f)]; import see; sure = []
        for f in gone:
            a = next(frames(s.base, W // 2, H // 2, start=max(0, (f + s.first) / FPS - .004), n=1), None)
            if a is not None and see.faces(s.finder, a): sure.append(f)
        for a, b in runs([f in sure for f in range(0, s.got, STEP)], 2):
            f = (a + b) // 2 * STEP; T = [r for r in s.on(s.things + s.moves + s.notes, f)]; laid = [r for r in T if r["what"] == "thing"]; name = ", ".join(r["kind"] for r in T); s.say("FAULT" if b - a > 2 and (laid or not T) else "LOOK AT", f"{s.t(a * STEP)} to {s.t(b * STEP)}: the raw film shows a face here, the finished film does not" + (f" (there: {name})" if name else " (nothing in the log lies there)"), "face", f, [r["box"] for r in laid])
        s.finder.close(); s.num["looked for faces"] = len(s.face); s.num["face found"] = sum(bool(F) for F in s.face.values())
    def pictures(s):
        S, B = s.small, s.under; n = len(S); M = [s.free(f) for f in range(n)]; mean = lambda A, f: float(A[f][M[f]].mean()); std = lambda A, f: float(A[f][M[f]].std())
        dark = [mean(S, f) < 9 and std(S, f) < 6 for f in range(n)]; flat = [not dark[f] and std(S, f) < 5 and not s.on(s.inserts, f) for f in range(n)]
        for name, on in (("black", dark), ("nearly empty (one colour)", flat)):
            for a, b in runs(on, STILL):
                f = (a + b) // 2; raw = np.mean([mean(B, g) < 14 and std(B, g) < 8 if name == "black" else std(B, g) < 7 for g in range(a, b)]); s.say("LOOK AT" if raw > .8 else "FAULT", f"{s.t(a)} to {s.t(b)}: the picture is {name}" + ("; the raw film itself is so there: say it in words on the screen or cut it" if raw > .8 else ""), "picture", f)
        dif = lambda A, f: float(np.abs(A[f] - A[f - 1])[M[f] & M[f - 1]].mean()); D = np.array([9.] + [dif(S, f) for f in range(1, n)]); R = np.array([9.] + [dif(B, f) for f in range(1, n)]); s.dif = D
        plan = [bool([r for r in s.on(s.moves, f) if r["kind"] == "freeze"] or s.on(s.inserts, f)) for f in range(n)]; stand = [D[f] < .05 or D[f] < .12 * R[f] for f in range(n)]
        for a, b in runs([stand[f] and not plan[f] and not dark[f] for f in range(n)], STILL):
            raw = float(np.mean(R[a:b] < .05)); s.say("LOOK AT" if raw > .7 else "FAULT", f"{s.t(a)} to {s.t(b)}: the picture stands still ({(b - a) / FPS:.1f} s)" + ("; the raw film itself stands there" if raw > .7 else " and no freeze was planned"), "picture", (a + b) // 2)
        for a, b in runs([stand[f] and bool(s.on(s.inserts, f)) for f in range(n)], 75): s.say("LOOK AT", f"{s.t(a)} to {s.t(b)}: an insert stands without any movement for {(b - a) / FPS:.1f} s", "picture", (a + b) // 2)
        G = [cv2.resize(x, (45, 80), interpolation=cv2.INTER_AREA) for x in B]; s.shots = [f for f in range(1, n) if abs(G[f] - G[f - 1]).mean() > 16 and R[f] > 2.2 * np.median(R[max(1, f - 6):f + 7])]                                        # cuts one really sees: another picture, not the same one a little on
        if not any(q["about"] == "picture" for q in s.lines): s.say("ok", "no black, empty or standing picture longer than 0.4 s", "picture")
    def captions(s):
        if not s.caps: s.say("ok", "no captions in this film", "captions"); return
        low, out = [], 0
        for k, r in enumerate(s.caps):
            b, q, name = r["box"], s.crops.get(k), f"\"{r['words'][:50]}\""
            if q is None or not 0 <= r.get("read_at", s.first) - s.first < s.n: continue           # cut off by the end of the film: nobody is meant to read it
            f = q["f"]; long = (r["f1"] - r["f0"]) / FPS; n = len(r["words"].split()); size = r.get("size", 99)
            if b[0] < SAFE[0] - 4 or b[1] < SAFE[1] - 4 or b[2] > SAFE[2] + 4 or b[3] > SAFE[3] + 4: s.say("FAULT", f"{s.t(f)}: the caption {name} reaches out of the safe area (its box {b}, safe is {list(SAFE)}): the phone app's own buttons and text lie there", "captions", f, [b, list(SAFE)]); out += 1
            if q["there"] < .7: s.say("LOOK AT", f"{s.t(f)}: the caption {name} is in the log but its letters are not found in the picture ({q['there']:.0%} of its words)", "captions", f, [b])
            elif q["contrast"] < 4.5: s.say("FAULT" if q["contrast"] < 3 or q["middle"] < 4.5 else "LOOK AT", f"{s.t(f)}: the caption {name} is hard to read: contrast {q['contrast']} (worst word), {q['middle']} (usual word); at least 4.5 is wanted", "captions", f, [b])
            if size < LEAST or q["high"] and q["high"] < 26 and re.search(r"[A-Zbdfhklt0-9]", r["words"]): s.say("FAULT", f"{s.t(f)}: the caption {name} is small: letters of {size} px, {q['high']} px high in the picture; at least {LEAST} is wanted", "captions", f, [b])
            if 0 < r["f0"] and r["f1"] < s.n and (long < .16 or n / long > 9 and long < .3): low.append((f, name, long, n))
        for f, name, long, n in low[:6]: s.say("LOOK AT", f"{s.t(f)}: the caption {name} is there for {long:.2f} s only ({n / long:.0f} words a second)", "captions", f)
        Q = [q for q in s.crops.values() if q["there"] >= .7]; fast = sorted(len(r["words"].split()) / ((r["f1"] - r["f0"]) / FPS) for r in s.caps); s.num.update({"captions": len(s.caps), "contrast, worst": min((q["contrast"] for q in Q), default=None), "contrast, usual": float(np.median([q["middle"] for q in Q])) if Q else None, "lowest letters px": min((q["high"] for q in Q if q["high"]), default=None), "caption words a second, usual": round(fast[len(fast) // 2], 1)}); hops = sum(abs(a["place"] - b["place"]) > .02 for a, b in zip(s.caps, s.caps[1:]) if "place" in a and b["f0"] - a["f1"] < 15); s.num["captions change their height"] = hops
        if hops > max(3, .2 * len(s.caps)): s.say("LOOK AT", f"the captions change their height {hops} times in {len(s.caps)} groups", "captions")
        if not any(q["about"] == "captions" for q in s.lines): s.say("ok", f"{len(s.caps)} captions: inside the safe area, contrast {s.num['contrast, worst']} or more, letters {s.num['lowest letters px']} px high or more", "captions")
    def movement(s):
        lim, n, mins = s.L["limits"], s.n, s.n / FPS / 60; ev = [r for r in s.moves if r["kind"] not in UNSEEN] + [r for r in s.log if r["what"] == "thing" and r["kind"] != "words of a freeze"] + [r for r in s.turns if r["kind"] not in QUIET_TURNS and r["what"] not in ("insert", "leave")]
        busy = np.zeros(n, bool)
        for r in s.moves + s.things + s.inserts + s.turns:
            if r["kind"] not in UNSEEN and r["kind"] not in QUIET_TURNS: busy[r["f0"]:r["f1"]] = True
        for f in s.shots: busy[max(0, f - 1):f + 2] = True
        s.empty = runs(~busy, 1); a, b = max(s.empty, key=lambda q: q[1] - q[0], default=(0, 0)); longest, most = (b - a) / FPS, lim["still_at_most"]; sec = [t for t in range(int(n / FPS)) if not busy[t * FPS:(t + 1) * FPS].any()]; s.num.update({"seconds with nothing": sec, "longest stretch with nothing": round(longest, 1), "events": len(ev), "events a minute": round(len(ev) / mins, 1), "cuts one sees": len(s.shots)})
        for a, b in s.empty:
            if (b - a) / FPS > most: s.say("FAULT", f"{s.t(a)} to {s.t(b)}: NOTHING happens for {(b - a) / FPS:.1f} s: no move, thing, turn or cut one sees (this look allows {most:.0f} s)", "movement", (a + b) // 2)
        lo, hi = lim["moves_a_minute"]; k = len(ev)
        if k > hi * mins + 1: s.say("FAULT" if k > 1.25 * hi * mins + 2 else "LOOK AT", f"too busy: {k} moves, things and turns = {k / mins:.0f} a minute; the look \"{s.L['name']}\" bears {lo} to {hi}", "movement", ev[len(ev) // 2]["f0"] + 3)
        elif k < lo * mins - 1: s.say("FAULT" if k < .5 * lo * mins else "LOOK AT", f"too little: {k} moves, things and turns = {k / mins:.0f} a minute; the look \"{s.L['name']}\" wants {lo} to {hi}", "movement")
        share = sum(r["f1"] - r["f0"] for r in s.inserts) / n; s.num["share of inserts"] = round(share, 2)
        if share > lim["inserts_share"] + .02: s.say("LOOK AT", f"inserts hide the footage for {share:.0%} of the time; the look bears {lim['inserts_share']:.0%}", "movement")
        cnt = [len(s.on(s.things + s.inserts, f)) for f in range(n)]
        for a, b in runs([c > lim["things_at_once"] for c in cnt], 6): s.say("LOOK AT", f"{s.t(a)} to {s.t(b)}: {max(cnt[a:b])} things at once; the look bears {lim['things_at_once']}", "movement", (a + b) // 2, [r["box"] for r in s.on(s.things, (a + b) // 2)])
        if not any(q["about"] == "movement" for q in s.lines): s.say("ok", f"{k / mins:.0f} moves, things and turns a minute; the longest time without any is {longest:.1f} s", "movement")
    def hearing(s):
        x2 = sound(s.film, SR, 2)
        if not len(x2): s.say("FAULT", "there is no sound in the film", "sound"); return
        x = x2.mean(1); lev = levels(x, SR, .005, .01); at = lambda a, b: lev[clampi(a / .005, 0, len(lev) - 1):clampi(b / .005, 1, len(lev)) + 1]; talk = float(np.percentile(lev, 90)); floor = float(np.percentile(lev, 5)); by = sound(s.base, SR, 1); bl = levels(by, SR, .005, .01); btalk = float(np.percentile(bl, 90)); bfl = float(np.percentile(bl, 5)); at_b = lambda a, b: bl[clampi(a / .005, 0, len(bl) - 1):clampi(b / .005, 1, len(bl)) + 1]; bad = []
        words = s.d["words"]; s.loud = []
        for j in s.joins:                                                      # just beside the join (not on it: every join is faded for 6 thousandths): is a voice cut off?
            t = j["f"] / FPS; T = t + s.first / FPS; side = [float(np.mean(at(t - .045, t - .018))) - talk, float(np.mean(at(t + .01, t + .036))) - talk]; raw = [float(np.mean(at_b(T - .045, T - .018))) - btalk, float(np.mean(at_b(T + .01, T + .036))) - btalk]; top = max(side); in_base = max(raw); word = next((w["w"] for w in words if w["s"] + .04 < T < w["e"] - .04), None) or (next((w["w"] for w in words if abs((w["e"] if raw[0] >= raw[1] else w["s"]) - T) < .09), None)); quiet = in_base < -17 or in_base + btalk < bfl + 5
            if quiet: continue
            s.loud.append(j["f"]); hard = bool(word) and in_base > -11.5 and top > -14; s.say("FAULT" if hard else "LOOK AT", f"{t:.2f} s: the join " + (f"cuts into the word \"{word}\" or its last sound" if hard else "is not in silence" + (f" (near \"{word}\")" if word else " (no word is written there: a noise, a breath, or a word that was not heard)")) + f": the voice is only {-in_base:.0f} dB under its usual level right beside it; wanted is 17", "sound", j["f"])
        peak = db(np.abs(x2).max()); clip = int((np.abs(x2) > .999).sum()); s.num.update({"peak dB": round(peak, 1), "samples at the top": clip, "talk level dB": round(talk, 1), "joins": len(s.joins), "joins not in silence": len(s.loud)})
        if clip > 60: s.say("LOOK AT", f"the sound hits the top {clip} times (peak {peak:.1f} dB)" + ("; the raw film does so too" if (np.abs(by) > .99).sum() > 30 else ""), "sound")
        sm = np.convolve(lev, np.ones(5) / 5, "same"); still = [(a * .005, b * .005) for a, b in runs(sm < max(talk - 30, min(floor + 3, talk - 20)), 200)]; s.num["silences over 1 s"] = [[round(a, 1), round(b, 1)] for a, b in still]
        for a, b in still[:5]: s.say("LOOK AT", f"{a:.1f} to {b:.1f} s: {b - a:.1f} s of silence", "sound", int((a + b) / 2 * FPS))
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", s.film, "-vn", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace", **QUIET).stderr; m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); s.num["loudness LUFS"] = float(m[-1]) if m else None
        if m and (float(m[-1]) < -24 or float(m[-1]) > -9): s.say("LOOK AT", f"loudness {m[-1]} LUFS; phone apps play about -14", "sound")
        if not any(q["about"] == "sound" for q in s.lines): s.say("ok", f"{len(s.joins)} joins in silence, no silence over 1 s; peak {peak:.1f} dB, loudness {m[-1] if m else '?'} LUFS (numbers only: nobody has listened)", "sound")
    def listen(s):
        """as cut.again, on the finished sound"""
        import difflib, see; G = see.hear(s.film, sound(s.film, 16000)); W_ = [w for w in s.d["words"] if s.first / FPS <= (w["s"] + w["e"]) / 2 < (s.first + s.n) / FPS]; A, B = [plain(w["w"]) for w in W_], [plain(w["w"]) for w in G]; ok = set()
        for i, j, n in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks(): ok |= set(range(i, i + n))
        s.num["words heard again"] = f"{len(ok)} of {len(A)}"; bad = 0
        for j in s.joins:
            t = (j["f"] + s.first) / FPS; miss = [w["w"] for i, w in enumerate(W_) if i not in ok and min(abs(w["s"] - t), abs(w["e"] - t)) < .35]
            if miss: bad += 1; s.say("LOOK AT", f"{j['f'] / FPS:.2f} s: heard again, the words at this join are not the same: {' '.join(miss)} | heard: " + " ".join(w["w"] for w in G if abs(w["s"] - j["f"] / FPS) < 1), "words", j["f"])
        if len(ok) < .85 * len(A): s.say("LOOK AT", f"only {len(ok)} of {len(A)} words are heard again as written", "words")
        elif not bad: s.say("ok", f"heard again: {len(ok)} of {len(A)} words the same, none lost at a join", "words")
    def whole(s):
        long = s.I["long"]; s.num["long"] = long
        if abs(s.got - s.n) > 2: s.say("FAULT", f"the film has {s.got} pictures, the plan wanted {s.n}", "length")
        if (s.I["w"], s.I["h"]) != (W, H): s.say("FAULT", f"the film is {s.I['w']} x {s.I['h']}, wanted is {W} x {H}", "length")
        s.say(*(("LOOK AT", f"{long:.1f} s long: " + ("very short" if long < 7 else "long for a short; most people are gone after 60 s")) if long < 7 or long > 75 else ("ok", f"{long:.1f} s long")), "length")
    # ----- the picture of it -----
    def strip(s, wide):
        """the whole time as one picture: rows of moves, things, inserts, turns, captions, joins, and the seconds in which nothing happens (red)"""
        left, rh = 110, 24; rows = [("moves", [r for r in s.moves], (90, 200, 255)), ("things", s.things + s.notes, (120, 220, 120)), ("inserts", s.inserts, (255, 170, 90)), ("turns", s.turns, (240, 130, 240)), ("captions", s.caps, (150, 150, 150))]; a = np.full((rh * 7 + 34, wide, 3), 24, np.uint8); X = lambda f: int(left + f / max(1, s.n) * (wide - left - 12)); w = lambda t, x, y, c=(235, 235, 235), z=.42: cv2.putText(a, t, (int(x), int(y)), cv2.FONT_HERSHEY_SIMPLEX, z, c, 1, cv2.LINE_AA)
        for k, (name, R, c) in enumerate(rows):
            y = k * rh + 6; w(name, 6, y + 15)
            for i, r in enumerate(R):
                x0, x1 = X(r["f0"]), max(X(r["f0"]) + 3, X(r["f1"]) - 1); faint = r.get("kind") in UNSEEN + QUIET_TURNS; cv2.rectangle(a, (x0, y), (x1, y + rh - 7), tuple(v // 3 for v in c) if faint else c, -1)
                if name != "captions" and x1 - x0 > 8 * len(str(r.get("kind", ""))): w(str(r["kind"]), x0 + 3, y + 13, (20, 20, 20), .38)
        y = 5 * rh + 6; w("joins", 6, y + 15); [cv2.line(a, (X(j["f"]), y), (X(j["f"]), y + rh - 7), (60, 60, 255) if j["f"] in getattr(s, "loud", []) else (255, 255, 255) if any(abs(f - j["f"]) < 3 for f in s.shots) else (130, 130, 130), 2) for j in s.joins]
        y = 6 * rh + 6; w("nothing", 6, y + 15); m = s.L["limits"]["still_at_most"]; [cv2.rectangle(a, (X(p), y), (max(X(p) + 1, X(q) - 1), y + rh - 7), (50, 50, 230) if (q - p) / FPS > m else (70, 70, 110), -1) for p, q in s.empty]
        for t in range(0, int(s.n / FPS) + 1, 5 if s.n > 600 else 2): w(f"{t}", X(t * FPS) - 4, a.shape[0] - 8, (170, 170, 170), .38); cv2.line(a, (X(t * FPS), 0), (X(t * FPS), a.shape[0] - 22), (55, 55, 55), 1)
        return a
    def picture(s, out, most=24):
        L = sorted(s.stills, key=lambda q: (q[1] != "FAULT", q[0]))[:most]; P = []
        for f, how, about, B in sorted(L, key=lambda q: q[0]):
            a = next(frames(s.film, W, H, start=max(0, f / FPS - .004), n=1), None)
            if a is None: continue
            a = a.copy()
            for b in B: cv2.rectangle(a, (int(max(4, b[0])), int(max(4, b[1]))), (int(min(W - 5, b[2])), int(min(H - 5, b[3]))), (40, 40, 255) if how == "FAULT" else (0, 200, 255), 7)
            P.append((a, f"{f / FPS:.1f}s {how} {about}"))
        wide = 1600; top = s.strip(wide)
        if P: sheet([p for p, _ in P], [n for _, n in P], out, 8, 194); low = cv2.imdecode(np.fromfile(out, np.uint8), cv2.IMREAD_COLOR); full = np.full((top.shape[0] + 10 + low.shape[0], max(wide, low.shape[1]), 3), 24, np.uint8); full[:top.shape[0], :wide] = top; full[top.shape[0] + 10:, :low.shape[1]] = low; top = full
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); cv2.imencode(".jpg", top, [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tofile(out)
    def run(s, out=None, listen=False):
        s.walk(); s.whole(); s.faces(); s.pictures(); s.captions(); s.movement(); s.hearing(); listen and s.listen()
        if not any(q["about"] == "face" for q in s.lines): s.say("ok", f"nothing lies on a face ({s.num['face found']} of {s.num['looked for faces']} looked-at pictures show one)", "face")
        order = {"FAULT": 0, "LOOK AT": 1, "ok": 2}; s.lines.sort(key=lambda q: (order[q["verdict"]], q["at"] or 0)); out = out or s.film[:-4] + ".check.jpg"; s.picture(out); n = {k: sum(q["verdict"] == k for q in s.lines) for k in order}; text = [f"{os.path.basename(s.film)} ({s.L['name']}): {n['FAULT']} faults, {n['LOOK AT']} to look at", *[f"{q['verdict']:7} {q['says']}" for q in s.lines], "NUMBERS " + "; ".join(f"{k}: {v}" for k, v in s.num.items())]
        save(s.film[:-4] + ".check.json", {"film": s.film, "look": s.L["name"], "count": n, "lines": s.lines, "numbers": s.num, "sheet": out})
        with open(s.film[:-4] + ".check.txt", "w", encoding="utf-8") as h: h.write("\n".join(text) + "\n")
        s.tell("\n".join(text)); return s.lines
def check(film, places=None, out=None, listen=False, tell=print): return Check(film, places, tell).run(out, listen)
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a: print(open(__file__, encoding="utf-8").read().split("\nimport")[0])
    else:
        try: R = check(a[0], next((x for x in a[1:] if x.endswith(".json")), None), next((x for x in a[1:] if x.lower().endswith((".jpg", ".png"))), None), "--listen" in sys.argv); sys.exit(2 if any(q["verdict"] == "FAULT" for q in R) else 0)
        except Wrong as e: print("WRONG:", e); sys.exit(1)
