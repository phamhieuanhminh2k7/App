import json, re
from job import *
def parse(text):
    t=text[text.find("{"):text.rfind("}")+1]
    return json.loads(t)
def num(v): return isinstance(v,(int,float)) and not isinstance(v,bool)
def extent(sh):
    k=sh[0]
    if k=="rect": x,y,w,h=sh[3:7]; return [(x,y),(x+w,y+h)]
    if k=="circle": x,y,r=sh[3:6]; return [(x-r,y-r),(x+r,y+r)]
    if k=="poly": return [tuple(p) for p in sh[3]]
    if k=="line": x1,y1,x2,y2,t=sh[3:8]; return [(x1,y1),(x2,y2)]
    raise ValueError(k)
def check_drawings(d,f):
    for k,(w,h,parts) in KINDS.items():
        o="drawing"
        sh=d.get(k)
        if not isinstance(sh,list) or not sh: f.append((o,f"drawing '{k}' is missing")); continue
        if not 3<=len(sh)<=14: f.append((o,f"drawing '{k}' has {len(sh)} shapes, needs 3 to 14"))
        pts=[];have=set()
        for s in sh:
            try:
                p=extent(s); assert all(num(a) and num(b) for a,b in p); pts+=p; have.add(s[1])
                if s[2] not in COLOURS: f.append((o,f"drawing '{k}': colour '{s[2]}' is not allowed"))
            except Exception: f.append((o,f"drawing '{k}': bad shape {json.dumps(s)[:60]}"))
        if pts:
            xs=[p[0] for p in pts];ys=[p[1] for p in pts]
            if min(xs)<-w/2-2 or max(xs)>w/2+2 or min(ys)<-h-2 or max(ys)>2: f.append((o,f"drawing '{k}' leaves its box (x {-w//2}..{w//2}, y {-h}..0): got x {min(xs)}..{max(xs)}, y {min(ys)}..{max(ys)}"))
            if max(xs)-min(xs)<.8*w or max(ys)-min(ys)<.8*h: f.append((o,f"drawing '{k}' is too small: fills {max(xs)-min(xs)}x{max(ys)-min(ys)} of {w}x{h}, needs 80%"))
        for p in parts:
            if p not in have: f.append((o,f"drawing '{k}' has no part named '{p}'"))
def inline(r,i,tol=.01): a,b,_=LINES[i-1]; return r["start"]>=a-tol and r["end"]<=b+tol
def startsin(r,i): a,b,_=LINES[i-1]; return a-.01<=r["start"]<=b
def simulate(rows,f):
    """-> state function"""
    by={n:sorted([r for r in rows if r["who"]==n],key=lambda r:r["start"]) for n in THINGS}
    def state(n,t):
        k,x,lv=THINGS[n];walking=False;fallen=False;off=None
        for r in by[n]:
            if r["start"]>t: break
            if r["do"] in("walk","fall"):
                p=1 if t>=r["end"] else (t-r["start"])/(r["end"]-r["start"])
                nx=x+(r["x"]-x)*p
                if r["do"]=="fall": fallen=p>=1; walking=p<1   # in the air is not standing
                elif p<1: walking=True
                x=nx; lv="ground"
        return x,lv,walking,fallen
    lowers=[r for r in by["bridge"] if r["do"]=="lower"]
    down_at=min([r["end"] for r in lowers],default=999)
    def gate(t):
        st="closed";opn=False;broken=False
        for r in by["gate"]:
            if r["do"]=="open" and r["start"]<=t: opn=True
            if r["do"]=="close" and r["end"]<=t: opn=False
            if r["do"]=="break" and r["start"]<=t: broken=True
        return opn or broken
    return by,state,down_at,gate
def check(text):
    f=[]
    try: d=parse(text); assert isinstance(d,dict)
    except Exception as e: return [("form",f"the answer is not one JSON object ({str(e)[:80]})")]
    check_drawings(d.get("drawings") or {},f)
    rows=[]
    for r in d.get("actions") or []:
        s=json.dumps(r)
        try:
            n,v=r["who"],r["do"]; assert n in THINGS and v in VERBS
            assert num(r["start"]) and num(r["end"]) and 0<=r["start"]<r["end"]<=60
        except Exception: f.append(("action",f"bad row {s[:90]} (unknown who or verb, or times)")); continue
        k=THINGS[n][0]
        if VERBS[v] is not None and k not in VERBS[v]: f.append(("action",f"'{n}' cannot '{v}': {s}")); continue
        if v in("walk","fall"):
            if n in BUILDINGS: f.append(("action",f"'{n}' is a building and cannot {v}")); continue
            if not num(r.get("x")): f.append(("action",f"{v} row without x: {s}")); continue
        rows.append(r)
    by,state,down_at,gate_open=simulate(rows,f)
    for n,rs in by.items():
        for a,b in zip(rs,rs[1:]):
            if b["start"]<a["end"]-.01: f.append(("action",f"'{n}' does two rows at once: {a['do']} {a['start']}-{a['end']} and {b['do']} {b['start']}-{b['end']}"))
        x=THINGS[n][1]
        for r in rs:
            if r["do"]=="walk":
                v=abs(r["x"]-x)/(r["end"]-r["start"]); lim={"horse":900,"ladder":900}.get(n,500)
                if v>lim+1: f.append(("action",f"'{n}' walks {v:.0f} units a second at {r['start']} (at most {lim})"))
            if r["do"] in("walk","fall"): x=r["x"]
        for i,r in enumerate(rs):
            if r["do"]=="fall" and rs[i+1:]: f.append(("action",f"'{n}' acts after falling at {r['start']}"))
            if r["do"]=="break" and rs[i+1:]: f.append(("action",f"gate has rows after it breaks at {r['start']}"))
    seen=set();prev={}
    for i in range(0,601):
        t=i/10;standing=[]
        for n,(k,_,_l) in THINGS.items():
            if n in BUILDINGS: continue
            x,lv,walking,fallen=state(n,t); w=KINDS[k][1] if fallen else KINDS[k][0]
            if lv=="ground":
                if x+w/2>400 and x-w/2<700 and t<down_at-.001 and ("moat",n) not in seen:
                    seen.add(("moat",n)); f.append(("action",f"at {t} s '{n}' (x {x:.0f}) is over the moat while the bridge is not fully down"))
                if not walking and x+w/2>-350: standing.append((n,x-w/2,x+w/2))
            if n in prev and (prev[n]-1680)*(x-1680)<0 and not gate_open(t) and ("gate",n) not in seen:
                seen.add(("gate",n)); f.append(("action",f"at {t} s '{n}' goes through the gate while it is shut"))
            prev[n]=x
        for a in range(len(standing)):
            for b in range(a+1,len(standing)):
                p,q=standing[a],standing[b]
                if p[1]<q[2]-1 and q[1]<p[2]-1 and (p[0],q[0]) not in seen:
                    seen.add((p[0],q[0])); f.append(("action",f"at {t} s '{p[0]}' and '{q[0]}' stand on top of each other ({p[1]:.0f}..{p[2]:.0f} and {q[1]:.0f}..{q[2]:.0f})"))
    def find(n,v,i,full=True): return [r for r in by[n] if r["do"]==v and (inline(r,i) if full else startsin(r,i))]
    def need(ok,i,msg):
        if not ok: f.append(("action",f"line {i} ({LINES[i-1][0]}-{LINES[i-1][1]}): {msg}"))
    A=[f"attacker{i}" for i in range(1,5)]
    for n in A+["ram"]: need(any(-300<=r["x"]<=360 for r in find(n,"walk",1)),1,f"{n} must walk in and stop with x from -300 to 360")
    for n in ["archer1","archer2","archer3"]: need(find(n,"aim",2),2,f"{n} must aim")
    for r in by["bridge"]:
        if r["do"]=="lower" and r["start"]<18.5: f.append(("action","the bridge lowers before line 5"))
    shots=[r for n in ["archer1","archer2","archer3"] for r in find(n,"shoot",3)]
    need(shots,3,"an archer must shoot")
    fell=[(n,r) for n in A for r in find(n,"fall",3) if -300<=r["x"]<=360]
    need(len(fell)==1 and (not shots or fell[0][1]["start"]>=min(s["start"] for s in shots)),3,"exactly one attacker must fall (x -300 to 360), after a shot")
    fallen=[n for n,r in fell]
    need(find("gate","open",5),5,"the gate must open")
    need(find("bridge","lower",5),5,"the bridge must lower")
    hw=[r for r in by["horse"] if r["do"]=="walk" and startsin(r,5) and r["end"]<=26.51 and r["x"]<2050]
    need(hw,5,"the horse must start walking out to the left (ending by 26.5)")
    need(state("horse",26.5)[0]<=-900,6,f"the horse must be at x -900 or less at 26.5 (it is at {state('horse',26.5)[0]:.0f})")
    cl=find("gate","close",6); need(cl and state("horse",cl[0]["start"])[0]<1680,6,"the gate must close, after the horse has passed it")
    living=[n for n in A if n not in fallen][:3]
    for n in living: need(any(735<=r["x"]<=1270 for r in find(n,"walk",7)),7,f"{n} must walk over the bridge to x 735..1270")
    need(any(1440<=r["x"]<=1500 for r in find("ram","walk",7)),7,"the ram must walk to x 1440..1500")
    for r in by["ram"]:
        if r["do"]=="hit":
            x,_,w,_=state("ram",r["start"])
            if not 1440<=x<=1500 or w: f.append(("action",f"the ram hits at {r['start']} while not standing at x 1440..1500"))
    for i,v in ((8,"crack"),(11,"break")):
        h=find("ram","hit",i); g=find("gate",v,i)
        need(h,i,"the ram must hit"); need(g and (not h or g[0]["start"]>=h[0]["start"]),i,f"the gate must {v}, after the hit starts")
    lw=[r for r in find("ladder","walk",9) if 930<=r["x"]<=1000]; need(lw,9,"the ladder must walk to x 930..1000")
    rs=find("ladder","raise",9); need(rs and (not lw or rs[0]["start"]>=lw[0]["end"]-.01),9,"the ladder must be raised after it arrives")
    need(any(735<=r["x"]<=1270 for r in find("archer1","fall",10)),10,"archer1 must fall to x 735..1270")
    need(any(735<=r["x"]<=1270 for r in find("king","walk",12)),12,"the king must walk out to x 735..1270")
    # show
    show={}
    for s in d.get("show") or []:
        if isinstance(s,dict) and isinstance(s.get("show"),list): show[s.get("line")]=s["show"]
    req={1:A+["ram"],2:["bridge","archer1","archer2","archer3"],3:fallen,4:fallen,5:["gate","bridge","horse"],6:["horse","gate"],7:living+["ram","bridge"],
         8:["ram","gate"],9:["ladder","tower_left"],10:["archer1","tower_left"],11:["ram","gate"],12:["king","gate"],13:["gate"]}
    for i in range(1,14):
        ids=show.get(i)
        if not ids: f.append(("show",f"line {i}: no show row")); continue
        for n in ids:
            if n not in THINGS: f.append(("show",f"line {i}: unknown thing '{n}'"))
        for n in req[i]:
            if n not in ids: f.append(("show",f"line {i}: show must hold '{n}'"))
        if i==3 and not {"archer1","archer2","archer3"}&set(ids): f.append(("show","line 3: show must hold a shooting archer"))
        a,b,_=LINES[i-1]; m=(a+b)/2; lo=[];hi=[]
        for n in ids:
            if n in THINGS:
                k=THINGS[n][0];x,_,_,fl=state(n,m);w=KINDS[k][1] if fl else KINDS[k][0];lo.append(x-w/2);hi.append(x+w/2)
        if lo and max(hi)-min(lo)>2200: f.append(("show",f"line {i}: the shown things span {max(hi)-min(lo):.0f} units (at most 2200)"))
    return f
