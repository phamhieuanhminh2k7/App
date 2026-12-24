import sys,shutil,json; F="research/night of roles/fresh trials/t1a_salt"
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0,f"{F}/code"); import flow
if __name__=="__main__":
    shutil.copytree(f"{F}/code/runs/salt2",f"{F}/code/runs/salt3")
    r=flow.Run("salt3"); P=flow.jload(f"{r.dir}/plan.json"); P["phrases"][5]["place"]="low"; flow.jdump(P,f"{r.dir}/plan.json"); r.build()
    with flow.safe.heavy("fresh trial t1a: check"): bad,found=r.check()
    flow.video(r,f"{F}/salt.mp4")
    flow.look(r,f"{F}/every.png")
    flow.look(r,f"{F}/stills4.png",[2.5,12.6,24.5,30.5],width=300,cols=4)
