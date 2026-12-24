import sys; F="research/night of roles/fresh trials/t1a_salt"
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0,f"{F}/code"); import flow
r=flow.Run("salt2"); r.build()
with flow.safe.heavy("fresh trial t1a: check"): r.check()
flow.look(r,f"{F}/every.png")
if __name__=="__main__": pass
