import sys; sys.path.insert(0,"research/foundation/growing/place")
from curve import *
import works
TD=read(H+"taste drift.md"); D=["d1","d2","d3"]
def cheap_run(h,st): return lambda:whole(h,st)
def write(h,run,stage,st,a,ok,extra=None):
    rows=a["rows"]; name=f"drift {stage} {h} {run}"; v=jp(h,rows,ok,name,TD); sh=set(st["shelf"])
    put("drift.jsonl",{"k":8,"held":h,"run":run,"who":a.get("who","haiku"),"part":"whole","stage":stage,"agree":agree("whole",rows,ok),"rules_broken":broken(st,rows),"valid_first":not a["first"],"left":len(a["faults"]),"coverage":round(sum(r["card"] in sh for r in rows)/max(1,len(rows)),2),"none":a.get("none"),"looked":a.get("looked"),
        "taste_broken":taste(rows,True),**v,"dollars":round(a["dollars"],5),"seconds":round(a["seconds"],1),**(extra or {}),"rows":[{x:r[x] for x in KEYS} for r in rows]})
def runs4(h,st): return many([cheap_run(h,st)]*4,4)
old=store(8); before=dict(zip(D,[None]*3))
allr=many([cheap_run(h,old) for h in D for _ in range(4)]); before={h:allr[n*4:n*4+4] for n,h in enumerate(D)}
save(H+"drift before.json",{h:[{k:v for k,v in a.items()} for a in L] for h,L in before.items()})
done=[]
for n,h in enumerate(D):
    st=store(8,done,True); made=before[h] if n==0 else runs4(h,st)
    if n:                                                                     # what the client says at first sight now
        pass
    w=works.make(h,st,h,TD,first=made[0]["rows"],who="haiku, then sonnet on the noted parts"); ok=w["rows"]
    s2=store(8,done+[h],True); print("retired:",s2["gone"],flush=True)
    jobs=[lambda r=r,a=a:write(h,r,"nobody knows (works 1-8)",old,a,ok) for r,a in enumerate(before[h])]
    if n: jobs+=[lambda r=r,a=a:write(h,r,f"after {n} approved drift work{'s' if n>1 else ''}",st,a,ok) for r,a in enumerate(made)]
    many(jobs); done.append(h)
print(spent(RUN))
