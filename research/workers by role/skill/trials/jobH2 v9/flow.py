# python flow.py HOME score|repairA|repairC|fixA|fixC ...   (one-call ways)
import sys, json, time
H=sys.argv[1]; sys.path.insert(0,"tools"); sys.path.insert(0,H)
from role_run import call_many
from orders import *
MODEL={"a":"haiku","c":"sonnet"}
def score(J,path):
    try:
        F=load(path); S=compile_free(J,F); return checks(J,S),S,F
    except Exception as e: return [(0,"file",f"the file cannot be read: {type(e).__name__} {e}"[:200],"parse")]*1,None,None
def count(F): return 999 if F and F[0][3]=="parse" and F[0][1]=="file" else len(F)
def repair(J,w,old,out,wish=None):
    F,_,_=score(J,old); text=open(old,encoding="utf-8").read()
    head=order_full(J)
    ask=(f"\n\nYOUR EARLIER ANSWER:\n{text}\n\n"+(f"THE USER ASKS FOR A CHANGE: {wish}\n" if wish else "")+
         (f"FAULTS FOUND BY THE PROGRAM:\n{say(F)}\n" if F else "")+"Change only what these need. Answer with the whole JSON object.")
    r=call_many([{"role":"fix" if wish else "repair","model":MODEL[w],"prompt":head+ask,"out":out,"timeout":600}],run=f"{H}/run_{w}{'_fix' if wish else ''}")[0]
    print(w,r["ok"],r["error"],r["dollars"],r["seconds"])
if __name__=="__main__":
    op=sys.argv[2]; w=sys.argv[3]; J=Job()
    if op=="score":
        F,_,_=score(J,sys.argv[4]); print(len(F),count(F)); print(say(F,40))
    elif op=="repair": repair(J,w,f"{H}/{w}_whole1.txt",f"{H}/{w}_whole2.txt")

WISH="The painting hangs in the Archive now, not the Gallery (at x 250, y 345). Narrator line 8 now says \"Midnight. The thief reaches the archive, where the painting hangs.\" The thief takes it from there, and it is there that a guard finds the empty frame."
def fix(w):
    J=Job("archive")
    old=f"{H}/c_whole2.txt" if w=="c" else f"{H}/a_keep.txt"
    F,_,_=score(J,old); print("old file against the new wish:",len(F)); repair(J,w,old,f"{H}/{w}_fix1.txt",wish=WISH)
    F,_,_=score(J,f"{H}/{w}_fix1.txt"); print(len(F)); print(say(F))
if __name__=="__main__" and sys.argv[2]=="fix": fix(sys.argv[3])
