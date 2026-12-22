# The stress test of the engine of format 2 (engine/flow*.py): a workflow.json goes in through the app's own doors (the routes of the builder
# page), a video is made on it, stand-ins answer for every agent and every tool, and the run is driven through the routes as the page does.
# Free: no model, no voice service, no sound. It writes only into its own folder under cache\ and makes videos it takes away again.
#   python tools/stress_flow.py                 all seven, all tests -> cache\stress_results.json (the folder of the test itself is removed)
#   python tools/stress_flow.py documentary     only these            (names: base, or a folder of research\)
import os, sys, json, time, shutil, tempfile, threading, subprocess, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); PORT = 8841
ALL = ["base", "minecraft shorts", "complex animation", "generated product ad", "talking video", "marketing campaign", "documentary"]
R_KEYS = {"id", "name", "type", "kind", "gate", "about", "x", "y", "asked_by", "view"}
A_KEYS = {"id", "name", "kind", "model", "reads", "fixed", "always", "steps", "crew", "tool", "breaks", "finds", "instructions", "examples", "checks", "rules", "x", "y", "back", "waits", "gets", "tools", "effort"}
S_KEYS = {"works", "gives", "after", "tool", "before", "check"}
BY_CODE = ("change", "log", "video", "sound")

class App:
    """a test copy of the real app on its own port"""
    def __init__(self):
        os.makedirs(os.path.join(APP, "cache"), exist_ok=True); self.T = tempfile.mkdtemp(prefix="stress_", dir=os.path.join(APP, "cache")); self.note = os.path.join(self.T, "state", "app.json"); os.makedirs(os.path.dirname(self.note)); os.makedirs(os.path.join(self.T, "work"))
        json.dump({"work": os.path.join(self.T, "work").replace("\\", "/")}, open(self.note, "w")); self.answers({}); self.made, self.p, self.ev, self.wait, self.pids = [], None, [], "0.15", []
        self.env = {**os.environ, "STRESS_HOME": self.T, "SKILLS_HOME": os.path.join(self.T, "skills"), "FLOW_STAND_IN": os.path.join(self.T, "answers.json"), "VOICE_CACHE": os.path.join(self.T, "voices"), "VOICE_STANDIN": "limit", "APP_NOTE": self.note, "RESOURCES_HOME": os.path.join(self.T, "res"),
                    "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8", "HEAVY_LOCK": os.path.join(APP, "cache", "heavy.lock")}
    def answers(self, d): json.dump(d, open(os.path.join(self.T, "answers.json"), "w", encoding="utf-8"), ensure_ascii=False)
    def start(self):
        try: d = json.load(open(self.note)); d.pop("key", None); json.dump(d, open(self.note, "w"))
        except (OSError, ValueError): pass
        self.p = subprocess.Popen([sys.executable, os.path.join(HERE, "stress_server.py"), "--no-open", "--port", str(PORT)], env={**self.env, "FLOW_STAND_IN_WAIT": self.wait}, cwd=APP, stdout=open(os.path.join(self.T, "app.log"), "a"), stderr=subprocess.STDOUT, creationflags=0x08000000); self.pids.append(self.p.pid)
        for _ in range(240):
            time.sleep(0.25)
            try:
                k = json.load(open(self.note, encoding="utf-8"))
                if k.get("key"): self.k = k; self.call("/videos"); break
            except (OSError, ValueError, KeyError): pass
        else: raise SystemExit("the test copy did not start")
        assert self.k["address"].endswith(str(PORT)), self.k["address"]; threading.Thread(target=self.hear, args=(self.k,), daemon=True).start()
    def kill(self):
        if self.p: subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.p.pid)], capture_output=True); self.p.wait(); self.p = None; time.sleep(0.5)
    def hear(self, k):
        try:
            with urllib.request.urlopen(urllib.request.Request(k["address"] + "/events", headers={"X-Key": k["key"]})) as a:
                for l in a:
                    if l.startswith(b"data: ") and b'"flow"' in l[:40]: self.ev.append((time.time(), len(l)))
        except (OSError, ValueError): pass
    def call(self, path, body=None):
        q = urllib.request.Request(self.k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": self.k["key"], "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(q, timeout=120) as a: b = a.read(); return json.loads(b) if b else None
        except urllib.error.HTTPError as e: return {"refused": e.read().decode("utf-8", "replace"), "code": e.code}
    def trace(self, video=None, since=0):
        L = [json.loads(l) for l in open(os.path.join(self.T, "trace.jsonl"), encoding="utf-8") if l.endswith("\n")] if os.path.exists(os.path.join(self.T, "trace.jsonl")) else []; return [x for x in L if x["t"] >= since and video in (None, x["v"])]
    def file(self, name, words="stand-in"):
        f = os.path.join(self.T, "materials", name); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w").write(words); return f.replace("\\", "/")
    def close(self):
        self.kill()
        for v in dict.fromkeys(self.made): shutil.rmtree(os.path.join(APP, v), ignore_errors=True)
        shutil.rmtree(self.T, ignore_errors=True); return {"videos": list(dict.fromkeys(self.made)), "folder": self.T, "left": [x for x in [*(os.path.join(APP, v) for v in self.made), self.T] if os.path.exists(x)]}

Q = urllib.request.quote
def base():
    env = dict(os.environ); os.environ["SKILLS_HOME"] = os.path.join(tempfile.gettempdir(), "unused"); sys.path.insert(0, HERE); import flow_build; os.environ.clear(); os.environ.update(env)
    return {"name": "Among Us Short", "resources": flow_build.RESOURCES, "agents": flow_build.agents()}
def own_words(q): sys.path.insert(0, os.path.join(APP, "engine")); import flow; return flow.own_words(q)      # is it the reviewer's own work, or only its remarks?
def workflow(name): return base() if name == "base" else json.load(open(os.path.join(APP, "research", name, "workflow.json"), encoding="utf-8"))

# ---------- a. loading ----------
def load(app, name, w, bend=None):
    """through the doors of the builder page. -> what was refused, what was let go without a word, the size of the file"""
    skill, rep = w["name"], {"refused": [], "bent": [], "dropped": []}; w = json.loads(json.dumps(w))
    for a in w["agents"]:                                                      # the doors refuse a field the app does not know (the talking video's "hidden"): it is taken out here, and said
        for k in [k for k in a if k not in A_KEYS]: rep["bent"].append(f"agent {a['id']}: the field '{k}' taken out, the app does not know it"); del a[k]
    for f in bend or []: rep["bent"].append(f(w))
    o = app.call("/flow/skill/new", {"name": skill}); rep["refused"] += [f"new: {o}"] if "refused" in (o or {}) else []
    ops = [{"op": "resource.add", "resource": r} for r in w["resources"]] + [{"op": "agent.add", "agent": a} for a in w["agents"]]; t0 = time.time(); o = app.call("/flow/skill", {"name": skill, "branch": "main", "ops": ops}); rep["seconds"] = round(time.time() - t0, 2)
    if not o.get("ok"): rep["refused"].append(o.get("why") or o); return None, rep
    d = json.load(open(os.path.join(app.T, "skills", skill + ".flow"), encoding="utf-8")); R, A = {r["id"]: r for r in d["resources"]}, {a["id"]: a for a in d["agents"]}; rep["kb"] = round(os.path.getsize(os.path.join(app.T, "skills", skill + ".flow")) / 1024)
    for r in w["resources"]: rep["dropped"] += [f"resource {r['id']}: {k}={r[k]!r} -> {R[r['id']].get(k)!r}"[:200] for k in r if k not in R[r["id"]] or R[r["id"]][k] != r[k]]
    for a in w["agents"]:
        b = A[a["id"]]; rep["dropped"] += [f"agent {a['id']}: {k}={a[k]!r} -> {b.get(k, 'gone')!r}"[:300] for k in a if k not in ("steps", "crew", "fixed", "examples", "rules") and b.get(k) != a[k]]
        rep["dropped"] += [f"agent {a['id']} step {n}: {k}={s[k]!r} -> {t.get(k, 'gone')!r}"[:300] for n, (s, t) in enumerate(zip(a["steps"], b["steps"])) for k in s if s[k] and t.get(k) != s[k]]
    for b in w.get("branches") or [] if isinstance(w.get("branches"), list) else []:
        app.call("/flow/branch", {"name": skill, "do": "new", "branch": b["name"]}); o = app.call("/flow/skill", {"name": skill, "branch": b["name"], "ops": [{"op": "resource.set", "id": i, "set": c} for i, c in b["changes"].get("resources", {}).items()]}); rep["branch " + b["name"]] = o.get("ok") or o
    import re
    known = open(os.path.join(APP, "engine", "flow_tools.py"), encoding="utf-8").read(); T_ = set(re.findall(r'^@tool\("(\w+)"', known, re.M)); H = set(re.findall(r'^@before_hook\("(\w+)"', known, re.M)) | {"animation_slots"}; C = set(re.findall(r'^@check_hook\("(\w+)"', known, re.M))
    rep["unknown"] = {"tools": sorted({x for a in w["agents"] for x in [a.get("tool"), *(s.get("tool") for s in a["steps"])] if x and x not in T_}), "hands": sorted({x for a in w["agents"] for x in a.get("tools") or [] if x not in ("look", "edit")}), "before": sorted({x for a in w["agents"] for s in a["steps"] for x in s.get("before") or [] if x not in H}), "check": sorted({x for a in w["agents"] for s in a["steps"] for x in ([s["check"]] if isinstance(s.get("check"), str) else s.get("check") or []) if x not in C})}
    return d, rep

# ---------- the stand-ins' answers ----------
def rows(name, change=0, n=6): return "\n\n".join(f"## {name} {k}\n- (stand-in) row {k} of {name}" + (f", changed {change}" if change and k == 1 else "") for k in range(1, n + 1))
def answers(d, ripple=True, n=6, **more):
    """ripple: whoever adjusts really changes something (the worst case); else whoever adjusts leaves its work as it is"""
    R, out = {r["id"]: r for r in d["resources"]}, {}
    for a in d["agents"]:
        for i, s in enumerate(a["steps"]):
            key = f"{a['id']}.{i}"; tool = s.get("tool") or (a["tool"] if a["kind"] != "one" else None); give = s["gives"] if tool or a["kind"] == "tool" else [g for g in s["gives"] if R[g]["kind"] not in BY_CODE]; whole = lambda c: "\n".join(f"=== {g} ===\n{rows(R[g]['name'], c, n)}" for g in give)
            if a["finds"] and not (tool or a["kind"] == "tool"): continue
            if any(R[g]["kind"] in ("change", "video") for g in s["gives"]) and not (tool or a["kind"] == "tool"):      # it works on the video itself: a word laid into it, and another size of that word at each later round
                word, put = "word_" + key.replace(".", "_"), lambda c: {"do": "set", "items": word, "size": c}; add = {"do": "add", "to": "over_frame", "kind": "text", "id": word, "style": "stress", "text": a["name"], "start": 0, "end": 2, "place": {"x": 540, "y": 300}, "size": 40}; said = lambda c: "\n".join(f"=== {g} ===\n{rows(R[g]['name'], c, n)}" for g in give) or "Did my part."
                out[key] = [{"edit": [{"do": "style", "name": "stress", "font": "Arial", "size": 44, "color": [220, 220, 228]}, {"do": "end", "at": 10}, add], "text": said(0)}] + [{"edit": [put(100 + c)], "text": said(c)} for c in range(1, 60)]; out[key + ":note"] = [{"edit": [put(200 + c)], "text": said(f"note {c}")} for c in range(1, 9)]; out[key + ":adjust"] = [{"edit": [put(41 + c)], "text": said(f"adjust {c}")} for c in range(1, 50)] if ripple else "=== nothing ==="; continue
            if not give: out[key] = "Did my part."; continue
            out[key] = whole(0); out[key + ":note"] = [whole(f"note {c}") for c in range(1, 9)]; out[key + ":adjust"] = [whole(f"adjust {c}") for c in range(1, 60)] if ripple else (whole(0) if tool or a["kind"] == "tool" else "=== nothing ===")
    out.update(more); return out

# ---------- driving ----------
class Video:
    def __init__(self, app, skill, d, title="stress", branch="main"):
        self.app, self.d, self.R, self.A = app, d, {r["id"]: r for r in d["resources"]}, {a["id"]: a for a in d["agents"]}; o = app.call("/flow/video/new", {"skill": skill, "branch": branch, "title": "Stress " + title}); self.name = o["video"]; app.made.append(self.name); self.t0 = time.time(); self.gets = []; self.log = []
    def do(self, what, **a): o = self.app.call("/flow/video/" + what, {"video": self.name, **a}); self.log.append((what, a, o)); return o
    def get(self):
        t = time.time(); o = self.app.call("/flow/video?name=" + Q(self.name)); self.gets.append(time.time() - t); return o
    def run(self): return self.get()["run"]
    def res(self, i, v=""): return self.app.call(f"/flow/video/resource?name={Q(self.name)}&id={i}&v={v}")
    def give(self, i, without=()):
        k = self.R[i]["kind"]
        if i in without: return self.do("give", resource=i, material=None)
        if k in ("text", "list"): return self.do("give", resource=i, material={"text": rows(self.R[i]["name"], 0, 3)})
        ext = {"video": "mp4", "sound": "wav"}[k]; F = [self.app.file(f"{i} {n}.{ext}") for n in (1, 2)]; m = [x["id"] for x in self.do("add", paths=F)["materials"]["variable"] if x["name"] in [os.path.basename(f) for f in F]]; return self.do("give", resource=i, material=m)
    def start(self, without=(), lazy=False):
        if not lazy:
            for i, r in self.R.items():
                if r["type"] == "variable" and not r["asked_by"]: self.give(i, without)
        return self.do("run")
    def drive(self, until=None, limit=150, without=(), hold=(), idle=False):
        """gives and approves until the end, or until until(run) -> finished | until | failed | stuck | waits (only held gates are left) | slow"""
        t0 = time.time(); still = 0; empty = {}
        while time.time() - t0 < limit:
            r = self.run(); S, W = r["steps"], [i for i, x in r["resources"].items() if x["state"] == "approval"]; G = [i for i, x in r["resources"].items() if x["state"] == "give"]
            if until and until(r): return "until"
            if r["state"] == "finished": return "finished"
            work = any(s["state"] == "working" for s in S.values())
            if not work or not idle:
                go = [i for i in W if i not in hold]
                if G or go:
                    still = 0
                    for i in G: self.give(i, without); empty[i] = empty.get(i, 0) + (i in without)
                    if max(empty.values(), default=0) > 3: return "asks for it again: nothing can be made without"
                    for i in go: self.do("approve", resource=i)
                    time.sleep(0.05); continue
            if not work:
                still += 1
                if still > 6: return "failed" if any(s["state"] == "failed" for s in S.values()) else "waits" if W else "stuck"
            else: still = 0
            time.sleep(0.1)
        return "slow"
    def trace(self, since=0): return self.app.trace(self.name, since)
    def left(self): r = self.run(); return {**{k: s["state"] for k, s in r["steps"].items() if s["state"] != "done"}, **{i: x["state"] for i, x in r["resources"].items() if x["state"] != "ready"}}
    def after(self, rids):
        """what should look again after a change of these: by the drawing, and a later step of the same agent comes after its earlier one -> {key}"""
        seen, todo = set(), list(rids)
        while todo:
            g = todo.pop(); todo += [i for i, r in self.R.items() if r["asked_by"] == g and i not in seen]; seen.add(g)
            for a in self.d["agents"]:
                for n, s in enumerate(a["steps"]):
                    k = f"{a['id']}.{n}"
                    if k not in seen and (g in a["reads"] or g in a["always"] or s["after"] == g or any(g in b["gives"] for b in a["steps"][:n])): seen.add(k); todo += [x for x in s["gives"] if x not in seen]
        return {x for x in seen if "." in x}
def wrong_starts(L):
    """a step that started before what it needs was ready, or whose maker was about to do it over"""
    out = []
    for x in L:
        if x["e"] != "begin": continue
        for i, (st, v, mk) in x["needs"].items():
            if st != "ready": out.append(f"{x['k']} started while {i} was '{st}'")
            elif mk not in ("done", "given"): out.append(f"{x['k']} started on {i} v{v} while its maker's step was '{mk}'")
    return out
def beside(L):
    """the most steps at work at once, and which"""
    at, best = set(), set()
    for x in L:
        if x["e"] == "begin": at.add(x["k"])
        elif x["e"] in ("end", "fail", "dropped"): at.discard(x["k"])
        if len(at) > len(best): best = set(at)
    return sorted(best)
def size(app, v): f = os.path.join(APP, v.name, "flow.json"); return round(os.path.getsize(f) / 1024, 1)

# ---------- b. and c.: one workflow through all of it ----------
def pick(d):
    """which thing each test is tried on, found from the shape of the workflow"""
    R = {r["id"]: r for r in d["resources"]}; O = sorted(d["agents"], key=lambda a: (a["x"], a["y"])); one = [a for a in O if a["kind"] == "one" and not a["finds"]]; texts = lambda a: [g for s in a["steps"] if not s.get("tool") for g in s["gives"] if R[g]["kind"] in ("text", "list")]
    T = [(a, g) for a in O for s in a["steps"] if s.get("tool") or a["kind"] == "tool" for g in s["gives"]]; mid = [a for a in O if not a["finds"] and a["kind"] != "tool"]; late = [g for a in O[len(O) * 2 // 3:] for g in texts(a) + [g for s in a["steps"] for g in s["gives"] if R[g]["kind"] == "log"] if not a["finds"]]
    return {"early": next(g for a in one for g in texts(a)), "late": late[0] if late else None, "tool": T[len(T) // 2][1] if T else None, "send": [a["id"] for a in O if a["finds"] == "send_back"], "break": mid[len(mid) // 2]["id"], "again": mid[len(mid) // 2]["id"], "gate": next((r["id"] for r in d["resources"] if r["gate"]), None)}
def noted(v, on, text="a small change"):
    t0 = time.time(); r0 = v.run(); o = v.do("note", on=on, text=text)
    if "refused" in o: return {"on": on, "refused": o["refused"]}
    st = v.drive(lambda r: r["resources"][on]["state"] == "approval", 60, hold=[on]); before = [x["k"] for x in v.trace(t0) if x["e"] == "begin"]; r1 = v.run(); t1 = time.time(); v.do("approve", resource=on); end = v.drive(limit=200); L = v.trace(t1); r2 = v.run()
    want = v.after([on]); wide = v.after(next(s["gives"] for a in v.d["agents"] for s in a["steps"] if on in s["gives"])); did = [(x["k"], x["mode"] or "ANEW") for x in L if x["e"] == "begin"]; keys = {k for k, _ in did} | {x["k"] for x in L if x["e"] == "skip"}
    return {"on": on, "waited": st, "worked for the note": before, "end": end, "left": v.left() if end != "finished" else {}, "looked again": sorted(keys), "adjusted": [k for k, m in did if m == "adjust"], "looked, nothing to do": [x["k"] for x in L if x["e"] == "skip"], "ANEW": [k for k, m in did if m == "ANEW"], "should, did not": sorted(want - keys), "did, should not": sorted(keys - wide), "twice": sorted({k for k, _ in did if sum(k == q for q, _ in did) > 1}), "wrong starts": wrong_starts(L), "versions": {i: x["v"] for i, x in r2["resources"].items() if x["v"] != r0["resources"][i]["v"]}, "seconds": round(time.time() - t0, 1)}
def tests(app, name, w, bend=None):
    d, out = load(app, name, w, bend); out = {"load": out}
    if not d: return out
    S, P = w["name"], pick(d); out["pick"] = P; print("==", name, "loaded", out["load"], flush=True); keys = [f"{a['id']}.{n}" for a in d["agents"] for n in range(len(a["steps"]))]
    # the whole run; gates approved at once
    app.answers(answers(d)); v = Video(app, S, d, f"{name} whole"); n0 = len(app.ev); v.start(); end = v.drive(); L = v.trace(); B = [x for x in L if x["e"] == "begin"]; app_ev = app.ev[n0:]
    out["whole"] = {"end": end, "left": v.left() if end != "finished" else {}, "steps": len(keys), "seconds": round((L[-1]["t"] - L[0]["t"]) if L else 0, 1), "order": [x["k"] for x in B], "never": sorted(set(keys) - {x["k"] for x in L if x["e"] in ("begin", "skip")}), "more than once": sorted({x["k"] for x in B if sum(y["k"] == x["k"] for y in B) > 1}), "at once": beside(L), "wrong starts": wrong_starts(L), "units": {x["k"]: x["n"] for x in L if x["e"] == "units"},
                    "GET /flow/video ms": [round(1000 * sorted(v.gets)[len(v.gets) // 2]), round(1000 * max(v.gets))], "events": len(app_ev), "event KB": round(max((x[1] for x in app_ev), default=0) / 1024, 1), "flow.json KB": size(app, v)}
    print("  whole", json.dumps(out["whole"])[:900], flush=True)
    # notes on the finished video: early, late, on what a tool made
    out["notes"] = [noted(v, P[x]) for x in ("early", "late", "tool") if P[x]]; print("  notes", json.dumps(out["notes"])[:1500], flush=True)
    r = v.run(); out["again"] = None
    t0 = time.time(); o = v.do("again", agent=P["again"]); end = v.drive(); L = v.trace(t0); did = [(x["k"], x["mode"] or "ANEW") for x in L if x["e"] == "begin"]; out["again"] = {"agent": P["again"], "answer": o, "end": end, "did": did, "should, did not": sorted((v.after([g for s in v.A[P["again"]]["steps"] for g in s["gives"]]) | {f"{P['again']}.0"}) - {x["k"] for x in L if x["e"] in ("begin", "skip")}), "wrong starts": wrong_starts(L)}; print("  again", json.dumps(out["again"])[:600], flush=True)
    out["size after all"] = {"flow.json KB": size(app, v), "event KB": round(max(x[1] for x in app.ev[n0:]) / 1024, 1), "GET ms": round(1000 * sorted(v.gets[-20:])[10]), "says": len(v.run()["says"])}
    # the same note when whoever adjusts leaves its work as it is
    app.answers(answers(d, False)); v = Video(app, S, d, f"{name} quiet"); v.start(); v.drive(); x = noted(v, P["early"]); out["quiet note"] = {k: x.get(k) for k in ("on", "end", "adjusted", "looked, nothing to do", "ANEW", "versions", "should, did not", "wrong starts")}; print("  quiet", json.dumps(out["quiet note"])[:500], flush=True)
    # gone without everything that may be left out: every variable but the first
    var = [r["id"] for r in d["resources"] if r["type"] == "variable"]; app.answers(answers(d)); v = Video(app, S, d, f"{name} without"); v.start(var[1:] or var); end = v.drive(without=var[1:] or var); L = v.trace(); out["go without"] = {"without": var[1:] or var, "end": end, "left": v.left() if end != "finished" else {}, "had nothing to do": [x["k"] for x in L if x["e"] == "skip"], "wrong starts": wrong_starts(L)}; print("  without", json.dumps(out["go without"])[:500], flush=True)
    # each reviewer sends back: for ever (the limit)
    out["reviewers"] = []
    for aid in P["send"]:
        a = next(x for x in d["agents"] if x["id"] == aid); to = (a["back"] or [None])[0]; issue = {"issues": [{"agent": to, "at": 1, "problem": f"problem found by {aid}", "fix": "correct it"}], "feedback": "not good yet"}
        ans = answers(d); ans.pop(f"{aid}.0", None); ans[f"{aid}.0"] = "\n".join(f"=== {g} ===\n{rows(v.R[g]['name'], 0)}" for g in a["steps"][0]["gives"] if own_words(v.R[g])) + "\n=== what_i_found ===\n" + json.dumps(issue) if any(own_words(v.R[g]) for g in a["steps"][0]["gives"]) else json.dumps(issue); app.answers(ans); v = Video(app, S, d, f"{name} back"); v.start(); end = v.drive(limit=200); L = v.trace(); says = [s["text"][:160] for s in v.run()["says"] if s["who"] == a["name"]]; got = [x for x in L if x["e"] == "begin" and x["pend"].get("problems")]
        out["reviewers"].append({"reviewer": aid, "to": to, "kind": a["kind"], "end": end, "left": v.left() if end != "finished" else {}, "reviewed": sum(x["e"] == "begin" and x["k"] == f"{aid}.0" for x in L), "sent back to step": sorted({x["k"] for x in got}), "times": len(got), "steps of it": [s["gives"] for s in v.A[to]["steps"]] if to else None, "tool step": bool(to and (v.A[to]["steps"][-1].get("tool") or v.A[to]["kind"] == "tool")), "says": says[-3:], "wrong starts": sorted(set(wrong_starts(L))), "its own resource reads": {g: v.res(g)["text"][:80] for g in a["steps"][0]["gives"]}}); print("  back", json.dumps(out["reviewers"][-1])[:900], flush=True)
    # a step that breaks twice, then goes on
    b = P["break"]; ans = answers(d); good = ans.get(f"{b}.0"); ans[f"{b}.0"] = [{"fail": "it broke"}, {"fail": "it broke again"}, *([good] * 40)]; app.answers(ans); v = Video(app, S, d, f"{name} break"); v.start(); e1 = v.drive(); L = v.trace(); r = v.run(); o = v.do("go_on", agent=b); e2 = v.drive(); L2 = v.trace(); out["break"] = {"agent": b, "stopped as": e1, "error": r["steps"][f"{b}.0"]["error"], "others done": sum(s["state"] == "done" for s in r["steps"].values()), "after go on": e2, "done twice": sorted({x["k"] for x in L2 if x["e"] == "end" and sum(y["e"] == "end" and y["k"] == x["k"] for y in L2) > 1}), "wrong starts": wrong_starts(L2)}; print("  break", json.dumps(out["break"])[:500], flush=True)
    # stop, run, and the app closed hard in the middle
    app.answers(answers(d)); v = Video(app, S, d, f"{name} stop"); v.start(); n = len(keys); done = lambda f: lambda r: sum(s["state"] == "done" for s in r["steps"].values()) >= n * f and any(s["state"] == "working" for s in r["steps"].values())
    v.drive(done(0.3)); v.do("stop"); time.sleep(0.6); r = v.run(); stopped = {"state": r["state"], "working": [k for k, s in r["steps"].items() if s["state"] == "working"], "making": [i for i, x in r["resources"].items() if x["state"] == "making"]}; v.do("run"); v.drive(done(0.6)); app.kill(); app.start(); r = v.run(); restarted = {"state": r["state"], "working": [k for k, s in r["steps"].items() if s["state"] == "working"], "making": [i for i, x in r["resources"].items() if x["state"] == "making"], "done": sum(s["state"] == "done" for s in r["steps"].values())}; v.do("run"); end = v.drive(); L = v.trace(); out["stop and restart"] = {"after stop": stopped, "after restart": restarted, "end": end, "finished twice": sorted({x["k"] for x in L if x["e"] == "end" and sum(y["e"] == "end" and y["k"] == x["k"] for y in L) > 1}), "wrong starts": wrong_starts(L), "left": v.left() if end != "finished" else {}}; print("  stop", json.dumps(out["stop and restart"])[:600], flush=True)
    # one gate left waiting while everything else goes on
    out["gates held"] = []
    for g in [r["id"] for r in d["resources"] if r["gate"]]:
        v = Video(app, S, d, f"{name} gate"); v.start(); end = v.drive(hold=[g]); r = v.run(); late = v.after([g]); out["gates held"].append({"gate": g, "end": end, "done meanwhile": sum(s["state"] == "done" for s in r["steps"].values()), "not started": sum(s["state"] == "todo" for s in r["steps"].values()), "could have gone on, did not": sorted(k for k, s in r["steps"].items() if s["state"] == "todo" and k not in late), "went past it": sorted(k for k, s in r["steps"].items() if s["state"] == "done" and k in late)})
    print("  gates", json.dumps(out["gates held"])[:900], flush=True); return out

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); want = [x for x in sys.argv[1:] if x in ALL] or ALL; f = os.path.join(APP, "cache", "stress_results.json"); app = App(); res = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    try:
        app.start()
        for name in want:
            t0 = time.time()
            try: res[name] = tests(app, name, workflow(name))
            except Exception as e:
                import traceback; traceback.print_exc(); res[name] = {"harness broke": repr(e)}
            res[name]["harness seconds"] = round(time.time() - t0); json.dump(res, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        log = open(os.path.join(app.T, "app.log"), encoding="utf-8", errors="replace").read(); print("--- errors in the app's log:", [l for l in log.splitlines() if "Error" in l or "Traceback" in l][:20])
    finally: print("cleaned:", app.close())
