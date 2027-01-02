# Free check of the film studio (studio/, engine/studio.py): with tiny made-up block pictures, movements and people of its own. Whether the plain text is read, people stand and strike where it says, the camera frames what it was told,
# only what it sees is made, the draft and the film come out, only changed shots are filmed again, wrong words get a plain answer, and every name in the guide exists. No model, no internet, no sound.      python tools/test_film_studio.py
import json, os, re, shutil, subprocess, sys, tempfile
import numpy as np; from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); HOME = os.path.join(APP, "studio"); T = tempfile.mkdtemp(prefix="test_film_studio_"); D = os.path.join(T, "Studio"); P, M, C, V = (os.path.join(D, "packs", "minecraft"), os.path.join(D, "motion"), os.path.join(T, "cast", "little_1900_men"), os.path.join(T, "video"))
good = bad = 0
def t(name, cond, more=""):
    global good, bad
    if cond: good += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:900], flush=True)
if not (shutil.which("node") and any(os.path.isfile(x) for x in ("C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"))): print("skipped: no node or no Chrome"); sys.exit(0)
for d in (P, M, C, V): os.makedirs(d)
# ---------- a little pack: every block one colour ----------
B = "mud dirt coarse_dirt rooted_dirt packed_mud podzol grass_block farmland farmland_moist sand sandstone stone cobblestone gravel oak_log dark_oak_log oak_leaves dark_oak_leaves short_grass dead_bush water_still oak_stairs oak_slab white_terracotta glass_pane".split(); rng = np.random.default_rng(1); px = np.full((len(B), 16, 16, 4), 255, np.uint8)
for i in range(len(B)): px[i, :, :, :3] = np.clip(rng.integers(60, 190, 3) + rng.integers(-12, 12, (16, 16, 1)), 0, 255)
px.tofile(os.path.join(P, "blocks.rgba")); full = lambda i: {"e": [{"a": [0, 0, 0], "b": [16, 16, 16], "f": {s: [i, None, 0, 0] for s in ("up", "down", "north", "south", "west", "east")}}]}
json.dump({"layers": ["block/" + b for b in B], "clear": [1 if "leaves" in b else 0 for b in B], "shapes": {b: full(i) for i, b in enumerate(B)}, "states": {b: {"v": {"": [{"model": b}]}} for b in B}}, open(os.path.join(P, "blocks.json"), "w"))
for n, s in {"sun": 8, "moon": 8, "clouds": 64, "particles": 64, "letters": 128}.items(): Image.fromarray(np.full((s, s, 4), 200, np.uint8)).save(os.path.join(P, n + ".png"))
json.dump({k: [0, 0, 8, 8] for k in [*(f"generic_{i}" for i in range(8)), *(f"big_smoke_{i}" for i in range(12)), *(f"splash_{i}" for i in range(4)), "critical_hit", "flash"]}, open(os.path.join(P, "particles.json"), "w"))
# ---------- the names of the measured movements, all standing still; those that go have their speed ----------
rows = [l.split("|") for l in open(os.path.join(HOME, "take", "motions.txt"), encoding="utf-8") if l.strip() and not l.startswith("#")]; names = [r[0].strip() for r in rows]; one = np.zeros((2, 55), np.float32); one[:, 6::4] = 1; idx = []
for k, r in enumerate(rows): o = "|".join(r); tg = re.search(r"is=([\w,]+)", o); tg = tg.group(1).split(",") if tg else []; idx.append({"name": names[k], "at": 110 * k, "n": 2, "dur": 1 / 30, "loop": "loop" in o, "key": 0, "speed": 2.5 if "go" in tg else 0, "tags": tg})
np.concatenate([one.ravel()] * len(rows)).tofile(os.path.join(M, "motion.bin")); json.dump(idx, open(os.path.join(M, "motion.json"), "w"))
# ---------- two sorts of men, one sword ----------
def box(n, b, f, s, pic="parts", uv=(0, 0), tag=""): return {"name": n, "bone": b, "from": f, "size": s, "picture": pic, "uv": list(uv), "grow": 0, "tag": tag}
man = [box("head", "head", [-4, 24, -4], [8, 8, 8], "skin"), box("body", "body", [-4, 12, -2], [8, 12, 4], "skin", (32, 32)), *[box("arm" + s, "arm" + s, [x, 12, -2], [4, 12, 4], "skin", (80, 32)) for s, x in (("_r", -8), ("_l", 4))], *[box("leg" + s, "leg" + s, [x, 0, -2], [4, 12, 4], "skin", (0, 32)) for s, x in (("_r", -4), ("_l", 0))], box("hat", "cap", [-4.5, 31, -4.5], [9, 2, 9], tag="cap"), box("hair", "head", [-4.5, 31, -4.5], [9, 1, 9], tag="bare")]
def figure(d, boxes, col, faces=("calm", "scream", "grit", "shut", "half", "open")):
    os.makedirs(d, exist_ok=True); json.dump({"name": os.path.basename(d), "scale": 1, "texels_per_pixel": 2, "boxes": boxes, "bones": {}, "faces": {f: {"skin": f"skin_{f}.png"} for f in faces}, "states": {}}, open(os.path.join(d, "figure.json"), "w")); Image.new("RGBA", (256, 64), col).save(os.path.join(d, "parts.png"))
    for f in faces: i = Image.new("RGBA", (128, 128), col); i.paste((230, 190, 150, 255), (16, 16, 32, 32)); i.save(os.path.join(d, f"skin_{f}.png"))
for n in range(1, 4): figure(os.path.join(C, f"red_line_{n}"), man, (180, 40, 40, 255)); figure(os.path.join(C, f"blue_line_{n}"), man, (40, 60, 170, 255))
figure(os.path.join(C, "captain"), man, (220, 200, 60, 255)); figure(os.path.join(C, "things", "sword"), [box("blade", "hand", [-.5, -.5, -3], [1, 1, 19])], (200, 200, 210, 255)); figure(os.path.join(C, "things", "arrow"), [box("shaft", "hand", [-.25, -.25, 0], [.5, .5, 14])], (200, 200, 160, 255))
env = {**os.environ, "STUDIO_DATA": D, "STUDIO_CAST": os.path.join(T, "cast")}; WORDS = "length 6\n\n1  0.50  1.00  HOLD!\n2  3.20  3.60  now\n\n0.50 1.00 CAPTAIN\n3.20 3.60 CAPTAIN\n"; open(os.path.join(V, "words.txt"), "w").write(WORDS)
FILM = """film title="t" words="%s"
who CAPTAIN = captain hold=sword
who ENEMY = blue_line_1 hold=sword left=nothing
unit reds = little/red_line_* hold=sword
unit blues = little/blue_line_*
set field ground=mud size=120
  road 0,40 0,-60
  woods -60,-60 -40,40 thick=.03
scene a set=field light=morning breath=yes
  crowd reds 200 in -14,6 14,26 facing=n ; roar @1.2
  CAPTAIN: at 0,0 facing n
  ENEMY: at 0,-1.9 facing s
  shot 1 0-2
    cam chest of CAPTAIN front-right eye 50mm
  shot 2 2-4
    cam group of CAPTAIN from e low 35mm
    duel CAPTAIN ENEMY thrown @3
    shake .5 @3
  shot 3 4-6
    cam mass of 0,0 from s tower 24mm
    fight reds vs blues 60 in -14,-30 14,-10 facing=n
  sign "HERE|1900" 4.2-5.5
""" % os.path.join(V, "words.txt").replace("\\", "/")
def go(text, *a, name="film.txt"):
    f = os.path.join(V, name); open(f, "w", encoding="utf-8").write(text); r = subprocess.run(["node", "--no-warnings", os.path.join(HOME, "studio.mjs"), a[0], f, *a[1:]], env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240); return r.returncode, r.stdout.strip(), r.stderr.strip()
c, o, e = go(FILM, "look", "--each", "1"); S = Image.open(os.path.join(V, "sheet.jpg")) if os.path.isfile(os.path.join(V, "sheet.jpg")) else None
t("one sheet with a still of every shot, and the checks", c == 0 and S and S.width == 3 * 216 and "shot 3 4-6" in o, (o, e)); a = np.asarray(S.convert("RGB")).astype(int) if S else np.zeros((384, 648, 3))
t("the camera frames the one it was told, with the face in the upper half", bool(re.search(r"shot 1 .*CAPTAIN head \d+% high at (4\d|5\d),(2\d|3\d|4\d) face seen", o)), o)
t("the pictures differ and are not black", a.mean() > 40 and abs(a[:, :216] - a[:, 216:432]).mean() > 8)
n = [int(x) for x in re.findall(r"(\d+) people", o)]; t("only those the camera sees are made: few in the near shot, all in the wide one", len(n) == 3 and n[0] < 90 and n[2] > 150, n)
c, o, e = go(FILM, "log"); L = open(os.path.join(V, "change log.md"), encoding="utf-8").read() if c == 0 else e
t("the change log tells the blow to the hundredth and who falls when", "3.00 s: CAPTAIN + ENEMY: thrown" in L and "ENEMY: hits the ground" in L and "No face in the strips" in L, L)
c, o, e = go(FILM, "draft", "--size", "180x320"); f = os.path.join(V, "draft.mp4"); p = lambda f: subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets,width", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()
t("the grey draft is a film of every shot", c == 0 and p(f) == "180,180", (o, e, p(f)))
c, o, e = go(FILM, "film", "--size", "180x320"); t("the real film has 60 pictures a second and every shot", c == 0 and p(os.path.join(V, "film.mp4")) == "180,360" and "3 of 3 shots" in o, (o, e))
c, o, e = go(FILM.replace("tower 24mm", "tower 28mm"), "film", "--size", "180x320"); t("after a change only that shot is filmed again", c == 0 and "1 of 3 shots filmed now" in o, (o, e))
W28 = FILM.replace("tower 24mm", "tower 28mm"); figure(os.path.join(C, "somebody_new"), man, (90, 200, 90, 255))
c, o, e = go(W28, "film", "--size", "180x320"); t("a new soldier of the project films nothing again", c == 0 and "0 of 3 shots filmed now" in o, (o, e))
figure(os.path.join(C, "captain"), man, (200, 120, 220, 255)); c, o, e = go(W28, "film", "--size", "180x320"); t("another look of somebody in the scene films it again", c == 0 and "3 of 3 shots filmed now" in o, (o, e))
# ---------- the light ----------
def still(sun, name, *a, light="noon"):
    c, o, e = go(FILM.replace("light=morning", f"light={light} sun={sun}").replace("crowd reds 200 in -14,6 14,26 facing=n ; roar @1.2", "").replace("weather", "").replace("cam group of CAPTAIN from e low 35mm", "cam group of CAPTAIN from e tower 35mm"), "still", "--t", "2.05", "--size", "270x480", "--name", name, *a); return np.asarray(Image.open(os.path.join(V, name)).convert("RGB")).astype(int) if c == 0 else None
A, B, X, Y, N = still("90,20", "a.png"), still("270,20", "b.png"), still("90,20", "c.png", "--draft"), still("270,20", "d.png", "--draft"), still("150,40", "e.png", light="night")
t("the sun throws shadows: from the other side they fall elsewhere, and there is bright and dark ground", A is not None and B is not None and abs(A - B)[240:].mean() > 4 and np.percentile(A[300:].mean(2), 90) > 1.35 * np.percentile(A[300:].mean(2), 10), None if A is None else (abs(A - B)[240:].mean(), np.percentile(A[300:].mean(2), [10, 90])))
t("the grey draft knows no sun: it stays the same, and it is grey", X is not None and Y is not None and abs(X - Y).max() == 0, None if X is None else abs(X - Y).max())
t("the night is darker than the day", N is not None and N.mean() < .75 * A.mean(), None if N is None else (N.mean(), A.mean()))
RUN = FILM.split("scene a ")[0] + """scene a set=field light=morning
  press reds vs blues from -6,0 6,0 ranks=4 facing=n ; meet @1 from=8 ; flee blues @2 over=1
  shot 1 0-3
    cam mass of 0,0 from s tower 28mm
  shot 2 3-6
    cam mass of 0,0 from s tower 28mm
scene b set=field light=morning
  crowd blues 60 in -14,-8 -4,8 facing=s ; fall 20 @6.2-7
  gas -20,-20 20,0 h=3 k=1 colour=yellow ; move 0,6 6-7.5
  column reds 400 along 0,40 0,-90 wide=4 head=60
  shot 3 6-8
    cam mass of 0,0 from e tower 28mm
"""
c, o, e = go(RUN, "look", "--at", "1,5.8,6.1,7.9", "--cols", "4", "--name", "run.jpg"); R = np.asarray(Image.open(os.path.join(V, "run.jpg")).convert("RGB")).astype(int) if c == 0 else np.zeros((384, 864, 3)); c2, L, e2 = go(RUN, "log"); L = open(os.path.join(V, "change log.md"), encoding="utf-8").read() if c2 == 0 else e2
t("an army breaks and runs away, and another marches along the road", c == 0 and "break and run away" in L and "march along the way" in L and (abs(R[40:, :216] - R[40:, 216:432]).max(2) > 30).mean() > .01, ((abs(R[40:, :216] - R[40:, 216:432]).max(2) > 30).mean(), e, L[:300]))
for what, text, says in (("an unknown movement", FILM.replace("roar @1.2", "dance @1.2"), 'no movement "dance"'), ("an unknown person", FILM.replace("= captain", "= general"), 'nobody and nothing is called "general"'), ("a gap between two shots", FILM.replace("shot 2 2-4", "shot 2 2.5-4"), "no gap and no overlap"), ("a wrong camera word", FILM.replace("chest of", "chst of"), 'does not know "chst"'), ("an unknown part of a place", FILM.replace("  road 0,40", "  rode 0,40"), 'has no "rode"')):
    c, o, e = go(text, "check", name="wrong.txt"); t(f"{what} gets one plain sentence with the line", c == 1 and says in e and "line " in e or what == "an unknown movement" and says in e, (o, e))
c, o, e = go(FILM.replace("    cam chest of CAPTAIN front-right eye 50mm", "    cam chest of CAPTAIN front-right eye 50mm\n    CAPTAIN: walk to 0,-1.5 0-.2"), "check", name="wrong.txt"); t("feet that would slide are told", "the feet will slide" in o, (o, e))
os.environ.setdefault("APP_NOTE", os.path.join(T, "state", "app.json")); os.makedirs(os.path.join(T, "state"), exist_ok=True); sys.path.insert(0, os.path.join(APP, "engine")); import hands, hand_tools, project_chat; t("the agents and the chat of a project have it as a tool, and it tells its guide", "studio" in hands.OWN and "studio" in project_chat.TOOLS and "## The process" in hand_tools.do("studio", {"do": "guide"})["content"][0]["text"])
# ---------- every look and film stands in the line for heavy work, and its memory is measured ----------
import studio, safe; asked = []
class Line(safe.heavy):
    def __init__(s, what, sort=None): super().__init__(what, sort=sort)
    def __enter__(s): asked.append([s.sort, 0]); return s
    def __exit__(s, *a): pass
    def started(s, p): asked[-1][1] = p.pid
was = safe.heavy, studio.ready; kinds_known = set(was[0].SORTS); safe.heavy, studio.ready = Line, lambda: None
for do in ("look", "still", "draft", "film", "check"):
    try: studio.run(do, None, V, "not there.txt")
    except ValueError: pass
safe.heavy, studio.ready = was; t("a look, a still, a draft and a film ask for room and are measured, a check does not", [x[0] for x in asked] == ["look", "look", "studio", "studio"] and all(x[1] for x in asked) and {"look", "studio"} <= kinds_known, asked)
# ---------- the guide and the program know the same names ----------
G = open(os.path.join(HOME, "GUIDE.md"), encoding="utf-8").read(); K = set(re.findall(r"^  (\w+): \[\[\[", open(os.path.join(HOME, "page", "keys.js"), encoding="utf-8").read(), re.M)) | set(names)
part = G.split("## Movements")[1].split("Faces:")[0]; part = re.sub(r"^- [\w ,]+: |\([^)]*\)", "", part.split("\n", 1)[1], flags=re.M); part = re.sub(r"staggers:|falls:", "", part); said = set(re.findall(r"\b[a-z][a-z_]*[a-z](?:_\d?h)?\b", part)); t("every movement the guide names exists", not (said - K), sorted(said - K))
J = open(os.path.join(HOME, "page", "pairs.js"), encoding="utf-8").read(); kinds = set(re.findall(r"(\w+): \{ a: \"", J)); q = G.split("Kinds: ")[1].split("\n")[0]; q = set(re.findall(r"[a-z_]+", re.sub(r"\([^)]*\)", "", q))); t("and every kind of duel", q <= kinds and len(q) > 15, sorted(q - kinds))
W = open(os.path.join(HOME, "page", "places.js"), encoding="utf-8").read(); parts = set(re.findall(r"^  (\w+): \[\"", W, re.M)) | {"thing", "stakes"}; q = set(re.findall(r"\b[a-z]+\b", re.sub(r"\([^)]*\)", "", G.split("Parts: ")[1].split(". Size")[0]))); t("and every part of a place", q <= parts, sorted(q - parts))
# ---------- the camera found by code, and every wrong line in one go (2 January 2027) ----------
AIM = FILM.replace("cam chest of CAPTAIN front-right eye 50mm", "cam auto chest of CAPTAIN from s 50").replace("crowd reds 200 in -14,6 14,26", "crowd reds 200 in 0,6 0,26")
c, o, e = go(AIM, "aim", name="aim.txt"); S_ = open(os.path.join(V, "aim.txt"), encoding="utf-8").read(); t("aim writes the best place for every camera that says auto, with one sun for the scene, and leaves the others", c == 0 and "auto" not in S_ and re.search(r"cam view=\S+ of CAPTAIN from \w+", S_) and "sun=" in S_ and "cam mass of 0,0 from s tower 24mm" in S_, (o, e, S_))
c, o, e = go(S_, "check", name="aim.txt"); t("  ... from there one sees his face, though he had his back to where the script stood; a field without width hangs nothing", c == 0 and bool(re.search(r"shot 1 .*CAPTAIN head \d+% high at \d+,\d+ face seen", o)), (o, e))
c, o, e = go(FILM.replace("shake .5 @3", "wobble .5 @3").replace("roar @1.2", "bellow @1.2"), "check", "--all", name="wrong.txt"); t("check --all tells every wrong line at once", "WRONG LINES" in o and "wobble" in o and "bellow" in o, (o, e))
H_ = [f for f in os.listdir(tempfile.gettempdir()) if re.fullmatch(r"studio-\w{6}", f)]; c, o, e = go(FILM, "check"); t("the hidden browser leaves nothing behind", c == 0 and not set(f for f in os.listdir(tempfile.gettempdir()) if re.fullmatch(r"studio-\w{6}", f) and os.path.getmtime(os.path.join(tempfile.gettempdir(), f)) > __import__("time").time() - 4 and not os.path.isdir(os.path.join(tempfile.gettempdir(), f, "Default"))) - set(H_), "left")
shutil.rmtree(T, ignore_errors=True); print(f"\n{good} ok, {bad} failed"); sys.exit(1 if bad else 0)
