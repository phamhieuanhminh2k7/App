# A SCREEN TUTORIAL MADE BY THE APP'S OWN WORKFLOW (24 December 2026): agents, all Sonnet 5.6 (two of them crews that look at pictures), and four code tools
# (engine/flow_tools_tutorial.py). It starts a TEST COPY of the app (engine/app.py) with its own skills folder, its own PROJECTS folder, its own note and port 8791.
# No gates. After research/kinds by skill/map story/app run/run_in_app.py.
# usage (from the app's folder):  python "research/kinds by skill/screen tutorial/app run/run_in_app.py" rehearse     the whole run with stand-in agents: costs nothing, the page and the film are real
#                                 ... skill   only writes the skill and flow.json (the workflow as data)        ... real   the real run, COSTS CREDITS
#   beside it, while it works:    ... state | call <path> ['<json>'] | stop          ... go_on   starts the copy again and goes on with the last video
import os, re, sys, json, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.dirname(HERE); APP = os.path.abspath(os.path.join(KIND, "..", "..", "..")); PORT = 8791
DO = sys.argv[1] if len(sys.argv) > 1 else ""; FREE = "rehearse" in sys.argv[1:]
T = os.path.join(APP, "cache", "kinds by skill", "screen tutorial", "rehearsal" if FREE else "app"); note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); LAST = os.path.join(T, "video.txt"); N = "Screen Tutorial"
TITLE = "A lighter SVG"; os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None); os.environ.pop("VOICE_STANDIN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, PHONE_BIND="127.0.0.1", LEARN_WAIT="999999")
if FREE: os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", TUTORIAL_HOME=os.path.join(os.path.expanduser("~"), "kinds-work", "screen tutorial", "rehearsal"))
if "silent" in sys.argv[1:]: os.environ["VOICE_STANDIN"] = "limit"            # a real run without asking for a voice
sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
def read(*p):
    with open(os.path.join(APP, *p), encoding="utf-8") as f: return f.read()

# ---------- what is given for this video ----------
IDEA = """Page: https://jakearchibald.github.io/svgomg/
Stage: 520 x 580

Make a drawing file (SVG) much lighter before it goes on a website, and see where it is made too light. For somebody who puts logos and drawings on pages and never thought about their weight. The page has a drawing of its own to try (Demo): use that, nobody uploads anything. The viewer should be able to do it alone afterwards: bring in the drawing, read how much lighter it became, find the setting that goes too far, and set it back."""

# ---------- what the agents know: the skill, without its commands ----------
def section(n):
    m = re.search(rf"^## {n}\. .*?(?=^## |\Z)", read(".claude", "skills", "screen-tutorial", "SKILL.md"), re.M | re.S); return m[0].strip()
CANNOT = re.compile(r"python \"|tutorial\.py|\bmake\b|Check with `ls`", re.I)
def without(t): return "\n".join(l for l in t.splitlines() if not CANNOT.search(l)).strip()
def skill_text(*n): return "\n\n".join(without(section(k)) for k in n or (2, 3, 4, 5)), True

PATHFINDER = """You find the way through a web page for a short screen tutorial. You get what the video shall teach and a list of everything that stands on the page now, by name. You write an order (JSON) that holds only the acts, in the form of the resource "The order's form": "title", "ready", and "steps", each with a short "say" (4 to 8 words are enough, they are not the video's words), "do", "at", "see", "look": "all". Code then really walks your steps on the page. When one fails you are told what stood there at that moment: correct it.

- Teach exactly one thing. The way goes: the trouble shown by doing it, the fix, the proof, and back again (the undo). 5 to 9 acts.
- The list says what every button brings, each pressed once on a fresh page. Never write a name that stands in neither list. You get ONE correction after the walk, so be careful, not bold.
- What comes only after two acts is unknown: leave it out, or use {"js": "..."} as proof.
- A thing below the edge must be scrolled to first ("do": "scroll", "to": its name).
- "see" proves the act: something that was not there before it. For a switch or a slider: {"js": "an expression that is true only afterwards"}.
- No sign-in, no upload, no file window, no other site.
Answer with the JSON only."""

WITNESS = """You look at pictures of a web page. Your picture shows either four acts, each with the press and the end; or one act close up, only the part that changed, before and after. In a close-up compare the two halves shape by shape: edges, gaps, numbers. The captions on them are only working notes. You are the eyes of a Writer who cannot see: he will say in a video only what you confirm.

For each act, in one or two plain sentences: what is VISIBLY different between the press and the end, at the size of a phone; which numbers and words can be read there, exactly as written; what stands in the way (a message, a dialog, the pointer); and whether a stranger would notice the change at all. If something should have changed (a drawing that ought to look worse) and you cannot see it, say "NOT VISIBLE". Never explain what the program surely did. For every number say what the page itself writes beside it; if it does not say what the number means, say that."""

WRITER = """You write a short upright screen tutorial as ONE order (JSON). Code films the real page from it; you never see the page yourself, but you get its names, and a path that was really walked, with what was new and gone after every act. Your knowledge of the form and of what makes it good is in the resources that belong to you: keep to them.

- Use the acts of the path: their "do", "at", "see", "to", "by" word for word. You may leave an act out only if the later ones do not need it. Put lines, "open", "marks", "good", "hold", "look" to them.
- 110 to 140 words in all, with "open". Code counts them.
- The witness has seen the page: what he calls NOT VISIBLE does not exist for this video, also when the idea promises it. Then teach what can be seen, and say the rest honestly in a few words or not at all.
- Say what a number means ("59 percent of the old weight is left") only when the names or the witness make it certain.
- Say only what the walked path shows, or what the idea says. No numbers that you did not read there; say "look at the size" and put a box on it rather than a number you guess. A label is true or it is not there.
- The box ("marks") lies on what the words speak of, on the word that speaks of it. Use only names from the lists.
- Page letters are small: "look": "all" everywhere, and "near" 1.4 to 1.7 at most three times, on what is small and important.
Faults that code measures come back to you with the step: mend exactly those. Remarks of the judge name a step: mend that step.
Answer with the JSON only."""

SEE = """You look at one sheet of a short upright screen tutorial before it is made: four steps, each with two pictures, the act (the pointer presses) and its end. The words over the page are the caption; pale words have not been said yet; dark plates are names on the screen. You also get all the lines with what is done and boxed in each step. You did not make it.

First say to yourself what a stranger sees in each picture. Then hold it against that step's line. Send back to the Writer only what a viewer on a phone would notice:
- the line says something the picture does not show, or the opposite; a label that is not true of what it stands on (read the thing in the box!);
- the pressed thing or the result is cut off, covered, outside the picture, or too small to read;
- one cannot tell what changed between the act and its end, and no box shows it;
- a fault "measured by code" that belongs to a step of your sheet: send it on, in its words;
- the page shows a message, an error or an empty place that the words do not speak of.
You see single pictures, not movement. Taste is not a fault. At most four, the worst first.
"agent" is writer. "item": the step's number. "fix": what to change in that step, in plain words. If the sheet works, give an empty list."""

FINAL = """You are the last pair of eyes on a finished short screen tutorial. Nothing is changed any more: you tell the owner what it is. You see one picture a second. You cannot hear it and never see it move: say so and do not judge either. You also get the lines and what code measured. Words "read by code" from the pictures are often misread: believe the pictures.

Look for: a line the picture does not show or contradicts; a false label; something too small, cut or covered; a stretch where nothing happens; whether somebody who has never seen this page could do it alone afterwards; the first picture and the last.
At most six faults, the worst first, with their second, and what would mend each.
The feedback for the owner, at most five plain sentences: what one learns; what is best; what is weakest; a mark from 1 to 10 against good short tutorials; what you could not judge."""

AWAY = "\n\nThe owner is away and nobody answers: never ask him a question, decide it yourself."
def skill():
    def one(id, name, reads, works, gives, text, x, y, kind="one", rule=None, check=None, fixed=(), **k):
        return {"id": id, "name": name, "kind": kind, "model": "sonnet", "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k}
    def code(id, name, tool, reads, works, gives, x, y): return {"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"}
    res = lambda id, name, kind, about, x, y, type="made": {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y}
    return {"resources": [
        res("idea", "The idea", "text", "what is taught, on which page (a line Page: ...)", 0, 200, "variable"), res("page_map", "What stands on the page", "text", "every name that can be pressed", 520, 60), res("path", "The path", "text", "the acts alone, walked on the page", 1040, 200),
        res("walk", "What each act changed", "text", "new and gone after every act", 1560, 60), res("seen", "What is really seen", "list", "the witness on every act", 1560, 340), res("order", "The order", "text", "the whole tutorial as data", 2080, 200), res("sheets", "Sheets of the draft", "list", "the press and the end of every step", 2600, 200), res("look_check", "Remarks on the pictures", "list", "faults in the pictures", 3120, 200),
        res("video", "The video", "video", "with the narrator's voice when there is one", 3640, 60), res("measures", "Measures of the film", "text", "what code found", 3640, 340), res("final_check", "Final remarks", "list", "what the finished film is", 4160, 200)],
        "agents": [
        code("reader", "Reads the page", "tut_map", ["idea"], ["opens the page and lists what stands on it"], ["page_map"], 260, 200),
        one("pathfinder", "Pathfinder", ["idea", "page_map"], ["find the way through the page, act by act"], ["path"], PATHFINDER, 780, 200, check="tut_path", fixed=[("The order's form", skill_text(3, 4)[0])], effort="medium"),
        code("walker", "Walks the path", "tut_walk", ["page_map", "path"], ["does every act on the page and writes down what changed"], ["walk"], 1300, 200),
        one("witness", "Witness", ["walk"], ["say what can really be seen after each act"], ["seen"], WITNESS, 1690, 340, kind="crew", rule="one subagent per given picture", effort="low"),
        one("writer", "Writer", ["idea", "page_map", "path", "walk", "seen"], ["write the whole tutorial: its lines, boxes and rests"], ["order"], WRITER, 1820, 200, check="tut_order", fixed=[("The skill of this kind", skill_text(2, 3, 4, 5)[0]), ("An order that worked, for another page", json.dumps(json.loads(read(KIND, "orders", "model.json")), ensure_ascii=False))], effort="medium"),
        code("draft", "Draws the draft", "tut_draft", ["order"], ["walks the whole order and lays sheets"], ["sheets"], 2340, 200),
        one("picture_judge", "Picture judge", ["sheets"], ["look at your sheet and hold it against the lines"], ["look_check"], SEE, 2860, 200, kind="crew", rule="one subagent per given picture", finds="send_back", back=["writer"], effort="medium"),
        code("shoot", "Speaks and films", "tut_film", ["order", "look_check"], ["makes the voice once and the film"], ["video", "measures"], 3380, 200),
        one("final_judge", "Final judge", ["idea", "video", "measures"], ["look at the whole film and tell the owner what it is"], ["final_check"], FINAL, 3900, 200, kind="crew", rule="one subagent per given video", finds="tell_me", effort="medium")]}

# ---------- the copy of the app ----------
def say(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a); print(t, flush=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(t + "\n")
def call(path, body=None):
    with open(note, encoding="utf-8") as f: k = json.load(f)
    q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=60) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:600]}")
def run_of(v): return call("/flow/video?name=" + urllib.parse.quote(v))["run"]
def last():
    with open(LAST, encoding="utf-8") as f: return f.read().strip()
def end(pid):
    """ends this copy with what it started (node, Chrome), and takes away the lock of the PC when it was this copy's: it stays behind otherwise and everybody waits"""
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True); f = os.environ.get("HEAVY_LOCK") or os.path.join(APP, "cache", "heavy.lock")
    try:
        with open(f) as h: mine = h.read().strip().endswith(f" {pid}")
        if mine: os.remove(f); say("the lock of the PC was this copy's: taken away")
    except OSError: pass
def key_path():
    """the owner's setting that says WHERE his voice key lies goes into the copy's own settings: only the path, never printed, and the file is not opened"""
    env = {k: v for k, v in os.environ.items() if k not in ("APP_NOTE", "PROJECTS_HOME", "SKILLS_HOME", "LOGS_HOME")}; r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'engine'); sys.stdout.reconfigure(encoding='utf-8'); import voice; sys.stdout.write(voice.key_file())"], cwd=APP, env=env, capture_output=True, text=True, encoding="utf-8")
    if r.returncode or not r.stdout: say("where the voice key lies is not known: the film will be silent"); return
    f = os.path.join(T, "state", "settings.json"); d = {}
    if os.path.isfile(f):
        with open(f, encoding="utf-8") as h: d = json.load(h)
    with open(f, "w", encoding="utf-8") as h: json.dump({**d, "voice_key_file": r.stdout}, h, ensure_ascii=False, indent=1)
def start():
    out = open(os.path.join(T, "app out.txt"), "a", encoding="utf-8"); app = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}, cwd=APP, stdout=out, stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    for _ in range(720):                                                      # three minutes: with five leads at work on this PC one was not enough
        time.sleep(0.25)
        if app.poll() is not None: break
        try: call("/videos"); return app
        except (OSError, ValueError, KeyError, RuntimeError): pass
    end(app.pid); raise SystemExit("the test copy did not start: see " + out.name)
def follow(v, minutes=180):
    """tells every change of the run until it is finished or nothing goes on by itself any more"""
    was, heard, t0, still = "", set(), time.time(), 0
    while time.time() - t0 < minutes * 60:
        try: r = run_of(v)
        except (OSError, RuntimeError) as e: say("no answer:", e); return None
        now = " | ".join(f"{k} {s['state']}{' (' + s['mode'] + ')' if s['mode'] else ''} {s['credits']}" + (f" ERROR {s['error']}" if s["error"] else "") for k, s in r["steps"].items() if s["state"] != "todo")
        if now != was: say(f"[{r['state']}, {r['credits']} credits]", now); was = now
        for x in r["says"]:
            if x["id"] not in heard: heard.add(x["id"]); say("  SAYS", x["who"] + ":", x["text"].replace("\n", " / "))
        if r["state"] == "finished": return r
        still = 0 if any(s["state"] == "working" for s in r["steps"].values()) else still + 1
        if still > 15: say("nobody works any more"); return r
        time.sleep(1 if FREE else 2)
    return None
def write_skill(keep=True):
    import flow_skill as FS
    d = skill(); f = FS.path(N); assert os.path.abspath(f).startswith(os.path.abspath(T))      # only ever in the test copy's own folder
    if os.path.isfile(f): os.remove(f)
    FS.new(N, d)
    if keep:
        with open(os.path.join(HERE, "flow.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"name": N, **d}, h, ensure_ascii=False, indent=1)
    return d
def leave(v, r):
    """what a finished real run leaves beside this file: the video, the orders, the remarks, and who cost what"""
    folder = os.path.join(T, "projects", v.split("/")[-1]); d = os.path.join(HERE, "result silent" if "silent" in sys.argv[1:] else "result"); os.makedirs(d, exist_ok=True); newest = lambda rid: max((os.path.join(folder, "flow", rid, x) for x in os.listdir(os.path.join(folder, "flow", rid)) if re.fullmatch(r"v\d+\.json", x)), key=lambda p: int(re.search(r"v(\d+)\.json$", p)[1]))
    for rid, to in (("page_map", "page.txt"), ("path", "path.txt"), ("walk", "walk.txt"), ("seen", "seen.txt"), ("order", "order.txt"), ("look_check", "picture remarks.txt"), ("measures", "measures.txt"), ("final_check", "final remarks.txt")):
        with open(newest(rid), encoding="utf-8") as f: t = json.load(f)["text"]
        with open(os.path.join(d, to), "w", encoding="utf-8", newline="\n") as h: h.write(t)
    with open(newest("video"), encoding="utf-8") as f: m = json.load(f)["files"][0]
    shutil.copyfile(m, os.path.join(d, "video.mp4")); shutil.copyfile(m[:-4] + ".png", os.path.join(d, "video.png"))
    with open(os.path.join(d, "run.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"credits": r["credits"], "steps": {k: {x: s.get(x) for x in ("credits", "seconds", "tries")} for k, s in r["steps"].items()}}, h, indent=1)
    say("left in", d)

if __name__ == "__main__":
    if DO == "call": print(json.dumps(call(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "rehearse" else None), ensure_ascii=False, indent=1)[:20000])
    elif DO == "state": print(json.dumps(run_of(last()), ensure_ascii=False, indent=1)[:20000])
    elif DO == "stop":
        with open(note, encoding="utf-8") as f: end(json.load(f)["pid"])
    elif DO == "skill": d = write_skill(); print("written:", len(d["agents"]), "agents and tools,", len(d["resources"]), "resources; the skill screen-tutorial", "is in it" if skill_text()[1] else "is MISSING, a placeholder stands for it")
    elif DO in ("real", "rehearse", "go_on"):
        json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)
        if FREE:
            import stand_in
            with open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8") as h: json.dump(stand_in.answers(), h, ensure_ascii=False)
        else: key_path()
        if DO != "go_on": write_skill()
        app = start(); say("the copy works on port", PORT, "with STAND-INS" if FREE else "with real models", "| the skill screen-tutorial", "is in it" if skill_text()[1] else "is MISSING (a placeholder)")
        try:
            if DO == "go_on":
                v = last(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]
                if F: [call("/flow/video/go_on", {"video": v, "agent": a}) for a in F]
                else: call("/flow/video/run", {"video": v})
            else:
                say("shape:", call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}, {"op": "numbers", "set": {"asks": 0}}]})["ok"]); v = call("/flow/video/new", {"skill": N, "branch": "main", "title": TITLE})["video"]
                with open(LAST, "w", encoding="utf-8") as h: h.write(v)
                say("the video", v); call("/flow/video/give", {"video": v, "resource": "idea", "material": {"text": IDEA}}); call("/flow/video/run", {"video": v})
            r = follow(v); say("the run ended as", r and r["state"]); r and r["state"] == "finished" and not FREE and leave(v, r)
        finally: end(app.pid); say("the copy is stopped")
    else: print("say what: rehearse | skill | real | go_on | state | call | stop  (real costs credits)")
