# looking at built pages: one hidden browser, one turn of the PC's heavy lock
import os, sys, json, io, base64, time, uuid, queue, threading
HERE = os.path.dirname(os.path.relpath(os.path.abspath(__file__))) or "."
APP = "."
sys.path[:0] = ["tools", "engine", HERE]
import safe, programs
# one worker takes all the looks that wait and does them in ONE short turn of the lock (at most 8 pages)
_Q = queue.Queue(); _started = threading.Lock(); _worker = []
def _turn(batch, tmp):
    u = uuid.uuid4().hex[:8]; spec = os.path.join(tmp, u + ".spec.json"); out = os.path.join(tmp, u + ".out.json")
    json.dump({"jobs": [j for b in batch for j in b["jobs"]], "out": out}, open(spec, "w", encoding="utf-8"))
    with safe.heavy("the fix 2: looks"):
        t1 = time.time(); p = programs.run(["node", os.path.join(HERE, "look.mjs"), spec], 300, "the fix 2: looks"); t2 = time.time()
    os.remove(spec)
    if p.returncode: raise RuntimeError(p.stderr[-800:])
    r = json.load(open(out, encoding="utf-8")); os.remove(out)
    return r, t2 - t1, t1
def _work():
    tmp = os.path.join(HERE, "..", "tmp"); os.makedirs(tmp, exist_ok=True)
    while True:
        batch = [_Q.get()]; time.sleep(.3)
        while sum(len(b["jobs"]) for b in batch) < 8 and not _Q.empty(): batch.append(_Q.get())
        def share(b, part, secs, all_ms, began): b["result"] = (part, max(0, secs - all_ms / 1000) + sum(x["ms"] for x in part) / 1000, began - b["asked"])     # the browser's own start counts for each
        try:
            r, secs, began = _turn(batch, tmp); all_ms = sum(x["ms"] for x in r); i = 0
            for b in batch: share(b, r[i:i + len(b["jobs"])], secs, all_ms, began); i += len(b["jobs"])
        except Exception as e:
            for b in batch:                                                     # one bad page must not take the others with it
                if len(batch) == 1: b["error"] = e; continue
                try: r, secs, began = _turn([b], tmp); share(b, r, secs, sum(x["ms"] for x in r), began)
                except Exception as e2: b["error"] = e2
        for b in batch: b["done"].set()
def look(jobs, what="fix 2"):
    """-> (results, seconds of work, seconds waiting for the lock)"""
    with _started:
        if not _worker: _worker.append(threading.Thread(target=_work, daemon=True)); _worker[0].start()
    b = {"jobs": jobs, "done": threading.Event(), "asked": time.time()}; _Q.put(b); b["done"].wait()
    if "error" in b: raise b["error"]
    return b["result"]
def image(b64):
    from PIL import Image
    return Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
