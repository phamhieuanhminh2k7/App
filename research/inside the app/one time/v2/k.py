import json,math,os,sys,time,random
import numpy as np
sys.path[:0]=["tools","research/minecraft film/tests/skin","research/minecraft film/remake/camera","research/minecraft film/tests/sets"]
import mc_film
mc_film.FILM=os.path.join(mc_film.HOME,"mod4","run","film")
import kit
from kit import rx,ry,rz,I3,lin,ss,pop,keys,fall,shake,smooth,clamp,out3,in2,quat,nbt,project
import figure
from figure import Fig,Twin
kit.TAG="ot2"; TAG="ot2"; G=-60; X=41000
OUT="C:/Users/Quan/mc-film/out/ot/v2"; LOOK="C:/Users/Quan/mc-film/out/ot/v2 look"
LOG=os.path.join(mc_film.HOME,"mod4","run","logs","latest.log")
V=lambda *a: np.array(a,float)
class S(kit.Scene):
    """things share one origin that may move with the picture (one tp for all)"""
    def __init__(s,origin): super().__init__(origin); s.pre=[]; s.faces={}
    def _head(s,kind,name,extra): return super()._head(kind,name,extra).replace("{Tags:[","{Tags:[\"ot2_mv\",",1).replace("view_range:6f","view_range:12f")
    def move(s,o):
        s.o=V(*o); s.cmds.append(f"tp @e[tag=ot2_mv] {o[0]:.4f} {o[1]:.4f} {o[2]:.4f}")
    def model(s,name,model,mid,size,R):
        t=V(*mid)-s.o
        s._set(name,s._head("item_display",name,f"item:{{id:\"minecraft:stick\",count:1,components:{{\"minecraft:item_model\":\"{model}\"}}}},item_display:\"none\""),
          f"transformation:{{translation:{nbt(t)},scale:{nbt([size]*3)},left_rotation:{nbt(quat(R))},right_rotation:[0f,0f,0f,1f]}}")
    def twin(s,name,pos,face="normal",k=1,**pose):
        tw=Twin(name,(0,0,0),face,scale=k); P=tw._parts(pos,**pose)
        for n,(at,R,size) in P.items():
            s.model(f"{name}_{n}",tw.items[n],at,size,R)
        if s.faces.get(name,face)!=face: s.cmds.append(f"item replace entity @e[tag=ot2_{name}_head,limit=1] contents with stick[item_model=\"film:slab_head_{face}\"]")
        s.faces[name]=face; return P
    def raw(s,name,cmds): s.made[name]=cmds
    def tp(s,name,pos,yaw=0,pitch=0): s.at(name,pos,yaw,pitch)
def man(s,name,pos,yaw=0,skin="film:entity/half_slab",head="slab",face="normal",hold=None,armor=None,more=()):
    f=Fig(f"ot2_{name}",pos,yaw,0,face,hold,skin=skin,head=head); c=f.summon()
    c[0]=c[0].replace("Tags:[","Tags:[\"ot2\",",1)
    c+=[x.format(me=f.me) for x in more]
    s.raw(name,c); return f
def cam(eye,at,sy=560,fov=45,sh=(0,0)): return kit.cam(eye,at,sy,fov,sh)
def hands(pos,yaw,k,la,ra,lo,ro,lean):
    P=.9375/16*k; W=ry(-yaw); v=lambda *a:V(*a)*P; B=rx(lean); hip=v(0,12,0); o=[]
    for s,a,out in((1,la,lo),(-1,ra,ro)):
        R=B@rx(-a)@rz(s*out); o.append(V(*pos)+W@(hip+B@v(5*s,10,0)+R@v(s,-9,0)))
    return o
def boat(s,pos,yaw=-90,k=1.35,pitch=0,roll=0,ph=None,rower=True,face="angry",hy=0,hp=0,power=1,t="b",nohead=False):
    """box boat; ph = rowing phase (None: oars lie still)."""
    q=k/16; W=ry(-yaw)@rx(-pitch)@rz(roll); P=lambda *v:V(*pos)+W@(V(*v)*q)
    bx=lambda n,b,m,z,R=I3:s.box(t+n,b,P(*m),V(*z)*q,W@R)
    for i in(-1,0,1): bx(f"f{i+1}","oak_planks",(i*5.5,1.5,0),(5.5,3,30))
    bx("fb","oak_planks",(0,1.6,17),(9,2.8,6)); bx("e0","oak_planks",(0,5,-15),(17,6,2)); bx("g0","stripped_oak_log",(0,8.3,-15),(20,1.1,2.8))
    for i,sx in enumerate((-1,1)):
        bx(f"w{i}","oak_planks",(sx*9,4.6,0),(2,5.4,30)); bx(f"r{i}","stripped_oak_log",(sx*9,7.6,0),(2.6,1,31))
        bx(f"v{i}","oak_planks",(sx*4.6,5.0,18.6),(2,6.2,12.4),ry(-sx*48.4)); bx(f"u{i}","stripped_oak_log",(sx*4.6,8.4,18.6),(2.6,1.1,13.4),ry(-sx*48.4))
    bx("s0","spruce_planks",(0,5,-1),(16,1.2,5)); bx("s1","spruce_planks",(0,5,-10),(16,1.2,5))
    a=math.sin(ph)*28*power if ph is not None else 0; up=math.cos(ph)*8*power if ph is not None else 0
    la=62+a+up*.0; lean=8+a*.45; hipy=.42+ (.05 if ph else 0)
    feet=P(0,0,0)+W@V(0,.32*k-.70+.12,.02)
    if rower:
        s.twin(t+"m",feet,face,yaw=yaw,la=la+up,ra=la+up,lo=8,ro=8,ll=82,rl=82,lean=lean,hy=hy,hp=hp-lean*.6)
        
        if nohead: s.model(t+"m_head","film:slab_head_angry",(pos[0],-90,0),.01,I3)
        hs=hands(feet,yaw,1,la+up,la+up,8,8,lean)
    else: hs=[P(5,10,4),P(-5,10,4)]
    tips=[]
    for i,(sx,h) in enumerate(((1,hs[0]),(-1,hs[1]))):
        pv=P(sx*9.6,9,5); d=pv-h; d/=np.linalg.norm(d); z=np.cross(d,W@V(0,1,0)); z/=np.linalg.norm(z); y=np.cross(z,d); R=np.column_stack([d,y,z])
        L=2.0; m=h+d*(L/2-.12); s.box(f"{t}o{i}","stripped_spruce_log",m,(L,.075,.075),R); tip=h+d*(L+.1)
        s.box(f"{t}p{i}","oak_planks",tip,(.5,.05,.26),R); tips.append(tip)
    return tips
def film(name,first,last,shot,tod=6000,origin=None,only=None,tag="",pre=8,fps_step=1):
    out=OUT+("/film" if only is None else "/try"); os.makedirs(out,exist_ok=True)
    s=S(origin or (X,-59,0)); got=[]
    nums=list(range(first-pre,last+1)) if only is None else [n for o in only for n in range(o-(pre if shot.__dict__.get("mob") else 0),o+1)]
    for f in nums:
        c,fov=shot(f,s); got.append((f,s.take(),c,fov))
    mark=f"ot2m-{name}-{int(time.time())}"; made=[]
    for m in s.made.values(): made+= m if isinstance(m,list) else [m]
    kill=[f"tp @e[tag=ot2] {X} -120 0","kill @e[tag=ot2]"]
    fr=[{"cmd":[f"say {mark}-A","gamemode spectator @a","tick unfreeze","tick rate 20","gamerule advance_time false","gamerule advance_weather false","gamerule spawn_mobs false","weather clear",f"time set {tod}"]+kill+[f"execute positioned {got[0][2][0]:.1f} -60 0 run kill @e[type=item,distance=..150]"],"cam":got[0][2],"fov":got[0][3],"settle":45},
        {"cmd":made,"settle":4},{"cmd":got[0][1],"settle":15},{"cmd":["tick freeze"],"settle":4}]
    keep=set(only if only is not None else range(first,last+1))
    for f,cm,c,fov in got:
        fr.append({"cmd":cm,"cam":c,"fov":fov,"settle":1})
        e={"cmd":["tick step 1"],"settle":2 if only is None else 3}
        if f in keep: e["file"]=f"f{f:05d}.png"
        fr.append(e)
    fr.append({"cmd":["tick unfreeze"]+kill+["time set noon",f"say {mark}-B"],"settle":2})
    t=time.time(); w=mc_film.run(fr,out,size=(720,1280),name="ot2",game="mod4"); time.sleep(1)
    L=open(LOG,encoding="utf-8",errors="replace").read(); a=L.rfind(mark+"-A"); b=L.rfind(mark+"-B")
    ok=("Modified","Summoned","Teleported","Killed","Success","Set the","Changed","Placed","ame rule","amerule","game mode","weather","Nothing changed","No entity was found","Rotated","Changing","already","tick rate","running","frozen","ot2m-","Replaced","Stepping","Enchant","riding","mounted","started","Filled","teleport")
    bad=list(dict.fromkeys(l[11:300] for l in L[a:b].splitlines()[1:] if not any(o in l for o in ok)))[:8]
    if "Saving and pausing" in L[a:b] and only is None:
        print(name,"THE MENU CAME IN AT",[l[:10] for l in L[a:b].splitlines() if "Saving and pausing" in l],flush=True); sys.exit(3)
    print(name,w,len(made),"things",round(time.time()-t),"s",bad if any("film:" not in q and "Set minecraft" not in q and "[Server]" not in q for q in bad) else "",flush=True)
def sheet(nums,png,sub="film",w=240,cols=8):
    from PIL import Image,ImageDraw
    h=w*16//9; r=-(-len(nums)//cols); im=Image.new("RGB",(w*cols,h*r))
    for i,n in enumerate(nums):
        p=f"{OUT}/{sub}/f{n:05d}.png"
        if not os.path.exists(p): continue
        a=Image.open(p).convert("RGB").resize((w,h)); d=ImageDraw.Draw(a); d.line([(0,h*720//1280),(w,h*720//1280)],fill=(255,0,0)); d.text((3,2),str(n),fill=(255,255,0)); im.paste(a,(w*(i%cols),h*(i//cols)))
    im.save(f"{LOOK}/{png}")
