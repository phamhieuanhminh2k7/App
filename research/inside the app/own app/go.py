# THE USER'S HANDS for "Minecraft Short" in the owner's own app: only the app's own calls. O_COPY=1: the test copy it came from (only to export).
#   go.py call <path> ['<json>'] | new "<title>" "<file of the wish>" | (U_VIDEO=projects/x) follow [min] | yes <resource> | note <on> "<words>" | state
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8"); APP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); N = "Minecraft Short"
NOTE = os.path.join(APP, "cache", *(["inside the app", "user"] if os.environ.get("O_COPY") else []), "app.json")
def call(path, body=None):
    k = json.load(open(NOTE, encoding="utf-8")); q = urllib.request.Request(k["address"] + "/" + path.lstrip("/"), None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try: return json.loads(urllib.request.urlopen(q, timeout=300).read() or b"null")
    except urllib.error.HTTPError as e: raise SystemExit(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:900]}")
V = os.environ.get("U_VIDEO", ""); run_of = lambda: call("flow/video?name=" + urllib.parse.quote(V))["run"]
if __name__ == "__main__":
    do, *a = sys.argv[1:]
    if do == "call": print(json.dumps(call(a[0], json.loads(a[1]) if len(a) > 1 else None), ensure_ascii=False, indent=1)[:20000])
    elif do == "new":
        v = call("flow/video/new", {"skill": N, "branch": "main", "title": a[0], "open": False})["video"]; call("flow/video/give", {"video": v, "resource": "wish", "material": {"text": open(a[1], encoding="utf-8").read().strip()}}); call("flow/video/run", {"video": v}); print(v)
    elif do == "yes": print(call("flow/video/approve", {"video": V, "resource": a[0]}))
    elif do == "note": print(call("flow/video/note", {"video": V, "on": a[0], "text": a[1]}))
    elif do == "go_on": print(call("flow/video/go_on", {"video": V, "agent": a[0]}))
    elif do == "state":
        r = run_of(); print(r["state"], r["credits"]); [print(f"  {k:16} {s['state']:8} {s['credits']:6} cr {s['seconds']:5} s {s['now']} {s['error'][:300]}") for k, s in r["steps"].items()]
    elif do == "follow":
        t0, H, was = time.time(), set(), None
        while time.time() - t0 < float(a[0] if a else 9) * 60:
            r = run_of(); now = ", ".join(k for k, s in r["steps"].items() if s["state"] == "working")
            if now != was: print(time.strftime("%H:%M:%S"), r["credits"], "credits |", now, flush=True); was = now
            wait = [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")]; bad = [f"{k}: {s['error']}" for k, s in r["steps"].items() if s["state"] == "failed"]; ask = [q["text"] for q in r["questions"] if q["state"] == "open"]
            if r["state"] == "finished" or not now and (wait or bad or ask or r["hold"] or r.get("wrong")): print(r["state"], wait, bad, ask, r["hold"], r.get("wrong", "")); break
            time.sleep(2)
