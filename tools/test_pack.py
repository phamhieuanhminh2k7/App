# Free check of the pack: raw footage -> cuts and subtitles (engine/flow_tools_pack.py, research/raw to short/pack). No model (the agents are stand-ins), nothing paid, no speech-to-text: a small
# film without sound is drawn here and what was "said" in it is written by hand, so nothing is heard either. The two libraries of the kit lie outside the app: without them the film part is skipped.
#   python tools/test_pack.py      about a minute; the film waits while another heavy job runs on this PC
import os, sys, json, time, shutil, tempfile, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_pack_")
os.environ.setdefault("HEAVY_LOCK", os.path.join(APP, "cache", "heavy.lock"))      # the PC's own lock: a film drawn here is as heavy as any other
os.environ.update(WORKSPACE=os.path.join(T, "workspace"), FLOW_STAND_IN=os.path.join(T, "answers.json"), APP_NOTE=os.path.join(T, "state", "app.json")); os.environ.pop("FLOW_STAND_IN_WAIT", None); os.makedirs(os.path.join(T, "state"))
PACK = os.path.join(APP, "research", "raw to short", "pack"); sys.path[:0] = [os.path.join(APP, "engine"), HERE, os.path.join(PACK, "app run")]; sys.stdout.reconfigure(encoding="utf-8")
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, str(more)[:1500], flush=True)
def dump(f, d): json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False); return f
def call(program, *a): r = subprocess.run([sys.executable, os.path.join(PACK, program + ".py"), *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"}); return r.stdout + r.stderr
r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, sys.argv[1]); import core", os.path.join(APP, "research", "raw to short", "kit")], capture_output=True, text=True)
if r.returncode: print("skip  the pack: the kit's libraries (raw-work/kit) are not on this PC"); shutil.rmtree(T, ignore_errors=True); sys.exit(0)

# ---------- a small film and what was said in it ----------
SAID = [("Hello everybody this is my bench.", .4), ("Wait, no, start again.", .9), ("I paid 8,000 dollars for this machine and it broke on the first day.", .3), ("Look at this hinge here.", .4), ("I was so sad when my dog died that week.", .5), ("But the hinge is easy to mend when you know how.", .4), ("That is all for today.", .5)]
WORDS, at = [], .3
for n, (s, gap) in enumerate(SAID, 1):
    W = s.split()
    for k, w in enumerate(W): WORDS.append({"w": w, "s": round(at, 2), "e": round(at + .24, 2), "p": 1., "db": -20., "gap": gap if k == len(W) - 1 else .04, "n": n, "force": 1.2 if len(w) > 5 else .1}); at += .28
    at += gap
LONG = round(at + .5, 2); N = int(LONG * 15)
def seen(where, face, wide=(1280, 720)):
    """what see.py would have written; face(k) -> a box or None at every looked-at picture"""
    d = os.path.join(T, where); os.makedirs(d, exist_ok=True); F = [face(k) for k in range(N)]; f = os.path.join(T, "raw %dx%d.mp4" % wide)
    if not os.path.isfile(f): subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "lavfi", "-i", f"testsrc2=s={wide[0]}x{wide[1]}:r=30:d={LONG}", "-pix_fmt", "yuv420p", "-preset", "ultrafast", "-threads", "2", f], check=True)
    dump(os.path.join(d, "seen.json"), {"source": f.replace("\\", "/"), "film": {"w": wide[0], "h": wide[1], "fps": 30, "long": LONG, "sound": False, "hdr": False, "turned": 0}, "words": WORDS, "talk_db": -20, "home": [0, 0], "cuts": [], "stills": [{"n": 1, "t": 2., "said": "a bench"}, {"n": 2, "t": 8., "said": "a hand on a hinge"}], "seconds": [],
        "track": {"rate": 15, "face": F, "lens": [None] * N, "mouth": [None] * N, "gaze": [None] * N, "hand": [None] * (N // 5 + 1), "camera": ["stands"] * N, "jitter": [0] * N, "moved": [1] * N}}); return d
head, nobody = seen("head", lambda k: [.42, .2, .56, .55]), seen("bench", lambda k: None)
MARKS = "\n".join(["1 | talk | | bench |", "2 | aside | | |", "3 | picture | number: 8,000 dollars @ 8,000 dollars | broke |", "4 | shown | | hinge |", "5 | talk | | sad | feeling", "6 | picture | how: how the hinge is mended @ easy to mend | mend |", "7 | talk | | today |", "FIX bench -> workbench"])

# ---------- the reading ----------
s = call("reading", "script", head); t("the script: seven pieces with their seconds and what is seen", all(f"[{n}]" in s for n in range(1, 8)) and "[8]" not in s and "PICTURE at 0:08.0: a hand on a hinge" in s, s)
A = os.path.join(T, "a.txt"); open(A, "w", encoding="utf-8").write(MARKS); s = call("reading", "take", head, A); r = json.load(open(os.path.join(head, "reading", "reading.json"), encoding="utf-8")); P = {p["n"]: p for p in r["pieces"]}
t("the marks are read: kind, what, and the second of the words", "WRONG" not in s and P[3]["mark"] == "picture" and (P[3]["kind"], P[3]["on"]) == ("number", "8,000 dollars") and P[3]["on_at"] == next(w["s"] for w in WORDS if w["w"] == "8,000"), s)
t("the first seconds are to be left, by code; a feeling by the reader; a wrongly heard word is corrected", P[1]["leave"] == "start" and P[5]["leave"] == "feeling" and r["fix"] == {"bench": "workbench"}, (P[1], r["fix"]))
open(A, "w", encoding="utf-8").write("1 | talk | | bench |\n3 | picture | number: 8,000 @ nine thousand | broke |\n4 | glorious | | |"); s = call("reading", "take", head, A)
t("what is wrong is said, piece by piece: a missing line, words nobody says, a mark that is none", all(x in s for x in ("piece 2 has no line", "\"nine thousand\" after the @ is not said", "\"glorious\" is no mark")), s)
open(A, "w", encoding="utf-8").write(MARKS); [call("reading", "take", d, A) for d in (head, nobody)]; s = call("pack", "marked", head, os.path.join(T, "m.png")); t("the script as a coloured picture", os.path.getsize(os.path.join(T, "m.png")) > 20000, s)

# ---------- the settings ----------
q = json.loads(call("pack", "settings", "pace: tight\nsubtitles: big, yellow, hand, top\nanimation: little\nmake it sparkle")); t("the settings in plain words; what is not understood is said", (q["pace"], q["size"], q["colour"], q["font"], q["where"], q["animation"], q["not understood"]) == ("tight", 80, "#FFD84A", "hand", "top", "little", ["make it sparkle"]), q)
q0 = json.loads(call("pack", "settings", "")); t("without settings: the usual ones, no animation, 60 seconds", (q0["pace"], q0["animation"], q0["length"], q0["not understood"]) == ("natural", "none", 60, []), q0); q = json.loads(call("pack", "settings", "animation: no")); t("\"no\" is no", q["animation"] == "none")

# ---------- the plan ----------
def plan(d, keep, words=""): st = dump(os.path.join(T, "st.json"), json.loads(call("pack", "settings", words))); k = os.path.join(T, "k.txt"); open(k, "w", encoding="utf-8").write(keep); f = os.path.join(T, "p.json"); os.path.isfile(f) and os.remove(f); s = call("pack", "plan", d, k, st, f); return s, json.load(open(f, encoding="utf-8")) if os.path.isfile(f) else None
s, p = plan(head, "KEEP 1 | the start\nKEEP 3-7 | the story"); t("two stretches round what is not for the viewer; a talking head fills the phone", "WRONG" not in s and p["frame"] == "follow" and [WORDS[k["words"][0]]["w"] for k in p["keep"]] == ["Hello", "I"], (s, p))
s, p = plan(nobody, "KEEP 1-7 | all of it"); t("a wide film without a face keeps its picture between bars, the subtitle right under it", p["frame"] == "bars" and p["bars"]["top"] >= 230 and p["bars"]["top"] + p["bars"]["high"] < p["place"] * 1920 < 1500, (s, p))
s, _ = plan(head, "KEEP 1-7 | all", "length: 10"); t("too long: the seconds are told", "WRONG" in s and "at most 10 are wanted" in s, s); s, _ = plan(head, "KEEP 3-99 | x"); t("a piece that is not there is refused", "no pieces 3-99" in s, s); s, _ = plan(head, "I like it"); t("no KEEP line: said", "no KEEP line" in s, s)

# ---------- the workflow, whole: the builder takes it, stand-ins answer, the tools really work ----------
import safe, flow_skill as FS, flow, flow_work, make_flow, flow_tools
from flow_tools_raw import key_of
for k, n in make_flow.NAMES.items():
    FS.new(n, make_flow.flow(k)); a = FS.read(n)["agents"]; t(f"the builder takes \"{n}\": three agents, all Haiku", [x["model"] for x in a if x["kind"] != "tool"] == ["haiku"] * 3 and len(a) == 8, a)
PIC = os.path.join(T, "sheet.jpg"); from PIL import Image; Image.new("RGB", (400, 300), "#507090").save(PIC)      # a sheet of stills: nobody looks at it here, but its colour becomes the bars'
class Host:
    address = key = ""; program = staticmethod(lambda: "claude"); show = lambda s, run: None; edit = lambda s, *a: (True, "done", {})
def film(name, d, title, words):
    dump(os.environ["FLOW_STAND_IN"], {"hooks": True, "real": ["pack_see", "pack_script", "pack_reading", "pack_cut", "pack_film"], "eyes.0": "=== stills_said ===\n1 | a bench\n2 | a hand on a hinge", "reader.0": ["=== marks ===\n1 | talk | | bench |", "=== marks ===\n" + MARKS], "cutter.0": "=== keep ===\nKEEP 1, 3-7 | all but the false start"}); flow_work.StandIn.used.clear()
    raw = json.load(open(os.path.join(d, "seen.json"), encoding="utf-8"))["source"]; home = os.path.join(T, "projects", title); os.makedirs(home); dump(os.path.join(home, "flow.json"), {"skill": name, "branch": "main", "materials": [{"id": "m1", "name": "raw.mp4", "path": raw, "length": LONG}]})
    into = os.path.join(home, "Made", "raw", "seen " + key_of((raw, os.path.getsize(raw)))); shutil.copytree(d, into); shutil.rmtree(os.path.join(into, "reading"), ignore_errors=True); os.makedirs(os.path.join(into, "stills")); os.makedirs(os.path.join(into, "reading")); shutil.copy(PIC, os.path.join(into, "reading", "sheet 1.jpg")); dump(os.path.join(into, "reading", "stills.json"), [{"n": 1, "t": 2.}, {"n": 2, "t": 8.}]); open(os.path.join(into, "seen.txt"), "w").write("RAW\nnine words")      # seen already: the ear and the face finder are not what is checked here
    m = flow_work.Maker(Host()); r = flow.FlowRun(home, m, lambda *a: None); r.closed.append(m.shut); r.give("raw", ["m1"]); r.give("settings", {"text": words} if words else None); r.start(); t0 = time.time()
    while time.time() - t0 < 7200 and r.r["state"] != "finished" and not any(s["state"] == "failed" for s in r.S.values()): time.sleep(.2)
    return r
def probe(f): d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", f], capture_output=True, text=True).stdout); return float(d["format"]["duration"]), next((s["width"], s["height"]) for s in d["streams"] if s["codec_type"] == "video")
try:
    for kind, d in (("none", nobody), ("little", head)):
        r = film(make_flow.NAMES[kind], d, kind, "subtitles: big" if kind == "none" else ""); state = {k: (s["state"], s["error"]) for k, s in r.S.items() if s["state"] != "done"}; t(f"{kind}: footage in, short out, through the engine", r.r["state"] == "finished", state)
        if r.r["state"] != "finished": continue
        c = lambda i: r.load_content(i, r.R[i]["v"]); f = c("video")["files"][0]; long, size = probe(f); L = json.load(open(f[:-4] + ".places.json", encoding="utf-8")); K = [x for x in L["log"] if x["what"] != "caption"]; words = " ".join(x["words"] for x in L["captions"])
        t("  ... upright, shorter than the footage, every kept word in the subtitles, the wrongly heard one corrected", size == (1080, 1920) and long < LONG - 1 and all(w in words for w in ("workbench", "paid", "mend", "today")) and "Wait" not in words, (size, long, words))
        t("  ... the reader was asked once more for the lines it left out", len([x for x in os.listdir(os.path.join(r.folder, "Made", "asked")) if x.startswith("reader.0")]) == 2)
        t("  ... no fault by the kit's check", "FAULT" not in c("checked")["text"], c("checked")["text"])
        if kind == "none": t("  ... and nothing is added", not K, K)
        else: S = json.load(open(json.load(open(f[:-4] + ".places.json", encoding="utf-8"))["base"][:-4] + ".json", encoding="utf-8"))["words"]; sad = next(w["s"] for w in S if w["w"] == "sad"); t("  ... something little is added: not in the first 3 seconds, not on the feeling", 1 <= len(K) <= 2 and all(x["from"] >= 2.6 and not x["from"] <= sad <= x["to"] for x in K), K)
finally:
    print(f"\n{ok} ok, {bad} wrong"); shutil.rmtree(T, ignore_errors=True)
sys.exit(1 if bad else 0)
