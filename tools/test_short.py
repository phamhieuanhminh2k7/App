# Free check of the Minecraft short split by role: engine/build_split.py and engine/flow_tools_short.py. No model, no game, no net, nothing heard; Windows' temp folder.
#   python tools/test_short.py
import json, os, shutil, sys, tempfile, types
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); BOX = tempfile.mkdtemp(prefix="test_short_"); os.environ.update(APP_NOTE=os.path.join(BOX, "app.json"), WORKSPACE=os.path.join(BOX, "workspace"), FLOW_STAND_IN=os.path.join(BOX, "answers.json")); json.dump({}, open(os.environ["FLOW_STAND_IN"], "w")); sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8")
import flow_skill as FS, flow_tools as T, flow_tools_mc as M, flow_tools_short as S, build_from_reference as B, build_split as BS
ok = bad = 0
def t(name, good, more=""):
    global ok, bad
    ok += bool(good); bad += not good; good or print("FAIL", name, str(more)[:400])
# ---------- the split ----------
F = B.most([B.clean({"spoken": "unseen narrator", "footage": "a game", "captions": "word by word", "silent_text": "no", "facts": "yes", "drawn": [], "kind": "k", "subject": "s", "matters": "m", "same": [], "new": []})], {"spoken": 140, "under": True, "info": {"width": 1080, "height": 1920, "seconds": 44.6}, "colours": [], "long": 1.3})
A = B.answered(F); d, L = B.shape(F, A); sh = d.pop("shape"); n = FS.new("Split", d); D = FS.read(n); ag = {a["id"]: a for a in D["agents"]}
t("a reference filmed in a game asks who films it, and the app offers to", any(q["guess"] == BS.FILMS for q in B.questions(F)))
t("one agent for each judgement, never one that does everything", {"writer", "speaker", "planner", "set_builder", "animator", "fx_maker", "subtitles", "music_chooser", "reviewer", "watchers", "checker"} <= set(ag))
t("Subtitles reads the change logs of the Animator and of Effects", {"anim_log", "fx_log"} <= set(ag["subtitles"]["reads"])); t("Effects reads the Animator's log and sees the stills", "anim_log" in ag["fx_maker"]["reads"] and ag["fx_maker"]["sees"] == ["overview"])
t("the reviewer has two jobs, and the watchers work between them", len(ag["reviewer"]["steps"]) == 2 and ag["watchers"]["model"] == "haiku" and "seen" in ag["reviewer"]["steps"][1]["reads"])
t("a fault can go to whoever owns it", set(ag["reviewer"]["back"]) >= {"writer", "animator", "fx_maker", "subtitles"})
F2 = {**F, "captions": "none", "music": False}; d2, _ = B.shape(F2, A); d2.pop("shape"); i2 = {a["id"] for a in d2["agents"]}; t("what the reference has not, nobody makes: no captions, no music", not {"subtitles", "music_chooser"} & i2); FS.new("Split 2", d2)
d3, _ = B.shape(F, B.answered(F, {"words": "I give the finished words"})); d3.pop("shape"); FS.new("Split 3", d3); t("he gives the words himself: no Writer, the words are his", "writer" not in {a["id"] for a in d3["agents"]} and next(r for r in d3["resources"] if r["id"] == "script")["type"] == "variable")
# ---------- the change log ----------
PLAN = "Received: ok\n## Places\n- yard: grass\n## Shot 1 | 1-30 | place: yard\nx\n## Shot 2 | 31-60 | place: yard\ny"
CODE = "def shot_01(f, s):\n    s.man('he', (0, 0, 0), arm_r=f)\n    for i in range(4): s.block(f'wall/{i}', 'stone', (i - 1.5, 2, 2))\n    s.label('l', '64', (0, 3, 0), on=1)\n    s.shoot([(-1.5, 0, 0), (1.5, 3.4, 0)], side=mix(0, 9, lin(f, 1, 30)))\ndef shot_02(f, s):\n    s.block('gold', 'gold_block', (0, 0, 0))\n    s.shoot([(-.5, 0, 0), (.5, 1, 0)], side=mix(0, 9, lin(f, 31, 60)))"
SEC = "The video has 60 pictures, 30 a second.\nLine 1, pictures 1-55: One@1 gold@16 block@31 falls.@45"
class Run: skill = {"agents": []}; R = {}; folder = BOX; maker = types.SimpleNamespace(spec=None)
class Job:
    run = Run; used = {"plan": 1, "seconds": 1, "anim_log": 1, "fx_log": 1}; mode = ""; have = {"plan": PLAN, "seconds": SEC, "anim_log": "", "fx_log": ""}
    def read(self, x): return {"text": self.have.get(x, ""), "data": None, "files": []}
M.slot_of = lambda job: 1; J = Job(); out = {"shots": CODE, "anim_log": "Received: plan ok\nShot 1 | main: wall | look: a wall\nShot 2 | main: gold | look: gold"}
t("shots that stand in one text are taken apart: a change of one films only that one", set(M.apart(CODE)) == {1, 2} and "gold" not in M.apart(CODE)[1]); f = S.ms_anim(J, out); t("good shots with a good log pass", f == [], f)
f = S.ms_anim(J, {**out, "anim_log": out["anim_log"].replace("main: gold", "main: silver")}); t("a main thing that is not on the picture is found", any("silver" in x and "gold" in x for x in f), f); f = S.ms_anim(J, {**out, "shots": CODE.replace("mix(0, 9, lin(f, 31, 60))", "0")}); t("a camera that stands still is found", any("stands still" in x for x in f), f)
P = M.apart("K = 2\ndef a(f): return K * f\ndef b(f): return 1\ndef shot_01(f, s): s.x(a(f))\ndef shot_02(f, s): s.x(b(f))"); t("a shot carries only the helpers it uses, over any road", "K = 2" in P[1] and "def a" in P[1] and "def b" not in P[1] and "def a" not in P[2], P)
log = S.ms_anim_done(J, out)["anim_log"]; q = S.read_log(log); t("code writes the places: every shot, the main thing marked, many pieces as one thing, the label with its words", {r["who"] for r in q} == {"Shot 1", "Shot 2"} and any(r["name"] == "wall" and r["main"] for r in q) and any(r["name"] == 'label "64"' for r in q) and any(r["name"] == "he's face" for r in q), log)
t("measuring a measured log again changes nothing", S.anim_text(J, CODE, log) == log)
# ---------- the shelf: what one video built, the next one calls ----------
import shot_shelf as H
CART = "def cart(s, name, at, k=1):\n    x, y, z = at\n" + "".join(f"    s.block(name + '/{i}', 'red_concrete', (x + {i} * .5, y, z), size=.5 * k)\n" for i in range(7))
fr = types.SimpleNamespace(d={"skill": "Split"}, R={}, title=lambda: "Video A"); got = H.harvest(fr, CART + "\ndef mix2(a): return a\n" + CODE.replace("s.block('gold', 'gold_block', (0, 0, 0))", "cart(s, 'c', (0, 0, 0))")); t("a thing of many pieces goes onto the shelf with its size, a small helper does not", got == ["cart"] and "3.5 wide" in H.told("Split") and "red_concrete" in H.told("Split"), (got, H.told("Split")))
t("the same thing does not come twice", H.harvest(fr, CART + "\n" + CODE.replace("s.block('gold', 'gold_block', (0, 0, 0))", "cart(s, 'c', (0, 0, 0))")) == [])
Run.d = {"skill": "Split"}; f = S.ms_anim(J, {"shots": CODE.replace("s.block('gold', 'gold_block', (0, 0, 0))", "cart(s, 'gold', (0, 0, 0))"), "anim_log": out["anim_log"]}); t("the next video calls it without having its code", not [x for x in f if "does not run" in x], f); Run.d = {"skill": "none"}
# ---------- a correction reads and writes only the shots it is about ----------
class Again(Job):
    mode = "adjust"; notes, requests = [], []; gives = ["shots", "anim_log"]; run = type("R", (), {"r": {"requests": []}, "skill": {"agents": []}, "R": {}, "folder": BOX, "maker": Run.maker}); problems = [{"item": "Shot 2", "problem": "the gold is small"}]
    def earlier(self, g): return {"text": {"shots": "```python\ndef h(f): return 1\n" + CODE.replace("lin(f, 31, 60)", "h(f)") + "\n```", "anim_log": log}[g]}
G = Again(); few = S.ms_anim_few(G) or {}; t("only the shot that is meant is shown, with its helper", "def shot_02" in few.get("shots", "") and "def h" in few["shots"] and "def shot_01" not in few["shots"] and "stays as it is" in few["plan"] and "Shot 1 |" not in few["anim_log"], few)
G.problems = [{"problem": "it is all too dark"}]; t("words that name no shot: it gets everything, as before", S.ms_anim_few(G) is None); G.problems = [{"problem": "at pictures 40-50 he floats"}]; t("a picture number names its shot", "def shot_02" in (S.ms_anim_few(G) or {}).get("shots", ""))
back = S.ms_anim_back(G, {"shots": "def h(f): return 2\ndef shot_02(f, s):\n    s.block('gold', 'gold_block', (h(f), 0, 0))", "anim_log": "Received: ok\nShot 2 | main: gold | look: nearer"}); A2 = M.apart(M.fenced(back["shots"]))
t("the new shot takes its place, the other stays word for word", A2[1] == M.apart(CODE)[1] and "h_2(f)" in A2[2] and "return 2" in A2[2] and "Shot 1 | main: wall" in back["anim_log"] and "nearer" in back["anim_log"], A2)
back = S.ms_anim_back(G, {"anim_log": "Received: ok\nShot 2 | main: gold | look: only this"}); t("one line of the log corrected: the other lines stay", "Shot 1 | main: wall" in back["anim_log"] and "only this" in back["anim_log"], back)
# ---------- Effects and Subtitles against the log ----------
J.have = {**J.have, "anim_log": log}; lab = next(r for r in q if r["name"].startswith("label")); y = (lab["box"][1] + lab["box"][3]) // 2; fx = lambda **k: "Received: ok\n" + json.dumps({"do": "caption", "words": "WOW", "from": 2, "to": 28, "y": y, **k})
f = S.ms_fx(J, {"effects": fx()}); t("big letters on a label are refused, with the free rows", any("would cover label" in x and "free rows" in x for x in f), f); f = S.ms_fx(J, {"effects": fx(y=90, size=6)}); t("in a free place they pass", f == [], f); f = S.ms_fx(J, {"effects": fx(y=S.LOOK["sub_y"])}); t("nothing lies on the subtitles' row", any("usual row" in x for x in f), f)
done = S.ms_fx_done(J, {"effects": fx(y=90, size=6)})["fx_log"]; t("Effects' own log can be read like the Animator's", [r["name"] for r in S.read_log(done)] == ['caption "WOW"'], done); J.have["fx_log"] = done
subs = lambda *r: "Received: both logs\n" + "\n".join(f"{w} | {y_} | -" for w, y_ in r); f = S.ms_subs(J, {"subs": subs(("One", 62), ("gold block", 62), ("falls.", 62))}); t("every word once, on its row", not [x for x in f if "script goes on" in x], f); f = S.ms_subs(J, {"subs": subs(("One", 62), ("block", 62), ("falls.", 62))}); t("a lost word is found", any("goes on with" in x for x in f), f); f = S.ms_subs(J, {"subs": subs(("One", 90), ("gold", 62), ("block falls.", 62))}); t("a subtitle on Effects' letters is found", any("covers caption" in x for x in f), f)
f = S.ms_subs(J, {"subs": subs(("One gold", 62), ("block", 62), ("falls.", 30))}); t("leaving the row for nothing is refused", any("usual row 62 is free" in x for x in f), f)
# ---------- what the watched films showed (research/inside the app/watched): sound, sizes, counts, the camera in rock ----------
C = S.cards("sounds"); snd = lambda i: os.path.join(APP, "resources", C[i]["use"]["file"]); V = -20.0
if os.path.isfile(snd("sound-spring-up")):
    sp, th = S.sound_plan(snd("sound-spring-up"), 5, 30, V), S.sound_plan(snd("sound-dull-thud"), 5, 30, V); t("a tone that lasts lies 10 dB under the voice, a blow 3: by what the ear hears, not by the peak", sp["tone"] and sp["under"] == 10 and th["under"] == 3 and abs(S.heard_as(snd("sound-spring-up"))[0] + sp["gain"] - (V - 10)) < .11, (sp, th, S.heard_as(snd("sound-spring-up"))))
    e = S.sound_plan(snd("sound-spring-up"), 29.4, 30, V); t("a sound near the end fades before the film ends", e["keep"] <= .55 and e["fade"] >= .25 and e["keep"] + 29.4 < 30, e)
IN = M.compiled([{"do": "inside", "code": "def place_yard(p):\n    p.fill(-3, 0, 2, 3, 5, 4, 'stone')\n    p.fill(-1, 0, 2, 1, 2, 4, 'air')\n    p.fill(5, 0, 0, 5, 0, 0, 'poppy')", "name": "yard", "i": 0, "points": [[M.middle(0)[0] + .5 - x, M.G + y, M.middle(0)[1] + .5 + z] for x, y, z in ((2, 1, 3), (0, 1, 3), (0, 4, 3), (0, 3, -5), (0, -1.5, -5), (5, .2, 0))]}])[0]; t("the camera in a block, in a tunnel cut into it, over a flower, under the ground", IN.get("in") == [0, 2, 4], IN)
J2 = Job(); J2.have = {**J.have, "plan": PLAN, "places": "def place_yard(p):\n    p.fill(-9, 0, -9, 9, 9, 9, 'stone')"}; J2.used = {**Job.used, "places": 1}; f = S.ms_anim(J2, out); t("a shot filmed out of the rock is sent back", any("inside a block" in x for x in f), f)
FL = M.compiled([{"do": "shot", "n": 1, "i": 0, "first": 1, "last": 20, "code": "def shot_01(f, s):\n    s.block('a', 'stone', (0, 0, 0))\n    s.cam((0, 2, -5), (6 if f == 1 else f * .01, 1, 0))"}])[0]; t("a first picture with a view of its own takes the view of the second", FL["frames"][0]["cam"] == FL["frames"][1]["cam"], FL["frames"][0])
f = S.ms_anim(J, {**out, "shots": CODE.replace("s.shoot([(-.5, 0, 0), (.5, 1, 0)], side=mix(0, 9, lin(f, 31, 60)))", "s.shoot([(-9, 0, 0), (9, 1, 0)], side=mix(0, 9, lin(f, 31, 60))) if f > 40 else s.shoot([(-.5, 0, 0), (.5, 1, 0)])")}); t("a thing that is a dot on its word is sent back, though it was large before", any("Shot 2" in x and "a dot on a phone" in x for x in f), f)
c = json.loads(S.ms_fx_right(J, {"effects": json.dumps({"do": "counter", "start": 0, "end": 64, "from": 5, "to": 30, "hold": 28})})["effects"]); t("a count stands on its last value for 20 pictures", c["to"] - c["hold"] >= 20 and c["to"] <= 60, c); f = S.ms_fx(J, {"effects": "Received: ok\n" + json.dumps({"do": "counter", "start": 0, "end": 64, "from": 2, "to": 58, "hold": 30, "y": 90, "size": 6})}); t("a count beside a label of the same number is refused", any("same number" in x for x in f), f)
# ---------- a thing is drawn only when its own spot is in the picture (video 5 was empty from 40 blocks up), and no film without its subtitles (video 6) ----------
import re
from flow import Broke
def job_of(body, last=20): return M.compiled([{"do": "shot", "n": 1, "i": 0, "first": 1, "last": last, "code": "def shot_01(f, s):\n" + "".join(f"    {l}\n" for l in body)}])[0]
up = lambda r: [float(m[1]) - M.G for x in r.get("made", []) if (m := re.match(r"summon \w+_display \S+ (\S+) ", x))]
HI = job_of(["s.block('cube', 'gold_block', (0, 40, 0))", "s.man('he', (2, 40, 0))", "s.cam((0, 41, -6), (0, 41, 0))"]); t("a thing 40 blocks up is summoned at the height the camera aims at, not above the ground", up(HI) and all(abs(h - 41) < 1 for h in up(HI)) and M.unseen(HI["made"], HI["frames"]) == [], (HI.get("error"), up(HI)[:4]))
gold = next(m for x in HI["frames"][0]["cmds"] if "_cube," in x and (m := M.DRAWN.match(x))); t("  ... and its drawing still ends where it was asked for", abs(up(HI)[0] + float(gold[3]) - 40) < .002, (up(HI)[0], gold.groups()))
LOW = job_of(["s.block('cube', 'gold_block', (0, 0, 0))", "s.cam((0, 2, -6), (0, 1, 0))"]); t("near the ground everything stays as it was", up(LOW) == [2.0] and not any(c.startswith("tp ") for x in LOW["frames"] for c in x["cmds"]), up(LOW))
DROP = job_of(["y = 40 - 2 * (f - 1)", "s.block('cube', 'gold_block', (0, y, 0))", "s.cam((0, y + 1, -6), (0, y, 0))"]); mv = [c for x in DROP["frames"] for c in x["cmds"] if c.startswith("tp ")]; t("falling with the camera: the spot follows in steps, and every picture draws it", 2 <= len(mv) <= 10 and M.unseen(DROP["made"], DROP["frames"]) == [], (DROP.get("error"), mv))
SIDE = job_of(["s.block('cube', 'gold_block', (40, 0, 0))", "s.cam((40, 2, -6), (40, 1, 0))"]); t("far to the side too", M.unseen(SIDE["made"], SIDE["frames"]) == [] and "error" not in SIDE, SIDE.get("error"))
cube = f"{M.TAG}_cube"; old = [f'summon block_display 5700.500 {M.G + 2:.3f} 0.500 {{Tags:["{M.TAG}","{cube}"],x}}']; fr = [{"f": 7, "cam": [5700.5, M.G + 40, -6, 0, 0], "fov": 45, "cmds": [f"data merge entity @e[tag={cube},limit=1] {{transformation:{{translation:[0.0000f,39.0000f,0.0000f],scale:[1.0000f,1.0000f,1.0000f]}}}}"]}]; t("the job as the kit wrote it before is refused by the check", M.unseen(old, fr) == [(7, "cube")], M.unseen(old, fr))
class Cut(Job):
    run = types.SimpleNamespace(A={"subtitles": {"name": "Subtitles"}}, maker_of={"subs": ("subtitles", 0)})
WD, _ = M.words_of(J)
def cut(text):
    try: S.all_subtitled(Cut(), *S.subs_of(text, WD, 60), WD); return ""
    except Broke as e: return str(e)
t("the Cut makes no film when no subtitle can be read, and names the agent", "Subtitles" in cut("One gold / row 62") and "no line" in cut("One gold / row 62"), cut("One gold / row 62")); t("  ... nor when words are missing", "covers 1 of the 4 words" in cut("One | 62"), cut("One | 62")); t("  ... every word covered: it works, also with 62%", cut("One gold | 62%\nblock falls. | 62") == "")
from PIL import Image
import numpy as np
sm = os.path.join(BOX, "small"); os.makedirs(sm); rng = np.random.default_rng(1); base = np.kron(rng.integers(0, 255, (40, 23)), np.ones((16, 16))).astype(np.uint8)[:640, :360]
for k in range(1, 61): Image.fromarray(np.roll(base, k if k < 31 else 30, 1) if k != 12 else 255 - base).save(os.path.join(sm, f"f{k:05d}.jpg"))
L_ = S.every_picture(sm, 60, S.shots_run(J, CODE), {1: {"main": "wall"}, 2: {"main": "gold"}}, [], snd("sound-dull-thud"), ["x at 1 s"]); t("the reviewer is told what lies between its pictures, and what the sound does", any("other picture at 12" in x for x in L_) and any("nothing moves" in x for x in L_) and any("same view" in x for x in L_) and any("sound" in x and "end" in x for x in L_), L_)
# ---------- the same feeling ----------
m = {"length_s": 34, "shot_s": 1.5, "camera": .07, "words_a_minute": 190, "subtitle_row": 62, "light": .45, "colours": [["#8090A0", .6], ["#508030", .4]]}; share, rows = S.consistent(m, [("a", dict(m))]); t("the same numbers are the same feeling", share == 1, rows); share, rows = S.consistent({**m, "camera": .3, "words_a_minute": 140}, [("a", m)]); t("another camera and another pace are named", share < 1 and {r[0] for r in rows if not r[3]} == {"camera", "words_a_minute"}, rows)
shutil.rmtree(BOX, ignore_errors=True); print(f"{ok} ok, {bad} failed"); sys.exit(bool(bad))
