# the style repairs, free, on the runs w3.py made (no model call). From the app's folder:
#   python .../kit/repair.py build            -> runs/<n>/v2/{data.json,result.json}, checked, facts compared
#   python .../kit/repair.py stills 3         -> 10 stills of run 3, the checks again with the dark's brightness
#   python .../kit/repair.py film 3           -> best.mp4
import sys, os, json, types, re, shutil, copy
W2 = "research/workers by role/among us wave 2"; W3 = "research/workers by role/among us wave 3"
sys.path[:0] = ["engine", "tools", W2 + "/kit", W3 + "/kit"]
sys.stdout.reconfigure(encoding="utf-8")
import w3, who as SH, checks, stills, safe, programs
world = w3.world
src = open(W2 + "/kit/script.py", encoding="utf-8").read()
def sub(a, b):
    global src
    assert a in src, a; src = src.replace(a, b)
# 1 time: votes 2.2 s apart, the end card 3 s
i, j = src.index("    # fill the minute"), src.index('    story = {"tasks"')
src = src[:i] + '''    first = 31.6
    V = [{"t": round(first + i * step, 1), "who": a, "for": b} for i, (a, b) in enumerate(pairs)]
    ej, k2, en = 40.2, 52.0, 57.0
''' + src[j:]
sub("step = 0.8", "step = 2.2")
# 2 camera: the impostor close from the first second, never the whole map
sub('{"t": 2.6, "look": "map", "zoom": "wide"}]', '{"t": 0.1, "look": imp, "zoom": "close"}]')
sub('{"t": on + 0.4, "look": "map", "zoom": "wide"}', '{"t": on + 0.4, "look": kills[0]["room"], "zoom": "mid"}')
sub('{"t": ej + 4.2, "look": "map", "zoom": "wide"}, {"t": k2 - 3.0, "look": [imp, kills[1]["victim"]], "zoom": "mid"}',
    '{"t": ej + 4.2, "look": imp, "zoom": "close"}, {"t": k2 - 3.0, "look": kills[1]["victim"], "zoom": "mid"}')
# 3 words: every vote says its reason on screen (written by code from the fact Haiku picked)
sub("(first + 0.2, votes)", "(me + 7.0, votes), *[(v['t'], {'say': sc['_told'][v['who']]}) for v in V]")
sub('words.append({"t0": round(a, 1), "t1": round(min(nxt - 0.1, a + 5.5), 1), "text": s})',
    'words.append({"t0": round(a, 1), "t1": round(min(nxt - 0.1, a + 5.5, on + 0.4 if k1 < a < on else 60), 1), "text": s})')
script3 = types.ModuleType("script3"); exec(compile(src, "script3", "exec"), script3.__dict__)

def told(a, F, data):
    by = {f["id"]: f for f in F}; out = {}; k = data["story"]["kill1"]
    for v in a["votes"]:
        f = by[v["fact"]]; x = v["for"]
        if f["type"] == "found": t = f"{x} found the body."
        elif f["type"] == "alone": t = f"{x} was alone."
        elif f["type"] == "with_victim": t = f"{x} was with {k['victim']}."
        else: t = f"{x} was by {re.search(r' in (.+?), next to', f['text'])[1]}."
        out[v["who"]] = f"{v['who']}: {t}"
    return out
rd = lambda p: json.load(open(p, encoding="utf-8"))
def wr(p, o): open(p, "w", encoding="utf-8").write(json.dumps(o, indent=1) if "data" not in p else json.dumps(o))

def build(n):
    d = f"{W3}/runs/{n}"; out = d + "/v2"; os.makedirs(out, exist_ok=True)
    sc = rd(d + "/script.json"); old = rd(d + "/data.json"); links = rd(d + "/map.json")["links"]
    a = rd(d + "/reason.json")[-1]["answer"]
    F, _ = SH.facts(copy.deepcopy(old), links)
    sc["_told"] = told(a, F, old)
    plan = script3.expand(sc)
    data, faults, _ = w3.R.best(plan)
    faults = list(faults)
    for v in data["story"]["votes"]: v["fact"] = {x["who"]: x["fact"] for x in a["votes"]}[v["who"]]
    # code puts each line where it covers no head: its usual place, lower, or under the task bar
    for w in data["words"]:
        w["dy"] = next((dy for dy in (0, 170, -200, -1300) if not checks.heads(data, w, dy)), 0)
    F2, can = SH.facts(copy.deepcopy(data), links)
    same = [(f["type"], f["text"]) for f in F] == [(f["type"], f["text"]) for f in F2]
    again = w3.reason_faults(a, data, F2)
    wr(out + "/data.json", data); wr(out + "/map.json", rd(d + "/map.json"))
    shutil.copy(d + "/look.js", out + "/look.js")
    open(out + "/sheet.txt", "w", encoding="utf-8").write(SH.sheet_text(data, F2, can))
    r = {"run": n, "facts_unchanged": same, "reason_faults_again": again, "world_faults": [f for f in faults if "at most 56" not in f[1]], "checks": checks.run(out)}
    wr(out + "/result.json", r); print(n, json.dumps(r))

SECS = [2, 14.5, 17.5, 23, 29.5, 34, 38.5, 46, 52.4, 58.5]
def shoot(n):
    out = f"{W3}/runs/{n}/v2"; stills.BASE = W3
    stills.stills([(out + "/data.json", out + "/look.js", SECS, out + "/stills")], "among us wave 3 stills")
    r = rd(out + "/result.json"); r["checks"] = checks.run(out, out + "/stills/1.png"); wr(out + "/result.json", r); print(json.dumps(r["checks"]))
    from PIL import Image
    S = Image.new("RGB", (2700, 1920), "white")
    for i in range(10): S.paste(Image.open(f"{out}/stills/{i}.png"), (i % 5 * 540, i // 5 * 960))
    S.resize((1620, 1152)).save(f"{W3}/stills_best.jpg", quality=88)

def film(n):
    out = f"{W3}/runs/{n}/v2"; r = lambda f: open(f, encoding="utf-8").read(); mp4 = W3 + "/best.mp4"; page = mp4 + ".page.html"
    open(page, "w", encoding="utf-8").write("<!doctype html><meta charset=utf-8><body><canvas id=c width=1080 height=1920></canvas>\n<script>var LOOK=(function(){var module={exports:{}};\n" + r(out + "/look.js") + "\n;return module.exports})();</script>\n<script>" +
        r(W3 + "/kit/player.js") + "</script>\n<script>const D=" + r(out + "/data.json") + ",c=document.getElementById('c'),x=c.getContext('2d');function draw(t){Player.frame(x,D,LOOK,t);return c.toDataURL('image/jpeg',0.92).split(',')[1]}</script>")
    with safe.heavy("among us wave 3: the video"):
        p = programs.run(["node", W2 + "/kit/film.mjs", page, mp4, "60"], 3000, "the video")
    print(p.stdout, p.stderr[-2000:]); os.remove(page); shutil.rmtree(mp4 + ".prof", ignore_errors=True)

if __name__ == "__main__":
    {"build": lambda: [build(n) for n in "123"], "stills": lambda: shoot(sys.argv[2]), "film": lambda: film(sys.argv[2])}[sys.argv[1]]()
