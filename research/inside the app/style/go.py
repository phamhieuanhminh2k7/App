# THE USER'S HANDS on the owner's own app (its real skills/ and projects/). Nothing is made here: it only clicks, by the app's own calls, as a page would.
#   go.py serve | watch <video> | read | build ['<answers>'] | new "<title>" "<topic>" | follow [min] | yes <resource> | note <on> "<words>" [reach] | go_on <agent> | again <agent> | state | look <resource> [v] | row | call <path> ['<json>'] | end
import json, os, re, signal, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8"); HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); NOTE = os.path.join(APP, "cache", "app.json"); N = "Studio Explainer"
T = os.path.join(APP, "cache", "inside the app", "style"); LAST = os.path.join(T, "video.txt"); REF = os.path.join(APP, "cache", "watch", "file premium-intro")
def call(path, body=None, wait=120):
    k = json.load(open(NOTE, encoding="utf-8")); q = urllib.request.Request(k["address"] + "/" + path.lstrip("/"), None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=wait) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise SystemExit(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:900]}")
last = lambda: os.environ.get("U_VIDEO") or open(LAST, encoding="utf-8").read().strip()
run_of = lambda v: call("flow/video?name=" + urllib.parse.quote(v))["run"]
folder = lambda v: os.path.join(APP, "projects", v.split("/", 1)[1])
def follow(minutes=9.0):
    v = last(); heard = os.path.join(T, "heard.txt"); H = set(open(heard).read().split()) if os.path.isfile(heard) else set(); t0, was = time.time(), None
    while time.time() - t0 < minutes * 60:
        r = run_of(v); now = ", ".join(f"{k} {s['mode']}" for k, s in r["steps"].items() if s["state"] == "working")
        if now != was: print(time.strftime("%H:%M:%S"), r["credits"], "credits |", now, flush=True); was = now
        for x in r["says"]:
            if x["id"] not in H: H.add(x["id"]); open(heard, "a").write(x["id"] + "\n"); print("   ", x["who"] + ":", x["text"].replace("\n", " / ")[:900], flush=True)
        wait = [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")]; bad = [f"{k}: {s['error']}" for k, s in r["steps"].items() if s["state"] == "failed"]; open_ = [q["text"] for q in r["questions"] if q["state"] == "open"]
        if r["state"] == "stopped": return print("STOPPED: go.py run")
        if r["state"] == "finished": return print("FINISHED", r["credits"], "credits")
        if not now and (wait or bad or open_ or r["hold"] or r.get("wrong")): return print("WAITS:", wait, bad, open_, r["hold"], r.get("wrong", ""))
        time.sleep(1.5)
    print("still at work:", was)
if __name__ == "__main__":
    do, *a = sys.argv[1:]
    if do == "serve": sys.exit(subprocess.call([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open"], cwd=APP, env={**{k: v for k, v in os.environ.items() if k not in ("APP_NOTE", "FLOW_STAND_IN")}, "PYTHONIOENCODING": "utf-8"}))
    elif do == "call": print(json.dumps(call(a[0], json.loads(a[1]) if len(a) > 1 else None, 900), ensure_ascii=False, indent=1)[:20000])
    elif do == "watch": print(call("flow/skill/build", {"do": "watch", "video": os.path.abspath(a[0]), "reference": REF}, 3000))
    elif do == "read": r = call("flow/skill/build", {"do": "read", "reference": REF}, 900); print(r["say_back"], "\n", json.dumps(r["questions"], ensure_ascii=False, indent=1), "\n", json.dumps(r["form"], ensure_ascii=False))
    elif do == "build": r = call("flow/skill/build", {"do": "make", "name": N, "reference": REF, "answers": json.loads(a[0]) if a else {}}, 900); print(r["name"], r["agents"], r["answers"], r["unowned"])
    elif do == "new": v = call("flow/video/new", {"skill": N, "branch": "main", "title": a[0], "open": False})["video"]; open(LAST, "w", encoding="utf-8").write(v); call("flow/video/give", {"video": v, "resource": "wish", "material": {"text": a[1]}}); call("flow/video/run", {"video": v}); print(v)
    elif do == "follow": follow(float(a[0]) if a else 9)
    elif do == "yes": call("flow/video/approve", {"video": last(), "resource": a[0]}); print("yes to", a[0])
    elif do == "run": print(call("flow/video/run", {"video": last()}))
    elif do == "note": print(call("flow/video/note", {"video": last(), "on": a[0], "text": a[1], **({"reach": a[2]} if len(a) > 2 else {})}))
    elif do in ("go_on", "again"): print(call("flow/video/" + do, {"video": last(), "agent": a[0]}))
    elif do == "look": d = os.path.join(folder(last()), "flow", a[0]); n = int(a[1]) if len(a) > 1 else max(int(f[1:-5]) for f in os.listdir(d) if re.fullmatch(r"v\d+\.json", f)); c = json.load(open(os.path.join(d, f"v{n}.json"), encoding="utf-8")); print(f"v{n}", c["text"], "\n", "\n".join(c["files"]))
    elif do == "state":
        r = run_of(last()); print(r["state"], r["credits"])
        for k, s in r["steps"].items(): print(f"  {k:16} {s['state']:8} {s['mode']:7} {s['credits']:6} cr {s['seconds']:5} s  {s['now']} {s['error'][:300]}")
        for x in r["says"][-6:]: print("  ", x["who"] + ":", x["text"][:700].replace("\n", " / "))
    elif do == "row":                                                          # one video as a table, from its own files and the app's diary
        v = last(); d = json.load(open(os.path.join(folder(v), "flow.json"), encoding="utf-8")); r = d["run"]; sk = json.load(open(os.path.join(APP, "skills", N + ".flow"), encoding="utf-8")); S = r["steps"]; A = {x["id"]: x for x in sk["agents"]}; use = {}
        import glob
        for f in glob.glob(os.path.join(APP, "logs", "*")):
            if not os.path.isfile(f): continue
            for l in open(f, encoding="utf-8", errors="replace"):
                if '"flow job"' in l and os.path.basename(folder(v)) in l:
                    try: x = json.loads(l)
                    except ValueError: continue
                    u = use.setdefault(x["step"].rsplit(".", 1)[0], [0, 0, 0, {}]); t = x.get("tokens") or {}; u[0] += 1; u[1] += sum(q for k, q in t.items() if isinstance(q, (int, float)) and "out" not in k); u[2] += sum(q for k, q in t.items() if isinstance(q, (int, float)) and "out" in k); u[3][x.get("model")] = u[3].get(x.get("model"), 0) + 1
        print("| Agent | Model (calls) | Tokens in | Tokens out | Credits | Minutes |\n|---|---|---|---|---|---|")
        for i, x in A.items():
            K = [k for k in S if k.rsplit(".", 1)[0] == i]; u = use.get(i, [0, 0, 0, {}])
            if K: print(f"| {x['name']} | {', '.join(f'{m} ({n})' for m, n in u[3].items()) or 'code'} | {u[1]:,} | {u[2]:,} | {sum(S[k]['credits'] for k in K):.0f} | {sum(S[k]['seconds'] for k in K) / 60:.1f} |")
        print(f"| **All** | | {sum(u[1] for u in use.values()):,} | {sum(u[2] for u in use.values()):,} | **{sum(s['credits'] for s in S.values()):.0f}** | {sum(s['seconds'] for s in S.values()) / 60:.1f} of work |")
        print("\nNotes:", [(x["on"], x["text"]) for x in r["notes"]]); print("Asked back:", [(x["step"], x["to"], x["on"], x["state"], x["text"][:160]) for x in r["requests"]]); print("Sent back:", [(x["by"], x["to"], [p[:110] for p in x["problems"][:4]]) for x in r["went_back"]])
    elif do == "end": os.kill(json.load(open(NOTE, encoding="utf-8"))["pid"], signal.SIGTERM)
