# H1 bakery: facts, order texts, checks. Written before any model call.
import json, math, copy

JOB = ("60 seconds, top and side drawn bakery: baker, apprentice, three customers (red coat, green hat, old man with a dog), "
"dog, delivery bike, oven, a tray of 12 loaves. Loaves are baked, carried, sold one by one; a count on the wall says how many are left; "
"the queue moves up; the bike arrives at 40 s and takes 4.")

LINES = [ # n, start, end, text, speaks of
 (1,.5,4.5,"Six in the morning. The oven is full of bread.",["oven"]),
 (2,5,9,"The apprentice carries twelve loaves to the counter.",["apprentice"]),
 (3,9.5,13.5,"The baker takes her place behind the counter.",["baker"]),
 (4,14,18,"The red coat is first. Two loaves: ten left.",["red"]),
 (5,18.5,22.5,"The green hat steps up to the counter.",["green"]),
 (6,23,27,"He buys one. Nine on the tray.",["green"]),
 (7,27.5,31.5,"Now the old man, and his dog.",["oldman","dog"]),
 (8,32,36,"Three loaves for him. Six left.",["oldman"]),
 (9,36.5,39.5,"The dog waits by the door.",["dog"]),
 (10,40,44,"Forty seconds in, the delivery bike arrives.",["bike"]),
 (11,44.5,49.5,"It takes four loaves. Only two left.",["bike"]),
 (12,50,54,"The apprentice goes back to the oven.",["apprentice"]),
 (13,54.5,59.5,"Two loaves, and the day has just begun.",["tray"])]
# who buys: line, count, earliest second of the group's LAST loaf (when the voice says the number)
SALES = {"red":(4,2,16.5),"green":(6,1,24.5),"oldman":(8,3,34.0),"bike":(11,4,47.5)}
BIKE = (40,41,43)  # start earliest, start latest, end latest

def late_bike():
    """The change a user asks for: the bike comes at 44 s."""
    global BIKE
    new={10:(44,47,"Forty-four seconds in, the delivery bike arrives."),11:(47.5,52,None),12:(52.5,56,None),13:(56.5,59.5,None)}
    for i,l in enumerate(LINES):
        if l[0] in new:
            a,b,t=new[l[0]]; LINES[i]=(l[0],a,b,t or l[3],l[4])
    SALES["bike"]=(11,4,50.5); BIKE=(44,45,47)

PLACES = {"oven_front":(330,600),"staff_left":(350,780),"baker_back":(800,640),"baker_spot":(540,780),
 "spot1":(540,1100),"spot2":(370,1100),"spot3":(200,1100),"outside_left":(-100,1300),"outside_right":(1180,1100),
 "dog_spot":(540,1240),"dog_door":(960,1250),"bike_stop":(780,1420),"bike_outside":(1250,1420)}
FIXED = {"oven":(180,560),"tray":(540,915),"count":(820,520),"counter":(540,915)}
START = {"baker":"baker_back","apprentice":"oven_front","red":"outside_left","green":"outside_left",
 "oldman":"outside_left","dog":"outside_left","bike":"bike_outside"}
MOVERS = list(START)
PEOPLE_DRAW = ["baker","apprentice","red","green","oldman","dog"]
THING_DRAW = ["oven","tray","loaf","bike"]
COLOURS = ["red","green","blue","brown","tan","white","grey","black","orange","yellow","pink"]
BOXES = {**{k:(-60,60,-150,0) for k in ["baker","apprentice","red","green","oldman"]},
 "dog":(-60,60,-80,0),"bike":(-80,80,-130,0),"oven":(-110,110,-200,0),"tray":(-130,130,-40,0),"loaf":(-30,30,-30,0)}

# ---------------- order texts ----------------
def narrator():
    return "NARRATOR (number, start, end, words, things spoken of)\n"+"\n".join(
        f'{n}  {a}-{b}  "{t}"  [{", ".join(s)}]' for n,a,b,t,s in LINES)

SHEET = ("SHEET. 60 seconds, upright frame 1080x1920, x to the right, y down. Floor colour is cream (background: never paint with it). "
"The counter is a bar from x=60 to 1020, y=880 to 950: staff stay above it, customers and bike below; nobody walks through it. "
"Thing ids, spelled exactly: baker, apprentice, red, green, oldman, dog, bike, oven, tray, loaf, count. "
"red = woman in a red coat, green = man in a green hat, oldman = old man, his dog = dog. "
"Code (not you) draws the floor, counter, words, the wall count and the camera glide, and moves loaves into buyers' hands.")

def place_table():
    return ("PLACES (name x y)\n"+"\n".join(f"{k} {v[0]} {v[1]}" for k,v in PLACES.items())+
      "\nFixed things: "+", ".join(f"{k} {v[0]} {v[1]}" for k,v in FIXED.items())+
      "\nAt second 0: "+", ".join(f"{k} at {v}" for k,v in START.items())+". outside_left, outside_right, bike_outside are off the screen.")

def action_rules():
    L={l[0]:l for l in LINES}
    def w(n): return f"starts >= {L[n][1]} and ends <= {L[n][2]}"
    def s(who):
        ln,c,last=SALES[who]; return (f'{c} sale row(s) to "{who}", all between {L[ln][1]} and {L[ln][2]}, the last one at {last} or later')
    return f"""WALKS: {{"who":id,"t0":NN,"t1":NN,"to":"XXX"}}: who walks in a straight line from where he stands to the place XXX, leaving at second t0, arriving at t1. who is one of {", ".join(MOVERS)}.
One walk of a person starts at or after the previous one of that person ends. People at most 450 px per second, the bike at most 700.
SALES: {{"t":NN,"to":"XXX"}}: at second t ONE loaf leaves the tray for XXX (red, green, oldman or bike). Sales are at least 0.7 s apart.
While a sale happens the baker stands at baker_spot and the customer stands still at spot1 (the bike: at bike_stop).
THE ACTS, each inside its narrator line:
line 2: apprentice walk with "carry":"tray" to staff_left, {w(2)} (that puts the tray on the counter)
line 3: baker walk to baker_spot, {w(3)}
line 4: {s("red")}
line 5: green walk to spot1, {w(5)}
line 6: {s("green")}
line 7: oldman walk to spot1 and dog walk to dog_spot, each {w(7)}
line 8: {s("oldman")}
line 9: dog walk to dog_door, {w(9)}
line 10: bike walk to bike_stop, t0 between {BIKE[0]} and {BIKE[1]}, t1 <= {BIKE[2]}
line 11: {s("bike")}
line 12: apprentice walk to oven_front, {w(12)}
THE QUEUE: red is served first, then green, then oldman. red walks from outside to spot1. green first waits at spot2, oldman first waits at spot3.
Whoever is ahead always has the lower spot number. When the spot ahead of a waiting customer falls empty he walks into it within 4 s.
A served customer leaves (to outside_right) before the next one walks into spot1.
Two walkers on screen never come nearer than 100 px (the dog: 70 px). No stretch longer than 5 s without a walk, a sale or a new camera row."""

def camera_rules():
    return """CAMERA: {"t0":NN,"t1":NN,"show":["XXX"]}: from t0 to t1 the camera frames the listed things (ids, or tray, oven, count; 1 to 3 of them). Code moves and zooms.
Rows cover 0 to 60 with no overlap and no gap longer than 0.2 s.
For every narrator line, the row running at the MIDDLE second of the line lists every thing that line speaks of, and that row starts no later than 1 s after the line starts.
At that middle second the listed things are on screen and lie within 600 px of each other across and 1100 px up and down (so they are large enough)."""

def look_rules(ids):
    b="\n".join(f"{i}: x {BOXES[i][0]}..{BOXES[i][1]}, y {BOXES[i][2]}..{BOXES[i][3]}" for i in ids)
    extra=[]
    if "red" in ids: extra.append('People: 4 to 12 shapes, a round head (circle with centre y above -90, i.e. y < -90), top of the drawing at y -110 or higher up. "red" has a big red coat (red rect or circle of at least 1500 px area). "green" has a green hat: at least one green shape wholly above y=-100. "oldman" uses grey. No two people drawn the same.')
    if "dog" in ids: extra.append("dog: 4 to 12 shapes, low and long, not a person.")
    if "oven" in ids: extra.append("oven, tray, bike, loaf: 2 to 12 shapes each; the tray at least 160 px wide; the bike has two wheels (two circles).")
    return f"""LOOK: a JSON object, one key per id: {", ".join(ids)}. Each value is a list of shapes, painted in order. Point 0,0 is the thing's foot, up is negative y. Stay inside the box of the id.
Shapes: ["circle",cx,cy,r,"colour"]  ["rect",left,top,width,height,"colour"]  ["line",x1,y1,x2,y2,thickness,"colour"]
Colours only: {", ".join(COLOURS)}.
BOXES
{b}
""" + " ".join(extra)

def whole_order():
    return f"""You make the whole animation as one data file. THE ORDER: {JOB}
{SHEET}
{narrator()}
{place_table()}

ANSWER with only one JSON object: {{"look":{{...}},"walks":[...],"sales":[...],"camera":[...]}}
{look_rules(PEOPLE_DRAW+THING_DRAW)}

{action_rules()}

{camera_rules()}
Answer with only the JSON file, no words around it."""

# ---------------- reading ----------------
def parse(text):
    t=text.strip()
    a,b=t.find("{"),t.rfind("}")
    return json.loads(t[a:b+1])

# ---------------- checks ----------------
def num(v): return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)

def check_look(look,ids,F):
    def f(i,msg): F.append(("look",i,f"{i}: {msg}"))
    seen={}
    for i in ids:
        sh=look.get(i) if isinstance(look,dict) else None
        if not isinstance(sh,list) or not sh: f(i,"not drawn"); continue
        x0,x1,y0,y1=BOXES[i]; good=[]
        for s in sh:
            try:
                k=s[0]; col=s[-1]; n=s[1:-1]
                assert all(num(v) for v in n)
                if k=="circle": cx,cy,r=n; bb=(cx-r,cx+r,cy-r,cy+r)
                elif k=="rect": l,t,w,h=n; assert w>0 and h>0; bb=(l,l+w,t,t+h)
                elif k=="line": a,b,c,d,th=n; bb=(min(a,c),max(a,c),min(b,d),max(b,d))
                else: raise ValueError
            except Exception: f(i,f"unusable shape {json.dumps(s)[:60]}"); continue
            if col not in COLOURS: f(i,f"colour {col!r} not allowed")
            if bb[0]<x0-1 or bb[1]>x1+1 or bb[2]<y0-1 or bb[3]>y1+1: f(i,f"shape leaves its box: {json.dumps(s)}")
            good.append((k,n,col,bb))
        person=i in ("baker","apprentice","red","green","oldman")
        lo=4 if (person or i=="dog") else 2
        if not lo<=len(sh)<=12: f(i,f"{len(sh)} shapes, wanted {lo} to 12")
        if person:
            if not any(k=="circle" and n[1]<-90 for k,n,c,bb in good): f(i,"no round head above y=-90")
            if not good or min(bb[2] for *_,bb in good)>-110: f(i,"too short, top must reach y=-110 or higher")
        if i=="red" and not any(c=="red" and ((k=="rect" and n[2]*n[3]>=1500) or (k=="circle" and 3.14*n[2]**2>=1500)) for k,n,c,bb in good): f(i,"no big red coat")
        if i=="green" and not any(c=="green" and bb[3]<=-100 for k,n,c,bb in good): f(i,"no green hat above y=-100")
        if i=="oldman" and not any(c=="grey" for k,n,c,bb in good): f(i,"no grey")
        if i=="tray" and good and max(bb[1] for *_,bb in good)-min(bb[0] for *_,bb in good)<160: f(i,"tray narrower than 160 px")
        if i=="bike" and sum(k=="circle" for k,*_ in good)<2: f(i,"bike lacks two wheels")
        if person:
            key=json.dumps(sh)
            if key in seen: f(i,f"drawn the same as {seen[key]}")
            seen[key]=i

def walk_rows(data):
    out={m:[] for m in MOVERS}
    for r in data.get("walks") or []:
        if isinstance(r,dict) and r.get("who") in out and num(r.get("t0")) and num(r.get("t1")) and r.get("to") in PLACES:
            out[r["who"]].append(r)
    for m in out: out[m].sort(key=lambda r:r["t0"])
    return out

def pos(W,who,t):
    p=PLACES[START[who]]
    for r in W[who]:
        q=PLACES[r["to"]]
        if t>=r["t1"]: p=q
        elif t>r["t0"]:
            u=(t-r["t0"])/(r["t1"]-r["t0"]); return (p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u)
        else: break
    return p

def at_place(W,who,t):
    """the place name he stands still at, or None while walking"""
    p=START[who]
    for r in W[who]:
        if t>=r["t1"]-1e-6: p=r["to"]
        elif t>r["t0"]+1e-6: return None
        else: break
    return p

def on_screen(p): return -20<=p[0]<=1100 and 0<=p[1]<=1920

def check_action(data,F):
    def f(who,msg): F.append(("action",who,msg))
    if not isinstance(data.get("walks"),list) or not data["walks"]: f("walks","no walks")
    if not isinstance(data.get("sales"),list) or not data["sales"]: f("sales","no sales")
    for r in data.get("walks") or []:
        if not (isinstance(r,dict) and r.get("who") in START and num(r.get("t0")) and num(r.get("t1")) and r.get("to") in PLACES and 0<=r["t0"]<r["t1"]<=60):
            f("walks",f"unusable walk row {json.dumps(r)}")
    W=walk_rows(data)
    for m in MOVERS:
        p=PLACES[START[m]]; end=0
        for r in W[m]:
            q=PLACES[r["to"]]; d=math.dist(p,q)
            if r["t0"]<end-1e-6: f(m,f"{m}: walk at {r['t0']} starts before the last one ends ({end})")
            v=d/max(r["t1"]-r["t0"],.001); lim=700 if m=="bike" else 450
            if v>lim+1: f(m,f"{m}: walk at {r['t0']}-{r['t1']} is {v:.0f} px/s, limit {lim}")
            p=q; end=r["t1"]
    # counter and crowding
    hit=set()
    for k in range(601):
        t=k/10; P={m:pos(W,m,t) for m in MOVERS}
        for m,p in P.items():
            if 60<p[0]<1020 and 880<p[1]<950 and m not in hit: hit.add(m); f(m,f"{m}: walks through the counter at second {t}")
        for i,a in enumerate(MOVERS):
            for b in MOVERS[i+1:]:
                if (a,b) in hit or not (on_screen(P[a]) and on_screen(P[b])): continue
                lim=70 if "dog" in (a,b) else 100
                d=math.dist(P[a],P[b])
                if d<lim: hit.add((a,b)); f(a,f"{a} and {b}: {d:.0f} px apart at second {t}, need {lim}")
    L={l[0]:l for l in LINES}
    def act(who,to,n=None,a=None,b=None,c=None,carry=False):
        a=L[n][1] if a is None else a; b=L[n][2] if b is None else b
        ok=[r for r in W[who] if r["to"]==to and r["t0"]>=a-.01 and r["t1"]<=b+.01 and (c is None or r["t0"]<=c+.01) and (not carry or r.get("carry")=="tray")]
        if not ok: f(who,f"line {n}: no walk of {who} to {to}{' carrying the tray' if carry else ''} inside {a}-{b}"+(f" with t0 <= {c}" if c else ""))
    act("apprentice","staff_left",2,carry=True); act("baker","baker_spot",3); act("green","spot1",5)
    act("oldman","spot1",7); act("dog","dog_spot",7); act("dog","dog_door",9)
    act("bike","bike_stop",10,a=BIKE[0],b=BIKE[2],c=BIKE[1]); act("apprentice","oven_front",12)
    S=sorted([r for r in data.get("sales") or [] if isinstance(r,dict) and num(r.get("t")) and r.get("to") in SALES],key=lambda r:r["t"])
    if len(S)!=len(data.get("sales") or []): f("sales","unusable sale rows")
    for x,y in zip(S,S[1:]):
        if y["t"]-x["t"]<.7-1e-6: f("sales",f"two sales {x['t']} and {y['t']} closer than 0.7 s")
    for who,(n,c,last) in SALES.items():
        mine=[r["t"] for r in S if r["to"]==who]
        if len(mine)!=c: f(who,f"line {n}: {len(mine)} sales to {who}, wanted {c}")
        out=[t for t in mine if not L[n][1]<=t<=L[n][2]]
        if out: f(who,f"line {n}: sales to {who} at {out} outside {L[n][1]}-{L[n][2]}")
        if mine and max(mine)<last: f(who,f"count says the number before the voice: last loaf to {who} at {max(mine)}, voice at {last}")
        want="bike_stop" if who=="bike" else "spot1"
        bad=[t for t in mine if at_place(W,who,t)!=want]
        if bad: f(who,f"sale to {who} at second {bad} while {who} is not standing at {want}")
    bad=[r["t"] for r in S if at_place(W,"baker",r["t"])!="baker_spot"]
    if bad: f("baker",f"sales at {bad} while the baker is not at baker_spot")
    # queue
    def first(who,pl):
        return next((r["t1"] for r in W[who] if r["to"]==pl),None)
    r1,g2,g1,o3,o1=first("red","spot1"),first("green","spot2"),first("green","spot1"),first("oldman","spot3"),first("oldman","spot1")
    if r1 is None: f("red","red never walks to spot1")
    if g2 is None or g1 is None or g2>g1: f("green","green does not wait at spot2 before spot1")
    if o3 is None or o1 is None or o3>o1: f("oldman","oldman does not wait at spot3 before moving up")
    num_of={"spot1":1,"spot2":2,"spot3":3}; order=["red","green","oldman"]
    done=set(); idle={}
    for k in range(601):
        t=k/10; st={c:at_place(W,c,t) for c in order}
        for i,a in enumerate(order):
            for b in order[i+1:]:
                if st[a] in num_of and st[b] in num_of and num_of[st[a]]>=num_of[st[b]] and ("o",a,b) not in done:
                    done.add(("o",a,b)); f(b,f"queue order broken at second {t}: {a} at {st[a]}, {b} at {st[b]}")
        for c in ("green","oldman"):
            if st[c] in ("spot2","spot3"):
                ahead="spot1" if st[c]=="spot2" else "spot2"
                busy=any(st[o]==ahead or any(r["to"]==ahead and r["t0"]<=t<r["t1"] for r in W[o]) for o in order if o!=c)
                idle[c]=0 if busy else idle.get(c,0)+.1
                if idle[c]>4.05 and ("i",c) not in done: done.add(("i",c)); f(c,f"queue does not move up: {c} still at {st[c]} at second {t} though {ahead} is empty for 4 s")
            else: idle[c]=0
    ev=[(r["t0"],r["t1"]) for m in MOVERS for r in W[m]]+[(r["t"],r["t"]) for r in S]+[(r["t0"],r["t0"]) for r in data.get("camera") or [] if isinstance(r,dict) and num(r.get("t0"))]
    end=0
    for a,b in sorted(ev)+[(60,60)]:
        if a-end>5.05: f("dead",f"nothing changes from second {end} to {a}")
        end=max(end,b)

def thing_pos(W,i,t):
    if i in MOVERS: return pos(W,i,t)
    if i=="tray":
        c=next((r for r in W["apprentice"] if r.get("carry")=="tray"),None)
        if c and t<c["t0"]: return FIXED["oven"]
        if c and t<c["t1"]: return pos(W,"apprentice",t)
    return FIXED[i]

def check_camera(data,F):
    def f(who,msg): F.append(("camera",who,msg))
    W=walk_rows(data)
    R=[]
    for r in data.get("camera") or []:
        ok=isinstance(r,dict) and num(r.get("t0")) and num(r.get("t1")) and r["t0"]<r["t1"] and isinstance(r.get("show"),list) and 1<=len(r["show"])<=3 and all(x in MOVERS or x in ("tray","oven","count") for x in r["show"])
        if ok: R.append(r)
        else: f("rows",f"unusable camera row {json.dumps(r)}")
    R.sort(key=lambda r:r["t0"]); end=0
    for r in R:
        if r["t0"]<end-.01: f("rows",f"camera row at {r['t0']} overlaps the one before (ends {end})")
        if r["t0"]>end+.2: f("rows",f"no camera row from {end} to {r['t0']}")
        end=max(end,r["t1"])
    if end<59.8: f("rows",f"camera rows end at {end}, not 60")
    for n,a,b,txt,subj in LINES:
        m=(a+b)/2
        r=next((r for r in R if r["t0"]<=m<r["t1"]),None)
        if not r: f("line",f"line {n}: no camera row at second {m}"); continue
        miss=[s for s in subj if s not in r["show"]]
        if miss: f("line",f"line {n}: camera at second {m} does not list {miss}"); continue
        if r["t0"]>a+1.01: f("line",f"line {n}: the row showing it starts {r['t0']}, later than {a+1}")
        P=[thing_pos(W,x,m) for x in r["show"]]
        off=[x for x,p in zip(r["show"],P) if not on_screen(p)]
        if off: f("line",f"line {n}: {off} off screen at second {m}")
        elif max(p[0] for p in P)-min(p[0] for p in P)>600 or max(p[1] for p in P)-min(p[1] for p in P)>1100: f("line",f"line {n}: listed things too far apart at second {m} to be large")

def check_all(data):
    F=[]
    if not isinstance(data,dict): return [("action","file","not a JSON object")]
    check_look(data.get("look"),PEOPLE_DRAW+THING_DRAW,F); check_action(data,F); check_camera(data,F)
    return F
