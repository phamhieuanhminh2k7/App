# Watching a reference (engine/watch_reference.py), free: a small silent video of ffmpeg's own test patterns, and stand-in watchers instead of a model.
# usage: python tools/test_watch_reference.py
import json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); BOX = tempfile.mkdtemp(prefix="watch_reference_"); os.environ["APP_NOTE"] = os.path.join(BOX, "app.json"); sys.path.insert(0, os.path.join(APP, "engine"))
sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import watch_reference as w
good = bad = 0
def t(what, ok, tell=""):
    global good, bad; good += bool(ok); bad += not ok; print(f"{'ok  ' if ok else 'FAIL'}  {what}" + (f"   {tell}" if tell else ""), flush=True)
def film(name, parts, size="320x568", fps=25):
    """[(ffmpeg source, seconds)] joined with hard cuts, no sound"""
    f = os.path.join(BOX, name); cmd = ["ffmpeg", "-v", "error", "-nostdin", "-y"]
    for src, sec in parts: cmd += ["-f", "lavfi", "-t", str(sec), "-i", src + (":" if "=" in src else "=") + f"s={size}:r={fps}"]
    cmd += ["-filter_complex", "".join(f"[{i}:v]format=yuv420p,setsar=1[v{i}];" for i in range(len(parts))) + "".join(f"[v{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1[o]", "-map", "[o]", "-an", "-threads", "4", f]; subprocess.run(cmd, check=True, capture_output=True); return f
one = film("one.mp4", [("color=c=0x203040", 2), ("smptebars", 2), ("testsrc", 6), ("color=c=white", 1.5)]); two = film("two.mp4", [("color=c=white", 5), ("color=c=0xffe0a0", 5)], size="568x320")
again = os.path.join(BOX, "again.mp4"); subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", one, "-vf", "scale=240:426", "-crf", "32", "-an", again], check=True)
A, B, C = (os.path.join(BOX, x) for x in ("a", "b", "c")); a = w.by_code(one, A); b = w.by_code(two, B); c = w.by_code(again, C)
t("length, size and pictures a second", abs(a["info"]["seconds"] - 11.5) < 0.1 and a["info"]["width"] == 320 and a["info"]["fps"] == 25)
t("the three cuts at their seconds", len(a["cuts"]) == 3 and all(abs(x - y) < 0.09 for x, y in zip(a["cuts"], (2, 4, 10))), str(a["cuts"]))
R = a["stretches"]; t("the stretches cover the video without a hole", R[0]["from"] == 0 and abs(R[-1]["to"] - 11.5) < 0.1 and all(abs(x["to"] - y["from"]) < 0.011 for x, y in zip(R, R[1:])))
t("a long shot is split", max(r["to"] - r["from"] for r in R) <= w.LONGEST + 0.9, str([(r["from"], r["to"]) for r in R]))
t("a still ground is still and has its colour", R[0]["still_share"] == 1 and R[0]["colours"][0][1] > 0.95 and abs(int(R[0]["colours"][0][0][1:3], 16) - 0x20) < 8, str(R[0]["colours"]))
t("a silent video has no words and nothing invented", a["sound"]["silent"] and not a["sound"]["words"])
base = np.random.default_rng(1).random((60, 110)); from PIL import Image
big = Image.fromarray((base * 255).astype(np.uint8)).resize((1100, 600), Image.BICUBIC)
def moving(z=0.0, dx=0.0, n=30):
    out = []
    for i in range(n):
        k = 0.7 / (1 + z) ** (i / 30); W, H = 1100, 600; cx, cy = W / 2 + dx * W * 0.7 * i / 30, H / 2; out.append(np.asarray(big.transform((128, 72), Image.EXTENT, (cx - W * k / 2, cy - H * k / 2, cx + W * k / 2, cy + H * k / 2), Image.BILINEAR), dtype=np.float32))
    return np.stack(out)
t("the camera: still, closer, wider, sideways", [w.camera(moving(z, x), 30)["move"] for z, x in ((0, 0), (0.12, 0), (-0.12, 0), (0, 0.1))] == ["still", "closer", "wider", "picture goes left"], str([w.camera(moving(z, x), 30) for z, x in ((0, 0), (0.12, 0), (-0.12, 0), (0, 0.1))]))
p = np.zeros(100); p[::3] = 0.2; t("movement drawn in steps is told apart", abs(w.drawn_at(p, 30) - 10) < 0.6 and abs(w.drawn_at(np.full(100, 0.2), 30) - 30) < 0.1)
S = w.sheet(A, [0.5, 2.5, 5, 10.5]); t("a sheet for a watcher fits its size", S.size[0] <= 1500 and S.size[1] <= 1150, str(S.size))

asked = []
def stand_in(model, pictures, text, folder, role, system=None, **k):
    asked.append((role, model, len(pictures), text)); n = len([1 for x in asked if x[0] == role])
    if role == "made": return "```json\n" + json.dumps({"layers": [{"what": "test bars", "kind": "chart or number", "where": "whole picture", "size": "1.0", "look": "flat colours"}], "shot": "whole page or graphic", "style": "a test pattern", "full": "full"}) + "\n```"
    if role == "text": return "I cannot say" if n == 1 else '{"writing":[{"text":"7","job":"number","where":"centre","size":"0.2","look":"white","stressed":"","comes":"counts","said":"not spoken"}]}'
    if role == "move": return '{"camera":"still","things":[{"what":"a bar","does":"grows","way":"grows","from_s":1,"to_s":2}],"end_state":"bars","order":"bar grows"}'
    if role == "join": return "nothing to be read"
    if role == "act": return '{"answer":"no words here","word":"","shows":"","why":""}'
    if role == "repeat": return '{"always":["bars"],"sorts":[{"name":"plain page","does":"rests","stretches":[1],"same":"flat","differs":"colour"}],"carried":"","comes_back":"","one_off":[],"colour_meanings":[]}'
    if role == "point": return '{"about":"a test","point":"none","shape":[],"hook":"","best":[],"rule_of_change":"","held":"","weak":""}'
    if role == "closer": return "The bar is blue."
    return '{"material":8,"look":7,"movement":6,"telling":5,"all":7,"change_in_B":["x"]}'
quiet = lambda s: None; d = w.watch(one, A, answer=stand_in, say=quiet); n = len(a["stretches"]); w.watch(two, B, answer=stand_in, say=quiet); w.watch(again, C, answer=stand_in, say=quiet)
first = asked[: next(i for i, x in enumerate(asked) if x[0] == "point" or x[0] == "repeat") + 2]
t("every stretch gets every fixed question once, the first none about a join, silence none about words", sum(x[0] == "made" for x in first) == n and sum(x[0] == "move" for x in first) == n and not any(x[0] == "act" for x in first))
t("an answer that is no form is asked for once more, then left open", d["rows"][0]["text"] is not None and sum(x[0] == "join" for x in first) == 2 * (n - 1) and d["rows"][1]["join"] is None)
t("the cheap model watches", all(x[1] == "haiku" for x in first if x[0] in w.QUESTIONS)); t("the stand-in's words stand in the tables a designer reads", all(x in open(os.path.join(A, "tables.txt"), encoding="utf-8").read() for x in ("test bars", "bar grows", "plain page", "3 hard cuts", "nobody speaks")))
w.closer(A, 4, 6, "what colour is the bar?", answer=stand_in); t("a closer look is kept in the tables", "The bar is blue." in open(os.path.join(A, "tables.txt"), encoding="utf-8").read() and asked[-1][2] == 2)
same, small, other = w.alike(A, A), w.alike(A, C), w.alike(A, B); t("the same video is no distance from itself", same["all"] == 0, str(same)); t("the same video, smaller and worse, stays near", small["all"] < 0.08, str(small)); t("another video is far", other["all"] > 0.25 and other["all"] > 4 * small["all"], str(other))
t("a reader's word replaces the numbers' word", w.alike(A, B, judge="haiku", answer=stand_in)["all"] == 0.3)
shutil.rmtree(BOX, ignore_errors=True); print(f"\n{good} good, {bad} bad"); sys.exit(1 if bad else 0)
