# one hidden browser, one picture: rows = files, columns = moments. Through the lock for heavy work.
import json, os, sys, shutil
sys.path[:0] = ["engine"]
os.environ.setdefault("APP_NOTE", os.path.abspath(os.path.join(os.path.dirname(__file__), "note", "note.json")))
import safe, programs
from common import DRAW_JS

TIMES = [1.0, 4.0, 8.0, 11.5, 15.0, 19.8]

def sheet(rows, out):
    """rows: [(label lines, file object or None)]"""
    work = os.path.join(os.path.dirname(__file__), "work"); os.makedirs(work, exist_ok=True)
    W, H, L, T = 270, 480, 330, 40
    width, height = L + len(TIMES) * (W + 8), T + len(rows) * (H + 8)
    data = json.dumps([[l, d] for l, d in rows]).replace("</", "<\\/")
    html = f"""<!doctype html><meta charset="utf-8"><body style="margin:0"><canvas id=c width={width} height={height}></canvas><script>{DRAW_JS}
const rows={data},times={json.dumps(TIMES)},c=document.getElementById('c').getContext('2d');c.fillStyle='#222';c.fillRect(0,0,{width},{height});
c.fillStyle='#fff';c.font='bold 22px Arial';times.forEach((t,j)=>c.fillText(t+' s',{L}+j*{W + 8}+100,28));
rows.forEach(([lines,d],i)=>{{const y={T}+i*{H + 8};c.fillStyle='#fff';c.font='18px Arial';lines.forEach((s,k)=>c.fillText(s,8,y+30+k*26));
 if(!d)return;times.forEach((t,j)=>{{c.save();c.translate({L}+j*{W + 8},y);c.scale(0.25,0.25);c.beginPath();c.rect(0,0,1080,1920);c.clip();frame(c,d,t);c.restore()}})}})
</script>"""
    page = os.path.abspath(os.path.join(work, "sheet.html")); open(page, "w", encoding="utf-8").write(html)
    profile = os.path.abspath(os.path.join(work, "browser"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with safe.heavy("job05 v9 stills"):
        r = programs.run(["C:/Program Files/Google/Chrome/Application/chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                          f"--user-data-dir={profile}", f"--window-size={width},{height}", f"--screenshot={os.path.abspath(out)}",
                          "file:///" + page.replace("\\", "/").replace(" ", "%20")], 90, "the stills browser")
    shutil.rmtree(profile, ignore_errors=True)
    print(out, os.path.exists(out), r.returncode)
