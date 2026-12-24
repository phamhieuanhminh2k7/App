# The engine's raw tools walked through once with a stand-in step (no app, no model): see, said, cut, look, film, check, and both checks with one wrong answer each.
#   python test_engine.py some_raw_clip.mp4      its films lie in raw-work\kit\test\engine
import os, sys, json, types, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "engine")); import flow_tools as F
home = "C:/Users/Quan/raw-work/kit/test/engine"; shutil.rmtree(home, ignore_errors=True); os.makedirs(home); have = {}
class Job:
    mode = None; procs = []; gives = ["out", "film"]
    def __init__(s, used): s.used = s.reads = used; s.run = types.SimpleNamespace(folder=home, Q={"out": {"kind": "text", "name": "", "about": ""}, "film": {"kind": "video", "name": "", "about": ""}})
    def read(s, x): return have[x]
    def tell(s, *a): pass
    def check(s): pass
def do(tool, name, *used): r = F.TOOLS[tool]["fn"](Job(list(used)), None); have[name] = r["out"]; print("ok  ", tool, "|", r["said"]); return r
have["clip"] = {"text": "", "files": [os.path.abspath(sys.argv[1])], "data": None}; do("raw_see", "seen", "clip"); W = json.load(open(have["seen"]["data"]["seen"] + "/seen.json", encoding="utf-8"))["words"]; a, b = W[0]["w"], W[min(3, len(W) - 1)]["w"]
have["eyes"] = {"text": "1 | something is held up in the middle | middle", "files": [], "data": None}; do("raw_said", "seen", "seen", "eyes")
text = lambda d: {"text": "Here it is:\n```json\n" + json.dumps(d) + "\n```", "files": [], "data": None}; plan = {"pace": "natural", "keep": [{"at": [0, 14], "why": "test"}]}; edit = {"look": "raw", "moves": [{"do": "punch", "from": a, "to": b}], "things": []}
print("ok   raw_plan" if not F.CHECKS["raw_plan"](Job(["seen"]), {"p": json.dumps(plan)}) else "NOT  raw_plan", "| wrong one:", F.CHECKS["raw_plan"](Job(["seen"]), {"p": '{"keep": [{"from": "purple elephants"}]}'})[:1])
have["plan"] = text(plan); do("raw_cut", "cut", "seen", "plan")
print("ok   raw_edit" if not F.CHECKS["raw_edit"](Job(["cut"]), {"p": json.dumps(edit)}) else "NOT  raw_edit", "| wrong one:", F.CHECKS["raw_edit"](Job(["cut"]), {"p": '{"moves": [{"do": "fly", "from": "x"}]}'})[-1:])
have["edit"] = text(edit); do("raw_look", "look", "cut", "edit"); r = do("raw_film", "film", "cut", "edit"); print("     film:", os.path.isfile(r["film"]["files"][0])); do("raw_check", "verdict", "film")
