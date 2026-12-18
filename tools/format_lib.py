# What the format tools share: talking to a running app (the owner's, or a test copy), asking an agent once, keeping the spend.
import os, sys, re, json, time, base64, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path.insert(0, os.path.join(APP, "engine"))
sys.stdout.reconfigure(encoding="utf-8")
import formats
NOTE = os.environ.get("FORMAT_APP") or os.path.join(APP, "cache", "app.json")       # which app: FORMAT_APP=<its cache/app.json> for a test copy
SPEND = os.environ.get("FORMAT_SPEND") or os.path.join(APP, "cache", "formats-test", "spend.jsonl")
def cfg(): return json.load(open(NOTE, encoding="utf-8"))
def post(path, body, timeout=900):
    c = cfg(); r = urllib.request.Request(c["address"] + path, json.dumps(body).encode(), {"X-Key": c["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as a: return json.load(a)
    except urllib.error.HTTPError as e: return {"error": e.code, "text": e.read().decode("utf-8", "replace")}
def get(path):
    c = cfg()
    with urllib.request.urlopen(urllib.request.Request(c["address"] + path, headers={"X-Key": c["key"]}), timeout=60) as a: return json.load(a)
def tool(name, args, who=""):
    o = post("/tool", {"name": name, "args": args, "who": who})
    return "\n".join(c.get("text", "[picture]") for c in o.get("content", [])) if "content" in o else json.dumps(o)
def edit(calls, who="format tools"): return tool("edit", {"calls": calls}, who)
def plan_now():
    for _ in range(30):
        try:
            p = get("/plan")
            if p: return p
        except Exception: pass
        time.sleep(1)
    raise RuntimeError("the app shows no video")
def frames(at):
    o = post("/tool", {"name": "look", "args": {"at": at}}); return base64.b64decode(next(c["data"] for c in o["content"] if c["type"] == "image"))
def spent():
    if not os.path.exists(SPEND): return 0.0
    return sum(json.loads(l)["worth"] for l in open(SPEND, encoding="utf-8") if l.strip())
def book(what, worth, **more):
    os.makedirs(os.path.dirname(SPEND), exist_ok=True)
    with open(SPEND, "a", encoding="utf-8") as h: h.write(json.dumps({"at": time.strftime("%H:%M:%S"), "what": what, "worth": round(worth, 4), **more}, ensure_ascii=False) + "\n")
def ask(what, model, prompt, text, pics=(), tools=(), effort="low"):
    """one agent, one question (it may use the app's tools on the open video) -> (answer, dollars). Every dollar is booked"""
    import crew, chat, safe, skills
    skills._guard(); ev = {}                                                   # a skill's job stops before a call its plan did not show (engine/skills.py BUDGET)
    def heard(o):
        if o.get("type") == "rate_limit_event" and (o.get("rate_limit_info") or {}).get("status") == "rejected": ev["at"] = o["rate_limit_info"].get("resetsAt") or None; ev["hit"] = True
    c = cfg(); w = crew.Worker(what, {"model": model, "effort": effort, "tools": list(tools), "prompt": prompt}, (c["address"], c["key"]), chat.program(), heard)
    try:
        try: a = w.ask(text, pics)
        except RuntimeError as e:
            if ev.get("hit") or safe.LIMIT.search(str(e)): raise safe.limit_in(str(e), ev.get("at"))      # the usage limit: the caller waits and goes on, never a "failed" verdict
            a = f"(failed: {e})"
        return a, w.worth
    finally:
        w.close(); book(what, w.worth, model=model); skills.BUDGET["spent"] += w.worth or 0.0
        if w.worth and what.startswith("pair "): skills.measured_cost("judge_pair", model, w.worth)
def json_in(a):
    m = re.search(r"\{.*\}", a, re.S)
    if not m: raise ValueError("no JSON in the answer: " + a[:300])
    return json.loads(m[0])
def blind(what, task, pics_or_texts, n=2, model="sonnet"):
    """a judge who sees two or more versions in a shuffled order, labelled X, Y, Z, without knowing who made which -> ({label: score 0..5}, why, order)"""
    import random
    order = list(range(len(pics_or_texts))); random.shuffle(order); L = "ABCDEFGH"[:len(order)]
    pics = [pics_or_texts[k] for k in order] if isinstance(pics_or_texts[0], bytes) else []
    texts = "" if pics else "\n\n".join(f"VERSION {L[i]}\n{pics_or_texts[k]}" for i, k in enumerate(order))
    head = "The pictures are, in this order, " + ", ".join(f"version {x}" for x in L) + ". " if pics else ""
    a, w = ask(what, model, "You judge short-video edits strictly and fairly. You do not know who or what made them.", f"{task}\n\n{head}{texts}\n\nScore EACH version 0 to 5 (one decimal): 5 = a professional editor's work, 2.5 = understandable but amateur, 0 = broken. Answer with JSON only: {{\"scores\": {{{', '.join(f'\"{x}\": s' for x in L)}}}, \"why\": \"two sentences\"}}", pics)
    try: d = json_in(a); s = {order[i]: float(d["scores"][x]) for i, x in enumerate(L)}; return s, d.get("why", ""), w
    except (ValueError, KeyError): return {k: None for k in order}, a[:200], w
