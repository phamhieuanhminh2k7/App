exec(open('research/night of roles/fresh trials/t4a/apply.py',encoding='utf-8').read())
def ch(p): p['seed_scale']=.625
build=_b.build("v0"); tr=stage.track(T+'code/runs/v0/track.json')
sp=span([f for f in range(tr.n) if tr.k['grow'][f]<3]); print("seed present", sp)
al=[(k,a,b+20) for a,b in sp for k in ('thing size/place','beside ')]
_,o=judge("v0","v1",al); print("outside after adding neighbours:",o)
