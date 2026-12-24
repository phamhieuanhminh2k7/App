# THE READING OF THE SCRIPT: what was seen and heard (see.py) -> the talk in numbered pieces -> a cheap agent marks each -> reading.json. The form: READING.md.
#   python reading.py stills SEEN                  a still for the pieces of the talk, on numbered sheets, and ASK.md for whoever looks       (ffmpeg: inside the lock for heavy work)
#   python reading.py script SEEN [eyes.txt]       script.txt: what the reader agent reads (its instructions: reader.md)
#   python reading.py take SEEN answer.txt [who]   the agent's lines -> reading.json, reading.txt; what is wrong with them is said, a line each
# All of it lies in SEEN/reading/.
import os, sys, difflib; PACK = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(PACK, "..", "kit"))
from core import *
LONG, MOST, GAP = 22, 72, 3.5                                                  # words of a piece; stills of a film; seconds between two of them
MARKS = ("talk", "shown", "picture", "aside"); KINDS = ("number", "comparison", "place", "how", "source", "thing"); LEAVE = ("feeling", "joke")
TURN = set("but so because and or if when which then while until though although where who before after".split())
def room(seen): d = os.path.join(seen, "reading"); os.makedirs(d, exist_ok=True); return d
def text_of(f):
    with open(f, encoding="utf-8") as h: return h.read()
def write(f, t):
    with open(f, "w", encoding="utf-8", newline="\n") as h: h.write(t)
    return f
def mss(t): return f"{int(t // 60)}:{t % 60:04.1f}"

# ---------- the pieces: never a model's work, so everybody counts the same ----------
def pieces(T):
    """the words of seen.json -> [{n, sentence, a, b, s, e, text}]"""
    S = []
    for i, w in enumerate(T):
        if S and T[S[-1][0]]["n"] == w["n"]: S[-1].append(i)
        else: S.append([i])
    def parted(ix):
        if len(ix) <= LONG: return [ix]
        def worth(k): w = T[ix[k - 1]]; return 4 * min(w.get("gap", 0), 1.) + 1.2 * (w["w"][-1] in ",;:") + .9 * (plain(T[ix[k]]["w"]) in TURN) - 1.6 * abs(k / len(ix) - .5)
        k = max(range(5, len(ix) - 4), key=worth); return parted(ix[:k]) + parted(ix[k:])
    P = [q for ix in S for q in parted(ix)]; out = []
    for q in P:                                                                # "Yeah." "So." belong to what follows
        if out and len(out[-1]) <= 2 and T[out[-1][-1]].get("gap", 0) < .5 and len(q) + len(out[-1]) <= LONG: out[-1] += q
        else: out.append(list(q))
    return [{"n": k, "sentence": T[q[0]]["n"], "a": q[0], "b": q[-1], "s": T[q[0]]["s"], "e": T[q[-1]]["e"], "text": " ".join(T[i]["w"] for i in q)} for k, q in enumerate(out, 1)]

# ---------- the stills: one where something is said, not one every so often ----------
def stills(seen):
    d = load(os.path.join(seen, "seen.json")); I = d["film"]; P = pieces(d["words"]); out = room(seen); L = I["long"]
    for x in os.listdir(out):
        if x.startswith("sheet "): os.remove(os.path.join(out, x))
    gap = max(GAP, sum(p["e"] - p["s"] for p in P) / MOST) if P else max(GAP, L / 24); at = []; cuts = d.get("cuts") or []
    for p in P:
        t = (p["s"] + p["e"]) / 2
        if not at or t - at[-1] >= gap or any(at[-1] < c < t for c in cuts) and t - at[-1] > 1.5 and len(at) < MOST: at.append(t)
    if not P: at = list(np.arange(min(1., L / 2), L, gap))
    if at and at[0] > 1.5: at.insert(0, min(.6, L / 2))                          # a title laid over the film stands in its first seconds
    q = sorted([0.] + at + [L])                                                # long stretches without a word are looked at too: something may be shown there
    at = sorted(at + [a + (b - a) * k / (n + 1) for a, b in zip(q, q[1:]) if b - a > 15 for n in [min(4, int((b - a) / 12))] for k in range(1, n + 1)]); up = I["h"] > I["w"]; w = 360 if up else 512; h = round(I["h"] * w / I["w"] / 2) * 2; pics, S = [], []
    for t in at[:MOST + 24]:
        a = next(frames(d["source"], w, h, start=max(0, min(t, L - .2)), n=1, hdr=I.get("hdr", False)), None)
        if a is not None: pics.append(a.copy()); S.append({"n": len(S) + 1, "t": round(t, 2)})
    per = 6 if up else 8
    for k in range(0, len(pics), per): sheet(pics[k:k + per], [f"{s['n']}   at {mss(s['t'])}" for s in S[k:k + per]], os.path.join(out, f"sheet {k // per + 1}.jpg"), 3 if up else 2, w)
    write(os.path.join(out, "ASK.md"), text_of(os.path.join(PACK, "eyes.md"))); save(os.path.join(out, "stills.json"), S); return len(S), math.ceil(len(S) / per)
def looked(seen, text=None):
    """the stills with what was said about them; without eyes of their own, what the kit's stills say"""
    d = load(os.path.join(seen, "seen.json")); f = os.path.join(seen, "reading", "stills.json"); S = load(f) if os.path.isfile(f) else []
    if text:
        text = re.sub(r"^#.*$", "", text, flags=re.M)                          # the headings the app puts between the helpers' answers
        text = re.sub(r"\n(?!\W*\d+\s*\|)", " ", text)                      # a line that was broken in two is one line
        for m in re.finditer(r"^\W*(\d+)\s*\|\s*(.+?)\s*$", text, re.M):
            for s in S:
                if s["n"] == int(m[1]): s["said"] = re.sub(r"^(?:at\s*)?\d+:\d+(?:\.\d)?\s*[|:,-]?\s*", "", m[2])
        save(f, S)
    S = [s for s in S if s.get("said")]; return sorted(S or [s for s in d.get("stills") or [] if s.get("said")], key=lambda s: s["t"])
def script(seen, eyes=None):
    """script.txt: the pieces, each still's line before the first piece that is said while it is seen"""
    d = load(os.path.join(seen, "seen.json")); T, I = d["words"], d["film"]; P = pieces(T); S = looked(seen, eyes); near = lambda t: min(S, key=lambda s: abs(s["t"] - t)) if S else None; row, was = [], None
    sec = d.get("seconds") or []; F = f" A face is seen in {round(100 * sum(bool(q['face']) for q in sec) / len(sec))}% of it." if sec else ""
    head = f"THE FILM: {mss(I['long'])} long, {'upright' if I['h'] > I['w'] else 'wide'}, {len(T)} words in {len(P)} pieces.{F}\nPICTURE = what a still shows at that second (nobody looked in between). [n] = a piece of the talk, its raw second, the words as a machine heard them. (1.2) = a pause in seconds. ~um~ = a filler. {{...}} = said again right after."
    old = [""]
    def pic(s, more=""):                                                       # the same picture for minutes is told once
        same = re.match(r"(the )?same\b[\W]*$", s["said"], re.I) or difflib.SequenceMatcher(None, old[0], s["said"]).ratio() > .8; old[0] = old[0] if same else s["said"]; row.append(f"PICTURE at {mss(s['t'])}{more}: " + ("the same" if same else s["said"]))
    for k, p in enumerate(P):
        for s in S:                                                            # a still between two pieces: something was shown while nobody spoke
            if (P[k - 1]["e"] if k else -1) < s["t"] < p["s"] and s is not was: pic(s, " (nobody speaks)"); was = s
        s = near((p["s"] + p["e"]) / 2)
        if s and s is not was: pic(s); was = s
        t, on = "", False
        for i in range(p["a"], p["b"] + 1):
            w = T[i]; ag = "again" in w; t += ("}" if on and not ag else "") + " " + ("{" if ag and not on else "") + (f"~{w['w']}~" if w.get("filler") == "hard" else w["w"]) + (f" ({w['gap']:.1f})" if w.get("gap", 0) > .6 and i < p["b"] else ""); on = ag
        row.append(f"[{p['n']}] {mss(p['s'])}{t}{'}' if on else ''}" + (f" ({T[p['b']]['gap']:.1f})" if T[p["b"]].get("gap", 0) > .6 else ""))
    t = head + "\n\n" + "\n".join(row) + "\n"; write(os.path.join(room(seen), "script.txt"), t); return t

# ---------- the agent's answer ----------
def ear():
    sys.path.append(os.path.join(APP, "engine")) if os.path.join(APP, "engine") not in sys.path else None; import measure; return measure
def said_in(T, a, b, phrase):
    """the first word of `phrase` in the words a..b; a number may be written in figures there and in letters here"""
    i = find(T[a:b + 1], phrase)
    if i is not None: return a + i
    M = ear(); W = [str(x) for x in str(phrase).split()]; Q = [p for p, _ in M.parts(W, [T[i]["w"] for i in range(a, b + 1)])]; H = M.parts([T[i]["w"] for i in range(a, b + 1)], W); h = [p for p, _ in H]
    for k in range(len(h) - len(Q) + 1):
        if Q and h[k:k + len(Q)] == Q: return a + H[k][1]
    q = [plain(x) for x in W if plain(x)]; hit = [i for i in range(a, b + 1) if plain(T[i]["w"]) in q and len(plain(T[i]["w"])) > 3]; return hit[0] if len(hit) >= max(1, len(q) / 2) else None
def take(seen, answer, who="haiku", strict=True):
    """-> (reading, [what is wrong]). Lines: n | mark | kind: what @ words | stress | leave ; and: FIX heard -> right"""
    d = load(os.path.join(seen, "seen.json")); T = d["words"]; P = pieces(T); S = looked(seen); R, wrong = {}, []; fix = {}
    for l in answer.splitlines():
        m = re.match(r"\W*FIX\W+(.+?)\s*(?:->|=>|\u2192)\s*(.+?)\s*$", l, re.I)
        if m:
            a, b = m[1].strip(" \"'"), m[2].strip(" \"'")
            if a and plain(a) != plain(b): fix[a] = b
            continue
        m = re.match(r"\W*(\d+)\W*\|(.*)$", l)
        if m: R.setdefault(int(m[1]), [x.strip() for x in m[2].split("|")] + [""] * 4)
    for a in list(fix):
        if find(T, a) is None: del fix[a]
        elif len(a.split()) > 1:                                               # the captions correct single words: a longer one is parted when both sides have as many
            x, y = a.split(), fix.pop(a).split(); fix.update({p: q for p, q in zip(x, y) if plain(p) != plain(q)} if len(x) == len(y) else {})
    out = []
    for p in P:
        r = R.get(p["n"]); q = {**p, "mark": "talk", "kind": "", "what": "", "on": "", "on_at": None, "stress": "", "stress_at": None, "leave": "", "seen": min(S, key=lambda s: abs(s["t"] - (p["s"] + p["e"]) / 2))["said"] if S else ""}; out.append(q)
        if r is None: wrong.append(f"piece {p['n']} has no line"); continue
        k = r[0].lower().strip(" .*"); k = {"wants a picture": "picture", "already shown": "shown", "want": "picture"}.get(k, k)
        if k not in MARKS: wrong.append(f"piece {p['n']}: \"{r[0]}\" is no mark; the marks are {', '.join(MARKS)}"); continue
        q["mark"] = k
        if k == "picture":
            m = re.match(r"\s*(\w+)\s*:\s*(.*?)\s*(?:@\s*(.*?))?\s*$", r[1])
            if not m or m[1].lower() not in KINDS: wrong.append(f"piece {p['n']}: a picture needs \"kind: what @ words\", the kind one of {', '.join(KINDS)}; not \"{r[1][:60]}\"")
            else:
                q["kind"], q["what"], q["on"] = m[1].lower(), " ".join(m[2].split()[:12]).strip("\"'"), (m[3] or "").strip(" \"'.,"); i = said_in(T, p["a"], p["b"], q["on"]) if q["on"] else None
                if i is None: wrong.append(f"piece {p['n']}: \"{q['on']}\" after the @ is not said in this piece; copy two or three of its words"); i = p["a"]; q["on"] = T[i]["w"]
                q["on_at"] = T[i]["s"]
        s = r[2].strip(" *\"'.,-"); i = said_in(T, p["a"], p["b"], s) if s else None
        if i is None and s: i = max(range(p["a"], p["b"] + 1), key=lambda i: T[i].get("force", 0))      # not said here: the word the voice itself stresses
        if i is not None: q["stress"], q["stress_at"] = T[i]["w"].strip(".,!?;:\""), T[i]["s"]
        q["leave"] = next((x for x in LEAVE if x in r[3].lower()), "")
        if p["s"] - P[0]["s"] < 3: q["leave"] = q["leave"] or "start"
    many = [n for n in R if n not in {p["n"] for p in P}]
    if many: wrong.append(f"there is no piece {', '.join(map(str, many[:5]))}")
    return {"form": 1, "source": d["source"], "seen": os.path.abspath(seen).replace("\\", "/"), "by": who, "fix": fix, "pieces": out}, wrong
def told(r):
    """reading.txt: the reading for people and agents"""
    P = r["pieces"]; n = {m: sum(p["mark"] == m for p in P) for m in MARKS}; rows = [f"{len(P)} pieces: " + ", ".join(f"{v} {k}" for k, v in n.items()) + f". Read by {r['by']}."] + (["Heard wrongly: " + ", ".join(f"{a} -> {b}" for a, b in r["fix"].items())] if r["fix"] else []) + [""]
    return "\n".join(rows + [f"[{p['n']}] {mss(p['s'])} {p['mark'].upper()}" + (f" {p['kind']}: {p['what']} (on \"{p['on']}\", {mss(p['on_at'])})" if p["mark"] == "picture" else "") + (f" LEAVE: {p['leave']}" if p["leave"] else "") + f" | {p['text']}" + (f" | stress: {p['stress']}" if p["stress"] else "") for p in P]) + "\n"
def keep(seen, r): save(os.path.join(room(seen), "reading.json"), r); write(os.path.join(room(seen), "reading.txt"), told(r)); return r
if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if len(a) == 2 and a[0] == "stills": print("%d stills on %d sheets" % stills(a[1]))
        elif len(a) in (2, 3) and a[0] == "script": print(script(a[1], text_of(a[2]) if len(a) > 2 else None))
        elif len(a) in (3, 4) and a[0] == "take": r, w = take(a[1], text_of(a[2]), a[3] if len(a) > 3 else "haiku"); keep(a[1], r); print(told(r)); [print("WRONG:", x) for x in w]
        else: print(open(__file__, encoding="utf-8").read().split("\nimport")[0])
    except Wrong as e: print("WRONG:", e); sys.exit(1)
