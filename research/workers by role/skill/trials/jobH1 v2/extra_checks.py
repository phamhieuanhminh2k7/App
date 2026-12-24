# every first file against the checks added after the look (they are the designer's blind spots of round one)
import sys, json
H="research/workers by role/skill/trials/jobH1 v2"
sys.argv=["x","none"]
src=open(H+"/after.py",encoding="utf-8").read().split('if sys.argv[1]=="look"')[0]
exec(src)
c=add_look_checks()
for n,p in (("haiku alone","a_haiku"),("sonnet alone","c_sonnet"),("haiku roles","b_roles")):
    F=c(load(f"{H}/{p}/best.json")); print(n,len(F),[x[2] for x in F])
for p in ("a_haiku","b_look","fix_a","fix_b","b_roles","c_sonnet"):
    print(p, [(r["role"],r["out"],r["seconds"],round(r["dollars"],5)) for r in map(json.loads,open(f"{H}/{p}/ledger.jsonl",encoding="utf-8"))])
