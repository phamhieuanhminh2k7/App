# free: build every run's world again from its files (after a change in code), no model
import sys, json; sys.path[:0] = ["tools", "research/workers by role/among us wave 2/kit"]
import run as R
for n in sys.argv[1:]:
    f = f"{R.RUNS}/{n}"; way = n.split(".")[0]
    old = json.loads(R.read(f + "/result.json"))
    if way == "5":
        plan, err = R.run_script(json.loads(R.read(f + "/script.json")))
    else: plan = {k: json.loads(R.read(f"{f}/{k}.json")) for k in R.NAMES}
    extra = {k: v for k, v in old.items() if k not in ("run", "faults_first", "faults_after_models", "faults_left", "forced")}
    R.finish(n, plan, f, old["faults_first"], extra)
