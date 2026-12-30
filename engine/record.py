# THE RECORD OF WHO TOLD WHOM WHAT (28 December 2026, research/inside the app/who tells whom): written by code, for every call of a model, at the one place all calls pass (crew.Worker).
#   <state>/record/<video>/record.jsonl   one line a call: who, model, effort, the whole text it got, which pictures, its whole answer, credits, seconds, tokens; one line for every tool an agent used; one for every check
#   <state>/record/<video>/told/          the system texts (one file each, named by their mark) and the pictures that were sent
# It never stops a call: what cannot be written is left out and said on the console.
import base64, hashlib, json, os, re, threading, time
import places
_guard = threading.Lock(); ON = os.environ.get("RECORD", "1") != "0"
def folder(video): d = os.path.join(places.STATE, "record", re.sub(r"[^\w \-().]", "_", os.path.basename(str(video or "other")))); os.makedirs(os.path.join(d, "told"), exist_ok=True); return d
def of(who):
    """'Flow ["projects/x", "agent"]' or 'Block ["projects/x", "agent", "worker", "why"]' -> (video, agent, worker, why)"""
    m = re.match(r"(Flow|Block) (\[.*\])$", str(who or ""), re.S)
    try: L = json.loads(m[2]) if m else []
    except ValueError: L = []
    L = [str(x) for x in L] + [""] * 4; return (L[0] or "other", L[1] or str(who or "")[:60], L[2], L[3])
def line(video, x):
    if not ON: return
    try:
        with _guard, open(os.path.join(folder(video), "record.jsonl"), "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps({"at": time.strftime("%H:%M:%S"), "t": round(time.time(), 1), **x}, ensure_ascii=False) + "\n")
    except (OSError, TypeError, ValueError) as e: print("record:", repr(e), flush=True)
def kept(video, data, ending):
    b = data if isinstance(data, bytes) else data.encode("utf-8"); n = hashlib.sha1(b).hexdigest()[:12] + ending
    try:
        f = os.path.join(folder(video), "told", n)
        if not os.path.isfile(f):
            with open(f, "wb") as h: h.write(b)
    except OSError as e: print("record:", repr(e), flush=True)
    return n
def call(w, text, pictures, answer, error, t0, before):
    """one question and its answer. before: (worth, use) when it was asked"""
    if not ON: return
    try:
        video, agent, worker, why = of(w.told_who); u = {k: w.use.get(k, 0) - before[1].get(k, 0) for k in ("new", "read", "out")}
        line(video, {"what": "call", "agent": agent, "worker": worker, "why": why, "model": w.told_model, "effort": w.told_effort, "system": kept(video, w.told_system, ".txt"), "got": text, "pictures": [kept(video, p, ".jpg") for p in pictures], "gave": answer, "error": error, "credits": round((w.worth - before[0]) * 1000, 2), "seconds": round(time.time() - t0, 1), "tokens": u})
    except Exception as e: print("record:", repr(e), flush=True)
def heard(w, o):
    """the tools an agent used, whole: what it asked and what it was told (pictures only counted)"""
    if not ON or o.get("type") not in ("assistant", "user"): return
    try:
        video, agent, worker, _ = of(w.told_who); C = (m_ if isinstance(m_ := o.get("message"), dict) else {}).get("content")
        for c in C if isinstance(C, list) else []:
            if c.get("type") == "tool_use": line(video, {"what": "tool", "agent": agent, "worker": worker, "tool": str(c.get("name")).split("__")[-1], "id": c.get("id"), "asked": c.get("input")})
            elif c.get("type") == "tool_result": r = c.get("content"); r = r if isinstance(r, list) else [{"type": "text", "text": str(r)}]; line(video, {"what": "told", "agent": agent, "worker": worker, "id": c.get("tool_use_id"), "text": "\n".join(x.get("text", "") for x in r if x.get("type") == "text"), "pictures": sum(x.get("type") == "image" for x in r), "refused": bool(c.get("is_error"))})
            elif c.get("type") == "text" and o["type"] == "assistant" and c.get("text", "").strip(): line(video, {"what": "says", "agent": agent, "worker": worker, "text": c["text"]})
    except Exception as e: print("record:", repr(e), flush=True)
def check(video, agent, worker, why, faults, by="code"): line(video, {"what": "check", "agent": agent, "worker": worker, "why": why, "by": by, "passed": not faults, "faults": [str(f) for f in faults][:40]})
def read(video):
    try:
        with open(os.path.join(folder(video), "record.jsonl"), encoding="utf-8") as h: return [json.loads(l) for l in h if l.strip()]
    except OSError: return []
