# looking at built pages: one hidden browser, one turn of the PC's heavy lock
import os, sys, json, io, base64, time, uuid
HERE = os.path.dirname(os.path.relpath(os.path.abspath(__file__))) or "."
APP = "."
sys.path[:0] = ["tools", "engine", HERE]
import safe, programs
def look(jobs, what="fix 2", tmp=None):
    """-> (results, seconds of work, seconds waiting for the lock)"""
    tmp = tmp or os.path.join(HERE, "..", "tmp"); os.makedirs(tmp, exist_ok=True)
    u = uuid.uuid4().hex[:8]; spec = os.path.join(tmp, u + ".spec.json"); out = os.path.join(tmp, u + ".out.json")
    json.dump({"jobs": jobs, "out": out}, open(spec, "w", encoding="utf-8"))
    t = time.time()
    with safe.heavy("the fix 2: " + what):
        t1 = time.time()
        p = programs.run(["node", os.path.join(HERE, "look.mjs"), spec], 180, "the fix 2: " + what)
        t2 = time.time()
    if p.returncode: os.remove(spec); raise RuntimeError(p.stderr[-800:])
    r = json.load(open(out, encoding="utf-8")); os.remove(spec); os.remove(out)
    return r, t2 - t1, t1 - t
def image(b64):
    from PIL import Image
    return Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
