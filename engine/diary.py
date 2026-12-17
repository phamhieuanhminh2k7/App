# The diary: everything that happens in the app, one line of JSON each, in logs/<day>.jsonl. So it can be seen later what was
# said, what Claude did, what it cost and what went wrong. Stays on this PC (git leaves it out). To read it: tools/what_happened.py
import os, json, time, threading
HERE = os.path.dirname(os.path.abspath(__file__)); LOGS = os.path.join(os.path.dirname(HERE), "logs"); guard = threading.Lock()

def tidy(x, most=20000):
    """whole texts, but no pictures: those would make the diary huge"""
    if isinstance(x, str): return x if len(x) <= most else f"{x[:most]}... ({len(x)} characters)"
    if isinstance(x, list): return [tidy(y, most) for y in x]
    if isinstance(x, dict): return f"<a picture, {len(x['data']) * 3 // 4000} KB>" if isinstance(x.get("data"), str) and len(x["data"]) > 500 else {k: tidy(v, most) for k, v in x.items()}
    return x

def note(kind, **more):
    """must never disturb the app: a diary that cannot be written is only said once in app.log"""
    try:
        s = json.dumps({"at": time.strftime("%Y-%m-%d %H:%M:%S"), "what": kind, **tidy(more)}, ensure_ascii=False, default=str)
        with guard:
            os.makedirs(LOGS, exist_ok=True)
            with open(os.path.join(LOGS, time.strftime("%Y-%m-%d") + ".jsonl"), "a", encoding="utf-8") as f: f.write(s + "\n")
    except (OSError, ValueError) as e: print("diary:", e, flush=True)
