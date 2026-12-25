# HOW A PROJECT GETS CHEAPER FROM VIDEO TO VIDEO (25 December 2026). Off until the project says so (route flow/grow {do: "on"}, or "grow": {"on": true} in the skill).
# One road, all of it after a video is finished, on a thread of its own (Grower); the next video is never kept waiting:
#   THE SHADOW   from the second video on: each agent that is one Sonnet and writes texts has its job done once more the CHEAP WAY, from the same things it read, knowing
#                only what the videos before taught. Haiku in roles: a MAKER, code that counts and holds the rules and habits against the work, a FIXER for what code found; above them
#                Sonnet as MANAGER: it reads a table (rules, numbers, faults), not the work, and may name three faults. More workers, or a Sonnet that reads the work, were measured
#                (research/inside the app/cheaper): dearer and not better; the settings below still have them. Nothing of a shadow is used.
#   COMPARED     by code, field by field (compare), with what was approved. Two good workers never choose alike, so the first times a second Sonnet does the job too
#                (the yardstick). Then one who knows only the store reads each of the two alone and writes the notes the owner would write (the cheap one, and Sonnet's own
#                first version of this video): the shadow held when it gets no more notes than Sonnet's. Pictures: EYES, code that makes stills of a work; then the look is a Haiku watcher's.
#   THE STORE    then the video's own work is kept: the last 3 approved works, what the notes changed in it (its change log), the notes as short rules, what comes back word for
#                word. A rule may carry a check in a closed form (run_check). The store also lets go: same rules are one, at most 10 stay, a check that approved work
#                breaks is dropped, a rule approved work breaks twice goes.
#   THE SWITCH   NEED videos in a row in which the shadow held, it was not much further from the approved work than a second Sonnet, and the approved works were CONSISTENT (feel, alike: same pace, length, spread; that is not "approved"):
#                the agent's work is done the cheap way from the next video on. Or only some columns of its table (parts): Sonnet leaves them open, Haiku fills them.
#   THE WAY BACK the owner's note on work the cheap way made: at once, and Sonnet does the note. Or the cheap work leaves the usual feel, or cannot get through twice in a
#                row. It says why, and the next switch needs one video more.
# Everything lies in the skill's own signed file under "grow", so it goes with the project; readable(name) gives it as text. What learning cost is counted apart
# (never in the video's credits). Every call is a line of the video's flow/ledger.jsonl ("for": video | learning); the works of a shadow lie in flow/grow/.
import os, re, sys, copy, json, time, difflib, statistics, threading
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import safe, credits as C, flow, flow_skill as FS, flow_work as FW
from flow import Broke, Stopped, Paused, content
#   need: videos in a row before a switch (2: see far). far: how many times as far from the approved work as a second Sonnet the cheap way may be: a judge who knows
#   only the store found nothing in 9 of 10 cheap subtitles of which the user refused 9; this number sees it (3.4 times as far; the shot plan he accepted: 1.6). Measured with need: research/inside the app/cheaper/switch rule.py. near: for one column of a table, how far below the yardstick is still as near. feel: how alike videos must be
#   (0.85 keeps 30 of 30 works of a series and lets in 2 of 21 of a stranger; 0.75 let in all: feel cut.py)
SET = {"on": False, "need": 2, "far": 1.75, "near": 0.05, "feel": 0.85, "works": 3, "rules": 10, "maker": "haiku", "split": "one", "checker": False, "above": "table", "shown": 3, "shows": "both", "keeper": "haiku", "numbers": True, "habits": True, "thinks": False, "parts": False, "yards": 3, "tries": 6, "rest": 3, "models": ["sonnet"], "manager": "needed", "agents": None, "shadows": None, "eyes": False}
MOST, KEEP, SHORT = 30_000, 40, 1_500                                         # letters kept of one work; videos kept in the book; letters of what was read that are kept beside a work
#   maker: who writes the first version: haiku | sonnet (the stripped Sonnet: one call without tools and without thinking; the checking and mending is Haiku's in both)
#   split: how the makers are divided: one | two (code picks) | four (a Haiku chooser picks) | outline (a thinker first, then two). above: what the Sonnet above does:
#   look (reads the work, names faults) | table (reads only rules, numbers and faults, not the work) | hand (writes the changes itself) | brief (says it before, not after) | never.
#   thinks: does the Sonnet above think before it answers. yards: so many shadows get a second Sonnet beside them. tries: as many shadows without a switch, and only every rest-th video has one: learning must not cost for ever
#   agents: whose work is kept and who learns from it (None: everybody it can). shadows: which of them also get a shadow and may go over (None: all of them)
#   parts: may single columns of a table go over alone? Off: with two of four columns filled by Haiku the subtitles cost as much as before (32 credits, then 38 to 45: runs/real.json)
#   works: approved works kept; shown: how many of them a worker reads; shows: both | rules | works; keeper: who turns notes into rules; numbers: code counts the work before and after the notes for him;
#   habits: numbers in which his approved videos are alike (how many words, rows, how fast) are told to the workers and held by code, without any note
EYES, FEELS = {}, {}                                                          # {"agent.n": fn(run, "agent.n", {resource: text}) -> [JPEG]; also by the name of the step's check. Only used when the project says "eyes": true, because a game has to film}   {"agent.n", or the name of the step's check: fn(run, "agent.n", {resource: text}) -> {name: number}, e.g. camera speed}
def eyes(key): return lambda fn: EYES.setdefault(key, fn)
def feels(key): return lambda fn: FEELS.setdefault(key, fn)

# ---------- reading a work: its rows and fields ----------
def num(x):
    try: return None if isinstance(x, bool) else float(str(x).strip().rstrip("s%").strip())
    except (TypeError, ValueError): return None
def parsed(t):
    """a text that holds JSON -> (object, where it begins, where it ends) or None"""
    for a, z in (("{", "}"), ("[", "]")):
        i, k = t.find(a), t.rfind(z)
        if 0 <= i < k:
            try: return json.loads(t[i:k + 1]), i, k + 1
            except ValueError: pass
    return None
def tables(o, name="", out=None):
    """every list of objects inside -> {its name: rows}"""
    out = {} if out is None else out
    if isinstance(o, list) and o and all(isinstance(x, dict) for x in o): out.setdefault(name or "rows", []).extend(o)
    for k, v in (o.items() if isinstance(o, dict) else ((name, x) for x in o) if isinstance(o, list) else ()):
        if isinstance(v, (dict, list)): tables(v, k, out)
    return out
CELL = lambda l: [c.strip() for c in l.strip().strip("|").split("|")]
def pipes(t):
    """the tables drawn with | -> [(columns, [(number of the line, cells)])]"""
    out, L, k = [], t.splitlines(), 0
    while k < len(L):
        if L[k].count("|") >= 2 and k + 1 < len(L) and re.fullmatch(r"[\s|:\-]+", L[k + 1]) and "-" in L[k + 1]:
            H, R, k = CELL(L[k]), [], k + 2
            while k < len(L) and L[k].count("|") >= 2: R.append((k, CELL(L[k]))); k += 1
            out.append((H, R))
        else: k += 1
    return out
def rows_of(t):
    """-> [{column: value}]; [] when the work is plain words"""
    p = parsed(t)
    if p:
        T = tables(p[0]); many = len(T) > 1; R = [{(f"{n}.{k}" if many else k): v for k, v in r.items()} for n, L in T.items() for r in L]
        if R: return R
    P = pipes(t); return [{h: c for h, c in zip(H, r)} for H, R in P for _, r in R]
NAMES = lambda c: c.rsplit(".", 1)[-1].lower() in ("id", "n", "nr", "no", "#", "number", "line")
words_in = lambda t: re.findall(r"[^\W_]+(?:'[^\W_]+)?", str(t).lower())
def sentences(t): return [s for s in re.split(r"(?<=[.!?])\s+|\n+", re.sub(r"^[#>*|\-\s]+", "", t, flags=re.M)) if words_in(s)]
def show(v): return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)

# ---------- how near one work is to another ----------
def field(a, b):
    """0..1: numbers by how far apart, short words the same or not, longer ones by the words they share"""
    x, y = num(a), num(b)
    if x is not None and y is not None: return 1.0 if x == y else max(0.0, 1 - abs(x - y) / max(abs(x), abs(y)))
    A, B = words_in(show(a)), words_in(show(b))
    if not A and not B: return 1.0
    if max(len(A), len(B)) <= 2: return float(A == B)
    left = list(B); hit = sum(1 for w in A if w in left and not left.remove(w)); return 2 * hit / (len(A) + len(B))
def compare(a, b):
    """the approved work, another one -> {part: 0..1}: one part a column of a table, or "text" """
    A, B = rows_of(a), rows_of(b)
    if not A: return {"text": round((field(a, b) + alike(feel(a), feel(b))) / 2, 3)}
    if not B: return {"rows": 0.0}
    ida = next((c for c in A[0] if NAMES(c)), None); known = {show(r.get(ida)): r for r in B} if ida else {}
    wordy = [c for c in A[0] if not NAMES(c) and (mean([len(words_in(show(r.get(c, "")))) for r in A]) or 0) >= 1.8 and any(r.get(c) for r in B)]
    if wordy:                                                                  # rows cut at other places: each beside the one near it that says the same
        at = lambda k: round(k * (len(B) - 1) / max(1, len(A) - 1)); best = lambda k, r: max(range(max(0, at(k) - 5), min(len(B), at(k) + 6)), key=lambda i: (max(field(r.get(c, ""), B[i].get(c, "")) for c in wordy), -abs(i - at(k)))); pair = [(r, B[best(k, r)]) for k, r in enumerate(A)]
    elif ida and sum(show(r.get(ida)) in known for r in A) * 2 >= len(A): pair = [(r, known.get(show(r.get(ida)))) for r in A]
    else: pair = [(r, B[round(k * (len(B) - 1) / max(1, len(A) - 1))]) for k, r in enumerate(A)]
    out = {"rows": round(min(len(A), len(B)) / max(len(A), len(B)), 3)}
    for c in dict.fromkeys(k for r in A for k in r):
        if not NAMES(c): L = [field(r[c], q.get(c, "")) if q else 0.0 for r, q in pair if c in r]; out[c] = round(sum(L) / len(L), 3)
    return out
def mean(L): L = [x for x in L if x is not None]; return round(sum(L) / len(L), 3) if L else None

# ---------- the feel of a work: its pace and its proportions, as numbers. The same feel from video to video is CONSISTENCY ----------
CODE = re.compile(r"^\s*(def \w+\(|function \w+\()", re.M)
def feel(t):
    if CODE.search(t): return {}                                               # the words of a program say nothing about the film: FEELS measures what it does
    R = rows_of(t)
    if not R:
        S = sentences(t); n = [len(words_in(s)) for s in S]
        return {"words": sum(n), "sentences": len(S), "words a sentence": round(mean(n) or 0, 2), "longest sentence": max(n, default=0), "share of short sentences": round(sum(x <= 6 for x in n) / max(1, len(n)), 3)}
    out = {"rows": len(R)}; at = lambda r, w: next((num(v) for k, v in r.items() if k.rsplit(".", 1)[-1].lower() in w), None)
    T = [(a, b) for r in R if (a := at(r, ("from", "start", "begin", "in"))) is not None and (b := at(r, ("to", "end", "out"))) is not None and b > a]
    if T: D = [b - a for a, b in T]; out.update({"seconds a row": round(mean(D), 2), "spread of seconds": round(statistics.pstdev(D), 2)})
    for c in dict.fromkeys(k for r in R for k in r):
        if NAMES(c) or c.rsplit(".", 1)[-1].lower() in ("from", "to", "start", "end", "begin", "in", "out"): continue
        V = [r[c] for r in R if r.get(c) not in (None, "")]; N = [num(v) for v in V]
        if N and all(x is not None for x in N): out[f"{c}, middle"] = round(mean(N), 2)
        elif V:
            W = [" ".join(words_in(show(v))) for v in V]; few = set(W)
            if len(few) <= max(3, len(W) // 2) and max(map(len, few)) <= 30: out.update({f"share of {c} {w}": round(W.count(w) / len(W), 3) for w in few})
            else: out[f"{c}, words"] = round(mean([len(w.split()) for w in W]), 2)
    return out
def alike(a, b):
    """0..1: how much two works feel the same"""
    L = []
    for k in {**a, **b}:
        x, y = a.get(k, 0), b.get(k, 0); L.append(1 - abs(x - y) if k.startswith("share of") else 1.0 if x == y else max(0.0, 1 - abs(x - y) / max(abs(x), abs(y))))
    return round(sum(L) / len(L), 3) if L else 1.0
def feel_of(run, k, out):
    f = {}
    for g, t in out.items(): f.update({(f"{g}: {n}" if len(out) > 1 else n): v for n, v in feel(t).items()})
    a, n = run.split(k) if FEELS and hasattr(run, "A") else ({}, 0); own = FEELS.get(k) or of_check(FEELS, a["steps"][n] if a else None)
    if own:
        try: f = own(run, k, out)
        except Exception as e: print("grow: feel", k, repr(e), flush=True)
    return f
def steady(f, before):
    """this work beside the last three before it -> 0..1, or None when it is the first"""
    return mean([alike(f, x) for x in before[-3:]]) if before else None

@feels("ms_anim")
def filmed(run, k, out):
    """the Animator of a Minecraft short: how fast its camera moves, shot by shot, and how long a shot stands. Worked out from its code (engine/flow_tools_short.py), no game needed"""
    import flow_tools_short as S
    R = S.shots_run(base(run, k, threading.Event()), out["shots"]); p = [statistics.median(r["pace"]) for _, r in R if r.get("pace")]; d = [(s["last"] - s["first"] + 1) / S.FPS for s, _ in R]
    return {"camera speed": round(mean(p) or 0, 3), "spread of the camera speed": round(statistics.pstdev(p), 3) if p else 0, "shots": len(R), "seconds a shot": round(mean(d) or 0, 2), "spread of the seconds": round(statistics.pstdev(d), 2) if d else 0}

class Beside:
    """the video as the film tools see it when they film somebody's OTHER work: a folder and a plot of land of its own, nothing of the video itself is read as the newest or written"""
    def __init__(self, run, folder): self.real, self.folder, self.name, self.R = run, folder, run.name, {}; self.Q = {**run.Q, "pics": {"kind": "list", "name": "Pictures"}, "stills": {"kind": "list", "name": "Stills"}}
    def __getattr__(self, x): return getattr(self.real, x)
class FilmJob:
    """a film tool's job on given texts: reads {resource: content}; what it gives is only handed back"""
    def __init__(self, run, a, reads, gives, tell=None, halt=None): self.run, self.agent, self.reads, self.used, self.gives, self.told, self.halt = run, a, list(reads), dict.fromkeys(reads, 1), gives, tell, halt; self.given, self.mode, self.step, self.key, self.notes, self.problems = reads, "", {"works": [], "gives": gives}, "beside", [], []; self.id, self.procs = "beside", []
    def read(self, x): return self.given.get(x) or content(none=True)
    def tell(self, now=None, progress=None): self.check(); self.told and self.told(now)
    def check(self):
        if self.halt and self.halt.is_set(): raise Stopped("stopped")
    def waits(self, line): self.check()
def stills_of(run, k, out, name="shadow", places=None, only=None, tell=None, halt=None):
    """THE EYES OF A SHADOW: a work that is not the video's own is filmed in the game as stills, in flow/grow/<name>/, on ground of its own, so the places and stills of the video stay as they are.
    out: code of places ("def place_"), or of shots ("def shot_"; then it stands in `places`, else in the video's own places, built once more on that ground). only: the numbers of the shots.
    -> {"places": [PNG a place: far, near, from above], "shots": [PNG a shot: four stills]}. The tools are the film's own (mc_places, ms_stills); the game has to run"""
    import flow_tools_mc as M, flow_tools_short as S
    a, n = run.split(k); used = run.S[k].get("used") or {x: run.R[x]["v"] for x in run.needs(k)}; own = {x: run.load_content(x, v) for x, v in used.items() if v}; text = "\n\n".join(out.values()); has = lambda t, w: re.search(rf"^def {w}_", t or "", re.M)
    plan = next((c for c in own.values() if c and re.search(r"^## Shot \d+", c["text"], re.M)), None) or Broke_("there is no shot plan to film by"); secs = next((c for c in own.values() if c and M.WORD.search(c["text"])), None) or next((c for x in run.R if (c := run.load_content(x, run.R[x]["v"])) and run.Q[x]["kind"] == "text" and M.WORD.search(c["text"])), content(none=True))
    P = text if has(text, "place") else places or next((c["text"] for x in run.R if (c := run.load_content(x, run.R[x]["v"])) and has(c["text"], "place")), ""); b = Beside(run, os.path.join(run.folder, "flow", "grow", name)); os.makedirs(b.folder, exist_ok=True); got = {}
    j = FilmJob(b, a, {"plan": plan, "places": content(P)}, ["pics"], tell, halt); built = twice(lambda: M.mc_places(j, None))["pics"]; got["places"] = built["files"]
    if not has(text, "shot"): return got
    if only: H = {q["n"]: q for q in M.shots_of(plan["text"])}; plan = content("\n\n".join([plan["text"][:plan["text"].index(H[min(H)]["text"][:20])], *(H[q]["text"] for q in only if q in H)]))
    j = FilmJob(b, a, {"plan": plan, "seconds": secs, "pics": built, "shots": content(text)}, ["stills"], tell, halt); got["shots"] = twice(lambda: S.ms_stills(j, None))["stills"]["files"]; return got
def twice(fn):
    """new ground takes the game long now and then, and it gives up; what it has built is kept, so the second time it goes on from there"""
    try: return fn()
    except Broke as e: print("grow: film, once more:", str(e)[:160], flush=True); return fn()
def Broke_(why): raise Broke(why)
def jpeg(f, wide=1200):
    import io
    from PIL import Image
    im = Image.open(f).convert("RGB"); im.thumbnail((wide, wide * 2)); b = io.BytesIO(); im.save(b, "JPEG", quality=85); return b.getvalue()
def filmable():
    """is there a game to film with? Its status file stays behind when it is closed, but its log is held open only while it runs"""
    import flow_tools_mc as M
    try: M.awake()
    except Broke: return False
    if os.name != "nt": return True
    try: os.rename(M.LOG, M.LOG); return False                                 # nobody holds it
    except PermissionError: return True
    except OSError: return False
@eyes("mc_sets")
def see_places(run, k, out): return [jpeg(f) for f in stills_of(run, k, out, FW.safe_hash("".join(out.values())))["places"]] if filmable() else []
@eyes("ms_anim")
def see_shots(run, k, out): return [jpeg(f) for f in stills_of(run, k, {x: t for x, t in out.items() if "def shot_" in t}, FW.safe_hash("".join(out.values())))["shots"]][:20] if filmable() else []

# ---------- a rule's check, in a closed form, so one program runs all of them ----------
WORDS = {"most_words": lambda x, v: len(words_in(x)) <= v, "least_words": lambda x, v: len(words_in(x)) >= v}
OPS = {**WORDS, "min": lambda x, v: x >= v, "max": lambda x, v: x <= v, "equals": lambda x, v: str(x).lower() == str(v).lower(), "in": lambda x, v: str(x).lower() in [str(y).lower() for y in v], "not_in": lambda x, v: str(x).lower() not in [str(y).lower() for y in v]}
CHECK = """{"count": "words" | "sentences" | "rows" | "words a sentence" | "longest sentence", "op": "min" | "max", "value": number}   on the whole work
{"says": "exact words", "op": "never" | "always"}   somewhere in the work
{"first" | "last": "sentence", "op": "max", "value": number of words}
{"field": "<column>", "where": {"field": "<column>", "has": "number"} or left out, "op": "min" | "max" | "in" | "not_in" | "equals" | "most_words" | "least_words", "value": ...}   on every row of a table (with where: only on the rows whose other column holds a number, in figures or in words; or "has": "no number", or "has": "<a word>")"""
COUNTING = re.compile(r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|(?:thir|four|fif|six|seven|eigh|nine)teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|half)\b", re.I)
def where(c, r):
    w = c.get("where")
    if not isinstance(w, dict) or w.get("field") not in r: return not w
    v, h = show(r[w["field"]]), str(w.get("has") or "").lower(); return bool(COUNTING.search(v)) == (h == "number") if h in ("number", "no number") else h in v.lower()
def good_check(c):
    if not isinstance(c, dict) or "op" not in c: return False
    if "says" in c: return c["op"] in ("never", "always") and bool(str(c["says"]).strip())
    if "count" in c or "first" in c or "last" in c: return c["op"] in ("min", "max") and num(c.get("value")) is not None and c.get("count", "words") in ("words", "sentences", "rows", "words a sentence", "longest sentence")
    return "field" in c and c["op"] in OPS and "value" in c and (num(c["value"]) is not None if c["op"] in ("min", "max", *WORDS) else isinstance(c["value"], list) if c["op"] in ("in", "not_in") else True)
def run_check(c, t):
    """-> the faults, in plain sentences"""
    v = c.get("value")
    if "says" in c: has = str(c["says"]).lower() in t.lower(); return [f"it says \"{c['says']}\""] if has and c["op"] == "never" else [f"it does not say \"{c['says']}\""] if not has and c["op"] == "always" else []
    if "count" in c:
        x = len(rows_of(t)) if c["count"] == "rows" else feel(t).get(c["count"])
        return [f"{c['count']}: {x:g}; {c['op']} {v}"] if x is not None and not OPS[c["op"]](x, num(v)) else []
    if "first" in c or "last" in c:
        S = sentences(t); s = (S[0] if "first" in c else S[-1]) if S and not rows_of(t) else None; n = len(words_in(s or "")); return [f"the {'first' if 'first' in c else 'last'} sentence has {n} words; {c['op']} {v}: \"{s[:80]}\""] if s and not OPS[c["op"]](n, num(v)) else []
    out = []
    for k, r in enumerate(rows_of(t), 1):
        if c["field"] not in r or not where(c, r): continue
        x = num(r[c["field"]]) if c["op"] in ("min", "max") else show(r[c["field"]])
        if x is None or not OPS[c["op"]](x, num(v) if c["op"] in ("min", "max", *WORDS) else v): out.append(f"row {show(next((r[i] for i in r if NAMES(i)), k))}: {c['field']} is {show(r[c['field']])[:60]}; {c['op']} {show(v)[:80]}")
    return out
def broken(c, t):
    """is this work against the rule? One slip in a table is a slip; more than a quarter of the rows is another wish"""
    F = run_check(c, t); return len(F) > 0.25 * len([r for r in rows_of(t) if c["field"] in r and where(c, r)]) if "field" in c else bool(F)
def by_rules(R, out):
    F = []
    for r in R:
        if r.get("check"):
            for t in out.values(): F += [f"{x} (the rule: {r['text']})" for x in run_check(r["check"], t)]
    return F

# ---------- habits: the numbers in which his approved videos are alike. Nobody has to write a note for them ----------
def habits(works):
    """-> {resource: {what: (least, most)}}, from three approved works on"""
    out = {}
    for g in (works[-1]["out"] if len(works) >= 3 else {}):
        F = [feel(w["out"][g]) for w in works if g in w["out"]]
        for k in F[-1] if len(F) >= 3 else ():
            V = [f.get(k) for f in F]
            if k.startswith("share of") or any(v is None for v in V) or max(V) <= 0 or min(V) < 0.7 * max(V): continue
            a, b = min(V) * 0.95, max(V) * 1.05; whole = all(float(v).is_integer() for v in V); out.setdefault(g, {})[k] = (int(-(-a // 1)), int(b)) if whole else (round(a, 2), round(b, 2))
    return out
def out_of_habit(H, out):
    F = []
    for g, L in H.items():
        f = feel(out[g]) if g in out else {}
        F += [f"{k}: {f.get(k, 0):g}; in his approved videos it is {a:g} to {b:g}: " + ("add what is worth saying, in the same way" if f.get(k, 0) < a else "take out the weakest") for k, (a, b) in L.items() if not a <= f.get(k, 0) <= b]
    return F
# ---------- the store ----------
def of(d): return d.setdefault("grow", {})
def settings(d): return {**SET, **{k: v for k, v in (d.get("grow") or {}).items() if k in SET}}
def mine(d, k): return ((d.get("grow") or {}).get("steps") or {}).get(k) or {}
def book(d, k): return of(d).setdefault("steps", {}).setdefault(k, {"who": "sonnet", "why": "new", "since": 0, "need": settings(d)["need"], "parts": [], "rules": [], "works": [], "again": [], "runs": [], "seen": []})
def skill(run):
    try: return FS.read(run.d["skill"])
    except (FS.SkillError, OSError, KeyError): return {}
def may(run, k, d, over=True):
    """can this step be done the cheap way at all? One model that writes texts, no reviewer, no code, nothing changed in the video by hand. over False: is its work only kept, and does it learn from it (an Opus agent too)"""
    a, n = run.split(k); s = a["steps"][n]; S = settings(d); G = s["gives"]
    return bool(S["on"] and a["kind"] == "one" and not a["tool"] and (not over or a["model"] in S["models"] and (not S["shadows"] or a["id"] in S["shadows"])) and not a["finds"] and not s.get("tool") and not s.get("block") and G and all(g in run.Q and run.Q[g]["kind"] in ("text", "list") for g in G) and (not S["agents"] or a["id"] in S["agents"]))
def told(job):
    """what the videos before taught for this very job -> [text] (engine/flow_work.py puts it before what the agent reads)"""
    d = skill(job.run)
    if not (d.get("grow") or {}).get("on") or job.agent["finds"]: return []
    k = f"{job.agent['id']}.{job.n}"; b = getattr(job, "book", None) or mine(d, k); S = {**settings(d), **getattr(job, "set", {})}; W = [w for w in b.get("works") or [] if w["video"] != job.run.name][-S["shown"]:] if S["shown"] and S["shows"] != "rules" else []; R = [r for r in b.get("rules") or [] if r["from"] != [job.run.name]] if S["shows"] != "works" else []; out = []
    if not W and not R: return []
    held, once = [r for r in R if len(r["from"]) > 1], [r for r in R if len(r["from"]) == 1]
    if held: out.append("Rules from the owner's notes that came back in several videos. Keep them:\n" + "\n".join(f"- {r['text']}" for r in held))
    if once: out.append("From one video only. Keep each where the same case comes up; never force it:\n" + "\n".join(f"- {r['text']}" for r in once))
    if b.get("again") and W: out.append("Comes back in his videos word for word:\n" + "\n".join(f"- {x}" for x in b["again"]))
    H = habits(b.get("works") or []) if S["habits"] and S["shows"] != "works" else {}
    if H: out.append("His approved videos are alike in these numbers, counted by code. Stay inside them:\n" + "\n".join(f"- {g + ', ' if len(H) > 1 else ''}{k}: {a:g} to {z:g}" for g, L in H.items() for k, (a, z) in L.items()))
    room = 14_000; T = []
    for w in reversed(W):
        t = (f"It was made from:\n{w['read']}\n\n" if w.get("read") else "") + "\n\n".join(w["out"].values())
        if T and len(t) > room: break
        T.append(f"--- {w['title']} ---\n{t[:MOST]}"); room -= len(t)
    if T: out.append("YOUR LAST APPROVED WORKS. Take form, pace, length and feel from them, so this video feels like the same series; never their content:\n" + "\n\n".join(T))
    text = "WHAT THE FINISHED VIDEOS OF THIS PROJECT TAUGHT FOR YOUR JOB\n" + "\n\n".join(out)
    P = b.get("parts") or []
    if P and b.get("who") == "sonnet" and job.mode == "" and not isinstance(job, Quiet) and not job.step.get("check"): text += f"\n\nANOTHER WORKER FILLS SOME COLUMNS AFTER YOU: {', '.join(P)}. Write only ? there, in every row; everything else is yours."
    return [text]

# ---------- the cheap way ----------
class Quiet(flow.Job):
    """the step as the cheap workers do it: they ask nobody. apart: a shadow; its price goes beside the video, never into it"""
    def spend(self, dollars, by=None):
        with self.sums: self.paid_by[by or "sonnet"] = self.paid_by.get(by or "sonnet", 0) + dollars
        if not self.apart: super().spend(dollars, by)
    def tell(self, now=None, progress=None): self.check() if self.apart else super().tell(now, progress)
    def room(self, dollars=0, by=None, piece=None): self.check() if self.apart else super().room(dollars, by, piece)
    def landed(self, piece): None if self.apart else super().landed(piece)
    def waits(self, line): self.check() if self.apart else super().waits(line)
def quiet(job, apart):
    j = copy.copy(job); j.__class__ = Quiet; j.apart, j.paid_by, j.sums = apart, {}, threading.Lock(); j.asks_left = j.questions_left = 0
    if apart: j.agent = {**job.agent, "fresh": True}; j.earlier = lambda g: None      # fresh: it is not told the owner's notes of this very video
    return j
def line(j, who, model, why, w, seconds, ok):
    u = w.use or {}; f = os.path.join(j.run.folder, "flow", "ledger.jsonl"); x = {"at": round(time.time(), 2), "agent": j.agent["id"], "step": j.key.split("~")[0], "worker": who, "model": model, "why": why, "for": "learning" if j.apart else "video", "credits": C.credits(w.worth, model), "seconds": round(seconds, 1), "in": u.get("new", 0) + u.get("read", 0), "out": u.get("out", 0), "ok": ok}
    with LEDGER:
        try:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            with open(f, "a", encoding="utf-8", newline="\n") as h: h.write(json.dumps(x, ensure_ascii=False) + "\n")
        except OSError as e: print("grow: ledger", repr(e), flush=True)
LEDGER = threading.Lock()
def ask(j, m, model, system, text, who, why, pics=(), effort=None):
    """one stripped call -> its answer, paid at once, one line in the ledger"""
    me = (who, why, threading.get_ident()); j.room(piece=me); t0 = time.time(); w = None; ok = False
    try:
        w = m.plain(j, model, system, who, why, effort or ("low" if model != "opus" else None)); a = m.talk(j, w, text, pics); ok = True; return a
    finally:
        j.landed(me)
        if w: w.close(); line(j, who, model, why, w, time.time() - t0, ok)
def side(F):
    out, bad = [None] * len(F), []
    def one(i):
        try: out[i] = F[i]()
        except BaseException as e: bad.append(e)
    T = [threading.Thread(target=one, args=(i,), daemon=True) for i in range(len(F))]; [t.start() for t in T]; [t.join() for t in T]
    if bad and (all(x is None for x in out) or any(isinstance(e, (Stopped, Paused, safe.LimitReached)) for e in bad)): raise next((e for e in bad if isinstance(e, (Stopped, Paused, safe.LimitReached))), bad[0])
    return [x for x in out if x is not None]
def listed(out): return "\n\n".join(f"=== {g} ===\n{t}" for g, t in out.items())
def found(a):
    """the faults a checker or the manager names -> [{where, problem, fix}]"""
    p = parsed(a or ""); L = p[0].get("faults") if p and isinstance(p[0], dict) else None
    return [{x: str(f.get(x) or "")[:500] for x in ("where", "problem", "fix")} for f in L if isinstance(f, dict) and f.get("problem")] if isinstance(L, list) else []
FAULTS = 'Answer with one JSON object and nothing else: {"faults": [{"where": "the words or the row, copied", "problem": "which rule is broken and how, one sentence", "fix": "exactly what to write instead"}]}. No fault: {"faults": []}'
CHECKER = "You check another worker's work against a list of rules. You have no taste and no wishes: only a rule that is clearly broken counts, and you copy the words that break it. A rule that is kept is not mentioned. " + FAULTS
MANAGER = "You are the manager of a few small workers who make one part of a video. Code has counted, a checker has read the rules. You do not redo the work and you do not polish it. Say only what the owner would send back: the point is missing or wrong, it does not feel like his other videos, a rule of his is broken. At most three faults, the worst first; mostly there is none. " + FAULTS
THINKER = "You prepare a job for another worker; you do not do it. In at most 90 words: what is the point here that nobody may miss, which of the owner's rules decide something in this very job and where, and what of his last videos to do again (length, pace, the way it begins and ends). Plain lines, no introduction."
CHOOSER = 'Several versions of the same work. Choose the ONE the owner would like most: his rules are kept, it feels like his last videos, the point is clear. Answer with one JSON object and nothing else: {"best": "A"}'
HAND = "You are the manager of a few small workers who make one part of a video. Code has counted, a checker has read the rules. Change only what the owner would send back: the point is missing or wrong, it does not feel like his other videos, a rule of his is broken. At most three places; mostly there is nothing to change. "
# WHAT CODE CAN PUT RIGHT ITSELF, no worker is asked to: a small worker chooses, code works out every number. {name of the step's check: fn(j, out) -> out}
MENDS = {}
def of_check(table, step): c = (step or {}).get("check"); return next((table[h] for h in ([c] if isinstance(c, str) else c or []) if h in table), None)      # a step may have one check, or several
def mends(name): return lambda fn: MENDS.setdefault(name, fn)
def mended(j, out):
    f = of_check(MENDS, j.step)
    if not f or not out: return out
    import flow_tools as T
    try: n = len(T.check(j, out)); new = f(j, dict(out)) if n else out; return new if new is not out and len(T.check(j, new)) < n else out      # work without a fault is left alone
    except Exception as e: print("grow: mend", j.key, repr(e), flush=True); return out
def cut_on_action(t, W, whole):
    """a plan whose shots do not get shorter toward the end: the longest shot of the last third is cut where the second thing in it happens, on that word, until they do. Nothing is made up: both halves keep their words and what happens in them"""
    t = t.rstrip("\n") + "\n"
    for _ in range(6):
        H = list(re.finditer(r"^## Shot (\d+) *\| *(\d+) *- *(\d+)([^\n]*)$", t, re.M)); n = len(H) // 3; long_ = lambda m: int(m[3]) - int(m[2]) + 1
        if n < 3 or len(H) >= round(whole / 30 / 1.25) or sum(map(long_, H[:n])) / n > sum(map(long_, H[-n:])) / n: return t
        ends = [m.start() for m in re.finditer(r"^## ", t, re.M)] + [len(t)]; done = False
        for m in sorted(H[-n:], key=long_, reverse=True):
            e = next(x for x in ends if x > m.start()); body = t[m.end():e]; h = re.search(r"^(\W*Happens\W*: *)(.+)$", body, re.M); a, b = int(m[2]), int(m[3])
            for x in list(re.finditer(r"\bat (?:picture )?(\d+)", h[2]))[1:] if h else ():
                c = next((s for _, s in W if abs(s - int(x[1])) <= 2), None)
                if c is None or c - a < 15 or b - c + 1 < 15: continue
                part = lambda p, q, what: re.sub(r"^(\W*Words\W*: *).+$", lambda y: y[1] + " ".join(w for w, s in W if p <= s <= q), body.replace(h[0], h[1] + what, 1), count=1, flags=re.M); one, two = h[2][:x.start()].rstrip(" ;,."), h[2][x.start():]
                late = re.sub(r"^(\W*Camera\W*: *)(.+)$", lambda y: y[1] + "nearer than the shot before; " + y[2], part(c, b, two), count=1, flags=re.M); t = t[:m.start()] + f"## Shot {m[1]} | {a}-{c - 1}{m[4]}" + part(a, c - 1, one) + f"## Shot {m[1]} | {c}-{b}{m[4]}" + late + t[e:]; done = True; break
            if done: break
        if not done: return t
        k = iter(range(1, 999)); t = re.sub(r"^## Shot \d+", lambda y: f"## Shot {next(k)}", t, flags=re.M)
    return t
@mends("ms_plan")
def plan_mended(j, out):
    import flow_tools_mc as M
    if any("shorter than the first" not in x for x in M.mc_plan(j, out)): out = plan_numbers(j, out)      # cuts that lie right are left where they are
    g = next((x for x in out if "## Shot" in out[x]), None); W, whole = M.words_of(j)
    return {**out, g: cut_on_action(out[g], W, whole)} if g and W and whole else out
def plan_numbers(j, out):
    """the shot plan of a Minecraft short: the worker says which words a shot has; on which picture it begins and ends, and every "at picture N, on "word"" in it, is looked up in the voice's own seconds"""
    import flow_tools_mc as M
    g = next((x for x in out if "## Shot" in out[x]), None); W, whole = M.words_of(j)
    if not g or not W: return out
    t = out[g]; plain = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
    for p in re.findall(r"^[ \t]*[-*] *\**([A-Za-z][A-Za-z0-9_]*(?:[- ][A-Za-z0-9_]+)+)\**[ \t]*:", (re.search(r"^## Places[^\n]*\n(.*?)(?=^## |\Z)", t, re.M | re.S | re.I) or ["", ""])[1], re.M): t = re.sub(rf"(?<![\w-]){re.escape(p)}(?![\w-])", re.sub(r"[- ]", "_", p), t)      # a place's name is one word
    H = list(re.finditer(r"^## Shot (\d+)[^\n]*$", t, re.M)); ends = [m.start() for m in re.finditer(r"^## ", t, re.M)] + [len(t)]; S = []
    for m in H:
        body = t[m.start():next(e for e in ends if e > m.start())]; w = re.search(r"^\W*Words\W*: *(.+)$", body, re.M); p = re.search(r"place: *([\w-]+)", m[0]); S.append({"text": body, "head": m[0], "words": [plain(x) for x in (w[1] if w else "").split() if plain(x)], "place": p[1] if p else ""})
    A = [plain(w) for w, _ in W]; at = []
    for k, s in enumerate(S):                                                  # where in the voice each shot's words begin, after the shot before it; small workers give the same words to two shots
        lo = next((a for a in reversed(at) if a is not None), -1) + 1; w = s["words"][:4]; score = lambda i: sum(x == y for x, y in zip(A[i:i + len(w)], w)); best = max(range(lo, len(A)), key=lambda i: (score(i) if A[i] == w[0] else 0, -i), default=None) if w else None
        at.append(best if best is not None and A[best] == w[0] and score(best) * 2 >= len(w) else None)
    at[0] = 0
    if sum(a is None for a in at) * 3 > len(at): return out                    # too many shots without words of the script: code cannot place them, the worker is told
    for k, a in enumerate(at):
        if a is None:                                                          # the same words once more, or none of the script: it takes the second half of the shot before it
            z = next((x for x in at[k + 1:] if x is not None), len(A)); at[k] = at[k - 1] + max(1, (z - at[k - 1]) // 2)
    if at != sorted(set(at)) or at[-1] >= len(A): return out
    first = [1] + [W[i][1] for i in at[1:]]; last = [f - 1 for f in first[1:]] + [whole or W[-1][1] + 20]; new = []
    for k, s in enumerate(S):
        mine_ = W[at[k]:at[k + 1] if k + 1 < len(S) else len(W)]; old = re.search(r"\| *(\d+) *- *(\d+)", s["head"]); a, b = (int(old[1]), int(old[2])) if old else (first[k], last[k]); body = s["text"].replace(s["head"], f"## Shot {k + 1} | {first[k]}-{last[k]} | place: {s['place']}", 1); where_ = {}
        def on(m):
            w = plain(m[3].split()[0]) if m[3].split() else ""; n = next((n for x, n in mine_ if plain(x) == w), None)
            if n is None: return m[0]
            where_[int(m[2])] = n; return f"{m[1]}{n}{m[0][len(m[1]) + len(m[2]):]}"
        body = re.sub(r'(\b(?:at|from|picture) (?:picture )?)(\d+),?(?: on)? "([^"]+)"', on, body); known = {n for _, n in mine_}
        def other(m): n = int(m[2]); return m[1] + str(n if n in known and first[k] <= n <= last[k] else where_.get(n) or max(first[k], min(last[k], round(first[k] + (n - a) * (last[k] - first[k]) / max(1, b - a)))))
        body = re.sub(r"^(\W*Words\W*: *).+$", lambda m: m[1] + " ".join(w for w, _ in mine_), body, count=1, flags=re.M)
        new.append(re.sub(r"(\bpictures? )(\d+)", other, body))
    i, z = H[0].start(), next(e for e in ends if e > H[-1].start()); out[g] = t[:i] + "".join(new) + t[z:]; return out
def fixed(j, m, sys_, body, out, F, why):
    """a Haiku fixer: only the faults, only in changed places -> the work, corrected (or as it was, when its answer cannot be read)"""
    v = quiet(j, j.apart); v.sums, v.paid_by = j.sums, j.paid_by; v.agent = {**j.agent, "fresh": False}; v.mode = "adjust"; v.earlier = lambda g: content(out[g]) if g in out else None
    ask_ = body + "\n\nALL OF THE ABOVE IS DONE ALREADY. THE WORK AS IT IS NOW\n" + listed(out) + "\n\nCORRECT EXACTLY THESE; EVERYTHING ELSE STAYS WORD FOR WORD\n" + "\n".join("- " + (x if isinstance(x, str) else (f"\"{x['where']}\": " if x["where"] else "") + x["problem"] + (f" What to do: {x['fix']}" if x["fix"] else "")) for x in F[:20]) + "\n\n" + FW.the_form(v).replace(" If nothing has to change, answer: === nothing ===", " Something of each line above HAS to change.")
    a = ask(j, m, "haiku", sys_, ask_, "fixer", why)
    def got(a):
        x = FW.parse(v, a)
        if not x: raise FW.BadAnswer("it changed nothing")                     # a small worker likes to say "nothing": then it writes the thing whole
        return x
    try: return {**out, **got(a)}
    except FW.BadAnswer:
        try: return {**out, **got(ask(j, m, "haiku", sys_, ask_ + "\n\nGive each thing that changes whole, under its marker line.", "fixer", why + ", again"))}
        except FW.BadAnswer as e: print("grow: fixer", e, flush=True); return out
def cheap(j, m, b, S, manage=True):
    """the job by Haiku in roles with Sonnet above -> {out, stages: [(name, the work then)], left: faults of code, caught: what the manager named}"""
    import flow_tools as T
    run = j.run; sys_ = FW.system(j.agent, run.d.get("skill"), FW.notes_here(run)); body, pics = FW.message(j, None, []); R = [r for r in b.get("rules") or [] if r["from"] != [run.name]]; G = FW.texts_of(j)
    look = lambda out: [*T.check(j, out), *by_rules(R, out)]; H = habits(b.get("works") or []) if S["habits"] else {}; off = lambda out: out_of_habit(H, out)      # off: is mended, but is no fault that stops anything
    def make(n):
        who = S["maker"]; still = "still" if who != "haiku" else None; a = ask(j, m, who, sys_, body, "maker", f"first {n}", pics, effort=still)      # it sees the pictures its agent is given
        try: return FW.parse(j, a)
        except FW.BadAnswer as e: return FW.parse(j, ask(j, m, who, sys_, body + f"\n\nYour answer could not be read: {e}. Give it again in the form that was asked for.", "maker", f"form {n}", effort=still))
    j.tell("Small workers make it"); old = {g: c["text"] for g in G if (c := j.earlier(g)) and c.get("text")} if j.mode else {}
    usual = [w["feel"] for w in b.get("works") or [] if w["video"] != run.name]; stages, above, split = [], S["above"] if manage else "never", "one" if j.mode else S["split"]
    if split == "outline" or above == "brief" and not j.mode: t = ask(j, m, "sonnet" if above == "brief" else "haiku", THINKER, body, "manager" if above == "brief" else "thinker", "before", effort=None if S["thinks"] or above != "brief" else "still"); body += "\n\nBEFORE YOU BEGIN, FROM WHO PREPARED THIS JOB\n" + t.strip()[:1500]
    L = side([lambda n=n: make(n) for n in range(1, {"one": 1, "four": 4}.get(split, 2) + 1)])
    if j.mode and not any(L): return {"out": {}, "stages": [], "left": [], "caught": None}      # nothing has to change
    L = sorted((mended(j, {**old, **x}) for x in L), key=lambda x: (len(look(x)) + len(off(x)), -(steady(feel_of(run, j.key.split("~")[0], x), usual) or 0))); out = L[0]
    if split == "four" and len(L) > 1: p = parsed(ask(j, m, "haiku", CHOOSER, body + "".join(f"\n\nVERSION {a}\n{listed(x)}" for a, x in zip("ABCD", L)), "chooser", "best")); i = "ABCD".find(str((p[0] if p and isinstance(p[0], dict) else {}).get("best") or "A")[:1]); out = L[i] if 0 <= i < len(L) else out
    stages.append(("makers", dict(out)))
    rules = "\n".join(f"- {t}" for t in [*(r["text"] for r in j.agent["rules"] if FW.reach_of(r) == "always"), *j.agent["checks"], *(r["text"] for r in R)])
    j.tell("A checker reads it"); read = "\n\n".join(FW.told(run.Q[x], j.read(x)) for x in j.reads if x in run.Q)[:12_000]
    F = [*look(out), *off(out), *(found(ask(j, m, "haiku", CHECKER, f"THE RULES\n{rules}\n\nIT WAS MADE FROM\n{read}\n\nTHE WORK\n{listed(out)}", "checker", "rules")) if rules and S["checker"] else [])]
    def mend(F, why):
        nonlocal out
        new = mended(j, fixed(j, m, sys_, body, out, F, why))
        if len(look(new)) + len(off(new)) <= len(look(out)) + len(off(out)): out = new      # a repair that breaks more is thrown away
        stages.append((why, dict(out)))
    if F: mend(F, "the checker's faults")
    for _ in range(3):                                                         # as long as a repair helps: a small worker's repair costs next to nothing beside Sonnet doing it all
        n = len(look(out)) + len(off(out))
        if not n: break
        mend(look(out) + off(out), "what code still finds")
        if len(look(out)) + len(off(out)) >= n: break
    caught = None
    if above in ("look", "table", "hand"):
        j.tell("Sonnet looks at it"); now = feel_of(run, j.key.split("~")[0], out); N = "\n".join(f"{k} | {v} | {mean([f.get(k, 0) for f in usual[-3:]])}" for k, v in list(now.items())[:14]) if usual else ""
        job_ = "; ".join(j.step["works"]); text = (f"THE JOB: {job_}\n\nTHE OWNER'S RULES\n{rules or '(none yet)'}\n\n" + (f"NUMBERS: what | this work | his last videos\n{N}\n\n" if N else "") + "CODE STILL FINDS: " + ("; ".join(look(out)) or "nothing"))
        still = None if S["thinks"] else "still"
        if above == "table": text += "\n\nYou are not shown the work itself, and that is no fault: name only what these numbers and faults show to be wrong."
        if above != "table": text += f"\n\nIT WAS MADE FROM\n{read[:4000]}\n\nTHE WORK\n{listed(out)}"
        if above == "hand":                                                    # it writes its few changes itself, as changed places
            v = quiet(j, j.apart); v.sums, v.paid_by, v.agent, v.mode, v.earlier = j.sums, j.paid_by, {**j.agent, "fresh": False}, "adjust", lambda g: content(out[g]) if g in out else None
            try: new = {**out, **FW.parse(v, ask(j, m, "sonnet", HAND, text + "\n\n" + FW.the_form(v), "manager", "hand", effort=still))}
            except FW.BadAnswer as e: print("grow: manager", e, flush=True); new = out
            caught = [{"where": g, "problem": FW.diff(out[g], new[g])[:300] or "written anew", "fix": ""} for g in out if new[g] != out[g]]
            if caught and len(look(new)) <= len(look(out)): out = new
            stages.append(("the manager's hand", dict(out)))
        else:
            caught = found(ask(j, m, "sonnet", MANAGER, text, "manager", above, effort=still))[:3]
            if caught: mend(caught, "the manager's faults")
    return {"out": out, "stages": stages, "left": look(out), "caught": caught}
def looks(b):
    """does the manager look at this video? While it still catches something, always; after three looks without a fault at every third"""
    L = [r["caught"] for r in b.get("runs") or [] if r.get("caught") is not None and r["at"] > b.get("since", 0)]; n = 0
    for r in reversed(b.get("runs") or []):
        if r.get("caught") is None and r["who"] == "cheap": n += 1
        else: break
    return len(L) < 3 or any(L[-3:]) or n >= 2
def result(job, m, out): import flow_tools as T; return {g: content(t, none=m.asks_nothing(job.run, g, t)) for g, t in T.finishing(job, dict(out)).items()}
def work(job, m):
    """a step at work (engine/flow_work.py Maker): on Sonnet as always, or the cheap way when it has gone over. What it cost the first time is kept with the step"""
    run, k = job.run, job.key; d = skill(run) if not run.d.get("testing") else {}
    if not d or not may(run, k, d, False): return m.one(job)
    b, S = mine(d, k) if may(run, k, d) else {}, settings(d); was = run.S[k]["credits"]; t0 = time.time(); easy = job.mode in ("", "adjust") and not any((job.notes, job.problems, job.requests, job.answers, job.decided, job.follow, job.again)); g = run.S[k].setdefault("grow", {}); over = b.get("who") == "cheap" and easy and (job.mode == "" or g.get("who") == "cheap")
    if over:
        j = quiet(job, False)
        try:
            x = cheap(j, m, b, S, S["manager"] == "always" or looks(b)); bad = "; ".join(x["left"][:3]) if x["left"] else ""
            if not bad:
                with run.lock:
                    if job.mode == "": g.update(who="cheap", first=round(run.S[k]["credits"] - was, 2), seconds=round(time.time() - t0, 1), by={y: C.credits(v, y) for y, v in j.paid_by.items()}, caught=None if x["caught"] is None else len(x["caught"]))
                return {**result(job, m, x["out"]), "said": ""}
        except (Stopped, Paused, safe.LimitReached): raise
        except Exception as e: bad = " ".join(str(e).split())[:200] or type(e).__name__
        with run.lock: g["fell"] = bad; run.say(job.agent["name"], f"The small workers did not get through ({bad}), so Sonnet does it.")
    out = m.one(job)
    if job.mode == "" and not out.get("asks"):
        if (P := b.get("parts")) and not over and not job.step.get("check"): out = fill(quiet(job, False), m, P, out, g)
        with run.lock: g.update(used=dict(job.used), who="sonnet", first=round(run.S[k]["credits"] - was, 2), seconds=round(time.time() - t0, 1)); out.get("said") is None or g.update(parts=P or [])
    return out

# ---------- only some columns of a table: Sonnet leaves them open, Haiku fills them, code puts them together ----------
def open_cells(t, P):
    """-> is there a ? left in these columns"""
    return any(show(r.get(c, "")).strip() in ("?", "") for r in rows_of(t) for c in P if c in r)
def merged(t, u, P):
    """the table t with the columns P of u: every other letter of t stays"""
    p, q = parsed(t), parsed(u)
    if p and tables(p[0]):
        A, B = tables(p[0]), tables(q[0]) if q else {}; many = len(A) > 1
        for n, L in A.items():
            if len(B.get(n) or []) != len(L): raise ValueError("the rows are not the same")
            for r, s in zip(L, B[n]): r.update({c: s[c] for c in r if (f"{n}.{c}" if many else c) in P and c in s})
        return t[:p[1]] + json.dumps(p[0], ensure_ascii=False, indent=1) + t[p[2]:]
    A, B, L = pipes(t), pipes(u), t.splitlines()
    if [len(R) for _, R in A] != [len(R) for _, R in B]: raise ValueError("the rows are not the same")
    for (H, R), (H2, R2) in zip(A, B):
        for (at, r), (_, s) in zip(R, R2): s = dict(zip(H2, s)); L[at] = "| " + " | ".join(s.get(h, c) if h in P else c for h, c in zip(H, r)) + " |"
    return "\n".join(L)
def fill(j, m, P, out, g):
    G = [x for x in out if isinstance(out[x], dict) and "text" in out[x] and open_cells(out[x]["text"], P)]; run = j.run
    for x in G:
        t = out[x]["text"]; q = f"{chr(10).join(told(j))}\n\n" + "\n\n".join(FW.told(run.Q[y], j.read(y)) for y in j.reads if y in run.Q) + f"\n\nTHE TABLE\n{t}\n\nYOUR JOB NOW: put the right value where a ? stands, in the columns {', '.join(P)}. Give the whole table back in the same form; change nothing else. Nothing before or after it."
        for model in ("haiku", "sonnet"):
            try: u = merged(t, FW.bare(ask(j, m, model, FW.system(j.agent, run.d.get("skill"), FW.notes_here(run)), q, "filler", ", ".join(P)[:60])), P)
            except (ValueError, KeyError, TypeError): continue
            if not open_cells(u, P): out[x] = {**out[x], "text": u}; break
        else: raise Broke(f"nobody could fill {', '.join(P)}")
        with run.lock: g["by"] = {y: C.credits(v, y) for y, v in j.paid_by.items()}
    return out

# ---------- the way back ----------
def back(d, k, name, why):
    b = book(d, k)
    if b["who"] != "cheap" and not b["parts"]: return
    b.update(who="sonnet", parts=[], why=why, back=why, since=round(time.time(), 2), need=b["need"] + 1); FS.line(d, f"{name}: back to Sonnet ({why}). It goes over again after {b['need']} good videos"); of(d).setdefault("moves", []).append({"at": b["since"], "step": k, "to": "sonnet", "why": why})
def noted(run, k, text):
    """the owner wrote a note on what this step made (engine/flow.py note)"""
    g = (run.S.get(k) or {}).get("grow") or {}
    if g.get("who") != "cheap" or run.d.get("testing"): return
    try: FS.change(run.d["skill"], lambda d: back(d, k, run.split(k)[0]["name"], f"your note in {run.title()}: {text[:120]}"))
    except (FS.SkillError, OSError, TimeoutError) as e: print("grow: note", repr(e), flush=True)
def usual(d, E):
    """what a step usually costs is asked of the videos in which the same one did it: else Sonnet, back at work, would run into the ceiling of Haiku's price"""
    if not (d.get("grow") or {}).get("on"): return
    for k in E:
        b = mine(d, k); L = [r["credits"] for r in b.get("runs") or [] if r["who"] == b.get("who")][-5:]
        if L: E[k]["credits"] = round(statistics.median(L), 1)
        elif b.get("who") == "cheap" and (L := [r["shadow"]["credits"] for r in b["runs"] if r.get("shadow")][-3:]): E[k]["credits"] = round(statistics.median(L), 1)

# ---------- after a finished video ----------
JUDGE = """You stand in for the owner of a video project and look at one part of a new video. You know him only from his rules and from his last approved videos, both below. He is a busy man: he writes a note only about something that would spoil the video for him, seen at once; when a thing is right in most places, one slip passes. Go through his rules one by one, hold the work against them and against his last videos (length, pace, what happens), then answer with one JSON object and nothing else: {"notes": ["what he would write, one sentence", ...]}. Nothing spoils it: {"notes": []}"""
def judged(j, m, b, V, notes):
    """V: {who: the work}. Each alone, without a word about who made it -> {who: the notes he would write}. Measured on works he had judged himself (research/inside the app/cheaper/judges.py):
    it let nothing pass that he refused (0 of 12), but found something in nearly half of what he accepted. So a second Sonnet's work is held to the same eyes"""
    run, k = j.run, j.key.split("~")[0]; H = habits(b.get("works") or []); R = "\n".join(f"- {r['text']}" for r in b.get("rules") or []); old = "\n\n".join(listed(w["out"])[:3000] for w in (b.get("works") or [])[-2:])
    head = f"THE JOB: {'; '.join(j.step['works'])}\n\nHIS RULES\n{R or '(none yet)'}\n\nHIS LAST APPROVED VIDEOS\n{old}\n\nWHAT HE WROTE ABOUT THIS VIDEO\n" + ("\n".join(f"- {n}" for n in notes) or "(nothing)") + "\n\nIT WAS MADE FROM\n" + "\n\n".join(FW.told(run.Q[x], j.read(x)) for x in j.reads if x in run.Q)[:4000]
    def one(w):
        F = out_of_habit(H, V[w]) + by_rules(b.get("rules") or [], V[w]); eye = (EYES.get(k) or of_check(EYES, j.step)) if settings(skill(run))["eyes"] else None; pics = eye(run, k, V[w]) if eye else []      # something to be seen: stills, and cheap eyes
        p = parsed(ask(j, m, "haiku" if pics else "sonnet", JUDGE, head + f"\n\nCOUNTED BY CODE: {'; '.join(F[:12]) or 'nothing is out of the usual'}\n\n" + (f"THE WORK: the {len(pics)} pictures" if pics else f"THE WORK\n{listed(V[w])}"), "watcher" if pics else "judge", w, pics, effort=None if pics else "still")); L = p[0].get("notes") if p and isinstance(p[0], dict) else None
        return w, [str(x)[:300] for x in L] if isinstance(L, list) else None
    return {w: L for w, L in side([lambda w=w: one(w) for w in V]) if L is not None}
def base(run, k, halt):
    """the step's job once more, from the very things it read"""
    a, n = run.split(k); j = flow.Job(run, a, n, "", dict(run.S[k]["used"]), {}, 1); j.key = f"{k}~cheap"; j.halt = halt; return j
def shadow(run, k, m, d, final, notes, halt):
    """the job the cheap way, a second Sonnet while there is no yardstick, both beside the approved work -> what goes into the book"""
    S, b = settings(d), mine(d, k); j = quiet(base(run, k, halt), True); t0 = time.time(); x = cheap(j, m, b, S, True); secs = round(time.time() - t0, 1); cost = {y: C.credits(v, y) for y, v in j.paid_by.items()}; import flow_tools as T; x["out"] = T.finishing(j, dict(x["out"])); V = {"approved": final, "cheap": x["out"]}      # finishing: a change log that code writes is written for the shadow too
    near = lambda out: {(f"{g}: {p}" if len(final) > 1 else p): v for g, t in final.items() for p, v in compare(t, out.get(g, "")).items()}; q = quiet(base(run, k, halt), True); yard = None
    g1 = run.S[k].get("grow") or {}; one = {g: c["text"] for g in final if (c := run.load_content(g, 1))} if g1.get("used") == run.S[k]["used"] and not g1.get("parts") else {}      # Sonnet's own first version of this very video, when it was made from the same things: it is there already and paid
    if one: V["first"] = one
    if S["yards"] and not one or sum(bool(r.get("yard")) for r in b.get("runs") or []) < S["yards"]:
        with safe.working_for(q):
            w = None; t1 = time.time()
            try:
                q.key = f"{k}~again"; w = m.worker(q, [], prompt=FW.system(q.agent, run.d.get("skill"), FW.notes_here(run))); w.names = [f"{k}~again"]; V["again"] = T.finishing(q, FW.parse(q, m.talk(q, w, *FW.message(q, None, [])))); yard = near(V["again"])
            except FW.BadAnswer as e: print("grow: yardstick", e, flush=True)
            finally:
                if w: w.close(); line(q, "second sonnet", "sonnet", "yardstick", w, time.time() - t1, True)
    q.key = f"{k}~judge"; J = judged(q, m, b, {w: V[w] for w in ("cheap", "first" if one else "again") if w in V}, notes); f = os.path.join(run.folder, "flow", "grow", f"{k}.json"); os.makedirs(os.path.dirname(f), exist_ok=True); N = near(x["out"])
    out = {"shadow": {"credits": round(sum(cost.values()), 2), "by": cost, "seconds": secs}, "near": N, "stages": [[n, mean(near(o).values())] for n, o in x["stages"]], "caught": None if x["caught"] is None else len(x["caught"]), "left": len(x["left"]), "judged": J, "yard": yard, "learning": round(sum(C.credits(v, y) for z in (j, q) for y, v in z.paid_by.items()), 2)}
    safe.write_json(f, {**out, "video": run.name, "works": V, "manager said": x["caught"], "code still finds": x["left"], "stages": x["stages"]}); return out
KEEPER = """You keep the short list of rules one worker of a video workshop has learnt from the owner's notes. You are given the list, and new notes with what was changed after them. Write each note as ONE general rule for the next videos: what he wants, not what this video was about; no title, name or subject of this video in it. At most 25 words.
A note that holds two wishes gives two entries with the same number. A note that means the same as a rule of the list is no new rule: name that rule. Two rules of the list that say the same are to be joined. A note that only makes sense in this video (a fact, a name, a slip) gives nothing.
A check, only when one of these forms says the rule exactly; else null:
""" + CHECK + """
Answer with one JSON object and nothing else: {"notes": [{"note": 1, "same_as": <number of a rule, or null>, "rule": "<the new rule, or empty>", "check": <or null>}], "join": [{"rules": [1, 4], "rule": "<both in one>"}]}"""
NUMBERS = "\nWhen a note is about too long, too short, too many, too fast, too slow or the same everywhere, the rule says the NUMBER, taken from the column \"as he approved it\" and rounded a little to his side (first sentence 14 words before, 5 after: \"The first sentence has at most 6 words\"), and it gets its check. Which words, colours or moves he wants or never wants stand in the rule by their names."
def counts(t):
    """what a note may be about, counted: a rule "shorter" is worth little, "at most 8 words" is worth a check"""
    R = rows_of(t); out = dict(feel(t))
    if not R: S = sentences(t); out.update({"words of the first sentence": len(words_in(S[0])), "words of the last sentence": len(words_in(S[-1]))}) if S else None; return out
    for c in dict.fromkeys(k for r in R for k in r):
        V = [show(r[c]) for r in R if r.get(c) not in (None, "")]; N = [num(v) for v in V]
        if NAMES(c) or not V: continue
        if all(x is not None for x in N): out[f"{c}, from least to most"] = f"{min(N):g} to {max(N):g}"
        elif max(len(words_in(v)) for v in V) > 1: n = [len(words_in(v)) for v in V]; out[f"words in {c}, from least to most"] = f"{min(n)} to {max(n)}"
    return out
def counted(run, k, final):
    out = []
    for g, t in final.items():
        c = run.load_content(g, 1); a, b = counts(c["text"]) if c else {}, counts(t); out += [f"{x} | {a.get(x, '-')} | {b.get(x, '-')}" for x in dict.fromkeys([*a, *b]) if a.get(x) != b.get(x) or "first sentence" in x or "last sentence" in x]
    return "\n".join(out[:40])
def learn_rules(j, m, b, notes, final):
    """the notes of this video -> what is to be done to the list: (new ones, seen again, joined)"""
    if not notes: return None
    S = {**settings(skill(j.run)), **getattr(j, "set", {})}; N = "\n\nCOUNTED BY CODE: what | his first version | as he approved it\n" + counted(j.run, j.key.split("~")[0], final) if S["numbers"] else ""
    a = ask(j, m, S["keeper"], KEEPER + (NUMBERS if N else ""), "THE LIST NOW\n" + ("\n".join(f"{i}. {r['text']}" for i, r in enumerate(b.get("rules") or [], 1)) or "(empty)") + "\n\nNEW NOTES\n" + "\n".join(f"{i}. {n['text']}" for i, n in enumerate(notes, 1)) + "\n\nWHAT WAS CHANGED IN THE WORK\n" + (log_of(j.run, j.key.split("~")[0], final) or "(not known)") + N + "\n\nTHE WORK AS HE APPROVED IT\n" + listed(final)[:6000], "keeper", "notes to rules")
    p = parsed(a); return p[0] if p and isinstance(p[0], dict) else {}
CHECKS_ = """These rules were learnt from an owner's notes. For each: can one of these forms check it exactly? Then write the check; a form that only comes near is no check, then null.
""" + CHECK + """
Answer with one JSON object and nothing else: {"checks": [{"rule": 1, "check": <a check, or null>}]}"""
def give_checks(j, m, rules, final):
    """a rule without a check is asked for one, once: what code can hold no worker has to remember"""
    L = [r for r in rules if not r.get("check") and not r.get("tried")]
    if not L: return
    a = ask(j, m, "haiku", CHECKS_, "THE RULES\n" + "\n".join(f"{i}. {r['text']}" for i, r in enumerate(L, 1)) + "\n\nA WORK THEY ARE FOR\n" + listed(final)[:1500], "keeper", "checks"); p = parsed(a)
    for r in L: r["tried"] = True
    for x in (p[0].get("checks") if p and isinstance(p[0], dict) and isinstance(p[0].get("checks"), list) else []):
        i = x.get("rule") if isinstance(x, dict) else None
        if isinstance(i, int) and 0 < i <= len(L) and good_check(x.get("check")) and not any(broken(x["check"], t) for t in final.values()): L[i - 1]["check"] = x["check"]
def taught(b, P, notes, run, final, most):
    """the keeper's answer into the list, by code: what the approved work contradicts does not stay"""
    R = b["rules"]; N = {i: r for i, r in enumerate(R, 1)}; whole = lambda r: not any(broken(r["check"], t) for t in final.values())
    for x in (P or {}).get("notes") or []:
        if not isinstance(x, dict): continue
        t = " ".join(str(x.get("rule") or "").split())[:300]; old = N.get(x.get("same_as")) or next((r for r in R if t and difflib.SequenceMatcher(None, r["text"].lower(), t.lower()).ratio() > 0.85), None); n = notes[x["note"] - 1] if isinstance(x.get("note"), int) and 0 < x["note"] <= len(notes) else {}
        if old: run.name in old["from"] or old["from"].append(run.name)
        elif t:
            r = {"text": t, "from": [run.name], "by": n.get("by", "owner"), "note": n.get("text", "")[:300], "against": 0}
            if good_check(x.get("check")) and whole({"check": x["check"]}): r["check"] = x["check"]
            R.append(r)
    for x in (P or {}).get("join") or []:
        L = [N[i] for i in x.get("rules") or [] if isinstance(i, int) and i in N and N[i] in R] if isinstance(x, dict) else []; t = " ".join(str((x or {}).get("rule") or "").split())[:300] if L else ""
        if len(L) > 1 and t: L[0].update(text=t, **{"from": list(dict.fromkeys(v for r in L for v in r["from"]))}); L[0].pop("check", None) if any(r.get("check") for r in L[1:]) else None; [R.remove(r) for r in L[1:]]
    for r in list(R):                                                          # approved work is the truth: a rule it breaks was meant for less than it says
        if r.get("check") and run.name not in r["from"] and not whole(r):
            r["against"] += 1
            if r["against"] > 1: R.remove(r); b.setdefault("gone", []).append(r["text"])
    while len(R) > most: r = min(R, key=lambda r: (len(r["from"]), R.index(r))); R.remove(r); b.setdefault("gone", []).append(r["text"])
    b["gone"] = (b.get("gone") or [])[-20:]
def log_of(run, k, final):
    """what became other between the first version and the approved one: the change log of this work"""
    out = []
    for g, t in final.items():
        c = run.load_content(g, 1); s = c and c["text"] != t and (FW.diff(c["text"], t) or "nearly all of it was written anew")
        if s: out.append(s[:SHORT])
    return "\n".join(out)
def notes_on(run, k):
    """the owner's and the reviewers' words on this step's work. His notes for more than this video are rules of the agent already (flow.keep_rule)"""
    a, n = run.split(k); G = a["steps"][n]["gives"]; L = [{"id": x["id"], "text": x["text"], "by": "owner"} for x in run.r["notes"] if x["on"] in G and (x.get("reach") or "video") == "video" and not (run.A[a["id"]]["finds"])]
    return L + [{"id": FW.safe_hash(p), "text": p, "by": x["by"]} for x in run.r["went_back"] if x["to"] == a["id"] and n == 0 for p in x["problems"]]
def comes_back(works):
    """sentences or values that stand word for word in two works at least: its reusable pieces"""
    seen = {}
    for w in works:
        S = {s.strip() for t in w["out"].values() for s in ([show(v) for r in rows_of(t) for c, v in r.items() if not NAMES(c)] or sentences(t)) if len(words_in(s)) >= 3 and len(s) < 300}
        for s in S: seen[s] = seen.get(s, 0) + 1
    return [s for s, n in seen.items() if n > 1][:8]
def held(r, S, col=None):
    """did the shadow of this video hold? No fault left that code can see, and the owner's stand-in would not write more notes on it than on Sonnet's own first version of the same video.
    col: one column of a table instead, held when it is as near to the approved one as the second Sonnet's was"""
    y = r.get("level") or {}; J = r.get("judged") or {}
    if col is not None: return y.get(col) is not None and r["near"].get(col, 0) >= y[col] - S["near"]
    return not r["left"] and J.get("cheap") is not None and len(J["cheap"]) <= len(J.get("first") or J.get("again") or [])
def decide(d, k, name, S):
    """after each video: does this step go over, stay, or go back?"""
    b = book(d, k); R = [r for r in b["runs"] if r["at"] > b["since"]]
    if b["who"] == "cheap":
        last = R[-2:]; bad = [r for r in last if r.get("fell")]
        if len(bad) == 2: back(d, k, name, f"the small workers did not get through two videos in a row: {bad[-1]['fell'][:100]}")
        elif R and R[-1]["steady"] is not None and R[-1]["who"] == "cheap" and R[-1]["steady"] < S["feel"]: back(d, k, name, f"it does not feel like the last videos any more ({R[-1]['steady']:.2f} alike; {S['feel']:.2f} is needed)")
        return
    L = [r for r in R if r.get("shadow")][-b["need"]:]; even = len(L) >= b["need"] and all(r["steady"] is not None and r["steady"] >= S["feel"] for r in L)
    if not even: b["why"] = (f"back on Sonnet, because of {b['back']}; since then " if b.get("back") else "") + (f"{len(L)} of {b['need']} videos compared" if len(L) < b["need"] else "his videos are not alike enough yet: " + ", ".join(f"{r['steady'] or 0:.2f}" for r in L)); return
    move = lambda **x: (b.pop("back", None), b.update(since=round(time.time(), 2), **x), of(d).setdefault("moves", []).append({"at": b["since"], "step": k, "to": x["who"], "parts": x["parts"], "why": x["why"]}))
    y = [r["level"] for r in L if r.get("level")]; gap = mean([1 - mean(r["near"].values()) for r in L]); own = mean([1 - mean(v.values()) for v in y]); far = own is not None and gap > S["far"] * max(own, 0.02)
    if all(held(r, S) for r in L) and not far: why = f"as good as a second Sonnet in {len(L)} videos in a row, and the videos are alike"; move(who="cheap", parts=[], why=why); FS.line(d, f"{name}: goes over to small workers with Sonnet above ({why})"); return
    P = [c for c in L[-1]["near"] if c not in ("rows", "text") and ": " not in c and all(held(r, S, c) for r in L)]; T = rows_of(next(iter(b["works"][-1]["out"].values()), "")); weight = lambda C_: sum(len(show(r.get(c, ""))) for r in T for c in C_)
    if S["parts"] and P and set(P) != set(b["parts"]) and T and weight(P) >= 0.25 * max(1, weight(T[0])) and len(P) < len([c for c in T[0] if not NAMES(c)]): why = f"these columns were as near as a second Sonnet's in {len(L)} videos"; move(who="sonnet", parts=P, why=why); FS.line(d, f"{name}: small workers fill {', '.join(P)} ({why})"); return
    b["why"] = f"the cheap way is too far from the approved work: {gap:.2f}, a second Sonnet {own:.2f}" if far and all(held(r, S) for r in L) else "the cheap way was not good enough in the last videos: " + (next((x for r in reversed(L) for x in (r.get("judged") or {}).get("cheap") or []), "") or "code still found faults")[:160]
def due(b, S):
    """is there a shadow beside this video? Always at first; an agent that did not go over in so many videos is looked at more seldom"""
    R = [r for r in b.get("runs") or [] if r["at"] > b.get("since", 0)]; k = next((i for i, r in enumerate(reversed(R)) if r.get("shadow")), 0); return sum(bool(r.get("shadow")) for r in R) < S["tries"] or k + 1 >= S["rest"]
def grow(run, m, halt=None):
    """everything after one finished video. The shadow first (it must not know this video), then the store, then the switch"""
    halt = halt or threading.Event(); d = skill(run)
    if not d or not settings(d)["on"] or run.d.get("testing") or run.d.get("old"): return []
    S = settings(d); K = [k for k in run.order() if k in run.S and run.S[k]["state"] == "done" and run.S[k].get("ran") and k not in run.r["asleep"] and may(run, k, d, False)]; new = {}
    def one(k):
        b = mine(d, k); g = run.S[k].get("grow") or {}; had = next((r for r in b.get("runs") or [] if r["video"] == run.name), None); a, n = run.split(k)
        final = {x: c["text"][:MOST] for x in a["steps"][n]["gives"] if (c := run.load_content(x, run.R[x]["v"])) and not c.get("none") and c["text"].strip()}
        if not final: return
        N = notes_on(run, k); fresh = [x for x in N if x["id"] not in (b.get("seen") or [])]; r = {"learning": 0.0, **(had or {})}; j = quiet(base(run, k, halt), True); j.key = f"{k}~keeper"
        with safe.working_for(j):
            if not had and may(run, k, d) and b.get("works") and b.get("who", "sonnet") == "sonnet" and g.get("who", "sonnet") == "sonnet" and due(b, S):
                try: r.update(shadow(run, k, m, d, final, [x["text"] for x in N], halt));
                except (Stopped, safe.LimitReached): raise
                except Exception as e: r["broke"] = " ".join(str(e).split())[:200]; print("grow: shadow", k, repr(e), flush=True)
            c = copy.deepcopy(b) if b.get("rules") is not None else {"rules": []}; taught(c, learn_rules(j, m, b, fresh, final), fresh, run, final, S["rules"])
            try: give_checks(j, m, c["rules"], final)
            except (Stopped, safe.LimitReached): raise
            except Exception as e: print("grow: checks", k, repr(e), flush=True)
            P = {x: c[x] for x in ("rules", "gone") if x in c}                 # nobody else writes this agent's rules: one video after the other
        r["learning"] = round(r["learning"] + sum(C.credits(v, y) for y, v in j.paid_by.items()), 2); f = feel_of(run, k, final); s = run.S[k]
        r.update(video=run.name, title=run.title(), model=a["model"], who=g.get("who") or "sonnet", parts=g.get("parts") or [], credits=round(s["credits"], 2), first=g.get("first"), by=g.get("by"), seconds=round(s["seconds"], 1), notes=len(N), feel=f, steady=steady(f, [x["feel"] for x in b.get("runs") or [] if x["video"] != run.name and (not had or x["at"] < had["at"])]))
        if g.get("fell"): r["fell"] = g["fell"]
        if r["who"] == "cheap": r["caught"] = g.get("caught")
        read = "\n\n".join(j.read(x)["text"].strip() for x in j.reads); new[k] = (r, P, fresh, {"video": run.name, "title": run.title(), "out": final, "log": log_of(run, k, final), "feel": f, **({"read": read} if len(read) <= SHORT else {})})
    T, bad, room = [], [], threading.Semaphore(3)
    def go(k):
        with room:
            try: one(k)
            except BaseException as e: bad.append(e)
    for k in K: T.append(threading.Thread(target=go, args=(k,), daemon=True)); T[-1].start()
    [t.join() for t in T]
    if halt.is_set(): raise Stopped("stopped")
    def write(d):
        for k, (r, P, fresh, w) in new.items():
            b = book(d, k); old = next((x for x in b["runs"] if x["video"] == run.name), None); r["at"] = old["at"] if old else round(time.time(), 2); y = [x["yard"] for x in b["runs"] if x.get("yard") and x["video"] != run.name] + ([r["yard"]] if r.get("yard") else [])
            if r.get("shadow") and not old: r["level"] = {c: mean([v.get(c) for v in y]) for c in r["near"]} if y else {}
            b["runs"] = ([x for x in b["runs"] if x["video"] != run.name] + [r]); b["runs"].sort(key=lambda x: x["at"]); del b["runs"][:-KEEP]
            if old and any(x["video"] == run.name for x in b["works"]): b["works"] = [w if x["video"] == run.name else x for x in b["works"]]
            elif not old: b["works"].append(w); del b["works"][:-S["works"]]
            b.update(P); b["seen"] = (b["seen"] + [x["id"] for x in fresh])[-200:]; b["again"] = comes_back(b["works"])
            if not old and may(run, k, d): decide(d, k, run.split(k)[0]["name"], S)
    if new: FS.change(run.d["skill"], write)
    if bad: raise bad[0]
    return list(new)

class Grower:
    """at work by itself after each finished video, one video after the other"""
    def __init__(self, flows): self.flows, self.line, self.works, self.halt, self.guard, self.wrong = flows, [], None, threading.Event(), threading.Lock(), ""
    def soon(self, run):
        if not (skill(run).get("grow") or {}).get("on"): return
        with self.guard:
            if run not in self.line: self.line.append(run)
            if self.works is None: self.works = True; threading.Thread(target=self.go, daemon=True).start()
    def go(self):
        time.sleep(float(os.environ.get("GROW_WAIT") or 1))                    # the run says that it is finished right after it has called
        while True:
            with self.guard:
                if not self.line or self.halt.is_set(): self.works = None; break
                run = self.line.pop(0); self.works = run.name
            if run.r["state"] != "finished": continue                         # he wrote a note meanwhile: it is called again when that is done
            try: grow(run, FW.Maker(self.flows), self.halt); self.wrong = ""
            except Stopped: pass
            except Exception as e: self.wrong = " ".join(str(e).split())[:300]; import traceback; traceback.print_exc()
            self.flows.heard_of(run.d["skill"])
    def close(self): self.halt.set()

# ---------- what he can see ----------
def view(name):
    """per agent: who does its work, why, what it cost with Sonnet and what it costs now, and every video"""
    d = FS.read(name); S = settings(d); A = {a["id"]: a for a in d["agents"]}; out = []; med = lambda L: round(statistics.median(L), 1) if L else None
    for k, b in ((d.get("grow") or {}).get("steps") or {}).items():
        R = b["runs"]; share = [r["shadow"]["by"] for r in R if r.get("shadow")] + [r["by"] for r in R if r["who"] == "cheap" and r.get("by")]; total = sum(sum(x.values()) for x in share); sh = [r["shadow"]["credits"] for r in R if r.get("shadow")]
        out.append({"step": k, "agent": A.get(k.rsplit(".", 1)[0], {}).get("name", k), "who": b["who"], "parts": b["parts"], "why": b["why"], "need": b["need"], "price": {"sonnet": med([r["credits"] for r in R if r["who"] == "sonnet"]), "sonnet, the first version alone": med([r["first"] for r in R if r["who"] == "sonnet" and r.get("first")]), "cheap": med([r["credits"] for r in R if r["who"] == "cheap"]), "cheap, in the shadow": med(sh)},
                    "share of the Sonnet above": round(sum(x.get("sonnet", 0) for x in share) / total, 3) if total else None, "rules": len(b["rules"]), "learning": round(sum(r["learning"] for r in R), 1),
                    "videos": [{"video": r["video"], "title": r["title"], "who": r["who"], "credits": r["credits"], "seconds": r["seconds"], "notes": r["notes"], "consistent": r["steady"], "learning": r["learning"], "near": mean((r.get("near") or {}).values()), "yardstick": mean((r.get("level") or {}).values()), "notes on the shadow": None if (L := (r.get("judged") or {}).get("cheap")) is None else len(L), "notes on Sonnet": None if (L := (r.get("judged") or {}).get("first", (r.get("judged") or {}).get("again"))) is None else len(L), "manager caught": r.get("caught"), "held": held(r, S) if r.get("shadow") else None, **({"broke": r["broke"]} if r.get("broke") else {})} for r in R]})
    return {"name": d["name"], "on": S["on"], "settings": S, "agents": out, "moves": (d.get("grow") or {}).get("moves") or []}
def readable(name):
    """the store, for a person"""
    d = FS.read(name); A = {a["id"]: a["name"] for a in d["agents"]}; out = []
    for k, b in ((d.get("grow") or {}).get("steps") or {}).items():
        out += [f"# {A.get(k.rsplit('.', 1)[0], k)} ({k})", f"Done by: {'small workers, Sonnet above' if b['who'] == 'cheap' else 'Sonnet'}{', but ' + ', '.join(b['parts']) + ' by a small worker' if b['parts'] else ''}. {b['why']}", "## Rules from the notes"]
        out += [f"- {r['text']} [in {len(r['from'])} video{'s' if len(r['from']) > 1 else ''}; {'checked by code' if r.get('check') else 'read'}; from: \"{r['note']}\"]" for r in b["rules"]] or ["(none)"]
        out += ["## Let go: " + "; ".join(b["gone"])] * bool(b.get("gone")) + ["## Comes back word for word\n" + "\n".join(f"- {x}" for x in b["again"])] * bool(b["again"])
        for w in b["works"]: out += [f"## Approved: {w['title']}", listed(w["out"])] + [f"### What the notes changed\n{w['log']}"] * bool(w["log"])
    return "\n\n".join(out) or "Nothing is kept yet."
def switch(name, a):
    """on | off | set {need, near, feel, ...} | sonnet or cheap for one step, by hand"""
    do = a.get("do")
    def fn(d):
        g = of(d)
        if do in ("on", "off"): g["on"] = do == "on"
        elif do in ("on", "set") or isinstance(a.get("set"), dict): pass
        elif do in ("sonnet", "cheap"): k = str(a.get("step") or ""); b = (g.get("steps") or {}).get(k) or FS.bad("nothing is kept of this agent yet"); b.update(who=do, parts=[], why="by hand", since=round(time.time(), 2)); g.setdefault("moves", []).append({"at": b["since"], "step": k, "to": do, "why": "by hand"})
        else: FS.bad("do is on, off, set, sonnet or cheap")
        for k, v in (a.get("set") or {}).items():
            if k not in SET or k == "on" or type(v) is not type(SET[k]) and not (isinstance(SET[k], float) and isinstance(v, int) and not isinstance(v, bool)) and not (k in ("agents", "shadows") and (v is None or isinstance(v, list))): FS.bad(f"there is no setting {k} like that")
            g[k] = v
    FS.change(name, fn, f"getting cheaper: {do}"); return view(name)
