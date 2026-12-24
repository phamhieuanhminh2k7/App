import sys,re
sys.path.insert(0,"tools"); from role_run import call
F="research/night of roles/fresh trials/t3b"
run,role,model,pf,out=sys.argv[1:6]
r=call(F+"/"+run, role, model, open(F+"/"+pf,encoding="utf-8").read(), F+"/"+out, timeout=900, system="You are a careful senior front-end animator. Answer with only what is asked.")
if r["ok"]:
    t=re.sub(r"^\s*```\w*\n|\n```\s*$","",r["text"].strip())
    open(F+"/"+out,"w",encoding="utf-8").write(t)
print(role,r["ok"],r["dollars"],r["seconds"],r["error"],len(r.get("text") or ""))
