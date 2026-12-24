# FINDING THE STEPS of somebody who makes something: where the hands have FINISHED one. By the words and, where nobody speaks, by the picture.
#   python steps_find.py SEEN raw.mp4 [from to]        writes SEEN/steps.json and SEEN/steps.txt: a row for each likely end of a step, with what speaks for it. Read it beside seen.txt; it proposes, it does not decide
#   python steps_find.py score SEEN truth.json [within] how well it works against steps marked by eye: {"ends": [seconds], "from": s, "to": s}
# What speaks for an end: WORDS "there we go", "perfect", "nice and tight" (closes) | "okay, now we're going to", "next" (opens the next) | PICTURE the hands leave the bench and it lies still | the bench looks different after the work than before it | the film's own cut to another place
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *
RATE = 4; NEAR = 4.0
CLOSES = r"(there (we|you) go|there it is|here (we|you) go|perfect|that's (it|good|done|nice)|all done|done|just like that|look at (that|those)|nice and \w+|close enough|good enough|we're (done|good)|beautiful|simple|easy|super easy|cool|got it|it's done|the time is up)"
OPENS = r"((ok|okay|all right|alright|right|great|good|and|so|cool)[ ,.]*)*(now|next|first|then|lastly|finally|last but not least|the (next|last|first|final) (step|thing|one)|we're going to|we're gonna|i'm going to|i'm gonna|you're going to|you're gonna|let's|we need to|we'll|we can|it's time|time to|it has|it's been|these have)"
def by_words(T):
    """-> [(second, weight, why)]: where one says that something is finished, or begins the next"""
    R = []; st = 0
    for i, w in enumerate(T):
        end = w["gap"] > .45 or re.search(r"[.!?]$", w["w"]) or i + 1 == len(T)
        if not end: continue
        s = T[st:i + 1]; t = " ".join(re.sub(r"[^\w' ]", "", x["w"]) for x in s).lower(); before = T[st]["s"] - (T[st - 1]["e"] if st else 0)
        if m := re.match(OPENS + r"\b", t): head = t[:m.end()]; strong = re.search(r"\b(ok|okay|all right|alright|next|first|lastly|finally|time|last|been|have)\b", head); R.append((s[0]["s"], (.55 if strong else .2) + min(.35, before * .12), f"opens: \"{' '.join(x['w'] for x in s[:7])}\""))
        if m := re.search(r"\b" + CLOSES + r"$", t) or (len(s) <= 5 and re.search(r"\b" + CLOSES + r"\b", t)): R.append((s[-1]["e"], .4 + min(.3, w["gap"] * .12), f"closes: \"{' '.join(x['w'] for x in s[-5:])}\""))
        st = i + 1
    return R
def by_picture(f, a, b, tell=print):
    """-> [(second, weight, why)] from hands (MediaPipe), movement, and how the bench looks when it lies still"""
    import see; H_ = see.finder("hand"); X, hands, mv, last = [], [], [], None
    for i, p in enumerate(frames(f, 320, 180, start=a, fps=RATE, n=int((b - a) * RATE))):
        g = cv2.GaussianBlur(cv2.cvtColor(p, cv2.COLOR_BGR2GRAY), (0, 0), 1.5).astype(np.float32); mv.append(float(np.mean(np.abs(g - last) > 9)) if last is not None else 0.); last = g; X.append(cv2.resize(p, (32, 18), interpolation=cv2.INTER_AREA).astype(np.float32)); r = H_.detect(see.picture(p)); hands.append(len(r.hand_landmarks) > 0)
        if i % 600 == 599: tell(f"{a + i / RATE:.0f} s looked at")
    n = len(X); mv = np.array(mv); hd = np.array(hands, float); X = np.array(X); hd = np.convolve(np.pad(hd, 1, "edge"), np.ones(3) / 3, "valid") > .5; R = []; diff = lambda i, j: float(np.mean(np.abs(X[i] - X[j]))) if 0 <= i < n and 0 <= j < n else 0.
    cut = np.array([0.] + [diff(i - 1, i) for i in range(1, n)]); usual = np.percentile(cut, 90) if n else 0; C = [i for i in range(1, n) if cut[i] > max(16, usual * 2.2) and cut[i] == cut[max(0, i - 2):i + 3].max()]
    still = mv < max(.03, float(np.percentile(mv, 30))); base = 0
    for i in C:
        if (i - base) / RATE >= 3: R.append((a + i / RATE, .35, "the film cuts to another picture")); base = i
    lo = 0
    for i in range(1, n - 3):
        if hd[i - 1] and not hd[i:i + 3].any():
            work = 0; j = i - 1
            while j > 0 and (hd[max(0, j - 4):j + 1].any()) and j not in C: j -= 1; work += 1
            if work / RATE >= 2.5: d = diff(max(0, j - 1), min(n - 1, i + 2)); R.append((a + i / RATE, .2 + min(.4, d / 60) + (.15 if still[i:i + 4].mean() > .5 else 0), f"the hands leave after {work / RATE:.0f} s of work" + (", the bench looks different" if d > 12 else "")))
    i = 0
    while i < n:
        if still[i]:
            j = i
            while j < n and still[j]: j += 1
            if (j - i) / RATE >= 1. and i / RATE > 2 and mv[max(0, i - 12):i].mean() > .06: R.append((a + i / RATE, .25, f"all lies still for {(j - i) / RATE:.0f} s after work"))
            i = j
        i += 1
    return R, {"hands_share": round(float(hd.mean()) if n else 0, 2), "cuts": [round(a + c / RATE, 2) for c in C]}
def joined(R, least=.5, near=NEAR):
    """what lies within `near` seconds speaks for the same end: weights add up; the end is the last sign that closes, or just before the first that opens"""
    out = []; R = sorted(R)
    while R:
        k = max(range(len(R)), key=lambda q: sum(r[1] for r in R if abs(r[0] - R[q][0]) <= near / 2)); t = R[k][0]; G = [r for r in R if abs(r[0] - t) <= near / 2 + .01]; R = [r for r in R if r not in G]; best = {}
        for r in G: key = r[2].split(":")[0].split(" ")[0:2]; key = tuple(key); best[key] = max(best.get(key, 0), r[1])
        w = sum(best.values())
        if w >= least: out.append({"at": round(float(np.average([r[0] for r in G], weights=[r[1] for r in G])), 1), "sure": round(min(1, w), 2), "why": [r[2] for r in G]})
    return sorted(out, key=lambda r: r["at"])
def compared(found, truth, within):
    """each step marked by eye may be met once, by the nearest -> met, wanted, found"""
    F = sorted(found); T = sorted(truth); pairs = sorted((abs(f - t), i, j) for i, f in enumerate(F) for j, t in enumerate(T) if abs(f - t) <= within); a, b = set(), set()
    for d, i, j in pairs:
        if i not in a and j not in b: a.add(i); b.add(j)
    return len(b), len(T), len(F), [t for j, t in enumerate(T) if j not in b], [f for i, f in enumerate(F) if i not in a]
def main(a):
    if len(a) < 2: print(open(__file__, encoding="utf-8").read().split("\nimport")[0]); return
    if a[0] == "score":
        D = load(os.path.join(a[1], "steps.json")); Z = load(a[2]); w = float(a[3]) if len(a) > 3 else 5.; t0, t1 = Z.get("from", 0), Z.get("to", 10 ** 9); inside = lambda R: [r for r in R if t0 <= r[0] <= t1]; W_, P = inside([tuple(r) for r in D["words"]]), inside([tuple(r) for r in D["picture"]]); T = [t for t in Z["ends"] if t0 <= t <= t1]; span_ = min(t1, D["long"]) - t0
        print(f"{len(T)} ends marked by eye between {t0:.0f} and {min(t1, D['long']):.0f} s; met = within {w:.0f} s")
        for name, R, least in (("words alone", W_, .5), ("picture alone", P, .35), ("picture alone, sure", P, .5), ("both", W_ + P, .5), ("both, sure", W_ + P, .8)):
            F = [r["at"] for r in joined(R, least)]; m, n, k, lost, false = compared(F, T, w); r = np.random.default_rng(1); luck = np.mean([compared(list(r.uniform(t0, t0 + span_, k)), T, w)[0] for _ in range(200)]) if k else 0
            print(f"  {name:20s} finds {m} of {n} ({m / max(1, n):.0%}); {k} proposals, {m / max(1, k):.0%} of them right; the same number thrown at random would find {luck:.1f}. Missed: {', '.join(f'{t:.0f}' for t in lost) or 'none'}")
        return
    D = load(os.path.join(a[0], "seen.json")); T = D["words"]; I = probe(a[1]); t0, t1 = (float(a[2]), float(a[3])) if len(a) > 3 else (0., I["long"]); W_ = [r for r in by_words(T) if t0 <= r[0] <= t1]; P, facts = by_picture(a[1], t0, t1); R = joined(W_ + P); save(os.path.join(a[0], "steps.json"), {"words": W_, "picture": P, "long": I["long"], "facts": facts, "ends": R})
    at = lambda s: " ".join(w["w"] for w in T if s - 3.5 <= w["s"] <= s + 3.5)[:110]
    with open(os.path.join(a[0], "steps.txt"), "w", encoding="utf-8") as h: h.write(f"WHERE THE HANDS MAY HAVE FINISHED A STEP ({len(R)} proposals; hands are seen in {facts['hands_share']:.0%} of the film). second | how sure 0-1 | what speaks for it | words around it\n" + "\n".join(f"{r['at']:.1f} | {r['sure']:.2f} | {'; '.join(r['why'])} | {at(r['at'])}" for r in R) + "\n")
    print(f"DONE {os.path.join(a[0], 'steps.txt')}: {len(R)} likely ends of steps")
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
