"""all numbers of all runs, free: python "research/workers by role/minecraft story/recount.py" """
import json, os, sys, math
HERE = "research/workers by role/minecraft story/"
sys.path[:0] = [HERE, "tools"]
import lib, solve
def load(p): return json.load(open(p, encoding="utf-8"))
def rows(p): return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []
def complete(d):
    if d.get("auto_camera"): d = {**d, "shots": solve.from_lines(d)}
    return solve.resolve(d)
def code_camera(d):
    d = {k: v for k, v in complete(d).items() if k != "auto_camera"}
    d["shots"] = solve.from_lines(d)
    return solve.resolve(d)
def houses(d):
    w = lib.World()
    for c in d.get("sets") or []:
        if isinstance(c, str): w.do(c)
    return any(v != "air" and y >= -59 and (abs(x - 3000) > 9 or z < 3) for (x, y, z), v in w.c.items())
out = []
for n in sorted(os.listdir(HERE)):
    r = HERE + n
    if not os.path.exists(r + "/result.json"): continue
    d = load(r + "/result.json"); notes = load(r + "/notes.json"); L = rows(r + "/ledger.jsonl")
    cost = sum(x["dollars"] for x in L); man = sum(x["dollars"] for x in L if x["role"].startswith("manager")); clock = (max(x["start"] + x["seconds"] for x in L) - min(x["start"] for x in L)) / 60
    now = lib.check(complete(d)); first = load(r + "/faults_first.json"); cc = lib.check(code_camera(d))
    row = {"run": n, "calls": len(L), "dollars": round(cost, 4), "per_min": round(cost * 3, 3), "manager_share": round(man / cost, 2), "minutes": round(clock, 2), "first": len(first), "final": len(load(r + "/faults_final.json")),
           "final_today_solver": len(now), "with_code_camera": len(cc), "camera_left": sum(f[0] == "camera" for f in cc), "houses": houses(d), "max_in": max(x["in"] + x["cache_read"] + x["cache_written"] for x in L)}
    if os.path.exists(r + "/fix/fix.json"):
        fx = load(r + "/fix/fix.json"); FL = rows(r + "/fix/ledger.jsonl")
        row.update(fix_dollars=round(sum(x["dollars"] for x in FL), 4), fix_s=fx["seconds"], applied=fx["applied"], fix_new=len(fx["new_faults"]), looked="+".join(fx["looked"]))
    if os.path.exists(r + "/fix2/fix.json"):
        fx = load(r + "/fix2/fix.json"); FL = rows(r + "/fix2/ledger.jsonl")
        row.update(fix2_dollars=round(sum(x["dollars"] for x in FL), 4), fix2_s=fx["seconds"], fix2_applied=fx["applied"], fix2_new=len(fx["new_faults"]), fix2_looked="+".join(fx["looked"]))
    mr = [x for x in L if x["role"].startswith("manager")]
    row.update(man_dollars=round(man, 4), man_in=sum(x["in"] + x["cache_read"] + x["cache_written"] for x in mr), man_out=sum(x["out"] for x in mr), cache_read=sum(x["cache_read"] for x in L), failed=sum(not x["ok"] for x in L))
    out.append(row)
    w = [f"# {n}", "", f"kind {notes['kind']}; calls {row['calls']}; ${row['dollars']} (manager {int(row['manager_share']*100)}%); {row['minutes']} min", f"faults: first {row['first']} -> final {row['final']}", ""]
    w += [f"- {f[0]} {f[1]}: {f[3][:160]}" for f in load(r + "/faults_final.json")]
    for k in ("repaired_by", "verdict", "look_change_faults", "job"):
        if k in notes: w.append(f"{k}: {notes[k]}")
    if "fix_s" in row: w.append(f"fix: ${row['fix_dollars']}, {row['fix_s']} s, looked {row['looked']}, applied {row['applied']}, new faults {row['fix_new']}")
    if "fix2_s" in row: w.append(f"fix again with the improved second look: ${row['fix2_dollars']}, {row['fix2_s']} s, applied {row['fix2_applied']}, new faults {row['fix2_new']}")
    open(r + "/RUN.md", "w", encoding="utf-8").write("\n".join(w) + "\n")
json.dump(out, open(HERE + "numbers.json", "w"), indent=1)
for x in out: print(x)
