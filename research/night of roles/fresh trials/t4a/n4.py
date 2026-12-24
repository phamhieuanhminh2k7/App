exec(open('research/night of roles/fresh trials/t4a/apply.py',encoding='utf-8').read())
F=_b.build("v0"); st=[0]+[max(0,round(F.W[p["ids"][0]]["s"]*30)-2) for p in F.phrases()["phrases"][1:]]+[F.n]
a,b=st[9],st[10]
_,r=rows("v3")
words=[z for f in range(a,b) for z in r[f]["words"].values() if z[4]>.5]
x,base,w,h=r[620]["thing"]
with safe.heavy("fresh trial t4a: stills"): IM=np.asarray(pic("v3",620,1.0).convert("RGB"),float)
def gold(px,py):                                  # is the crown under the feet?
    q=IM[max(0,int(py)-4):int(py)+5,max(0,int(px)-4):int(px)+5]; return q.size and ((q[...,0]>150)&(q[...,1]>110)&(q[...,2]<150)).mean()>.6
best=None
for wf in (.15,.13,.12):
    bw=wf*w; bh=bw*.8
    for foot in range(int(base-h*1.05),int(base-h*.35),6):
        for cx in sorted(range(40,1040,6),key=lambda v:abs(v-x)):
            box=(cx-bw/2,foot-bh,cx+bw/2,foot+4)
            if box[0]<20 or box[2]>1060: continue
            if any(box[0]<z[0]+z[2]/2+2 and box[2]>z[0]-z[2]/2-2 and box[1]<z[1]+z[3]/2+2 and box[3]>z[1]-z[3]/2-2 for z in words): continue
            if gold(cx,foot+10): best=((cx-x)/w,(base-foot)/h,wf); break
        if best: break
    if best: break
print("tree box",[round(v) for v in (x,base,w,h)],"spot",best,"bird px",round(best[2]*w) if best else None)
assert best
def ch(p): p["added"]=[{"name":"little bird","drawing":"../../added/bird.py","from":a,"to":b,"dx":best[0],"dy":best[1],"w":best[2],"colour":"#6FB7FF","colour_name":"light blue"}]
run('v3','v4',ch,[("added",a,b)],[20.0,20.5,21.2],'note 4.png',[20.0,20.5])
