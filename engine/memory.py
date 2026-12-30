# Short notes of a long conversation. Claude keeps a conversation ready for one hour; after that (or with another model) the whole
# of it has to be taken in again, which for a long one costs more than the work itself. Then the app starts a new conversation
# with these notes instead: what the owner and Claude said, every step in one line, and the last steps in full.
# Made from the file Claude Code itself keeps. No model is asked for it.
import os, re, glob, json, shutil, datetime
MOVED = 60_000                                                              # a conversation that moves on to another video: notes are worth it from here
RESTS, LONG = 3480, 120_000                                                 # seconds a conversation stays ready (an hour, less a little), and from how many tokens on notes are worth it

def place(work, session):
    """the file in which Claude Code keeps this conversation, or None"""
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude"); f = os.path.join(home, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(work)), f"{session}.jsonl")
    return f if session and os.path.exists(f) else None
def bring(work, session):
    """the folder the talk belongs to lies elsewhere now: Claude Code keeps a talk by its folder, so the file is laid where it looks for it. False: this PC does not have the talk"""
    if place(work, session): return True
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude"); L = glob.glob(os.path.join(glob.escape(home), "projects", "*", f"{glob.escape(str(session))}.jsonl"))
    if not L: return False
    to = os.path.join(home, "projects", re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(work))); os.makedirs(to, exist_ok=True); shutil.copy2(max(L, key=os.path.getmtime), to); return True

def lines(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        for l in f:
            try: o = json.loads(l)
            except ValueError: continue
            if isinstance(o, dict) and not o.get("isSidechain") and o.get("type") in ("user", "assistant"): yield o

def state(path):
    """how long it is (tokens), when Claude last answered, and which model that was. From the end of the file, so it is quick"""
    with open(path, "rb") as f: f.seek(0, 2); n = f.tell(); f.seek(max(0, n - 3_000_000)); tail = f.read().decode("utf-8", "replace").splitlines()
    for l in reversed(tail):
        if '"usage"' not in l: continue
        try: o = json.loads(l)
        except ValueError: continue
        m = o.get("message") or {}; u = m.get("usage") if isinstance(m, dict) else None
        if o.get("type") == "assistant" and not o.get("isSidechain") and u and m.get("model") != "<synthetic>":
            return sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")), datetime.datetime.fromisoformat(o["timestamp"].replace("Z", "+00:00")).timestamp(), m.get("model") or ""
    return 0, 0.0, ""

CUT = lambda s, n: s if len(s) <= n else f"{s[:n * 2 // 3]} [...] {s[-n // 3:]}"
NOISE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
def words(c):
    """the texts of a message"""
    return [c] if isinstance(c, str) else [x.get("text", "") for x in c or [] if x.get("type") == "text"]

def read(path, in_words):
    """what was said and done, in order: (who, text) and for steps (call, result)"""
    said, steps, files = [], {}, {}
    for o in lines(path):
        c = (m_ if isinstance(m_ := o.get("message"), dict) else {}).get("content")
        if o["type"] == "user":
            if o.get("isCompactSummary"): said = [("summary", "\n".join(words(c)))]; continue
            for x in c if isinstance(c, list) else []:
                if x.get("type") == "tool_result" and x.get("tool_use_id") in steps: y = x.get("content"); steps[x["tool_use_id"]][1] = y if isinstance(y, str) else "\n".join(z.get("text", "") if z.get("type") == "text" else "<a picture>" for z in y or [])
            if o.get("isMeta"): continue
            where = ""
            for t in words(c):
                t = NOISE.sub("", t).strip()
                if t.startswith("[app: notes of the conversation"): said.append(("earlier", t)); continue
                if t.startswith("[app:"): where = t; continue
                if not t or t.startswith(("<", "[Image", "Another Claude session", "Base directory for this skill", "Your response above was cut off", "Caveat:")): continue
                said.append(("owner", (where + "\n" if where else "") + t)); where = ""
        else:
            for x in c if isinstance(c, list) else []:
                if x.get("type") == "text" and x["text"].strip(): said.append(("you", x["text"].strip()))
                elif x.get("type") == "tool_use":
                    a = x.get("input") or {}; steps[x["id"]] = [x, None]; said.append(("step", x["id"]))
                    f = a.get("file_path")
                    if f: files[f] = "written" if x["name"] in ("Write", "Edit") else files.get(f, "read")
    return said, steps, files

def notes(path, in_words, most=56000, full=26000):
    """the notes as one text. most: characters for what was said; full: for the last steps"""
    said, steps, files = read(path, in_words); out, left = [], most
    owner = sum(min(len(t), 3000) for w, t in said if w == "owner"); left -= min(owner, most // 2)      # the owner's own words come first: they hold the rules
    for n, (who, t) in enumerate(reversed(said)):
        if who == "owner": new = n < 60 or owner <= most // 2; out.append("OWNER: " + CUT(t if n < 40 else re.sub(r"^\[app:.*?\]\n", "", t, flags=re.S), 3000 if new else 600)); continue
        if who in ("summary", "earlier"): t = CUT(t, max(6000, min(left, 24000))); out.append(f"({'a summary of' if who == 'summary' else 'notes from'} before)\n{t}"); left -= len(t); continue
        if left <= 0: continue
        if who == "you": t = "YOU: " + CUT(t, 4500 if n < 90 else 900)
        else:
            t = "  - " + CUT(in_words(steps[t][0]["name"], steps[t][0].get("input") or {}) or steps[t][0]["name"], 170)
            if t.startswith("  - Reads ") and out and out[-1].startswith("  - Reads ") and len(out[-1]) < 220: out[-1] = t + "," + out[-1][9:]; continue      # many pictures in a row: one line
        out.append(t); left -= len(t)
    if left <= 0: out.append("(older steps left out)")
    last, room = [], full
    for x, r in reversed(list(steps.values())):
        s = f"> {x['name']} {CUT(json.dumps(x.get('input') or {}, ensure_ascii=False), 3000)}\n  answer: {CUT(str(r).strip(), 1600) if r is not None else '(none: it was stopped here)'}"
        if room - len(s) < 0 or len(last) >= 16: break
        last.append(s); room -= len(s)
    made = [f for f, w in files.items() if w == "written"][-30:]; seen = [f for f, w in files.items() if w == "read"][-20:]
    return "\n".join([
        "[app: notes of the conversation until now. The owner's chat panel still shows all of it, and for them it simply goes on; you start from these notes, which saves them a lot of usage. Do not mention it.",
        f"If a detail is missing here: the whole conversation is in {path} (one JSON line per message, very long: search it with Grep for the words you need, never read it whole). The video itself: edit with show.",
        "Skills you used before are not loaded now; load the one you need again, and only that one.", "",
        "## What was said and done, oldest first", *reversed(out), "",
        *(["## Files you wrote", *made, ""] if made else []), *(["## Files you read", *seen, ""] if seen else []),
        "## Your last steps in full", *reversed(last), "End of the notes.]"])
