# H2 heist: the world, the two compilers (free file / named-rows), the checks, the picture. Same checks for all three ways.
import json, math, re, sys, heapq
DT, N = 0.1, 601
T = [i*DT for i in range(N)]
ROOMS = {"archive":(40,300,540,700),"gallery":(540,300,1040,700),"library":(40,700,540,1100),"sculpture":(540,700,1040,1100),"office":(40,1100,540,1500),"entrance":(540,1100,1040,1500)}
# door: name -> (x, y, wall 'v' or 'h', the two sides)
DOORS = [(540,1300,'v',"entrance","office"),(290,1100,'h',"office","library"),(290,700,'h',"library","archive"),(540,900,'v',"library","sculpture"),
         (790,1100,'h',"sculpture","entrance"),(790,700,'h',"sculpture","gallery"),(540,500,'v',"archive","gallery"),(790,1500,'h',"entrance","outside")]
DOORHALF = 55
CAMS = [{"room":"gallery","p":(1025,315),"base":135,"period":9},{"room":"sculpture","p":(1025,715),"base":135,"period":8},
        {"room":"library","p":(55,715),"base":45,"period":10},{"room":"entrance","p":(1025,1115),"base":135,"period":7}]
AMP, HALF, RANGE = 35, 18, 330
ACTORS = ["guard_blue","guard_green","thief","lookout","cat"]
THINGS = ACTORS+["painting"]
PAL = {"blue":"#2f6fd6","green":"#2e9e57","red":"#d6453f","orange":"#e8892f","yellow":"#f2cf3d","black":"#1d1b22","white":"#ffffff","brown":"#8a5a33",
       "grey":"#9a9aa5","pink":"#e58fb0","purple":"#7b55c4","gold":"#c9a227","darkblue":"#27407a","skin":"#e8b98f"}
FLOOR = "#eee7d4"
LINES = [(0,4.5,"Eleven o'clock. The museum is shut, and two guards are on their rounds."),(4.5,9,"The blue guard sets off from the office, toward the library."),
 (9,13.5,"The green guard watches the sculpture room."),(13.5,18,"Outside the front door, the lookout takes up her post."),
 (18,23,"At half past eleven, the thief slips into the entrance hall."),(23,28,"He waits for the camera to turn, then moves on to the sculpture room."),
 (28,33,"A cat wanders out of the archive. Nobody asked the cat."),(33,38,"Midnight. The thief reaches the gallery, where the painting hangs."),
 (38,43,"He lifts it off the wall."),(43,48,"The blue guard hears something and turns back."),(48,53,"The thief carries the painting down, room by room."),
 (53,57,"He hands it to the lookout at the front door."),(57,60,"The guards find an empty frame. The cat knows nothing.")]
SPOT = {"gallery":(700,345),"archive":(250,345)}   # where the painting can hang

class Job:
    def __init__(self, home="gallery"):
        self.home = home; self.wall = SPOT[home]; self.lines = [list(l) for l in LINES]
        if home=="archive":
            self.lines[7][2] = "Midnight. The thief reaches the archive, where the painting hangs."
    def shows(self):   # line number (from 1) -> (things that must be in view, widest view allowed)
        return {1:(["guard_blue","guard_green"],1200),2:(["guard_blue"],750),3:(["guard_green"],750),4:(["lookout"],750),5:(["thief"],750),6:(["thief"],750),
                7:(["cat"],750),8:(["thief","painting"],750),9:(["thief","painting"],750),10:(["guard_blue"],750),11:(["thief"],750),12:(["thief","lookout"],750),13:(["painting"],1200)}

def room_of(x,y):
    if y>1500: return "outside"
    for n,(a,b,c,d) in ROOMS.items():
        if a<=x<=c and b<=y<=d: return n
    return "wall"
def cam_angle(c,t): return c["base"]+AMP*math.sin(2*math.pi*t/c["period"])
def seen(x,y,t):
    for c in CAMS:
        if room_of(x,y)!=c["room"]: continue
        dx,dy = x-c["p"][0], y-c["p"][1]
        if math.hypot(dx,dy)<=RANGE and abs((math.degrees(math.atan2(dy,dx))-cam_angle(c,t)+180)%360-180)<=HALF: return True
    return False

def bbox(shapes):
    pts=[]
    for s in shapes:
        k=s[0]
        if k=="circle": b=(s[1]-s[3],s[2]-s[3],s[1]+s[3],s[2]+s[3])
        elif k=="rect": b=(s[1],s[2],s[1]+s[3],s[2]+s[4])
        else:
            w=s[2]/2 if k=="line" else 0
            b=(min(p[0] for p in s[1])-w,min(p[1] for p in s[1])-w,max(p[0] for p in s[1])+w,max(p[1] for p in s[1])+w)
        pts.append(b)
    return pts
def valid_shape(s):
    try:
        k=s[0]
        if k=="circle": return len(s)==5 and all(isinstance(v,(int,float)) for v in s[1:4]) and s[4] in PAL
        if k=="rect": return len(s)==6 and all(isinstance(v,(int,float)) for v in s[1:5]) and s[5] in PAL
        if k=="poly": return len(s)==3 and len(s[1])>=3 and s[2] in PAL and all(len(p)==2 for p in s[1])
        if k=="line": return len(s)==4 and len(s[1])>=2 and s[3] in PAL and isinstance(s[2],(int,float))
    except Exception: return False
    return False

def check_drawings(D, only=THINGS):
    out=[]
    for n in only:
        sh=D.get(n)
        if not isinstance(sh,list) or not sh: out.append((n,"no drawing at all","parse")); continue
        bad=[s for s in sh if not valid_shape(s)]
        if bad: out.append((n,f"{len(bad)} shape(s) not in the form or colour not in the list, e.g. {json.dumps(bad[0])[:80]}","form"))
        sh=[s for s in sh if valid_shape(s)]
        if len(sh)<4: out.append((n,f"only {len(sh)} usable shapes, least 4","thin"))
        if not sh: continue
        B=bbox(sh); W=max(b[2] for b in B)-min(b[0] for b in B); H=max(b[3] for b in B)-min(b[1] for b in B)
        if not 60<=max(W,H)<=115: out.append((n,f"larger side is {max(W,H):.0f}, must be 60 to 115","size"))
        seen_={0}; todo=[0]
        while todo:
            i=todo.pop()
            for j,b in enumerate(B):
                a=B[i]
                if j not in seen_ and a[0]<=b[2]+1 and b[0]<=a[2]+1 and a[1]<=b[3]+1 and b[1]<=a[3]+1: seen_.add(j); todo.append(j)
        if len(seen_)<len(B): out.append((n,f"{len(B)-len(seen_)} shape(s) do not touch the rest","loose"))
        need={"guard_blue":"blue","guard_green":"green"}.get(n)
        if need and not any(s[-1] in (need,"darkblue" if need=="blue" else need) for s in sh): out.append((n,f"has no {need} paint","colour"))
    return out

def mins(s):
    h,m=map(int,str(s).split(":")); return ((h-23)%24)*60+m
def interp(keys,t):
    if t<=keys[0][0]: return keys[0][1:]
    for a,b in zip(keys,keys[1:]):
        if a[0]<=t<=b[0]:
            f=(t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 1
            return [p+(q-p)*f for p,q in zip(a[1:],b[1:])]
    return keys[-1][1:]

def compile_free(J, F):
    """file of (a)/(c) -> scene; raises on what cannot be read"""
    S={"drawings":F.get("drawings",{}), "pos":{}, "hold":[], "view":[], "clock":[]}
    for n in ACTORS:
        k=sorted([[float(a),float(b),float(c)] for a,b,c in F["paths"][n]], key=lambda r:r[0])
        S["pos"][n]=[tuple(interp(k,t)) for t in T]
    pk=sorted([(float(a),str(b)) for a,b in F["painting"]])
    for t in T:
        h="wall"
        for a,b in pk:
            if a<=t+1e-6: h=b
        S["hold"].append(h)
    vk=sorted([[float(x) for x in r] for r in F["view"]])
    cur=vk[0][1:]; keys=[[0]+cur]
    for r in vk[1:]:
        now=interp(keys,r[0]); keys=[k for k in keys if k[0]<r[0]]+[[r[0]]+list(now),[r[0]+1.0]+r[1:]]
    S["view"]=[tuple(interp(keys,t)) for t in T]
    ck=sorted([[float(a),mins(b)] for a,b in F["clock"]])
    S["clock"]=[interp(ck,t)[0] for t in T]
    return S

def painting_at(J,S,i):
    h=S["hold"][i]
    if h in ACTORS:
        x,y=S["pos"][h][i]; return (x+22,y+6)
    return J.wall

def checks(J,S):
    """-> list of (second, thing, text, kind); one per unbroken run"""
    F=[]
    def runs(flags, thing, text, kind):
        i=0
        while i<len(flags):
            if flags[i]:
                j=i
                while j<len(flags) and flags[j]: j+=1
                F.append((round(T[i],1),thing,text(i,j) if callable(text) else text,kind)); i=j
            else: i+=1
    F+=[(0,a,b,c) for a,b,c in check_drawings(S["drawings"])]
    P=S["pos"]
    def crossing(a,b):
        for vert,vals in ((True,(40,540,1040)),(False,(300,700,1100,1500))):
            i=0 if vert else 1
            for w in vals:
                if (a[i]-w)*(b[i]-w)<0 or (b[i]==w and a[i]!=w):
                    f=(w-a[i])/(b[i]-a[i]); q=a[1-i]+(b[1-i]-a[1-i])*f
                    if not vert and q<40 or not vert and q>1040: continue
                    if vert and (q<300 or q>1500): continue
                    if not any((d[2]=='v')==vert and d[i]==w and abs(d[1-i]-q)<=DOORHALF for d in DOORS): return (w,q,vert)
    for n in ACTORS:
        bad=[None]+[crossing(P[n][i-1],P[n][i]) for i in range(1,N)]
        runs([b is not None for b in bad], n, lambda i,j: f"goes through a wall at {'x' if bad[i][2] else 'y'}={bad[i][0]}, {'y' if bad[i][2] else 'x'}={bad[i][1]:.0f} where there is no door", "wall")
        runs([not (40<=x<=1040 and 300<=y<=1620) for x,y in P[n]], n, "is outside the museum ground (x 40..1040, y 300..1620)", "outside")
        runs([i>0 and math.dist(P[n][i-1],P[n][i])>30.5 for i in range(N)], n, "moves faster than 300 px a second", "speed")
    runs([seen(*P["thief"][i],T[i]) for i in range(N)], "thief", lambda i,j: f"is inside a camera cone in the {room_of(*P['thief'][i])} from {T[i]:.1f} to {T[j-1]:.1f} s", "cone")
    for a in range(5):
        for b in range(a+1,5):
            m,n=ACTORS[a],ACTORS[b]
            runs([math.dist(P[m][i],P[n][i])<50 and not ({m,n}=={"thief","lookout"} and 53<=T[i]<=57.5) for i in range(N)], m, f"and {n} are in one place (centres under 50 px)", "one place")
    # painting
    for i in range(1,N):
        a,b=S["hold"][i-1],S["hold"][i]
        if a!=b:
            if b=="wall": F.append((round(T[i],1),"painting","goes back to the wall","painting"))
            elif b not in ACTORS: F.append((round(T[i],1),"painting",f"held by unknown '{b}'","painting"))
            else:
                src=J.wall if a=="wall" else P[a][i]
                d=math.dist(src,P[b][i])
                if d>90: F.append((round(T[i],1),"painting",f"jumps {d:.0f} px to {b}; taker must be within 90 px","painting"))
    c=S["clock"]
    runs([i>0 and c[i]<c[i-1]-1e-6 for i in range(N)], "clock","runs backwards","clock")
    runs([T[i]<18 and c[i]>=30 for i in range(N)],"clock","shows 23:30 or later before the voice says it (18.0 s)","clock early")
    runs([T[i]<33 and c[i]>=60 for i in range(N)],"clock","shows 00:00 or later before the voice says it (33.0 s)","clock early")
    for i,t,txt in ((0,0,"must show 23:00 at 0 s"),(200,20,"must show 23:30 or later at 20 s"),(350,35,"must show 00:00 or later at 35 s")):
        if (i==0 and c[0]>0.5) or (i==200 and c[i]<30) or (i==350 and c[i]<60): F.append((t,"clock",txt,"clock"))
    # acts
    def at(n,t): return P[n][round(t/DT)]
    def walked(n,a,b): return sum(math.dist(P[n][i-1],P[n][i]) for i in range(round(a/DT)+1,round(b/DT)+1))
    def rm(n,t): return room_of(*at(n,t))
    def anyroom(n,r,a,b): return any(room_of(*P[n][i])==r for i in range(round(a/DT),round(b/DT)+1))
    def need(line,ok,text):
        if not ok: F.append((J.lines[line-1][0],f"line {line}",text,"act"))
    home=J.home
    need(1,walked("guard_blue",0,4.5)>=60 and walked("guard_green",0,4.5)>=60,"both guards must walk at least 60 px between 0 and 4.5 s")
    need(2,rm("guard_blue",4.5)=="office" and rm("guard_blue",9)=="library","blue guard must be in the office at 4.5 s and in the library at 9.0 s")
    need(3,rm("guard_green",9.5)=="sculpture" and rm("guard_green",13.5)=="sculpture","green guard must be in the sculpture room from 9.5 to 13.5 s")
    d=at("lookout",18)
    need(4,math.dist(d,(790,1550))<=130 and d[1]>1500 and walked("lookout",13.5,18)>=60,"lookout must walk 60 px or more in 13.5-18 s and stand outside the front door at 18 s (within 130 of x=790,y=1550, y over 1500)")
    need(5,rm("thief",18)=="outside" and rm("thief",23)=="entrance","thief must be outside at 18 s and in the entrance at 23 s")
    need(6,rm("thief",23)=="entrance" and rm("thief",28)=="sculpture","thief must be in the entrance at 23 s and in the sculpture room at 28 s")
    need(7,rm("cat",28)=="archive" and rm("cat",33)!="archive","cat must be in the archive at 28 s and out of it at 33 s")
    need(8,rm("thief",33)!=home and math.dist(at("thief",38),J.wall)<=90,f"thief must not yet be in the {home} at 33 s and be within 90 px of the painting {J.wall} at 38 s")
    took=next((T[i] for i in range(N) if S["hold"][i]=="thief"),None)
    need(9,took is not None and 38<=took<=43,"the painting must pass to the thief between 38 and 43 s")
    need(10,walked("guard_blue",43,48)>=100,"blue guard must walk at least 100 px between 43 and 48 s")
    need(11,walked("thief",48,53)>=300 and S["hold"][480]=="thief" and S["hold"][530]=="thief" and rm("thief",53)!=rm("thief",48),"thief must hold the painting from 48 to 53 s, walk at least 300 px and end in another room")
    lk=next((T[i] for i in range(N) if S["hold"][i]=="lookout"),None)
    need(12,lk is not None and 53<=lk<=57,"the painting must pass to the lookout between 53 and 57 s")
    need(13,anyroom("guard_blue",home,57,60) or anyroom("guard_green",home,57,60),f"a guard must be in the {home} (where the frame is) between 57 and 60 s")
    still=[all(walked(n,max(0,T[i]-0.1),T[i])<0.5 for n in ACTORS) for i in range(N)]
    runs([all(still[max(0,i-40):i+1]) and i>=40 for i in range(N)],"all","nobody has moved for more than 4 s","dead")
    # camera
    D=S["drawings"]
    for k,(who,wmax) in J.shows().items():
        a,b,_=J.lines[k-1]
        for n in who:
            sh=[s for s in D.get(n,[]) if valid_shape(s)]
            B=bbox(sh) or [(-40,-40,40,40)]
            ext=max(max(q[2] for q in B)-min(q[0] for q in B),max(q[3] for q in B)-min(q[1] for q in B))
            why=None
            for i in range(round((a+1.0)/DT),min(N,round(b/DT))):
                cx,cy,w=S["view"][i]; p=(J.wall if k==13 else painting_at(J,S,i)) if n=="painting" else P[n][i]
                sc=1080/max(w,1); sx=(p[0]-cx)*sc+540; sy=(p[1]-cy)*sc+960; r=ext*sc/2
                if not (r-8<=sx<=1088-r and 220+r-8<=sy<=1650-r+8): why=f"{n} is not wholly in the picture at {T[i]:.1f} s (screen x={sx:.0f}, y={sy:.0f}; must be x 0..1080, y 220..1650)"; break
                if w>wmax+1: why=f"view is {w:.0f} wide at {T[i]:.1f} s, at most {wmax}"; break
                if ext*sc<70: why=f"{n} is only {ext*sc:.0f} px on screen, least 70"; break
            if why: F.append((a,f"line {k}",why,"camera"))
    runs([not (400<=S['view'][i][2]<=1300) for i in range(N)],"view","width must be 400 to 1300","camera")
    return F

def say(F,most=30):
    out=[f"- at {t} s, {thing}: {text}" for t,thing,text,k in F[:most]]
    if len(F)>most: out.append(f"- and {len(F)-most} more of the same kinds")
    return "\n".join(out)
def load(path):
    s=open(path,encoding="utf-8-sig").read(); a=s.find("{"); b=s.rfind("}")
    return json.loads(s[a:b+1])

def draw(J,S,t):
    from PIL import Image, ImageDraw, ImageFont
    i=min(N-1,round(t/DT)); cx,cy,w=S["view"][i]; sc=1080/w
    im=Image.new("RGB",(1080,1920),"#1b2233"); g=ImageDraw.Draw(im,"RGBA")
    X=lambda x:(x-cx)*sc+540; Y=lambda y:(y-cy)*sc+960
    font=lambda n:ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",max(8,int(n)))
    for n,(a,b,c,d) in ROOMS.items():
        g.rectangle([X(a),Y(b),X(c),Y(d)],fill=FLOOR)
        g.text(((X(a)+X(c))/2,Y(d)-28*sc),n.upper(),font=font(24*sc),fill="#8a8270",anchor="mm")
    for c in CAMS:
        ang=cam_angle(c,t); x,y=c["p"]
        pts=[(X(x),Y(y))]
        for k in range(9):
            r=math.radians(ang-HALF+k*HALF/4); d=RANGE
            px,py=x+d*math.cos(r),y+d*math.sin(r); R=ROOMS[c["room"]]
            pts.append((X(min(max(px,R[0]),R[2])),Y(min(max(py,R[1]),R[3]))))
        g.polygon(pts,fill=(214,69,63,60))
        g.ellipse([X(x)-11*sc,Y(y)-11*sc,X(x)+11*sc,Y(y)+11*sc],fill="#3a3550")
    W=int(12*sc)
    for x in (40,540,1040): g.line([X(x),Y(300),X(x),Y(1500)],fill="#3a3550",width=W)
    for y in (300,700,1100,1500): g.line([X(40),Y(y),X(1040),Y(y)],fill="#3a3550",width=W)
    for x,y,o,_,_2 in DOORS:
        e=[X(x-55),Y(y)-W,X(x+55),Y(y)+W] if o=='h' else [X(x)-W,Y(y-55),X(x)+W,Y(y+55)]
        g.rectangle(e,fill=FLOOR if y<1500 else "#5a5340")
    def put(n,x,y,k=1.0):
        for s in S["drawings"].get(n,[]):
            if not valid_shape(s): continue
            col=PAL[s[-1]]; P=lambda a,b:(X(x+a*k),Y(y+b*k))
            if s[0]=="circle": g.ellipse([*P(s[1]-s[3],s[2]-s[3]),*P(s[1]+s[3],s[2]+s[3])],fill=col)
            elif s[0]=="rect" and s[3]>0 and s[4]>0: g.rectangle([*P(s[1],s[2]),*P(s[1]+s[3],s[2]+s[4])],fill=col)
            elif s[0]=="poly": g.polygon([P(*p) for p in s[1]],fill=col)
            elif s[0]=="line": g.line([P(*p) for p in s[1]],fill=col,width=max(1,int(s[2]*k*sc)),joint="curve")
    if S["hold"][i]!="wall":
        x,y=J.wall; g.rectangle([X(x-40),Y(y-32),X(x+40),Y(y+32)],outline="#8a5a33",width=max(2,int(7*sc)))
    else: put("painting",*J.wall)
    for n in sorted(ACTORS,key=lambda n:S["pos"][n][i][1]): put(n,*S["pos"][n][i])
    if S["hold"][i]!="wall": put("painting",*painting_at(J,S,i),k=0.55)
    m=int(S["clock"][i])+23*60
    g.rounded_rectangle([370,60,710,190],24,fill="#111522"); g.text((540,125),f"{(m//60)%24:02d}:{m%60:02d}",font=font(86),fill="#f2cf3d",anchor="mm")
    line=next((l for a,b,l in J.lines if a<=t<b),J.lines[-1][2])
    rows=[""]
    for word in line.split():
        if len(rows[-1])+len(word)>30: rows.append("")
        rows[-1]=(rows[-1]+" "+word).strip()
    g.rounded_rectangle([50,1670,1030,1680+66*len(rows)+10],20,fill=(10,12,20,225))
    for k,r in enumerate(rows): g.text((540,1715+66*k),r,font=font(50),fill="#ffffff",anchor="mm")
    return im
