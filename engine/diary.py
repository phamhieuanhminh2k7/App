# The diary: everything that happens in the app, one line of JSON each, in logs/<day>.jsonl. So it can be seen later what was
# said, what Claude did, what it cost and what went wrong. Stays on this PC (git leaves it out). To read it: tools/what_happened.py
import os, re, json, time, threading, places, credits as C
HERE = os.path.dirname(os.path.abspath(__file__)); LOGS = places.LOGS; guard = threading.Lock()

def tidy(x, most=20000):
    """whole texts, but no pictures: those would make the diary huge"""
    if isinstance(x, str): return x if len(x) <= most else f"{x[:most]}... ({len(x)} characters)"
    if isinstance(x, list): return [tidy(y, most) for y in x]
    if isinstance(x, dict): return f"<a picture, {len(x['data']) * 3 // 4000} KB>" if isinstance(x.get("data"), str) and len(x["data"]) > 500 else {k: tidy(v, most) for k, v in x.items()}
    return x

def note(kind, **more):
    """must never disturb the app: a diary that cannot be written is only said once in app.log"""
    try:
        s = json.dumps({"at": time.strftime("%Y-%m-%d %H:%M:%S"), "t": round(time.time(), 3), "what": kind, **tidy(more)}, ensure_ascii=False, default=str)
        with guard:
            os.makedirs(LOGS, exist_ok=True)
            with open(os.path.join(LOGS, time.strftime("%Y-%m-%d") + ".jsonl"), "a", encoding="utf-8") as f: f.write(s + "\n")
    except (OSError, ValueError) as e: print("diary:", e, flush=True)

# ---------- reading it ----------
def skill_words(o):
    """a skill event in plain words"""
    f, ev = str(o.get("skill") or "a skill").replace("_", " "), o.get("event")
    return {"created": f"A new skill: {f}", "opened": f"Opened the skill file of {f}" + (f" ({o.get('file')})" if o.get("file") else ""), "saved": f"The skill file of {f} was written: {o.get('file')}", "used": f"A video now uses the skill {f}", "left": "A video stopped using its skill",
            "learnt": f"The skill {f} learnt: {o.get('note')}", "answered": f"You answered a question of the skill {f}: {o.get('choice')}"}.get(ev, f"{f}: {ev}")
def format_words(o):
    """a format event in plain words"""
    f, ev = str(o.get("format") or "a skill").replace("_", " "), o.get("event")
    return {"created": f"A new skill: {f}", "learnt": f"Learnt the style of {f} from finished videos: {o.get('findings')} findings, {o.get('sure')} sure", "built": f"Built the workflow of {f}", "skill made": f"Created the skill {f}", "ran": f"Made a video with the workflow of {f}",
            "judged": f"Judged a video of {f}", "updated": f"Taught {f}" + (f" ({o.get('scope')}): {o.get('note')}" if o.get("note") else ""), "answered": f"You answered a question of {f}: {o.get('choice')}" + (f" - {o.get('note')}" if o.get("note") else ""),
            "went back": f"{f} went back to workflow version {o.get('to')}", "rule removed": f"A rule of the skill {f} was removed: {o.get('text')}", "example kept": f"A video became example {o.get('example')} of the skill {f}",
            "video joined": f"A video now uses the skill {f}", "video left": "A video stopped using its skill"}.get(ev, f"{f}: {ev}")
PRICE = {"fable": (8, 16, 0.2, 40), "opus": (4, 8, 0.2, 20), "sonnet": (2, 4, 0.1, 10), "haiku": (0.1, 0.2, 0.01, 0.5)}; LONG = {"haiku": (100000, 5)}      # LONG: one request that reads more tokens than that costs so many times as much. PRICE: dollars for a million tokens: new, kept for an hour, read again, written (December 2026). Only to compare answers; a plan is not billed by it
def worth(models, one=False):
    """what the tokens would cost without a plan: the fairest way to compare two answers. one: these are the tokens of ONE request (Haiku costs more for a very long one)"""
    more = lambda k, u: LONG[k][1] if one and k in LONG and sum(u.get(x, 0) for x in ("inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens")) > LONG[k][0] else 1
    return sum(more(k, u) * (p[0] * u.get("inputTokens", 0) + p[1] * u.get("cacheCreationInputTokens", 0) + p[2] * u.get("cacheReadInputTokens", 0) + p[3] * u.get("outputTokens", 0)) for m, u in (models or {}).items() for k, p in PRICE.items() if k in m) / 1e6
def days(): return sorted((f[:-6] for f in os.listdir(LOGS) if f.endswith(".jsonl")), reverse=True) if os.path.isdir(LOGS) else []
def told(day, in_words, titles=None):
    """one day, request by request: what was asked, what Claude did, what it took, what went wrong"""
    out, seen, now = [], {}, {}                                             # now: the request each video is at
    def entry(o, kind, text): e = {"at": o["at"][11:16], "kind": kind, "video": o.get("title") or (re.match(r'\[app: video "(.*?)" \(', str(o.get("context"))) or [0, ""])[1] or (titles or {}).get(os.path.basename(str(o.get("video") or "")), os.path.basename(str(o.get("video") or "")).replace("_", " ")), "text": text, "steps": [], "answer": "", "problems": [], "worth": 0.0, "seconds": 0, "subagents": 0}; out.append(e); return e
    with open(os.path.join(LOGS, day + ".jsonl"), encoding="utf-8") as f:
        for l in f:
            try: o = json.loads(l); w = o["what"]
            except (ValueError, KeyError): continue
            v = os.path.basename(str(o.get("video") or "")); e = now.get(v)
            if w == "owner": notes = [f"{m['note']}" for m in o.get("marks") or [] if isinstance(m, dict) and m.get("note")]; now[v] = entry(o, "ask", "\n".join([x for x in [o.get("text")] if x] + notes) or "(a file or a mark)"); continue
            if w == "crew": e = entry(o, "crew", "The crew: " + (str(o.get("task"))[:200] if o.get("task") else str(o.get("flow")).replace("_", " "))); now["crew " + str(o.get("run"))] = e; continue
            if w == "crew job" and now.get("crew " + str(o.get("run"))): now["crew " + str(o.get("run"))]["steps"].append(f"{o.get('job')} ({o.get('model')}): {C.show(C.credits(o.get('worth')))}"); continue
            if w == "crew done" and now.get("crew " + str(o.get("run"))): now["crew " + str(o.get("run"))].update(worth=o.get("worth") or 0, seconds=o.get("seconds") or 0, answer=str(o.get("report") or ""), problems=[] if o.get("state") == "done" else [f"It {'was stopped' if o.get('state') == 'stopped' else 'did not get through'}"]); continue
            if w == "skill": e = entry(o, "format", skill_words(o)); e.update(worth=o.get("worth") or 0, answer=str(o.get("did") or "")[:2000]); e["video"] = o.get("skill") or e["video"]; continue
            if w == "format": e = entry(o, "format", format_words(o)); e.update(worth=o.get("worth") or 0, seconds=o.get("seconds") or 0, answer=str(o.get("said") or o.get("did") or "")[:2000], problems=[] if o.get("state") in (None, "done") else [f"It {'was stopped' if o.get('state') == 'stopped' else 'did not get through'}"]); e["video"] = o.get("format") or e["video"]; continue
            if w == "export": e = entry(o, "file", f"Started to make a video file: {o.get('name')}.mp4"); now["file"] = e; continue
            if w == "export done" and now.get("file"): now["file"].update(text=f"{'Made' if o.get('ok') else 'Could not make'} a video file: {os.path.basename(o.get('file') or '') or now['file']['text'].split(': ')[-1]}", seconds=o.get("seconds") or 0, answer=o.get("file") or "", problems=[o["why"]] if o.get("why") else []); continue
            if w == "note" and str(o.get("text")).startswith("The limit has reset"): now[v] = entry(o, "auto", "Went on by itself after the limit had reset"); continue
            if not e: continue
            if w == "claude":
                for c in o.get("says") or []:
                    if c.get("type") == "tool_use":
                        s = in_words(c["name"], c.get("input") or {})
                        if c["name"] in ("Agent", "Task"): e["subagents"] += 1
                        if s and not o.get("subagent"): e["steps"].append(s[:200])
                    elif c.get("type") == "text" and not o.get("subagent") and o.get("model") != "<synthetic>": e["answer"] = c["text"][:3000]
            elif w == "done": total = worth(o.get("models")); k = o.get("session"); e["worth"] = round(e["worth"] + (total - seen.get(k, 0.0) if total >= seen.get(k, 0.0) else total), 2); seen[k] = total; e["seconds"] += o.get("seconds") or 0
            elif w == "claude starts": seen[o.get("session")] = 0.0; seen[None] = 0.0      # it counts from its own start
            elif w == "cost" and o["after"] >= o["before"]: e["percent"] = round(e.get("percent", 0) + o["after"] - o["before"])
            elif w == "light memory": e["light"] = [o.get("tokens"), o.get("notes")]
            elif w == "error": e["problems"].append(str(o.get("text"))[:300])
            elif w == "limit" and o.get("status") == "rejected" and "The limit was reached" not in e["problems"]: e["problems"].append("The limit was reached")
    return out[::-1]
