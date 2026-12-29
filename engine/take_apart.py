# TAKING A VIDEO APART IN FRONT OF HIM (28 December 2026): the page where a workflow is made gives a finished video; code and Sonnet say what
# they find, each finding the moment it is there. The tools they work with are engine/watch_reference.py; here is who does what, in which order, and
# what the page gets to see.
#   code first      stills, where the picture becomes another one, movement; then side by side: writing on screen, the words with their seconds, the loudness
#   the watchers    Sonnet: five questions about four neighbouring stretches, from a few stills (QUESTIONS), as soon as code has what the question needs
#   the readers     Sonnet: one LAYER over the whole video, as soon as all answers about it are there: what repeats, what it looks like, when it comes. They see the
#                   pictures too and say where a watcher was wrong
#   the chat        Opus (engine/flow_maker.py) reads all this afterwards; nothing here decides anything about a workflow
# The video is looked at once and then not needed any more. The one he gives stays where he has it: the app never touches it. The page hands over a copy, which lies in the app's memory
# (HOME) while it is looked at and is removed when that is done. What was found stays there, small, under the print of the film: given again, in any project, it is not paid again. He
# clears it in Settings. In the project lies only which video it was, by its name (FROM), with what its workflow cost.
# Nobody hears: the row "sound" holds what is measured, and says so.
import os, re, sys, json, glob, time, uuid, math, shutil, difflib, hashlib, threading, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tools")]
import places, safe, check, diary, watch_reference as W
def HOME(*p): return os.path.join(places.STATE, "taken apart", *p)
FROM, OWN = "made from.json", ("given", "maker", "made", "counted", "credits")      # OWN: what belongs to the project that gave the video, not to what was found in it
def told(project): return safe.read_json(places.project(project, FROM), {}) or {}
def tell_project(project, d):
    if os.path.isdir(places.project(project)): safe.write_json(places.project(project, FROM), d)
def print_of(f):
    h = hashlib.sha256()
    with open(f, "rb") as x:
        while b := x.read(1 << 20): h.update(b)
    return h.hexdigest()[:16]
def found_in(i): return safe.read_json(HOME(i, "apart.json"), {}) or {}
def film_in(d): return next(iter(glob.glob(os.path.join(glob.escape(d), "video.*"))), "")
def free(d, tries=12):
    """the copy of the film goes. A player may still hold it for a moment"""
    for k in range(tries):
        f = film_in(d)
        if not f: return True
        try: os.remove(f)
        except PermissionError: time.sleep(.25)
        except FileNotFoundError: pass
    return not film_in(d)
TIDY = threading.Lock()
def tidy():
    """at a start: no copy of a film outlives its looking, also when the app was closed in the middle of it"""
    with TIDY:
        for d in glob.glob(HOME("*")):
            try:
                old = time.time() - os.path.getmtime(d if "arriving" in os.path.basename(d) else os.path.join(d, "apart.json"))
                if "arriving" in os.path.basename(d): old > 3600 and shutil.rmtree(d, ignore_errors=True); continue
                a = found_in(os.path.basename(d)); done = a.get("state") == "done"
                if done or old > 86400: free(d, 2)
                if done: W.small_stills(os.path.join(d, "watch"))
            except OSError as e: print("taken apart, tidy:", repr(e), flush=True)
FILMS = ("mp4", "mov", "mkv", "webm", "avi", "m4v")
LONGEST, SHORTEST, WATCHERS, SONNETS = 2.7, 0.6, 5, 4
WATCHER, TOGETHER = "sonnet", 4                                               # no Haiku for now (his word, 29 December): one Sonnet answers all questions about four neighbouring stretches at once, which costs about what five Haikus a stretch did
LAYERS = {                                                                      # what a viewer can see or hear and point at; asks: the questions its reader waits for
    "picture": {"name": "Picture", "asks": ("made",), "what": "what the picture is made of, from the back to the front: filmed people and places, pictures, drawn grounds, cut-outs, cards, icons, light and colour. How often one sort is on screen and what it stands for"},
    "text": {"name": "Text on screen", "asks": ("text",), "what": "all writing that was put on the picture: which kinds of it there are, letters, sizes, colours, boxes, where it stands, whether it lies before or behind somebody, how each kind comes and goes, and how it goes with the spoken words"},
    "movement": {"name": "Movement", "asks": ("move",), "what": "everything that moves because somebody made it move: the camera, things and words that come, stand and go, what loops, how fast, what follows what. Not a person's own talking and hands, except where something answers them"},
    "joins": {"name": "Cuts", "asks": ("join",), "what": "how one picture becomes the next: hard cuts, blurs, zooms, flashes, slides, what is carried over, how long each takes, how often it happens and what in the words sets it off"},
    "telling": {"name": "Spoken words", "asks": ("act",), "what": "what is said and how it is told: the first seconds, the parts in order, pace and pauses, and how the pictures answer the words (shown, acted out, only the speaker, only words)"},
}
SOUND = "sound"
READ = """This is one LAYER of a whole video of {seconds} s: {name}. It is {what}.
The pictures are stills of the whole video in order, each with its second. Watchers who each saw only a few stills of one stretch wrote the rows below; they make mistakes. Code measured the numbers.
WHAT CODE MEASURED
{code}
THE SPOKEN WORDS, with their seconds
{words}
THE ROWS OF THE WATCHERS
{rows}

Somebody who will never see this video has to make a new one, about something else, with the same hand in this layer. Say what they must know. Judge by the pictures and use the rows for the details; where a row is wrong, say so in "corrections".
{{"short":"this layer of this video in at most 12 words","always":["what holds all through, one plain fact each, at most 6"],"kinds":[{{"name":"a general name for one SORT of thing in this layer, never its subject","at":[[0.3,2.7]],"looks":"material, letters, colours as #RRGGBB where they matter, line, light: at most 40 words","where":"place in the picture and size as shares of its height or width","comes":"how it comes in, stands and goes, with seconds: at most 35 words","when":"what in the words or in the picture calls for it: at most 20 words","strength":"what makes it good to look at: at most 20 words"}}],"together":"what of this layer must fit to other layers, and how: at most 40 words","corrections":[{{"at":12.0,"was":"what the row says","is":"what the picture shows"}}],"unsure":["what cannot be told from stills"]}}
Every sort you can tell apart is one entry of "kinds", the most telling first, at most 9; "at" lists every stretch of seconds where it is seen."""
WHOLE = """These are stills of a whole video of {seconds} s in order, each with its second. The spoken words:
{words}
What was found about each layer:
{layers}

WHAT KIND OF VIDEO IS THIS, and what makes it good?
{{"kind":"the kind of video in at most 10 words, general, without its subject","about":"one sentence","for":"who watches it and what it wants of them, one sentence","point":"what the viewer knows or feels at the end that he did not before, one sentence","shape":[{{"from":0.0,"to":2.7,"job":"hook | claim | step | turn | proof | example | answer | call | ending","what":"at most 12 words"}}],"always":["what is on screen all or nearly all the time"],"best":[{{"from":0.0,"to":2.7,"what":"the picture a viewer would tell a friend about","device":"the general trick behind it, without this video's subject"}}],"given":["what the maker must have had before he began: filmed talk, footage, pictures ..."],"level":"what separates this from a cheap copy, at most 40 words"}}"""

# ---------- code ----------
def scenes(F, fps):
    """where the picture becomes ANOTHER picture, at once or within a second: a blur, a zoom or a fade counts like a hard cut -> [{at, from, to, hard}]"""
    A = F.astype(np.float32); n, g = len(A), max(2, round(fps * .2)); q = F.astype(np.int32) >> 5; k = q[..., 0] * 64 + q[..., 1] * 8 + q[..., 2]; H = np.stack([np.bincount(x.ravel(), minlength=512) / x.size for x in k])
    D, C = np.zeros(n), np.zeros(n); one = np.concatenate([[0], np.abs(np.diff(A, axis=0)).mean((1, 2, 3))])
    for i in range(1, n - 1): a, b = max(0, i - g), min(n - 1, i + g); D[i] = np.abs(A[b] - A[a]).mean(); C[i] = .5 * np.abs(H[b] - H[a]).sum()
    S = np.where(D > 24, D / 40 + C, 0); out, i = [], 0
    while i < n:
        if S[i] <= .75: i += 1; continue
        j = i
        while j < n and S[j] > .75: j += 1
        m = i + int(np.argmax(S[i:j]))
        if C[i:j].max() >= .3 and i / fps > .5:                                # the colours became others too: not only something large that moved
            w = one[max(0, m - g):m + g + 1]; hard = bool(w.max() > .55 * w.sum()); p = max(0, m - g) + int(w.argmax()) if hard else m
            a, b = (p, p) if hard else (max(i, m - g * 2) + g // 2, min(j, m + g * 2) - g // 2); at = round(p / fps, 2)
            if not out or at - out[-1]["at"] > .5: out.append({"at": at, "from": round(min(a, p) / fps, 2), "to": round(max(b, p) / fps, 2), "hard": hard})
        i = j
    return out
def stretches(S, moves, length):
    """[from, to, why it begins]: at every new picture; a long one is split where a movement begins"""
    E = [(0.0, "start")] + [(s["at"], "hard cut" if s["hard"] else "quick change") for s in S if s["at"] < length - .3]; out = []
    for (a, why), b in zip(E, [e[0] for e in E[1:]] + [length]):
        out.append([a, b, why]); at = a
        while b - at > LONGEST:
            fit = [m[0] for m in moves if at + 1 <= m[0] <= min(at + LONGEST, b - SHORTEST)]; to = max(fit) if fit else at + (b - at) / math.ceil((b - at) / LONGEST); to = round(to, 2); out[-1][1] = to; out.append([to, b, "a movement begins" if fit else "goes on"]); at = to
    return out
def letters(s): return re.sub(r"\W", "", str(s).lower())
def alike(a, b): a, b = letters(a), letters(b); return 0 if not a or not b else 1 if a == b else .9 if min(len(a), len(b)) >= 4 and (a in b or b in a) else difflib.SequenceMatcher(None, a, b).ratio()
def placed(rows, read):
    """the writing the watchers read, one entry for each thing, with the seconds in which Windows' reader saw it too -> [{text, from, to, job, where, look, comes, size, sure}]"""
    out = []
    for r in rows:
        for w in (r.get("text") or {}).get("writing") or []:
            if not isinstance(w, dict) or not str(w.get("text") or "").strip(): continue
            if str(w.get("job")) in ("in the scene",): continue
            hit = [o for o in read or [] if o["to"] >= r["from"] - .3 and o["from"] <= r["to"] + .3 and alike(o["text"], w["text"]) >= .62]
            a, b = (max(r["from"] - .3, min(o["from"] for o in hit)), min(r["to"] + .3, max(o["to"] for o in hit) + .2)) if hit else (r["from"], r["to"])
            old = next((o for o in reversed(out) if alike(o["text"], w["text"]) >= .8 and a - o["to"] < .6), None)
            if old: old["to"] = round(max(old["to"], b), 2); old["sure"] = old["sure"] or bool(hit)
            else: out.append({"text": str(w["text"])[:200], "from": round(a, 2), "to": round(max(b, a + .2), 2), "sure": bool(hit), **{k: str(w.get(k) or "")[:200] for k in ("job", "where", "look", "comes", "size")}})
    return sorted(out, key=lambda x: x["from"])
def sound_told(s, S, seconds):
    """the measured sound in plain sentences: nothing that only an ear could know"""
    if s.get("silent"): return ["There is no sound."]
    W_, out = s["words"], []; v, g = s.get("voice_db"), s.get("between_words_db")
    if W_: out.append(f"{len(W_)} spoken words, {len(W_) / seconds * 60:.0f} a minute.")
    if v is not None and g is not None: out.append(f"The voice is {v:.0f} dB loud, between the words it is {g:.0f} dB: " + ("something sounds under the voice nearly all the time (what it is, nobody here can hear)." if g > -45 else "it is quiet between the words."))
    P = s.get("pauses") or []; out.append(f"{len(P)} pause{'s' * (len(P) != 1)} longer than half a second" + (": " + ", ".join(f"{a:.1f}" for a, _ in P[:10]) + " s." if P else "."))
    H = [h for h in s.get("hits") or [] if not any(abs(h - w[1]) < .12 for w in W_)]
    if H: out.append(f"{len(H)} sudden louder moments that are not the beginning of a word: " + ", ".join(f"{h:.1f}" for h in H[:20]) + " s.")
    near = [x["at"] for x in S if any(abs(h - x["at"]) < .3 for h in H)]
    if S: out.append(f"At {len(near)} of the {len(S)} changes of the picture such a moment is near" + (": " + ", ".join(f"{x:.1f}" for x in near) + " s." if near else "."))
    b = s.get("beat") or {}
    out.append(f"A steady beat of about {b['per_minute']} a minute was measured." if b.get("strength", 0) > .25 else "No steady beat was measured (there may still be music)."); return out

# ---------- one video being taken apart ----------
class Stopped(Exception): pass
class Apart:
    def __init__(self, host, project, i):
        self.host, self.project, self.id, self.folder, self.guard, self.over, self.alive = host, project, i, HOME(i), threading.RLock(), threading.Event(), False; folder = self.folder
        self.d = found_in(i); own = told(project); self.d.update({k: own[k] for k in OWN if k in own}); self.d["video"] = {**(self.d.get("video") or {}), **({"title": own["title"]} if own.get("title") else {})}; self.watch = os.path.join(folder, "watch"); self.saving = 0.0
        if self.d.get("state") == "working": self.d["state"] = "stopped"; self.d["why"] = "The app was closed while it worked."
    def file(self): return film_in(self.folder)
    def save(self, now=True):
        with self.guard:
            if not now and time.time() - self.saving < 2: return
            self.saving = time.time(); os.makedirs(self.folder, exist_ok=True); safe.write_json(os.path.join(self.folder, "apart.json"), {k: v for k, v in self.d.items() if k not in OWN})
            if (own := told(self.project)).get("id") == self.id: tell_project(self.project, {**own, **{k: self.d[k] for k in OWN if k in self.d}})
    def put(self, value, *path, save=False):
        """one finding: kept, and sent to the page as it is"""
        with self.guard:
            o = self.d
            for k in path[:-1]: o = o[k] if isinstance(o, list) else o.setdefault(k, {})
            o[path[-1]] = value
        self.host.tell({"type": "apart", "name": self.project, "path": list(path), "value": value}); self.save(save)
    def step(self, i, **k): self.put({**self.d["steps"][i], **k}, "steps", i)
    def paid(self, model, x): 
        with self.guard: c = {**self.d.get("credits", {})}; c[model] = round(c.get(model, 0) + x, 1)
        self.put(c, "credits")
    # ---------- the run ----------
    def start(self):
        with self.guard:
            if self.alive: return
            self.alive = True; self.over = threading.Event(); d = self.d; d.setdefault("began", time.time()); d.pop("why", None); d.setdefault("rows", []); d.setdefault("layers", {}); d.setdefault("credits", {}); d.setdefault("took", 0)
            d["steps"] = [{"id": i, "name": n, "state": "waits", "done": 0, "of": 0} for i, n in (("code", "Code"), ("watchers", "Watchers"), ("readers", "Readers"))]
        self.at = time.time(); self.put("working", "state"); self.host.tell({"type": "apart", "name": self.project, "all": self.view()}); threading.Thread(target=self.run, daemon=True).start()
    def stop(self):
        self.over.set()
        if self.d.get("state") == "working": self.put("stopped", "state", save=True)
    def check(self):
        if self.over.is_set(): raise Stopped()
    def run(self):
        over = self.over
        try:
            self.work(); self.check(); free(self.folder, 1); self.put(False, "film")
            try: W.small_stills(self.watch)
            except OSError as e: print("take apart, small:", repr(e), flush=True)      # the next start does it
            over.is_set() or self.put("done", "state", save=True)
        except Stopped: pass
        except Exception as e:
            import traceback; print("take apart:", traceback.format_exc().encode("ascii", "backslashreplace").decode(), flush=True)
            if not over.is_set(): self.put(self.human(e), "why"); self.put("failed", "state", save=True)
        finally:
            with self.guard: self.d["took"] = round(self.d.get("took", 0) + time.time() - self.at, 1); self.alive = False
            self.put(self.d["took"], "took", save=True)
        if self.d["state"] == "done" or self.d.get("read"): self.put(False, "film"); free(self.folder)      # code has read all of it: nothing needs the film again, also not to go on
        if self.d["state"] == "done" and not over.is_set(): self.host.taken_apart(self)
    def human(self, e):
        t = str(e)
        if isinstance(e, check.Refused): return t
        if isinstance(e, subprocess.CalledProcessError): return "This file could not be read as a video."
        return "Something in the app went wrong while it looked at the video. The exact words are in its log."
    def work(self):
        d, f = self.d, self.file(); v = d["video"]; info = {**v, "fps": v["fps"] or 25.0}; fps = min(30.0, info["fps"]); L = info["seconds"]; P = {q: threading.Event() for q in ("words", "writing")}
        kept = os.path.join(self.watch, "code.json"); code = safe.read_json(kept) if d.get("code") and d["rows"] else None
        self.step(0, state="works", of=4, done=4 if code else 0)
        if not (code and "sound" in code) and not f: raise check.Refused("The video is not here any more. Give it once more.")
        def read():
            """code has heard and read everything: kept at once, before the watchers write into it, so that nothing needs the film again"""
            if "sound" in code and "writing" in code: safe.write_json(kept, code); self.d["read"] = True
        if not code:
            safe_heavy = safe.heavy("taking a video apart"); os.makedirs(self.watch, exist_ok=True)
            with safe_heavy: W.keep_stills(f, info, self.watch); self.check(); F = W.small_frames(f, info, fps)
            W.still.many.pop(self.watch, None); n = max(6, min(40, round(L / 1.5))); self.put([round((i + .5) * L / n, 2) for i in range(n)], "strip"); self.step(0, done=1); self.check()
            S = scenes(F, fps); hard, part, _ = W.changes(F, fps); moves = W.bursts(part, fps, hard); every = max(1, int(fps / 5)); L = min(L, len(F) / fps)
            code = {"video": f, "info": info, "scenes": S, "cuts": [s["at"] for s in S if s["hard"]], "movements": moves, "activity": [round(float(x), 4) for x in part[::every]], "activity_every": every / fps, "colours": W.colours(F, 8), "light": round(float(F.mean() / 255), 2), "grounds": W.grounds(F, fps)}
            G = F.astype(np.float32).mean(3); rows = []
            for k, (a, b, why) in enumerate(stretches(S, moves, L)):
                i, j = int(a * fps + .5), max(int(a * fps + .5) + 2, int(b * fps + .5)); own = part[i + 1:j]; x = np.abs(np.diff(F[i:j].astype(np.int16), axis=0)).mean((0, 3)) if j - i > 1 else np.zeros(F.shape[1:3])
                rows.append({"n": k + 1, "from": round(a, 2), "to": round(b, 2), "begins": why, "moving": round(float(own.mean()), 3) if len(own) else 0, "moves_where": W.where(x), "camera": W.camera(G[i:j], fps), "colours": W.colours(F[i:j]), "light": round(float(F[i:j].mean() / 255), 2)})
            code["stretches"] = rows; self.put({k: code[k] for k in ("scenes", "movements", "activity", "activity_every", "colours", "light")}, "code"); self.put([{k: r[k] for k in ("n", "from", "to", "begins", "colours")} for r in rows], "rows"); self.step(0, done=2)
        for m in ("scipy.linalg", "measure", "faster_whisper", "find"):        # loaded here, one after the other: two threads that load them at once block each other
            try: __import__(m)
            except Exception as e: print("take apart:", m, repr(e), flush=True)
        one = threading.Lock(); R = code["stretches"]; hands = ThreadPoolExecutor(3)
        def writing():
            if "writing" not in code:
                try:
                    w = read_writing(self.watch, info, self.over); self.check()
                    with one: code["writing"] = w; read()
                finally: P["writing"].set()
                self.put(code["writing"], "code", "read"); self.step(0, done=self.d["steps"][0]["done"] + 1)
            P["writing"].set()
        def hearing():
            if "sound" not in code:
                try:
                    try: s = W.hearing(f, self.watch) if info.get("has_sound") else {"silent": True, "words": [], "db": []}
                    except (OSError, ValueError, RuntimeError) as e: print("take apart, hearing:", repr(e), flush=True); s = {"silent": True, "words": [], "db": [], "lost": True}
                    with one: code["sound"] = s; read()
                finally: P["words"].set()
                self.put({**{k: s.get(k) for k in ("words", "hits", "pauses", "silent", "lost")}, "db": s["db"][::2], "every": .1, "told": sound_told(s, code["scenes"], L) if not s.get("lost") else ["The sound could not be measured."]}, "code", "sound"); self.step(0, done=self.d["steps"][0]["done"] + 1)
            P["words"].set()
        side = [hands.submit(writing), hands.submit(hearing)]
        try: self.watchers(code, R, P)
        finally:
            for x in side: x.result()
            hands.shutdown()
    def watchers(self, code, R, P):
        rows = self.d["rows"]; jobs = [(q, k) for k in range(len(R)) for q in W.QUESTIONS if not (q == "join" and R[k]["begins"] not in ("hard cut", "quick change")) and rows[k].get(q) is None]
        every = sum(1 for k in range(len(R)) for q in W.QUESTIONS if not (q == "join" and R[k]["begins"] not in ("hard cut", "quick change"))); had = every - len(jobs); self.step(1, state="works", of=every, done=had); left = {q: sum(j[0] == q for j in jobs) for q in W.QUESTIONS}; ready = {q: threading.Event() for q in W.QUESTIONS}
        for q in left: left[q] or ready[q].set()
        def words_in(k): W_ = (code.get("sound") or {}).get("words") or []; r = R[k]; return " ".join(w[0] for w in W_ if r["from"] - .05 <= w[1] < r["to"] - .05)
        def finish():
            """what the later questions and the readers need of the words and the writing, when both are there"""
            P["words"].wait(); P["writing"].wait()
            for k, r in enumerate(R): r["words"] = words_in(k); r["writing"] = [t for t in code.get("writing") or [] if t["from"] < r["to"] and t["to"] >= r["from"] - .01]
        groups = [G for a in range(0, len(R), TOGETHER) if (G := [k for k in range(a, min(len(R), a + TOGETHER)) if any(j[1] == k for j in jobs)])]
        def one(G):
            """one watcher looks at a few neighbouring stretches at once and answers every question about each"""
            mine = [(q, k) for q, k in jobs if k in G]
            try:
                self.check(); finish(); self.check(); T = [round(max(0, x), 2) for k in G for r in [R[k]] for x in (r["from"] - .2, r["from"] + .04, r["from"] + (r["to"] - r["from"]) * .35, r["from"] + (r["to"] - r["from"]) * .65, r["to"] - .12)]
                told = "\n".join(f"ROW {n}: {R[k]['from']} to {R[k]['to']} s. Spoken: \"{R[k]['words'] or '(nothing)'}\". A reading program saw (it makes mistakes): {json.dumps([w['text'] for w in R[k]['writing']][:8], ensure_ascii=False)}. Code measured: {moved(code, R[k])}" for n, k in enumerate(G, 1)); before = " ".join(words_in(x) for x in range(max(0, G[0] - 2), G[0]))
                a = self.ask(WATCHER, [W.sheet(self.watch, T, across=5, wide=1560, high=1500)], EYES.format(rows=told, before=before or "(nothing)"), "eyes") or {}
                for q, k in mine: x = a.get(str(G.index(k) + 1)); x = x.get(q) if isinstance(x, dict) else None; self.check(); self.put(({} if q == "act" and not R[k]["words"] else x) if isinstance(x, dict) or q == "act" and not R[k]["words"] else {"missing": True}, "rows", k, q)
            finally:
                with self.guard:
                    for q, _ in mine: left[q] -= 1
                    n = every - sum(left.values())
                [ready[q].set() for q in left if left[q] <= 0]
            self.step(1, done=n, state="done" if n >= every else "works")
        def layer(i):
            for q in LAYERS[i]["asks"]: ready[q].wait()
            finish(); self.check()
            if i == "text": self.put(placed(self.d["rows"], code.get("writing")), "code", "text")
            if not self.d["layers"].get(i): self.read_layer(i, code)
            with self.guard: n = len(self.d["layers"])
            self.step(2, done=n)
        pics = threading.Lock()
        self.step(2, state="works", of=len(LAYERS) + 1, done=len(self.d["layers"]))
        self.sheets = None; self.pics = pics
        with ThreadPoolExecutor(WATCHERS) as H, ThreadPoolExecutor(SONNETS) as N:
            A = [H.submit(one, G) for G in groups]; B = [N.submit(layer, i) for i in LAYERS]; wrong = []
            for x in A + B:
                try: x.result()
                except Exception as e: wrong.append(e); isinstance(e, Stopped) or self.over.is_set() or self.over_by(e)
        self.step(0, state="done", done=4); safe.write_json(os.path.join(self.watch, "code.json"), code)
        if wrong: raise next((e for e in wrong if not isinstance(e, Stopped)), wrong[0])
        self.check()
        if not self.d.get("whole"):
            a = self.ask("sonnet", self.pictures(R), WHOLE.format(seconds=code["info"]["seconds"], words=spoken(code) or "(nobody speaks)", layers="\n".join(f"{LAYERS[i]['name']}: {json.dumps(x, ensure_ascii=False)}" for i, x in self.d["layers"].items())), "whole"); self.check(); self.put(a or {"missing": True}, "whole")
        self.step(2, state="done", done=len(LAYERS) + 1); safe.write_text(os.path.join(self.watch, "found.md"), self.found())
    def over_by(self, e): pass
    def pictures(self, R):
        with self.pics:
            if self.sheets is None:
                P = [(r["n"], round(r["from"] + (r["to"] - r["from"]) * q, 2)) for r in R for q in ((.55,) if r["to"] - r["from"] < 1.6 else (.3, .8))]; many = 16; self.sheets = [W.sheet(self.watch, [t for _, t in P[i:i + many]], wide=1560, high=1400) for i in range(0, len(P), many)][:8]
            return self.sheets
    def read_layer(self, i, code):
        L = LAYERS[i]; self.host.tell({"type": "apart", "name": self.project, "reads": i})
        a = self.ask("sonnet", self.pictures(code["stretches"]), READ.format(seconds=code["info"]["seconds"], name=L["name"], what=L["what"], code=self.measured(i, code), words=spoken(code) or "(nobody speaks)", rows=self.rows_of(i)), f"reader {i}"); self.check(); self.put(a or {"missing": True}, "layers", i)
    def ask(self, model, pics, text, role):
        """one answer in JSON, asked for twice at most -> dict or None"""
        for n in range(2):
            self.check()
            if os.environ.get("FLOW_STAND_IN"): return stand_in(role)
            f = os.path.join(self.watch, "ledger.jsonl"); t = W.ask(model, pics, text, self.watch, role, tries=1, timeout=300); worth = last_worth(f, role)
            if worth: self.paid(model, worth * 1000); diary.note("flow build", role=role, model=model, worth=round(worth, 6), tokens={})
            a = W.json_in(t)
            if a is not None: return a
        if not t and not getattr(self, "said", False): self.said = True; self.put("A model did not answer. Is this PC signed in to Claude Code?", "why")
        return None
    # ---------- what was found, in words: for the readers, the chat and the skills ----------
    def measured(self, i, code):
        s, c = code["scenes"], code
        if i == "joins": return f"{len(s)} times the picture becomes another one, {sum(x['hard'] for x in s)} of them hard cuts: " + ", ".join(f"{x['at']} s ({'at once' if x['hard'] else f'''within {max(.1, x['to'] - x['from']):.1f} s'''})" for x in s) + f". A picture stands {np.median(np.diff([0] + [x['at'] for x in s] + [c['info']['seconds']])):.1f} s as a rule."
        if i == "movement": T = [b - a for a, b, _ in c["movements"] if b - a < 3]; return f"{len(c['movements'])} movements" + (f", one lasts {np.median(T):.1f} s as a rule" if T else "") + ": " + ", ".join(f"{a}-{b}" for a, b, _ in c["movements"][:60]) + " s"
        if i == "text": return "Windows' own reader saw (it makes mistakes; h = height of the line as a share of the picture): " + "; ".join(f"\"{t['text']}\" {t['from']:.1f}-{t['to']:.1f} s, h {t['h']}, middle x {t['x']} y {t['y']}" for t in (c.get("writing") or [])[:120])
        if i == "telling": return " ".join(sound_told(c["sound"], s, c["info"]["seconds"]))
        return "colours over all " + ", ".join(f"{h} {int(p * 100)}%" for h, p in c["colours"]) + f"; light {c['light']} of 1; the ground behind everything changes: " + ("; ".join(f"{g['at']} s {g['from']} to {g['to']}" for g in c["grounds"][:30]) or "never")
    def rows_of(self, i, a=None, b=None):
        out = []
        for r in self.d["rows"]:
            if a is not None and (r["to"] <= a or r["from"] >= b): continue
            for q in LAYERS[i]["asks"]:
                if r.get(q) and not r[q].get("missing"): out.append(f"{r['from']}-{r['to']} s: " + line_of(q, r[q]))
        return "\n".join(out) or "(nothing)"
    def found(self, layer=None, a=None, b=None):
        """everything about one layer (or all) in one place: the reader's words, code's numbers, every row"""
        code = safe.read_json(os.path.join(self.watch, "code.json"), {}) or {}; o = []
        if not layer or layer == "?": w = self.d.get("whole") or {}; v = self.d["video"]; o.append(f"# THE VIDEO: {v['seconds']} s, {v['width']}x{v['height']}, {v['fps']} pictures a second\n" + "\n".join(f"{k}: {json.dumps(x, ensure_ascii=False)}" for k, x in w.items()) + "\n\n## The spoken words\n" + (spoken(code) if code.get("sound") else ""))
        for i in [layer] if layer in LAYERS else LAYERS if not layer else []:
            x = self.d["layers"].get(i) or {}; o.append(f"# {LAYERS[i]['name'].upper()}\nMEASURED: {self.measured(i, code) if code.get('sound') else ''}\nOVER THE WHOLE VIDEO (a reader who saw all stills):\n" + "\n".join(f"{k}: {json.dumps(y, ensure_ascii=False)}" for k, y in x.items()) + "\nMOMENT BY MOMENT (watchers who saw a few stills each; the reader's corrections go before them):\n" + self.rows_of(i, a, b))
        if layer in (None, "", SOUND): o.append("# SOUND, only measured, nobody heard it\n" + "\n".join((self.d.get("code", {}).get("sound") or {}).get("told") or []))
        return "\n\n".join(o)
    def still(self, t, wide=0):
        with self.guard: im = W.still(self.watch, max(0, t))
        if 40 <= wide < im.width: im = im.resize((wide, round(im.height * wide / im.width)))
        import io; b = io.BytesIO(); im.save(b, "JPEG", quality=82); return b.getvalue()
    def short(self):
        """what the whole video is, its words, and how much was found in each layer: the first thing the one who makes a workflow reads"""
        return self.found("?") .strip() + "\n\n# WHAT ELSE WAS FOUND\n" + "\n".join(f"- {i} ({LAYERS[i]['name']}): {len(self.rows_of(i)) // 1000 + 1},000 letters; {LAYERS[i]['what'][:200]}" for i in LAYERS) + f"\n- {SOUND}: measured, nobody heard it"
    def pictures_at(self, at):
        import io
        with self.guard: s = W.sheet(self.watch, at, wide=1560, high=1500)
        b = io.BytesIO(); s.save(b, "JPEG", quality=86); return b.getvalue()
    def closer(self, at, question):
        """one more look, by a watcher: a question of the one who makes the workflow"""
        with self.guard: s = W.sheet(self.watch, at)
        t = "(stand-in)" if os.environ.get("FLOW_STAND_IN") else W.ask(WATCHER, [s], f"Stills of a finished video at the seconds {', '.join(f'{x:.2f}' for x in at)}, in this order. Answer only from what you see, in at most 120 words, and say what you cannot tell.\n\n{question}", self.watch, "closer", tries=1, timeout=300); worth = last_worth(os.path.join(self.watch, "ledger.jsonl"), "closer"); worth and self.paid(WATCHER, worth * 1000); return t or "The watcher gave no answer."
    def view(self): return {**self.d, "project": self.project, "film": bool(self.file())}

JOIN = lambda r, c: f"""Four stills around second {r['from']} of a video, in order: before the change, as it begins, in the middle of it, after it. HOW DOES ONE PICTURE BECOME THE NEXT?
{{"join":"one of: {W._closed(W.JOINS)}","how":"what happens on the way, at most 14 words: what blurs, grows, slides, darkens, and which way","before":"at most 8 words","after":"at most 8 words","stays":"what is still there afterwards, or empty","carried":"one thing that goes over from one picture into the next, or empty","contrast":"what is suddenly different, at most 10 words"}}"""
EYES = f"""Stills of a video, five for each ROW; a row is one stretch of it, in order. The first still of a row lies just BEFORE the stretch begins, the other four lie in it, first to last. Every still has its second above it.
{{rows}}
Spoken before the first row: "{{before}}"

Look at each row by itself, compare its stills with each other, and answer all five questions about it. Only what you see. Short: plain names, no sentences.
Answer with one JSON object, a key for each row ("1", "2" ...):
{{{{"1":{{{{
"made":{{{{"layers":[{{{{"what":"plain name, at most 8 words","kind":"{W._closed(W.KINDS)}","where":"e.g. whole picture, left third","size":"share of the picture's height","look":"material, colour, line, light: at most 12 words","there":"filmed there | put in behind the person | laid on top | drawn"}}}}],"shot":"{W._closed(W.SHOTS)}","style":"at most 10 words","full":"empty | airy | full | crowded"}}}},
"text":{{{{"writing":[{{{{"text":"exact words","job":"subtitle | big word | title | label | number | list | in the scene | mark","where":"...","size":"share of the picture's height of one line","look":"letters, colour, box or outline","set":"one line | lines of the same width | lines of different sizes | left | centred","stressed":"the word that looks different and how, or empty","comes":"{W._closed(W.WAYS)}","said":"same words as spoken | shorter | other words | not spoken"}}}}]}}}},
"move":{{{{"camera":"{W._closed(W.CAMERA)}","things":[{{{{"what":"plain name","does":"at most 10 words","way":"{W._closed(W.WAYS)}","from_s":0.0,"to_s":0.0}}}}],"end_state":"what stands there at the end, at most 12 words","order":"what comes first, then what, at most 15 words"}}}},
"join":{{{{"join":"{W._closed(W.JOINS)}","how":"what happens between the first still and the second, at most 12 words","before":"at most 6 words","after":"at most 6 words","stays":"or empty","carried":"one thing that goes over into the next picture, or empty","contrast":"at most 8 words"}}}},
"act":{{{{"answer":"{W._closed(W.ANSWERS)}","word":"the spoken words the picture answers, or empty","shows":"what one sees for it, at most 12 words","why":"what the picture adds to the words, at most 12 words, or empty"}}}}
}}}}}}}}
"layers" from the back to the front, at most 6. Nothing written: "writing":[]. Nothing changes: "things":[]."""
def moved(code, r):
    c = r["camera"]; m = [m for m in code["movements"] if m[0] < r["to"] and m[1] > r["from"]]
    return f"most change {r['moves_where']}; movement at " + (", ".join(f"{max(a, r['from']):.1f}-{min(b, r['to']):.1f} s" for a, b, _ in m[:5]) or "no moment") + (f"; the picture as a whole: {c['move']}, about {c['speed'] * 100:.0f}% a second" if c["speed"] else "")
def spoken(code): return W.spoken_lines(code) if (code.get("sound") or {}).get("words") else ""
def line_of(q, x):
    g = lambda *K: "; ".join(str(x[k]) for k in K if x.get(k)); L = lambda k: [i for i in x.get(k) or [] if isinstance(i, dict)]; j = lambda i, *K: "; ".join(str(i[k]) for k in K if i.get(k) not in (None, ""))
    if q == "made": return " / ".join(f"{i.get('what')} [{j(i, 'kind', 'where', 'size', 'look', 'there')}]" for i in L("layers")) + f". {g('shot', 'full', 'style', 'sizes')}"
    if q == "text": return " / ".join(f"\"{i.get('text')}\" [{j(i, 'job', 'where', 'size', 'look', 'set', 'stressed', 'comes', 'said')}]" for i in L("writing")) or "no writing"
    if q == "move": return f"camera {x.get('camera')}; " + " / ".join(f"{i.get('what')}: {i.get('does')} ({i.get('way')}, {i.get('from_s')}-{i.get('to_s')} s)" for i in L("things")) + f"; {g('order')}; ends with {x.get('end_state')}"
    if q == "join": return g("join", "how") + f"; {x.get('before')} -> {x.get('after')}; " + "; ".join(f"{k} {x[k]}" for k in ("stays", "carried", "contrast") if x.get(k))
    return g("answer", "word", "shows", "why") or "nobody speaks here"
def last_worth(f, role):
    try:
        with open(f, encoding="utf-8") as h: L = h.read().splitlines()
        return next((json.loads(l)["dollars"] for l in reversed(L) if json.loads(l)["role"] == role), 0)
    except (OSError, ValueError, KeyError): return 0
def read_writing(folder, info, over, every=.25):
    """all writing by Windows' own reader, four times a second; one line that grows or is misread now and then stays one entry -> [{text, from, to, h, x, y}]"""
    try: import find; find._ocr_engine()
    except Exception: return []
    def one(t):
        if over.is_set(): return t, []
        im = W.still(folder, t); w, h = im.size
        try: return float(t), [{"text": l["text"], "h": l["h"] / h, "x": (l["box"][0] + l["box"][2]) / 2 / w, "y": (l["box"][1] + l["box"][3]) / 2 / h} for l in find.ocr(im) if len(re.sub(r"\W", "", l["text"])) > 1]
        except Exception: return float(t), []
    with ThreadPoolExecutor(3) as pool: seen = list(pool.map(one, np.arange(0, info["seconds"] - .05, every)))
    out = []
    for t, L in seen:
        for l in L:
            old = next((o for o in out if t - o["to"] <= every * 3.1 and abs(o["y"] - l["y"]) < .08 and alike(o["text"], l["text"]) >= .6), None)
            if old:
                old["to"] = t; old["h"] = max(old["h"], l["h"])
                if len(letters(l["text"])) > len(letters(old["text"])): old.update(text=l["text"], x=l["x"], y=l["y"])
            else: out.append({"text": l["text"], "from": t, "to": t, "h": l["h"], "x": l["x"], "y": l["y"]})
    return [{**o, **{k: round(float(o[k]), 3) for k in "hxy"}} for o in out]
def stand_in(role):
    """for the free checks: the form of an answer, no model"""
    if role == "eyes": return {str(n): {q: stand_in(q) for q in ("made", "text", "move", "join", "act")} for n in range(1, TOGETHER + 1)}
    if role == "made": return {"layers": [{"what": "a ground", "kind": "plain ground", "where": "whole picture", "size": "1", "look": "flat"}, {"what": "a word", "kind": "words", "where": "middle", "size": "0.2", "look": "white"}], "shot": "wide", "style": "flat", "full": "half full"}
    if role == "text": return {"writing": [{"text": "HELLO", "job": "big word", "where": "middle", "size": "0.2", "look": "white capitals", "comes": "grows", "said": "same words"}]}
    if role == "move": return {"camera": "still", "things": [{"what": "a word", "does": "grows", "way": "grows", "from_s": 0, "to_s": .5}], "end_state": "a word stands", "order": "the word"}
    if role == "join": return {"join": "hard cut", "how": "at once", "before": "a word", "after": "a ground", "contrast": "dark to light"}
    if role == "act": return {"answer": "only the words themselves", "word": "hello", "shows": "the word"}
    if role == "whole": return {"kind": "Words on a plain ground", "about": "A stand-in.", "shape": [{"from": 0, "to": 1, "job": "hook", "what": "a word"}], "best": [], "given": [], "always": ["a ground"]}
    return {"short": "a stand-in", "always": ["it holds"], "kinds": [{"name": "Big word", "at": [[0, 1]], "looks": "white", "where": "middle", "comes": "grows", "when": "a word is said"}], "corrections": [], "unsure": []}

# ---------- all of them ----------
class Aparts:
    """the video of each project. host: tell(event), taken_apart(an Apart that is done)"""
    def __init__(self, host): self.host, self.open, self.guard = host, {}, threading.RLock()
    def of(self, project):
        """what was found in the video the project was made from; None when it was given none, or when he cleared it"""
        if not project: return None
        with self.guard:
            a = self.open.get(project)
            if a and a.alive: return a
            i = str(told(project).get("id") or "")
            if a and a.id == i and os.path.isfile(HOME(i, "apart.json")): return a
            self.open.pop(project, None)
            if not re.fullmatch(r"\w+", i) or not found_in(i): return None
            a = self.open[project] = Apart(self.host, project, i); return a
    def let_go(self, project):
        """nothing of a project (None: of all) is held any more: its folder is about to lie elsewhere"""
        with self.guard:
            L = [p for p in self.open if project in (None, p)]
            if any(self.open[p].alive for p in L): raise check.Refused("A video is being taken apart. Wait until it is done, or press Stop.")
            for p in L: self.open.pop(p)
    def at_work(self, i, but=None): return next((a.project for a in self.open.values() if a.id == i and a.alive and a is not but), "")
    def go(self, a):
        with self.guard:
            if (p := self.at_work(a.id, a)): raise check.Refused(f"This video is being taken apart in {p} at this moment.")
            a.start()
    def kept(self):
        """what the app's memory holds of finished videos -> [{title, size}]"""
        import library
        return [{"title": (found_in(os.path.basename(d)).get("video") or {}).get("title") or "", "size": library.size(d)} for d in sorted(glob.glob(HOME("*")), key=os.path.getmtime, reverse=True)]
    def clear(self):
        with self.guard:
            self.let_go(None); L = glob.glob(HOME("*"))
            for d in L: W.still.many.pop(os.path.join(d, "watch"), None); shutil.rmtree(d, ignore_errors=True)
            return len(L)
    def receive(self, project, name, length, read):
        """a copy of the video, piece by piece from the page into the app's memory; the taking apart begins at once. A film that was taken apart before is known by its content: nothing is looked at and paid again"""
        end = name.rsplit(".", 1)[-1].lower() if "." in name else ""
        if end not in FILMS: raise check.Refused("This is not a video. Give an mp4, mov, mkv, webm, avi or m4v.")
        if (b := self.open.get(project)) and b.alive: raise check.Refused("A video is being taken apart already. Stop it first.")
        d = HOME("arriving " + uuid.uuid4().hex[:8]); os.makedirs(d); f = os.path.join(d, "video." + end); h_ = hashlib.sha256()
        try:
            with open(f, "wb") as h:
                while length > 0:
                    b = read(min(length, 1 << 20))
                    if not b: raise OSError("the file did not come through completely")
                    h.write(b); h_.update(b); length -= len(b)
            try: info = W.probe(f)
            except (subprocess.CalledProcessError, StopIteration, ValueError, KeyError): raise check.Refused("This file could not be read as a video.")
            if info["seconds"] > 15 * 60: raise check.Refused("This video is longer than 15 minutes. Give a shorter one for now.")
            if info["seconds"] < 1.5: raise check.Refused("This video is too short to take apart.")
            i = h_.hexdigest()[:16]; title = os.path.splitext(os.path.basename(name))[0][:80]
            with self.guard:
                if (p := self.at_work(i)): raise check.Refused(f"This video is being taken apart in {p} at this moment.")
                before = str(told(project).get("id") or ""); had = found_in(i); known = had.get("state") == "done" and os.path.isdir(HOME(i, "watch", "stills"))
                for p in [p for p, a in self.open.items() if a.id == i or p == project]: self.open.pop(p)
                if not known:
                    os.makedirs(HOME(i), exist_ok=True)
                    if not had.get("read"): free(HOME(i)); shutil.move(f, HOME(i))
                    safe.write_json(HOME(i, "apart.json"), {**had, "id": i, "video": {**info, "title": title}, "state": had.get("state") or "new"})
                tell_project(project, {"id": i, "title": title, "seconds": info["seconds"], "given": time.time()}); a = self.open[project] = Apart(self.host, project, i)
                if before != i and re.fullmatch(r"\w+", before) and not self.at_work(before): free(HOME(before), 2)      # one he never finished: its copy goes too
        finally: shutil.rmtree(d, ignore_errors=True)
        if known: self.host.tell({"type": "apart", "name": project, "all": a.view()}); threading.Thread(target=self.host.taken_apart, args=(a,), daemon=True).start()
        else: a.start()
        return a

# ---------- from before 29 December 2026, evening: the video and all its pictures lay in the project (or, older, whole in the app's memory) ----------
def keep_film(f, title):
    """a film that may be the only one there is, is never lost: the same film lies among his finished videos (places.DATA, References), or it is laid there -> where"""
    top = os.path.join(places.DATA, "References"); n, own = os.path.getsize(f), print_of(f)
    for p, _, F in os.walk(top):
        for x in F:
            if os.path.getsize(q := os.path.join(p, x)) == n and print_of(q) == own: return q
    os.makedirs(top, exist_ok=True); base = " ".join(re.sub(r"[^\w \-().&,']+", " ", str(title)).split())[:80].strip(" .") or "Video"; base = f"_{base}" if safe.device(base) else base; end, k = os.path.splitext(f)[1], 2; to = os.path.join(top, base + end)
    while os.path.exists(to): to = os.path.join(top, f"{base} {k}{end}"); k += 1
    shutil.copy2(f, to)
    if print_of(to) != own: raise OSError(f"{to} is not the same film")
    return to
def from_before(d, project=None, shown=True):
    """one such folder: what was found goes into the memory, the copy of the film goes, the project keeps its name -> what was done, in words"""
    a = safe.read_json(os.path.join(d, "apart.json"), {}) or {}; title = (a.get("video") or {}).get("title") or os.path.basename(d); f = film_in(d); i = print_of(f) if f else re.sub(r"\W", "", str(a.get("id") or "")) or uuid.uuid4().hex[:16]; lies = keep_film(f, title) if f else ""; new = not found_in(i)
    if os.path.normcase(os.path.abspath(d)) == os.path.normcase(HOME(i)): safe.write_json(HOME(i, "apart.json"), {k: v for k, v in a.items() if k not in (*OWN, "project", "chosen", "file")})
    elif new:
        os.makedirs(HOME(i), exist_ok=True)
        for x in ("watch", *([os.path.basename(f)] if f and a.get("state") != "done" else [])):
            if os.path.exists(os.path.join(d, x)): shutil.move(os.path.join(d, x), HOME(i, x))
        safe.write_json(HOME(i, "apart.json"), {**{k: v for k, v in a.items() if k not in (*OWN, "project", "chosen", "file")}, "id": i})
    if project and shown:
        tell_project(project, {"id": i, "title": title, "seconds": (a.get("video") or {}).get("seconds"), **{k: a[k] for k in OWN if k in a}})
        if a.get("made"):
            import flow_skill as FS
            with FS._locked(project):
                q = FS.read(project)
                if q["trusted"] and q["agents"] and not q.get("made_from"): q["made_from"] = title; FS.write(project, q)
    if os.path.normcase(os.path.abspath(d)) != os.path.normcase(HOME(i)): shutil.rmtree(d)
    return f"\"{title}\" was taken apart, so its copy is gone" + (f"; the film lies at {lies}" if lies else "")
def bring(project=None):
    """what lies there from before, of one project or of all -> [what was done]. Done once, then there is nothing"""
    did = []; P = [project] if project else places.projects(); L = []
    for p in P:
        F = [os.path.dirname(f) for f in glob.glob(os.path.join(glob.escape(places.project(p, places.REFERENCES)), "*", "apart.json"))]; when = lambda d: (q := safe.read_json(os.path.join(d, "apart.json"), {}) or {}).get("chosen") or q.get("given") or 0; F.sort(key=when, reverse=True); L += [(d, p, not k and not told(p)) for k, d in enumerate(F)]
    if not project:
        for d in glob.glob(HOME("*")):
            a = safe.read_json(os.path.join(d, "apart.json"), {}) or {}
            if "project" in a: p = next((p for p in P if p.lower() == str(a["project"]).lower()), None); L.append((d, p, bool(p) and not told(p) and not any(x[1] == p for x in L)))
    for d, p, shown in L:
        try: did.append(from_before(d, p, shown))
        except (OSError, ValueError) as e: print("taken apart, from before:", repr(e), flush=True)      # it stays as it is, the next start tries again
    for p in P:
        try: os.rmdir(places.project(p, places.REFERENCES))
        except OSError: pass
    threading.Thread(target=tidy, daemon=True).start(); return did
