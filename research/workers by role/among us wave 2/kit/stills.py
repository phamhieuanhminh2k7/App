# stills(jobs): jobs = [(data.json, look.js, [seconds], outdir)] -> outdir/<i>.png 540x960. One hidden browser at a time, under the lock for heavy work.
import os, sys, json, re, base64, shutil
sys.path[:0] = ["engine"]
import safe, programs
BASE = "research/workers by role/among us wave 2"
CHROME = next(p for p in ("C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe") if os.path.exists(p))
def page(data, look, secs):
    rd = lambda f: open(f, encoding="utf-8").read()
    return ("<!doctype html><meta charset=utf-8><body><canvas id=c width=1080 height=1920></canvas>\n<script>var LOOK=(function(){var module={exports:{}};\n" + rd(look) + "\n;return module.exports})();</script>\n<script>" + rd(BASE + "/kit/player.js") +
            "</script>\n<script>const D=" + rd(data) + f",c=document.getElementById('c'),x=c.getContext('2d');const O=[],E=[];for(const t of {list(secs)}){{try{{Player.frame(x,D,LOOK,t)}}catch(e){{E.push(t+': '+e.message)}}const s=document.createElement('canvas');s.width=540;s.height=960;s.getContext('2d').drawImage(c,0,0,540,960);O.push(s.toDataURL('image/png'))}}document.body.innerHTML='<pre>'+O.join('\\n')+'</pre><b>ERR'+JSON.stringify(E)+'</b>'</script>")
def stills(jobs, what="stills"):
    for data, look, secs, out in jobs:
        os.makedirs(out, exist_ok=True)
        open(out + "/page.html", "w", encoding="utf-8").write(page(data, look, secs))
        prof = os.path.abspath(out + "/prof")
        with safe.heavy(what + " " + out.split("/")[-1]):
            r = programs.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--mute-audio", "--host-resolver-rules=MAP * ~NOTFOUND", "--user-data-dir=" + prof, "--virtual-time-budget=5000", "--dump-dom", "file:///" + os.path.abspath(out + "/page.html").replace("\\", "/")], 180, what)
        shutil.rmtree(prof, ignore_errors=True)
        P = re.findall(r"data:image/png;base64,([A-Za-z0-9+/=]+)", r.stdout)
        err = re.search(r"<b>ERR(.*?)</b>", r.stdout)
        if err and err[1] != "[]": print(out, "draw errors", err[1][:300])
        if len(P) != len(secs): raise SystemExit(f"{out}: {len(P)} pictures; {r.stderr[-800:]}")
        for i, b in enumerate(P): open(f"{out}/{i}.png", "wb").write(base64.b64decode(b))
        os.remove(out + "/page.html"); print(out, "ok")
