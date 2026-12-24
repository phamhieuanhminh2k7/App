import json,math,re,sys
ROOMS={'gallery':(140,300,590,700),'sculpture':(590,300,1040,700),'hall':(140,700,590,1100),'office':(590,700,1040,1100),
 'storage':(140,1100,590,1500),'lobby':(590,1100,1040,1500),'alley':(0,1100,140,1500)}
SPOTS={'painting':(365,340),'g_mid':(365,520),'g_side':(200,620),'g_east':(520,560),'s_mid':(815,500),'s_plinth':(960,380),
 'h_mid':(365,900),'h_west':(210,1000),'o_mid':(815,900),'o_desk':(960,780),'st_door':(200,1300),'st_mid':(365,1300),'st_crates':(250,1440),
 'l_mid':(815,1300),'l_desk':(960,1440),'a_top':(70,1160),'a_door':(70,1300),'a_van':(70,1440)}
DOORS={('gallery','sculpture'):(590,500),('gallery','hall'):(365,700),('sculpture','office'):(815,700),('hall','office'):(590,900),
 ('hall','storage'):(365,1100),('office','lobby'):(815,1100),('storage','lobby'):(590,1300),('storage','alley'):(140,1300)}
START={'guard1':'h_mid','guard2':'o_mid','thief':'a_van','lookout':'a_top','cat':'s_plinth'}
SPEED={'guard1':170,'guard2':170,'thief':180,'lookout':150,'cat':220}
CAMS={'c1':('gallery',150,310,(20,70)),'c2':('hall',580,710,(110,160)),'c3':('storage',580,1110,(110,160)),'c4':('lobby',1030,1110,(110,160))}
LINES=[(0.5,4.5,"At eleven, the museum is quiet, and two guards walk their rounds.",['guard1','guard2']),
(5,9,"Outside, by the loading door, a lookout waits in the alley.",['lookout']),
(9.5,14,"The thief slips in through the storage room.",['thief']),
(14.5,19,"Guard one leaves the hall for the office.",['guard1']),
(19.5,23.5,"The thief crosses the hall to the gallery.",['thief']),
(24,28,"At eleven twenty, the painting comes off the wall.",['thief']),
(28.5,32.5,"A cat wakes in the sculpture room and wanders in.",['cat']),
(33,37,"The thief freezes. The cat stares.",['thief','cat']),
(37.5,42,"Guard two is coming through the sculpture room.",['guard2']),
(42.5,46.5,"The thief runs back through the hall.",['thief']),
(47,51,"At the loading door, the painting changes hands.",['thief','lookout']),
(51.5,55.5,"At eleven forty, guard two finds the empty wall.",['guard2']),
(56,59.5,"Only the cat saw who did it.",['cat'])]
T=[round(i*0.1,1) for i in range(601)]
def room_at(p):
    for n,(a,b,c,d) in ROOMS.items():
        if a<p[0]<c and b<p[1]<d: return n
    return None   # in a doorway or on a wall
def spot_room(s): return room_at(SPOTS[s])
def path(a,b):
    ra,rb=spot_room(a),spot_room(b)
    q=[(ra,[])]; seen={ra}
    while q:
        r,ds=q.pop(0)
        if r==rb: return [SPOTS[a]]+ds+[SPOTS[b]]
        for (x,y),p in DOORS.items():
            for u,v in ((x,y),(y,x)):
                if u==r and v not in seen: seen.add(v); q.append((v,ds+[p]))
def plen(p): return sum(math.dist(p[i],p[i+1]) for i in range(len(p)-1))
def along(p,d):
    for i in range(len(p)-1):
        l=math.dist(p[i],p[i+1])
        if d<=l and l>0: return (p[i][0]+(p[i+1][0]-p[i][0])*d/l, p[i][1]+(p[i+1][1]-p[i][1])*d/l)
        d-=l
    return p[-1]
def num(v): return isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v)
def parse(text):
    text=re.sub(r'^\s*```\w*|```\s*$','',text.strip()).strip()
    return json.loads(text)
def words_of(s): return [w.strip('.,').lower() for w in s.split()]

def check(d, variant=None):
    lines=[list(l) for l in LINES]
    if variant=='storage': lines[10][2]='In the storage room, the painting changes hands.'
    F=[]   # (second, owner, thing, text)
    def f(t,o,th,msg): F.append((round(t,1),o,th,msg))
    OWN={'guard1':'guards','guard2':'guards','thief':'heist','lookout':'heist','cat':'cat'}
    if not isinstance(d,dict) or any(not isinstance(d.get(k),list) for k in ('moves','grab','view','words')):
        return [(0,'heist','file','keys moves, grab, view, words must all be lists')],None
    moves={w:[] for w in START}
    for r in d['moves']:
        if not (isinstance(r,dict) and r.get('who') in START and r.get('spot') in SPOTS and num(r.get('at')) and 0<=r['at']<=60):
            f(0,OWN.get(r.get('who') if isinstance(r,dict) else None,'heist'),'moves',f'bad row {r}'); continue
        moves[r['who']].append(r)
    walks={w:[] for w in START}
    for w,rows in moves.items():
        rows.sort(key=lambda r:r['at'])
        cur,free=START[w],0.0
        for r in rows:
            if r['spot']==cur: continue
            p=path(cur,r['spot']); dur=plen(p)/SPEED[w]; dep=r['at']-dur
            if dep<free-0.15:
                f(r['at'],OWN[w],w,f"cannot walk {cur}->{r['spot']} by second {r['at']}: earliest possible arrival is {free+dur:.1f}")
                dep=free
            dep=max(dep,0); arr=dep+dur
            walks[w].append((dep,arr,p,cur,r['spot'])); cur,free=r['spot'],arr
    def pos(w,t):
        cur=SPOTS[START[w]]
        for dep,arr,p,a,b in walks[w]:
            if t<dep: return cur,False
            if t<arr: return along(p,(t-dep)*SPEED[w]),True
            cur=p[-1]
        return cur,False
    P={w:[pos(w,t) for t in T] for w in START}
    I=lambda t:int(round(t*10))
    # painting
    carrier=None; take=give=None; cevents=[]
    for g in sorted([g for g in d['grab'] if isinstance(g,dict) and num(g.get('at'))],key=lambda g:g['at']):
        w,t=g.get('who'),g['at']
        if w not in START or not 0<=t<=60: f(0,'heist','grab',f'bad row {g}'); continue
        if g.get('act')=='take':
            if carrier: f(t,'heist','painting','taken while already carried'); continue
            if math.dist(P[w][I(t)][0],SPOTS['painting'])>5: f(t,'heist','painting',f'{w} takes it but is not standing at spot painting'); 
            carrier=w; take=(w,t); cevents.append((t,w))
        elif g.get('act')=='give':
            to=g.get('to')
            if to not in START or carrier!=w: f(t,'heist','painting',f'{w} gives it to {to} but does not hold it or "to" is wrong'); continue
            dist=math.dist(P[w][I(t)][0],P[to][I(t)][0])
            if dist>185: f(t,'heist','painting',f'{w} and {to} are {dist:.0f} apart when giving (max across one door)')
            carrier=to; give=(w,to,t); cevents.append((t,to))
        else: f(t,'heist','grab',f'unknown act {g}')
    # line acts
    def arrives(w,i,rooms=None,spots=None):
        a,b=lines[i][0],lines[i][1]
        for dep,arr,p,x,y in walks[w]:
            if a-0.05<=arr<=b+0.05 and ((rooms and spot_room(y) in rooms) or (spots and y in spots)): return True
        return False
    def moving(w,i): return sum(P[w][k][1] for k in range(I(lines[i][0]),I(lines[i][1])+1))/10
    def need(ok,i,w,msg):
        if not ok: f(lines[i][0],OWN[w],w,f"line {i+1} ({lines[i][0]}-{lines[i][1]}): {msg}")
    need(moving('guard1',0)>=1.5,0,'guard1','guard1 must be walking at least 1.5 s')
    need(moving('guard2',0)>=1.5,0,'guard2','guard2 must be walking at least 1.5 s')
    need(arrives('lookout',1,rooms=['alley']),1,'lookout','lookout must arrive at an alley spot')
    need(arrives('thief',2,rooms=['storage']),2,'thief','thief must arrive at a storage spot')
    need(arrives('guard1',3,rooms=['office']) and any(room_at(P['guard1'][k][0])=='hall' for k in range(I(12),I(19))),3,'guard1','guard1 must be in the hall and then arrive in the office')
    need(arrives('thief',4,rooms=['gallery']),4,'thief','thief must arrive at a gallery spot')
    need(take and take[0]=='thief' and 24<=take[1]<=28,5,'thief','thief must take the painting')
    need(arrives('cat',6,rooms=['gallery']),6,'cat','cat must arrive at a gallery spot')
    need(moving('thief',7)==0,7,'thief','thief must not move at all')
    need(all(room_at(P['cat'][k][0])=='gallery' for k in range(I(33),I(37)+1)),7,'cat','cat must be in the gallery')
    need(arrives('guard2',8,rooms=['sculpture']),8,'guard2','guard2 must arrive at a sculpture spot')
    need(arrives('thief',9,rooms=['hall']),9,'thief','thief must arrive at a hall spot')
    if variant=='storage':
        ok= give and give[0]=='thief' and give[1]=='lookout' and 47<=give[2]<=51 and all(room_at(P[w][I(give[2])][0])=='storage' and not P[w][I(give[2])][1] for w in ('thief','lookout'))
        need(ok,10,'thief','thief must give the painting to lookout while BOTH stand on storage spots')
    else:
        need(give and give[0]=='thief' and give[1]=='lookout' and 47<=give[2]<=51,10,'thief','thief must give the painting to lookout')
    need(arrives('guard2',11,spots=['painting']),11,'guard2','guard2 must arrive at spot painting')
    need(moving('cat',12)>=1,12,'cat','cat must walk at least 1 s')
    # apart, guards
    def run(samples,owner,thing,msg):
        if samples: f(T[samples[0]],owner,thing,f"{msg} from second {T[samples[0]]} to {T[samples[-1]]}")
    for g in ('guard1','guard2'):
        bad=[k for k in range(601) if room_at(P['thief'][k][0]) and room_at(P['thief'][k][0])!='alley' and room_at(P[g][k][0])==room_at(P['thief'][k][0])]
        if bad: run(bad,'guards',g,f"{g} is in the {room_at(P['thief'][bad[0]][0])} with the thief")
    names=list(START)
    rank={'heist':0,'guards':1,'cat':2}
    for i,a in enumerate(names):
        for b in names[i+1:]:
            bad=[k for k in range(601) if not P[a][k][1] and not P[b][k][1] and math.dist(P[a][k][0],P[b][k][0])<60]
            if len(bad)>3:
                o=max((OWN[a],OWN[b]),key=rank.get); run(bad,o,a+'+'+b,f"{a} and {b} stand on each other")
    # cameras: code picks a sweep that never touches the thief
    def inside(c,ang,p):
        rm,x,y,_=CAMS[c]
        if room_at(p)!=rm or math.dist((x,y),p)>330: return False
        a=math.degrees(math.atan2(p[1]-y,p[0]-x))
        return abs((a-ang+180)%360-180)<=16
    cams={}
    for c,(rm,x,y,cs) in CAMS.items():
        best=None; least=None
        for amp in (30,22,15):
            for per in (8,10,12,16):
                for ph in range(16):
                    for mid in (cs[0],sum(cs)/2,cs[1]):
                        ang=[mid+amp*math.sin(2*math.pi*(t/per+ph/16)) for t in T]
                        hit=[k for k in range(601) if inside(c,ang[k],P['thief'][k][0])]
                        if least is None or len(hit)<least[0]: least=(len(hit),hit,ang)
                        if not hit: best=ang; break
                    if best: break
                if best: break
            if best: break
        if best is None:
            f(T[least[1][0]],'heist','thief',f"thief stays too long where camera in the {rm} cannot miss him (seconds {T[least[1][0]]} to {T[least[1][-1]]}); stand on another spot or less long")
            best=least[2]
        cams[c]=best
    # view
    view=[]
    for r in d['view']:
        if isinstance(r,dict) and num(r.get('at')) and r.get('follow') in list(START)+list(ROOMS)+['all'] and r.get('zoom') in (1,1.8,2.5): view.append(r)
        else: f(0,'show','view',f'bad row {r}')
    view.sort(key=lambda r:r['at'])
    if not view or view[0]['at']>0: f(0,'show','view','first view row must be at 0'); view=[{'at':0,'follow':'all','zoom':1}]+view
    def target(r,k):
        z=r['zoom'];fw=r['follow']
        if fw in START: c=P[fw][k][0]
        elif fw in ROOMS: a,b,cc,dd=ROOMS[fw]; c=((a+cc)/2,(b+dd)/2)
        else: c=(520,900)
        if z==1: c=(520,900)
        w,h=1080/z,1300/z
        cx=min(max(c[0],w/2-20),1060-w/2); cy=min(max(c[1],250+h/2),1550-h/2) if z>1 else 900
        return (cx,cy,w,h)
    V=[]
    for k,t in enumerate(T):
        rows=[r for r in view if r['at']<=t] or view[:1]
        cur=target(rows[-1],k)
        if len(rows)>1 and t-rows[-1]['at']<0.6:
            u=(t-rows[-1]['at'])/0.6; prev=target(rows[-2],k); cur=tuple(p+(q-p)*u for p,q in zip(prev,cur))
        V.append((cur,rows[-1]))
    for i,(a,b,txt,subj) in enumerate(lines):
        for w in subj:
            bad=[]
            for k in range(I(a+1),I(b)+1):
                (cx,cy,vw,vh),r=V[k]; p=P[w][k][0]
                if abs(p[0]-cx)>vw/2-15 or abs(p[1]-cy)>vh/2-15: bad.append(k)
            if len(bad)>3: run(bad,'show',w,f"line {i+1}: {w} is not on screen")
        if i>0:
            small=[k for k in range(I(a+1),I(b)+1) if V[k][1]['zoom']<1.8]
            if len(small)>3: run(small,'show','view',f"line {i+1}: zoom must be 1.8 or 2.5")
    # words
    tags={}
    for r in d['words']:
        if not (isinstance(r,dict) and r.get('line') in range(1,14) and isinstance(r.get('text'),str)): f(0,'show','words',f'bad row {r}'); continue
        n=r['line']; tw=words_of(r['text']); lw=words_of(lines[n-1][2])
        if not 1<=len(tw)<=3 or not any(lw[j:j+len(tw)]==tw for j in range(len(lw))):
            f(lines[n-1][0],'show','words',f"line {n}: \"{r['text']}\" is not 1 to 3 neighbouring words of that line")
        tags[n]=r['text']
    for n in range(1,14):
        if n not in tags: f(lines[n-1][0],'show','words',f'line {n} has no tag')
    # dead time
    still=0
    for k in range(1,601):
        busy=any(P[w][k][1] for w in START) or math.dist(V[k][0][:2],V[k-1][0][:2])>0.5 or abs(V[k][0][2]-V[k-1][0][2])>0.5
        still=0 if busy else still+1
        if still==41: f(T[k-40],'heist','dead time',f'nothing walks and the view does not change for more than 4 s from second {T[k-40]}')
    # states for drawing; clock and word times are written by code
    said={6:0,12:0}
    def clock(t):
        pts=[(0,0),(4.5,1),(25.5,20),(51.5,32),(53,40),(60,42)]
        for (a,x),(b,y) in zip(pts,pts[1:]):
            if a<=t<=b: return f"23:{int(x+(y-x)*(t-a)/(b-a)):02d}"
    states=[]
    for k,t in enumerate(T):
        car=None
        for et,w in cevents:
            if et<=t: car=w
        word=None
        for n,(a,b,_,_) in enumerate(lines,1):
            if a+1<=t<=b and n in tags: word=tags[n]
        states.append({'t':t,'clock':clock(t),'word':word,'subtitle':next((l[2] for l in lines if l[0]<=t<=l[1]),None),
          'view':V[k][0],'figures':{w:list(P[w][k][0]) for w in START},'walking':[w for w in START if P[w][k][1]],
          'cameras':{c:{'x':CAMS[c][1],'y':CAMS[c][2],'angle':cams[c][k]} for c in CAMS},
          'painting':list(P[car][k][0]) if car else list(SPOTS['painting']),'carrier':car})
    return F,states

def fmt(F): return '\n'.join(f"- second {t} [{o}] {th}: {m}" for t,o,th,m in F)
if __name__=='__main__':
    F,_=check(parse(open(sys.argv[1],encoding='utf-8').read()), sys.argv[2] if len(sys.argv)>2 else None)
    print(len(F),'faults'); print(fmt(F))
