# WHICH SILENCE IS WHAT? For footage of somebody finding a fault: a wait for a machine's answer is kept, screws and cables are shortened.
#   python quiet.py SEEN                       reads SEEN/seen.json (kit's see.py), measures every stretch without words from 1.5 s on, writes SEEN/quiet.json and quiet.txt
#   python quiet.py plan SEEN plan.json        does this plan cut into a wait? (WRONG lines; free)
#   python quiet.py marks SEEN marks.json      holds the answers against stretches marked by eye: [[from, to, "wait" | "work" | "dead"], ...]
# wait = nobody does anything, the machine is asked and has not answered yet | work = hands are busy | dead = nothing happens and nothing was asked
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit"))
from core import *
LEAST, TAIL = 1.5, 3.5                                                          # s: shorter silences are breathing; the last seconds before the answer that no cut may touch (a shorter wait stays whole)
ASK = re.compile(r"\b(watch|let'?s see|see (if|what)|moment of truth|power (this|it|goes|thing)|(turn|switch)(s|ed|ing)? (it|this|that)?( thing)? ?(back )?on|goes on|boot\w*|go ahead|starting up|start(s|ing)?( it)? up|try(ing)? (to|with|it)|are we (gonna|going)|will it|gonna get|mounts?|run a|to run|print something|when i turn)\b", re.I)
GOT = re.compile(r"^\W*(and )?(so )?(look at (that|this)|nope|no[ ,.]|yes|yeah|yep|hm+|oh|ooh|good enough|there we go|and there|works?|it works|green light|nothing|not |the \w+ (comes|came|lights|will)|that sounds|looks like|you proved|hey|we have|bingo|thing of beauty)", re.I)
def light(a): v = a.max(2); s = v - a.min(2); return ((v > 150) & (s > 90)) | (v > 235)
def measured(d, a, b):
    """how much moves (share of the picture, the camera's own movement taken out) and what lights up in the silence"""
    I = d["film"]; k = 240 / max(I["w"], I["h"]); w, h = round(I["w"] * k / 2) * 2, round(I["h"] * k / 2) * 2; was = None; M, L = [], []
    for p in frames(d["source"], w, h, start=a, n=max(3, int((b - a) * 5)), fps=5, hdr=I["hdr"]):
        g = cv2.GaussianBlur(cv2.cvtColor(p, cv2.COLOR_BGR2GRAY), (0, 0), 1); L.append(float(light(p).mean()))
        if was is not None:
            P = cv2.goodFeaturesToTrack(was, 120, .01, 6); q = was
            if P is not None and len(P) > 8:
                Q, o, _ = cv2.calcOpticalFlowPyrLK(was, g, P, None, winSize=(15, 15), maxLevel=3); o = o.ravel() == 1; T = cv2.estimateAffinePartial2D(P[o], Q[o], ransacReprojThreshold=1.5)[0] if o.sum() > 6 else None
                if T is not None: q = cv2.warpAffine(was, T, (w, h), borderMode=cv2.BORDER_REPLICATE)
            M.append(float((cv2.absdiff(q, g)[4:-4, 4:-4] > 16).mean()))
        was = g
    L = np.array(L or [0.]); n = max(1, len(L) // 4); return {"moves": round(float(np.median(M or [0])), 3), "busy": round(float(np.mean(np.array(M or [0]) > .03)), 2), "lit": round(float(L[-n:].max() - np.median(L[:n])), 4)}
def judged(r):
    """points for a wait. Without a word that asks or answers it is never a wait: a still picture alone says nothing. (The kit's hand finder is not asked: it saw hands in 11 % of a film that is full of them.)"""
    s = 2.0 * r["asked"] + 1.5 * r["answered"] + (1.0 if r["busy"] <= .4 else -1.0 if r["busy"] > .7 else 0) + (1.0 if r["lit"] > .015 else .7 if r["lit"] > .004 else 0) - (.6 if r["b"] - r["a"] > 25 and not r["asked"] else 0)
    return round(s, 1), "wait" if s >= 1.9 and (r["asked"] or r["answered"]) else "dead" if r["busy"] < .15 else "work"
def quiet(seen, tell=print):
    d = load(os.path.join(seen, "seen.json")); T = d["words"]; R = []; ends = [(0., None)] + [(w["e"] if w["e"] - w["s"] < 2 else w["s"] + .4 + .08 * len(w["w"]), i) for i, w in enumerate(T)]      # a "word" of over two seconds hides a silence
    for (e, i) in ends:
        n = 0 if i is None else i + 1; s = T[n]["s"] if n < len(T) else d["film"]["long"]
        if s - e < LEAST: continue
        before = " ".join(w["w"] for w in T[max(0, n - 9):n]); after = " ".join(w["w"] for w in T[n:n + 7]); m = measured(d, e, s); r = {"a": round(e, 2), "b": round(s, 2), "before": before, "after": after, "asked": bool(ASK.search(before)), "answered": bool(GOT.search(after)), **m}; r["points"], r["is"] = judged(r); R.append(r)
    return told(seen, R, tell)
def told(seen, R, tell=print):
    save(os.path.join(seen, "quiet.json"), R); T_ = ["SILENCES FROM 1.5 s ON (raw seconds). wait = the machine is asked and has not answered: KEEP at least its last 3.5 s before the answer, uncut and at its own speed; more when there is room. work = hands are busy: shorten or leave out. dead = leave out.", *[f"{r['a']:7.1f} to {r['b']:7.1f}  {r['b'] - r['a']:4.1f} s  {r['is'].upper():4}  | ...{' '.join(r['before'].split()[-6:])} [ ] {' '.join(r['after'].split()[:5])}..." for r in R]]
    with open(os.path.join(seen, "quiet.txt"), "w", encoding="utf-8") as h: h.write("\n".join(T_) + "\n")
    tell(f"{len(R)} silences: {sum(r['is'] == 'wait' for r in R)} waits, {sum(r['is'] == 'work' for r in R)} work, {sum(r['is'] == 'dead' for r in R)} dead -> quiet.txt"); return R
def guarded(seen, plan):
    """does the plan cut into a wait whose question or answer it keeps? -> WRONG lines"""
    import cutting; S = cutting.Quiet(seen); P, _ = cutting.pieces(S, plan); W_ = [r for r in load(os.path.join(seen, "quiet.json")) if r["is"] == "wait"]; bad = []; kept = lambda t: any(p["a"] - .05 <= t <= p["b"] + .05 for p in P)
    for r in W_:
        if not kept(r["b"] + .15): continue                                    # its answer is not in the short: then the wait need not be
        a = max(r["a"], r["b"] - TAIL) + .25; q = next((p for p in P if p["a"] <= a + .3 and p["b"] >= r["b"]), None)
        if not q: bad.append(f"the wait before \"{' '.join(r['after'].split()[:4])}\" is cut into: keep {{\"at\": [{a - .25:.1f}, ...]}} in one piece up to the answer at {r['b']:.1f} s")
        elif q["by"] != 1: bad.append(f"the wait before \"{' '.join(r['after'].split()[:4])}\" is speeded up; it runs at its own speed")
    return bad
if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a[:1] == ["plan"] and len(a) == 3:
            b = guarded(a[1], load(a[2]))
            if b: raise Wrong("\n  ".join([f"{len(b)} waits are hurt:"] + b))
            print("no wait is cut into")
        elif a[:1] == ["marks"] and len(a) == 3:
            R = load(os.path.join(a[1], "quiet.json")); ok = n = 0; miss = []
            for x, y, k in load(a[2]):
                r = max(R, key=lambda r: min(y, r["b"]) - max(x, r["a"])); h, g = (k == "wait"), (r["is"] == "wait"); n += 1; ok += h == g; miss += [] if h == g else [f"  {r['a']} to {r['b']}: by eye {k}, by numbers {r['is']} ({r['points']}): {json.dumps({q: r[q] for q in ('asked', 'answered', 'moves', 'busy', 'lit')})} ...{r['before'][-40:]} [ ] {r['after'][:30]}"]
            print(f"keep or not: {ok} of {n} like the eye", *miss, sep="\n")
        elif a[:1] == ["again"]:                                               # the same measures, judged by the rule as it is now
            f = os.path.join(a[1], "quiet.json"); R = load(f)
            for r in R: r["asked"], r["answered"] = bool(ASK.search(r["before"])), bool(GOT.search(r["after"])); r["points"], r["is"] = judged(r)
            told(a[1], R)
        elif len(a) == 1: quiet(a[0])
        else: print(open(__file__, encoding="utf-8").read().split("\nimport")[0])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
