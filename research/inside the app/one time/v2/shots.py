from k import *
from times import load
import json
WD,TOTAL,REAL=load()
w=lambda l,i: WD[l][i][1]
LAB={}
def lab(f,text,at,since,c,fov,size=1): 
    if f>=since-1: LAB.setdefault(f,[]).append([text,*project(c,fov,at),f-since+1,size])
SH=[]
def shot(a,name,tod,origin,mob=1,**k):
    def d(fn): fn.mob=mob; SH.append([a,name,fn,tod,origin,k]); return fn
    return d
def jit(f,p=.03): return (p*math.sin(f*2.1),p*math.cos(f*2.7))
Q=2.4243
def pig(s,x,y=.42,back=1.02,yaw=-90,z=0,head=None):
    if "pig" not in s.made:
        s.raw("pig",[f"summon item_display {x} {G+y} 0 {{Tags:[\"ot2\",\"ot2_pa\"]}}",f"summon pig {x} {G+y} 0 {{Tags:[\"ot2\",\"ot2_pig\"],NoAI:1b,Silent:1b,attributes:[{{id:\"minecraft:scale\",base:0.78d}}],Rotation:[{yaw}f,0f]}}","ride @e[tag=ot2_pig,limit=1] mount @e[tag=ot2_pa,limit=1]"])
        if head is not None: pass
    s.tp("pa",(x-back,G+y,z),yaw)
    if head is not None: s.cmds.append(f"rotate @e[tag=ot2_pig,limit=1] {head:.1f} 0")
def spray(s,f,x,n=14,z=0,power=1):
    """crumbs of ice thrown up behind the boat"""
    for i in range(n):
        r=random.Random(i*7+1); L=7+r.random()*5; t=((f+r.random()*L)%L)/L; sd=1 if i%2 else -1
        q=random.Random(int((f+i)//L)*31+i); g=(.05+.11*q.random())*(1-t*.6)*power
        s.box(f"sp{i}","snow_block" if i%3 else "ice",(x-1.2-t*(4+3*q.random()),G+.05+1.5*q.random()*4*t*(1-t)*power,z+sd*(.7+t*(.6+1.6*q.random()))),(g,g,g),ry(q.random()*90+f*20)@rx(f*30))
def wind(s,f,x,n=10,sp=Q,near=2.2):
    """white lines that stand still in the air while the boat passes"""
    for i in range(n):
        r=random.Random(i*13+5); L=26; p=(r.random()*L-f*sp*1.0)%L-L/2; sd=1 if i%2 else -1
        s.box(f"wi{i}","white_concrete",(x+p,G+.5+r.random()*3.2,sd*(near+r.random()*1.6)),(1.6+r.random()*1.8,.022,.022))
def dust(s,f,x,z,block,n=6,step=.187):
    for i in range(n):
        L=12; t=((f+i*L/n)%L)/L; q=random.Random(int((f+i*L/n)//L)*17+i); g=.1*(1-t)+.01
        s.box(f"du{i}",block,(x-.2-t*L*step-.3*q.random(),G+.03+1.6*(.2+q.random()*.5)*t*(1-t)*2,z+(q.random()-.5)*.9),(g,g,g),ry(f*25+i*50))

# ---------------------------------------------------------------- 1 the claim
X1=X+290
bx=lambda f:X1+Q*f
@shot(1,"s01",1200,(X1,-59,0))
def s01(f,s):
    x=bx(f); s.move((x,G+1,0)); t=lin(f,1,w(1,5)-1)
    boat(s,(x,G+.02+.03*math.sin(f*1.3),0),ph=f*.55,pitch=3+2*math.sin(f*.55),roll=1.5*math.sin(f*.9),face="angry"); spray(s,f,x,18); wind(s,f,x)
    e=(x+5.0-.9*smooth(t),G+1.0+.35*t,2.1-3.2*smooth(t))
    return cam(e,(x-.1,G+.95,0),560,55,jit(f)),55
@shot(w(1,5)-2,"s02",1200,(X1,-59,0))
def s02(f,s):
    x=X1+Q*(f-w(1,5)); s.move((x,G+1,0)); t=lin(f,w(1,5)-2,w(2,0)-2)
    boat(s,(x,G+.02,0),ph=f*.55,pitch=3+2*math.sin(f*.55)); spray(s,f,x,18); wind(s,f,x)
    c=cam((x+3.8-2.4*smooth(t),G+1.3,-4.9-.6*t),(x-.1,G+1.0,0),600,50,jit(f,.02))
    lab(f,"261.8 km/h",(x,G+2.35,0),w(1,5),c,50,1.35); return c,50
# ---------------------------------------------------------------- 2 on foot
X2=X+50
@shot(w(2,0)-2,"s03",1500,(X2,-59,0))
def s03(f,s):
    a=w(2,0)-2; t=lin(f,a,w(2,6)); s.move((X2,G+1,0))
    p=(X2,G,0)
    hy=keys(f,(a+4,-46),(w(2,3)-3,-46),(w(2,3)+5,0)); no=6*math.sin(f*.5)*(f>w(2,3)+4)
    s.twin("m",(X2+.1,G,-.2),"wide" if f<w(2,3) else "sad",yaw=180,hy=hy+no,hp=12*(f<w(2,3)),la=3,ra=3,lo=4+26*ss(f,w(2,3),w(2,3)+8),ro=4+26*ss(f,w(2,3),w(2,3)+8))
    boat(s,(X2+1.7,G+.02,1.0),yaw=-150,rower=False); s.shadow("sh",(X2+.1,G+.02,-.2),.45)
    return cam((X2+.5-.5*t,G+1.25,-3.5+.8*t),(X2+.45-.25*t,G+1.35,0),520,48),48
@shot(w(2,6)-1,"s04",1500,(X2,-59,0))
def s04(f,s):
    a=w(2,6)-1; x=X2-3.0+.144*(f-a)
    if "m" not in s.made: man(s,"m",(x,G,0),-90)
    s.tp("m",(x,G,0),-90); dust(s,f,x,0,"dirt",5,.144)
    t=lin(f,a,w(3,0)-2)
    return cam((X2+1.6+1.2*t,G+.28,-1.35),(x+.15,G+.62,0),600,55),55
@shot(w(3,0)-2,"s05",1500,(X2,-59,0))
def s05(f,s):
    a=w(3,0)-2; x=X2-20+.144*(f-a); t=lin(f,a,w(3,6)-1)
    if "m" not in s.made: man(s,"m",(x,G,0),-90)
    s.tp("m",(x,G,0),-90,6*math.sin(f*.2)); dust(s,f,x,0,"dirt",5,.144)
    if f in(a+16,): s.cmds.append("item replace entity @e[tag=ot2_m,limit=1] armor.head with stick[item_model=\"film:slab_head_blink\"]")
    if f==a+20: s.cmds.append("item replace entity @e[tag=ot2_m,limit=1] armor.head with stick[item_model=\"film:slab_head_happy\"]")
    c=cam((x+3.0-.4*t,G+.8,-2.5+.5*t),(x,G+1.12,0),590,50)
    lab(f,"15.5 km/h",(x,G+2.15,0),w(3,5),c,50,1.15); return c,50
@shot(w(3,6)-1,"s06",1500,(X2,-59,0))
def s06(f,s):
    a=w(3,6)-1; x=X2-10+.144*(f-a); j=x+.55-.034*(f-a); t=lin(f,a,w(4,0))
    if "m" not in s.made:
        man(s,"m",(x,G,-.55),-90,face="happy")
        man(s,"j",(j,G,.85),-90,skin="minecraft:entity/player/wide/steve",head=None,more=['item replace entity {me} armor.chest with leather_chestplate[dyed_color=14821416]','item replace entity {me} armor.feet with leather_boots[dyed_color=16777215]'])
    s.tp("m",(x,G,-.55),-90); s.tp("j",(j,G,.85),-90,12+10*math.sin(f*.5)); dust(s,f,j,.85,"dirt",6,.144)
    for i in range(5):                        # sweat
        L=11; q=((f+i*2.2)%L)/L; r=random.Random(int((f+i*2.2)//L)*9+i); s.box(f"sw{i}","light_blue_concrete",(j-.25-.5*q,G+1.75+.5*q-1.1*q*q,.85+(r.random()-.5)*.8),(.055,.055,.055))
    return cam((x+3.7,G+1.0,-3.1),(x+.1,G+1.05,-.1),590,50),50
# ---------------------------------------------------------------- 4 sprint
TR="[trim={{material:\"minecraft:netherite\",pattern:\"minecraft:rib\"}}]"
IR=["armor.legs with iron_leggings"+TR,"armor.feet with iron_boots"+TR,"armor.chest with iron_chestplate"+TR]
@shot(w(4,0)-2,"s07",1500,(X2,-59,0))
def s07(f,s):
    a=w(4,0)-2; b=w(4,2)-1; x=X2-28+.144*min(f-a,b-a)+(.187*(f-b) if f>b else 0); t=lin(f,a,w(4,6)-1)
    if "m" not in s.made: man(s,"m",(x,G,0),-90,face="normal")
    if f==b: s.cmds.append("item replace entity @e[tag=ot2_m,limit=1] armor.head with stick[item_model=\"film:slab_head_angry\"]")
    s.tp("m",(x,G,0),-90,4 if f<b else 10); dust(s,f,x,0,"dirt",10,.187)
    c=cam((x+3.4-2.0*smooth(t),G+.5,-3.6+.2*t),(x,G+1.0,0),600,48,jit(f,.015*(f>b)))
    lab(f,"20.2 km/h",(x,G+2.15,0),w(4,5),c,48,1.15); return c,48
@shot(w(4,6)-1,"s08",1500,(X2,-59,0))
def s08(f,s):
    a=w(4,6)-1; x=X2-15+.187*(f-a); t=lin(f,a,w(5,0)-2)
    if "m" not in s.made: man(s,"m",(x,G,0),-90,face="angry")
    for q,g in((1,w(4,6)+3),(0,w(4,8)),(2,w(4,9)+3)):
        if f==g: s.cmds.append("item replace entity @e[tag=ot2_m,limit=1] "+IR[q].replace("{{","{").replace("}}","}"))
    for i in range(10):
        gs=[g for g in(w(4,6)+3,w(4,8),w(4,9)+3) if f>=g]; u=clamp((f-gs[-1])/9) if gs else 1; yy=[.2,.55,1.1][len(gs)-1] if gs else 0; an=i*.628
        s.box(f"fl{i}","iron_block",(x+math.cos(an)*(.35+.9*u),G+yy+.3*u*math.sin(i*2),math.sin(an)*(.35+.9*u)),(max(.0005,.11*(1-u)),)*3,ry(i*50+f*20))
    s.tp("m",(x,G,0),-90); dust(s,f,x,0,"dirt",10,.187)
    y=keys(f,(a,.75),(w(4,8),.95),(w(4,10)+4,1.3))
    return cam((x+2.7-.4*t,G+y+.1,-1.0+1.3*t),(x,G+y,0),560,50,jit(f,.012)),50
# ---------------------------------------------------------------- 5 railway
X5=X+150
@shot(w(5,0)-2,"s09",11300,(X5,-59,0),post=[f"fill {X+110} {G} 0 {X+234} {G} 0 rail[shape=east_west]"],pre=[f"fill {X+110} {G} 0 {X+234} {G} 0 air"])
def s09(f,s):
    a=w(5,0)-2; b=w(5,6); x=X5+.187*(f-a)*1.0; t=lin(f,a,b)
    if "m" not in s.made: man(s,"m",(x,G,0),-90,face="happy",hold="rail")
    s.tp("m",(x,G,0),-90,14)
    if f>=a:
        n0=int(40*lin(f-1,a+2,b+3)); n=int(40*lin(f,a+2,b+3)); xx=int(math.floor(x))
        for q in range(n0,n): s.cmds.append(f"setblock {X5-34+q} {G} 0 rail[shape=east_west]")
        if (f-a)%9==4: s.cmds.append("swing @e[tag=ot2_m,limit=1] mainhand whack 7t")
        g=int(math.floor(x-.7)); s.cmds.append(f"fill {X5-1} {G} 0 {g} {G} 0 rail[shape=east_west]") if g>=X5-1 else None
    dust(s,f,x,0,"sand",8,.187)
    return cam((x+3.4,G+.55+1.7*smooth(t),-1.7),(x-.8*t,G+.95,0),560,55),55
def cart(s,x,y=0,face="normal",z=0,**pose):
    s.move((x,G+1,z)); s.twin("m",(x-.05,G+.30,z),face,yaw=-90,**pose)
    if "cart" not in s.made:
        s.raw("cart",[f"summon item_display {x} {G+.05} {z} {{Tags:[\"ot2\",\"ot2_ca\"]}}",f"summon minecart {x} {G+.05} {z} {{Tags:[\"ot2\",\"ot2_cart\"],NoGravity:1b,Rotation:[90f,0f]}}","ride @e[tag=ot2_cart,limit=1] mount @e[tag=ot2_ca,limit=1]"])
    s.tp("ca",(x-.45,G+.05,z),0)
@shot(w(5,6),"s10",11300,(X5,-59,0))
def s10(f,s):
    a=w(5,6); x=X5+.2667*(f-a); t=lin(f,a,w(6,0)-2); up=ss(f,w(5,8),w(5,8)+10); cart(s,x,face="happy" if f<w(5,10) else "wide",la=25+135*up+8*math.sin(f*.6)*up,ra=25+135*up+8*math.sin(f*.6+1)*up,lo=8+14*up,ro=8+14*up,lean=6*math.sin(f*.3),hp=-8*up)
    dust(s,f,x-.4,0,"sand",8,.2667)
    c=cam((x+2.9-.9*t,G+.5+.2*t,-2.2-.5*t),(x,G+.85,0),580,52,jit(f,.012)); lab(f,"28.8 km/h",(x,G+1.95,0),w(5,10),c,52,1.15); return c,52
@shot(w(6,0)-2,"s11",11300,(X5,-59,0))
def s11(f,s):
    a=w(6,0)-2; x=X5+15+.2667*(f-a); o=w(6,3); r=x-.147*(o+7-f); t=lin(f,a,w(7,0)-2); z2=ss(f,o+18,o+40)
    cart(s,x,face="happy" if f<o+5 else "sad",la=22,ra=22,lo=10,ro=10,hy=keys(f,(o-2,0),(o+6,-40),(o+18,0),(o+26,0),(o+38,-48)),hp=keys(f,(o+18,0),(o+34,10)),lean=10*ss(f,o+20,o+34))
    if "bolt" not in s.made: man(s,"bolt",(r,G,-1.7),-90,skin="minecraft:entity/player/wide/zuri",head=None,more=['item replace entity {me} armor.chest with leather_chestplate[dyed_color=16766720]','item replace entity {me} armor.legs with leather_leggings[dyed_color=1613610]','item replace entity {me} armor.feet with leather_boots[dyed_color=16766720]'])
    s.tp("bolt",(r,G,-1.7),-90,-4); dust(s,f,r,-1.7,"sand",10,.414)
    c=cam((x+2.6-.6*z2,G+.8+.3*z2,-4.9+2.2*z2),(x+.5-.4*z2,G+1.05+.1*z2,-.9+.9*z2),590,52); lab(f,"44.7 km/h",(r,G+2.35,-1.7),o,c,50,1.1); return c,50
# ---------------------------------------------------------------- 7 the boat
X7=X+290
@shot(w(7,0)-2,"s12",3000,(X7,-59,0),mob=0)
def s12(f,s):
    a=w(7,0)-2; hit=w(7,5)+3; p5=w(7,4); t=lin(f,a,w(7,9))
    s.twin("m",(X7-.2,G,1.75),"happy" if f<hit+3 else "wide",yaw=180-25,hy=-10,hp=keys(f,(p5-6,-6),(p5,-22),(hit-3,-15),(hit+2,16)),la=keys(f,(w(7,2)-6,10),(w(7,2),150),(hit-5,150),(hit,30)),ra=keys(f,(w(7,2)-6,10),(w(7,2),150),(hit-5,150),(hit,30)))
    s.shadow("sh",(X7-.2,G+.02,1.75),.45)
    # the recipe: five planks in a U, then they fall together into the boat
    m=in2(f,hit-7,hit)
    for i,(dx,dy) in enumerate(((-1,1),(1,1),(-1,0),(0,0),(1,0))):
        on=pop(f,p5-8+i*2,p5-2+i*2) if f>=p5-8+i*2 else 0
        k=.56*on*(1-.5*m) if f<hit else .0005
        s.box(f"pl{i}","oak_planks",(X7+.1+dx*.62*(1-m*.6),G+(2.3+dy*.62)*(1-m)+.4*m+.05*math.sin(f*.2+i),-.1),(k,)*3)
    if f<hit: boat(s,(X7+.1,-90,-.1),rower=False,yaw=-60)
    else: boat(s,(X7+.1,G+.02+fall(f+9,hit+9,.0)+.22*max(0,math.sin((f-hit)/7*math.pi))*(f<hit+7),-.1),rower=False,yaw=-60,roll=8*math.exp(-(f-hit)/6)*math.sin((f-hit)*.8))
    for i in range(16):
        q=random.Random(i); u=clamp((f-hit)/16); g=.13*(1-u) if f>=hit else .0005; an=i/16*6.28; s.box(f"cr{i}","snow_block",(X7+.1+math.cos(an)*(1+1.6*u*(.6+q.random())),G+.05+4*u*(1-u)*(.3+.5*q.random()),-.1+math.sin(an)*(.9+1.4*u)),(max(g,.0005),)*3,ry(i*40+f*9))
    return cam((X7+.7-.7*t,G+1.0,-5.2+.6*t),(X7,G+1.35,0),610,54,shake(f,hit,.14)),50
@shot(w(7,9),"s13",3000,(X7,-59,0))
def s13(f,s):
    a=w(7,9); b=w(8,0)-2; u=max(0,f-a-6); x=X7+.5*.035*u*u; s.move((x,G+1,0)); t=lin(f,a,b)
    ph=u*u*.012+u*.12
    boat(s,(x,G+.02,0),ph=ph,pitch=2*math.sin(ph),face="normal" if f<w(7,10) else "angry"); spray(s,f,x,14,power=clamp(u/20)+.01)
    e=(X7+4.6,G+.55,-1.9); 
    return cam((X7+3.6+.93*(x-X7)*1.0,G+.6,-2.4+.3*t),(x,G+.95,0),580,55,jit(f,.02*t)),55
@shot(w(8,0)-2,"s14",3000,(X+275,-59,0))
def s14(f,s):
    a=w(8,0)-2; x=X+270+Q*(f-a); s.move((x,G+1,0))
    boat(s,(x,G+.02+.03*math.sin(f*1.3),0),ph=f*.55,pitch=2*math.sin(f*.55),roll=1.2*math.sin(f*.8),nohead=True); wind(s,f,x+6,14,near=1.6)
    j=jit(f,.025); 
    return cam((x+.02,G+1.62+j[0],j[1]),(x+5,G+.75,0),600,72),72
@shot(w(8,5)-1,"s15",3000,(X+400,-59,0))
def s15(f,s):
    a=w(8,5)-1; m=a+22; x=X+400+Q*(f-m); s.move((x,G+1,0))
    boat(s,(x,G+.02,0),ph=f*.55,pitch=3); spray(s,f,x,18,power=1.6)
    # low beside the track: the boat grows out of the distance, passes, and the camera swings after it
    ax=X+400+max(-30,min(x-X-400,60))
    fov=round(keys(f,(a,34),(m-7,40),(m-1,68),(m+5,60),(m+13,40)))
    return cam((X+400.8,G+.75,-3.0),(ax,G+.95,0),560,fov,shake(f,m,.2,12)),fov
# ---------------------------------------------------------------- 9 eighty-one
X9=X+330
SP=sorted([(i,j) for i in range(9) for j in range(9)],key=lambda q:(max(abs(q[0]-4),abs(q[1]-4)),math.atan2(q[1]-4,q[0]-4)))
@shot(w(9,0)-2,"s16",4000,(X9,-59,0),mob=0)
def s16(f,s):
    a=w(9,0)-2; e=w(9,7); b=w(10,0)-2; go=ss(f,e-6,e+6); s.move((X9,G+1,0))
    s.twin("m",(X9-.55*go,G,-1.0*1),"normal" if f<e else "wide",yaw=180-0,hy=keys(f,(e+4,0),(e+12,-28),(b,28)),hp=keys(f,(a,18),(w(9,4),8),(e,8),(e+8,-30)),la=50,ra=50,lo=-6,ro=-6)
    s.shadow("sh",(X9-.55*go,G+.02,-1.0),.45)
    s.box("blue","blue_ice",(X9-.55*go,G+1.02+.03*math.sin(f*.2),-1.62),(.52,)*3,ry(f*1.5))
    for n,(i,j) in enumerate(SP):
        st=e-3+n*.24; g=.40*pop(f,st,st+7) if f>=st else .0005
        u=out3(f,st,st+8); tx,ty,tz=X9+(i-4)*.47,G+.27+j*.47,1.0
        s.box(f"i{n}","ice" if (i+j)%2 else "packed_ice",(X9-.3+(tx-X9+.3)*u,G+1.2+(ty-G-1.2)*u,-1.2+(tz+1.2)*u),(max(g,.0005),)*3)
    c=cam((X9-.2+.2*go,G+1.35+.15*go,-4.2-3.0*go),(X9-.0*go,G+1.35+.55*go,0),540,50); lab(f,"81 ice",(X9,G+4.75,1),e+12,c,50,1.2); return c,50
# ---------------------------------------------------------------- 10 one second of track
@shot(w(10,0)-2,"s17",4000,(X+300,-59,0))
def s17(f,s):
    a=w(10,0)-2; b=w(10,5)-1; t=lin(f,a,b); x0=X+300; u=lin(f,a+2,b-3); x=x0+72.7*u; s.move((x0+36,G+1,0))
    # the strip lights up behind the boat
    s.box("strip","gold_block",(x0+72.7*u/2,G+.015,0),(max(.01,72.7*u),.03,7))
    for i in(0,1): s.box(f"en{i}","white_concrete",(x0+72.7*(i*u),G+.6,0),(.35,1.2,8.6))
    boat(s,(x,G+.05,0),ph=f*.55,k=1.35); 
    c=cam((x0-9-3*t,G+7+5*t,-3.5),(x0+17,G+.5,0),560,58); lab(f,"72.7 m",(x0+15,G+2.6,0),w(10,2),c,58,1.25); return c,58
X10=X+350
TW=[f"fill {X10-4} {G} 14 {X10+4} {G+72} 22 ice"]+[f"fill {X10-4} {G+y} 14 {X10+4} {G+y} 22 packed_ice" for y in range(9,72,9)]
@shot(w(10,5)-1,"s18",4000,(X10,-59,10),mob=0,pre=[f"fill {X10-12} {G} 8 {X10+12} {G+25} 26 air",f"fill {X10-12} {G-1} 4 {X10+12} {G-1} 26 snow_block"]+[f"fill {X10-34} {G} {z} {X10+14} {G+38} {z+12} air replace {b}" for z in(-31,-18,-5) for b in("#leaves","#logs")]+TW)
def s18(f,s):
    a=w(10,5)-1; b=w(11,0)-2; t=lin(f,a,b); r=ss(f,a+3,b-6)
    s.twin("m",(X10-1.6,G,8.2),"wide",yaw=20-12,hy=0,hp=keys(f,(a,0),(a+14,-52)),la=5,ra=5,lo=5,ro=5); s.shadow("sh",(X10-1.6,G+.02,8.2),.45)
    e=(X10-2.6-9*r,G+1.1+25*r,3.9-48*r); y=G+3.0+31*r
    c=cam(e,(X10-1.0*(1-r),y,14-3*(1-r)),560,66); lab(f,"5,913 ice",(X10,G+30,14),w(10,7),c,66,1.4); return c,66
# ---------------------------------------------------------------- 11 the pig
@shot(w(11,0)-2,"s19",11400,(X+262,-59,0),post=[f"fill {X10-4} {G} 14 {X10+4} {G+72} 22 air"])
def s19(f,s):
    a=w(11,0)-2; x=X+300+Q*(f-a); s.move((x,G+1,0)); b=w(11,3)-3; r=ss(f,b-6,b+12); e=TOTAL; z=ss(f,w(11,4)-2,w(11,7)+4)
    boat(s,(x,G+.02+.03*math.sin(f*1.3),0),ph=f*.55,pitch=2+2*math.sin(f*.55),roll=1.2*math.sin(f*.8),hy=0); spray(s,f,x,18); wind(s,f,x,12,near=2.6)
    pig(s,x,y=.27,back=.76,yaw=-90,head=-90-85*ss(f,w(11,5),w(11,6)+4))
    an=math.radians(keys(f,(a,8),(b-6,14),(b+14,112))); R=3.3-.2*r-.75*z
    m=V(x+.15-.72*r,G+1.15-.1*r,0)
    return cam((m[0]+R*math.cos(an),G+1.15+.75*r-.25*z,-R*math.sin(an)),m,560,55,jit(f,.02)),55
SH.sort(key=lambda q:q[0])
