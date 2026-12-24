# the runs. python run.py single haiku|sonnet ; python run.py roles  (from this folder)
import sys, os, json, time
HERE="research/workers by role/skill/trials/jobH1 v2"
sys.path.insert(0,"tools"); sys.path.insert(0,HERE)
from role_run import call, call_many
import job
from job import *
sys.stdout.reconfigure(encoding="utf-8")
def save(p,x): open(p,"w",encoding="utf-8").write(x if isinstance(x,str) else json.dumps(x,indent=1))
def load(p): return json.load(open(p,encoding="utf-8"))
def lines(F): return "\n".join("- "+x[2] for x in F)

def single(model):
    d=f"{HERE}/{'a_haiku' if model=='haiku' else 'c_sonnet'}"; os.makedirs(d,exist_ok=True)
    t0=time.time(); log=[]; best=None; order=whole_order(); save(d+"/order.txt",order); prompt=order
    for k in range(2):
        r=call(role=f"whole{k}",model=model,prompt=prompt,run=d,out=f"{d}/try{k}.txt")
        try: data=parse(r["text"]); F=check_all(data)
        except Exception as e: data=None; F=[("action","file",f"the answer is not readable JSON: {str(e)[:80]}")]
        log.append(dict(call=k,ok=r["ok"],dollars=r["dollars"],seconds=r["seconds"],faults=len(F),chars=len(r["text"])))
        save(f"{d}/faults{k}.txt",lines(F)); print(model,k,"faults",len(F),r["dollars"],r["seconds"],len(r["text"])); print(lines(F))
        if data is not None and (best is None or len(F)<best[0]): best=(len(F),data,k)
        if not F: break
        prompt=(order+"\n\nYOUR FILE FROM BEFORE\n"+r["text"]+"\n\nCHECKS FOUND THESE FAULTS\n"+lines(F)+"\nChange only what these need, keep every rule, answer with the whole JSON file.")
    if best: save(d+"/best.json",best[1])
    save(d+"/log.json",dict(tries=log,best_faults=best and best[0],wall=time.time()-t0))

ROLE={
 "people":("You draw the people and the dog. You own only their looks.",lambda: look_rules(PEOPLE_DRAW)+"\nANSWER with only the JSON object."),
 "things":("You draw the oven, the tray, one loaf and the delivery bike. You own only their looks.",lambda: look_rules(THING_DRAW)+"\nANSWER with only the JSON object."),
 "action":("You own who walks where and when, and when each loaf is sold.",lambda: f"THE ORDER: {JOB}\n{narrator()}\n{place_table()}\n\n{action_rules()}\n\nANSWER with only one JSON object: {{\"walks\":[...],\"sales\":[...]}}"),
 "camera":("You own only the camera.",lambda: f"{narrator()}\n{place_table()}\n\n{camera_rules()}\n\nANSWER with only one JSON object: {{\"camera\":[...]}}"),
}
def walk_table(a):
    return "WHO WALKS WHEN (read it, you cannot change it)\n"+"\n".join(f"{r['who']} {r['t0']}-{r['t1']} to {r['to']}" for r in a.get("walks",[]))
def role_prompt(name,parts):
    p=ROLE[name][0]+"\n"+ROLE[name][1]()
    if name=="camera": p+="\n\n"+walk_table(parts.get("action",{}))
    return p
def merge(parts):
    look={}
    for k in ("people","things"): look.update(parts.get(k,{}))
    return dict(look=look,walks=parts.get("action",{}).get("walks",[]),sales=parts.get("action",{}).get("sales",[]),camera=parts.get("camera",{}).get("camera",[]))
def owner(x):
    if x[0]=="look": return "people" if x[1] in PEOPLE_DRAW else "things"
    if x[1]=="dead": return "action"
    return x[0]
def faults(parts):
    # dead time counts camera rows; with no camera file yet it is judged only after wave 2
    return check_all(merge(parts))

def ask(names,parts,d,tag,extra=None):
    jobs=[]
    for n in names:
        p=role_prompt(n,parts)
        if extra and n in extra: p+=extra[n]
        jobs.append(dict(role=f"{n}{tag}",model="haiku",prompt=p,system=SHEET,out=f"{d}/{n}{tag}.txt"))
    res=call_many(jobs,run=d,at_once=6); got={}
    for n,r in zip(names,res):
        try:
            v=parse(r["text"]); got[n]=v if n in("people","things") else v
        except Exception as e: print("unreadable",n,str(e)[:80])
        print(n+tag,r["ok"],r["dollars"],r["seconds"],len(r["text"]))
    return got

def roles():
    d=HERE+"/b_roles"; os.makedirs(d,exist_ok=True); t0=time.time(); parts={}
    for n in ROLE: save(f"{d}/order_{n}.txt",role_prompt(n,{}))
    save(d+"/sheet.txt",SHEET)
    parts.update(ask(["people","things","action"],parts,d,"0"))
    parts.update(ask(["camera"],parts,d,"0"))
    F=faults(parts); best=(len(F),json.loads(json.dumps(parts))); hist=[len(F)]
    print("wave faults",len(F)); print(lines(F)); save(d+"/faults0.txt",lines(F))
    for rnd in (1,2):
        if not F: break
        need={n:[x for x in F if owner(x)==n] for n in ROLE}
        extra={n:("\n\nYOUR FILE FROM BEFORE\n"+json.dumps(parts.get(n,{}))+"\n\nCHECKS FOUND THESE FAULTS\n"+lines(v)+"\nChange only what these need, keep every rule, answer with the whole file.") for n,v in need.items() if v}
        first=[n for n in extra if n!="camera"]   # the owner of a file others read goes first
        if first: parts.update(ask(first,parts,d,str(rnd),extra))
        cam=[x for x in faults(parts) if owner(x)=="camera"]
        if cam:
            ex={"camera":"\n\nYOUR FILE FROM BEFORE\n"+json.dumps(parts.get("camera",{}))+"\n\nCHECKS FOUND THESE FAULTS\n"+lines(cam)+"\nChange only what these need, keep every rule, answer with the whole file."}
            parts.update(ask(["camera"],parts,d,str(rnd),ex))
        F=faults(parts); hist.append(len(F)); print("round",rnd,"faults",len(F)); print(lines(F)); save(f"{d}/faults{rnd}.txt",lines(F))
        if len(F)<best[0]: best=(len(F),json.loads(json.dumps(parts)))
    save(d+"/parts.json",best[1]); save(d+"/best.json",merge(best[1]))
    save(d+"/log.json",dict(hist=hist,best_faults=best[0],wall=time.time()-t0))
    print("best",best[0])

if __name__=="__main__":
    if sys.argv[1]=="single": single(sys.argv[2])
    else: roles()
