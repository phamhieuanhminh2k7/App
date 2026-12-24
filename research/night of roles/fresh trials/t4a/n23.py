exec(open('research/night of roles/fresh trials/t4a/apply.py',encoding='utf-8').read())
WARMER={"sky":"orange","blue":"wine","green":"brown","night":"wine","black":"brown","paper":"cream"}
F=_b.build("v0"); st=[0]+[max(0,round(F.W[p["ids"][0]]["s"]*30)-2) for p in F.phrases()["phrases"][1:]]+[F.n]
def ch2(p):
    for n in (7,8,9): p["phrases"][n-1]["ground"]=WARMER[p["phrases"][n-1]["ground"]]
a,b=st[6],st[9]; print("screens 7-9 frames",a,b)
run('v1','v2',ch2,[("ground",a,b+8),("word ",a,b)],[14.0,15.5,18.5],'note 2.png',[14.0,18.5])
def ch3(p): p["phrases"][8]["beside_on"]={"house":"taller"}
a,b=st[8],st[9]; print("screen 9",a,b)
run('v2','v3',ch3,[("beside ",a,b+20),("thing size/place",a,b+20)],[17.5,18.0,19.0],'note 3.png',[17.5,19.0])
