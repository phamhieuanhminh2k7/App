import sys, os, json, shutil, time
sys.path.insert(0, "tools"); D = "research/workers by role/skill/trials/job07 v1"; sys.path.insert(0, D); sys.path.insert(0, D+"/checks")
from role_run import call
from join import load
from check import check
NOTE = "Make the mate breathe: the queen should not move before second 12, and then slide slowly, 1.5 seconds."
def wish(mv): m = mv["moves"][3]; return [] if m["start"] == 12 and abs(m["end"]-m["start"]-1.5) < 1e-6 else [f"[moves] the change asked is not there: move 4 is {m['start']}-{m['end']}"]
sheet = open(D+"/run/sheet.txt", encoding="utf-8").read()
if not os.path.isdir(D+"/out_before_fix"): shutil.copytree(D+"/out", D+"/out_before_fix")
t0 = time.time()
print("wish on old:", wish(load(D+"/out/moves.json")))
def ask(role, extra):
    p = open(f"{D}/run/{role}.order.txt", encoding="utf-8").read().replace("\nTHE FILE YOU READ (moves):\n", "") + extra
    open(f"{D}/run/{role}.fix.prompt.txt", "w", encoding="utf-8").write(p)
    r = call(role=role+"-fix", model="haiku", prompt=p, system=sheet, out=f"{D}/out/{role}.json", run=D+"/run")
    print(role, r["ok"], r["seconds"], r["dollars"]); return r
old = load(D+"/out/moves.json")
ask("moves", "\n\nYOUR FILE NOW:\n" + json.dumps(old) + "\n\nTHE USER ASKS: " + NOTE + "\nChange only what this needs. Answer with the whole file.")
new = load(D+"/out/moves.json")
changed = [(a, b) for a, b in zip(old["moves"], new["moves"]) if a != b]
print("changed rows:", json.dumps(changed))
if changed:
    ask("callouts", "\n\nTHE FILE YOU READ (moves), new:\n" + json.dumps(new) + "\n\nYOUR FILE NOW:\n" + json.dumps(load(D+"/out/callouts.json")) +
        "\n\nWHAT CHANGED in moves (old row, new row): " + json.dumps(changed) + "\nChange only what this needs. Answer with the whole file.")
f = check(D+"/out", D+"/out/page.html") + wish(load(D+"/out/moves.json"))
print("\n".join(f) if f else "NO FAULT", "\nfaults:", len(f), "\nfix seconds", round(time.time()-t0, 1))
