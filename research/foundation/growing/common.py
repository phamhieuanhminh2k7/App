"""Shared by the three blocks of the growing-up test. Everything here is the same for draw / place / cut, so their numbers can be laid side by side.
  import sys; sys.path.insert(0, "research/foundation/growing"); from common import *     (run every script from the app's folder)"""
import os, sys, json, re, time, base64, io, random, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path[:0] = [os.path.join(APP, "tools"), os.path.join(APP, "engine")]
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
import role_run
AT_ONCE = 8

def read(path): return open(path, encoding="utf-8-sig").read()
def load(path, default=None):
    try: return json.loads(read(path))
    except (OSError, ValueError): return default
def save(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as h: h.write(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False, indent=1))

def find_json(text):
    """the first whole JSON value in an answer (fences and talk around it are ignored); None if there is none"""
    dec = json.JSONDecoder(); t = text or ""
    best = None
    for m in re.finditer(r"[\[{]", t):
        try: v, end = dec.raw_decode(t[m.start():])
        except ValueError: continue
        return v
    return best

def ask(run, role, model, prompt, system=None, timeout=600, tries=2):
    """one text call -> {ok, text, dollars, seconds, error}"""
    out = os.path.join(run, "answers", re.sub(r"[^\w\- ]", "_", role) + f"_{time.time_ns()}.txt"); os.makedirs(os.path.dirname(out), exist_ok=True)
    return role_run.call(run, role, model, prompt, out, system=system, timeout=timeout, tries=tries)

def ask_json(run, role, model, prompt, check=None, system=None, timeout=600):
    """a call whose answer is JSON. check(value) -> list of faults ([] = fine). ONE repair with the faults named.
    -> {value, first (faults of the first answer), faults (left at the end), dollars, seconds, repaired}"""
    r = ask(run, role, model, prompt, system, timeout); d, s = r["dollars"], r["seconds"]
    v = find_json(r["text"]) if r["ok"] else None
    first = (["the answer is not JSON"] if v is None else list(check(v)) if check else [])
    left, fixed = first, False
    if first:
        r2 = ask(run, role + " repair", model, prompt + "\n\nYOUR EARLIER ANSWER:\n" + (r["text"] or "")[:20000] + "\n\nCODE FOUND THESE FAULTS:\n- " + "\n- ".join(map(str, first[:20])) + "\nAnswer again, whole, with only these faults repaired.", system, timeout)
        d += r2["dollars"]; s += r2["seconds"]; v2 = find_json(r2["text"]) if r2["ok"] else None
        f2 = ["the answer is not JSON"] if v2 is None else list(check(v2)) if check else []
        if v2 is not None and (v is None or len(f2) <= len(first)): v, left, fixed = v2, f2, True
    return {"value": v, "first": first, "faults": left, "dollars": d, "seconds": s, "repaired": fixed}

def many(jobs, at_once=AT_ONCE):
    """jobs = [function without arguments]; results in order; an exception becomes {'error': ...}"""
    def one(f):
        try: return f()
        except Exception as e:
            import traceback; traceback.print_exc(); return {"error": f"{type(e).__name__}: {e}"}
    with ThreadPoolExecutor(at_once) as pool: return list(pool.map(one, jobs))

def png64(image, width=None):
    """a PIL image or a file -> base64 PNG"""
    from PIL import Image
    im = Image.open(image) if isinstance(image, str) else image
    if width and im.width > width: im = im.resize((width, round(im.height * width / im.width)))
    b = io.BytesIO(); im.convert("RGB").save(b, "PNG"); return base64.b64encode(b.getvalue()).decode()

def look(run, role, model, images, text, timeout=300, tries=2):
    """a call with pictures (files or PIL images; keep each under about 1500 px wide) -> {ok, text, dollars, seconds, error}. Same ledger."""
    folder = os.path.join(run, "scratch"); os.makedirs(folder, exist_ok=True)
    cmd = [role_run.program(), "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--model", model, "--no-session-persistence",
           "--system-prompt", role_run.SYSTEM, "--tools", "", "--mcp-config", '{"mcpServers":{}}', "--strict-mcp-config", "--setting-sources", "", "--disable-slash-commands"]
    content = [{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": png64(i)}} for i in images] + [{"type": "text", "text": text}]
    msg = json.dumps({"type": "user", "message": {"role": "user", "content": content}}) + "\n"
    for n in range(1, tries + 1):
        start = time.time(); d = {}; p = None
        try:
            p = subprocess.run(cmd, input=msg, cwd=folder, env=role_run._environment(False, False), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            for line in p.stdout.splitlines():
                try: x = json.loads(line)
                except ValueError: continue
                if x.get("type") == "result": d = x
            error = "" if d.get("result") and not d.get("is_error") else str(d.get("result") or p.stderr or p.stdout)[-300:] or "empty"
        except subprocess.TimeoutExpired: error = "timeout"
        used = d.get("modelUsage") or {}; total = lambda k: sum(u.get(k, 0) for u in used.values()); sec = round(time.time() - start, 2)
        role_run._write(run, {"role": role, "model": model, "model_ids": sorted(used), "in": total("inputTokens"), "out": total("outputTokens"), "cache_written": total("cacheCreationInputTokens"), "cache_read": total("cacheReadInputTokens"),
                              "dollars": d.get("total_cost_usd", 0) or 0, "seconds": sec, "start": round(start, 2), "try": n, "ok": not error, "error": error, "think": False, "effort": None, "plain": False})
        if not error: break
    return {"ok": not error, "text": d.get("result") or "", "dollars": d.get("total_cost_usd", 0) or 0, "seconds": sec, "error": error}

def judge_pair(run, role, made, approved, brief, taste, model="opus", images=True, seed=None):
    """BLIND: is `made` as good as `approved`? The sides are thrown by a coin; the judge never learns which is which.
    made / approved: a picture sheet (file or PIL) if images, else a text. brief: what the video is and what the block's job was.
    taste: the client's hidden likes (the judge stands in for the client). -> {verdict: better|level|worse, broken: [taste lines the MADE one breaks], why, dollars}"""
    flip = random.Random(seed).random() < 0.5; one, two = (approved, made) if flip else (made, approved)
    q = (f"You stand in for a client who ordered a video. Two workers did the same job. Judge which result the client would rather approve.\n\nTHE JOB: {brief}\n\nWHAT THIS CLIENT LIKES:\n{taste}\n\n"
         + ("The first picture is result ONE, the second picture is result TWO.\n" if images else f"RESULT ONE:\n{one}\n\nRESULT TWO:\n{two}\n")
         + 'Say "level" when the client would take either one without a complaint; name a winner only for a difference he would really mind. '
         'Answer with only JSON: {"winner":"one"|"two"|"level","one_breaks":["the likes result one breaks, short"],"two_breaks":["..."],"one_approve":true,"two_approve":true,"why":"at most 25 words"}. *_approve = he would accept it without another round.')
    r = look(run, role, model, [one, two], q) if images else ask(run, role, model, q)
    a = find_json(r["text"]); me, other = ("two", "one") if flip else ("one", "two")
    if not isinstance(a, dict) or a.get("winner") not in ("one", "two", "level"): return {"verdict": None, "error": r.get("error") or r["text"][:200], "dollars": r["dollars"]}
    w = a["winner"]
    return {"verdict": "level" if w == "level" else "better" if w == me else "worse", "approve": bool(a.get(me + "_approve")), "other_approve": bool(a.get(other + "_approve")),
            "broken": a.get(me + "_breaks") or [], "other_broken": a.get(other + "_breaks") or [], "why": a.get("why", ""), "dollars": r["dollars"], "seconds": r["seconds"]}

def times(text, per_second=2.6):
    """estimated seconds of every word of a script (nothing is spoken) -> [{i, w, from, to}]; a sentence end takes 0.35 s more"""
    out, t = [], 0.0
    for i, w in enumerate(text.split()):
        d = max(0.18, 0.07 * len(w.strip(".,!?")) * 2.6 / per_second); out.append({"i": i, "w": w, "from": round(t, 2), "to": round(t + d, 2)}); t += d + (0.35 if w[-1] in ".!?" else 0.12 if w[-1] in ",;:" else 0.03)
    return out

def sheet(pictures, captions=None, columns=5, width=216, out=None):
    """stills side by side on grey"""
    from PIL import Image, ImageDraw, ImageFont
    ims = [Image.open(p) if isinstance(p, str) else p for p in pictures]; h = max(round(i.height * width / i.width) for i in ims); cap = 22 if captions else 0
    rows = -(-len(ims) // columns); W = Image.new("RGB", (columns * (width + 6), rows * (h + cap + 6)), (128, 128, 128)); g = ImageDraw.Draw(W); f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15)
    for n, im in enumerate(ims):
        x, y = n % columns * (width + 6), n // columns * (h + cap + 6); W.paste(im.convert("RGB").resize((width, round(im.height * width / im.width))), (x, y + cap))
        if captions: g.text((x + 3, y + 2), str(captions[n])[:width // 8], font=f, fill=(0, 0, 0))
    if out: os.makedirs(os.path.dirname(out) or ".", exist_ok=True); W.save(out)
    return W
def spent(run): 
    rows = [json.loads(l) for l in open(os.path.join(run, "ledger.jsonl"), encoding="utf-8")] if os.path.exists(os.path.join(run, "ledger.jsonl")) else []
    return {"calls": len(rows), "dollars": round(sum(r["dollars"] for r in rows), 4), "failed": sum(not r["ok"] for r in rows)}
