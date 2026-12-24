import json,sys
L=json.load(open(sys.argv[2],encoding="utf-8"))
R=json.load(open(sys.argv[1],encoding="utf-8"))   # list of reports, one per 0.1 s
F=[]
def f(t,s): F.append((round(t,1),s))
def at(t): return R[min(int(round(t*10)),len(R)-1)]
watered=False; prevfire=None
for i,r in enumerate(R):
    t=i/10
    try:
        b=r["boxes"]; cw=r["crew"]
        for n,v in b.items():
            if len(v)!=4 or any(x is None or x!=x for x in v): f(t,"bad box "+n)
        P=[(n,b[n]) for n in ("R1","R2","Y1","Y2","C") if n in b]
        for a in range(len(P)):
            for c in range(a+1,len(P)):
                (n,p),(m,q)=P[a],P[c]
                ox=max(0,min(p[0]+p[2],q[0]+q[2])-max(p[0],q[0])); oy=max(0,min(p[1]+p[3],q[1]+q[3])-max(p[1],q[1]))
                mn=min(p[2]*p[3],q[2]*q[3])
                if mn>0 and ox*oy/mn>0.35: f(t,"overlap %s %s"%(n,m))
        if "truck1" in b and "truck2" in b:
            p,q=b["truck1"],b["truck2"]
            if min(p[0]+p[2],q[0]+q[2])-max(p[0],q[0])>5 and min(p[1]+p[3],q[1]+q[3])-max(p[1],q[1])>5: f(t,"trucks overlap")
        if r["lamp"] and t<9: f(t,"lamp before 9")
        if "fire" in b and t<18: f(t,"fire shown before 18")
        if r["water"] and not r["hose"]: f(t,"water without hose")
        if prevfire is not None and r["fire"]<prevfire-1e-6 and not watered: f(t,"fire shrinks before water")
        watered=watered or r["water"]; prevfire=r["fire"]
        if t<56 and r["clock"]>="23" : f(t,"clock too late "+r["clock"])
        if any(v=="roof" for k,v in cw.items() if k!="C"): f(t,"not the chief on the roof")
    except Exception as e: f(t,"report broken: %r"%e)
if at(0)["clock"]!="21:00": f(0,"clock does not start 21:00")
if at(55)["fire"]!=0: f(55,"fire not out")
for n,s,e,text,need in L:
    changed=len({json.dumps(at(s+k/10),sort_keys=True) for k in range(int((e-s)*10))})>1
    if not changed: f(s,"line %d: nothing changes"%n)
    bad={}
    for k in range(int((s+e)/2*10),int(e*10)):
        b=R[k].get("boxes",{}); big=False
        for x in need:
            v=b.get(x)
            if not v: bad[x+" not visible"]=k/10; continue
            if v[0]<-4 or v[1]<-4 or v[0]+v[2]>1084 or v[1]+v[3]>1754: bad[x+" cut by the frame"]=k/10
            lim=150 if x in ("R1","R2","Y1","Y2","C","cat") else 220
            if max(v[2],v[3])>=lim: big=True
        if not big: bad["spoken thing too small"]=k/10
    for k,v in bad.items(): f(v,"line %d: %s"%(n,k))
    c=at(e-0.1)["crew"]
    want={1:lambda:all(not v.startswith("truck") for v in c.values()),6:lambda:all(v.startswith("truck") for v in c.values()),
      8:lambda:c["Y1"]=="hydrant",9:lambda:c["R1"]=="front" and c["R2"]=="front",11:lambda:c["C"] in("roof","front"),
      13:lambda:all(v in("station","upstairs","truck1","truck2") for v in c.values())}.get(n)
    if want and not want(): f(e-0.1,"line %d: crew wrong %s"%(n,c))
if not any(at(46.5+k/10)["crew"]["C"]=="roof" for k in range(55)): f(46.5,"line 11: the chief never on the roof")
kinds={}
for t,s in F: kinds.setdefault(s,[]).append(t)
for s,ts in kinds.items(): print("%s | first %.1f s, %d times"%(s,ts[0],len(ts)))
print("TOTAL kinds",len(kinds))
