# writes film.json
import json, numpy as np
F=json.load(open('../facts.json')); W=json.load(open('../../tool/world.json',encoding='utf-8'))['countries']
L=F['line_1902_west_to_coast']; BT=F['bir_tawil_corners_clockwise']; COAST=F['hala_ib_coast_north_to_south_rough']
tri=L[L.index([34.0799,22.0]):]+[[36.3,23.15],[37.6,22.4],[37.6,21.99],[36.877,21.994]]
SPOT=[33.65,21.875]
Y,G,R="#ffc53a","#2fcf8c","#ff4d43"   # Egypt, Sudan, nobody: never changed
ten=[[34.483,22.137],[35.248,22.014],[35.134,22.251],[35.831,22.153],[36.414,22.139],[35.146,22.478],[35.913,22.39],[35.115,22.717],[35.79,22.639],[35.606,22.888]]
# every country lights up, a wave that closes in on the spot
def v(p):
    a,b=np.radians(p); return np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)])
near=sorted(W,key=lambda k:-np.arccos(np.clip(v(W[k]['at'])@v(SPOT),-1,1)))
near=[k for k in near if k!='AQ']
TINTS=["#5f8fd0","#7aa6da","#4f7bbd","#8fb4de"]
def wave(t0,step,until,n=8):
    o=[]; grp=np.array_split(np.array(near),n)
    for i,g in enumerate(grp):
        for j in range(2):
            who=[str(x) for x in g[j::2]]
            if who: o.append({"do":"paint","who":who,"color":TINTS[(i*2+j)%4],"alpha":.75,"at":round(t0+step*i+j*step*.5,2),"until":until,"take":.35,"fade":.6})
    return o
def paint(who,color,at,until=None,alpha=.6,**k):
    d={"do":"paint","color":color,"alpha":alpha,"at":at,**k}
    d["area" if who in("tri","bt") else "who"]=who
    if until is not None: d["until"]=until
    return d
def lab(text,place,at,until=None,kind="tag",**k):
    d={"do":"label","text":text,"place":place,"at":at,"kind":kind,**k}
    if until is not None: d["until"]=until
    return d
def icon(name,place,at,until=None,**k):
    d={"do":"icon","name":name,"place":place,"at":at,**k}
    if until is not None: d["until"]=until
    return d
T=[]
# 1. the globe: everything is claimed, but one spot
T+=wave(.2,.34,5.5)
T.append(paint("bt",R,0,"Sudan's",alpha=.97,take=.1,land=True,fade=.05))
T.append({"do":"dot","place":SPOT,"color":R,"pulse":True,"size":28,"at":.05,"until":"In"})
T.append(icon("question",SPOT,"Not","It sits",size=190,color=R,dy=-60))
# 2. between Egypt and Sudan
T.append(paint("Egypt",Y,"between","In+0.4",alpha=.62,**{"from":SPOT},take=.8))
T.append(paint("Sudan",G,"and Sudan","In+0.4",alpha=.62,**{"from":SPOT},take=.8))
T.append(paint("bt",R,"between","Then+0.3",alpha=.97))
T+=[paint("Egypt",Y,"In","Then+0.3",alpha=.36),paint("Sudan",G,"In","Then+0.3",alpha=.36)]
T.append(lab("EGYPT",[30.2,25.6],"Egypt","In+0.3",kind="country",size=92))
T.append(lab("SUDAN",[30.6,17.6],"Sudan.","In+0.3",kind="country",size=92))
# 3. 1899: one straight line
T.append(lab("1899",[31.2,23.6],"1899","Then",kind="country",size=190,color=Y))
T.append({"do":"line","points":[[25,22],[36.877,21.994]],"curve":"parallel","color":Y,"width":24,"at":"one straight-0.3","by":{"1":"after desert-0.1"},"until":"Egypt says"})
# 4. 1902: the second line, drawn as it is named
T.append({"do":"title","text":"1902","color":G,"size":180,"y":300,"at":"1902","until":"It dips"})
T.append(icon("person",[33.62,21.84],"tribes","It dips",size=200,color=Y))
T.append(icon("person",[33.62,22.29],"living","It dips",size=200,color=G))
T.append({"do":"line","points":[[32.15,22],L[1]],"curve":"parallel","color":G,"width":24,"at":"second-0.2","by":{"1":"after drawn+0.2"},"until":"Egypt says"})
T.append({"do":"line","points":L[1:],"curve":"parallel","color":G,"width":24,"at":"It dips","until":"Egypt says",
  "by":{"1":"after down","3":"bends","9":"up+0.25","14":"after here#3+0.15"}})
T.append(paint("bt",R,"It dips","So now",alpha=.9))
# 5. two maps
def themap(a,b,egy):
    ln={"do":"line","points":[[31.5,22],[36.877,21.994]] if egy else L,"curve":"parallel","color":"#ffd966" if egy else "#7dffc8","width":20,"at":a,"take":.7,"until":b,"fade":.2}
    t=Y if egy else G; s=G if egy else Y
    return [paint("Egypt",Y,a,b,alpha=.5,take=.35,fade=.25),paint("Sudan",G,a,b,alpha=.5,take=.35,fade=.25),
            ln,{"do":"outline","area":"bt","color":"#ffffff","width":7,"at":a,"until":b,"take":.5},
            paint("tri",t,a,b,alpha=.97,take=.5,**{"from":[34.1,22.0]},fade=.25),paint("bt",s,a,b,alpha=.97,take=.5,fade=.25)]
T+=[paint("tri","#ffffff","So now","Egypt says",alpha=.35),paint("bt","#ffffff","So now","Egypt says",alpha=.35)]
T+=themap("Egypt says","Sudan says",True)
T.append({"do":"title","text":"EGYPT'S MAP","color":Y,"size":100,"y":330,"at":"Egypt says","until":"Sudan says-0.3"})
T+=themap("Sudan says","Why+0.3",False)
T.append({"do":"title","text":"SUDAN'S MAP","color":G,"size":100,"y":330,"at":"Sudan says","until":"Why"})
# 6. the triangle
T.append(paint("tri",G,"Why+0.3","But",alpha=.85,take=.2))
T.append(paint("bt",R,"Why+0.3","So Egypt",alpha=.97))
T.append({"do":"line","points":[[36.877,21.996]]+L[L.index([34.0799,22.0]):],"curve":"parallel","color":"#ffffff","width":10,"at":"this triangle-0.2","by":{"1":"after triangle"},"until":"Both"})
for i,p in enumerate(ten):
    a=30.15+.1*i
    T.append({"do":"carry","who":"bt","to":p,"color":R if i%2 else "#ff948a","alpha":.92,"raise":.4,"at":round(a,2),"take":.45,"until":"coast","fade":.3})
T.append({"do":"title","text":"10 ×","color":"#ffffff","size":190,"y":340,"at":"times","until":"coast"})
T.append({"do":"line","points":[[37.35,21.9],[36.85,22.5],[36.55,22.9],[36.0,23.45]],"color":"#ffffff","width":8,"dash":True,"head":"ship","size":170,"at":"and it","by":{"3":"after Sea+0.4"},"until":"But"})
T.append(lab("Red\nSea",[36.6,23.3],"Red","But",kind="sea",size=96))
# 7. both want it, and the price
T.append(icon("flag",[35.0,22.12],"Both","give+0.6",size=230,color=Y,how="drop"))
T.append(icon("flag",[35.65,22.12],"want","whoever",size=230,color=G,how="drop"))
T.append(paint("tri",Y,"whoever","So Egypt",alpha=.95,take=.6,**{"from":[35.0,22.2]}))
T.append({"do":"outline","area":"bt","color":"#ffffff","width":14,"at":"give","until":"So Egypt","take":1.1})
# 8. the hot potato
T.append(paint("Egypt",Y,"So Egypt","In 2014",alpha=.55))
T.append(paint("Sudan",G,"So Egypt","In 2014",alpha=.55))
T.append(paint("tri",Y,"So Egypt","In 2014",alpha=.55))
S_,N_=[33.65,21.42],[33.65,22.34]
T.append({"do":"carry","who":"bt","to":S_,"color":G,"alpha":1,"raise":7,"at":"says it's","take":.6,"until":"And Sudan says","fade":.02})
T.append(paint("bt",R,"So Egypt","says it's",alpha=.98,take=.1,fade=.02))
T.append({"do":"carry","who":"bt","from":S_,"to":N_,"color":Y,"alpha":1,"raise":7,"at":"And Sudan says","take":.75,"until":"In 2014","fade":.02})
T.append(lab("YOURS!",[33.65,22.2],"says it's","And Sudan says",size=88,color=Y))
T.append(lab("NO, YOURS!",[33.65,21.66],"says it's#2","In 2014",size=88,color=G,side="down"))
# 9. a man from America
T.append(paint("bt",R,"In 2014",alpha=.98,take=.05))
T.append(paint("US","#ffffff","In 2014","daughter",alpha=.8,take=.3))
T.append({"do":"line","points":[[-78,37.6],SPOT],"curve":"great","arc":1300,"color":"#ffffff","width":10,"head":"plane","size":150,"at":"2014","by":{"1":"after even"},"until":"flag+0.1"})
T.append(icon("flag",[33.45,21.86],"flag","Two thousand",size=360,color="#b57bff",how="drop",take=.4))
T.append(icon("person",[33.9,21.86],"daughter","Two thousand",size=250,color="#b57bff"))
T.append(icon("crown",[33.9,21.86],"princess","Two thousand",size=210,color="#ffe27a",how="drop",dy=-240,take=.4))
T.append(icon("cross",[33.75,21.87],"Nobody","Two thousand",size=330,color=R,dy=10))
# 10. nobody wants it; back to the globe
T.append({"do":"number","from":0,"to":2060,"after":" km²","at":"Two thousand","lands":"kilometres","y":360,"size":150,"until":"nobody wants"})
T+=wave(51.9,.17,None,8)
T.append({"do":"dot","place":SPOT,"color":R,"pulse":True,"size":28,"at":"still"})
T.append(icon("question",SPOT,"wants",size=190,color=R,dy=-60))

for d in T:
    if d.get("until")=="In 2014": d["fade"]=.01
    if d["do"]=="dot" and d["at"]==.05: d["at"]=0; d["take"]=.01
def cam(at,look,wide,take=1.6,**k): return {"at":at,"look":look,"wide":wide,"take":take,**k}
C=[cam(0,[30,19],10800,drift=3),
   cam(3.55,[33.6,21.7],2000,2.3),
   cam("In-0.1",[31.3,22.0],1300,1.7),
   cam("Then",[33.35,22.0],230,2.0),
   cam(18.7,[33.65,21.9],200,1.1),
   cam(20.45,[34.75,22.45],260,1.35,drift=0),
   cam("So now",[34.95,22.3],430,1.4),
   cam("Why",[35.4,22.45],370,1.6),
   cam("But",[34.65,22.25],470,1.4),
   cam("give",[33.65,21.88],230,1.7),
   cam("In 2014",[-22,30],12500,0,cut=True,drift=2),
   cam("American",[33.68,21.93],180,2.9,drift=2),
   cam(51.7,[30,19],10800,3.0,drift=3)]
json.dump({"style":"night","words":"../words.json","shapes":{"tri":tri,"bt":BT},"camera":C,"things":T},open('film.json','w'),indent=0)
