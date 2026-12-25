p="shots.py"; t=open(p).read()
def r(a,b):
    global t
    assert t.count(a)>=1,a; t=t.replace(a,b)
r('''        man(s,"m",(x,G,z),-90,face=face); s.made["m"].append("ride @e[tag=ot2_m,limit=1] mount @e[tag=ot2_cart,limit=1]")
''','')
r('def cart(s,x,y=0,face="normal",z=0):','def cart(s,x,y=0,face="normal",z=0,**pose):\n    s.move((x,G+1,z)); s.twin("m",(x-.05,G+.30,z),face,yaw=-90,**pose)')
r('cart(s,x,face="happy"); s.move((x,G+1,0))','up=ss(f,w(5,8),w(5,8)+10); cart(s,x,face="happy" if f<w(5,10) else "wide",la=25+135*up+8*math.sin(f*.6)*up,ra=25+135*up+8*math.sin(f*.6+1)*up,lo=8+14*up,ro=8+14*up,lean=6*math.sin(f*.3),hp=-8*up)')
r('''    if f==w(5,10): s.cmds.append("item replace entity @e[tag=ot2_m,limit=1] armor.head with stick[item_model=\\"film:slab_head_wide\\"]")
''','')
a=t.index('    a=w(6,0)-2; x=X5+15'); b=t.index('    if "bolt" not in s.made')
t=t[:a]+'''    a=w(6,0)-2; x=X5+15+.2667*(f-a); o=w(6,3); r=x-.147*(o+7-f); t=lin(f,a,w(7,0)-2); z2=ss(f,o+18,o+40)
    cart(s,x,face="happy" if f<o+5 else "sad",la=22,ra=22,lo=10,ro=10,hy=keys(f,(o-2,0),(o+6,-40),(o+18,0),(o+26,0),(o+38,-48)),hp=keys(f,(o+18,0),(o+34,10)),lean=10*ss(f,o+20,o+34))
'''+t[b:]
a=t.index('    if f==o: s.cmds.append'); b=t.index('    c=cam((x+3.4,G+.8,-5.0)')
t=t[:a]+t[b:]
r('c=cam((x+3.4,G+.8,-5.0),(x+.35,G+1.0,-.9),590,50)','c=cam((x+2.6-.6*z2,G+.8+.3*z2,-4.9+2.2*z2),(x+.5-.4*z2,G+1.05+.1*z2,-.9+.9*z2),590,52)')
r('-5.0+.5*t),(x-.1,G+1.05,0),600,50','-6.0+.5*t),(x-.1,G+1.0,0),600,50')
r('G+1.2+.03*math.sin(f*.2),-1.62','G+1.02+.03*math.sin(f*.2),-1.62'); r('la=62-0*go,ra=62','la=50,ra=50')
r('26 snow_block"]+TW','26 snow_block"]+[f"fill {X10-34} {G} {z} {X10+14} {G+38} {z+12} air replace {b}" for z in(-31,-18,-5) for b in("#leaves","#logs")]+TW')
open(p,"w").write(t)
