# where ten true-size copies of Bir Tawil lie best inside the triangle (grid + hill climb); prints their middles
import numpy as np, json
class Path:
    def __init__(s,v): s.v=np.asarray(v,float)
    def contains_points(s,P):
        x,y=P[:,0],P[:,1]; c=np.zeros(len(P),bool)
        for a,b in zip(s.v,np.roll(s.v,-1,0)):
            if a[1]==b[1]: continue
            c^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
        return c
F=json.load(open('../facts.json'))
BT=np.array(F['bir_tawil_corners_clockwise']); c0=np.array([33.65,21.89])
line=F['line_1902_west_to_coast']; coast=F['hala_ib_coast_north_to_south_rough']
tri=line[line.index([34.0799,22.0]):]+coast[1:]
X,Y=np.meshgrid(np.arange(34,37,.012),np.arange(21.95,23.2,.008)); P=np.c_[X.ravel(),Y.ravel()]
T=Path(tri).contains_points(P); base=Path(BT-c0); off=P
def cover(C):
    n=np.zeros(len(P),int)
    for c in C: n+=base.contains_points(P-c)
    return n
def score(C):
    n=cover(C); return ((n>0)&T).sum()-.9*((n>0)&~T).sum()-.6*np.maximum(n-1,0).sum()
rng=np.random.default_rng(3); best=None
C=np.array([[34.7,22.16],[35.6,22.16],[36.2,22.16],[34.9,22.44],[35.8,22.44],[35.3,22.3],[35.2,22.72],[35.75,22.72],[35.5,22.9],[35.9,22.58]])
s=score(C)
for k in range(2600):
    D=C.copy(); i=rng.integers(10); D[i]+=rng.normal(0,[.12,.07] if k<1800 else [.03,.02]); t=score(D)
    if t>s: C,s=D,t
n=cover(C); print('inside',((n>0)&T).sum()/T.sum(),'outside',((n>0)&~T).sum()/(n>0).sum())
C=C[np.argsort(C[:,0])]; print(json.dumps([[round(float(a),3),round(float(b),3)] for a,b in C]))
