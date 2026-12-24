import os, sys, json, copy
HERE = os.path.dirname(os.path.relpath(os.path.abspath(__file__))) or "."
sys.path[:0] = [os.path.join(HERE, "floor"), HERE, "tools", "engine"]
sys.dont_write_bytecode = True
import floor, see, role_run
JOBS = ("data", "map", "paper", "bees")
J = lambda p: json.load(open(p, encoding="utf-8"))
class Video:
    def __init__(v, name):
        v.name = name; v.job = floor.Job(f"{HERE}/jobs/{name}"); v.words = J(v.job.o("words.json"))
        p = f"{v.job.p}/drawings.json"; v.drawings = J(p) if os.path.exists(p) else {}
        v.W, v.H = v.job.design["frame"]; v.length = v.words["length"]
    def page(v, out, fixes=(), words=None, drawings=None):
        kinds = "\n".join(f["code"] for f in fixes if f.get("code"))
        return floor.build(v.job, [{k: q for k, q in f.items() if k != "code"} for f in fixes], words, out, v.drawings, kinds)
