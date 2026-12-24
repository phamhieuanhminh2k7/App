"""Job H3: form, checks, code layout (way b), drawer. Same checks for all three ways."""
import json, re, sys, copy, math, os
NAR=[(0,4,"In a small village, Nora writes a letter."),(4,8,"She drops it in the red postbox."),(8.5,12.5,"A dog barks as the van pulls up."),(12.5,17,"The van takes the letter and drives off."),(17,21,"That evening it reaches the sorting hall."),(21,26,"Three belts carry it: left, middle, then right."),(26,30,"On day two, a train takes it across the hills."),(30,34,"The rails end at the edge of the sea."),(34,38.5,"A plane lifts it high over the water."),(38.5,43,"It lands in the city as the sun goes down."),(43,47.5,"On day three, a postman loads it on his bike."),(47.5,51.5,"He rides past tall windows and busy corners."),(51.5,55.5,"At the blue door, Sam takes the letter."),(55.5,60,"He reads it and smiles. The letter is home.")]
ORDER='60 seconds: a letter from a village to a city: writer, postbox, van, sorting hall with 3 belts, train, plane, postman on a bike, reader, a dog. A map strip at the top shows where the letter is; each stage has its label and the day.'
SIZE={ # w range, h range, least shapes
 "writer":((120,220),(240,380),6),"letter":((60,120),(40,90),3),"house":((300,550),(300,500),5),"postbox":((100,180),(180,300),4),"dog":((150,260),(100,200),6),
 "van":((360,520),(220,320),6),"sorting_hall":((1100,1400),(550,800),6),"belt1":((220,320),(80,200),4),"belt2":((220,320),(80,200),4),"belt3":((220,320),(80,200),4),
 "hills":((900,1600),(250,500),3),"train":((600,900),(200,320),8),"sea":((900,1600),(80,200),3),"plane":((450,700),(180,300),5),"sun":((160,300),(160,300),1),
 "postman":((130,220),(240,380),6),"bike":((220,340),(140,240),5),"city":((900,1600),(500,850),14),"door":((160,260),(300,450),4),"reader":((130,220),(240,380),6)}
COL={"red":"#d9362f","dark_red":"#8e1f1b","blue":"#2f6fd0","dark_blue":"#1c3f7a","green":"#3f9b4b","dark_green":"#27632f","yellow":"#f2c230","orange":"#e8812a","brown":"#96623a","dark_brown":"#5c3a22","white":"#ffffff","black":"#1d1d1d","grey":"#9aa0a6","dark_grey":"#555b61","skin":"#f0c29a","pink":"#e98aa8","cream":"#f3e6c4"}
MAIN=[["writer"],["writer","postbox"],["dog","van"],["van"],["sorting_hall"],["belt1","belt2","belt3"],["train"],["train"],["plane"],["plane"],["postman","bike"],["postman","bike"],["reader","door"],["reader"]]
SEEN={5:["van"],7:["hills"],8:["sea"],10:["sun"],12:["city"]}
HOLD=["writer","postbox","postbox","van","sorting_hall",["belt1","belt2","belt3"],"train","train","plane","plane","bike","bike","reader","reader"]
MAP={"writer":"home","postbox":"postbox","van":"van","sorting_hall":"hall","belt3":"hall","train":"train","plane":"plane","bike":"bike","reader":"reader"}
STOPS=["home","postbox","van","hall","train","plane","bike","reader"]
DAY=[1,1,1,1,1,1,2,2,2,2,3,3,3,3]
BG={"house","sorting_hall","hills","sea","city","sun","door"}
ORDERD=["sun","hills","sea","city","house","sorting_hall","door","belt1","belt2","belt3","postbox","writer","dog","reader","train","plane","van","bike","postman"]
VERBS=["write","drop","bark","open","smile","read","none"]

def load(path):
    t=open(path,encoding="utf-8").read(); i=t.find("{")
    if i<0: return None,"no JSON object in the answer"
    try: return json.JSONDecoder().raw_decode(t[i:])[0],""
    except ValueError as e: return None,f"the file does not parse: {e}"

def num(v): return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def sbox(s):
    """bbox of a shape or None if malformed"""
    try:
        k=s[0]
        if s[-1] not in COL: pass
        if k=="rect": _,x,y,w,h,c=s; assert all(map(num,(x,y,w,h))); return (x,y,x+w,y+h)
        if k=="circle": _,x,y,r,c=s; assert all(map(num,(x,y,r))); return (x-r,y-r,x+r,y+r)
        if k=="line":
            _,a,b,c_,d,t,c=s; assert all(map(num,(a,b,c_,d,t))); return (min(a,c_)-t/2,min(b,d)-t/2,max(a,c_)+t/2,max(b,d)+t/2)
        if k=="poly":
            _,p,c=s; assert len(p)>=6 and len(p)%2==0 and all(map(num,p)); return (min(p[::2]),min(p[1::2]),max(p[::2]),max(p[1::2]))
    except Exception: return None
def area(b): return max(0,b[2]-b[0])*max(0,b[3]-b[1])

def check_drawings(things):
    F=[]
    for n,((w0,w1),(h0,h1),least) in SIZE.items():
        d=things.get(n)
        if not isinstance(d,dict) or not isinstance(d.get("shapes"),list) or not num(d.get("w")) or not num(d.get("h")): F.append(f"drawing {n}: missing (needs w, h, shapes)"); continue
        w,h,sh=d["w"],d["h"],d["shapes"]
        if not(w0<=w<=w1): F.append(f"drawing {n}: w is {w}, must be {w0} to {w1}")
        if not(h0<=h<=h1): F.append(f"drawing {n}: h is {h}, must be {h0} to {h1}")
        boxes=[]
        for i,s in enumerate(sh):
            b=sbox(s)
            if b is None: F.append(f"drawing {n} shape {i+1}: not one of the four shape forms"); continue
            if s[-1] not in COL: F.append(f"drawing {n} shape {i+1}: colour '{s[-1]}' is not in the colour list")
            if b[0]<-5 or b[1]<-5 or b[2]>w+5 or b[3]>h+5: F.append(f"drawing {n} shape {i+1}: goes outside its box 0..{w} by 0..{h}")
            if min(b[2]-b[0],b[3]-b[1])<6: F.append(f"drawing {n} shape {i+1}: thinner than 6 units, too small to see")
            boxes.append(b)
        if len(boxes)<least: F.append(f"drawing {n}: {len(boxes)} shapes, needs at least {least}")
        if not boxes: continue
        u=(min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes))
        if u[2]-u[0]<.75*w or u[3]-u[1]<.75*h: F.append(f"drawing {n}: shapes fill only {u[2]-u[0]:.0f} by {u[3]-u[1]:.0f} of its {w} by {h} box; they must span 75% of both")
        if n not in("sea","city","sun") and len(boxes)>1:
            for i,a in enumerate(boxes):
                if not any(j!=i and a[0]<=b[2]+8 and b[0]<=a[2]+8 and a[1]<=b[3]+8 and b[1]<=a[3]+8 for j,b in enumerate(boxes)): F.append(f"drawing {n} shape {i+1}: floats alone; every part must touch another part")
        cols={s[-1] for s in sh if sbox(s)}
        if n!="sun" and len(cols)<2: F.append(f"drawing {n}: one colour only, needs 2 or more")
        for name,ok in(("postbox",{"red","dark_red"}),("door",{"blue","dark_blue"})):
            if n==name:
                big=max((s for s in sh if sbox(s)),key=lambda s:area(sbox(s)))
                if big[-1] not in ok: F.append(f"drawing {n}: its largest shape must be {' or '.join(sorted(ok))}")
    return F

def timeline(W):
    """common form -> per line: start positions, end positions, camera, holders with switch times"""
    pos={n:list(W["start"][n]) for n in W["start"]}; cam=None; hold="writer"; out=[]
    for i,L in enumerate(W["lines"]):
        t0,t1,_=NAR[i]; a=copy.deepcopy(pos)
        for n,p in (L.get("move") or {}).items():
            if n in pos: pos[n]=list(p)
        movers={n for n in pos if pos[n]!=a[n]}
        h=L.get("holder"); hs=h if isinstance(h,list) else [h]
        c=L["camera"]; prev=cam or c; cam=c
        if len(hs)>1: sw=[(t0+(t1-t0)*k/len(hs),x) for k,x in enumerate(hs)]
        elif hs[0]==hold: sw=[(t0,hs[0])]
        else: sw=[(t0+(t1-t0)*(.96 if hold in movers else .25),hs[0])]
        out.append(dict(t0=t0,t1=t1,a=a,b=copy.deepcopy(pos),movers=movers,prev=prev,cam=c,before=hold,sw=sw,do=L.get("do") or {},day=L.get("day"),label=L.get("label"),map=L.get("map")))
        hold=hs[-1]
    return out
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def at(e,t):
    f=(t-e["t0"])/(e["t1"]-e["t0"]); k=ease((f-.35)/.6); m=ease(f/.3)
    p={n:[e["a"][n][0]+(e["b"][n][0]-e["a"][n][0])*k,e["a"][n][1]+(e["b"][n][1]-e["a"][n][1])*k] for n in e["a"]}
    c=[e["prev"][j]+(e["cam"][j]-e["prev"][j])*m for j in range(3)]
    h=e["before"]
    for ts,x in e["sw"]:
        if t>=ts: h=x
    return p,c,h
def box(things,n,p): w,h=things[n]["w"],things[n]["h"]; return (p[n][0]-w/2,p[n][1]-h,p[n][0]+w/2,p[n][1])
def view(c): cx,cy,w=c; return (cx-w/2,cy-w*.625,cx+w/2,cy+w*.625)
def gap(a,b): return math.hypot(max(0,a[0]-b[2],b[0]-a[2]),max(0,a[1]-b[3],b[1]-a[3]))

def check_world(W):
    F=[]
    if not isinstance(W,dict): return ["the file is not a JSON object"]
    T=W.get("things") if isinstance(W.get("things"),dict) else {}
    F+=check_drawings(T)
    if any(n not in T or not isinstance(T[n],dict) or not num(T[n].get("w")) or not num(T[n].get("h")) for n in SIZE): return F+["the rest could not be checked: drawings missing"]
    S=W.get("start") or {}; L=W.get("lines") or []
    for n in ORDERD:
        p=S.get(n)
        if not(isinstance(p,list) and len(p)==2 and all(map(num,p))): F.append(f"start {n}: missing position [x,y]")
    if len(L)!=14: F.append(f"lines: {len(L)} entries, must be exactly 14")
    if len(F) and (len(L)!=14 or any(x.startswith("start ") for x in F)): return F+["the rest could not be checked"]
    for i,l in enumerate(L):
        c=l.get("camera")
        if not(isinstance(c,list) and len(c)==3 and all(map(num,c)) and 500<=c[2]<=3000): F.append(f"line {i+1}: camera must be [centre x, centre y, width 500 to 3000]"); return F+["the rest could not be checked"]
        for n,p in (l.get("move") or {}).items():
            if n not in ORDERD or not(isinstance(p,list) and len(p)==2 and all(map(num,p))): F.append(f"line {i+1}: move of '{n}' is not a known thing with [x,y]"); return F+["the rest could not be checked"]
    E=timeline(W)
    for i,(l,e) in enumerate(zip(L,E)):
        N=i+1
        if l.get("holder")!=HOLD[i]: F.append(f"line {N}: holder is {l.get('holder')}, the narrator's line needs {HOLD[i]}")
        if l.get("day")!=DAY[i]: F.append(f"line {N}: day is {l.get('day')}, the narrator's day here is {DAY[i]}")
        want=MAP[HOLD[i][-1] if isinstance(HOLD[i],list) else HOLD[i]]
        if l.get("map")!=want: F.append(f"line {N}: map is {l.get('map')}, the letter is at stop '{want}'")
        lab=l.get("label")
        if not isinstance(lab,str) or not(1<=len(lab)<=22): F.append(f"line {N}: label must be 1 to 22 characters")
        elif re.search(r"\d|\b(one|two|three|four|day|first|second|third)\b",lab,re.I): F.append(f"line {N}: label '{lab}' holds a number or the word day; code writes the day")
        for n,v in e["do"].items():
            if n not in ORDERD or v not in VERBS: F.append(f"line {N}: do {n}: {v} is not a known thing and verb")
        main=MAIN[i]; heldold=e["before"]; new=e["sw"][-1][1]
        if not(e["movers"]&set(main) or new!=heldold or any(e["do"].get(n,"none")!="none" for n in main) or len(e["sw"])>1): F.append(f"line {N} ({e['t0']}s): nothing happens to {', '.join(main)}; move one, or give it a 'do'")
        Ve=view(at(e,e["t1"])[1])
        for n in main:
            for f in ((1.0,) if n in e["movers"] else (.6,1.0)):
                p,c,_=at(e,e["t0"]+(e["t1"]-e["t0"])*f); b=box(T,n,p); v=view(c)
                if b[0]<v[0]-10 or b[2]>v[2]+10 or b[1]<v[1]-10 or b[3]>v[3]+10:
                    F.append(f"line {N}: {n} (x {b[0]:.0f}..{b[2]:.0f}, y {b[1]:.0f}..{b[3]:.0f}) is not fully in the camera view (x {v[0]:.0f}..{v[2]:.0f}, y {v[1]:.0f}..{v[3]:.0f})"); break
            px=T[n]["w"]*1080/e["cam"][2]
            if px<120: F.append(f"line {N}: {n} is {px:.0f} pixels wide on screen, needs 120; narrow the camera")
        for n in SEEN.get(N,[]):
            b=box(T,n,e["b"]); v=Ve
            if not(b[0]<v[2] and b[2]>v[0] and b[1]<v[3] and b[3]>v[1]): F.append(f"line {N}: {n} is spoken of but not in the camera view at all")
        for n in ORDERD:
            x,y=e["b"][n]
            if not(100<=y<=1050) and n not in("belt1","belt2","belt3"): F.append(f"line {N}: {n} bottom y {y:.0f} must be 100 to 1050")
        st=[n for n in ORDERD if n not in BG]
        for a_,n in enumerate(st):
            for m in st[a_+1:]:
                if {n,m}=={"postman","bike"}: continue
                p,q=box(T,n,e["b"]),box(T,m,e["b"]); o=area((max(p[0],q[0]),max(p[1],q[1]),min(p[2],q[2]),min(p[3],q[3])))
                if o>.1*min(area(p),area(q)): F.append(f"line {N} end: {n} and {m} stand in the same place (x {p[0]:.0f}..{p[2]:.0f} and {q[0]:.0f}..{q[2]:.0f})")
        last=heldold
        for ts,h in e["sw"]:
            if h!=last and h in T and last in T and h in e["a"] and last in e["a"]:
                p=at(e,ts)[0]; g=gap(box(T,last,p),box(T,h,p))
                if g>200: F.append(f"line {N} at {ts:.1f}s: the letter jumps {g:.0f} units from {last} to {h}; they must be within 200 then (the change is at 25% of the line, or at 96% if the old carrier moves)")
            last=h
        lost=False
        for k in range(int((e["t1"]-e["t0"])*2)):
            t=e["t0"]+k/2
            if t<e["t0"]+(e["t1"]-e["t0"])*.35: continue
            p,c,h=at(e,t)
            if h not in T or h not in p: continue
            b=box(T,h,p); v=view(c); mx,my=(b[0]+b[2])/2,(b[1]+b[3])/2
            if not(v[0]<=mx<=v[2] and v[1]<=my<=v[3]) and not lost: F.append(f"line {N} at {t:.1f}s: the letter's carrier {h} is out of view"); lost=True
    b=lambda n,i:box(T,n,E[i]["b"])
    for i in (5,):
        h=box(T,"sorting_hall",E[i]["b"])
        for n in ("belt1","belt2","belt3"):
            q=b(n,i)
            if q[0]<h[0] or q[2]>h[2] or q[1]<h[1] or q[3]>h[3]+5: F.append(f"line 6: {n} is not inside the sorting_hall box")
        if not E[i]["b"]["belt1"][0]<E[i]["b"]["belt2"][0]<E[i]["b"]["belt3"][0]: F.append("line 6: belt1, belt2, belt3 must be left, middle, right")
    if E[8]["b"]["plane"][1]>E[8]["a"]["plane"][1]-300: F.append("line 9: the plane must rise at least 300 units")
    if E[9]["b"]["plane"][1]<950: F.append("line 10: the plane must land (bottom y 950 to 1050)")
    if E[9]["b"]["sun"][1]<E[9]["a"]["sun"][1]+100: F.append("line 10: the sun must go down at least 100 units")
    for i,n in ((2,"van"),(3,"van"),(6,"train"),(7,"train"),(11,"bike")):
        if n not in E[i]["movers"]: F.append(f"line {i+1}: {n} must move")
    return F

# ---------- way b: code computes all but drawings and labels ----------
def build(B):
    T=B.get("drawings") or {}
    for n,((w0,w1),(h0,h1),_) in SIZE.items():
        d=T.get(n)
        if not isinstance(d,dict) or not num(d.get("w")) or not num(d.get("h")): T[n]={"w":(w0+w1)//2,"h":(h0+h1)//2,"shapes":[]}
    W_=lambda n:T[n]["w"]; H_=lambda n:T[n]["h"]; G=1000; S={}
    put=lambda n,x,y=G: S.__setitem__(n,[round(x),round(y)])
    wr=900; put("writer",wr); put("house",wr-200)
    post=wr+W_("writer")/2+40+W_("postbox")/2; put("postbox",post)
    stop=post+W_("postbox")/2+30+W_("van")/2; put("van",stop-1400)
    put("dog",stop+W_("van")/2+40+W_("dog")/2)
    hl=S["dog"][0]+W_("dog")/2+W_("van")+300; hw=W_("sorting_hall"); put("sorting_hall",hl+hw/2)
    vh=hl-20-W_("van")/2
    bw=W_("belt3"); b3=hl+hw-40-bw/2; b1=hl+60+W_("belt1")/2
    put("belt1",b1,G-20); put("belt3",b3,G-20); put("belt2",(b1+b3)/2,G-20)
    ts=hl+hw+30+W_("train")/2; put("train",ts); t1=ts+900; t2=t1+600
    put("hills",(ts+t1)/2+200)
    sl=t2+W_("train")/2-100; put("sea",sl+W_("sea")/2)
    pl=t2+W_("train")/2+40+W_("plane")/2; put("plane",pl)
    land=pl+1700; put("sun",land+W_("plane")/2+W_("sun")/2-60,450)
    bk=land+W_("plane")/2+40+W_("bike")/2; put("bike",bk); ry=G-H_("bike")*.35; put("postman",bk-20,ry)
    bk2=bk+900; put("city",bk+600)
    rd=bk2+W_("bike")/2+30+W_("reader")/2; put("reader",rd); put("door",rd+W_("reader")/2+W_("door")/2-20)
    mv=[{}, {}, {"van":[stop,G]}, {"van":[S["dog"][0]+W_("dog")/2+40+W_("van")/2,G]}, {"van":[vh,G]}, {}, {"train":[t1,G]}, {"train":[t2,G]}, {"plane":[pl+800,520]}, {"plane":[land,G],"sun":[S["sun"][0],900]}, {}, {"bike":[bk2,G],"postman":[bk2-20,ry]}, {}, {}]
    mv=[{n:[round(p[0]),round(p[1])] for n,p in m.items()} for m in mv]
    do=[{"writer":"write"},{"postbox":"open"},{"dog":"bark"},{},{},{},{},{},{},{},{"postman":"drop"},{},{"reader":"open"},{"reader":"smile"}]
    labels=B.get("labels") if isinstance(B.get("labels"),list) else []
    W={"things":T,"start":S,"lines":[]}; pos={n:list(p) for n,p in S.items()}
    for i in range(14):
        a={n:list(p) for n,p in pos.items()}; pos.update(mv[i])
        rects=[]
        for n in MAIN[i]+(["sun"] if i==9 else []):
            rects.append(box(T,n,pos))
            if i!=2 and pos[n]!=a[n]: rects.append(box(T,n,a))
        h_=HOLD[i]; h_=h_ if isinstance(h_,str) else h_[-1]
        if i!=2 and pos.get(h_)!=a.get(h_): rects+= [box(T,h_,a),box(T,h_,pos)]
        q=HOLD[i-1] if i else "writer"; q=q if isinstance(q,str) else q[-1]
        if pos[q]!=a[q]: rects+=[box(T,q,a),box(T,q,pos)]
        if i in(2,3): rects.append(box(T,"postbox",pos))
        if i==7: q=box(T,"sea",pos); b_=box(T,"train",pos); rects.append((b_[2],b_[1],b_[2]+200,b_[3]))
        x0=min(r[0] for r in rects); y0=min(r[1] for r in rects); x1=max(r[2] for r in rects); y1=max(r[3] for r in rects)
        cw=min(3000,max(600,1.15*(x1-x0),1.15*(y1-y0)/1.25)); vh_=cw*1.25
        cy=y1+.22*vh_-vh_/2
        if y0<cy-vh_/2: cy=(y0+y1)/2
        h=HOLD[i]; end=h[-1] if isinstance(h,list) else h
        W["lines"].append({"line":i+1,"day":DAY[i],"label":labels[i] if i<len(labels) else "","map":MAP[end],"camera":[round((x0+x1)/2),round(cy),round(cw)],"move":mv[i],"holder":h,"do":do[i]})
    return W

def code_repair(B):
    """arithmetic faults only, only in the faulty drawing"""
    T=B.get("drawings") or {}; done=[]
    for n,((w0,w1),(h0,h1),_) in SIZE.items():
        d=T.get(n)
        if not isinstance(d,dict) or not isinstance(d.get("shapes"),list) or not num(d.get("w")) or not num(d.get("h")) or d["w"]<=0 or d["h"]<=0: continue
        sh=[s for s in d["shapes"] if sbox(s)]
        for s in sh:
            if s[-1] not in COL: s[-1]="grey"; done.append(f"{n} colour")
        if len(sh)!=len(d["shapes"]): done.append(f"{n} dropped a bad shape"); d["shapes"]=sh
        if not sh: continue
        w,h=d["w"],d["h"]; nw,nh=min(w1,max(w0,w)),min(h1,max(h0,h))
        bs=[sbox(s) for s in sh]; u=(min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs))
        bad=nw!=w or nh!=h or u[0]<-5 or u[1]<-5 or u[2]>w+5 or u[3]>h+5 or u[2]-u[0]<.75*w or u[3]-u[1]<.75*h
        if bad:
            sx=nw/(u[2]-u[0]); sy=nh/(u[3]-u[1]); X=lambda x:round((x-u[0])*sx,1); Y=lambda y:round((y-u[1])*sy,1)
            for s in sh:
                if s[0]=="rect": s[1],s[2],s[3],s[4]=X(s[1]),Y(s[2]),round(s[3]*sx,1),round(s[4]*sy,1)
                elif s[0]=="circle": s[1],s[2],s[3]=X(s[1]),Y(s[2]),round(s[3]*min(sx,sy),1)
                elif s[0]=="line": s[1],s[2],s[3],s[4]=X(s[1]),Y(s[2]),X(s[3]),Y(s[4])
                else: s[1]=[X(v) if j%2==0 else Y(v) for j,v in enumerate(s[1])]
            d["w"],d["h"]=nw,nh; done.append(f"{n} refitted to its box")
        for s in sh:
            b=sbox(s)
            if min(b[2]-b[0],b[3]-b[1])<6:
                if s[0]=="rect": s[3],s[4]=max(6,s[3]),max(6,s[4]); done.append(f"{n} thin rect")
                elif s[0]=="line": s[5]=max(6,s[5]); done.append(f"{n} thin line")
                elif s[0]=="circle": s[3]=max(3,s[3]); done.append(f"{n} small circle")
    return done

# ---------- drawer ----------
def shape(s):
    c=COL.get(s[-1],"#888")
    if s[0]=="rect": return f'<rect x="{s[1]}" y="{s[2]}" width="{max(0,s[3])}" height="{max(0,s[4])}" fill="{c}"/>'
    if s[0]=="circle": return f'<circle cx="{s[1]}" cy="{s[2]}" r="{max(0,s[3])}" fill="{c}"/>'
    if s[0]=="line": return f'<line x1="{s[1]}" y1="{s[2]}" x2="{s[3]}" y2="{s[4]}" stroke="{c}" stroke-width="{s[5]}" stroke-linecap="round"/>'
    return f'<polygon points="{" ".join(f"{s[1][j]},{s[1][j+1]}" for j in range(0,len(s[1]),2))}" fill="{c}"/>'
def drawing(T,n,x,y): w,h=T[n]["w"],T[n]["h"]; return f'<g transform="translate({x-w/2},{y-h})">'+"".join(shape(s) for s in T[n]["shapes"] if sbox(s))+"</g>"
def esc(s): return str(s).replace("&","&amp;").replace("<","&lt;")
def svg(W,t,pw=304,ph=540):
    E=timeline(W); i=max(k for k,e in enumerate(E) if t>=e["t0"]); e=E[i]; T=W["things"]; t_=min(t,e["t1"])
    p,c,h=at(e,t_); v=view(c)
    o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{pw}" height="{ph}" viewBox="0 0 1080 1920" font-family="Arial">','<rect width="1080" height="1920" fill="#23344d"/>']
    o.append(f'<svg x="0" y="380" width="1080" height="1350" viewBox="{v[0]} {v[1]} {c[2]} {c[2]*1.25}"><rect x="-20000" y="-9000" width="60000" height="10000" fill="#bfe3f5"/><rect x="-20000" y="1000" width="60000" height="9000" fill="#cfe0a8"/>')
    for n in ORDERD:
        x,y=p[n]; verb=e["do"].get(n,"none")
        if verb!="none": y-=abs(math.sin((t_-e["t0"])*7))*14
        o.append(drawing(T,n,x,y))
        if verb=="bark": o.append("".join(f'<line x1="{x+T[n]["w"]/2+10}" y1="{y-T[n]["h"]+d}" x2="{x+T[n]["w"]/2+60}" y2="{y-T[n]["h"]+d-25}" stroke="#1d1d1d" stroke-width="9"/>' for d in (0,35,70)))
    if h in T and h in p:
        x,y=p[h]; lw,lh=T["letter"]["w"],T["letter"]["h"]; ly=y-T[h]["h"]*.55
        if h=="sorting_hall": x=x-T[h]["w"]*.4
        o.append(f'<circle cx="{x}" cy="{ly}" r="{max(lw,lh)*.72}" fill="#fff6a8" opacity="0.85"/>'+drawing(T,"letter",x,ly+lh/2))
    o.append("</svg>")
    for k,s in enumerate(STOPS):
        x=80+k*131.4; on=s==e["map"]
        if k: o.append(f'<line x1="{x-131.4}" y1="110" x2="{x}" y2="110" stroke="#8fa3c0" stroke-width="8"/>')
        o.append(f'<circle cx="{x}" cy="110" r="{34 if on else 16}" fill="{"#f2c230" if on else "#8fa3c0"}"/><text x="{x}" y="190" font-size="28" text-anchor="middle" fill="{"#f2c230" if on else "#c9d4e6"}">{s}</text>')
    o.append(f'<text x="540" y="300" font-size="64" font-weight="bold" text-anchor="middle" fill="#fff">Day {esc(e["day"])} - {esc(e["label"])}</text>')
    say=NAR[i][2].split(); rows=[""]
    for w_ in say:
        if len(rows[-1])+len(w_)>32: rows.append("")
        rows[-1]=(rows[-1]+" "+w_).strip()
    o+=[f'<text x="540" y="{1800+k*58}" font-size="48" text-anchor="middle" fill="#fff">{esc(r)}</text>' for k,r in enumerate(rows)]
    return "".join(o)+"</svg>"
