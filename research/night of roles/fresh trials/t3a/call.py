import sys; sys.path.insert(0,"tools"); from role_run import call
F="research/night of roles/fresh trials/t3a"; side,role,pf,out=sys.argv[1:5]
r=call(f"{F}/{side}/run",role,"sonnet",open(f"{F}/{pf}",encoding="utf-8").read(),f"{F}/{out}",timeout=600)
print(r["ok"],r["dollars"],r["seconds"],r["error"])
