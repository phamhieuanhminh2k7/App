"""the block made by Haiku, part by part. Every part function: (input id, store, base rows, model, ...) -> {rows, first, faults, dollars, seconds}"""
import sys; sys.path.insert(0,"research/foundation/growing/place")
from lib import *
from collections import Counter
_rt=rules_text
def rules_text(rules,part=None):
    """with OPT said: also the client's own words, so that a rule written too narrow does not lose his wish"""
    t=_rt(rules,part)
    if OPT["said"]:
        n=list(dict.fromkeys(r["note"] for r in rules if r.get("note")))
        if n: t+="\nHIS OWN WORDS on earlier videos (the wish behind the rules; it holds for every card of the same sort or colour, also for cards he has not seen):\n"+"\n".join("- "+x for x in n)
    return t
OPT={"rules":"own","effort":None,"card_in_moments":True,"habits":True,"looks":False,"said":False,"long":False}                                            # rules: a part reads all rules, or its own; effort of Haiku
_call=role_run.call
def _c(run,role,model,prompt,out,**k): return _call(run,role,model,prompt,out,**{**k,"effort":OPT["effort"] if model=="haiku" else k.get("effort")})
role_run.call=_c
SOFT={"sound-pencil-writing","sound-page-turn","sound-paper-cut","sound-tear-strip","sound-pen-felt","sound-mouse-click","sound-mouse-double-click","sound-typing","sound-camera-click-pocket"}
RED={"cross-red","ring-around","underline-felt","arrow-bent","calendar","thermometer-scale","price-tag-paper","ring-on-footage","clock-face"}|{c for c in CARDS if c.startswith("sign-")}
ONE={"grey-woman-standing","clay-man","clay-woman","clay-man-casual","clay-woman-casual","clay-man-older","sign-person"}
PEOPLE=ONE|{"grey-man-standing","grey-group-of-three","grey-crowd","grey-army-in-rows","clay-group-of-three","clay-crowd","clay-army-in-rows"}
def taste(rows,drift=False):
    """my own code reading of taste.md (nobody but the measuring sees it) -> broken lines"""
    v=[r for r in rows if r["section"]!="transitions"]; b=[]
    if len(rows)>6: b.append("T1")
    if any(r["sentence"]==1 for r in rows): b.append("T2")
    if any(r["card"] in (RED-{c for c in CARDS if c.startswith("sign-")} if drift else RED) or r["card"]=="sign-cross" for r in rows): b.append("T3")
    if any(r["card"] in ONE-({"sign-person"} if drift else set()) for r in rows): b.append("T4")
    if not rows or rows[-1]["card"]!="grey-light-bulb" or not rows[-1]["last_sentence"] or rows[-1]["place"]!="middle": b.append("T5")
    s=[r["sound"] for r in rows if r["sound"]]
    if len(s)>2 or set(s)-SOFT: b.append("T6")
    if any(not r["until_sentence_end"] for r in v): b.append("T7")
    if any(c["from"]-a["to"]<.85 for a,c in zip(v,v[1:])): b.append("T8")
    if any((r["column"]=="left")!=(r["card"] in PEOPLE) or r["column"]=="right" for r in v): b.append("T9")
    if any(r["size"]<.5 for r in v if r["section"]!="signs") or drift and any(not .25<=r["size"]<=.42 for r in v if r["section"]=="signs"): b.append("T10")
    if drift and not any(r["card"]=="number-card" for r in rows): b.append("T11")
    return b
# ---------- the parts
def smart(st,part,i,task,answer,extra=""):
    ex=[]
    for w in st["works"][-3:]: ex.append((f"SCRIPT\n{script(w['id'])}\nAPPROVED\n"+"\n".join(PART_LINE[part](r) for r in w["rows"])))
    ex="\n\n".join(f"EARLIER VIDEO {n+1}, approved by the client\n{x}" for n,x in enumerate(ex))
    return f"""{JOB}

YOUR PART OF THE JOB: {task}

{rules_text(st['rules'],None if OPT['rules']=='all' else part)}
{'(Only what concerns your part is yours to keep; the other parts are done by others.)' if OPT['rules']=='all' and st['rules'] else ''}
{chr(10).join('- '+h['rule'] for h in habits(st,part) if h['rule'])}

{extra}

{ex}

THE NEW SCRIPT (sentence, its seconds, every word with its number)
{script(i)}

{answer}"""
J=lambda **k: json.dumps(k,ensure_ascii=False)
PART_LINE={"moments":lambda r:J(moment=r["moment"],word=r["word"],sentence=r["sentence"],**({"what_stood_there":ALL[r["card"]]["what"]} if OPT["card_in_moments"] else {})),
 "choosing":lambda r:J(moment=r["moment"],word=r["word"],sentence=r["sentence"],card=r["card"],sound=r["sound"]),
 "timing":lambda r:J(moment=r["moment"],word=r["word"],card=r["card"],from_word=r["from_word"],to_word=r["to_word"]),
 "placing":lambda r:J(moment=r["moment"],word=r["word"],card=r["card"],place=r["place"],size=r["size"])}
def shortest(W):
    """the lower quarter of the approved standing times (of things that did not have their whole sentence)"""
    L=[r["to"]-r["from"] for w in W for r in w["rows"] if r["section"]!="transitions" and r["from"]>sent_of(w["id"])[1][r["sentence"]-1][0]["from"]]; return sorted(L)[len(L)//4] if L else 1.5
def habits(st,part=None):
    """what is the same in ALL approved works (two at least), counted by code, no note needed -> [{part, rule, check}]"""
    W=st["works"]; out=[]
    if len(W)<2 or not OPT["habits"]: return []
    n=len(W); R=[w["rows"] for w in W]; vis=[[r for r in x if r["section"]!="transitions"] for x in R]; allr=[r for x in vis for r in x]; say=lambda p,s,c=None: out.append({"part":p,"rule":f"In all {n} approved videos {s}","check":c})
    lo,hi=min(map(len,R)),max(map(len,R)); say("moments",f"there were {lo}"+(f" to {hi}" if hi>lo else "")+" things.",{"count":"rows","op":"max","value":hi+1}); out.append({"part":"moments","rule":"","check":{"count":"rows","op":"min","value":max(1,lo-1)}})
    if not any(r["sentence"]==1 for x in R for r in x): say("moments","the first sentence stayed bare.",{"field":"sentence","op":"min","value":2})
    if all(x and x[-1]["last_sentence"] for x in R):
        say("moments","one thing stood in the LAST sentence.",{"count":"rows","op":"min","value":1,"where":{"last_sentence":True}})
        c={x[-1]["card"] for x in R}
        if len(c)==1: say("choosing",f"the thing of the last sentence was {[*c][0]}.",{"last":"card","op":"equals","value":[*c][0]})
    if all(len({r["sentence"] for r in x})==len(x) for x in R): say("moments","no sentence had two things.")
    if all(r["until_sentence_end"] for r in allr): say("timing","every thing stayed until its sentence was over (to_word = the last word of its sentence).",{"field":"until_sentence_end","op":"equals","value":True})
    d=[r["moment"]-r["from_word"] for r in allr]; say("timing",f"a thing appeared {min(d)} to {max(d)} words before the word it is for, most often {Counter(d).most_common(1)[0][0]}.")
    g=[b["from"]-a["to"] for x in vis for a,b in zip(x,x[1:])]
    if g and min(g)>0: say("timing",f"the picture was empty for {min(g):.1f} s or more between two things.",{"gap":["from","to"],"op":"min","value":round(max(0,min(min(g),1.5)-.3),1)})
    if OPT["long"]:
        q=shortest(W); say("timing",f"things stood about {q:.1f} s or longer, or for its whole sentence; when its word is late in the sentence it appears earlier in that sentence.")
        if all(r["from"]>=sent_of(w["id"])[1][r["sentence"]-1][0]["from"] for w in W[1:] for r in w["rows"]): say("timing","a thing never appeared before its own sentence began.")
    s=[sum(bool(r["sound"]) for r in x) for x in R]; u=sorted({r["sound"] for x in R for r in x if r["sound"]}); say("choosing",f"there were {min(s)}"+(f" to {max(s)}" if max(s)>min(s) else "")+" sounds"+(f", only: {', '.join(u)}." if u else "."),{"count":"filled:sound","op":"max","value":max(s)})
    z=sorted(r["size"] for r in allr); say("placing",f"things were {z[0]} to {z[-1]} of the width.",{"field":"size","op":"min","value":round(z[0]-.05,2),"where":{"section":sorted({r["section"] for r in allr})}})
    for c in dict.fromkeys(r["card"] for r in allr):
        q=[r for r in allr if r["card"]==c]; p={r["place"] for r in q}
        if len(p)==1 and len(q)>1: say("placing",f"{c} stood at {[*p][0]}, size {sorted(r['size'] for r in q)[len(q)//2]}.")
    return [h for h in out if part in(None,h["part"])]
def part_checks(st,part): return [r for r in st["rules"]+habits(st) if r.get("check") and r["part"]==part]
def got(a,rows): return {"rows":rows,"first":a["first"],"faults":a["faults"],"dollars":a["dollars"],"seconds":a["seconds"]}
def moments(i,st,model="haiku",role=None):
    n=len(words(i)); m,S=sent_of(i)
    ch=[r for r in st["rules"]+habits(st,"moments") if r.get("check") and (r["check"].get("count")=="rows" or r["check"].get("field")=="sentence" or r["check"].get("last")=="last_sentence") and set(r["check"].get("where") or {})<={"sentence","last_sentence"}]
    def ck(v):
        if not isinstance(v,list) or not all(isinstance(x,int) and 0<=x<n for x in v): return [f"must be a list of word numbers 0 to {n-1}"]
        rows=[{"id":LET[k%26],"card":"?","moment":x,"sentence":m[x],"last_sentence":m[x]==len(S),"section":"objects"} for k,x in enumerate(sorted(v))]
        return [f+f"  (rule: {r['rule']})" for r in ch for f in run_check(r["check"],rows)]
    a=ask_json(RUN,role or "moments",model,smart(st,"moments",i,"say which words of the new script get something on screen (or a change of picture), and which sentences stay bare. Another worker chooses what it is. Choose a word that names something that can be SHOWN with a thing (a person, a crowd, paper, money, time, an idea, a place).",'Answer with only a JSON list of word numbers, for example [12, 40, 97].'),ck)
    v=a["value"] if isinstance(a["value"],list) else []; return {**got(a,None),"moments":sorted({x for x in v if isinstance(x,int) and 0<=x<n})}
def res_find(q,ids,n=6):
    """the lookup in the database by code: words of the question against the card's words (as the app's res_find, much simpler)"""
    stem=lambda t:{re.sub(r"(ing|ed|es|s|ly)$","",x) for x in re.findall(r"[a-z]{3,}",t.lower())}-{"the","and","for","that","with","one","not","are","was","his","her","you","this","from","they"}
    Q=stem(q); sc=[]
    for c in ids:
        k=ALL[c]; s=3*len(Q&stem(c.replace("-"," ")))+2*len(Q&stem(" ".join(k.get("words") or [])))+2*len(Q&stem(k["what"]))+len(Q&stem(k["fits"]))
        if s: sc.append((-s,c))
    return [c for _,c in sorted(sc)[:n]]
def choosing(i,st,moms,model="haiku",way="shelf",form="used",role=None,new_model=None):
    """way: shelf (the block's own, 'none' -> a lookup and a second call), all (every card of the block), db (the whole database), lookup (six found per moment by code)"""
    m,S=sent_of(i); W=words(i); vis=[c for c in CARDS if CARDS[c]["section"]!="sounds"]; snd=[c for c in CARDS if CARDS[c]["section"]=="sounds"]; none=False
    if way=="shelf": extra="THE SHELF: cards this client approved before\n"+shelf_text(st,form); allowed=set(st["shelf"]); none=True
    elif way in("all","both"): extra="ALL CARDS\n"+cards_text(list(CARDS)); allowed=set(CARDS)
    elif way=="db": extra="THE WHOLE DATABASE\n"+cards_text(list(ALL)); allowed=set(CARDS)
    else:
        extra="CARDS FOUND FOR EACH MOMENT\n"; allowed=set(snd)
        for x in moms:
            f=res_find(W[x]["w"]+" "+W[x]["w"]+" "+" ".join(w["w"] for w in S[m[x]-1]),vis); allowed|=set(f); extra+=f"moment {x} \"{W[x]['w']}\":\n"+"\n".join("  "+line(c) for c in f)+"\n"
        extra+="SOUNDS\n"+cards_text(snd,"what")
    if way=="both": extra="THE SHELF: cards this client approved before (take from here first)\n"+shelf_text(st,form)+"\n\n"+extra
    tell='Take a card of the shelf whenever one says the same sort of thing. Only if none on the shelf fits the moment, write "card": "none" and "need": two to four plain words for the thing you would want. ' if none else ""
    task="the moments are fixed; say which CARD stands at each of them and which soft sound, if any (sound cards only in \"sound\"; most moments have none: null)."
    ans="THE MOMENTS\n"+"\n".join(f'{x} "{W[x]["w"]}" in S{m[x]}: "{" ".join(w["w"] for w in S[m[x]-1])}"' for x in moms)+f'\n\n{tell}Answer with only a JSON list, one per moment in this order: [{{"moment": {moms[0] if moms else 0}, "card": "id", "sound": null}}].'
    ch=part_checks(st,"choosing")
    def ck(v):
        if not isinstance(v,list) or len(v)!=len(moms): return [f"must be a list of exactly {len(moms)} answers"]
        f=[]
        for x,r in zip(moms,v):
            if not isinstance(r,dict) or r.get("moment")!=x: f.append(f"the answer for moment {x} is missing or at the wrong place"); continue
            c=r.get("card")
            if c=="none" and none: continue
            if c not in allowed or CARDS[c]["section"]=="sounds": f.append(f"moment {x}: '{c}' is not a card you may lay on the picture")
            if r.get("sound") and (r["sound"] not in CARDS or CARDS[r["sound"]]["section"]!="sounds" or r["sound"] not in allowed): f.append(f"moment {x}: '{r['sound']}' is no sound you were shown")
        if f: return f
        rows=[{"id":LET[k%26],"card":r["card"],"sound":r.get("sound") or None,"section":CARDS[r["card"]]["section"] if r["card"] in CARDS else "?","moment":x,"sentence":m[x],"last_sentence":m[x]==len(S)} for k,(x,r) in enumerate(zip(moms,v))]
        return [z+f"  (rule: {r['rule']})" for r in ch if (set(r["check"])&{"field","count","first","last"}) and not set(FIELDS[2:5]+["until_sentence_end","from","to"])&({r["check"].get("field"),r["check"].get("first"),r["check"].get("last")}|set(r["check"].get("where") or {})) for z in run_check(r["check"],[q for q in rows if q["card"]!="none"])]
    if not moms: return {"cards":[],"first":[],"faults":[],"dollars":0,"seconds":0,"none":0}
    a=ask_json(RUN,role or "choosing "+way,model,smart(st,"choosing",i,task,ans,extra),ck); v=a["value"] if isinstance(a["value"],list) else []
    by={r.get("moment"):r for r in v if isinstance(r,dict)}; out=[]; asked=[]
    for x in moms:
        r=by.get(x) or {}; c=r.get("card"); s=r.get("sound") if r.get("sound") in snd else None
        if c not in vis: asked.append((x,len(out),str(r.get("need") or W[x]["w"]))); c=None
        out.append({"moment":x,"card":c,"sound":s})
    res={"cards":out,"first":a["first"],"faults":a["faults"],"dollars":a["dollars"],"seconds":a["seconds"],"none":len(asked) if none else 0}
    if asked:                                                                  # the lookup when nothing fits
        found={x:list(dict.fromkeys(res_find(need+" "+need+" "+W[x]["w"],vis,8))) or ["grey-light-bulb"] for x,_,need in asked}
        q=f"{JOB}\n\n{rules_text(st['rules'],'choosing')}\n\nNothing on the client's shelf fitted these moments. Choose the best card found for each.\n"+"\n".join(f'\nmoment {x} "{W[x]["w"]}" in: "{" ".join(w["w"] for w in S[m[x]-1])}" (wanted: {need})\n'+"\n".join("  "+line(c)+(" LOOKS: "+ALL[c]["looks"] if OPT["looks"] else "") for c in found[x]) for x,_,need in asked)+'\n\nIf really none fits, write "none": then nothing is shown there. Answer with only a JSON list: [{"moment": 0, "card": "id"}].'
        b=ask_json(RUN,"choosing lookup",new_model or model,q,lambda v:[] if isinstance(v,list) and all(isinstance(r,dict) and r.get("card") in vis+["none"] for r in v) else ["only card ids shown, or none"])
        res["dollars"]+=b["dollars"]; res["seconds"]+=b["seconds"]; g={r.get("moment"):r.get("card") for r in (b["value"] or []) if isinstance(r,dict)}
        for x,n,_ in asked: out[n]["card"]=g.get(x) if g.get(x) in vis else None
        res["looked"]={x:out[n]["card"] for x,n,_ in asked}
    return res
def fill(i,rows,part,ans,keys): 
    by={r.get("moment"):r for r in ans if isinstance(r,dict)}; return [{**r,**{k:by[r["moment"]][k] for k in keys if r["moment"] in by and k in by[r["moment"]]}} for r in rows]
def timing(i,st,base,model="haiku",role=None):
    """base: raw rows with moment, card (and the place, size of somebody)"""
    n=len(words(i)); keys=("from_word","to_word"); ch=part_checks(st,"timing")
    def ck(v):
        if not isinstance(v,list) or len(v)!=len(base): return [f"must be a list of exactly {len(base)} answers"]
        rs=fill(i,[{**r,"from_word":None} for r in base],"timing",v,keys); f=shape(i,rs)
        if f: return f
        rows=finish(i,rs); return [z+f"  (rule: {r['rule']})" for r in ch for z in run_check(r["check"],rows)]+[x for x in clash(rows) if "too short" in x]
    a=ask_json(RUN,role or "timing",model,smart(st,"timing",i,"the things and their moments are fixed; say on which word each APPEARS (from_word, at that word's beginning) and at the end of which word it DISAPPEARS (to_word).","THE THINGS\n"+"\n".join(J(moment=r["moment"],word=words(i)[r["moment"]]["w"],card=r["card"]) for r in base)+'\n\nAnswer with only a JSON list, one per thing in this order: [{"moment": 12, "from_word": 12, "to_word": 18}].'),ck)
    v=a["value"] if isinstance(a["value"],list) else []; return got(a,[r if not shape(i,[r]) else {**r,"from_word":r["moment"],"to_word":r["moment"]} for r in fill(i,[{**r,"from_word":None} for r in base],"timing",v,keys)])
def placing(i,st,base,model="haiku",role=None):
    keys=("place","size"); ch=part_checks(st,"placing")
    def ck(v):
        if not isinstance(v,list) or len(v)!=len(base): return [f"must be a list of exactly {len(base)} answers"]
        rs=fill(i,[{**r,"place":None} for r in base],"placing",v,keys); f=shape(i,rs)
        if f: return f
        rows=finish(i,rs); return [z+f"  (rule: {r['rule']})" for r in ch for z in run_check(r["check"],rows)]+[x for x in clash(rows) if "lie on" in x]
    a=ask_json(RUN,role or "placing",model,smart(st,"placing",i,"the things and their times are fixed; say WHERE each stands and how BIG it is. "+ROWS.split('"place": ')[1].split(', "sound"')[0]+". Transitions: place full, size 1.","THE THINGS\n"+"\n".join(J(moment=r["moment"],word=words(i)[r["moment"]]["w"],card=r["card"]) for r in base)+'\n\nAnswer with only a JSON list, one per thing in this order: [{"moment": 12, "place": "middle", "size": 0.4}].'),ck)
    v=a["value"] if isinstance(a["value"],list) else []; return got(a,[r if not shape(i,[r]) else {**r,"place":"middle","size":.5} for r in fill(i,[{**r,"place":None} for r in base],"placing",v,keys)])
def code_timing(i,st,base):
    """no model: until its sentence is over; it appears one word before its word (the usual), and earlier in the same sentence if it would stand shorter than the shortest approved thing"""
    m,S=sent_of(i); W=words(i); allr=[r for w in st["works"] for r in w["rows"] if r["section"]!="transitions"]; lead=Counter(r["moment"]-r["from_word"] for r in allr if 0<=r["moment"]-r["from_word"]<4).most_common(1); lead=lead[0][0] if lead else 0
    need=shortest(st["works"]) if OPT["long"] else 0; out=[]
    for r in base:
        s=S[m[r["moment"]]-1]; a,b=max(s[0]["i"],r["moment"]-lead),s[-1]["i"]
        while a>s[0]["i"] and W[b]["to"]-W[a]["from"]<need: a-=1
        out.append({**r,"from_word":a,"to_word":b})
    return {"rows":out,"first":[],"faults":[],"dollars":0,"seconds":0}
def code_placing(i,st,base):
    """no model: the card's own usual place and size; a card never used takes the most usual of its section, else of all"""
    U=st["shelf"]; vis=[r for w in st["works"] for r in w["rows"] if r["section"]!="transitions"]
    def usual(c):
        L=[r for _,r in U.get(c,[])] or [r for r in vis if r["section"]==CARDS[c]["section"]] or vis
        return (Counter(r["place"] for r in L).most_common(1)[0][0],sorted(r["size"] for r in L)[len(L)//2]) if L else ("middle",.5)
    return {"rows":[{**r,"place":usual(r["card"])[0],"size":usual(r["card"])[1]} if CARDS[r["card"]]["section"]!="transitions" else {**r,"place":"full","size":1} for r in base],"first":[],"faults":[],"dollars":0,"seconds":0}
def whole(i,st,way="shelf",tp="haiku",form="used"):
    """the whole cheap way. tp: who does timing and placing (haiku | code)"""
    d=s=0; first=[]; a=moments(i,st); d+=a["dollars"]; s+=a["seconds"]; first+=a["first"]
    b=choosing(i,st,a["moments"],way=way,form=form); d+=b["dollars"]; s+=b["seconds"]; first+=b["first"]
    base=[{**r,"from_word":r["moment"],"to_word":r["moment"],"place":"middle","size":.5} for r in b["cards"] if r["card"]]; shelf=set(st["shelf"]); cov=sum(r["card"] in shelf for r in base)/max(1,len(base))
    if tp=="code": rows=code_placing(i,st,code_timing(i,st,base)["rows"])["rows"]
    else:
        t,p=many([lambda:timing(i,st,base),lambda:placing(i,st,base)],2); d+=t["dollars"]+p["dollars"]; s+=max(t["seconds"],p["seconds"]); first+=t["first"]+p["first"]
        rows=[{**x,"place":y["place"],"size":y["size"]} for x,y in zip(t["rows"],p["rows"])]
    ruled=st["rules"]+[h for h in habits(st) if h["check"]]; f=faults(i,rows,ruled); before=f
    if f:                                                                      # one repair of the whole list, the faults named by code
        q=f"{JOB}\n\n{ROWS}\n\n{rules_text(st['rules'])}\n\nTHE SCRIPT\n{script(i)}\n\nTHE ROWS\n"+"\n".join(r["id"]+" "+row_line(r) for r in finish(i,rows))+"\n\nCODE FOUND THESE FAULTS\n- "+"\n- ".join(f[:15])+"\n\nRepair only these faults: move a time, change a place or a size, or take a row away; leave everything else as it is. Never add a card that is not in the rows"+(" except these: "+", ".join(c for c in st["shelf"]) if st["shelf"] else "")+". Answer with only the whole JSON list of rows."
        c=ask_json(RUN,"mend whole","haiku",q,lambda v:faults(i,v,ruled)); d+=c["dollars"]; s+=c["seconds"]
        if c["value"] is not None and not shape(i,c["value"]) and len(c["faults"])<=len(f): rows,f=c["value"],c["faults"]
    return {"rows":finish(i,rows),"first":first+before,"faults":f,"dollars":d,"seconds":s,"coverage":round(cov,2),"none":b.get("none",0),"looked":b.get("looked")}
# ---------- comparing with the approved rows
def pairs(a,b):
    out=[]; used=set()
    for r in a:
        c=[(abs(r["moment"]-q["moment"]),k) for k,q in enumerate(b) if k not in used and q["sentence"]==r["sentence"]]
        if c: k=min(c)[1]; used.add(k); out.append((r,b[k]))
    return out
same_time=lambda r,q:(abs(r["from"]-q["from"])<=.5)and(abs(r["to"]-q["to"])<=.5)
same_place=lambda r,q:r["place"]==q["place"] and abs(r["size"]-q["size"])<=.12
def agree(part,rows,ok):
    if not rows or not ok: return 0.0
    P=pairs(rows,ok)
    if part=="moments": return round(2*len(P)/(len(rows)+len(ok)),3)
    if part=="whole": return round(2*sum(.5+.3*(r["card"]==q["card"])+.1*same_time(r,q)+.1*same_place(r,q) for r,q in P)/(len(rows)+len(ok)),3)
    f={"choosing":lambda r,q:r["card"]==q["card"],"timing":same_time,"placing":same_place}[part]; return round(sum(f(r,q) for r,q in P)/len(ok),3)
