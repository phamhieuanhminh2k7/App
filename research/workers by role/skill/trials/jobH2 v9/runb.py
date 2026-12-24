import sys, json, time
H=sys.argv[1]; sys.path.insert(0,"tools"); sys.path.insert(0,H)
from role_run import call_many
from rows import *
from orders import *
J=Job()
def place(role,prompt,out):
    open(f"{H}/b_{role}_order.txt","w",encoding="utf-8").write(prompt)
    r=call_many([{"role":role,"model":"haiku","prompt":prompt,"out":f"{H}/{out}","timeout":600}],run=f"{H}/run_b")[0]
    print(r["ok"],r["error"],r["dollars"],r["seconds"]); return r
def score(rows_file,drawings_file="b_drawer1.txt",job=None):
    job=job or J
    S,notes=compile_rows(job,load(f"{H}/{rows_file}"),load(f"{H}/{drawings_file}")["drawings"]); return checks(job,S),notes,S
if __name__=="__main__":
    if sys.argv[2]=="place": place("placer",order_placer(J),"b_placer1.txt")
    else:
        F,notes,_=score(sys.argv[3]); print(len(F),notes); print(say(F,40))
