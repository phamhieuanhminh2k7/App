import json, sys, math, re
ATT=["A6","A7","A8","A9","A11"]; DEF=["D2","D3","D4","D5"]; ALL=ATT+DEF+["GK","REF"]
LINES=[(0,4),(4.5,8.5),(9,13),(13.5,17.5),(18,22.5),(23,27),(27.5,31.5),(32,36),(36.5,40.5),(41,45),(45.5,49),(49.5,55.5),(56,60)]
CHAIN=[("A6","A8"),("A8","A11"),("A11","A6"),("A6","A7"),("A7","A8"),("A8","A9"),("A9","A11"),("A11","A8"),("A8","A9")]
NEED=["A6","A6 A8","A8 A11","A11 A6","A6 A7","A7 A8","A8 A9","A9 A11","A11 A8","A8 A9","A9 GK","A8 A9","GK"]
def load(path):
    s=open(path,encoding="utf-8").read().strip()
    s=re.sub(r"^```\w*\s*|\s*```$","",s)
    a,b=s.find("{"),s.rfind("}")
    return json.loads(s[a:b+1])
def pos(k,t):
    if t<=k[0][0]: return k[0][1],k[0][2]
    for a,b in zip(k,k[1:]):
        if a[0]<=t<=b[0]:
            f=(t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 1
            return a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f
    return k[-1][1],k[-1][2]
def ball(d,t):
    holder="A6"
    for p in d["passes"]:
        if t<p["start"]: break
        if t<p["end"]:
            a=pos(d["moves"][p["from"]],p["start"]); b=pos(d["moves"][p["to"]],p["end"]); f=(t-p["start"])/(p["end"]-p["start"])
            return a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f
        holder=p["to"]
    s=d.get("shot")
    if s and t>=s["start"]:
        a=pos(d["moves"]["A9"],s["start"]); f=min(1,(t-s["start"])/max(.01,s["end"]-s["start"]))
        return a[0]+(s["x"]-a[0])*f, a[1]+(105-a[1])*f
    return pos(d["moves"][holder],t)
def width(d,show,t):
    P=[ball(d,t) if i=="ball" else pos(d["moves"][i],t) for i in show]
    xs=[p[0] for p in P]; ys=[p[1] for p in P]
    return max(max(xs)-min(xs)+8,(max(ys)-min(ys)+8)*9/16,18)
def check(d):
    F=[]
    def f(rule,t,who,what): F.append(f"rule {rule} | t={t} | {who} | {what}")
    m=d.get("moves",{}); ok=True
    for i in ALL:
        k=m.get(i)
        if not k: f(1,0,i,"no keyframes"); ok=False; continue
        if not all(isinstance(r,list) and len(r)==3 and all(isinstance(v,(int,float)) for v in r) for r in k): f(1,0,i,"a keyframe is not [t,x,y] numbers"); ok=False; continue
        if k[0][0]!=0: f(1,k[0][0],i,"first keyframe not at second 0")
        for a,b in zip(k,k[1:]):
            if b[0]<=a[0]: f(1,b[0],i,"seconds not rising"); ok=False
        for r in k:
            if not(0<=r[0]<=60 and 0<=r[1]<=68 and 0<=r[2]<=105): f(1,r[0],i,f"keyframe {r} outside pitch or time")
        for a,b in zip(k,k[1:]):
            if b[0]>a[0]:
                v=math.dist(a[1:],b[1:])/(b[0]-a[0]); lim=7 if i=="REF" else 9
                if v>lim+.05: f(2,a[0],i,f"speed {v:.1f} m/s between {a[0]} and {b[0]} (max {lim})")
    if not ok or not isinstance(d.get("passes"),list): 
        if not isinstance(d.get("passes"),list): f(4,0,"passes","missing")
        return F
    T=[x/10 for x in range(601)]
    worst={}
    for t in T:
        P={i:pos(m[i],t) for i in ALL}
        for a in range(11):
            for b in range(a+1,11):
                i,j=ALL[a],ALL[b]; q=math.dist(P[i],P[j])
                if q<1.95:
                    w=worst.get((i,j))
                    if w is None: worst[(i,j)]=[t,q,t]
                    else: w[1]=min(w[1],q); w[2]=t
    for (i,j),(t,q,t2) in worst.items(): f(3,t,f"{i} and {j}",f"{q:.1f} m apart (from {t} to {t2}), need 2.0")
    ps=d["passes"]
    if len(ps)!=9: f(4,0,"passes",f"{len(ps)} passes, need 9"); return F
    try:
        for n,(p,c) in enumerate(zip(ps,CHAIN),1):
            a,b=p["start"],p["end"]; lo,hi=LINES[n]
            if (p["from"],p["to"])!=c: f(4,a,f"pass {n}",f"is {p['from']}->{p['to']}, narrator says {c[0]}->{c[1]}"); return F
            if not(lo<=a and b<=hi): f(4,a,f"pass {n}",f"{a}-{b} not inside line {lo}-{hi}")
            if not(.39<=b-a<=2.01): f(4,a,f"pass {n}",f"lasts {b-a:.1f} s (0.4 to 2.0)")
            L=math.dist(pos(m[c[0]],a),pos(m[c[1]],b))
            if L<5: f(4,a,f"pass {n}",f"only {L:.1f} m long, need 5")
            if b>a and L/(b-a)>30.1: f(4,a,f"pass {n}",f"ball speed {L/(b-a):.0f} m/s (max 30)")
            dys=sorted([pos(m[i],a)[1] for i in DEF+["GK"]])[-2]
            lim=max(52.5,pos(m[c[0]],a)[1],dys); ry=pos(m[c[1]],a)[1]
            if ry>lim+.05: f(5,a,f"pass {n} offside",f"{c[1]} at y={ry:.1f}, the limit is {lim:.1f} (second-highest defender y={dys:.1f})")
    except (KeyError,TypeError) as e: f(4,0,"passes",f"bad row {e}"); return F
    for t in [x/10 for x in range(0,41)]:
        y=pos(m["A6"],t)[1]
        if not 45<=y<=60: f(6,t,"A6",f"y={y:.0f} in L1, need 45..60"); break
    x=pos(m["A11"],ps[1]["end"])[0]
    if not x<18: f(6,ps[1]["end"],"A11",f"receives pass 2 at x={x:.0f}, need under 18")
    x=pos(m["A7"],ps[3]["end"])[0]
    if not x>50: f(6,ps[3]["end"],"A7",f"receives pass 4 at x={x:.0f}, need over 50")
    a,b=ps[8]["start"],ps[8]["end"]; y0=pos(m["A9"],a)[1]; y1=pos(m["A9"],b)[1]; cb=max(pos(m["D4"],b)[1],pos(m["D5"],b)[1])
    if y1-y0<3: f(6,b,"A9 through ball",f"A9 runs {y1-y0:.1f} m forward during pass 9, need 3")
    if y1<=cb: f(6,b,"A9 through ball",f"A9 y={y1:.1f} at arrival, not beyond D4/D5 (y={cb:.1f})")
    for r in m["GK"]:
        if r[2]<88: f(7,r[0],"GK",f"y={r[2]}, need 88 or more"); break
    s=d.get("shot") or {}
    try:
        a,b,sx=s["start"],s["end"],s["x"]
        if not(a>=b*0+ps[8]["end"] and 45.5<=a and b<=49): f(8,a,"shot",f"{a}-{b} must start after pass 9 ({ps[8]['end']}) inside L11")
        if not .29<=b-a<=1.51: f(8,a,"shot",f"lasts {b-a:.1f} s")
        if not 30.5<=sx<=37.5: f(8,a,"shot",f"x={sx}")
        if not 46.5<=b<=49: f(8,b,"shot",f"ball in at {b}, need 46.5..49")
        if math.dist(pos(m["GK"],b),(sx,105))<2: f(8,b,"GK","within 2 m of where the ball goes in")
    except (KeyError,TypeError): f(8,0,"shot","missing or bad"); b=None
    for i in ATT+DEF+["REF","GK"]:
        tot=sum(math.dist(p[1:],q[1:]) for p,q in zip(m[i],m[i][1:])); need=10 if i=="REF" else 2 if i=="GK" else 8
        if tot<need: f(9,0,i,f"moves only {tot:.1f} m in all, need {need}")
    rp=d.get("replay") or {}; ra,rb=rp.get("start",99),rp.get("end",99)
    def moved(t0,t1,ids=ALL): return max(math.dist(pos(m[i],t0),pos(m[i],t1)) for i in ids)
    t=0
    while t<=57:
        if not (t+3>ra and t<rb) and moved(t,t+3)<1: f(9,t,"everyone",f"nobody moves 1 m from {t} to {t+3}"); t+=3
        t+=.5
    if moved(0,4,ATT)<3: f(9,0,"attackers","nobody moves 3 m in L1")
    if moved(56,60)<3: f(9,56,"everyone","nobody moves 3 m in L13")
    c=d.get("camera") or []
    try:
        prev=0
        for r in c:
            if r["start"]<prev-.001: f(10,r["start"],"camera","rows overlap")
            if r["start"]>prev+.101: f(10,prev,"camera",f"gap {prev}-{r['start']}")
            prev=r["end"]
            for i in r["show"]:
                if i!="ball" and i not in ALL: f(10,r["start"],"camera",f"unknown id {i}"); return F
        if prev<59.9: f(10,prev,"camera","does not reach 60")
        for n,((lo,hi),need) in enumerate(zip(LINES,NEED),1):
            need=set(need.split()); ts=[x/10 for x in range(int(lo*10),int(hi*10))]
            cov=0; big=0; bt=0
            for t in ts:
                r=next((r for r in c if r["start"]<=t<r["end"]),None)
                if r and need<=set(r["show"]): cov+=1
                if r:
                    w=width(d,r["show"],t)
                    if w>big: big,bt=w,t
            if cov<len(ts)*.6: f(10,lo,"camera",f"line L{n} needs {sorted(need)} listed for most of {lo}-{hi}")
            if big>55.05: f(10,bt,"camera",f"w={big:.0f} m in L{n}, max 55")
    except (KeyError,TypeError,IndexError) as e: f(10,0,"camera",f"bad row {e}")
    W=d.get("words") or []
    try:
        if len(W)<6: f(11,0,"words",f"{len(W)} rows, need 6")
        prev=0; rep=False
        for r in W:
            a,z,x=r["start"],r["end"],r["text"]; low=x.lower()
            if a<prev-.001: f(11,a,"words",f"'{x}' overlaps the row before")
            prev=z
            if z-a<1.49: f(11,a,"words",f"'{x}' shown {z-a:.1f} s, need 1.5")
            if len(x)>24: f(11,a,"words",f"'{x}' over 24 letters")
            if b and re.search(r"goal|1\s*[-–:]\s*0|one\s*[- ]?\s*nil",low) and a<b: f(11,a,"words",f"'{x}' before the ball is in ({b})")
            if re.search(r"\bnine\b|\b9\b",low) and a<56: f(11,a,"words",f"'{x}' before second 56")
            if "onside" in low and a<41: f(11,a,"words",f"'{x}' before 41")
            if re.search("replay|slow",low) and a<49.5: f(11,a,"words",f"'{x}' before 49.5")
            if "replay" in low and a<55.5 and z>49.5: rep=True
        if not rep: f(11,50,"words","no REPLAY row during L12")
    except (KeyError,TypeError): f(11,0,"words","bad row")
    try:
        sp=rp["speed"]
        if not(ra>=49.5 and rb<=55.5 and rb-ra>=3.99 and .2<=sp<=.5): f(12,ra,"replay",f"{ra}-{rb} speed {sp}")
    except (KeyError,TypeError): f(12,0,"replay","missing")
    return F
def extra(d):
    """checks added after the look"""
    F=[]
    try:
        m=d["moves"]; p9=d["passes"][8]; s=d["shot"]; rp=d["replay"]
        need=s["end"]-p9["start"]; have=(rp["end"]-rp["start"])*rp["speed"]
        if have<need-.05: F.append(f"rule 13 | replay | shows {have:.1f} s of play, pass 9 to ball in is {need:.1f} s")
        for r in d["words"]:
            if "switch" in r["text"].lower() and not(r["start"]>=17.9 and r["end"]<=22.6): F.append(f"rule 14 | words | '{r['text']}' {r['start']}-{r['end']} not inside L5 (18.0-22.5)")
        for i in ("D4","D5"):
            a=pos(m[i],p9["start"]); b=pos(m[i],s["end"])
            if b[1]-a[1]<2: F.append(f"rule 15 | {i} | moves {b[1]-a[1]:.1f} m toward goal from pass 9 to ball in, need 2")
        if math.dist(pos(m["GK"],s["start"]),pos(m["GK"],s["end"]))<1: F.append("rule 15 | GK | does not dive: moves under 1 m during the shot")
        if 32<s["x"]<36: F.append(f"rule 15 | shot | x={s['x']} is the middle, aim x 30.5-32 or 36-37.5")
    except (KeyError,TypeError,IndexError) as e: F.append(f"rule 13 | cannot read {e}")
    return F
if __name__=="__main__":
    for p in sys.argv[1:]:
        try: F=check(load(p))
        except Exception as e: F=[f"rule 1 | file does not parse: {e}"]
        print(p,"->",len(F),"faults"); print("\n".join(F))
