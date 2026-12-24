# note 1, through the maker (the letterer): its old letters and the note; it gives its letters again. One Haiku call.
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import road; floor = road.floor
job = road.J("v3"); note = sys.argv[1]
T = floor.jload(job.o("tables.json")); old = {n: r.get("labels", []) for n, r in T["rows"].items() if r.get("labels")}
W = floor.jload(job.o("words.json"))["words"]; L = next(c for c in job.design["crew"] if c["name"] == "letterer")
p = (f"{L['text']}\nYOU WROTE THESE LETTERS (call number -> entries):\n{json.dumps(old)}\nTHE USER WATCHED THE VIDEO AND WROTE: {note}\nChange only what the note touches. "
     'Answer with only JSON: {"rows": {"<call number>": [the entries of that call after the change, [] for none]}, "rule": "one general sentence you will follow on every later video, naming nothing of this one"}')
got = floor.json_of(floor.model_call(job, "note: letterer", "haiku", p, None, effort="low"))
for n, v in got.get("rows", {}).items():
    if n in T["rows"]: T["rows"][n]["labels"] = v
floor.write(job.o("tables.json"), T); print(json.dumps(got))
