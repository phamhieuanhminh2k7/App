# form, checks, drawing for job 2 (comic). Panel space 1000x1400, floor y=1250.
import json, math, re
PARTS = ["cat_body","face_wait","face_try","face_fail","face_sad","fridge_closed","fridge_open","milk"]
BEATS = ["wait","try","fail","sad"]
FONT, FLOOR = 46, 1250

def load(text):
    t = text.strip(); a = t.find("{"); b = t.rfind("}")
    return json.loads(t[a:b+1])

def pts(s):
    k = s["type"]; w = s.get("width", 0) if s.get("stroke") else 0
    if k == "circle": x0,y0,x1,y1 = s["cx"]-s["r"], s["cy"]-s["r"], s["cx"]+s["r"], s["cy"]+s["r"]
    elif k == "ellipse": x0,y0,x1,y1 = s["cx"]-s["rx"], s["cy"]-s["ry"], s["cx"]+s["rx"], s["cy"]+s["ry"]
    elif k == "rect": x0,y0,x1,y1 = s["x"], s["y"], s["x"]+s["w"], s["y"]+s["h"]
    elif k in ("polygon","line"): xs=[p[0] for p in s["points"]]; ys=[p[1] for p in s["points"]]; x0,y0,x1,y1=min(xs),min(ys),max(xs),max(ys)
    else: raise ValueError("unknown shape type "+str(k))
    for v in (x0,y0,x1,y1):
        if not math.isfinite(v): raise ValueError("not a number")
    return (x0-w/2,y0-w/2,x1+w/2,y1+w/2)

def box(shapes):
    b=[pts(s) for s in shapes]
    return (min(x[0] for x in b),min(x[1] for x in b),max(x[2] for x in b),max(x[3] for x in b))
def place(b,x,y,s): return (x+b[0]*s, y+b[1]*s, x+b[2]*s, y+b[3]*s)
def area(b): return max(0,b[2]-b[0])*max(0,b[3]-b[1])
def inter(a,b): return (max(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),min(a[3],b[3]))

def stepv(lst, t, default):
    v=default
    for a in sorted(lst, key=lambda r:r[0]):
        if a[0]<=t+1e-9: v=a[1]
    return v
def catpos(c,t):
    keys=sorted([[0,c["x"],c["y"]]]+list(c.get("move") or []), key=lambda r:r[0])
    if t<=keys[0][0]: return keys[0][1],keys[0][2]
    for a,b in zip(keys,keys[1:]):
        if a[0]<=t<=b[0]:
            f=(t-a[0])/(b[0]-a[0]) if b[0]>a[0] else 1
            return a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f
    return keys[-1][1],keys[-1][2]

def bubble_size(text):
    words=text.split(); lines=[""]
    for w in words:
        if lines[-1] and len(lines[-1])+1+len(w)>16: lines.append(w)
        else: lines[-1]=(lines[-1]+" "+w).strip()
    W=min(960, max(len(l) for l in lines)*FONT*0.6+70); H=len(lines)*FONT*1.2+50
    return W,H,lines
def bubble_box(b):
    W,H,_=bubble_size(b["text"]); return (b["x"]-W/2,b["y"]-H/2,b["x"]+W/2,b["y"]+H/2)

def autoplace(d):
    """code places bubbles (way b): above the highest face of its time, inside the panel"""
    for p in d["panels"]:
        c=p["cat"]
        for b in p["bubbles"]:
            W,H,_=bubble_size(b["text"]); tops=[]; xs=[]
            t=b["start"]
            while t<=b["end"]+1e-9:
                x,y=catpos(c,t); f=stepv(c["face"],t,"wait")
                fb=place(box(d["parts"]["face_"+f]),x,y,c["scale"]); cb=place(box(d["parts"]["cat_body"]),x,y,c["scale"])
                tops.append(min(fb[1],cb[1])); xs.append(x); t+=0.1
            b["x"]=round(min(max(sum(xs)/len(xs),W/2+20),980-W/2)); b["y"]=round(max(min(tops)-H/2-40, H/2+30))

def check(d):
    out=[]
    def f(m): out.append(m)
    try:
        parts=d["parts"]; P=d["panels"]
        for n in PARTS:
            if n not in parts or not parts[n]: f(f"part {n} is missing or empty")
            else:
                box(parts[n])
                for s in parts[n]:
                    for k in ("fill","stroke"):
                        if s.get(k) not in (None,"none") and not re.fullmatch(r"#[0-9a-fA-F]{6}",s[k]): f(f"part {n}: colour {s[k]!r} is not #rrggbb")
        if out: return out
        if len(P)!=4: f(f"there are {len(P)} panels, not 4"); return out
        B={n:box(parts[n]) for n in PARTS}
        # parts
        least={"cat_body":7,"fridge_closed":4,"fridge_open":5,"milk":2,**{"face_"+x:4 for x in BEATS}}
        for n,k in least.items():
            if len(parts[n])<k: f(f"part {n} has {len(parts[n])} shapes, at least {k} needed")
        if sum(s["type"]=="polygon" for s in parts["cat_body"])<2: f("cat_body has fewer than 2 polygon ears")
        bigfill=max((s for s in parts["cat_body"] if s.get("fill") not in (None,"none")), key=lambda s:area(pts(s)))["fill"].lower()
        for x in BEATS:
            n="face_"+x; b=B[n]; cb=B["cat_body"]
            if sum(s["type"] in("circle","ellipse") for s in parts[n])<2: f(f"{n}: no two round eyes")
            if b[0]<cb[0]-10 or b[1]<cb[1]-10 or b[2]>cb[2]+10 or b[3]>cb[3]+10: f(f"{n} sticks out of cat_body (face box {[round(v) for v in b]}, body box {[round(v) for v in cb]})")
            if not any((s.get("fill") or "none").lower() not in ("none",bigfill) or (s.get("stroke") or "none").lower() not in("none",bigfill) for s in parts[n]): f(f"{n} is painted only in the body colour, invisible")
        if sum(P[i]["seconds"] for i in range(4))<19.8 or sum(p["seconds"] for p in P)>20.2: f(f"panel seconds add to {sum(p['seconds'] for p in P)}, must be 20")
        cs=[p["cat"]["scale"] for p in P]; fs=[p["fridge"]["scale"] for p in P]
        if max(cs)>min(cs)*1.1: f(f"the cat changes size between panels: scales {cs}")
        if max(fs)>min(fs)*1.1: f(f"the fridge changes size between panels: scales {fs}")
        nb=0
        for i,p in enumerate(P):
            N=f"panel {i+1}"; S=p["seconds"]; c=p["cat"]; fr=p["fridge"]; mk=p.get("milk"); bg=p["background"].lower()
            if not 3<=S<=8: f(f"{N}: {S} s, must be 3 to 8")
            faces=[r[1] for r in c["face"]]
            if BEATS[i] not in faces: f(f"{N}: the cat never has face '{BEATS[i]}'")
            used=["cat_body"]+["face_"+x for x in faces]
            for n in used+["fridge_closed"]:
                if any((s.get("fill") or "").lower()==bg for s in parts[n]) and area(B[n])>0 and all((s.get("fill") or "").lower()==bg for s in parts[n][:1]): f(f"{N}: {n} is painted in the background colour")
            if bigfill==bg: f(f"{N}: cat colour equals background")
            h=(B["cat_body"][3]-B["cat_body"][1])*c["scale"]; w=(B["cat_body"][2]-B["cat_body"][0])*c["scale"]
            if not 350<=h<=800 or w<180: f(f"{N}: cat is {w:.0f} wide {h:.0f} high, must be 180+ wide, 350 to 800 high")
            fh=(B["fridge_closed"][3]-B["fridge_closed"][1])*fr["scale"]; fw=(B["fridge_closed"][2]-B["fridge_closed"][0])*fr["scale"]
            if not 650<=fh<=1150 or fw<250: f(f"{N}: fridge is {fw:.0f} wide {fh:.0f} high, must be 250+ wide, 650 to 1150 high")
            if abs(fr["y"]-FLOOR)>10: f(f"{N}: fridge y {fr['y']}, floor is 1250")
            for t in (0,S):
                y=catpos(c,t)[1]
                if abs(y-FLOOR)>30: f(f"{N}: cat feet at y {y:.0f} at {t} s, floor is 1250")
            fb=place(B["fridge_closed"],fr["x"],fr["y"],fr["scale"])
            gaps=[]; outside=set(); hidden=0
            times=[round(k*0.1,1) for k in range(int(S*10)+1)]
            for t in times:
                x,y=catpos(c,t); cb=place(B["cat_body"],x,y,c["scale"])
                door=stepv(fr["door"],t,"closed"); d_b=place(B["fridge_"+door],fr["x"],fr["y"],fr["scale"])
                for nm,bb in (("cat",cb),("fridge",d_b)):
                    if bb[0]<-5 or bb[1]<-5 or bb[2]>1005 or bb[3]>1405: outside.add(f"{nm} leaves the panel at {t} s (box {[round(v) for v in bb]})")
                gaps.append(max(fb[0]-cb[2], cb[0]-fb[2]))
                hidden=max(hidden, area(inter(cb,fb))/area(cb))
                if i<3 and door!="closed": outside.add(f"the fridge door is open in this panel; it stays closed until panel 4")
            for o in sorted(outside)[:2]: f(f"{N}: {o}")
            if hidden>0.35: f(f"{N}: the cat overlaps the fridge by {hidden*100:.0f}% of itself, at most 35%")
            if i==1 and min(gaps)>30: f(f"{N}: the cat never reaches the fridge (nearest gap {min(gaps):.0f}); trying to open means touching it")
            if i==1 and len({tuple(map(round,catpos(c,t))) for t in times})<3: f(f"{N}: the cat does not move while trying")
            if i<3 and mk: f(f"{N}: milk is shown before panel 4")
            if i==3:
                sadat=min([r[0] for r in c["face"] if r[1]=="sad"] or [99])
                op=[r[0] for r in fr["door"] if r[1]=="open"]
                if not op: f(f"{N}: the fridge never opens")
                elif op[0]<sadat+1: f(f"{N}: fridge opens at {op[0]} s, must be 1 s or more after the sad face starts ({sadat} s)")
                if not mk: f(f"{N}: no milk")
                else:
                    if mk["appears"]<sadat+1 or mk["appears"]>S-1.5: f(f"{N}: milk appears at {mk['appears']} s, must be 1 s after the sad face and 1.5 s before the end")
                    mb=place(B["milk"],mk["x"],mk["y"],mk["scale"]); x,y=catpos(c,S); cb=place(B["cat_body"],x,y,c["scale"])
                    mh=mb[3]-mb[1]
                    if not 100<=mh<=350: f(f"{N}: milk is {mh:.0f} high, must be 100 to 350")
                    if mb[0]<0 or mb[2]>1000 or mb[1]<0 or mb[3]>1405: f(f"{N}: milk outside the panel")
                    if max(mb[0]-cb[2], cb[0]-mb[2])>150: f(f"{N}: the milk ends far from the cat (gap {max(mb[0]-cb[2], cb[0]-mb[2]):.0f}, at most 150): the cat must get it")
            # dead time
            ev=sorted({0,S}|{r[0] for r in c["face"]+fr["door"]}|({mk["appears"]} if mk else set())|{b["start"] for b in p["bubbles"]}|{b["end"] for b in p["bubbles"]}|{r[0] for r in c.get("move") or []})
            prev=None
            for a,bb in zip(ev,ev[1:]):
                moving=catpos(c,a)!=catpos(c,(a+bb)/2) or catpos(c,(a+bb)/2)!=catpos(c,bb)
                if bb-a>3.01 and not moving: f(f"{N}: nothing changes from {a} to {bb} s (at most 3 s)")
            if not 1<=len(p["bubbles"])<=2: f(f"{N}: {len(p['bubbles'])} speech bubbles, must be 1 or 2")
            last=-1
            for b in sorted(p["bubbles"],key=lambda b:b["start"]):
                nb+=1; words=len(b["text"].split()); need=round(max(1.5,0.4*words+0.6),1); T=b["text"]
                if words>6 or len(T)>32 or words<1: f(f"{N}: bubble '{T}' must be 1 to 6 words, at most 32 letters")
                if b["end"]-b["start"]<need-0.01: f(f"{N}: bubble '{T}' shows {b['end']-b['start']:.1f} s, needs {need}")
                if b["start"]<0 or b["end"]>S+0.01: f(f"{N}: bubble '{T}' is outside the panel's time 0 to {S}")
                if b["start"]<last-0.01: f(f"{N}: two bubbles at the same time")
                last=b["end"]
                bb_=bubble_box(b)
                if bb_[0]<0 or bb_[2]>1000 or bb_[1]<0 or bb_[3]>1400: f(f"{N}: bubble '{T}' is partly outside the panel (box {[round(v) for v in bb_]})")
                worst=0; t=b["start"]
                while t<=min(b["end"],S)+1e-9:
                    x,y=catpos(c,t); fbx=place(B["face_"+stepv(c["face"],t,"wait")],x,y,c["scale"])
                    worst=max(worst, area(inter(bb_,fbx))/max(1,area(fbx))); t+=0.1
                if worst>0: f(f"{N}: bubble '{T}' covers the cat's face (bubble box {[round(v) for v in bb_]}, face box {[round(v) for v in fbx]})")
        if nb<4: f(f"only {nb} bubbles in all")
    except Exception as e:
        out.append(f"the file cannot be read by the code: {type(e).__name__} {e}")
    return list(dict.fromkeys(out))

def esc(s): return s.replace("&","&amp;").replace("<","&lt;")
def shape(s):
    a=f'fill="{s.get("fill") or "none"}" stroke="{s.get("stroke") or "none"}" stroke-width="{s.get("width",0)}" stroke-linejoin="round" stroke-linecap="round"'
    k=s["type"]
    if k=="circle": return f'<circle cx="{s["cx"]}" cy="{s["cy"]}" r="{s["r"]}" {a}/>'
    if k=="ellipse": return f'<ellipse cx="{s["cx"]}" cy="{s["cy"]}" rx="{s["rx"]}" ry="{s["ry"]}" {a}/>'
    if k=="rect": return f'<rect x="{s["x"]}" y="{s["y"]}" width="{s["w"]}" height="{s["h"]}" rx="{s.get("r",0)}" {a}/>'
    p=" ".join(f"{x},{y}" for x,y in s["points"])
    return f'<{"polygon" if k=="polygon" else "polyline"} points="{p}" {a}/>'
def group(d,n,x,y,s): return f'<g transform="translate({x},{y}) scale({s})">'+"".join(shape(q) for q in d["parts"][n])+"</g>"

def frame(d,T,uid=""):
    """-> svg of the 1080x1920 frame at second T; camera slides 0.6 s into each panel"""
    starts=[0]
    for p in d["panels"]: starts.append(starts[-1]+p["seconds"])
    i=max(k for k in range(4) if starts[k]<=T+1e-9)
    cam=i
    if i>0 and T-starts[i]<0.6: u=(T-starts[i])/0.6; cam=i-1+u*u*(3-2*u)
    g=[]
    for k,p in enumerate(d["panels"]):
        t=min(max(T-starts[k],0),p["seconds"]); c=p["cat"]; fr=p["fridge"]; mk=p.get("milk")
        x,y=catpos(c,t); top=(k-cam)*1500
        s=f'<g transform="translate(0,{top})"><clipPath id="c{uid}{k}"><rect width="1000" height="1400"/></clipPath><g clip-path="url(#c{uid}{k})"><rect width="1000" height="1400" fill="{p["background"]}"/><line x1="0" y1="1250" x2="1000" y2="1250" stroke="#00000055" stroke-width="8"/>'
        s+=group(d,"fridge_"+stepv(fr["door"],t,"closed"),fr["x"],fr["y"],fr["scale"])
        s+=group(d,"cat_body",x,y,c["scale"])+group(d,"face_"+stepv(c["face"],t,"wait"),x,y,c["scale"])
        if mk and t>=mk["appears"]: s+=group(d,"milk",mk["x"],mk["y"],mk["scale"])
        for b in p["bubbles"]:
            if b["start"]<=t<=b["end"]:
                W,H,lines=bubble_size(b["text"]); b0=bubble_box(b)
                hy=place(box(d["parts"]["face_"+stepv(c["face"],t,"wait")]),x,y,c["scale"])
                s+=f'<polygon points="{b["x"]-25},{b0[3]-4} {b["x"]+25},{b0[3]-4} {(b["x"]+x)/2},{max(b0[3]+10,min(hy[1]-10,b0[3]+60))}" fill="#ffffff" stroke="#111" stroke-width="5"/><rect x="{b0[0]}" y="{b0[1]}" width="{W}" height="{H}" rx="36" fill="#ffffff" stroke="#111111" stroke-width="6"/>'
                for j,l in enumerate(lines): s+=f'<text x="{b["x"]}" y="{b0[1]+25+FONT*(0.95+1.2*j)}" font-family="Comic Sans MS" font-size="{FONT}" text-anchor="middle" fill="#111111">{esc(l)}</text>'
        s+='</g><rect width="1000" height="1400" fill="none" stroke="#111111" stroke-width="14"/></g>'
        g.append(s)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1920"><rect width="1080" height="1920" fill="#f4efe2"/><g transform="translate(40,260)">{"".join(g)}</g></svg>'
