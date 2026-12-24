exec(open('research/night of roles/fresh trials/t4a/apply.py',encoding='utf-8').read())
F=_b.build("v0"); st=[0]+[max(0,round(F.W[p["ids"][0]]["s"]*30)-2) for p in F.phrases()["phrases"][1:]]+[F.n]
a,b=st[5],st[6]; print("screen 6",a,b)
def ch5(p): p["phrases"][5].update(speed="snap", hit_on="leaves")
run('v4','v5',ch5,[("knobs",a,b+10),("motion",a,b+20),("thing size/place",a,b+20),("beside ",a,b+20)],[10.6,11.9,12.1],'note 5.png',[10.6,11.9])
# note 6: no dog. Nothing is written; the video stays
copyrun('v5','v6')
with safe.heavy("fresh trial t4a: stills"): stills('v5','v6',[16.5,15.5],'note 6.png')
def ch7(p): p["phrases"][5].update(act="-", calm=["breaks"])
run('v6','v7',ch7,[("word breaks",a,b)],[10.4,10.6,11.5],'note 7.png',[10.6,11.5])
