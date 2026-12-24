from lib import *
T=[]
for n in range(1,6):
    for p in work(n)["pieces"]: T.append((f"{n}{p['id']}",p["id"],p["card"],read(H+"/"+p["file"])))
t=time.time(); F=piece_faults(T); print(len(T),"pieces",round(time.time()-t),"s",{k:sorted({x[0] for x in v}) for k,v in F.items() if v})
