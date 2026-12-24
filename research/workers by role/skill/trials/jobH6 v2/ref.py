# the designer's tiny known good result: tries the checks; never shown to a worker
import json
from check import check
from job import *
def box(k):
    w,h,p=KINDS[k]; return [["rect",p[i%len(p)],"wood",-w/2,-h,w,h] for i in range(max(3,len(p)))]
rows=[]
def r(who,do,s,e,x=None): rows.append(dict(who=who,do=do,start=s,end=e,**({"x":x} if x is not None else {})))
for i,x in enumerate((300,210,130,30)): r(f"attacker{i+1}","walk",.6,4.4,x)
r("ram","walk",.6,4.4,-170)
for i in (1,2,3): r(f"archer{i}","aim",5.2,7)
r("archer1","shoot",9.6,10.5); r("attacker4","fall",11,12,20)
r("gate","open",18.6,19.5); r("bridge","lower",18.6,20.5); r("horse","walk",20.6,26.4,-950); r("gate","close",25,26)
r("attacker1","walk",28.1,31.9,1200); r("attacker2","walk",28.1,31.9,1125); r("attacker3","walk",28.1,31.9,1050); r("ram","walk",28.1,31.9,1470)
r("ram","hit",33,34); r("gate","crack",34,35)
r("ladder","walk",38.1,41,965); r("ladder","raise",41,42)
r("archer1","fall",43,44.5,810)
r("ram","hit",47.6,49); r("gate","break",49,50)
r("king","walk",52.1,55.4,1270)
A=["attacker1","attacker2","attacker3","attacker4"]
S={1:A+["ram"],2:["bridge","archer1","archer2","archer3"],3:["archer1","attacker4"],4:["attacker4"],5:["gate","bridge","horse"],6:["horse","gate"],7:["attacker1","attacker2","attacker3","ram","bridge"],8:["ram","gate"],9:["ladder","tower_left"],10:["archer1","tower_left"],11:["ram","gate"],12:["king","gate"],13:["gate"]}
ref={"drawings":{k:box(k) for k in KINDS},"actions":rows,"show":[{"line":i,"show":v} for i,v in S.items()]}
for x in check(json.dumps(ref)): print(x)
print("empty:",len(check("{}")))
