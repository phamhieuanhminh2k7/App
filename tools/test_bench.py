# Free check of the workbench (engine/bench.py, bench_shot.mjs, bench_work.py, flow_tools_bench.py): no model. A drawn film of two seconds stands for the reference, a script stands for the agent.
import json, os, shutil, sys, tempfile, types
T = tempfile.mkdtemp(prefix="bench_"); os.environ["APP_NOTE"] = os.path.join(T, "app.json"); os.environ["HEAVY_LOCK"] = os.path.join(T, "heavy.lock"); APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8")
import subprocess, bench as B, flow_tools as FT, bench_work as W
good = bad = 0
def ok(what, x):
    global good, bad; good, bad = good + bool(x), bad + (not x); print("ok   " if x else "WRONG", what)
try:
    film = os.path.join(T, "ref.mp4"); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=1920x1080:r=25:d=2", "-pix_fmt", "yuv420p", film], check=True); w = os.path.join(T, "watched"); os.makedirs(w)
    json.dump({"info": {"seconds": 2.0, "fps": 25.0}}, open(os.path.join(w, "code.json"), "w")); json.dump([["one", 0.1, 0.4], ["two", 1.2, 1.5]], open(os.path.join(w, "words.json"), "w"))
    text = {"reference": f"film: {film}\nwatched: {w}"}; Q = {k: {"name": n, "kind": q, "about": ""} for k, n, q in (("reference", "Reference", "text"), ("page", "The picture", "text"), ("work_log", "Work log", "text"), ("kinds", "Kinds of work", "text"), ("video", "Film", "video"), ("sheet", "Side by side", "list"), ("code", "Seen by code", "text"))}
    ok("both boxes are in the app's list of tools", {"bench", "bench_film"} <= set(FT.TOOLS)); ok("a project with this box asks for trust", FT.runs_code("bench")); told = []
    page = "<!doctype html><meta charset=utf8><body style='margin:0;background:#ccc'><b id=a style='position:absolute;top:200px;font:80px Arial'>hello</b><script>function seek(t){a.style.left=(t*200-60)+'px'}</script>"
    who = 'Flow ["projects/a film", "maker"]'; call = lambda n, **a: B.do(n, a, who); txt = lambda r: r["content"][0]["text"]
    class Hands:
        use = {"new": 10, "read": 0, "out": 5}; worth = .01; asked = []
        def close(self): self.closed = True
    hands = Hands()
    class Maker:
        def worker(self, job, tools, turns=None): ok("the agent gets the bench's tools and many turns", tools[0] == "reference" and turns > 500); hands.heard = lambda o: None; return hands
        def talk(self, job, w, t, pics=()):
            hands.asked.append(t); n = len(hands.asked)
            if n == 1:
                r = call("look", at=[1]); ok("looking before there is a page is refused in words", r.get("isError") and "index.html" in txt(r)); ok("it writes the page", not call("write", file="index.html", text=page).get("isError"))
                r = call("look", at=[.5, 1.5]); ok("its picture stands under the reference's", len(r["content"]) == 2 and "above" in txt(r)); ok("words with their seconds", "1.20-1.50  two" in txt(call("words"))); ok("one second of the reference", len(call("reference", at=[1])["content"]) == 2)
                ok("consecutive pictures", "16 pictures" in txt(call("reference", **{"from": 0, "to": 1}))); ok("nothing outside its folder", call("write", file="../x.js", text="").get("isError")); ok("a wrong change changes nothing", call("change", file="index.html", changes=[{"old": "zzz", "new": ""}]).get("isError"))
                r = call("draw", page="index.html", to="t/a.png", width=300, height=300, at=[0, 1]); ok("pictures drawn once", "t/a_001.png" in txt(r)); hands.heard({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "mcp__editor__look"}]}}); call("log", kind="Look", made="x", reference="1 s"); return "I think it is done"
            if n == 2: ok("an unfilmed page does not pass as done", "not filmed whole" in t); r = call("film"); ok("letters cut by the edge are seen by code", "cut by the edge" in txt(r)); return "done"
            ok("it is asked for its kinds of work, with the count", "| look | 1 |" in t); return "looking; writing"
    job = types.SimpleNamespace(run=types.SimpleNamespace(name="projects/a film", Q=Q), agent={"id": "maker", "name": "Maker", "fixed": [], "examples": []}, used={"reference": 1}, notes=[], step={"works": ["the whole picture"]}, gives=["page", "work_log", "kinds"], read=lambda x: {"text": text[x], "files": []}, tell=told.append, check=lambda: None, procs=[])
    r = W.work(job, Maker()); ok("the page, the log and the kinds of work are given", "index.html" in r["page"]["text"] and "reference: 1 s" in r["work_log"]["text"] and "Counted by the app" in r["kinds"]["text"]); ok("the tokens are laid to a kind of work", B.lines(B.home("a film"), "messages.jsonl")[0]["does"] == ["look"])
    job.gives = ["video", "sheet", "code"]; r = W.film(job, Maker()); V = r["video"]["files"]; ok("three films: green, black, both", len(V) == 3 and all(os.path.getsize(f) > 1000 for f in V)); ok("a pair for every second", len(r["sheet"]["files"]) == 1); ok("nothing of it lies in the video's own folder", "level test" in V[0])
finally: shutil.rmtree(T, ignore_errors=True)
print(f"\n{good} ok, {bad} wrong"); sys.exit(bad > 0)
