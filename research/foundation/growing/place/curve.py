import sys; sys.path.insert(0,"research/foundation/growing/place")
from cheap import *
TASTE=read(H+"taste.md"); G=threading.Lock()
def held(k): return [str(k+1),str(k+2),"10"] if k<8 else ["9","10"]
def runs(k,n=4): return [(h,r) for h in held(k) for r in range(n if k<8 else n*3//2)]
def put(path,d):
    with G:
        with open(H+path,"a",encoding="utf-8",newline="\n") as h: h.write(json.dumps(d,ensure_ascii=False)+"\n")
def work(n): return load(H+f"works/{n}.json")
def broken(st,rows): return sum(len(run_check(r["check"],rows)) for r in st["rules"] if r.get("check"))
def jp(i,rows,ok,name,t=TASTE):
    a=picture(i,rows,H+f"pictures/{name}.png"); v=judge_pair(RUN,"judge pair",a,picture(i,ok),script_brief(i),t); return {k:v.get(k) for k in("verdict","approve","other_approve","broken","other_broken","why")}
def emit(k,h,run,who,part,rows,st,a,judged,more,ok,t=TASTE,name=None,path="curve.jsonl",drift=False):
    sh=set(st["shelf"]); o={"k":k,"held":h,"run":run,"who":who,"part":part,"agree":agree(part,rows,ok),"rules_broken":broken(st,rows),"valid_first":not a["first"],"left":len(a.get("faults") or []),
       "coverage":round(sum(r["card"] in sh for r in rows)/max(1,len(rows)),2),"taste_broken":taste(rows,drift),"verdict":None,"approve":None,"broken":[],"dollars":round(a["dollars"],5),"seconds":round(a["seconds"],1),**more}
    if judged: o.update(jp(h,rows,ok,name or f"k{k} {part} {who} {h} {run}",t))
    o["rows"]=[{x:r[x] for x in KEYS} for r in rows]; put(path,o); return o
def choose_job(k,h,run,way,form,model="haiku"):
    st=store(k); ok=work(h)["rows"]; sh=set(st["shelf"]); moms=[r["moment"] for r in ok]
    if len(set(moms))<len(moms): moms=sorted(set(moms))
    a=choosing(h,st,moms,model,way,form,role=f"choose alone {way} {form} {model}"); by={r["moment"]:r for r in a["cards"]}; right=known=newt=newr=snd=0; looked={int(x) for x in (a.get("looked") or {})}
    for r in ok:
        g=by[r["moment"]]; right+=g["card"]==r["card"]; snd+=(g["sound"] or None)==r["sound"]
        if r["card"] in sh: known+=1
        else: newt+=1; newr+=r["moment"] in looked
    rows=finish(h,[{**{x:r[x] for x in KEYS},"card":by[r["moment"]]["card"],"sound":by[r["moment"]]["sound"]} for r in ok if by[r["moment"]]["card"]])
    more={"way":way,"form":form,"known":known,"new":newt,"new_seen":newr,"none_said":len(looked),"right_known":sum(by[r["moment"]]["card"]==r["card"] for r in ok if r["card"] in sh),"right_new":sum(by[r["moment"]]["card"]==r["card"] for r in ok if r["card"] not in sh),"sound_same":round(snd/len(ok),2)}
    return rows,a,more,st,ok
def job_choose(k,h,run,way,form,model,judged):
    def f():
        rows,a,more,st,ok=choose_job(k,h,run,way,form,model); emit(k,h,run,model,"choosing",rows,st,a,judged,more,ok,name=f"k{k} choosing {model} {way} {h} {run}",path="choose.jsonl")
    return f
def job_part(k,h,run,part,who,judged,tag=""):
    def f():
        st=store(k); ok=work(h)["rows"]; base=raw(ok); model=who if who!="code" else None
        if part=="moments":
            a=moments(h,st,model,role=f"moments alone {who}"); m,_=sent_of(h); rows=[{**r,"moment":x,"sentence":m[x]} for x,r in zip(a["moments"],[ok[0]]*99)]; P=2*len(pairs(rows,ok))/max(1,len(rows)+len(ok))
            put("curve.jsonl",{"k":k,"held":h,"run":run,"who":who,"part":part,"agree":round(P,3),"rules_broken":len(a["faults"]),"valid_first":not a["first"],"left":len(a["faults"]),"coverage":None,"taste_broken":[t for t,b in(("T1",len(rows)>6),("T2",any(m[x]==1 for x in a["moments"])),("T5",not any(m[x]==len(sent_of(h)[1]) for x in a["moments"]))) if b],"verdict":None,"approve":None,"broken":[],"dollars":a["dollars"],"seconds":a["seconds"],"n":len(rows),"n_ok":len(ok),"moments":a["moments"]}); return
        fn={"timing":code_timing if who=="code" else lambda i,s,b:timing(i,s,b,model,f"timing alone {who}"),"placing":code_placing if who=="code" else lambda i,s,b:placing(i,s,b,model,f"placing alone {who}")}[part]
        a=fn(h,st,base); emit(k,h,run,who,part,finish(h,a["rows"]),st,a,judged,{"tag":tag} if tag else {},ok,name=f"k{k} {part} {who} {tag} {h} {run}")
    return f
def job_whole(k,h,run,who,judged=True,way="shelf",tp="haiku",form="used",tag=""):
    def f():
        st=store(k); ok=work(h)["rows"]
        if who=="sonnet":
            import works; HB=[q for q in habits(st) if q["check"]]; st={**st,"rules":st["rules"]+[q for q in habits(st) if q["rule"]]} if tag else st
            a=ask_json(RUN,"whole sonnet","sonnet",works.sonnet_prompt(h,st),lambda v:faults(h,v,st["rules"]+(HB if tag else []))); rows=finish(h,[x for x in a["value"] or [] if not shape(h,[x])]); more={"tag":tag}
        else: a=whole(h,st,way,tp,form); rows=a["rows"]; more={"way":way,"tp":tp,"form":form,"tag":tag,"none":a["none"],"looked":a["looked"]}
        name=f"k{k} whole {who} {way} {tp} {tag} {h} {run}"; emit(k,h,run,who,"whole",rows,st,a,judged,more,ok,name=name)
    return f
