import json, sys, copy
sys.path.insert(0,"../../../../../tools"); from run import *
d,_=load("b/v2r.json")
ch=json.load(open("b/look.json",encoding="utf-8"))
p=f"""{SHEET}

YOUR FILE:
{json.dumps(d,separators=(',',':'))}

Make these changes:
{chr(10).join(f"- {c['where']}: {c['change']}" for c in ch)}
- label 6: 'Three belts' breaks the rule: a number written as a word ('Three') is a number too. Write a label with no number.
Change only what these need. Answer with the whole file."""
ask("b","apply",  "haiku",p,"b/v3.json")
n,err=load("b/v3.json")
m=copy.deepcopy(d)
if n:
    for c in ch: 
        if c["where"] in (n.get("drawings") or {}): m["drawings"][c["where"]]=n["drawings"][c["where"]]
    if len(n.get("labels",[]))==14: m["labels"][5]=n["labels"][5]
    print("changed by the worker but not asked, dropped:",[k for k,v in (n.get("drawings") or {}).items() if v!=d["drawings"].get(k) and k not in [c["where"] for c in ch]])
print("code repair:",code_repair(m)); json.dump(m,open("b/v3r.json","w",encoding="utf-8"))
_,F=judge("b","b/v3r.json"); show(F)
