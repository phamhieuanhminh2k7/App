"""THE SURFACE: a cut film of a person + a plan of cutaways + the letters, boxes and signs read from a reference -> the finished short. One pass; the person's own sound is untouched.
  python surface.py clips <folder with list.json>             stills of the clips
  python surface.py check base.mp4 clips.json plan.json       WRONG lines, or what lies where
  python surface.py film job.json out.mp4                     the film, out.sheet.jpg, out.check.txt
The surface (all sizes are for a picture of 1080 x 1920; at = middle of the thing, 0 to 1):
{"captions": false | {"font": "narrow", "size": 52, "case": "as said | upper | lower", "text": "#FFFFFF", "ground": "#127C86" or null, "alpha": 1, "corner": 6, "edge": "#101010" or null, "words": 4, "at": [0.5, 0.12]},
 "signs": [{"say": "...", "font": "clean", "size": 46, "text": "#FFFFFF", "ground": "#D93A3A", "corner": 10, "at": [0.5, 0.07], "from": 0, "to": null}],
 "cutaways": {"share": 0.6, "shortest": 1.2, "longest": 5}}
plan: {"cutaways": [{"from": "3: words said", "to": "3: words said", "clip": 7, "start": 0}]}   number of the sentence, colon, words of it"""
import os, sys, re; HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); sys.path[:0] = [os.path.join(APP, "research", "raw to short", "kit")]
from core import *
def sentences(T):
    out, c = [], []
    for i, w in enumerate(T):
        c.append(i)
        if re.search(r"[.!?][\"')]*$", w["w"]) or i + 1 == len(T): out.append(c); c = []
    return out
def told(T): return "\n".join(f"{n}: [{T[c[0]]['s']:.1f}-{T[c[-1]]['e']:.1f}] {' '.join(T[i]['w'] for i in c)}" for n, c in enumerate(sentences(T), 1))
def spot(T, S, x, last=False):
    m = re.match(r"\s*(\d+)\s*:\s*(.+)", str(x))
    if not m or not 1 <= int(m[1]) <= len(S): raise Wrong(f"\"{x}\" is not: number of a sentence (1 to {len(S)}), colon, words of it")
    c = S[int(m[1]) - 1]; w = [plain(q) for q in m[2].split() if plain(q)]; P = [plain(T[i]["w"]) for i in c]
    for k in range(len(P) - len(w) + 1):
        if P[k:k + len(w)] == w: return c[k + len(w) - 1] if last else c[k]
    raise Wrong(f"\"{m[2]}\" is not said in sentence {m[1]}")
def places(base, clips, plan, lim=None):
    d = load(base[:-4] + ".json"); T = d["words"]; S = sentences(T); C = {c["n"]: c for c in load(clips)} if clips else {}; bad, L = [], []; lim = {"share": .8, "shortest": 1., "longest": 6., **(lim or {})}
    for k, r in enumerate(plan or [], 1):
        try:
            a, b = spot(T, S, r["from"]), spot(T, S, r["to"], True); t0 = T[a]["s"] - .05; t1 = T[b]["e"] + .08; nx = T[b + 1]["s"] - .05 if b + 1 < len(T) else d["long"]; t1 = nx if nx - t1 < .5 else t1; c = C.get(int(r["clip"]))
            if not c: bad.append(f"row {k}: there is no clip {r['clip']}; there are 1 to {len(C)}"); continue
            st = float(r.get("start") or 0); n = t1 - t0
            if b < a: bad.append(f"row {k}: it ends before it begins"); continue
            if n < lim["shortest"] - .15: bad.append(f"row {k}: only {n:.1f} s; at least {lim['shortest']} s: take more words")
            if c["long"] - st < n - .1:
                if c["long"] >= n: st = max(0, c["long"] - n)
                else: bad.append(f"row {k}: clip {r['clip']} is {c['long']:.1f} s long, the words take {n:.1f} s: fewer words, or a second clip for the rest"); continue
            if n > lim["longest"] + .5: bad.append(f"row {k}: {n:.1f} s is longer than the longest ({lim['longest']} s): part it in two clips")
            L.append({"a": round(t0 * FPS), "b": round(t1 * FPS), "clip": c, "start": st, "words": " ".join(T[i]["w"] for i in range(a, b + 1))})
        except (Wrong, KeyError, ValueError, TypeError) as e: bad.append(f"row {k}: {e}")
    L.sort(key=lambda x: x["a"])
    for p, q in zip(L, L[1:]):
        if q["a"] < p["b"] - 2: bad.append(f"two clips at once at {q['a'] / FPS:.1f} s: \"{p['words'][:30]}\" and \"{q['words'][:30]}\"")
        elif q["a"] <= p["b"] + 6: p["b"] = q["a"]                             # no flash of the talk between two clips
        elif q["a"] - p["b"] < .8 * FPS: bad.append(f"the talk comes back for only {(q['a'] - p['b']) / FPS:.1f} s at {p['b'] / FPS:.1f} s: let the clips meet, or leave more of the talk")
    used = {}
    for x in L: used[x["clip"]["n"]] = used.get(x["clip"]["n"], 0) + 1
    bad += [f"clip {n} is taken {k} times: once is enough" for n, k in used.items() if k > 1]; share = sum(x["b"] - x["a"] for x in L) / max(1, d["n"] if "n" in d else round(d["long"] * FPS))
    if share > lim["share"] + .08: bad.append(f"the clips cover {share:.0%} of the short; at most {lim['share']:.0%}")
    return d, T, L, bad, share
def face_(name, size):
    f = font(name, size)
    if name == "narrow": f = ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf", int(size)); f.set_variation_by_name("Bold Condensed")
    return f
def plate(t, o):
    """one row or two of letters, each on its own box or bare -> RGBA"""
    t = re.sub(r"[\u2190-\u2bff\ufe0f\U0001F000-\U0001FAFF]", "", t).strip()      # colour signs cannot be drawn with letters: left out, and the builder is told so
    t = t.upper() if o.get("case") == "upper" else t.lower() if o.get("case") == "lower" else t; f = face_(o.get("font", "clean"), o["size"]); s = 0 if not o.get("edge") else max(2, round(o["size"] * .08)); rows = [""]
    for w in t.split():
        if text_size((rows[-1] + " " + w).strip(), f, s)[0] > 920 and rows[-1]: rows.append("")
        rows[-1] = (rows[-1] + " " + w).strip()
    px, py = round(o["size"] * .3), round(o["size"] * .16); lh = round(o["size"] * 1.12) + 2 * py; w = max(text_size(r, f, s)[0] for r in rows) + 2 * px + 4; im = Image.new("RGBA", (int(w), lh * len(rows)), (0, 0, 0, 0)); D = ImageDraw.Draw(im)
    for k, r in enumerate(rows):
        n = text_size(r, f, s)[0] + 2 * px
        if o.get("ground"): D.rounded_rectangle([(w - n) / 2, k * lh, (w + n) / 2, (k + 1) * lh - 1], int(o.get("corner", 6)), fill=(*rgb(o["ground"]), int(255 * float(o.get("alpha", 1)))))
        D.text((w / 2, (k + .5) * lh), r, font=f, anchor="mm", fill=(*rgb(o["text"]), 255), stroke_width=s, stroke_fill=(*rgb(o["edge"]), 255) if s else None)
    return np.array(im)
def lay(a, p, at):
    h, w = p.shape[:2]; x = clampi(at[0] * W - w / 2, 0, max(0, W - w)); y = clampi(at[1] * H - h / 2, 0, H - h); al = p[..., 3:4] / 255.; r = a[y:y + h, x:x + w]; r[:] = (r * (1 - al[:, :r.shape[1]]) + p[:, :r.shape[1], 2::-1] * al[:, :r.shape[1]]).astype(np.uint8); return [x, y, x + w, y + h]
def groups(T, most):
    G, c = [], []
    for i, w in enumerate(T):
        c.append(i); end = i + 1 == len(T) or re.search(r"[.!?,;:]$", w["w"]) or T[i + 1]["s"] - w["e"] > .35 or len(c) >= most
        if end: G.append(c); c = []
    for k in range(len(G) - 1, 0, -1):                                         # no small word alone
        if len(G[k]) == 1 and len(T[G[k][0]]["w"]) < 5 and len(G[k - 1]) <= most and not re.search(r"[.!?]$", T[G[k - 1][-1]]["w"]): G[k - 1] += G[k]; del G[k]
    return [(round(T[g[0]]["s"] * FPS), round(min(T[g[-1] + 1]["s"] if g[-1] + 1 < len(T) else 1e9, T[g[-1]]["e"] + .4) * FPS), " ".join(re.sub(r"[.,;:]+$", "", T[i]["w"]) if i == g[-1] else T[i]["w"] for i in g)) for g in G]
def film(j, to):
    import subprocess
    s = j["surface"]; d, T, L, bad, share = places(j["base"], j.get("clips"), j.get("cutaways"), s.get("cutaways")); n = round(d["long"] * FPS); fix = {}
    if j.get("seen") and os.path.isfile(os.path.join(j["seen"], "reading", "reading.json")): fix = load(os.path.join(j["seen"], "reading", "reading.json")).get("fix") or {}
    for w in T:
        for a, b in fix.items():
            if plain(w["w"]) == plain(a): w["w"] = b + (re.search(r"[.,!?]*$", w["w"])[0])
    cap = s.get("captions"); G = groups(T, int(cap.get("words", 4))) if cap else []; P = [(a, b, plate(t, cap), t) for a, b, t in G]; signs = [(round(float(q.get("from") or 0) * FPS), round(float(q["to"]) * FPS) if q.get("to") else n, plate(q["say"], {"font": "clean", "size": 46, "text": "#FFFFFF", **q}), q) for q in s.get("signs") or [] if q.get("say")]
    x = sound(j["base"], SR, 2); wav(to + ".wav", x); it, cur = None, None; Q = []
    with Film(to, sound=to + ".wav", crf=18) as o:
        for f, a in enumerate(frames(j["base"], W, H)):
            c = next((c for c in L if c["a"] <= f < c["b"]), None)
            if c is not cur: cur, it = c, c and frames(c["clip"]["file"], W, H, start=c["start"], crop="crop='min(iw,ih*9/16)':'min(ih,iw*16/9)'"); hold = None
            if it is not None:
                b = next(it, None); hold = b if b is not None else hold; a = (hold if hold is not None else a).copy()
            else: a = a.copy()
            for f0, f1, p, q in signs:
                if f0 <= f < f1: lay(a, p, q["at"])
            for f0, f1, p, t in P:
                if f0 <= f < f1: lay(a, p, cap.get("at", [.5, .75]))
            o.add(a)
            if f % FPS == FPS // 2: Q.append(cv2.resize(a, (270, 480), interpolation=cv2.INTER_AREA))
    os.remove(to + ".wav"); sheet(Q, [f"{k} s" for k in range(len(Q))], to[:-4] + ".sheet.jpg", 10, 180); cuts = len(d.get("joins") or []) + 2 * len(L)
    rows = [f"{len(L)} of the user's clips cover {share:.0%} of {d['long']:.1f} s; a new picture about every {d['long'] / (cuts + 1):.1f} s"] + [f"LEFT OUT, NOT DONE: {b}" for b in bad] + [f"{c['a'] / FPS:6.2f} to {c['b'] / FPS:6.2f}  clip {c['clip']['n']} over: {c['words']}" for c in L] + [f"SIGN {q['say']}: {a / FPS:.1f} to {b / FPS:.1f}" for a, b, _, q in signs] + [f"{len(P)} subtitles, at most {max([len(t.split()) for *_, t in P] or [0])} words"] + ["", "THE WORDS", told(T)]
    open(to[:-4] + ".check.txt", "w", encoding="utf-8", newline="\n").write("\n".join(rows) + "\n"); print("DONE", to)
def clips(d):
    C, P = [], []
    for k, f in enumerate(load(os.path.join(d, "list.json")), 1): q = probe(f); C.append({"n": k, "file": f, "long": round(q["long"], 2)}); P.append(next(frames(f, 420, round(420 * q["h"] / q["w"] / 2) * 2 if q["w"] >= q["h"] else 746, start=q["long"] / 2, n=1)))
    for k in range(0, len(P), 12): h = min(p.shape[0] for p in P[k:k + 12]); sheet([p[:h] for p in P[k:k + 12]], [str(i + 1) for i in range(k, min(k + 12, len(P)))], f"{d}/sheet {k // 12 + 1}.jpg", 4, 420)
    save(os.path.join(d, "clips.json"), C); print("DONE", len(C))
if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a[0] == "clips": clips(a[1])
        elif a[0] == "check":
            *_, L, bad, share = places(a[1], a[2], load(a[3])["cutaways"], load(a[3]).get("limits"))
            if bad: raise Wrong("\n".join(bad))
            print(f"{len(L)} clips, {share:.0%}")
        elif a[0] == "film": film(load(a[1]), a[2])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
