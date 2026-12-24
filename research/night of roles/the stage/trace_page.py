# canvas pages of other leads -> the same trace.   python trace_page.py          (the list is PAGES below)
import json, os, sys, base64, tempfile, shutil, glob
import numpy as np
sys.path[:0] = ["engine", "research/night of roles/the stage"]
import safe, programs, pixels
from run import save, H
EK = "research/night of roles/example kind"; AU = "research/workers by role/among us wave 2"
def example_kind(run="a_opus"):
    job = json.load(open(f"{EK}/runs/{run}/job.json", encoding="utf-8"))
    film = json.load(open(f"{EK}/runs/{run}/film.json", encoding="utf-8"))
    return {"eval": [{"file": f"{EK}/engine.js"}, {"js": "window.setup(" + json.dumps(job) + ")"}], "call": "window.frame", "canvas": "document.querySelector('canvas')",
            "w": 1920, "h": 1080, "length": film[-1]["e"]}, [{"w": w["w"], "s": w["s"], "e": w.get("e", w["s"] + .3)} for w in job["words"]], [m["s"] for m in job["moments"]]
def among_us(run="1.2"):
    r = lambda f: open(f, encoding="utf-8").read()
    pre = "const c=document.createElement('canvas');c.id='c';c.width=1080;c.height=1920;document.body.appendChild(c);window.LOOK=(function(){var module={exports:{}};\n" + r(f"{AU}/runs/{run}/look.js") + "\n;return module.exports})();"
    return {"eval": [{"js": pre}, {"file": f"{AU}/kit/player.js"}, {"js": "window.D=" + r(f"{AU}/runs/{run}/data.json") + ";window.draw=t=>Player.frame(document.getElementById('c').getContext('2d'),D,LOOK,t)"}],
            "call": "window.draw", "canvas": "document.getElementById('c')", "w": 1080, "h": 1920, "length": 60}, [], []
PAGES = {"example kind v1": ("example kind", example_kind), "among us 1.2": ("among us wave 2", among_us)}
def trace(name):
    spec, words, starts = PAGES[name][1]()
    tmp = tempfile.mkdtemp(prefix="stage-"); sf, of = os.path.join(tmp, "spec.json"), os.path.join(tmp, "out.json")
    json.dump(spec, open(sf, "w", encoding="utf-8"))
    with safe.heavy("the stage: page " + name):
        p = programs.run(["node", "research/night of roles/the stage/stage_page.mjs", sf, of], 900, "stage page")
    if p.returncode: raise SystemExit(p.stderr[-1500:])
    raw = json.load(open(of, encoding="utf-8")); shutil.rmtree(tmp, True)
    frames, prev = [], None
    for f in raw["frames"]:
        img = np.frombuffer(base64.b64decode(f["img"]), np.uint8).reshape(raw["sh"], raw["sw"], 3); m = pixels.measure(img, prev); prev = img
        sc = sum(f["t"] >= s for s in starts)
        # a word lettered much fainter than its neighbours (a preview of what comes) is not "shown" yet
        g = img[2, 2].astype(int); far = [int(np.abs(np.array(i["col"]) - g).sum()) for i in f["items"]]; top = max(far, default=0)
        for i, d in zip(f["items"], far):
            if d < .55 * top: i["a"] = min(i["a"], .4)
        W = [{"txt": i["txt"], "full": i["txt"], "s": sc, "i": None, "tid": i["txt"], "src": "type", "b": i["b"], "a": i["a"], "col": i["col"], "vis": 1.0,
              "seen": int(.4 * max(0, i["b"][2] - i["b"][0]) * max(0, i["b"][3] - i["b"][1]))} for i in f["items"]]
        frames.append({"t": f["t"], "words": W, "pic": None, "names": {}, **m})
    return {"w": spec["w"], "h": spec["h"], "fps": 10, "kind": "page", "words": words, "screens": [{"n": k + 1, "t0": s, "t1": s} for k, s in enumerate(starts)], "frames": frames}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for n in (sys.argv[1:] or PAGES):
        t = trace(n); save(n, t); print(n, len(t["frames"]), "pictures", sum(len(f["words"]) for f in t["frames"]), "word sightings")
