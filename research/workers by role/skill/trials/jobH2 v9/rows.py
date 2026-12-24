# The skill's way: Haiku says who / when / to which named place; code walks, hides the thief, keeps people apart, aims the camera, runs the clock.
import math
from heist import *
G=25
XS=list(range(65,1041,G)); XS=[x for x in range(40,1041,G)]; YS=[y for y in range(300,1626,G)]
def door_at(vert,w,q):   # may a centre be at / cross wall w at place q
    i=0 if vert else 1
    return any((d[2]=='v')==vert and d[i]==w and abs(d[1-i]-q)<=40 for d in DOORS)
def ok_cell(x,y):
    if x in (40,1040) or y==300 or y>1600: return False
    if x==540 and y<=1500 and not door_at(True,540,y): return False
    if y in (700,1100,1500) and not door_at(False,y,x): return False
    if y<1500 and (x<60 or x>1020): return False
    return True
CELLS={(x,y) for x in XS for y in YS if ok_cell(x,y)}
NB={c:[n for n in ((c[0]+G,c[1]),(c[0]-G,c[1]),(c[0],c[1]+G),(c[0],c[1]-G)) if n in CELLS] for c in CELLS}
WALLCOST={c:(0 if min(abs(c[0]-w) for w in (40,540,1040))>=50 and min(abs(c[1]-w) for w in (300,700,1100,1500))>=50 else 1) for c in CELLS}
def nearest(p): return min(CELLS,key=lambda c:math.dist(c,p))
def dist_to(goal):
    D={goal:0}; q=[goal]
    for c in q:
        for n in NB[c]:
            if n not in D: D[n]=D[c]+1; q.append(n)
    return D
SEEN={}
def seen_at(c,i):
    k=(c,i)
    if k not in SEEN: SEEN[k]=seen(c[0],c[1],T[i])
    return SEEN[k]
NEVER={c:not any(seen_at(c,i) for i in range(0,N)) for c in CELLS}
HOME={"guard_blue":"office","guard_green":"sculpture","thief":"street","lookout":"street","cat":"archive"}
PREF={"guard_blue":(-110,-60),"guard_green":(90,70),"thief":(-40,30),"lookout":(120,-40),"cat":(-90,90)}

def spot(J,who,place,taken):
    """a free standing place"""
    wx,wy=J.wall
    fixed={("painting",):(wx,wy+75),}
    if place=="painting": want=(wx,wy+75) if who=="thief" else (wx+130,wy+90)
    elif place=="front_door": want=(840,1525)
    elif place=="handover": want=(790,1475) if who=="thief" else (890,1450)
    elif place=="street": want=(640,1600) if who=="thief" else (965,1600)
    else:
        a,b,c,d=ROOMS[place]; o=PREF[who]; want=((a+c)/2+o[0],(b+d)/2+o[1])
    good=sorted((c for c in CELLS if (place in("painting","front_door","handover","street") or room_of(*c)==place and not WALLCOST[c])
                 and all(math.dist(c,p)>=65 for p in taken) and (who!="thief" or NEVER[c])), key=lambda c:math.dist(c,want))
    return good[0] if good else nearest(want)

def walk(who,a,goal,i0,i1,pos):
    """time-space search from a at tick i0 to goal by tick i1 -> list of places per tick, or None"""
    D=dist_to(goal); L=D.get(a)
    if L is None or L>i1-i0: return None
    others=[pos[n] for n in ACTORS if n!=who]
    def free(c,i):
        if who=="thief" and seen_at(c,i): return False
        return all(math.dist(c,o[i])>=55 for o in others)
    front={a:(0.0,None)}; back=[]
    for i in range(i0+1,i1+1):
        ideal=L*(1-(i-i0)/(i1-i0)); new={}
        for c,(cost,_) in front.items():
            for n in [c]+NB[c]:
                if D[n]>i1-i or not free(n,i): continue
                k=cost+abs(D[n]-ideal)+0.4*WALLCOST[n]+(0.05 if n!=c else 0)
                if n not in new or k<new[n][0]: new[n]=(k,c)
        if not new: return None
        front=new; back.append(new)
    if goal not in front: return None
    path=[goal]
    for layer in reversed(back): path.append(layer[path[-1]][1])
    return path[::-1]

def compile_rows(J,R,drawings):
    notes=[]; pos={}
    taken=[]
    for n in ACTORS:
        s=spot(J,n,HOME[n],taken); taken.append(s); pos[n]=[s]*N
    moves=sorted([m for m in R.get("moves",[]) if m.get("who") in ACTORS and m.get("to") in list(ROOMS)+["painting","front_door","handover","street"]],key=lambda m:float(m["start"]))
    if len(moves)<len(R.get("moves",[])): notes.append(f"{len(R['moves'])-len(moves)} moves with an unknown who/to were dropped")
    busy={n:0 for n in ACTORS}
    for m in moves:
        who=m["who"]; i0=max(busy[who],min(N-2,round(float(m["start"])/DT))); i1=min(N-1,max(i0+1,round(float(m["end"])/DT)))
        start=pos[who][i0]; others=[pos[n][-1] for n in ACTORS if n!=who]
        goal=spot(J,who,m["to"],others)
        if goal==start:   # a move inside the same room: go to another free place in it
            goal=spot(J,who,m["to"],others+[start,(start[0]+60,start[1]),(start[0]-60,start[1]),(start[0],start[1]+60)])
        p=None
        for late in range(0,61,5):
            e=min(N-1,i1+late)
            p=walk(who,start,goal,i0,e,pos)
            if p: break
        if not p:
            for early in range(5,51,5):
                j=max(busy[who],i0-early); p=walk(who,start,goal,j,min(N-1,i1+60),pos) if pos[who][j]==start else None
                if p: i0=j; break
        if not p: notes.append(f"no way for {who} to {m['to']} {m['start']}-{m['end']} s"); continue
        e=i0+len(p)-1
        pos[who][i0:e+1]=p; pos[who][e+1:]=[p[-1]]*(N-e-1); busy[who]=e
    hold=["wall"]*N
    
    for row in sorted(R.get("painting",[]),key=lambda r:float(r["t"])):
        who=row.get("holder");
        if who not in ("thief","lookout"): continue
        i=min(N-1,round(float(row["t"])/DT))
        def near(k): return math.dist(J.wall if hold[k-1]=="wall" else pos[hold[k-1]][k],pos[who][k])<=88
        k=next((k for k in list(range(i,min(N,i+40)))+list(range(i,max(1,i-40),-1)) if near(k)),i)
        hold[k:]=[who]*(N-k)
    S={"drawings":drawings,"pos":pos,"hold":hold,"clock":[interp([[0,0],[18,30],[33,60],[60,75]],t)[0] for t in T]}
    # camera: follows the names of each line
    raw=[None]*N; shows=R.get("show",{}); last=(540,960,1150)
    for k,(a,b,_) in enumerate(J.lines,1):
        who=[n for n in shows.get(str(k),[]) if n in THINGS] or []
        wmax=J.shows()[k][1]-20
        for i in range(round(a/DT),min(N,round(b/DT)+(1 if k==len(J.lines) else 0))):
            if k==13: who=list(dict.fromkeys(who+["painting"]))
            pts=[(J.wall if k==13 else painting_at(J,S,i)) if n=="painting" else pos[n][i] for n in who]
            if pts:
                xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
                w=min(wmax,max(600,max(xs)-min(xs)+240,(max(ys)-min(ys)+220)*1080/1410))
                last=((max(xs)+min(xs))/2,(max(ys)+min(ys))/2+25*w/1080,w)
            if last[2]>900: last=(540,930,1120)   # seen in the stills: a wide view slid the painting under the clock
            raw[i]=last
    for i in range(N): raw[i]=raw[i] or last
    view=[]; span=[(round(a/DT),min(N,round(b/DT))) for a,b,_ in J.lines]
    for i in range(N):
        lo,hi=next((q for q in span if q[0]<=i<q[1]),span[-1])
        win=raw[max(lo,i-4):min(hi,i+5)] or [raw[i]]; v=[sum(r[j] for r in win)/len(win) for j in range(3)]
        if lo>0 and i-lo<9:   # glide from the last view of the line before
            f=(i-lo+1)/10; v=[p+(q-p)*f for p,q in zip(view[lo-1],v)]
        view.append(tuple(v))
    S["view"]=view
    return S,notes
