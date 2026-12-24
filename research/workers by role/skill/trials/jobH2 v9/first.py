import sys, time
sys.path.insert(0,"tools"); H=sys.argv[1]; sys.path.insert(0,H)
from role_run import call_many
from orders import *
J=Job()
for way,model,prompt in ((sys.argv[2],None,None),):
    pass
w=sys.argv[2]
model,prompt,role={"a":("haiku",order_full(J),"whole"),"c":("sonnet",order_full(J),"whole"),"b":("sonnet",order_drawer(J),"drawer")}[w]
open(f"{H}/{w}_order.txt","w",encoding="utf-8").write(prompt)
r=call_many([{"role":role,"model":model,"prompt":prompt,"out":f"{H}/{w}_{role}1.txt","timeout":600}],run=f"{H}/run_{w}")[0]
print(w,r["ok"],r["error"],r["dollars"],r["seconds"])
