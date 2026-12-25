# Free check of the Minecraft short split by role: engine/build_split.py and engine/flow_tools_short.py. No model, no game, no net, nothing heard; Windows' temp folder.
#   python tools/test_short.py
import json, os, shutil, sys, tempfile, types
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); BOX = tempfile.mkdtemp(prefix="test_short_"); os.environ.update(APP_NOTE=os.path.join(BOX, "app.json"), SKILLS_HOME=os.path.join(BOX, "skills"), FLOW_STAND_IN=os.path.join(BOX, "answers.json")); json.dump({}, open(os.environ["FLOW_STAND_IN"], "w")); sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8")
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
t("Subtitles reads the change logs of the Animator and of Effects", {"anim_log", "fx_log"} <= set(ag["subtitles"]["reads"])); t("Effects reads the Animator's log and sees the stills", "anim_log" in ag["fx_maker"]["reads"] and ag["fx_maker"]["sees"] == ["stills"])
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
# ---------- a correction reads and writes only the shots it is about ----------
class Again(Job):
    mode = "adjust"; notes, requests = [], []; gives = ["shots", "anim_log"]; run = type("R", (), {"r": {"requests": []}, "skill": {"agents": []}, "R": {}, "folder": BOX, "maker": Run.maker}); problems = [{"item": "Shot 2", "problem": "the gold is small"}]
    def earlier(self, g): return {"text": {"shots": "```python\ndef h(f): return 1\n" + CODE.replace("lin(f, 31, 60)", "h(f)") + "\n```", "anim_log": log}[g]}
G = Again(); few = S.ms_anim_few(G) or {}; t("only the shot that is meant is shown, with its helper", "def shot_02" in few.get("shots", "") and "def h" in few["shots"] and "def shot_01" not in few["shots"] and "stays as it is" in few["plan"] and "Shot 1 |" not in few["anim_log"], few)
G.problems = [{"problem": "it is all too dark"}]; t("words that name no shot: it gets everything, as before", S.ms_anim_few(G) is None); G.problems = [{"problem": "at pictures 40-50 he floats"}]; t("a picture number names its shot", "def shot_02" in (S.ms_anim_few(G) or {}).get("shots", ""))
back = S.ms_anim_back(G, {"shots": "def h(f): return 2\ndef shot_02(f, s):\n    s.block('gold', 'gold_block', (h(f), 0, 0))", "anim_log": "Received: ok\nShot 2 | main: gold | look: nearer"}); A2 = M.apart(M.fenced(back["shots"]))
t("the new shot takes its place, the other stays word for word", A2[1] == M.apart(CODE)[1] and "h_2(f)" in A2[2] and "return 2" in A2[2] and "Shot 1 | main: wall" in back["anim_log"] and "nearer" in back["anim_log"], A2)
# ---------- Effects and Subtitles against the log ----------
J.have = {**J.have, "anim_log": log}; lab = next(r for r in q if r["name"].startswith("label")); y = (lab["box"][1] + lab["box"][3]) // 2; fx = lambda **k: "Received: ok\n" + json.dumps({"do": "caption", "words": "WOW", "from": 2, "to": 28, "y": y, **k})
f = S.ms_fx(J, {"effects": fx()}); t("big letters on a label are refused, with the free rows", any("would cover label" in x and "free rows" in x for x in f), f); f = S.ms_fx(J, {"effects": fx(y=90, size=6)}); t("in a free place they pass", f == [], f); f = S.ms_fx(J, {"effects": fx(y=S.LOOK["sub_y"])}); t("nothing lies on the subtitles' row", any("usual row" in x for x in f), f)
done = S.ms_fx_done(J, {"effects": fx(y=90, size=6)})["fx_log"]; t("Effects' own log can be read like the Animator's", [r["name"] for r in S.read_log(done)] == ['caption "WOW"'], done); J.have["fx_log"] = done
subs = lambda *r: "Received: both logs\n" + "\n".join(f"{w} | {y_} | -" for w, y_ in r); f = S.ms_subs(J, {"subs": subs(("One", 62), ("gold block", 62), ("falls.", 62))}); t("every word once, on its row", not [x for x in f if "script goes on" in x], f); f = S.ms_subs(J, {"subs": subs(("One", 62), ("block", 62), ("falls.", 62))}); t("a lost word is found", any("goes on with" in x for x in f), f); f = S.ms_subs(J, {"subs": subs(("One", 90), ("gold", 62), ("block falls.", 62))}); t("a subtitle on Effects' letters is found", any("covers caption" in x for x in f), f)
f = S.ms_subs(J, {"subs": subs(("One gold", 62), ("block", 62), ("falls.", 30))}); t("leaving the row for nothing is refused", any("usual row 62 is free" in x for x in f), f)
# ---------- the same feeling ----------
m = {"length_s": 34, "shot_s": 1.5, "camera": .07, "words_a_minute": 190, "subtitle_row": 62, "light": .45, "colours": [["#8090A0", .6], ["#508030", .4]]}; share, rows = S.consistent(m, [("a", dict(m))]); t("the same numbers are the same feeling", share == 1, rows); share, rows = S.consistent({**m, "camera": .3, "words_a_minute": 140}, [("a", m)]); t("another camera and another pace are named", share < 1 and {r[0] for r in rows if not r[3]} == {"camera", "words_a_minute"}, rows)
shutil.rmtree(BOX, ignore_errors=True); print(f"{ok} ok, {bad} failed"); sys.exit(bool(bad))
