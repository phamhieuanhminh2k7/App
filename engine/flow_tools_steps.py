# STEPS TO A RESULT (raw footage of somebody making something -> short): what this workflow needs beside flow_tools_raw.py, flow_tools_day.py (one edit, the short beside the original)
# and flow_tools_pack.py (the script read piece by piece). The work is done by research/raw to short/kit: steps_find.py, steps.py (24 December 2026).
#   steps_find   the film that was seen -> where the hands may have finished a step, by words and picture: proposals, not decisions
# Check of the maker's plan, nothing drawn: steps_plan (what raw_plan checks; and 45 to 60 seconds; no speech inside a stretch that runs faster).
import os, re
import safe
from flow import Broke
from flow_tools import tool, CHECKS
from flow_tools_raw import PLAN, data, json_of, kit, out, text_of, written
RUNS_CODE = False
def seen_json(d): return safe.read_json(os.path.join(d, "seen.json")) or {}
@tool("steps_find", "Looks for the moments where the hands have finished a step, by the words and by the picture")
def steps_find(job, maker):
    d = data(job, "seen")
    if not d: raise Broke("the film was not looked at yet", True)
    if not os.path.isfile(os.path.join(d, "steps.txt")):
        with safe.heavy("looking for the ends of steps", sort="cut"): job.tell("Looks where the hands finish something"); kit("steps_find", d, seen_json(d)["source"])
    t = text_of(os.path.join(d, "steps.txt")); return out(job, t, [], {"seen": d}, t.splitlines()[0][:150])
def steps_plan(job, answers):
    t = next((x for x in answers.values() if re.search(PLAN, x or "")), None)
    if t is None: return ["there is no JSON of the plan"] if not job.mode else []
    try: p = json_of(t)
    except ValueError as e: return [str(e)]
    d = data(job, "seen")
    if not d: return ["the film was not looked at yet"]
    bad = []; W = seen_json(d).get("words", [])
    for s in p.get("speed") or []:
        if not s.get("at"): bad.append("a \"speed\" row for this kind names seconds: \"at\": [from, to]"); continue
        a, b = s["at"]; said = [w["w"] for w in W if w["s"] < b - .05 and w["e"] > a + .05]
        if said and float(s.get("by", 1)) > 1.3: bad.append(f"speed {a} to {b}: somebody speaks there (\"{' '.join(said[:8])}\"); a fast voice is noise: take seconds without words")
    try: told = kit("cut", "check", d, written(job, "plan tried", p), minutes=10)
    except Broke as e: return bad + [x.strip() for x in str(e).splitlines() if x.strip()][:12]
    m = re.search(r"TOGETHER ([\d.]+) s", told); long = float(m[1]) if m else 0
    if not 43 <= long <= 62: bad.append(f"the film would be {long:.0f} s long; it has to be 45 to 60. Its pieces now:\n" + told[:told.find("TOGETHER")][:3500])
    return bad
CHECKS["steps_plan"] = steps_plan
