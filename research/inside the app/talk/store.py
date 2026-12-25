# Carries what the maker of step 1 built into the project "Talk Short (Opus)" as its store, without the example's words, marks, people's outlines, stills or sound. Free, by code.
#   python "research/inside the app/talk/store.py"  -> skills/Talk Short (Opus) (its things)/store/  : code/ (lib, set, kinds, rt), things/ (PNG), catalogue 1..3.jpg, STYLE.md, RECORD.md
import glob, json, os, re, shutil, sys
sys.path.insert(0, "engine"); sys.stdout.reconfigure(encoding="utf-8"); import bench as B, safe
FROM = B.home("ai_gives_you_unlimited_employees"); P = os.path.join(FROM, "saved v1", "page"); NEW = os.path.join(FROM, "page"); TO = os.path.join("skills", "Talk Short (Opus) (its things)", "store")
shutil.rmtree(TO, ignore_errors=True); [os.makedirs(os.path.join(TO, x), exist_ok=True) for x in ("code/rt", "things", "work")]
for f in glob.glob(os.path.join(glob.escape(P), "art", "*.png")) + glob.glob(os.path.join(glob.escape(P), "shelf", "*.png")): shutil.copyfile(f, os.path.join(TO, "things", os.path.basename(f)))
for k in (0, 15, 30): f = os.path.join(NEW, "seq", f"chain_{k:03d}.png"); os.path.isfile(f) and shutil.copyfile(f, os.path.join(TO, "things", f"paper-chain-{'closed half open'.split()[k // 15]}.png"))
for f in glob.glob(os.path.join(glob.escape(P), "rt", "*.*")) + [os.path.join(NEW, "rt", x) for x in ("chain.html", "throne.html", "frame.html")]:
    if os.path.isfile(f): shutil.copyfile(f, os.path.join(TO, "code", "rt", os.path.basename(f)))
text = lambda f: open(os.path.join(P, f), encoding="utf-8").read()
lib, setjs, film = text("lib.js"), text("set.js"), text("film.js")
# ---- the outlines of the example's people go: one drawn bust in the same place and size
i, j = setjs.index("const HEAD_H"), setjs.index("function man(")
places = {}
for m in re.finditer(r"^ ?([A-Z][a-z]?\d?):(\[\[.*?\]\])(?:,|\};)?$", setjs[i:j], re.M):
    q = [(float(a), float(b)) for a, b in re.findall(r"\[(-?\d+),(-?\d+)\]", m[2])]; X, Y = [a for a, _ in q], [b for _, b in q]; places[m[1]] = [min(X), min(Y), max(X) - min(X), max(Y) - min(Y)]
places.setdefault("H", [200, 108, 1300, 807]); places.setdefault("C", [236, 130, 1290, 785])
bust = "const BUST=[[.0,1],[.03,.80],[.12,.70],[.33,.62],[.41,.56],[.40,.50],[.35,.42],[.33,.27],[.36,.12],[.43,.03],[.5,0],[.57,.03],[.64,.12],[.67,.27],[.65,.42],[.60,.50],[.59,.56],[.67,.62],[.88,.70],[.97,.80],[1,1]];\n// where a person stood in each shot: left, top, width, height. In a talk short the cut-out footage goes there\nconst PLACE=" + json.dumps(places) + ";\nconst OUTL=new Proxy({},{get:(_,k)=>{const b=PLACE[k];return !b||/h/.test(k)?null:BUST.map(p=>[b[0]+p[0]*b[2],b[1]+p[1]*b[3]])}});\n"
setjs = setjs[:i] + bust + setjs[j:].replace("function man(k,m={}){blob(P,OUTL[k],m)}", "function man(k,m={}){const o=OUTL[k];if(o)blob(P,o,m)}")
# ---- foreign marks go
setjs = re.sub(r"x\.fillText\('(ASUS|EXPERTBOOK)'[^;]*;", "", setjs); setjs = re.sub(r"const sign=\(\)=>\{.*", "const sign=()=>{};", setjs); setjs = re.sub(r"^ // the channel's sign\n.*\n.*\n", "", setjs, flags=re.M)
# ---- the example's words: neutral ones of about the same length
KINDS = ["one spoken word at a time, giant, behind the person", "paper page: a crowd in the form of a sign, one giant blue word", "the speaker, running words under him, the last word slanted", "paper page: a tangle is drawn out into an arrow that leads to the big word", "a giant thin grey word behind the speaker at a desk", "a hall of people behind the speaker, the camera goes back", "paper page: a tower with a giant blue word woven through it", "the speaker at the right, three lines of words at the left", "corners close round the head, the key word large and slanted", "paper page: one small figure alone, a big blue word", "the speaker at a desk, one line of words", "paper page: two badges fall in on ribbons and swing", "a glass card beside the face, a number counts down while its bar empties", "a word is typed beside the face and taken back letter by letter", "a whole dark empty room, words on top", "paper page: a giant word behind the cut-out speaker", "paper page: labels joined to the head by drawn blue lines", "the speaker, one line of words", "an army of small figures with a giant number behind the speaker", "paper page: a list whose circles are ticked one after the other", "small labels pop up on both sides of the head", "the speaker leans, one line of words", "a wide view of two at a table, a typed word above", "paper page: a telephone with the speaker in its screen, words left and right", "the wide view again; a falling sheet of paper becomes the next page", "paper page: three figures, the camera goes back, a heap falls beside them, a big number", "paper page: speaker, figures and cards joined by one blue line, the closing words"]
L = film.split("\n"); n = 0
for k, l in enumerate(L):
    m = re.match(r"^// (\d+) ", l)
    if m: L[k] = f"// KIND {m[1]}: {KINDS[int(m[1]) - 1]}"; n += 1
    elif l.startswith("//") and "paper scene" not in l: L[k] = "//"
film = "\n".join(L); print("kinds:", n)
POOL = {1: ["a"], 2: ["is", "of", "to"], 3: ["and", "the", "one"], 4: ["some", "here", "your"], 5: ["words", "small", "other"], 6: ["spoken", "second"], 7: ["running", "another"], 8: ["sentence"], 9: ["main word"], 10: ["next words"], 11: ["other words"]}
KEEP = {"sans", "ital", "serif", "num", "thin", "cam", "lineTo", "moveTo", "man", "wo", "cas", "#fff"}; seen = {}
def neutral(w):
    if w not in seen:
        core = re.sub(r"[^\w' ]", "", w); tail = w[len(w.rstrip(".,?")):]; c = POOL.get(min(11, max(1, len(core))), ["word"]); s = c[len(seen) % len(c)]; seen[w] = (s.capitalize() if w[:1].isupper() else s) + tail
    return seen[w]
said = {re.sub(r"[^a-z0-9']", "", x[0].lower()) for x in json.load(open(os.path.join("cache", "watch", "file premium-intro", "words.json"), encoding="utf-8"))} | {"brains", "ambani", "ads", "sales", "support", "design", "code", "email", "research", "orchestrate", "balance"}
def swap(m):
    q, w = m[1], m[2]
    if w in KEEP or not re.search(r"[A-Za-z]", w) or re.search(r"[/#%()<>=]|px|art|shelf|source|destination|rgba", w): return m[0]
    parts = [re.sub(r"[^a-z0-9']", "", p.lower()) for p in w.split()]
    return q + neutral(w).replace("'", "") + q if parts and any(p in said and p not in ("round", "butt") for p in parts) and w not in ("round", "butt", "high") else m[0]
film = re.sub(r"(['\"])((?:(?!\1).){1,40})\1", swap, film)
for a, b in (("'₹'", "'$'"), ("₹12,480", "$8,250"), ("12480", "8250"), ("'300'", "'250'"), ("'3'", "'4'"), ("'3,'", "'5,'"), ("const s='" + seen.get("brains", "zz") + "'", "const s='letter'"), ("'word','num'", "'word','num'")): film = film.replace(a, b)
film = re.sub(r"\{const cam_=near\(([\d.]+)", r"{const cam_=near(\1", film)
safe.write_text(os.path.join(TO, "code", "lib.js"), lib); safe.write_text(os.path.join(TO, "code", "set.js"), setjs); safe.write_text(os.path.join(TO, "code", "kinds.js"), film.replace("'art/", "'../things/").replace("'shelf/", "'../things/"))
safe.write_text(os.path.join(TO, "code", "kinds.html"), text("index.html").replace("film.js", "kinds.js"))
left = [w for w in said if len(w) > 4 and re.search(rf"\b{re.escape(w)}\b", (film + setjs).lower())]; print("words of the example still in the code:", left)
# ---- the catalogue: every kind drawn by the code as it lies in the store, one still each
S = [(float(a), float(b)) for a, b in re.findall(r"shot\(([\d.]+),([\d.]+|END\+1)", film.replace("END+1", "48.84"))]; T = [round(a + (b - a) * (.86 if b - a > 1 else .8), 2) for a, b in S]; W = os.path.abspath(os.path.join(TO, "work"))
key = lib.replace("[0,177/255,64/255]", "[.42,.43,.47]"); assert key != lib; safe.write_text(os.path.join(TO, "code", "lib_c.js"), key); safe.write_text(os.path.join(TO, "code", "c.html"), text("index.html").replace("film.js", "kinds.js").replace("lib.js", "lib_c.js"))
r = B.camera(FROM, os.path.abspath(os.path.join(TO, "code", "c.html")), [{"t": t, "file": os.path.join(W, f"{k:02d}.jpg")} for k, t in enumerate(T, 1)], moves=True); print("said:", r["said"])
for f in ("lib_c.js", "c.html"): os.remove(os.path.join(TO, "code", f))
cells = [(os.path.join(W, f"{k:02d}.jpg"), f"KIND {k}: {KINDS[k - 1]}"[:62]) for k in range(1, len(T) + 1)]
for p in range(0, len(cells), 12): B.board([cells[p:p + 12][q:q + 3] for q in range(0, len(cells[p:p + 12]), 3)], 3, 516).save(os.path.join(TO, f"catalogue {p // 12 + 1}.jpg"), quality=86)
from PIL import Image
G = []
for f in sorted(glob.glob(os.path.join(glob.escape(TO), "things", "*.png"))):
    im = Image.open(f).convert("RGBA"); q = Image.new("RGBA", im.size, (205, 205, 210, 255)); q.alpha_composite(im); q.thumbnail((300, 300)); z = Image.new("RGB", (300, 300), (205, 205, 210)); z.paste(q.convert("RGB"), ((300 - q.width) // 2, (300 - q.height) // 2)); G.append((z, f"{os.path.basename(f)[:-4]} {im.width}x{im.height}"[:30]))
B.board([G[k:k + 7] for k in range(0, len(G), 7)], 7, 218).save(os.path.join(TO, "catalogue things.jpg"), quality=86); shutil.rmtree(W)
# ---- its record, the example's words out of it
R = []
for x in B.lines(FROM, "log.jsonl"):
    t = "; ".join(f"{k}: {x[k]}" for k in ("made", "checked", "changed") if x.get(k)); t = re.sub(r'"[^"]*"', '"(a word)"', t); m = re.match(r"([\d.]+)-", x.get("seconds") or ""); R.append(f"- {x['kind']}: {t}")
t = "\n".join(R); t = re.sub(r"\b(Ambani|sponsor'?s?|channel'?s?)\b", "(name)", t); safe.write_text(os.path.join(TO, "RECORD.md"), "# What the maker of the first film wrote down while working (its spoken words are taken out)\n" + t + "\n")
print(len(G), "things;", sum(os.path.getsize(f) for f in glob.glob(os.path.join(glob.escape(TO), "**", "*"), recursive=True) if os.path.isfile(f)) // 1_000_000, "MB")
