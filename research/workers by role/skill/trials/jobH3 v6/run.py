import sys, json, time, os, copy
sys.path.insert(0,"../../../../../tools"); sys.path.insert(0,".")
from role_run import call
from h3 import *
from prompts import *
def ask(way,role,model,prompt,out,system=None):
    r=call(way,role,model,prompt,out,system=system,timeout=600)
    print(way,role,r["ok"],r["error"],f"${r['dollars']:.4f} {r['seconds']}s")
    return r
def judge(way,f):
    d,err=load(f)
    if d is None: return None,[err]
    try: F=check_world(build(copy.deepcopy(d))) if way=="b" else check_world(d)
    except Exception as ex: F=[f"the file breaks the program: {ex!r}"]
    return d,F
def show(F): print(len(F),"faults"); print("\n".join(F[:45]))
def lines(F): return "\n".join("- "+x for x in F[:60])
if __name__=="__main__":
    cmd,way=sys.argv[1],sys.argv[2]; model={"a":"haiku","b":"haiku","c":"sonnet"}[way]
    if cmd=="make":
        ask(way,"make",model,PLAIN if way!="b" else SHEET,f"{way}/v1.json")
        d,F=judge(way,f"{way}/v1.json"); show(F)
        if way=="b" and d:
            print("code repair:",code_repair(d)); json.dump(d,open("b/v1r.json","w",encoding="utf-8")); _,F=judge("b","b/v1r.json"); show(F)
    elif cmd=="repair":
        src=sys.argv[3]; out=sys.argv[4]; d,F=judge(way,src)
        head=PLAIN if way!="b" else SHEET
        note=("Change only what these faults need. A fault that is not true: leave it and say so in note. " if way=="b" else "")
        ask(way,"repair",model,f"{head}\n\nYOUR FILE:\n{open(src,encoding='utf-8').read()}\n\nA program found these faults in it:\n{lines(F)}\n\n{note}Answer with the whole corrected file.",out)
        d,F=judge(way,out); show(F)
        if way=="b" and d:
            print("code repair:",code_repair(d)); json.dump(d,open(out.replace(".json","r.json"),"w",encoding="utf-8")); _,F=judge("b",out.replace(".json","r.json")); show(F)
    elif cmd=="check": d,F=judge(way,sys.argv[3]); show(F)
