import sys, json, copy
sys.path.insert(0,"../../../../../tools"); sys.path.insert(0,".")
import h3
h3.SIZE["van"]=((700,900),(220,320),6)
h3.SIZE["belt1"]=h3.SIZE["belt2"]=h3.SIZE["belt3"]=((220,320),(140,200),4)
import run, prompts
def seen(d):
    F=[]
    for n in ("belt1","belt2","belt3"):
        v=d["drawings"][n]
        if v["h"]<140: F.append(f"drawing {n}: h is {v['h']}, must be 140 to 200; in a picture it is a thin strip nobody reads as a belt")
        if sum(1 for s in v["shapes"] if s[0]=="circle" and s[3]>=22)<2: F.append(f"drawing {n}: needs 2 or more round rollers of radius 22 or more, and legs under the belt")
    return F
d,_=h3.load("b/fixed.json")
F=seen(d); print(len(F),"faults by the new check"); 
p=f"{prompts.SHEET}\n\nYOUR FILE:\n{json.dumps(d,separators=(',',':'))}\n\nFaults seen in a picture:\n{run.lines(F)}\n\nChange only what these need. Answer with the whole file."
run.ask("b","after_stills","haiku",p,"b/v5.json")
n,err=h3.load("b/v5.json"); m=copy.deepcopy(d)
for k in ("belt1","belt2","belt3"): m["drawings"][k]=n["drawings"].get(k,m["drawings"][k])
print("code repair:",h3.code_repair(m))
F=seen(m)+h3.check_world(h3.build(copy.deepcopy(m))); print(len(F),"faults after"); print("\n".join(F)); json.dump(m,open("b/final.json","w",encoding="utf-8"))
