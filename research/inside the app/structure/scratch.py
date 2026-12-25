# The same agent on the same finished video with and without what Opus handed down (the app's own test of one agent, on a copy): scratch.py make | test <branch> <key> <agent>
import json, os, re, sys, copy, time
sys.path.insert(0, os.path.join("research", "inside the app", "structure"))
import importlib.util as I; s = I.spec_from_file_location("g3", os.path.join("research", "inside the app", "structure", "go.py")); g = I.module_from_spec(s); s.loader.exec_module(g)
B = {"from scratch": True, "handed down": False}; AG = "scene_standing"
def bare(b):
    """without: the kind of the work, what Opus learnt, the example, the arrangements in the forms"""
    b = copy.deepcopy(b)
    for x in b["steps"]:
        if x.get("code"): continue
        w = x["works"]; tail = w[w.index("\n\nYOUR WORKERS"):] if "\n\nYOUR WORKERS" in w else ""; w = w.split("\n\nYOUR WORKERS")[0]; w = re.split(r"\n+YOUR KIND", w)[0]; w = re.split(r"\n+WHAT OPUS LEARNT", w)[0]; w = re.split(r"\n(?=- )", w)[0]; x["works"] = w + tail; x.pop("example", None)
    return b
if sys.argv[1] == "make":
    T = g.teams(); f = g.safe.read_json(os.path.join("skills", g.N + ".flow")); a = next(a for a in f["agents"] if a["id"] == AG)
    for n, w in B.items():
        try: g.call("flow/branch", {"name": g.N, "do": "new", "branch": n})
        except SystemExit as e: print(e)
        b = bare(T[AG]) if w else T[AG]; print(n, sum(len(x.get("works", "")) for x in b["steps"]), g.call("flow/skill", {"name": g.N, "branch": n, "ops": [{"op": "agent.set", "id": AG, "set": {"steps": [{**a["steps"][0], "block": b}]}}]})["ok"])
else: print(g.call("flow/skill/test", {"name": g.N, "branch": sys.argv[2], "agent": sys.argv[4], "video": g.V(sys.argv[3])}))
