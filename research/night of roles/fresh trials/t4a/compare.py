import sys, json, copy, numpy as np
sys.path.insert(0,"tools"); sys.path.insert(0,"engine"); sys.path.insert(0,"research/night of roles/fresh trials/t4a/code")
import safe, kin, stage, flow
from PIL import Image, ImageDraw
T="research/night of roles/fresh trials/t4a/"
def rows(v):
    """every frame as rows of what is on screen"""
    stage._T.clear(); F=kin.Film(T+f"code/runs/{v}/score.json"); tr=stage.track(T+f"code/runs/{v}/track.json"); kit=kin.Kit(F.look,.25); out=[]
    for f in range(F.frames):
        i=max(k for k,x in enumerate(F.screens) if x.t0<=f or k==0); x=F.screens[i]
        k,tx,base,s,pos=tr.layout(f); w,h=tr.m.size(k)
        r={"ground":tr.ground[f],"label":tr.label[f],"knobs":tuple(round(float(k[n]),2) for n in sorted(k)),"thing":(tx,base,w*s,h*s),
           "beside":{n:(nx,tr.m.BESIDE[n]["size"][0]*s,p) for n,nx,p in pos},
           "squash":round(float(tr.squash[f]),3),
           "added":tuple((a["name"],) for a,_ in tr.added if a["from"]<=f<a["to"]),"words":{}}
        for n,t in enumerate(x.things):
            if t.kind!="word" or t.painted: continue
            z=F.state(t,f,kit)
            if z and z["alpha"]>.02: r["words"][f"{x.n}.{n}.{t.text}"]=(z["x"],z["y"],t.w*z["scale"]*z["sx"],t.h*z["scale"]*z["sy"],z["alpha"],str(t.colour))
        out.append(r)
    return F,out
def diff(a,b):
    """-> {field: [frames]}"""
    D={}
    def add(k,f): D.setdefault(k,[]).append(f)
    for f,(p,q) in enumerate(zip(a,b)):
        for k in ("ground","label","added"):
            if p[k]!=q[k]: add(k,f)
        if any(abs(u-v)>.03 for u,v in zip(p["knobs"],q["knobs"])): add("knobs",f)
        if abs(p["squash"]-q["squash"])>.012: add("motion",f)
        if any(abs(u-v)>5 for u,v in zip(p["thing"],q["thing"])): add("thing size/place",f)
        for n in set(p["beside"])|set(q["beside"]):
            u,v=p["beside"].get(n),q["beside"].get(n)
            if u is None or v is None or abs(u[2]-v[2])>.04 or abs(u[0]-v[0])>6 or abs(u[1]-v[1])>5: add("beside "+n,f)
        for n in set(p["words"])|set(q["words"]):
            u,v=p["words"].get(n),q["words"].get(n); word=n.split(".",2)[2]
            if u is None or v is None or u[5]!=v[5] or abs(u[4]-v[4])>.08 or any(abs(c-d)>5 for c,d in zip(u[:4],v[:4])): add("word "+word,f)
    return D
def span(l): 
    out=[]
    for f in l:
        if out and f<=out[-1][1]+2: out[-1][1]=f
        else: out.append([f,f])
    return [(a,b) for a,b in out]
def judge(old,new,allowed):
    """allowed: [(field-prefix, f0, f1)] -> (changed text, outside)"""
    Fa,a=rows(old); Fb,b=rows(new); D=diff(a,b); outside={}
    for k,fs in D.items():
        bad=[f for f in fs if not any(k.startswith(p) and f0<=f<=f1 for p,f0,f1 in allowed)]
        if bad: outside[k]=span(bad)
    return {k:span(v) for k,v in D.items()}, outside
def pic(v,f,sc=.3):
    stage._T.clear(); F=kin.Film(T+f"code/runs/{v}/score.json"); p=F.picture(f,sc,blur=False)
    return p if isinstance(p,Image.Image) else Image.fromarray(np.clip(p,0,255).astype(np.uint8))
def look(old,new,secs):
    """draw before and after at three seconds: share of pixels changed, and things newly crossing the edge"""
    out=[]
    for s in secs:
        f=min(829,round(s*30)); A=np.asarray(pic(old,f).convert("RGB"),float); B=np.asarray(pic(new,f).convert("RGB"),float)
        out.append((s, round(float((np.abs(A-B).sum(2)>30).mean()),4)))
    def edge(v,f):
        stage._T.clear(); _,r=rows_one(v,f); return r
    return out
def crossing(a,b,D):
    n=[]
    for f in range(len(a)):
        def out(r):
            s=set()
            x,base,w,h=r["thing"]
            if x-w/2<0 or x+w/2>1080 or base-h<0: s.add("thing")
            for k,(nx,bw,p) in r["beside"].items():
                if p>.9 and (nx-bw/2<0 or nx+bw/2>1080): s.add(k)
            for k,z in r["words"].items():
                if z[4]>.9 and (z[0]-z[2]/2<0 or z[0]+z[2]/2>1080): s.add(k)
            return s
        new=out(b[f])-out(a[f])
        if new: n.append((f,sorted(new)))
    return n
def stills(old,new,secs,file):
    ims=[]
    for s in secs:
        f=min(829,round(s*30))
        for v,tag in ((old,"before"),(new,"after")): ims.append((pic(v,f),f"{tag} {s:g} s"))
    w,h=ims[0][0].size; sheet=Image.new("RGB",(w*4+30,h+28),(120,120,120)); d=ImageDraw.Draw(sheet)
    for i,(im,t) in enumerate(ims):
        x=i*(w+6)+(12 if i>=2 else 0); sheet.paste(im,(x,28)); d.text((x+6,8),t,fill=(255,255,255))
    sheet.save(T+file)
