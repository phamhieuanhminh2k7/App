import sys, os, copy, tempfile, shutil
here=os.path.abspath("."); app=os.path.abspath("../../../../..")
sys.path.insert(0,os.path.join(app,"engine")); sys.path.insert(0,here)
from safe import heavy
from programs import run
from h3 import *
CHROME=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
def shoot(way,src,times,tag):
    d,_=load(src); W=build(copy.deepcopy(d)) if way=="b" else d
    os.makedirs("stills",exist_ok=True); tmp=tempfile.mkdtemp()
    for t in times:
        page=os.path.join(tmp,"p.html"); out=os.path.join(here,"stills",f"{tag}_{int(t*10):03d}.png")
        open(page,"w",encoding="utf-8").write('<html><body style="margin:0;overflow:hidden;background:#000">'+svg(W,t,304,540)+"</body></html>")
        run([CHROME,"--headless=new","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=1",f"--user-data-dir={tmp}/u","--window-size=960,540",f"--screenshot={out}","file:///"+page.replace("\\","/")],60,"the still")
        print(tag,t,os.path.exists(out),flush=True)
    shutil.rmtree(tmp,ignore_errors=True)
with heavy("jobH3 stills, five small pictures"):
    shoot("a","a/v2.json",[25.6,54.5],"a"); shoot("b","b/v3r.json",[7.6,25.6,54.5],"b")
