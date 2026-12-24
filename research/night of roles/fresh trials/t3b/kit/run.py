import sys,subprocess
sys.path.insert(0,"engine"); import safe
F="research/night of roles/fresh trials/t3b"
d,what,files=sys.argv[1],sys.argv[2],sys.argv[3:]
subprocess.run([sys.executable,F+"/kit/build.py",d]+files,check=True)
with safe.heavy("fresh trial t3b: "+what):
    a=["node",F+"/kit/shot.mjs",d+"/page.html"]
    a+=["report",d+"/report.json"] if what=="report" else ["stills","2,24,40,50",d+"/stills"]
    r=subprocess.run(a,timeout=240,capture_output=True,text=True)
    print((r.stderr or "")[-900:])
    if r.returncode: sys.exit(1)
if what=="report": subprocess.run([sys.executable,F+"/kit/checks.py",d+"/report.json",F+"/kit/lines.json"])
