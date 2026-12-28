"""THE TESTER'S HANDS on the owner's own app: it only clicks, by the app's own calls, as a page would. It makes nothing itself.
Run from the app's folder:  python .claude/skills/test-domain/hands.py <what> ...
  serve                                 start the app if none is running (in the background; ends when you end it)
  watch <video file> <ref folder>       the app watches a reference -> tables in <ref folder> (use cache/watch/<name>)
  read <ref folder>                     what the app sees in it, and its questions with the allowed answers
  build "<project>" <ref folder> ['{"question id": "answer"}']      the project (the workflow) from the reference
  agents "<project>"                    its agents in order: model, what each reads and gives
  new "<project>" "<title>"             a new video -> its id (projects/...); nothing runs yet
  give <video> <resource> "<words>"     words for a thing the user gives;  givefile <video> <resource> <file> [<file> ...]
  run | stop <video>                    start or stop its work
  follow <video> [minutes]              tells every change until it waits for you, breaks or is finished, at most 9 minutes if you say none
  state <video>                         every agent now, credits, last words
  look <video> <resource> [version]     what an agent gave
  yes <video> <resource>                approve it
  note <video> <resource> "<words>" [always]      a user's note; "always" = also a rule for every later video of the project
  teach <video> <agent> "<words>"       a rule for the later videos only
  go_on | again <video> <agent>         after a failure or a limit | the same work once more
  row <video>                           the table for the report: per agent model, calls, tokens, credits, minutes; notes, questions, what was sent back
  grow "<project>"                      the store of experience: on or off, prices
  call <path> ['<json>']                any other call of the app
"""
import collections, glob, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8")
APP = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(APP, "engine")); import places
NOTE = places.NOTE; HEARD = os.path.join(places.STATE, "test-domain")      # the app where it is built, with its test workspace: never the copy the owner uses

def call(path, body=None, wait=120):
    try: k = json.load(open(NOTE, encoding="utf-8"))
    except OSError: raise SystemExit("the app is not running: hands.py serve")
    q = urllib.request.Request(k["address"] + "/" + path.lstrip("/"), None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=wait) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise SystemExit(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:900]}")
    except urllib.error.URLError as e: raise SystemExit(f"the app does not answer ({e.reason}): is it running?")

def alive():
    try: k = json.load(open(NOTE, encoding="utf-8")); urllib.request.urlopen(urllib.request.Request(k["address"] + "/flow/skills", None, {"X-Key": k["key"]}), timeout=5); return True
    except (OSError, ValueError, KeyError): return False

def run_of(v): return call("flow/video?name=" + urllib.parse.quote(v))["run"]
def folder(v): return places.at(v)
def flat(t, n): return str(t).replace("\n", " / ")[:n]
def skill(name): return json.load(open(places.project(name, places.WORKFLOW), encoding="utf-8"))

def follow(v, minutes):
    os.makedirs(HEARD, exist_ok=True); note = os.path.join(HEARD, os.path.basename(folder(v)) + " heard.txt")
    heard = set(open(note).read().split()) if os.path.isfile(note) else set(); t0, was = time.time(), None
    while time.time() - t0 < minutes * 60:
        r = run_of(v); now = ", ".join(f"{k} {s['mode']}".strip() for k, s in r["steps"].items() if s["state"] == "working")
        if now != was: print(time.strftime("%H:%M:%S"), r["credits"], "credits |", now, flush=True); was = now
        for x in r["says"]:
            if x["id"] in heard: continue
            heard.add(x["id"]); open(note, "a").write(x["id"] + "\n"); print("   ", x["who"] + ":", flat(x["text"], 900), flush=True)
        wait = [i for i, q in r["resources"].items() if q["state"] in ("approval", "give")]
        bad = [f"{k}: {flat(s['error'], 300)}" for k, s in r["steps"].items() if s["state"] == "failed"]
        asks = [q["text"] for q in r["questions"] if q["state"] == "open"]
        if r["state"] == "finished": return print("FINISHED", r["credits"], "credits")
        if r["state"] == "stopped": return print("STOPPED (hands.py run starts it again)", bad)
        if not now and (wait or bad or asks or r.get("hold") or r.get("wrong")): return print("WAITS FOR YOU | to approve or give:", wait, "| broken:", bad, "| asked:", asks, "|", r.get("hold") or "", r.get("wrong") or "")
        time.sleep(2)
    print("still at work:", was)

def tokens(v):
    """agent -> [calls, tokens read, tokens written, models], from the app's own diary. A talk's numbers grow from call to call: only what is new in a call counts"""
    use, last = collections.defaultdict(lambda: [0, 0, 0, collections.Counter()]), {}
    for f in sorted(glob.glob(os.path.join(APP, "logs", "*.jsonl"))):
        for line in open(f, encoding="utf-8", errors="replace"):
            if '"flow job"' not in line: continue
            try: d = json.loads(line)
            except ValueError: continue
            if d.get("video") != v or "~" in d.get("step", "~"): continue      # "~" = a shadow, counted apart as learning
            t = d.get("tokens") or {}; now = (t.get("new", 0) + t.get("read", 0), t.get("out", 0)); was = last.get(d["step"], (0, 0)); last[d["step"]] = now
            grew = d.get("mode") and now[0] > was[0] * 1.2 and now[1] >= was[1]; a, b = (now[0] - was[0], now[1] - was[1]) if grew else now
            u = use[d["step"].rsplit(".", 1)[0]]; u[0] += 1; u[1] += a; u[2] += b; u[3][d.get("model") or "code"] += 1
    return use

def row(v):
    d = json.load(open(os.path.join(folder(v), "flow.json"), encoding="utf-8")); r = d["run"]; S = r["steps"]; use = tokens(v); total = [0, 0, 0]
    print(f"## {v.split('/')[-1]} ({d['skill']}), {r['state']}\n\n| Agent | Model (calls) | Tokens read | Tokens written | Credits | Minutes |\n|---|---|---|---|---|---|")
    for a in skill(d["skill"])["agents"]:
        K = [k for k in S if k.rsplit(".", 1)[0] == a["id"]]
        if not K: continue
        n, i, o, m = use.get(a["id"], [0, 0, 0, {}]); total = [total[0] + n, total[1] + i, total[2] + o]
        print(f"| {a['name']} | {', '.join(f'{x} ({c})' for x, c in m.items()) or 'code'} | {i:,} | {o:,} | {sum(S[k]['credits'] for k in K):.0f} | {sum(S[k]['seconds'] for k in K) / 60:.1f} |")
    print(f"| **All** | {total[0]} calls | {total[1]:,} | {total[2]:,} | **{sum(s['credits'] for s in S.values()):.0f}** | {sum(s['seconds'] for s in S.values()) / 60:.1f} of work |")
    print(f"\nBegan {time.strftime('%d %b %H:%M', time.localtime(r['began'])) if r.get('began') else '?'}. Notes of the user: {len(r['notes'])}"); [print(f"- on {x['on']}: {flat(x['text'], 300)}") for x in r["notes"]]
    print("Asked back by an agent:", len(r["requests"])); [print(f"- {x['step']} to {x['to']}, about {x['on']} ({x['state']}): {flat(x['text'], 200)}") for x in r["requests"]]
    print("Sent back by a reviewer:", len(r["went_back"])); [print(f"- {x['by']} to {x['to']}, {len(x['problems'])} faults: {flat(' / '.join(p[:110] for p in x['problems'][:3]), 400)}") for x in r["went_back"]]

def main(do, a):
    if do == "serve":
        if alive(): return print("the app is running already")
        env = {k: q for k, q in os.environ.items() if k not in ("APP_NOTE", "FLOW_STAND_IN")}      # the owner's own app, real models
        return sys.exit(subprocess.call([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open"], cwd=APP, env={**env, "PYTHONIOENCODING": "utf-8"}))
    if do == "watch": return print(call("flow/skill/build", {"do": "watch", "video": os.path.abspath(a[0]), "reference": os.path.abspath(a[1])}, 3600))
    if do == "read":
        r = call("flow/skill/build", {"do": "read", "reference": os.path.abspath(a[0])}, 900); print(r["say_back"]); print("\nWhat it filled in:", json.dumps(r["form"], ensure_ascii=False)); print("\nIts questions (answer with one of the choices, word for word):")
        return [print(f"- {q['id']}: {q['text']} {' | '.join(q['choices'])}   (its guess: {q['guess']})") for q in r["questions"]]
    if do == "build": r = call("flow/skill/build", {"do": "make", "name": a[0], "reference": os.path.abspath(a[1]), "answers": json.loads(a[2]) if len(a) > 2 else {}}, 900); return print(json.dumps({k: r.get(k) for k in ("name", "agents", "answers", "unowned")}, ensure_ascii=False, indent=1))
    if do == "agents": return [print(f"{x['name']} ({x['id']}) | {x.get('model') or 'code'} | reads {', '.join(x['reads'])} | gives {', '.join(g for s in x['steps'] for g in s['gives'])}") for x in skill(a[0])["agents"]]
    if do == "new": return print(call("flow/video/new", {"skill": a[0], "branch": "main", "title": a[1], "open": False})["video"])
    if do == "grow": return print(json.dumps(call("flow/grow?name=" + urllib.parse.quote(a[0])), ensure_ascii=False, indent=1)[:12000])
    if do == "call": return print(json.dumps(call(a[0], json.loads(a[1]) if len(a) > 1 else None, 900), ensure_ascii=False, indent=1)[:20000])
    v, a = a[0], a[1:]; v = v if v.startswith("projects/") else "projects/" + v
    if do == "give": print(call("flow/video/give", {"video": v, "resource": a[0], "material": {"text": a[1]}}))
    elif do == "givefile":
        paths = [os.path.abspath(p) for p in a[1:]]; call("flow/video/add", {"video": v, "paths": paths}); same = lambda p: os.path.normcase(os.path.abspath(p)); want = {same(p) for p in paths}
        ids = [m["id"] for m in json.load(open(os.path.join(folder(v), "flow.json"), encoding="utf-8"))["materials"] if same(m["path"]) in want]; print(call("flow/video/give", {"video": v, "resource": a[0], "material": ids}) if ids else "the app did not take the files (it only reads files inside its own folder: lay them in cache/test-domain/<run>/)")
    elif do in ("run", "stop"): print(call("flow/video/" + do, {"video": v}))
    elif do == "follow": follow(v, float(a[0]) if a else 9)
    elif do == "yes": print(call("flow/video/approve", {"video": v, "resource": a[0]}))
    elif do == "note": print(call("flow/video/note", {"video": v, "on": a[0], "text": a[1], **({"reach": a[2]} if len(a) > 2 else {})}))
    elif do == "teach": print(call("flow/video/note", {"video": v, "on": a[0], "text": a[1], "reach": "always"}))
    elif do in ("go_on", "again"): print(call("flow/video/" + do, {"video": v, "agent": a[0]}))
    elif do == "row": row(v)
    elif do == "look":
        d = os.path.join(folder(v), "flow", a[0]); n = int(a[1]) if len(a) > 1 else max(int(f[1:-5]) for f in os.listdir(d) if re.fullmatch(r"v\d+\.json", f))
        c = json.load(open(os.path.join(d, f"v{n}.json"), encoding="utf-8")); print(f"v{n}", c["text"], "\n" + "\n".join(c["files"]))
    elif do == "state":
        r = run_of(v); print(r["state"], r["credits"], "credits")
        for k, s in r["steps"].items(): print(f"  {k:18} {s['state']:8} {s['mode']:7} {s['credits']:7} cr {s['seconds']:6} s  {s['now']} {flat(s['error'], 300)}")
        for x in r["says"][-6:]: print("  ", x["who"] + ":", flat(x["text"], 700))
    else: print(__doc__)

if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__)
    else: main(sys.argv[1], sys.argv[2:])
