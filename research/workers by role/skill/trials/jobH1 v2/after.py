# (b) the look's changes, then the user's change for (a) and (b).  python after.py look|fix a|fix b   (from the app's folder)
import sys, json, time, math, copy
H="research/workers by role/skill/trials/jobH1 v2"
exec(open(H+"/run.py",encoding="utf-8").read().split('if __name__')[0])

LOOK_RULES="""NEW RULES (they win over older ones):
- two more places: dog3 200 1210, dog2 370 1220. The dog comes in with the old man (to dog3 as he goes to spot3) and follows him: until second 36.5, whenever the old man is on screen the dog is within 350 px of him. In line 7 the dog ends at dog_spot (it may follow him there).
- every walk of the apprentice lasts at least 2 s; the walk back to oven_front starts at 50.5 or later.
- the bike carries a rider: its look has a round head (circle with centre y below -85, i.e. y < -85, radius 8 to 30), a body and legs."""
def add_look_checks():
    job.PLACES["dog3"]=(200,1210); job.PLACES["dog2"]=(370,1220)
    base=job.check_all
    def checks(data):
        F=base(data); W=walk_rows(data)
        for k in range(365):
            t=k/10; a,b=pos(W,"oldman",t),pos(W,"dog",t)
            if on_screen(a) and math.dist(a,b)>350: F.append(("action","dog",f"the dog is not with the old man at second {t}")); break
        for r in W["apprentice"]:
            if r["t1"]-r["t0"]<2-1e-6: F.append(("action","apprentice",f"apprentice walk {r['t0']}-{r['t1']} shorter than 2 s"))
            if r["to"]=="oven_front" and r["t0"]<50.5: F.append(("action","apprentice",f"the walk back starts {r['t0']}, before 50.5"))
        bike=(data.get("look") or {}).get("bike") or []
        if not any(s[0]=="circle" and s[2]<-85 and 8<=s[3]<=30 for s in bike): F.append(("look","bike","bike has no rider: no head"))
        return F
    return checks

def attempt(order,old,wish,checks,d,tag,rounds=2):
    log=[]; best=None; cur=old; F=None
    prompt=order+"\n\nYOUR FILE FROM BEFORE\n"+json.dumps(old,separators=(",",":"))+"\n\n"+wish+"\nChange only what these need, keep every rule, answer with the whole JSON file."
    for k in range(rounds):
        r=call(role=f"{tag}{k}",model="haiku",prompt=prompt,run=d,out=f"{d}/{tag}{k}.txt")
        try: data=parse(r["text"]); F=checks(data)
        except Exception as e: data=None; F=[("action","file",f"not readable JSON {str(e)[:60]}")]
        log.append(dict(dollars=r["dollars"],seconds=r["seconds"],faults=len(F)))
        print(tag,k,"faults",len(F),r["dollars"],r["seconds"]); print(lines(F))
        if data is not None and (best is None or len(F)<best[0]): best=(len(F),data,[x[2] for x in F])
        if not F: break
        prompt=order+"\n\nYOUR FILE FROM BEFORE\n"+r["text"]+"\n\n"+wish+"\nCHECKS FOUND THESE FAULTS\n"+lines(F)+"\nChange only what these need, keep every rule, answer with the whole JSON file."
    save(f"{d}/{tag}_log.json",log)
    if best: save(f"{d}/{tag}_best.json",best[1]); save(f"{d}/{tag}_faults.txt","\n".join(best[2]))
    return best

def changed(a,b):
    out={k:len([1 for x in b.get(k,[]) if x not in a.get(k,[])]) for k in ("walks","sales","camera")}
    out["looks"]=[i for i in b.get("look",{}) if a["look"].get(i)!=b["look"][i]]
    return out

if sys.argv[1]=="look":
    d=H+"/b_look"; checks=add_look_checks(); old=load(H+"/a_haiku/best.json")
    print("old file against the new checks:",len(checks(old))); print(lines(checks(old)))
    changes=json.loads(open(d+"/look.txt",encoding="utf-8").read())
    order=whole_order()+"\n\n"+LOOK_RULES
    best=attempt(order,old,"A viewer noticed these; make these changes:\n"+"\n".join("- "+c["change"] for c in changes),checks,d,"apply")
    print("kept faults",best[0],changed(old,best[1]))
else:
    which=sys.argv[2]; d=f"{H}/fix_{which}"; os.makedirs(d,exist_ok=True)
    if which=="b": checks0=add_look_checks(); old=load(H+"/b_look/apply_best.json"); extra="\n\n"+LOOK_RULES
    else: checks0=job.check_all; old=load(H+"/a_haiku/best.json"); extra=""
    late_bike(); t0=time.time()
    print("old file against the changed checks:",len(checks0(old))); print(lines(checks0(old)))
    wish="THE USER ASKS A CHANGE: the bike comes later, at second 44 instead of 40. The narrator times and the rules above already say so. Everything that hangs on the bike's coming moves with it."
    best=attempt(whole_order()+extra,old,wish,checks0,d,"fix")
    print("kept faults",best[0],changed(old,best[1]),"wall",time.time()-t0)
