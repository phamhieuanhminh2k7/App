import sys, json
H=sys.argv[1]; sys.path.insert(0,"tools"); sys.path.insert(0,H)
from runb import *
from flow import WISH
J2=Job("archive"); old=load(f"{H}/b_placer2.txt")
F,n,_=score("b_placer2.txt",job=J2); print("old rows + new sheet, code only:",len(F),n); print(say(F))
p=order_placer(J2)+f"\n\nYOUR EARLIER ANSWER:\n{json.dumps(old,separators=(',',':'))}\n\nTHE USER ASKS FOR A CHANGE: {WISH}\nChange only what this needs; every other row stays letter for letter. Answer with the whole JSON object.\n"
open(f"{H}/b_fix_order.txt","w",encoding="utf-8").write(p)
r=call_many([{"role":"fix","model":"haiku","prompt":p,"out":f"{H}/b_fix1.txt","timeout":600}],run=f"{H}/run_b_fix")[0]; print(r["ok"],r["dollars"],r["seconds"])
new=load(f"{H}/b_fix1.txt")
# code keeps every row the wish may not touch
may=lambda m:(m["who"]=="thief" and float(m["start"])>=33) or (m["who"].startswith("guard") and float(m["end"])>=57)
merged={"moves":[m for m in old["moves"] if not may(m)]+[m for m in new["moves"] if may(m)],"painting":new["painting"],
        "show":{**old["show"],**{k:new["show"][k] for k in ("8","9","13") if k in new["show"]}}}
json.dump(merged,open(f"{H}/b_fixed.txt","w",encoding="utf-8"),separators=(",",":"))
F,n,S=score("b_fixed.txt",job=J2); print("after:",len(F),n); print(say(F))
print("changed rows:",[m for m in merged["moves"] if m not in old["moves"]])
