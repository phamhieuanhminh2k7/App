# Would the app's own builder take each trial's flow.json? (engine/flow_skill.validate, read only; nothing is run or saved)
import os, sys, json, copy
assert os.environ.get("APP_NOTE"), "set APP_NOTE to a file in a temp folder first"
sys.path.insert(0, "engine")
import flow_skill as FS
for t in sys.argv[1:]:
    d = json.load(open(f"research/night of roles/designer skill/trials/{t}/flow.json", encoding="utf-8"))
    d = {"kind": "flow", "format": 2, "branches": {}, **d}
    faults = []
    for x, f in [(r, FS.resource) for r in d["resources"]] + [(a, FS.agent) for a in d["agents"]]:
        try: f(x)
        except Exception as e: faults.append(f"{x.get('id')}: {type(e).__name__} {e}")
    if not faults:
        try:
            v = copy.deepcopy(d); [r.setdefault("asked_by", None) for r in v["resources"]]; [a.setdefault(k, []) for a in v["agents"] for k in ("always", "waits", "back")]; [s.setdefault("after", None) for a in v["agents"] for s in a["steps"]]; [f(x) for k, f in (("resources", FS.resource), ("agents", FS.agent)) for x in v[k]]; FS.check(v); FS.no_circle(v)
        except Exception as e: faults.append(f"{type(e).__name__} {e}")
    print(t, len(d["agents"]), "agents:", "taken by the app" if not faults else f"{len(faults)} faults; first: {faults[:4]}")
