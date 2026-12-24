import sys, os, json
sys.path.insert(0, "tools")
from role_run import call_many
D = "research/workers by role/skill/trials/job07 v1"
sheet = open(D+"/run/sheet.txt", encoding="utf-8").read()
def spec(role, out, extra=""):
    p = open(f"{D}/run/{role}.order.txt", encoding="utf-8").read() + extra
    open(f"{D}/run/{role}.{os.path.basename(out)}.prompt.txt", "w", encoding="utf-8").write(p)
    return {"role": role, "model": "haiku", "prompt": p, "system": sheet, "out": out}
def show(rs):
    for r in rs: print(r["ok"], r["seconds"], r["dollars"], r["try"], r["error"] or "")
show(call_many([spec("position", D+"/out/position.json"), spec("moves", D+"/out/moves.json")], run=D+"/run", at_once=6))
show(call_many([spec("callouts", D+"/out/callouts.json", open(D+"/out/moves.json", encoding="utf-8").read())], run=D+"/run", at_once=6))
