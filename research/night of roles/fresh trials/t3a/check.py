import sys, json, re, subprocess, collections
sys.path.insert(0,"engine"); import safe
F="research/night of roles/fresh trials/t3a"
def inside(p,poly):
    x,y=p; c=False
    for (a,b),(d,e) in zip(poly,poly[1:]+poly[:1]):
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
def lap(a,b): return min(a[2],b[2])-max(a[0],b[0])>2 and min(a[3],b[3])-max(a[1],b[1])>2
TEMP={"Aro":"12","Bex":"15","Cole":"18","Dun":"11"}
def faults(d):
    out=collections.OrderedDict()
    def add(k,t): out.setdefault(k,[]).append(t)
    fr=d["frames"]
    for e in d["errs"]: add("page error "+e[:80],0)
    if not fr: return {"nothing":[0]}
    prev=-1e9; first={}
    for f in fr:
        t=f["t"]; s=f["s"]; W=f["w"]; tw=s["towns"]; isl=s["island"]
        if set(tw)!=set(TEMP): add("towns missing",t); continue
        xs=[p[0] for p in isl]; ys=[p[1] for p in isl]
        if max(xs)-min(xs)<900 or max(ys)-min(ys)<1100: add("island too small",t)
        for n,v in tw.items():
            if not inside((v["x"],v["y"]),isl): add(f"{n} point off island",t)
        if not (min(tw,key=lambda n:tw[n]["y"])=="Aro" and max(tw,key=lambda n:tw[n]["y"])=="Cole" and max(tw,key=lambda n:tw[n]["x"])=="Bex" and min(tw,key=lambda n:tw[n]["x"])=="Dun"): add("town places wrong",t)
        fx=s["front_x"]
        if fx<prev-0.01: add("front goes back",t)
        prev=fx
        for n,v in tw.items():
            if v["icon"]=="rain" and fx<v["x"]-30: add(f"{n} rain before front",t)
            if v["icon"]!="rain" and fx>v["x"]+30: add(f"{n} sun after front",t)
            if v["icon"]=="rain": first.setdefault(n,t)
        for n,num in TEMP.items():
            nm=[w for w in W if w["s"].strip()==n]; tp=[w for w in W if w["s"].strip().rstrip("°C").rstrip("°")==num]
            if not nm: add(f"{n} name not shown",t)
            elif max(w["px"] for w in nm)<55: add(f"{n} name small",t)
            if not tp: add(f"{n} temp not shown",t); continue
            if max(w["px"] for w in tp)<70: add(f"{n} temp small",t)
            for w in tp:
                c=((w["b"][0]+w["b"][2])/2,(w["b"][1]+w["b"][3])/2)
                if min(tw,key=lambda m:(tw[m]["x"]-c[0])**2+(tw[m]["y"]-c[1])**2)!=n: add(f"{num} nearer another town",t)
        for w in W:
            b=w["b"]; dg=re.findall(r"\d+",w["s"])
            if any(x not in TEMP.values() for x in dg): add("other number "+w["s"],t)
            if b[0]<0 or b[1]<0 or b[2]>1080 or b[3]>1920: add("word cut "+w["s"],t)
            elif not all(inside(p,isl) for p in [(b[0],b[1]),(b[2],b[1]),(b[0],b[3]),(b[2],b[3])]): add("word off island "+w["s"],t)
        for i,a in enumerate(W):
            for b in W[i+1:]:
                if lap(a["b"],b["b"]) and not (a["s"]==b["s"] and abs(a["b"][0]-b["b"][0])<12 and abs(a["b"][1]-b["b"][1])<12): add(f"words overlap {a['s']}/{b['s']}",t)
    last=fr[-1]["s"]["towns"]
    if any(v["icon"]!="sun" for v in fr[0]["s"]["towns"].values()): add("not all sun at 0",0)
    if any(v["icon"]!="rain" for v in last.values()): add("not all rain at 20",20)
    if len(first)==4:
        if min(first,key=first.get)!="Dun" or max(first,key=first.get)!="Bex": add("order of rain wrong "+str(first),0)
        if first["Dun"]<1.5 or first["Bex"]>18: add("change timing "+str(first),0)
    h=[(f["t"],f["h"]) for f in fr if "h" in f]
    for i in range(len(h)-6):
        if len({x[1] for x in h[i:i+7]})==1: add("still 3 s",h[i][0]); break
    return out
def run(*a):
    with safe.heavy("fresh trial t3a: stills"):
        r=subprocess.run(["node",f"{F}/check.mjs",*a],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=400)
    if r.returncode: print(r.stderr[-900:])
    return r.returncode
if __name__=="__main__":
    page,js=sys.argv[1],sys.argv[2]
    if run(page,js)==0:
        f=faults(json.load(open(js,encoding="utf-8")))
        print("fault kinds:",len(f))
        for k,v in f.items(): print(f"  {k}: {len(v)} frames, {v[0]}..{v[-1]} s")
