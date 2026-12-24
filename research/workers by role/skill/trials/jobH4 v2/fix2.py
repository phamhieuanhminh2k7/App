import sys, os, json
D=os.path.dirname(__file__).replace("\\","/"); sys.path.insert(0,"tools"); sys.path.insert(0,D)
from role_run import call
from checks import load, check, extra, pos, ALL
read=lambda f:open(f,encoding="utf-8").read()
WISH=("A CHANGE THE USER ASKS FOR: at the last pass the whole back four (D2 D3 D4 D5) should stand 10 metres further from their own goal (10 m lower y at the second pass 9 starts than now), as if stepping up to catch Novak offside. Novak must still be onside and still score.")
def wish(old,new):
    F=[]
    t0=old["passes"][8]["start"]; t1=new["passes"][8]["start"]
    for i in ("D2","D3","D4","D5"):
        a=pos(old["moves"][i],t0)[1]; b=pos(new["moves"][i],t1)[1]
        if a-b<9.9: F.append(f"wish | t={t1} | {i} | at pass 9 y={b:.1f}, was {a:.1f}; need {a-10:.1f} or lower")
    return F
def changed(old,new):
    who=[i for i in ALL if old["moves"][i]!=new["moves"].get(i)]
    return who, [k for k in ("passes","shot","camera","words","replay") if old[k]!=new.get(k)], [p["n"] for p,q in zip(old["passes"],new["passes"]) if p!=q]
def run(way,src,isb):
    old=load(src); order=read(D+"/order.md")+(read(D+"/order_look.md") if isb else "")
    base=lambda d: check(d)+(extra(d) if isb else [])
    cur=read(src); faults=[]; best=None
    for n in (1,2):
        p=order+"\n\n# YOUR FILE SO FAR\n"+cur+"\n# "+WISH+("\n# WHAT IS STILL WRONG\n"+"\n".join(faults) if faults else "")+"\n\nChange only what this needs, keep every rule, answer with the whole file (JSON only)."
        x=call(D+"/"+way+"/fix","fix","haiku",p,D+"/"+way+"/fix/v%d.json"%n); print(way,n,x["ok"],x["error"],x["dollars"],x["seconds"])
        if not x["ok"]: continue
        try: d=load(x["out"]); faults=base(d)+wish(old,d)
        except Exception as e: faults=[f"does not parse: {e}"]; print(faults); continue
        print(n,len(faults),"faults"); print("\n".join(faults)); print("changed",changed(old,d))
        if best is None or len(faults)<best: best=len(faults); cur=x["text"]
        if not faults: break
if __name__=="__main__":
    run("a",D+"/a/data.json",False)
    run("b",D+"/b/data_v2.json",True)
