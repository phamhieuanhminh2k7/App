# The general tools of a film made of layers (engine/layered.py), without a model: a silent clip made here is read, cut, planned, drawn by two layers written here, joined and filmed.
#   python tools/test_layered.py            about a minute; everything in a folder of its own in Windows' temp folder
import json, os, re, shutil, subprocess, sys, tempfile, types
HERE = os.path.dirname(os.path.abspath(__file__)); D = tempfile.mkdtemp(prefix="layered_"); os.environ["APP_NOTE"] = os.path.join(D, "app.json"); os.environ["WORKSPACE"] = os.path.join(D, "ws"); os.makedirs(os.environ["WORKSPACE"])
sys.path[:0] = [os.path.join(os.path.dirname(HERE), "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
import flow_app, flow_tools as T, layered as Y      # noqa: E402  (flow_app first: the tools need the engine around them)
from flow import Broke, content                     # noqa: E402
good = bad = 0
def ok(what, x, why=""):
    global good, bad
    if x: good += 1
    else: bad += 1; print("  WRONG:", what, str(why)[:600])
clip = os.path.join(D, "clip.mp4"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=640x360:r=25:d=6", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-threads", "4", clip], check=True)
from PIL import Image                               # noqa: E402
card = os.path.join(D, "a red card.png"); Image.new("RGB", (300, 200), (200, 30, 30)).save(card)

class Run:
    """as much of a run as the tools ask for"""
    def __init__(self):
        q = lambda i, k, t="made": {"id": i, "name": i, "kind": k, "type": t, "gate": False, "about": ""}; self.name = "layered check"; self.d = {"skill": "x", "shape": "wide"}; self.folder = D
        self.Q = {x["id"]: x for x in [q("footage", "video", "variable"), q("pictures", "list", "variable"), q("film", "text"), q("chosen", "text"), q("cut", "text"), q("plan", "text"), q("ground_log", "text"), q("words_log", "text"), q("stills", "list"), q("music", "text"), q("video", "video"), q("sheet", "list")]}
        a = lambda i, tool, reads: {"id": i, "name": i.title(), "about": f"makes {i}", "kind": "one", "model": "sonnet", "effort": "medium", "tool": None, "reads": reads, "fixed": [], "examples": [], "instructions": f"You make {i}.", "steps": [{"works": [i], "gives": [], "tool": tool}]}
        self.A = {x["id"]: x for x in [a("ground", "film_layer", ["film", "plan"]), a("words", "film_layer", ["film", "plan", "ground_log"])]}; self.C = {}; self.R = {}; self.maker = types.SimpleNamespace(spec=None)
    def load_content(self, i, v): return self.C.get(i)
def job(run, used, gives, agent=None, **k):
    j = types.SimpleNamespace(run=run, used=used, gives=gives, agent=run.A.get(agent) or {"id": agent or "code"}, notes=[], problems=[], requests=[], decided=[], again=False, mode=None, key="x.0", procs=[], step={}); j.read = lambda x: run.C[x]; j.tell = lambda *a: None; j.check = lambda: None; j.__dict__.update(k); return j
def do(run, fn, used, gives, agent=None, maker=None, **k): r = fn(job(run, used, gives, agent, **k), maker); [run.C.__setitem__(g, r[g]) for g in gives]; return r
class Says:
    """a model that gives these answers, one after the other"""
    def __init__(self, *L): self.L, self.asked, self.pics = list(L), [], []
    def plain(self, job, model, prompt, who, why, effort=None, cache=False): self.system = prompt; self.model = model; return types.SimpleNamespace(close=lambda: None)
    def talk(self, job, w, text, pics=()): self.asked.append(text); self.pics.append(len(pics)); return self.L.pop(0)

r = Run(); r.C["footage"] = content("", [clip]); r.C["pictures"] = content("", [card]); do(r, Y.read, ["footage", "pictures"], ["film"]); f = r.C["film"]["data"]["film"]; d = Y.home(job(r, [], []))
ok("the footage is read at 30 pictures a second", f["n"] == 180 and (f["w"], f["h"]) == (640, 360), f); ok("silent footage has no words and no sound", f["words"] == [] and not f["sound"]); ok("the given picture has a name", f["pictures"] == {"a red card": "../given/a red card.png"} or "a red card" in f["pictures"], f["pictures"]); ok("it is told", "a red card" in r.C["film"]["text"] and len(r.C["film"]["files"]) == 2, r.C["film"])
ok("passages are read out of a table", Y.passages("| from | to | why |\n|---|---|---|\n| 1.0 | 3.0 | a |\n| 4 | 5.5 | b |") == [(1.0, 3.0), (4.0, 5.5)]); ok("a passage after the end is refused", any("ends after" in x for x in Y.cut_faults(job(r, ["film"], []), "| 5 | 9 | x |")))
r.C["chosen"] = content("| from | to | why |\n|---|---|---|\n| 1.0 | 3.0 | a |\n| 4 | 5.5 | b |"); do(r, Y.cut, ["film", "chosen"], ["cut"]); f = r.C["cut"]["data"]["film"]; ok("the footage is cut to its passages", f["n"] == 105, f["n"])
f["words"] = [["Every", .3, .6], ["word", .6, .9], ["counts.", .9, 1.4]]; f["faces"] = [[k * .25, [40, 60, 120, 140]] for k in range(14)]; r.C["cut"]["data"]["film"] = Y.keep(job(r, [], []), f, 9e12)
PLAN = "A short check.\n\n## Moments\n| moment | from | to | what the viewer sees |\n|---|---|---|---|\n| 1 | 0 | 1.5 | the card |\n| 2 | 1.5 | 3.5 | the footage |\n\n## Orders\n| moment | agent | from | to | order |\n|---|---|---|---|---|\n| all | ground | 0 | 3.5 | the footage, the red card on it |\n| 1 | words | 0.3 | 1.5 | the word counts, large |\n"
J = job(r, ["cut"], []); ok("good assignments pass", Y.plan_faults(J, PLAN) == [], Y.plan_faults(J, PLAN)); W = Y.plan_faults(J, PLAN.replace("| 1 | words", "| 1 | painter").replace("| 2 | 1.5", "| 2 | 1.9")); ok("an unknown agent and a gap are named", any("painter" in x for x in W) and any("begins at 1.9" in x for x in W), W); ok("the seat is told whom it can call", "ground (Ground)" in Y.called(J) and "## Orders" in Y.called(J)); r.C["plan"] = content(PLAN)
GROUND = "```js\nLAYER(\"ground\", (box, K) => { const v = K.footage(box), c = K.picture(box, \"a red card\", \"left:400px;top:40px;width:150px;height:100px\"); return async t => { await v.at(t); c.style.opacity = K.part(t, .2, .4); }; }, 10);\n```"
m = Says(GROUND, "KEEP"); do(r, Y.layer, ["cut", "plan"], ["ground_log"], "ground", m); ok("a layer is run, looked at once, and kept", len(m.asked) == 2 and m.pics[1] > 0, (m.asked[-1][:300], m.pics)); ok("its change log is measured", "a red card" in r.C["ground_log"]["text"] and "x 400 to 550" in r.C["ground_log"]["text"], r.C["ground_log"]["text"]); ok("the agent hears its orders and not the others' as its own", "YOUR ORDERS\n- moment all" in m.asked[0] and "words: the word counts" in m.asked[0]); ok("its own skill comes first", m.system.startswith("You make ground."))
word = lambda x, y: f"```js\nLAYER(\"words\", (box, K) => {{ const at = K.said(\"counts\", 0), e = K.el(box, \"left:{x}px;top:{y}px;font:800 60px Arial;color:#fff\", {{ name: \"word: counts\", text: \"COUNTS\" }}); return t => {{ e.style.opacity = t >= at && t < 1.5 ? 1 : 0; }}; }}, 70);\n```"
m = Says("```js\nLAYER(\"words\", (box, K) => { nothing.here(); return t => {}; }, 70);\n```", word(560, 90), word(60, 90), word(300, 250), "KEEP"); do(r, Y.layer, ["cut", "plan", "ground_log"], ["words_log"], "words", m); A = m.asked
ok("a page that breaks is said, with the words of the page", "nothing is not defined" in A[1], A[1][:400]); ok("letters outside the picture are seen by code", "reaches out of the picture" in A[2], A[2][:400]); ok("letters on the face are seen by code", "lies on the face" in A[3], A[3][:400]); ok("the last one stands", "word: counts" in r.C["words_log"]["text"], r.C["words_log"]["text"]); ok("it reads what stands there already", "a red card" in A[0])
m = Says(); do(r, Y.layer, ["cut", "plan", "ground_log"], ["words_log"], "words", m); ok("asked again with nothing new: no model", not m.asked)
m = Says(word(300, 270), "KEEP"); do(r, Y.layer, ["cut", "plan", "ground_log"], ["words_log"], "words", m, problems=[{"at": 1.2, "problem": "too high", "fix": "lower"}]); ok("what was sent back reaches the agent with its own file and a still", "too high" in m.asked[0] and "YOUR FILE AS IT IS" in m.asked[0] and m.pics[0] >= 2, m.pics)
do(r, Y.join, ["plan", "ground_log", "words_log"], ["stills"]); ok("the stills of all layers", len(r.C["stills"]["files"]) >= 1 and "- nothing" in r.C["stills"]["text"], r.C["stills"]["text"])
ok("a sound the app does not have is refused", any("no sound 'boom'" in x for x in Y.sound_faults(job(r, ["cut"], []), "Music: none\n| 1.0 | boom | x |"))); ok("the app's own sounds are told", "sound-pencil-writing" in Y.sounds_told(job(r, ["cut"], [])))
do(r, Y.film, ["stills"], ["video", "sheet"]); v = r.C["video"]["files"][0]; p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", v], capture_output=True, text=True).stdout)["streams"]; ok("the film: every picture, no sound where none was given", len(p) == 1 and int(p[0]["nb_frames"]) == 105 and p[0]["width"] == 640, p); q = os.path.join(D, "x.png"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1.2", "-i", v, "-frames:v", "1", q], check=True); im = Image.open(q).convert("RGB"); ok("the red card is in the film", im.getpixel((475, 90))[0] > 150 and im.getpixel((475, 90))[1] < 80, im.getpixel((475, 90)))
n = PLAN.replace("| 1 | words | 0.3 | 1.5 | the word counts, large |\n", ""); r.C["plan"] = content(n); do(r, Y.layer, ["cut", "plan", "ground_log"], ["words_log"], "words", Says()); ok("an agent without orders is not called and leaves nothing", "Not needed" in r.C["words_log"]["text"] and not os.path.isfile(os.path.join(d, "layers", "words.js")))
print(f"{good} right, {bad} wrong"); shutil.rmtree(D, ignore_errors=True); sys.exit(bool(bad))
