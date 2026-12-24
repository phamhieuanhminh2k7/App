# python stills.py <scene file> <out.png> t1 t2 ...   one sheet, one hidden browser, through the app's lock
import sys, os, json, subprocess, tempfile, shutil
sys.path.insert(0, "engine")
import safe, programs
D = "research/workers by role/skill/trials/jobH5 v6"
src, out, ts = sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3:]]
js = f"const {{load}}=require('./check.js');const fr=load(process.argv[1]);console.log(JSON.stringify({json.dumps(ts)}.map(t=>fr(t))))"
r = subprocess.run(["node", "-e", js, os.path.abspath(src)], cwd=D, capture_output=True, text=True, encoding="utf-8", timeout=100)
frames = json.loads(r.stdout)
subs = [l.split(None, 2) for l in open(f"{D}/order.txt", encoding="utf-8").read().splitlines() if l[:2].strip().isdigit()]
def sub(t):
    for l in open(f"{D}/order.txt", encoding="utf-8").read().splitlines():
        p = l.split()
        if len(p) > 2 and p[0].isdigit():
            a, b = map(float, p[1].split("-"))
            if a <= t < b: return l.split('"')[1]
    return ""
page = """<html><body style="margin:0;background:#888;display:flex;flex-wrap:wrap;gap:0;width:1080px">
<script>const F=%s,S=%s,T=%s;
const C={sky:'#bfe3f5',white:'#fff',black:'#111',grey:'#9aa0a6',darkgrey:'#50565c',blue:'#2f7fd1',lightblue:'#9fd4f2',navy:'#1d3557',green:'#59a14f',darkgreen:'#2f6b3a',brown:'#8a5a3b',red:'#d1433a',orange:'#e88a2e',yellow:'#f2cc4d',beige:'#e8d9b5'};
F.forEach((f,i)=>{const cv=document.createElement('canvas');cv.width=360;cv.height=640;cv.style.border='0';document.body.appendChild(cv);const g=cv.getContext('2d');
g.fillStyle='#000';g.fillRect(0,0,360,640);g.save();g.scale(1/3,1/3);const c=f.camera,s=1080/c.w;g.scale(s,s);g.translate(-(c.x-c.w/2),-(c.y-c.w*16/18));
for(const it of f.items){g.beginPath();g.lineJoin=g.lineCap='round';
 if(it.type==='text'){g.font='bold '+it.size+'px Arial';g.textAlign='center';g.textBaseline='middle';g.fillStyle=C[it.fill]||'#111';g.fillText(it.text,it.x,it.y);continue;}
 if(it.type==='rect')g.rect(it.x,it.y,it.w,it.h);else if(it.type==='circle')g.arc(it.x,it.y,Math.max(0,it.r),0,7);else{it.pts.forEach((p,k)=>k?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));if(it.type==='poly')g.closePath();}
 if(it.fill&&it.fill!=='none'&&it.type!=='line'){g.fillStyle=C[it.fill]||'#f0f';g.fill();}
 if(it.level!==undefined){g.fillStyle=C.blue;g.fillRect(it.x,it.y+it.h*(1-it.level),it.w,it.h*it.level);}
 if(it.stroke&&it.stroke!=='none'){g.strokeStyle=C[it.stroke]||'#f0f';g.lineWidth=it.width||4;g.stroke();}}
g.restore();g.font='bold 14px Arial';g.textAlign='center';g.fillStyle='#000a';g.fillRect(0,540,360,34);g.fillStyle='#fff';g.fillText(S[i].slice(0,48),180,554);g.fillText(S[i].slice(48),180,570);g.fillStyle='#ff0';g.fillText('t='+T[i],30,16);g.strokeStyle='#000';g.strokeRect(0,0,360,640);});
</script></body></html>""" % (json.dumps(frames), json.dumps([sub(t) for t in ts]), json.dumps(ts))
h = os.path.abspath(f"{D}/stills_tmp.html"); open(h, "w", encoding="utf-8").write(page)
prof = tempfile.mkdtemp(prefix="stills_", dir=os.environ.get("TEMP"))
o = os.path.abspath(out); rows = (len(ts) + 2) // 3
from pathlib import Path
with safe.heavy("stills for skill trial H5"):
    programs.run(["C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--mute-audio", "--no-first-run", "--hide-scrollbars", f"--user-data-dir={prof}", f"--window-size=1080,{640*rows}", f"--screenshot={o}", Path(h).as_uri()], 90, "the stills")
os.remove(h); shutil.rmtree(prof, ignore_errors=True)
print("ok" if os.path.exists(o) else "no picture")
