# Free checks of the second supplier (engine/supplier.py): agents on GPT models, worked by a STAND-IN of the Codex program that answers like "codex exec --json".
# No model, nothing paid, no ChatGPT plan, nothing that is heard. What a real Codex does is NOT proven here: research/inside the app/gpt/REPORT.md
#   python tools/test_supplier.py      about half a minute; everything lies in a folder of its own
import os, re, sys, json, time, types, shutil, tempfile, threading, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_supplier_"); ENG = os.path.join(APP, "engine")
os.environ.update(WORKSPACE=os.path.join(T, "workspace"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=os.path.join(T, "state", "app.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock"), PYTHONIOENCODING="utf-8", GPT_MODELS=os.path.join(T, "models.json"), OPENAI_API_KEY="not-a-key")
os.environ.pop("FLOW_STAND_IN", None); sys.path[:0] = [ENG, HERE]
PLAY, SEEN = os.path.join(T, "play.json"), os.path.join(T, "seen"); os.makedirs(SEEN)
CODEX = os.path.join(T, "codex.py"); open(CODEX, "w", encoding="utf-8").write(r'''
import os, sys, json, time, uuid, tomllib, subprocess
PLAY, SEEN, a = sys.argv[1], sys.argv[2], sys.argv[3:]; P = json.load(open(PLAY, encoding="utf-8")); say = lambda **o: print(json.dumps(o), flush=True)
if a[:2] == ["login", "status"]: print(P.get("login", "Logged in using ChatGPT"), file=sys.stderr); sys.exit(P.get("login_code", 0))
assert a[0] == "exec"; text = sys.stdin.buffer.read().decode("utf-8"); o = {"text": text, "set": {}, "flags": [], "images": [], "key": "OPENAI_API_KEY" in os.environ, "pid": os.getpid()}; i = 1
while i < len(a):
    if a[i] == "-c": o["set"].update({a[i + 1].split("=", 1)[0]: tomllib.loads("v = " + a[i + 1].split("=", 1)[1])["v"]}); i += 2
    elif a[i] in ("--model", "--sandbox", "--color"): o[a[i][2:]] = a[i + 1]; i += 2
    elif a[i] == "--image": o["images"].append(open(a[i + 1], "rb").read().decode("latin-1")); i += 2
    else: o["flags"].append(a[i]); i += 1
o["system"] = open(o["set"]["model_instructions_file"], encoding="utf-8").read(); s = {k[19:]: v for k, v in o["set"].items() if k.startswith("mcp_servers.editor.")}
if s:
    r = subprocess.run([s["command"], *s["args"]], input='{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n', env={**os.environ, **s["env"]}, capture_output=True, text=True, encoding="utf-8", timeout=30); o["tools"] = [t["name"] for t in json.loads(r.stdout.splitlines()[0])["result"]["tools"]]
json.dump(o, open(os.path.join(SEEN, f"{time.time():.6f} {uuid.uuid4().hex[:4]}.json"), "w", encoding="utf-8"))
say(type="thread.started", thread_id="t"); say(type="turn.started")
if P.get("sleep"):
    subprocess.Popen([sys.executable, "-c", "import time, sys; open(sys.argv[1], 'w').write(str(__import__('os').getpid())); time.sleep(60)", os.path.join(SEEN, "child")]); time.sleep(60)
if P.get("fail"): say(type="error", message=P["fail"]); say(type="turn.failed", error={"message": P["fail"]}); sys.exit(1)
L = P.get("answers") or []; mine = next((x for x in L if x["when"] in text), {"say": P.get("say", "")})["say"]
say(type="item.completed", item={"id": "1", "type": "agent_message", "text": "I look first.", "phase": "commentary"}); say(type="item.completed", item={"id": "2", "type": "agent_message", "text": mine})
say(type="turn.completed", usage={"input_tokens": 1_000_000, "cached_input_tokens": 400_000, "output_tokens": 100_000, "reasoning_output_tokens": 5})
''')
THERE = json.dumps([sys.executable, CODEX, PLAY, SEEN]); os.environ["CODEX_PROGRAM"] = THERE
json.dump({"models": [{"name": "gpt-sees", "title": "GPT Sees", "sees": True, "price": {"new": 1, "read": 0.5, "out": 10}}, {"name": "gpt-blind", "title": "GPT Blind", "sees": False}]}, open(os.environ["GPT_MODELS"], "w"))
import places, safe, supplier, flow_skill as FS, flow, flow_work, flow_app, crew, diary, desk
from edit import Edit
diary.LOGS = os.path.join(T, "logs"); ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:900], flush=True)
def wait(cond, s=20):
    t0 = time.time()
    while not cond() and time.time() - t0 < s: time.sleep(0.03)
    return bool(cond())
def play(**k):
    json.dump(k, open(PLAY, "w", encoding="utf-8")); supplier.signed.clear()
    for f in os.listdir(SEEN): os.remove(os.path.join(SEEN, f))
def seen(): return [json.load(open(os.path.join(SEEN, f), encoding="utf-8")) for f in sorted(os.listdir(SEEN)) if f.endswith(".json")]
ASKED = []
class Claude:
    """crew.Worker, played: the Claude agent of these checks"""
    def __init__(self, who, a, server, program, heard): self.a, self.worth, self.use = a, 0.0, {"new": 0, "read": 0, "out": 0}
    def ask(self, text, pics=()): ASKED.append((self.a["model"], text)); self.worth += 0.002; self.use = {"new": 7, "read": 0, "out": 3}; return "=== final ===\nClaude's end"
    def close(self): pass
crew.Worker = Claude; app = types.SimpleNamespace(show=None, change=threading.RLock(), address="http://127.0.0.1:9", key="k", tell=lambda o: None, settings=None); n_ = [0]
R = lambda i, kind="text", **k: {"id": i, "name": i.capitalize(), "kind": kind, **k}; IDEA = R("idea", type="variable")
A = lambda i, model, reads, gives, **k: {"id": i, "name": i.capitalize(), "model": model, "reads": reads, "steps": [{"works": [i], "gives": gives}], **k}
def video(res, agents, **given):
    n_[0] += 1; s = FS.new(f"Run {n_[0]}", {"resources": [IDEA, *res], "agents": agents}); d = os.path.join(T, "state", "projects", f"v{n_[0]}"); os.makedirs(d)
    worked, said = Edit(os.path.join(d, "project.json")).run([{"do": "new", "title": f"v{n_[0]}"}], "you"); assert worked, said
    json.dump({"skill": s, "branch": "main", "materials": [{"id": "m1", "name": "a.png", "path": os.path.join(T, "a.png")}]}, open(os.path.join(d, "flow.json"), "w")); r = flow.FlowRun(d, flow_work.Maker(flow_app.Flows(app))); r.give("idea", {"text": "c\u00e1ts \"and\"\ndogs"})
    for k, v in given.items(): r.give(k, v)
    r.start(); return r
state = lambda r, k: r.view()["steps"][k]; ended = lambda r, k: wait(lambda: state(r, k)["state"] in ("done", "failed")); text = lambda r, g: (r.load_content(g, r.R[g]["v"]) or {}).get("text")

# two suppliers in one workflow
play(say="=== draft ===\nThe draft by GPT"); r = video([R("draft"), R("final")], [A("thinker", "gpt-sees", ["idea"], ["draft"], instructions="Think \u00fc well."), A("closer", "sonnet", ["draft"], ["final"])])
t("a workflow with a GPT agent and a Claude agent runs to its end", wait(lambda: r.r["state"] == "finished"), r.view()); S = seen(); o = S[0] if S else {}
t("Claude reads what GPT made", ASKED and ASKED[-1][0] == "sonnet" and "The draft by GPT" in ASKED[-1][1]); t("the answer is read the same way", text(r, "draft") == "The draft by GPT" and text(r, "final") == "Claude's end", (text(r, "draft"), text(r, "final")))
a = r.A["thinker"]; t("GPT is told the same words as a Claude agent: the skill, the frame, the message", o["system"] == flow_work.system(a, r.d["skill"]) + crew.ALONE and "IDEA\nc\u00e1ts \"and\"\ndogs" in o["text"] and "=== draft ===" in o["text"], o)
t("the model and the effort are named, nothing is kept, it may only read", o["model"] == "gpt-sees" and o["set"]["model_reasoning_effort"] == (a.get("effort") or "high") and "--ephemeral" in o["flags"] and o["sandbox"] == "read-only")
t("it has no shell, no web, no picture maker", not any(o["set"][f"features.{x}"] for x in supplier.OFF) and o["set"]["web_search"] == "disabled"); t("a key in the surroundings is not handed on: it would be billed", o["key"] is False)
s = r.S["thinker.0"]; t("its tokens become credits by the list: 0.6 M new, 0.4 M read again, 0.1 M written", s["credits"] == 1800, s); L = [json.loads(l) for f in os.listdir(diary.LOGS) for l in open(os.path.join(diary.LOGS, f), encoding="utf-8")]; L = [x for x in L if x["what"] == "flow job"]
t("both stand in the one ledger", [(x["model"], x["worth"], x["tokens"]["out"]) for x in L] == [("gpt-sees", 1.8, 100000), ("sonnet", 0.002, 3)], L)

# again, and pictures
w = supplier.Worker("x", {"model": "gpt-sees", "prompt": "p", "tools": [], "effort": "low"}, ("", "")); play(say="one"); w.ask("first", [b"A"]); w.ask("second", [b"B"]); o = seen()[1]
t("asked again, it gets the talk so far and its pictures once more, in their order", o["images"] == ["A", "B"] and re.search(r"first.*one.*first 1 pictures.*second", o["text"], re.S), o); t("  ... and pays for both", w.use == {"new": 1200000, "read": 800000, "out": 200000} and round(w.worth, 3) == 3.6)
t("the picture files are gone afterwards", not os.listdir(os.path.join(places.STATE, "crew", "pics")))
w = supplier.Worker("Flow [\"v\"]", {"model": "gpt-sees", "prompt": "p", "tools": ["edit", "look"], "effort": "low"}, ("http://127.0.0.1:9", "k")); play(say="x"); w.ask("q"); o = seen()[0]
t("an agent that works on the video gets the app's own tools, and only its own", sorted(o["tools"]) == ["edit", "look"] and o["set"]["mcp_servers.editor.env"]["EDITOR_WHO"] == "Flow [\"v\"]", o.get("tools"))
from PIL import Image
pic = os.path.join(T, "a.png"); Image.new("RGB", (20, 20), "red").save(pic); PIC = R("pic", "video", type="variable")
play(say='{"issues": [], "feedback": "Fine."}'); r = video([PIC, R("review")], [A("judge", "gpt-sees", ["pic"], ["review"], sees=["pic"], finds="tell_me")], pic=["m1"]); ended(r, "judge.0"); S = seen()
t("a reviewer on GPT sees the pictures, and its review is read", state(r, "judge.0")["state"] == "done" and S and len(S[0]["images"]) == 1 and "Fine." in text(r, "review"), state(r, "judge.0"))
play(say="x"); r = video([PIC, R("review")], [A("judge", "gpt-blind", ["pic"], ["review"], sees=["pic"], finds="tell_me")], pic=["m1"]); ended(r, "judge.0"); e = state(r, "judge.0")["error"]
t("a model that cannot see is refused for work that needs eyes, before anything is asked", "GPT Blind cannot see pictures" in e and not seen() and desk.plain(e)[1] == "project", e)

# a crew, a model without a price
play(answers=[{"when": f"PART {k} OF 3", "say": f"=== list ===\npiece {k}"} for k in (1, 2, 3)]); r = video([R("parts", type="variable"), R("list")], [A("crew", "gpt-blind", ["parts"], ["list"], kind="crew", crew={"rule": "one subagent per part"})], parts={"text": "## Part 1\na\n\n## Part 2\nb\n\n## Part 3\nc"}); ended(r, "crew.0"); s = state(r, "crew.0")
t("a crew on GPT: three calls, put together in order", s["state"] == "done" and len(seen()) == 3 and re.search("piece 1.*piece 2.*piece 3", text(r, "list"), re.S), s); t("a model without a price: no credits, its tokens stand as plan", s["credits"] == 0 and s["plan"] == {"new": 1800000, "read": 1200000, "out": 300000}, s)

# Stop
def gone(pid): return not safe.alive(pid)
play(sleep=1); r = video([R("draft")], [A("thinker", "gpt-sees", ["idea"], ["draft"])]); C = os.path.join(SEEN, "child"); wait(lambda: os.path.isfile(C) and open(C).read()); child, pid = int(open(C).read()), seen()[0]["pid"]; t0 = time.time(); r.stop()
t("Stop ends Codex and what it started", wait(lambda: gone(pid) and gone(child), 8), (pid, child)); wait(lambda: r.S["thinker.0"]["credits"] > 0, 5); t("  ... what it was given is counted, by its letters", 0 < r.S["thinker.0"]["credits"] < 5, r.S["thinker.0"]); t("  ... and it is no failure", state(r, "thinker.0")["state"] != "failed", state(r, "thinker.0"))

# the limit
soon = time.localtime(time.time() + 7200); at = time.strftime("%H:%M", soon); play(fail=f"You've hit your usage limit. Upgrade to Pro or try again at {time.strftime('%I:%M %p', soon).lstrip('0')}."); r = video([R("draft"), R("final")], [A("thinker", "gpt-sees", ["idea"], ["draft"]), A("closer", "sonnet", ["draft"], ["final"])]); ended(r, "thinker.0"); e = state(r, "thinker.0")["error"]
t("the limit in plain words, with whose plan and when, and not tried twice", e == "the usage limit of your ChatGPT plan is reached; it is free again at " + at and len(seen()) == 1, (e, len(seen()))); t("  ... the same in Activity", desk.plain(e) == (f"the limit of your ChatGPT plan is reached. It is free again at {at}.", "go_on", "Go on"), desk.plain(e))
play(say="=== draft ===\nLate"); r.go_on("thinker"); t("  ... the video waits, and Go on finishes it", wait(lambda: r.r["state"] == "finished"), r.view()["steps"])
near = lambda s, sec: abs(supplier.limit_in("You've hit your usage limit. Try again " + s).at - time.time() - sec) < 90
t("the other ways Codex may say when", near("in 1 day 3 hours 32 minutes.", 99120) and time.strftime("%d %H:%M", time.localtime(supplier.limit_in("usage limit, try again at Dec 28th, 2027 3:05 PM.").at)) == "28 15:05"); t("a common error is no limit", supplier.limit_in("stream disconnected") is None)
play(fail="stream disconnected"); r = video([R("draft")], [A("thinker", "gpt-sees", ["idea"], ["draft"])]); ended(r, "thinker.0"); t("another error is tried once more, then said", len(seen()) == 2 and state(r, "thinker.0")["error"] == "Codex: stream disconnected", state(r, "thinker.0"))

# not there, not signed in, not in the list
def why(model="gpt-sees"): r = video([R("draft")], [A("thinker", model, ["idea"], ["draft"])]); ended(r, "thinker.0"); return state(r, "thinker.0")["error"]
play(say="x"); os.environ["CODEX_PROGRAM"] = "[]"; e = why(); t("no Codex: said in plain words", e == "Codex is not installed on this PC" and desk.plain(e)[0] == "Codex is not installed on this PC.", e)
os.environ["CODEX_PROGRAM"] = json.dumps([os.path.join(T, "nothing.exe")]); t("  ... also when its file is gone", why() == "Codex is not installed on this PC"); os.environ["CODEX_PROGRAM"] = THERE
play(login="Not logged in", login_code=1); e = why(); t("not signed in: said, nothing asked", "Codex is not signed in" in e and not seen(), e)
play(login="API key configured - sk-abcde***12345"); e = why(); t("signed in with a key, which is billed by use: refused, and no piece of the key is shown", "not signed in with a ChatGPT plan" in e and "sk-" not in json.dumps(r.view()) + e and not seen(), e)
play(say="x"); e = why("gpt-unknown"); t("a model that is not in the list: said, and the project stays readable", "gpt-unknown is not in the list" in e and not seen(), e)
try: FS.new("Wrong", {"resources": [IDEA], "agents": [A("x", "gemini", ["idea"], [])]}); e = ""
except FS.SkillError as x: e = str(x)
t("any other name is refused, with the names there are", "opus, sonnet, haiku, gpt-sees, gpt-blind" in e, e)
r = video([R("noise", "sound")], [A("singer", "gpt-sees", ["idea"], ["noise"])]); ended(r, "singer.0"); t("nothing that is heard is made by a GPT model either", "a sound is never made by a model" in state(r, "singer.0")["error"] and not seen(), state(r, "singer.0"))
os.environ.pop("GPT_MODELS"); M = supplier.models(); t("the app's own list can be read", len(M) >= 1 and all(m["title"] and "sees" in m for m in M.values()), M)
print(f"\n{ok} passed, {bad} failed", flush=True); shutil.rmtree(T, ignore_errors=True); os._exit(bool(bad))      # the watchers of the videos end with it
