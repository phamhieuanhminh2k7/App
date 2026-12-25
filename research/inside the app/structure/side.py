# The form 3 film beside the Opus film and the form 2 film: sheets (one picture a second, three rows) and the yardstick's numbers. Free, but heavy: it waits its turn. Run from the app's folder.
#   python "research/inside the app/structure/side.py" <A|B> <film.mp4 | video name> [--no-form2] [--no-hearing] [--both] [--sheets]
# --sheets: only the pictures. --both: also one film with Opus and form 3 beside each other (compare.py). Everything lies in cache/talk short/compare form 3/
import json, os, re, sys
ROOT = os.path.join("research", "inside the app"); sys.path[:0] = [os.path.join(ROOT, "breakdown"), os.path.join(ROOT, "talk yardstick"), "engine"]; OUT = os.path.join("cache", "talk short", "compare form 3")
import safe, compare as C
FORM2 = {"A": "two_astronauts_again", "B": "one_person_again"}
def film_of(x):
    """a film, or the newest film of a video"""
    if os.path.isfile(x): return x
    import yardstick as Y
    f = Y.newest(os.path.join("cache", "talk short", os.path.basename(x.rstrip("/\\")), "maker"))
    if not os.path.isfile(f): raise SystemExit(f"no film: {x}")
    return f
def sheets(k, films, out):
    from PIL import Image
    up = k == "B"; w, h, cols, deep = (300, 534, 6, 2) if up else (480, 270, 4, 3); X = [(who, C.frames(f, w, h, fps=1), C.words(f)) for who, f in films]; n = max(len(v) for _, v, _ in X); made = []; per = cols * deep
    def cell(who, V, W, s):
        said = " ".join(x[0] for x in W if s <= (x[1] + x[2]) / 2 < s + 1); return Image.fromarray(V[s]) if s < len(V) else Image.new("RGB", (w, h), (24, 24, 24)), f"{who} {s}s {said}"[:34 if up else 56]
    for q in range(0, n, per):
        rows = [[cell(*x, s) for s in range(i, min(n, i + cols, q + per))] for i in range(q, min(n, q + per), cols) for x in X]; f = f"{out} side by side {q // per + 1}.jpg"; C.B.board(rows, cols, w).save(f, quality=88); made.append(f)
    return made
def plan_of(film, out):
    """the plan of a video of the app, written in the order of columns the yardstick reads -> its file"""
    v = next((p for p in os.path.normpath(os.path.abspath(film)).split(os.sep)[::-1] if os.path.isdir(os.path.join("projects", p, "flow", "plan"))), None)
    if not v: return None
    d = os.path.join("projects", v, "flow", "plan"); n = max(int(f[1:-5]) for f in os.listdir(d) if re.fullmatch(r"v\d+\.json", f)); L = safe.read_json(os.path.join(d, f"v{n}.json"))["text"].splitlines(); cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]; head = None; T = []
    for l in L:
        if not l.lstrip().startswith("|"): continue
        c = cells(l)
        if c[0].lower() in ("row", "moment", "#"): head = [x.lower() for x in c]; continue
        if head and re.match(r"[\d.]+\s*-\s*[\d.]+$", c[1]):
            g = lambda *N: next((c[i] for N_ in N for i, h in enumerate(head) if i < len(c) and h.startswith(N_)), ""); big = [x for x in (g("big word"), g("stressed")) if x and x.lower() not in ("-", "none", "no")]
            T.append("| " + " | ".join([c[0], re.sub(r"\s", "", c[1]), g("sentence"), g("what the viewer"), g("speaker"), g("picture"), g("why"), " ".join(big), g("comes"), "-"]) + " |")
    if not T: raise SystemExit(f"the plan of {v} has no rows this can read")
    f = f"{out} plan.md"; safe.write_text(f, "\n".join(T) + "\n"); return f
def numbers(k, films, out, hear):
    import yardstick as Y
    base = os.path.join("cache", "talk short", C.NAME[k]); d = os.path.join(base, "maker"); own = dict(plan=os.path.join(ROOT, "talk", "capture", C.NAME[k], "plan.md"), words=os.path.join(d, "words.json"), voice=os.path.join(d, "voice.wav"), cut=os.path.join(base, "editor", "cut.json")); R = []
    for i, (who, f) in enumerate(films):
        K = dict(own)
        if i:
            K = dict(plan=plan_of(f, f"{out} {who}"), words=C.beside(f, "words.json"), voice=C.beside(f, "voice.wav"), cut=C.beside(f, os.path.join("editor", "cut.json"))); no = [n for n, x in K.items() if not x]
            if no: print(f"{who}: no {', '.join(no)} of its own beside the film; the Opus film's are taken, so the numbers about words and moments are not to be trusted"); K = {n: x or own[n] for n, x in K.items()}
        argv = sys.argv[:]
        with safe.heavy("measuring a finished film", sort="stills"): r = Y.look(f, **K, hearing=False)
        if hear: r = Y.look(f, **K, hearing=True)      # the listener takes his own turn in the line
        sys.argv = argv; R.append(r)
    S = [Y.table(R[0], r).split("\n\n")[0].splitlines() for r in R[1:]]; cells = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]; H = [who for who, _ in films[1:]]; L = ["| | Opus | " + " | ".join(f"{h} | holds" for h in H) + " |", "|---|---|" + "---|---|" * len(H)]
    for rows in zip(*(s[2:] for s in S)): c = [cells(r) for r in rows]; L.append("| " + " | ".join([*c[0][:2], *(x for q in c for x in (*q[2:4], "", "")[:2])]) + " |")
    bad = {h: sum("**no**" in l for l in s) for h, s in zip(H, S)}; t = "\n".join([*(f"{who}: `{f}`  " for who, f in films), "", *L, "", "Numbers that do not hold against the Opus film: " + ", ".join(f"{h} {n}" for h, n in bad.items()) + f", of {sum(bool(h[2]) for h in Y.HOLD)}. The yardstick measures; it does not say what is beautiful."]); safe.write_text(f"{out} yardstick.md", t + "\n"); return f"{out} yardstick.md", bad
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); F = {x for x in sys.argv[1:] if x.startswith("--")}; a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) != 2 or a[0] not in FORM2: raise SystemExit("side.py <A|B> <film.mp4 | video name> [--no-form2] [--no-hearing] [--both] [--sheets]")
    k, film = a[0], film_of(a[1]); films = [("Opus", C.opus_film(k)), ("form 3", film)]; os.makedirs(OUT, exist_ok=True); v = next((p for p in os.path.abspath(film).split(os.sep)[::-1] if os.path.isdir(os.path.join("projects", p))), ""); out = os.path.join(OUT, f"{k} {v} {os.path.splitext(os.path.basename(film))[0]}".replace("  ", " "))
    if "--no-form2" not in F: films.insert(1, ("form 2", film_of(FORM2[k])))
    with safe.heavy("laying films beside each other", sort="stills"): print("\n".join(sheets(k, films, out) + ([C.both(k, film, out)] if "--both" in F else [])), flush=True)
    if "--sheets" not in F: print(*numbers(k, films, out, "--no-hearing" not in F))
