# one sheet = one still of 960x430 holding up to 4 frames; through the lock for heavy work, one hidden browser, closed at once
import sys, os, json, pathlib, tempfile
sys.path.insert(0,"engine"); import safe, programs
HERE=os.path.dirname(os.path.relpath(__file__)); sys.path.insert(0,HERE); import lib
def sheet(src,out,times):
    d=json.load(open(os.path.join(HERE,src),encoding="utf-8")) if src!="a1.json" else lib.load(open(os.path.join(HERE,src),encoding="utf-8").read())
    for p in d["panels"]: p.setdefault("milk",None); p["cat"].setdefault("move",[])
    body="".join(lib.frame(d,t,f"s{i}").replace("<svg ",'<svg width="240" height="427" ',1) for i,t in enumerate(times))
    html=pathlib.Path(HERE,out+".html"); html.write_text('<!doctype html><meta charset="utf-8"><body style="margin:0;display:flex;width:960px;height:430px;background:#000">'+body,encoding="utf-8")
    prof=tempfile.mkdtemp(dir=os.environ["SHOTDIR"]); png=pathlib.Path(HERE,out).resolve()
    with safe.heavy("job02 still sheet"):
        r=programs.run([r"C:/Program Files/Google/Chrome/Application/chrome.exe","--headless=new",f"--user-data-dir={prof}","--mute-audio","--no-first-run","--hide-scrollbars","--force-device-scale-factor=1","--window-size=960,430",f"--screenshot={png}",html.resolve().as_uri()],90,"the still")
    print(r.returncode, png.exists())
if __name__=="__main__": sheet(sys.argv[1],sys.argv[2],[float(x) for x in sys.argv[3:]])
