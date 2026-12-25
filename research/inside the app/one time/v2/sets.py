from k import *
from stage import box,build,terrain,biome,tree
H=lambda x,z,a,s,top,seed:0
def ridge(x0,x1,near,slope,top):
    def h(px,pz):
        d=max(0,abs(pz)-near-2*math.sin(px*.13+(1 if pz>0 else 4))); e=max(0,8-min(px-x0,x1-px))*1.6 if near>6 else 0
        v=d*slope+1.2*math.sin(px*.21)*math.cos(pz*.3)*(d>1)
        if abs(pz)<4: e=max(0,3-min(px-x0,x1-px))*3
        return min(top,max(0,v,e))
    return h
def land(x0,x1,near,slope,top,block,ground,bio):
    c=[]
    for x in range(x0,x1+1,40): c+=box(x,G,-40,min(x+39,x1),G+45,40,"air")
    c+=box(x0,G-1,-40,x1,G-1,40,ground)
    c+=terrain(x0,-40,x1,40,ridge(x0,x1,near,slope,top),top=block)
    for x in range(x0,x1+1,40): c+=[f"fillbiome {x} -64 -40 {min(x+39,x1)} -40 0 {bio}",f"fillbiome {x} -64 1 {min(x+39,x1)} -40 40 {bio}"]
    return c
R=random.Random(5); c=[]
# meadow
A=(X+4,X+100); c+=land(*A,9,.55,13,"grass_block","grass_block","flower_forest"); h=ridge(*A,9,.55,13)
c+=[f"fill {A[0]} {G-1} -1 {A[1]} {G-1} 1 dirt_path"]
for i in range(260):
    x,z=R.randint(*A),R.choice([-1,1])*R.randint(3,34); y=G+int(h(x,z)) if abs(z)>9 else G
    c.append(f"execute if block {x} {y} {z} air if block {x} {y-1} {z} grass_block run setblock {x} {y} {z} "+R.choice(["short_grass"]*5+["poppy","dandelion","oxeye_daisy","cornflower","allium"]))
for i in range(46):
    x,z=R.randint(A[0]+3,A[1]-3),R.choice([-1,1])*R.randint(10,32); c+=[f"execute positioned {x} {G+15} {z} positioned over motion_blocking_no_leaves run place feature {R.choice(['oak','birch','fancy_oak','oak'])} ~ ~ ~"]
for x in range(A[0]+4,A[1],1):
    if x%9<6: c+=[f"setblock {x} {G} 5 oak_fence"]
# desert
B=(X+104,X+240); c+=land(*B,8,.8,16,"red_sand","sand","badlands")
for lv,b in((2,"orange_terracotta"),(4,"terracotta"),(5,"yellow_terracotta"),(7,"red_terracotta"),(9,"white_terracotta"),(10,"orange_terracotta"),(12,"brown_terracotta")):
    for x in range(B[0],B[1]+1,60): c.append(f"fill {x} {G+lv} -40 {min(x+59,B[1])} {G+lv} 40 {b} replace red_sand")
c+=[f"fill {B[0]+4} {G-1} -1 {B[1]-4} {G-1} 1 gravel"]
for i in range(60):
    x,z=R.randint(B[0]+6,B[1]-6),R.choice([-1,1])*R.randint(4,8); n=R.randint(1,3); c.append(f"fill {x} {G} {z} {x} {G+n-1} {z} cactus" if R.random()<.5 else f"setblock {x} {G} {z} dead_bush")
# ice
C=(X+244,X+500); c+=land(*C,11,.6,15,"snow_block","snow_block","snowy_plains")
c+=[f"fill {C[0]+3} {G-1} -3 {C[1]-3} {G-1} 3 blue_ice",f"fill {C[0]+3} {G-1} -4 {C[1]-3} {G-1} -4 white_concrete",f"fill {C[0]+3} {G-1} 4 {C[1]-3} {G-1} 4 white_concrete"]
for x in range(C[0]+4,C[1]-3,10):
    for z in(-4,4): c.append(f"fill {x} {G-1} {z} {x+4} {G-1} {z} red_concrete")
for i in range(34):
    x,z=R.randint(C[0]+6,C[1]-6),R.choice([-1,1])*R.randint(9,24); n=R.randint(4,12)
    for k in range(3): r=2-k; c.append(f"fill {x-r} {G} {z-r} {x+r} {G+n*(k+1)//3+int(h(x,z)*0)} {z+r} "+R.choice(["packed_ice","packed_ice","blue_ice"]))
for i in range(60):
    x,z=R.randint(C[0]+4,C[1]-4),R.choice([-1,1])*R.randint(10,32); c+=[f"execute positioned {x} {G+15} {z} positioned over motion_blocking_no_leaves run place feature spruce ~ ~ ~"]
fr=[{"cmd":["say ot2m-set-A","gamemode spectator @a","tick unfreeze","tick rate 20","gamerule spawn_mobs false","weather clear","time set 6000"],"cam":[X+50,-40,0,-90,20],"fov":60,"settle":60}]
fr+=build(c,400,3)+[{"settle":60}]
v=[cam((X+20,G+2,-3),(X+60,G+3,2)),cam((X+130,G+2,-3),(X+170,G+3,2)),cam((X+270,G+2,-2),(X+320,G+3,0)),cam((X+470,G+9,0),(X+400,G+2,0))]
for i,q in enumerate(v): fr+=[{"cam":q,"fov":60,"settle":60,"file":f"f{i+1:05d}.png"}]
fr+=[{"cmd":["say ot2m-set-B"],"settle":2}]
print(len(c),mc_film.run(fr,OUT+"/set",size=(720,1280),name="ot2s",game="mod4"))
L=open(LOG,encoding="utf-8",errors="replace").read(); L=L[L.rfind("ot2m-set-A"):]
bad={}
for l in L.splitlines():
    if any(q in l for q in("Unknown","Incorrect","not loaded","Expected","Too many","Failed","<--")): bad[l[11:200]]=bad.get(l[11:200],0)+1
print(len(bad),list(bad.items())[:8]); sheet([1,2,3,4],"set.png","set",400,4)
