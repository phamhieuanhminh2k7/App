# The general creator of skills (contract: skills/README.md). From finished videos (the reader's style), examples made in the app
# (project + session) and the owner's own words, it writes ONE .skill file: no Python per skill.
#   python tools/skill_create.py <name> --about "..." [--video <file or style folder>]... [--example <video folder>]... [--words "..."] [--title "..."]
#        without --go: the plan and the expected cost, nothing paid.   --go: do it (goes on from where it stopped).   --stop: ask it to stop.
# Steps: gather (code) -> take_apart (Opus, once) -> test (code: each example's own beats expanded with the pieces against the accepted
# video; what differs goes back to Opus at most twice) -> who (the edit list written again by cheaper models on the examples, scored by
# code; `find` against the accepted boxes) -> save (the file, the queue, a short report). Every change: create.json and one JSON line.
import os, sys, re, json, time, glob, shutil, argparse, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
sys.stdout.reconfigure(encoding="utf-8")
import skills as S, formats as F, safe
PASS = 8.5                                                           # the test passes when an example rebuilt from its beats scores this of 10

class Stopped(Exception): pass
class Job:
    def __init__(self, name):
        self.name = name; self.lock = safe.Lock(os.path.join(S.LOCKS, f"create_{name}.lock"), f"creation of {name}")
        if not self.lock.take(): print(json.dumps({"name": name, "state": "working", "note": "this skill is being made already (another creator runs)"}), flush=True); raise SystemExit(0)
        self.st = S.status(name); self.args = safe.read_json(F.home(name, "create", "args.json"))
        if not self.st or not self.args: self.lock.free(); raise SystemExit(f"no plan for '{name}': run without --go first")
        self.st["pid"] = os.getpid()
    def tell(self):
        self.st["updated"] = S.now(); self.st["cost"] = round(sum(s.get("cost", 0) for s in self.st["steps"]), 4)
        e = self.st.get("estimate") or {}
        if "so_far" in e: e["so_far"] = self.st["cost"]; e["to_come"] = round(sum((s.get("may_cost") or [0, 0])[0] / 2 + (s.get("may_cost") or [0, 0])[1] / 2 for s in self.st["steps"] if s["state"] in ("waiting", "working")), 2)
        F.write(self.name, "create.json", self.st); print(json.dumps(self.st, ensure_ascii=False), flush=True)
    def step(self, sid): return next(s for s in self.st["steps"] if s["id"] == sid)
    def set(self, sid, **k): self.step(sid).update(k); self.tell()
    def stop_asked(self):
        f = F.home(self.name, "create", "stop.json")
        if os.path.isfile(f):
            try: os.remove(f)
            except OSError: pass
            return True
        return False
    def keep(self, sid, data): F.write(self.name, f"create/{sid}.json", data)
    def kept(self, sid): return F.read(self.name, f"create/{sid}.json")

# ---------- gather (code) ----------
COPY = ("project.json", "measured.json", "input.md", "notes.json", "media.json", "session.jsonl", "cost.json", "where.json", "cutlist.json")
def pl(n, w): return f"{n} {w}" + ("" if n == 1 else "s")
def fingerprint(d):
    p = os.path.join(d, "project.json"); import hashlib
    try: P = json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError): return {}
    return {"seconds": round(F.tnum(P.get("end")), 2), "items": sum(len(t["items"]) for t in P.get("tracks", [])), "hash": hashlib.sha1(open(p, "rb").read()).hexdigest()[:12]}
def media_from_project(P):
    out = []
    for r in (P.get("resources") or {}).values():
        f = r.get("file") or ""
        if ":" in f and not re.match(r"^[A-Za-z]:[\\/]", f):
            k, rest = f.split(":", 1); f = os.path.join((P.get("folders") or {}).get(k, ""), rest)
        if f: out.append(f.replace("\\", "/"))
    return out
def gather(job):
    a = job.args; name = job.name; out = {"examples": [], "style": None, "rules": [], "notes": []}
    for k, e in enumerate(a["examples"], 1):
        e = os.path.abspath(e); n = str(k); d = F.home(name, "examples", n); os.makedirs(d, exist_ok=True)
        if not os.path.isfile(os.path.join(e, "project.json")): out["notes"].append(f"example {e}: no project.json, left out"); continue
        for f in COPY:
            if os.path.isfile(os.path.join(e, f)): shutil.copyfile(os.path.join(e, f), os.path.join(d, f))
        P = json.load(open(os.path.join(d, "project.json"), encoding="utf-8"))
        if not os.path.isfile(os.path.join(d, "media.json")): F.write(name, f"examples/{n}/media.json", media_from_project(P))
        if not os.path.isfile(os.path.join(d, "input.md")): F.write(name, f"examples/{n}/input.md", f"# {P.get('title', 'example ' + n)}\n(no input written down)\n")
        w = F.read(name, f"examples/{n}/where.json") or {}
        x = {"name": n, "path": (w.get("project") or e).replace("\\", "/"), **fingerprint(d), "media": F.read(name, f"examples/{n}/media.json") or [], "input": F.read(name, f"examples/{n}/input.md") or ""}
        c = F.read(name, f"examples/{n}/cost.json") if os.path.isfile(os.path.join(d, "cost.json")) else None
        if c and c.get("flagship"): x["flagship_cost"] = c["flagship"]
        out["examples"].append(x)
    for v in a["videos"]:
        if S._style_folder(v): sty = v
        else:
            sty = os.path.join(APP, "cache", "reader", "style", name)
            if not os.path.isfile(os.path.join(sty, "style.json")):
                job.set("gather", note="the reader crew watches the finished videos")
                S._guard()
                r = subprocess.run([sys.executable, os.path.join(HERE, "reader_run.py"), "|".join(x for x in a["videos"] if not S._style_folder(x)), "--title", name, "--work", sty], cwd=APP, capture_output=True, text=True, encoding="utf-8", errors="replace")
                paid = reader_paid(r.stdout)                                            # the reader's crew pays in its own process: its dollars are booked here (step cost, the cap, the measured table)
                if paid: out["reader_cost"] = round(out.get("reader_cost", 0.0) + paid, 4); S.book(f"skill {name}: reader", paid, model="crew"); S.BUDGET["spent"] += paid; S.measured_cost("reader", "crew", paid / max(1, len([x for x in a["videos"] if not S._style_folder(x)])))
                if not os.path.isfile(os.path.join(sty, "style.json")): out["notes"].append("the reader could not read the videos: " + (r.stdout + r.stderr)[-300:]); continue
        s = json.load(open(os.path.join(sty, "style.json"), encoding="utf-8")); os.makedirs(F.home(name, "reader"), exist_ok=True)
        for f in ("style.json", "style.md", "workflow.json"):
            if os.path.isfile(os.path.join(sty, f)): shutil.copyfile(os.path.join(sty, f), F.home(name, "reader", f))
        out["style"] = {"summary": s.get("summary", ""), "from": os.path.relpath(sty, APP).replace("\\", "/"),
                        "findings": [{"id": x.get("id") or f"f{i + 1}", "finding": x.get("finding", ""), "sure": "sure" if x.get("sure") in (True, "sure", "yes") else "unsure", "why": x.get("why", "")} for i, x in enumerate(s.get("findings", []))]}
        break
    for line in re.split(r"(?<=[.!?])\s+|\n+", a.get("words") or ""):
        if line.strip(): out["rules"].append({"id": f"w{len(out['rules']) + 1}", "rule": line.strip(), "scope": "from now on", "jobs": [], "sure": "sure", "source": {"note": line.strip(), "how": "owner"}, "added": S.now(), "active": True})
    return out

def reader_paid(out):
    """dollars the reader crew spent, from the last line tools/reader_run.py prints ("done in 171 s, $0.671")"""
    m = re.findall(r"^\w[\w ]* in \d+ s, \$([0-9.]+)", out or "", re.M)
    return float(m[-1]) if m else 0.0

# ---------- what the take-apart model reads ----------
def flagship_calls(d, limit=9000):
    out = []
    f = os.path.join(d, "session.jsonl")
    if not os.path.isfile(f): return ""
    for l in open(f, encoding="utf-8"):
        try: o = json.loads(l)
        except ValueError: continue
        for s in o.get("says") or []:
            if s.get("type") == "tool_use" and s.get("name", "").endswith("__edit"): out += s["input"].get("calls") or []
    t = json.dumps(out, ensure_ascii=False)
    return t if len(t) <= limit else t[:limit // 2] + " ... " + t[-limit // 2:]
def flagship_looks(d, limit=3000):
    """what the flagship LOOKED at (look and find calls) and the crops it corrected: each such thing becomes a find rule or stays a strong-model job"""
    out, crops = [], []
    f = os.path.join(d, "session.jsonl")
    if not os.path.isfile(f): return ""
    for l in open(f, encoding="utf-8"):
        try: o = json.loads(l)
        except ValueError: continue
        for s in o.get("says") or []:
            if s.get("type") != "tool_use": continue
            nm = s.get("name", "").split("__")[-1]
            if nm in ("look", "find"): out.append(f"{nm} {json.dumps(s.get('input'), ensure_ascii=False)[:160]}")
            if nm == "edit":
                for c in s["input"].get("calls") or []:
                    if c.get("do") == "set" and ("regions" in c or "crop" in c): crops.append(json.dumps(c, ensure_ascii=False)[:200])
    t = "\n".join(out) + ("\nCROPS SET OR CORRECTED:\n" + "\n".join(crops) if crops else "")
    return t[:limit]
def project_view(P):
    R = {k: {"type": r.get("type"), "file": os.path.basename(str(r.get("file", ""))), **({"regions": r["regions"]} if r.get("regions") else {})} for k, r in (P.get("resources") or {}).items()}
    return json.dumps({"canvas": P.get("canvas"), "end": P.get("end"), "resources": R, "styles": P.get("styles"), "markers": P.get("markers") or None,
                       "tracks": {t["id"]: t["items"] for t in P.get("tracks", []) if t["items"]}}, ensure_ascii=False)
def examples_text(name):
    T = []
    for n in F.examples(name):
        d = F.home(name, "examples", n); P = json.load(open(os.path.join(d, "project.json"), encoding="utf-8")); nt = F.read(name, f"examples/{n}/notes.json") or {}
        notes = [x.get("text", "") for x in ([nt.get("brief")] if nt.get("brief") else []) + (nt.get("notes") or []) if isinstance(x, dict)]
        files = ", ".join(os.path.basename(x) for x in S.media_of(name, n))
        T.append(f"=== EXAMPLE {n} ===\nTHE FILES GIVEN FOR IT (what a new video's input.* will hold; bring them in from input)\n{files}\nINPUT (what the owner wrote)\n{F.read(name, f'examples/{n}/input.md') or ''}\nTHE OWNER'S NOTES ON IT\n" + ("\n".join(notes) or "(none)") +
                 f"\nWHAT THE FLAGSHIP LOOKED AT (its look/find calls) AND CROPS IT CORRECTED\n{flagship_looks(d) or '(not kept)'}\nTHE CALLS THE FLAGSHIP SENT (in order; later calls correct earlier ones)\n{flagship_calls(d) or '(not kept)'}\nTHE ACCEPTED PROJECT (the truth: your pieces must rebuild it)\n{project_view(P)}\n")
    return "\n".join(T)
LANG = open(os.path.join(APP, "skills", "LANGUAGE.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(APP, "skills", "LANGUAGE.md")) else ""
def functions_text():
    f = os.path.join(APP, "format", "FUNCTIONS.md"); return open(f, encoding="utf-8").read() if os.path.isfile(f) else ""
TAKE = """You take accepted videos of ONE kind apart into a reusable SKILL: JSON data (no code) from which code rebuilds such videos for any new input.
A cheap or strong model will later write only the EDIT LIST (the beats) of a new video; code expands every beat into the app's edit calls with the PIECES you write,
finds things on screen by your find rules, and builds the video. So: everything that is the same in every video of this kind goes in pieces and frame (fixed look:
styles, layout, sizes, punches, sounds on cuts, the bubble or caption, the intro); everything that changes with the input goes in beat slots that the writer fills.
Keep the beat kinds few and their slots few and plain: a writer must be able to fill them from the input alone. Prefer slots the writer can know (seconds of the
source, the words) over pixels: where a piece needs a box around something WRITTEN on screen, give the beat kind a find rule (code finds the words), never a slot the writer guesses.

{lang}

WHAT TO ANSWER: one JSON object, nothing else:
{{"title": "plain title", "about": "two sentences", "video": {{"shape": "short|upright|wide"}},
 "needs": [{{"id": "clip", "what": "...", "kind": "video|audio|picture|text", "required": true, "many": false, "pattern": "optional file-name pattern like react_*.mp4"}}],
 "timing": {{"length": "dur"}} or {{"start": "a"}},
 "consts": {{...numbers or lists used by several pieces...}},
 "beats": {{"<kind>": {{"what": "...", "slots": {{"<slot>": {{"type": "seconds|number|text|bool|span|box|list|choice", "what": "...", "default": ..., "required": true, "choices": [...]}}}},
            "find": {{...}} (optional), "let": {{...}} (optional), "pieces": ["<piece>", {{"piece": "<piece>", "with": {{...}}, "if": "expr"}}]}}}},
 "pieces": {{"<name>": {{"what": "...", "let": {{...}}, "calls": [ ...templates of the app's calls... ]}}}},
 "frame": {{"start": [...calls before the beats...], "end": [...calls after the beats...]}},
 "checks": [{{"id": "...", "what": "plain words", "rule": "expr", "per": "video|beat", "kinds": [...]}}],
 "writer": {{"who": "opus", "sees": "sheet|none", "text": "the instruction for the model that writes the edit list of a NEW video: the judgment it must make (what to keep, order, rhythm, lengths, the ending), the style's sure rules, what each beat kind is for. The list of beat kinds and their slots is added by code, do not repeat it.",
            "sample": {{...a short made-up edit list in the right shape, with invented words (never lines from the examples)...}}}},
 "jobs": [{{"id": "beats", "what": "...", "who": "opus", "gets": "...", "gives": "...", "after": []}}, {{"id": "find", "who": "code", ...}}, {{"id": "build", "who": "code", ...}}],
 "example_beats": {{"<example name>": {{"beats": [...], ...top-level fields...}}}}  (the edit list of EACH example as the writer should have written it; expanded with your pieces it must rebuild that accepted project: same shots and times, sources, camera, effects, texts, sounds),
 "open_questions": ["what the examples could not settle, as a question to the owner"]}}

THE APP'S EDIT FUNCTIONS (the calls your pieces make)
{functions}
"""
FIX = """Your skill was tested by code: each example's own beats were expanded with your pieces and applied to an empty copy of its project, then compared with the accepted
project (0-10; {passm} passes). What still differs, per example, is below ("accepted" = the truth, "made" = from your pieces). Fix the pieces, the beat kinds, the frame or
the example beats so the examples are rebuilt; keep what already matches. Answer with JSON only, with ONLY the parts you change:
{{"beats": {{...whole kinds you change...}}, "pieces": {{...whole pieces you change...}}, "frame": {{...whole frame if changed...}}, "consts": {{...}}, "timing": {{...}}, "example_beats": {{"<name>": {{...whole edit list...}}}}, "why": "one sentence"}}
"""
LEARNING = """You start a TEMPORARY skill for one kind of video from a channel's style (read from its finished videos) and the owner's words. No video of this kind has been
made in the app yet, so no pieces: the flagship model in the app's chat will make the first videos by this skill's instruction, and the app builds the real skill from them.
Answer with JSON only: {{"title": "...", "about": "two sentences", "video": {{"shape": "short|upright|wide"}}, "needs": [{{"id", "what", "kind", "required", "many"}}],
"writer": {{"who": "opus", "text": "the instruction the flagship follows to make one video of this kind (it must say: make each first video in a FRESH chat; a second video in the same long chat cost three times as much): structure, rhythm, look, sound, the sure rules; what to try out (the unsure ones), and what to ask the owner for"}},
"jobs": [{{"id", "what", "who": "a first guess: code|haiku|sonnet|opus", "why"}}], "material_missing": [{{"what", "used_instead"}}], "open_questions": ["..."]}}
"""

def take_apart(job, g):
    name, a = job.name, job.args
    if job.st["kind"] == "rules":
        return {"title": a.get("title") or name.replace("_", " "), "about": a["about"], "state": "rules", "writer": {"who": "opus", "text": "Follow these rules in the chat."}, "jobs": []}, 0.0
    sty = g.get("style") or {}; st_text = (sty.get("summary", "") + "\n" + "\n".join(f"- [{f['sure']}] {f['finding']}" for f in sty.get("findings", []))) if sty else "(no style read from finished videos)"
    words = "\n".join(f"- {r['rule']}" for r in g["rules"]) or "(none)"
    if job.st["kind"] == "learning":
        ans, w = S.ask(f"skill {name}: learning", "opus", "You design video workflows. Plain words.", LEARNING + f"\nWHAT THE OWNER WANTS\n{a['about']}\nHIS WORDS\n{words}\nTHE STYLE\n{st_text}", effort="low", step="learning")
        t = S.json_in(ans); wr = t.setdefault("writer", {"who": "opus", "text": ""})
        if "fresh chat" not in wr.get("text", "").lower(): wr["text"] = "Make each first video of this kind in a FRESH chat (a second video in the same long chat cost three times as much). " + wr.get("text", "")
        return t, w
    prompt = TAKE.format(lang=LANG, functions=functions_text()) + f"\n\nWHAT THE OWNER SAYS THIS KIND IS\n{a['about']}\nHIS WORDS (sure rules)\n{words}\nTHE STYLE OF THE CHANNEL (from its finished videos; [sure]/[unsure])\n{st_text}\n\n{examples_text(name)}"
    job.keep("take_apart_prompt", {"chars": len(prompt)})
    ans, w = S.ask(f"skill {name}: take apart", "opus", "You are a senior video editor and a careful data designer. You answer with exact JSON.", prompt, effort="medium", step="take_apart")
    F.write(name, "create/take_apart_answer.txt", ans)
    return S.json_in(ans), w

def skill_of(job, g, t):
    """the skill dict from what was gathered and the take-apart"""
    name, a = job.name, job.args; old = S.show(name) if S._has(name) else {}
    d = {"skill": 1, "id": old.get("id") or "s-" + __import__("uuid").uuid4().hex[:8], "name": name, "title": t.get("title") or a.get("title") or name, "about": t.get("about") or a["about"],
         "state": t.get("state") or ("ready" if job.st["kind"] == "full" else job.st["kind"]), "note": "", "version": old.get("version", 0), "made": old.get("made") or S.now(),
         "video": t.get("video") or {"shape": "short"}, "style": {"summary": (g.get("style") or {}).get("summary", ""), "from": (g.get("style") or {}).get("from"), "findings": (g.get("style") or {}).get("findings", []), "tryouts": []} if g.get("style") or not old.get("style") else old["style"],      # a learning skill built from its first videos keeps the style it learnt
         "needs": t.get("needs") or [], "writer": t.get("writer") or {}, "timing": t.get("timing") or {"length": "dur"}, "consts": t.get("consts") or {}, "beats": t.get("beats") or {},
         "pieces": t.get("pieces") or {}, "frame": t.get("frame") or {}, "jobs": t.get("jobs") or [], "checks": t.get("checks") or [],
         "judge": {"by": ["sonnet", "opus"], "fps": 2, "orders": 2, "to_human": "every judge must give the same verdict in both orders; a split, a tie between variants, sound, and the first 3 videos of a new version go to the owner"},
         "rules": [r for r in old.get("rules") or [] if r.get("active", True) and r.get("scope") == "from now on" and r.get("rule") not in {x["rule"] for x in g["rules"]}] + g["rules"], "measured": {}, "examples": [], "history": old.get("history") or [], "open_questions": t.get("open_questions") or [], "trial": old.get("trial") or []}
    d["will_be"] = d["state"]; d["state"] = "creating"                     # a file that exists while the creator works says so
    if t.get("material_missing"): d["material_missing"] = t["material_missing"]
    fl = [e.get("flagship_cost") for e in g["examples"] if e.get("flagship_cost")]
    if fl: d["measured"]["flagship"] = {"price": round(sum(fl) / len(fl), 2), "from": f"the diary of {pl(len(fl), 'example chat')}"}
    return d

# ---------- test (code) ----------
def test_all(name, d):
    R = {}; EB = S.example_beats(name)
    for n in [e["name"] for e in S.private(name).get("examples") or []]:
        b = EB.get(n)
        if not b: R[n] = {"score": 0.0, "why": "no beats for this example", "diff": "example_beats is missing this example"}; continue
        R[n] = S.compare(name, d, n, b)
    return R
def put_beats(name, eb): S.set_example_beats(name, eb)
def test(job, d):
    name = job.name; R = test_all(name, d); cost = 0.0; rounds = []
    rounds.append({k: v.get("score") for k, v in R.items()}); job.set("test", note="rebuilt from their edit lists: " + ", ".join(f"example {k} {v.get('score')}/10" for k, v in R.items()))
    best = ((min((v.get("score") or 0) for v in R.values()) if R else 0) - (1 if S.guesses(d) else 0), json.loads(json.dumps(d)), R)
    for rnd in range(2):
        G = S.guesses(d)
        if (all((v.get("score") or 0) >= PASS for v in R.values()) and not G) or job.stop_asked(): break
        part = {k: d.get(k) for k in ("timing", "consts", "beats", "pieces", "frame")}; EB = S.example_beats(name); eb = {n: EB.get(n) for n in R}
        text = FIX.format(passm=PASS) + ("\nALSO, POSITIONS THE WRITER WOULD GUESS (models are poor at positions; code finding the words on screen was right 36 of 36):\n- " + "\n- ".join(G) + "\n" if G else "") + "\nYOUR SKILL NOW\n" + json.dumps(part, ensure_ascii=False) + "\nYOUR EXAMPLE BEATS NOW\n" + json.dumps(eb, ensure_ascii=False) + "\n\n" + \
               "\n".join(f"=== EXAMPLE {n}: {v.get('score')}/10 ({v.get('why')})\nits files (input): {', '.join(os.path.basename(x) for x in S.media_of(name, n))}\nhow they reach the pieces: {json.dumps({k: (os.path.basename(x) if isinstance(x, str) else [os.path.basename(y) for y in x]) for k, x in S.inputs_of(d, S.media_of(name, n)).items() if k != 'files'})}\n{v.get('diff')}" for n, v in R.items()) + "\n\nTHE ACCEPTED PROJECTS\n" + \
               "\n".join(f"EXAMPLE {n}: {project_view(json.load(open(S._example_files(name, n)[0], encoding='utf-8')))}" for n, v in R.items() if (v.get("score") or 0) < PASS and os.path.isfile(S._example_files(name, n)[0])) + "\n\n" + LANG
        ans, w = S.ask(f"skill {name}: fix {rnd + 1}", "opus", "You are a careful data designer. You answer with exact JSON.", text, effort="medium", step="fix"); cost += w
        F.write(name, f"create/fix_{rnd + 1}_answer.txt", ans)
        try: o = S.json_in(ans)
        except ValueError: break
        trial = json.loads(json.dumps(d))
        for k in ("beats", "pieces"):
            for x, y in (o.get(k) or {}).items() if isinstance(o.get(k), dict) else []: trial.setdefault(k, {})[x] = y
        for k in ("frame", "consts", "timing"):
            if isinstance(o.get(k), dict): trial[k] = o[k]
        try: S.validate(trial, "the mended parts"); d = trial
        except S.SkillError as e: job.set("test", note=f"the mending of round {rnd + 1} was not taken: {e}"); continue
        put_beats(name, o.get("example_beats")); R = test_all(name, d); rounds.append({k: v.get("score") for k, v in R.items()})
        job.set("test", cost=round(cost, 4), note=f"after mending round {rnd + 1}: " + ", ".join(f"example {k} {v.get('score')}/10" for k, v in R.items()))
        m = min((v.get("score") or 0) for v in R.values()) - (1 if S.guesses(d) else 0)
        if m >= best[0]: best = (m, json.loads(json.dumps(d)), R)
    if best[0] > min((v.get("score") or 0) for v in R.values()) - (1 if S.guesses(d) else 0): d, R = best[1], best[2]
    if S.guesses(d): S.gap(name, "positions still guessed by the writer: " + "; ".join(S.guesses(d))[:300])
    return d, R, rounds, cost

# ---------- who does the edit list (replay on the examples), and find against the accepted boxes ----------
def writer_prompt(d, sample=True):
    K = d.get("beats") or {}
    t = (d.get("writer") or {}).get("text", "") + "\n\nTHE BEAT KINDS YOU MAY USE (each beat is {\"kind\": ..., its slots}):\n"
    for k, v in K.items():
        sl = ", ".join(f"{s} ({x.get('type', '')}{', default ' + json.dumps(x['default']) if 'default' in x else ''}{', one of ' + json.dumps(x['choices']) if x.get('choices') else ''}): {x.get('what', '')}" for s, x in (v.get("slots") or {}).items()
                       if not (v.get("find") and s in [x for x, y in S.gives(v) if y != "hold"]))
        t += f"- {k}: {v.get('what', '')}. Slots: {sl}\n"
    T = d.get("timing") or {}
    t += f"Timing: {'each beat lasts its ' + repr(T.get('length', 'dur')) + ' seconds, one after the other' if not T.get('start') else 'each beat starts at its ' + repr(T['start']) + ' second'}.\n"
    for c in d.get("checks") or []: t += f"MUST: {c.get('what')}\n"
    for r in d.get("rules") or []:
        if r.get("active", True) and r.get("scope") == "from now on": t += f"RULE: {r['rule']}\n"
    if sample and (d.get("writer") or {}).get("sample"): t += "\nTHE SHAPE (made-up words):\n" + json.dumps(d["writer"]["sample"], ensure_ascii=False)
    return t + "\n\nAnswer with the edit list as JSON only: {\"beats\": [...], and any top-level fields the shape has}."
def clip_of(d, inp):
    v = next((x for x in (d.get("needs") or []) if x.get("kind") == "video" and not x.get("many")), None)
    return inp.get(v["id"]) if v else next((f for f in inp.get("files", []) if f.lower().endswith((".mp4", ".mov", ".mkv"))), None)
def write_beats(d, text, inp, who, what, step="write"):
    """the writer job once (and once more if code finds problems) -> (edl, dollars, problems)"""
    pics = []; clip = clip_of(d, inp)
    if (d.get("writer") or {}).get("sees", "none") == "sheet" and clip and os.path.isfile(clip): pics = [F.sheet(clip, 1.0, 300, 6)]
    dur = clip_seconds(clip); text = text + (f"\n\nTHE RECORDING IS {dur:.1f} s LONG: every second of it you name must be below {dur:.1f}." if dur else "")
    P = writer_prompt(d); ans, w = S.ask(what, who, "You edit short videos. You answer with exact JSON.", P + "\n\nTHE NEW VIDEO\n" + text, pics, effort="low", step=step)
    try: edl = S.json_in(ans); bad = S.check(d, edl) + past_end(d, edl, dur)
    except ValueError as e: edl, bad = {"beats": []}, [str(e)]
    if bad:
        ans2, w2 = S.ask(what + " (again)", who, "You edit short videos. You answer with exact JSON.", P + "\n\nTHE NEW VIDEO\n" + text + "\n\nYOUR LAST ANSWER\n" + ans[:6000] + "\n\nCODE FOUND THESE PROBLEMS, fix them:\n- " + "\n- ".join(bad[:15]), pics, effort="low", step=step); w += w2
        try: edl = S.json_in(ans2); bad = S.check(d, edl) + past_end(d, edl, dur)
        except ValueError as e: bad = [str(e)]
    return edl, w, bad
def clip_seconds(clip):
    """how long the recording is (None when it cannot be read)"""
    if not clip or not os.path.isfile(clip): return None
    try: return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip], capture_output=True, text=True, timeout=30, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout.strip())
    except (OSError, ValueError, subprocess.SubprocessError): return None
def past_end(d, edl, dur):
    """seconds OF THE RECORDING (slots named src..., or whose words speak of the clip or recording) past its end: the build would refuse the whole video"""
    if not dur or not isinstance(edl, dict): return []
    out = []; K = d.get("beats") or {}
    for k, b in enumerate(edl.get("beats") or []):
        if not isinstance(b, dict): continue
        for sl, sd in ((K.get(b.get("kind")) or {}).get("slots") or {}).items():
            v = b.get(sl); words = str(sd.get("what") or "").lower()
            if isinstance(v, (int, float)) and sd.get("type") in ("seconds", "number") and (sl.startswith("src") or "clip" in words or "recording" in words) and v > dur - 0.05:
                out.append(f"beat {k + 1} ({b.get('kind')}): '{sl}' is second {v} of the recording, which is only {dur:.1f} s long")
    return out
_HV = []
def heavy_lock(): _HV.append(safe.heavy("skill_create")); _HV[-1].__enter__()          # one heavy job at a time on this PC (engine/safe.py)
def heavy_free():
    if _HV: _HV.pop().__exit__(None, None, None)
def who(job, d, cands=("opus", "sonnet", "haiku")):
    name = job.name; rows = []; cost = 0.0; EB = S.example_beats(name); E = [n for n in EB]
    prev = job.kept("who_rows") or []
    for n in E:
        inp = S.inputs_of(d, S.media_of(name, n)); text = next((e.get("input") for e in S.private(name).get("examples") or [] if e.get("name") == n), None) or F.read(name, f"examples/{n}/input.md") or ""
        for c in cands:
            have = next((r for r in prev if r["example"] == n and r["who"] == c), None)
            if have: rows.append(have); continue
            if job.stop_asked(): raise Stopped()
            t0 = time.time(); kept = F.read(name, f"replay/skill_beats_{n}_{c}.json")
            if kept and kept.get("beats"): edl, w, bad = kept, F.read(name, f"replay/skill_beats_{n}_{c}_cost.json") or 0.0, S.check(d, kept)     # written before: scored again for free
            else: edl, w, bad = write_beats(d, text, inp, c, f"skill {name}: replay beats {n} {c}", step="replay_beats"); cost += w; F.write(name, f"replay/skill_beats_{n}_{c}_cost.json", w)
            ref = EB[n]
            # the writer does not give boxes: the found ones are filled from the accepted beats of the same kind in order, so the score is about the edit list
            got = json.loads(json.dumps(edl)); fill_given(d, got, ref)
            r = S.compare(name, d, n, got) if not bad else {"score": 0.0, "why": "; ".join(bad[:3])}
            rows.append({"job": "beats", "example": n, "who": c, "level": "L1", "price": round(w, 4), "score": r.get("score") or 0.0, "seconds": round(time.time() - t0), "problems": bad[:5]})
            F.write(name, f"replay/skill_beats_{n}_{c}.json", edl); job.keep("who_rows", rows); job.set("who", cost=round(cost, 4), note=f"example {n}: {c} scores {rows[-1]['score']}/10, for ${w:.3f}")
    V = {}
    if rows:
        by = {}
        for r in rows: by.setdefault(r["who"], []).append(r)
        avg = [{"who": k, "level": "L1", "price": round(sum(x["price"] for x in v) / len(v), 4), "score": round(sum(x["score"] for x in v) / len(v), 2)} for k, v in by.items()]
        V = F.verdict(avg, base="opus"); V["rows"] = avg
        if max(r["score"] for r in avg) < 5: V = {}                         # nobody rebuilt the examples: no choice to make
    fnd = find_test(job, d)
    return V, fnd, rows, cost
def fill_given(d, got, ref):
    """slots that code fills (find) taken from the accepted beats of the same kind, in order: the replay then scores only the writer's choices"""
    K = d.get("beats") or {}
    for kind, kd in K.items():
        if not kd.get("find"): continue
        G = [b for b in got.get("beats", []) if b.get("kind") == kind]; R = [b for b in ref.get("beats", []) if b.get("kind") == kind]
        for g in G:
            best = min(R, key=lambda r: abs(S._num(r.get("hold"), 0) - S._num(g.get("hold"), 0)), default=None) if R else None
            for slot, what in S.gives(kd):
                if what != "hold" and best is not None and g.get(slot) is None: g[slot] = best.get(slot)
def find_test(job, d):
    """the find rules against the boxes of the accepted examples (code, OCR: takes the heavy lock)"""
    name = job.name; K = d.get("beats") or {}; out = {"right": 0, "of": 0, "iou": []}
    if not any(v.get("find") for v in K.values()): return None
    heavy_lock()
    try:
        for n, ref in S.example_beats(name).items():
            inp = S.inputs_of(d, S.media_of(name, n)); got = json.loads(json.dumps(ref))
            for b in got.get("beats", []):
                fr = (K.get(b.get("kind")) or {}).get("find")
                if fr:
                    for slot, what in S.gives(K[b["kind"]]):
                        if what != "hold": b[slot] = None
            try: got, f, m = S.find_slots(d, got, inp)
            except Exception as e: return {"error": str(e)[:300]}
            for a, b in zip(ref.get("beats", []), got.get("beats", [])):
                fr = (K.get(a.get("kind")) or {}).get("find")
                if not fr: continue
                slot = next((x for x, y in S.gives(K[a["kind"]]) if y == "crop"), None)
                A, B = a.get(slot), b.get(slot)
                if isinstance(A, list) and isinstance(B, list) and len(A) == 4 == len(B):
                    i = F.iou(A, B); out["iou"].append(round(i, 2)); out["of"] += 1; out["right"] += i >= 0.5
                else: out["of"] += 1
            job.set("who", note=f"finding things on screen, example {n}: {out['right']} of {out['of']} match the accepted video")
    finally: heavy_free()
    out["mean_iou"] = round(sum(out["iou"]) / max(1, len(out["iou"])), 2); return out

# ---------- the whole creation ----------
def main_go(name):
    job = Job(name); job.st["state"] = "working"; job.st["started"] = job.st.get("started") or S.now(); job.st.pop("note", None); job.tell(); t0 = time.time()
    e = job.st.get("estimate") or {}; S.budget_set(float(e.get("high") or 0), job.st.get("cost") or 0.0, job.st.get("cap"))       # the job stops before a paid call once it is 1.5 x over
    def paid(sid, before):
        """what a step really cost: what the budget saw since the step began"""
        return round(S.BUDGET["spent"] - before, 4)
    try:
        st = job.step("gather")
        if st["state"] != "done":
            job.set("gather", state="working"); g = gather(job); job.keep("gather", g)
            job.set("gather", state="done", cost=round(float(g.get("reader_cost") or 0.0), 4), note=f"{pl(len(g['examples']), 'example')}, {pl(len((g.get('style') or {}).get('findings', [])), 'style finding')}, {pl(len(g['rules']), 'rule')} from your words" + ("; " + "; ".join(g["notes"]) if g["notes"] else ""))
        g = job.kept("gather")
        if not g: job.step("gather")["state"] = "waiting"; raise RuntimeError("what was gathered is gone (the working folder was deleted): Go on gathers again")
        if job.stop_asked(): raise Stopped()
        st = job.step("take_apart")
        if st["state"] != "done":
            b0 = S.BUDGET["spent"]; job.set("take_apart", state="working", note="Opus reads the examples (a few minutes)" if job.st["kind"] == "full" else "")
            t, w = take_apart(job, g); job.keep("take_apart", t)
            d = skill_of(job, g, t); eb = t.get("example_beats") if isinstance(t.get("example_beats"), dict) else {}
            ex = [{**x, **({"beats": eb.get(x["name"]) or eb.get(str(x["name"]))} if isinstance(eb.get(x["name"]) or eb.get(str(x["name"])), dict) else {})} for x in g["examples"]]
            S.validate(d, "the take-apart")
            S._put(name, d, private_part={"examples": S.adopt_examples(name, ex, True), "material": S.private(name).get("material") if S._has(name) else {}})
            for x in ex:
                if x.get("beats"): F.write(name, f"examples/{S._ex(x['name'])}/skill_beats.json", x["beats"])
            job.set("take_apart", state="done", cost=paid("take_apart", b0) or round(w, 4), note=f"{len(d.get('beats', {}))} kinds of moment, {len(d.get('pieces', {}))} parts, {len(d.get('jobs', []))} jobs" if job.st["kind"] == "full" else "a first guess of the jobs and the instruction" if job.st["kind"] == "learning" else "your words as rules (code)")
        d = S.show(name)
        if job.stop_asked(): raise Stopped()
        st = job.step("test")
        if st["state"] not in ("done", "skipped"):
            b0 = S.BUDGET["spent"]; job.set("test", state="working"); d, R, rounds, w = test(job, d); d = S._put(name, d); job.keep("test", {"results": {k: {x: y for x, y in v.items() if x != "diff"} for k, v in R.items()}, "rounds": rounds})
            ok = all((v.get("score") or 0) >= PASS for v in R.values())
            job.set("test", state="done", cost=paid("test", b0), note=("the examples are rebuilt: " if ok else "not every example is rebuilt closely: ") + ", ".join(f"example {k} {v.get('score')}/10" for k, v in R.items()) + f" (after {pl(len(rounds) - 1, 'round')} of mending)")
            if not ok: S.gap(name, "the pieces do not rebuild every example closely: " + "; ".join(f"{k}: {v.get('why')}" for k, v in R.items())[:400])
        if job.stop_asked(): raise Stopped()
        R0 = (job.kept("test") or {}).get("results") or {}
        if job.st["kind"] == "full" and R0 and min((v.get("score") or 0) for v in R0.values()) < PASS - 3 and job.step("who")["state"] == "waiting":
            job.set("who", state="skipped", note="not paid: the parts do not rebuild the examples closely yet, so trying cheaper models would measure nothing")
            d = S.change(name, lambda x: x.update(will_be="learning", learning_why="the parts could not rebuild the examples closely yet: the strongest model follows the instruction"))
        st = job.step("who")
        if st["state"] not in ("done", "skipped"):
            b0 = S.BUDGET["spent"]; job.set("who", state="working"); V, fnd, rows, w = who(job, d); job.keep("who", {"verdict": V, "find": fnd})
            def put_who(d):
                if V:
                    pick = V["pick"]; j = next((j for j in d.get("jobs", []) if j.get("id") in ("beats", "edit_list", "write")), None)
                    d.setdefault("writer", {})["who"] = pick["who"]
                    if j: j.update(who=pick["who"], price=pick["price"], score=pick["score"], verdict=V["verdict"], confirmed=None if pick["who"] != "opus" else {"judge": "the yardstick itself", "holds": True})
                    d.setdefault("measured", {})["jobs"] = {"beats": {"who": pick["who"], "price": pick["price"], "verdict": V["verdict"], "confirmed": pick["who"] == "opus", "replay": V.get("rows")}}
                    d["measured"]["now"] = {"price": round(pick["price"] + 0.005, 3), "from": "the edit list on the replay; finding and building are code"}
                if fnd: d.setdefault("measured", {})["find"] = fnd
            d = S.change(name, put_who)
            job.set("who", state="done", cost=paid("who", b0), note=(V.get("verdict", "") if V else "no cheaper model tried") + (f"; finding things on screen: {fnd.get('right')} of {fnd.get('of')} right" if fnd and "right" in fnd else ""))
        st = job.step("save"); job.set("save", state="working"); d = S.show(name); b0 = S.BUDGET["spent"]
        d["state"] = d.pop("will_be", None) or (d["state"] if d.get("state") != "creating" else "ready")
        cost = round(sum(s.get("cost", 0) for s in job.st["steps"]), 4); R = (job.kept("test") or {}).get("results", {})
        if d.get("state") == "learning" and job.st["kind"] == "full": d["note"] = "Not automated yet: its parts could not rebuild the examples closely, so the strongest model follows its instruction for now."
        elif job.st["kind"] == "learning": d["note"] = "Learning: make one or two videos with it in the chat (the flagship follows its instruction), then build it from them."
        elif job.st["kind"] == "rules": d["note"] = "Rules for the chat's Claude, from your words. Give an example video later to make it a full skill."
        else: d["note"] = f"Ready. A new video costs about ${((d.get('measured') or {}).get('now') or {}).get('price', '?')} (the flagship: ${((d.get('measured') or {}).get('flagship') or {}).get('price', '?')}). The first 3 videos go to you to check."
        if job.st["kind"] in ("full", "learning"):
            d = S.fill_material(name, d)                                     # what the style needs that the examples lack: by code, plus one small cheap model call
        cost = round(cost + paid("save", b0), 4)
        for q in d.get("open_questions") or []:
            if not any(i.get("question") == q for i in F.queue(name)): F.ask(name, "taste", q, [], why="the examples could not settle it", choices=["yes", "no"], ref="create")
        d = S._put(name, d, "made by the creator" if not d.get("history") else "made again by the creator", cost)
        rep = [f"# How the skill {d['title']} was made ({S.now()})", f"- From: {pl(len(d.get('examples', [])), 'example')}, {'a style read from finished videos' if (d.get('style') or {}).get('findings') else 'no style'}, {pl(len(d.get('rules', [])), 'rule')} from your words.",
               f"- Cost: ${cost:.2f} (estimate ${e.get('low', 0):.2f}-${e.get('high', 0):.2f}, {e.get('from', 'first guess')}) in {round((time.time() - t0) / 60, 1)} min (this run).", f"- What it is: {d['about']}"]
        if R: rep.append("- Test (code): the examples rebuilt from their edit lists score " + ", ".join(f"{k}: {v.get('score')}/10" for k, v in R.items()) + ".")
        W = (job.kept("who") or {}).get("verdict")
        if W: rep.append(f"- Who writes the edit list: {W['pick']['who']} ({W['verdict']}). Unconfirmed until a whole video is pair-judged." if W["pick"]["who"] != "opus" else f"- Who writes the edit list: Opus ({W['verdict']}).")
        rep.append(f"- Waiting for you: {pl(len(F.queue(name, waiting=True)), 'question')}.")
        F.write(name, "create_report.md", "\n".join(rep) + "\n")
        job.st["file"] = S._file_of(name); job.step("save")["cost"] = paid("save", b0); job.st["estimate"]["real"] = round(sum(s.get("cost", 0) for s in job.st["steps"]), 4)
        job.set("save", state="done", note=d["note"]); job.st["state"] = "done"; job.tell()
    except Stopped:
        for s in job.st["steps"]:
            if s["state"] == "working": s["state"] = "waiting"
        job.st["state"] = "stopped"; job.tell()
    except safe.LimitReached as x:                                           # the usage limit of the Claude plan: wait, then Go on
        for s in job.st["steps"]:
            if s["state"] == "working": s["state"] = "limit"; s["note"] = "waiting for the usage limit of your Claude plan" + (f" (it resets at {x.until()})" if x.until() else "")
        job.st.update(state="limit", until=x.until(), until_at=x.at, note="The usage limit of your Claude plan is reached" + (f"; it resets at {x.until()}" if x.until() else "") + ". Go on then: finished steps are kept."); job.tell()
    except S.OverBudget as x:
        for s in job.st["steps"]:
            if s["state"] == "working": s["state"] = "waiting"
        job.st.update(state="over", asks=f"It has cost more than planned: {x}", note=str(x)); job.tell()
    except Exception as e:
        import traceback
        try: F.write(name, "create/error.txt", traceback.format_exc())
        except OSError: pass
        for s in job.st["steps"]:
            if s["state"] == "working": s["state"] = "failed"; s["note"] = f"{type(e).__name__}: {str(e)[:300]}"
        job.st["state"] = "failed"; job.st["note"] = str(e)[:300]
        try: job.tell()
        except OSError: print(json.dumps({"name": name, "state": "failed", "note": str(e)[:300]}), flush=True)
        raise SystemExit(1)
    finally:
        job.lock.free()

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--about", default=""); ap.add_argument("--video", action="append", default=[]); ap.add_argument("--example", action="append", default=[])
    ap.add_argument("--words", default=""); ap.add_argument("--title"); ap.add_argument("--go", action="store_true"); ap.add_argument("--stop", action="store_true"); ap.add_argument("--material", action="store_true", help="work out the list of material from the style again (one cheap model call)"); g = ap.parse_args()
    name = S._slug(g.name)
    if g.material: print(json.dumps(S.refresh_material(name), ensure_ascii=False, indent=1)); sys.exit(0)
    if g.stop: print(json.dumps(S.stop(name))); sys.exit(0)
    if g.about or g.video or g.example or g.words: r = S.create(name, g.about, g.video, g.example, g.words, False, g.title)
    elif not g.go: r = S.create(name, "", (), (), "", False)
    if not g.go: print(json.dumps(S.status(name), ensure_ascii=False)); sys.exit(0)
    main_go(name)
