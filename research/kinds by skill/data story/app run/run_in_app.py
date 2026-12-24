# A DATA STORY MADE BY THE APP'S OWN WORKFLOW (23 December 2026): agents on Sonnet 5.6 (two of them crews that look at pictures) and three code tools, one of them the
# narrator's voice (engine/flow_tools_data.py). It starts a TEST COPY of the app with its own skills, projects, note and port 8784. No gates. "real" COSTS CREDITS.
# The harness (the copy, following the run, the key's path) is taken over from research/kinds by skill/map story/app run/run_in_app.py.
# usage (from the app's folder):  python "research/kinds by skill/data story/app run/run_in_app.py" rehearse | skill | real | go_on | state | call <path> ['<json>'] | stop
import os, re, sys, json, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.dirname(HERE); APP = os.path.abspath(os.path.join(KIND, "..", "..", "..")); PORT = 8784
DO = sys.argv[1] if len(sys.argv) > 1 else ""; FREE = "rehearse" in sys.argv[1:]; SPEAKS = False
T = os.path.join(APP, "cache", "kinds by skill", "data story", "rehearsal" if FREE else "app"); note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); LAST = os.path.join(T, "video.txt"); N = "Data Story"
TITLE = "The end of British coal"; os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None); os.environ.pop("VOICE_STANDIN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, PHONE_BIND="127.0.0.1", LEARN_WAIT="999999")
if FREE: os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit")
sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
def read(*p):
    with open(os.path.join(APP, *p), encoding="utf-8") as f: return f.read()

# ---------- what is given for this video ----------
IDEA = "Where Britain's electricity came from, and what happened to coal. For somebody who has never thought about it. Find the one finding in the numbers that surprises, and tell that."
NUMBERS = read(KIND, "tests", "numbers", "coal uk.json")
if "co2" in sys.argv:                                                         # the second run: ... real co2
    TITLE = "Who puts out the most CO2"; NUMBERS = read(KIND, "tests", "numbers", "co2 race.json")
    IDEA = "Which countries put out the most CO2 in a year, and how the order changed. For somebody who has never seen the numbers. Find the one finding that surprises, and tell that. The table's numbers are tonnes; speak in billion tonnes."

# ---------- the knowledge ----------
def section(n): m = re.search(rf"^## {n}\. .*?(?=^## |\Z)", read(".claude", "skills", "data-story", "SKILL.md"), re.M | re.S); return m[0].strip()
CANNOT = re.compile(r"DS/|\.py\b|`\.\.\. |/kinds-work")                       # what speaks of commands and paths: these agents have none
without = lambda t: "\n".join(l for l in t.splitlines() if not CANNOT.search(l))
CARD = read(KIND, "kit", "CARD.md"); EXAMPLE = read(KIND, "kit", "example", "story.json")
WORDS_KNOW = "\n".join(l for l in section(2).splitlines() if re.match(r"\d\. \*\*(The finding|\*?\*?Script)|2\. |3\. ", l))
PICTURE_KNOW = "\n\n".join(map(without, (section(3), section(4), section(5))))

# ---------- the texts of the agents ----------
WRITER = """You write the words of a short upright video that tells ONE finding from a table of numbers: one voice speaks, charts move under it. You get the idea and the table. You may use ONLY the table's numbers and what its "unsure" allows. No cause, law, name or date that is not in the table, also when you are sure of it: say WHAT happened, never why.

First look for the finding: the largest change, the crossing of two lines, the moment it tipped. It must be true at every point you name.

The script:
- 110 to 135 words in 9 or 10 lines. One line is one or two short sentences and one picture. Code counts them.
- Line 1 carries the finding or a riddle, so odd that one stays. No greeting, no "did you know", no "imagine".
- Then: how it was before; the change, stop by stop; a riddle to the listener ("take a guess"); the turn; one honest line on what the numbers do not say; an end that says something new in a few words.
- Every line follows from the one before. Short spoken sentences, most under 13 words, plain English.
- At most 8 numbers, only years and values of the table, rounded for the ear, written as WORDS: "sixty-five of every hundred", "twenty twelve". Never a digit.
- Only years of the table can be shown. Between two of them say nothing of any single year, and never "every year", "steadily" or "the first time" when the table has holes there.
- Only the spoken words: no heading, no notes.

"plan" is for the agents after you: for each line, the numbers it says with the series and year they come from ("line 4: thirty-nine = coal 2012, 39.24"), and every sum you worked out ("thirteen years = 2025 - 2012")."""
JUDGE = """You check the script of a short data video against its table. You did not write it. Go line by line. For every number, year, comparison and word that claims something ("half", "almost nothing", "only", "never", "more than", "for the first time", "doubled") find the cell of the table that carries it and work the sums out again.

Send it back to the Writer when:
- a number or year is not in the table, is wrongly rounded, or belongs to another series;
- a comparison is not true, or is true only for the points chosen while another point of the table denies it;
- it says something about years the table does not have, gives a cause, or says what "unsure" forbids;
- one cannot understand what is counted (share of what?).
Rounding as one speaks is right. Style, taste and length are not your work. "item": the first words of the line. "fix": the line as it could stand, about as long as it was, numbers as words. Everything carried: an empty list and one short sentence."""
DESIGNER = """You make the picture of a short upright data video. You write ONE file, story.json. Code draws it: posters, charts, movement and subtitles. You cannot run anything and see nothing; code tells you the faults it can measure, and others look at the pictures after you. The card says all that can be drawn; there is nothing else.

You get the script, the seconds of every word, the writer's plan (which number is which cell) and the table. The words are fixed.

First, in your head: one row for each line: what the viewer SEES that proves it, which number lands on which word, which paper. With the voice off, the claim must still be visible. Then write the file.
- "on" is copied from the list of seconds, letter by letter, without the full stop.
- Every number that is said is seen on its word. Every value is a reference like "coal.2012".
- The main chart is a "line" that goes on over several beats with "same"; it needs at least one riddle or pointer. Use three or four different kinds of picture in the film, not one kind only.
- 9 to 14 beats. A line that holds two thoughts gets two beats ("from").
- A title says what is seen now, in the viewer's words, at most two lines of 22 letters; never the result before the voice.
- "hero": the series the strong colour belongs to, all film long; other things that matter are "rival".
- "foot": {"strip": the hero's series} is right for shares and amounts over years.
- "source": short, from the table's sources.
Answer with story.json only: one valid JSON object, double quotes, no comments."""
SEE = """You look at ONE sheet of stills from a short upright data video, before it is made. You did not make it. The yellow number is the second. The words in the dark part below are the subtitles: what the voice says then; the row of small bars or people at the bottom is an ornament made of the same numbers. You also get the script and the table.

First say to yourself what a stranger would understand from each picture. Then send it back to the Designer only for what a viewer on a phone would notice:
- a number, name or title that is not true together with the rest of that picture (an old number under a new title, a wrong year, a wrong unit), or not the table's;
- the title gives the answer away before the voice does;
- what the voice speaks of is not in the picture, or is so small that one has to look for it;
- letters cut off, over each other, or over a line so that they cannot be read;
- the picture is empty, or the same for many stills in a row while the voice goes on to something else.
You see single pictures, not the movement: numbers that are pale are just coming, a "?" stands for a number not said yet: both are right. Taste is not a fault. At most three faults, the worst first. "at": the second. "item": the beat's title. "fix": what to change in story.json, in plain words, for somebody who cannot see it. When the sheet works, give an empty list."""
FINAL = """You are the last pair of eyes on a finished short data video. Nothing is changed any more: you tell the owner what it is. You see one picture a second. You cannot hear it and you never see it move; the measures say how it moves. You get the script and the table.
Look for: a picture that says something else than the words or the table; words cut or too small; a stretch where nothing new comes; the first picture (would one stay?) and the last. At most six faults, the worst first, each with its second and what would mend it.
The feedback for the owner, at most five plain sentences: can somebody who knows nothing follow it without sound; what is best; what is weakest; a mark from 1 to 10 against good data videos; what you could not judge."""
AWAY = "\n\nThe owner is away and nobody answers: never ask him a question, decide it yourself."
def skill():
    def one(id, name, reads, works, gives, text, x, y, kind="one", rule=None, check=None, fixed=(), **k):
        return {"id": id, "name": name, "kind": kind, "model": "sonnet", "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k}
    def code(id, name, tool, reads, works, gives, x, y): return {"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"}
    res = lambda id, name, kind, about, x, y, type="made": {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y}
    return {"resources": [
        res("idea", "The idea", "text", "what the video is about", 0, 60, "variable"), res("numbers", "The numbers", "text", "the table: series, years, sources, what is unsure", 0, 340, "variable"),
        res("script", "Script", "text", "the spoken words, one picture a line", 520, 60), res("plan", "Which number is which cell", "text", "for every line the cells of the table", 520, 340), res("fact_check", "Remarks on the script", "list", "claims the table does not carry", 1040, 200),
        res("seconds", "Seconds of the words", "text", "when every word is said", 1560, 60), res("story", "The story file", "text", "the posters and charts, as data", 2080, 200), res("sheets", "Stills of the draft", "list", "the moments that matter", 2600, 200),
        res("look_check", "Remarks on the pictures", "list", "faults in the stills", 3120, 200), res("video", "The video", "video", "with the narrator's voice when there is one, and subtitles", 3640, 60), res("film_sheet", "The film in pictures", "list", "one picture a second, and how it moves", 3640, 340), res("final_check", "Final remarks", "list", "what the finished film is", 4160, 200)],
        "agents": [
        one("writer", "Finder and writer", ["idea", "numbers"], ["find the finding, write the script, and say which number is which cell"], ["script", "plan"], WRITER, 260, 200, check="data_script", fixed=[("What this kind knows about words", WORDS_KNOW)], effort="high"),
        one("judge", "Number judge", ["numbers", "script", "plan"], ["hold every claim of the script against the table"], ["fact_check"], JUDGE, 780, 200, finds="send_back", back=["writer"], effort="medium"),
        code("narrator", "The narrator's voice", "data_voice", ["script", "fact_check"], ["says the script in one take and finds the second of every word"], ["seconds"], 1300, 60),
        one("designer", "Designer", ["script", "seconds", "plan", "numbers"], ["write story.json for the whole video"], ["story"], DESIGNER, 1820, 200, check="data_story", fixed=[("The card of story.json", CARD), ("What this kind knows about pictures", PICTURE_KNOW), ("A finished example of another story", EXAMPLE)], effort="high"),
        code("draft", "Draws the stills", "data_draft", ["story", "seconds", "numbers"], ["draws the moments that matter"], ["sheets"], 2340, 200),
        one("eyes", "Picture judge", ["script", "numbers", "sheets"], ["look at your sheet and hold it against the words and the table"], ["look_check"], SEE, 2860, 200, kind="crew", rule="one subagent per given picture", finds="send_back", back=["designer"], effort="medium"),
        code("film", "Makes the video", "data_film", ["story", "seconds", "numbers", "look_check"], ["draws every picture of the film and lays the voice under it"], ["video", "film_sheet"], 3380, 200),
        one("last", "Final judge", ["script", "numbers", "film_sheet"], ["look at the whole film and tell the owner what it is"], ["final_check"], FINAL, 3900, 200, kind="crew", rule="one subagent per given picture", finds="tell_me", effort="medium")]}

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
    """what a finished run leaves beside this file"""
    folder = os.path.join(T, "projects", v.split("/")[-1]); d = os.path.join(HERE, "rehearsal" if FREE else "result co2" if "co2" in sys.argv else "result coal"); os.makedirs(d, exist_ok=True)
    def newest(rid): F = os.path.join(folder, "flow", rid); return json.load(open(os.path.join(F, max((x for x in os.listdir(F) if re.fullmatch(r"v\d+\.json", x)), key=lambda x: int(x[1:-5]))), encoding="utf-8"))
    for rid, to in (("script", "script.txt"), ("plan", "plan.txt"), ("seconds", "seconds.txt"), ("story", "story.json"), ("fact_check", "remarks on the script.txt"), ("look_check", "remarks on the pictures.txt"), ("final_check", "final remarks.txt")):
        with open(os.path.join(d, to), "w", encoding="utf-8", newline="\n") as h: h.write(newest(rid)["text"])
    shutil.copyfile(newest("video")["files"][0], os.path.join(d, "video.mp4")); shutil.copyfile(newest("film_sheet")["files"][0], os.path.join(d, "sheet.png"))
    with open(os.path.join(d, "run.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"credits": r["credits"], "steps": {k: {x: s.get(x) for x in ("credits", "seconds", "tries")} for k, s in r["steps"].items()}}, h, indent=1)
    say("left in", d)

if __name__ == "__main__":
    if DO == "call": print(json.dumps(call(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "rehearse" else None), ensure_ascii=False, indent=1)[:20000])
    elif DO == "state": print(json.dumps(run_of(last()), ensure_ascii=False, indent=1)[:20000])
    elif DO == "stop":
        with open(note, encoding="utf-8") as f: end(json.load(f)["pid"])
    elif DO == "skill": d = write_skill(); print("written:", len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
    elif DO in ("real", "rehearse", "go_on"):
        json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)
        if FREE:
            import stand_in
            with open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8") as h: json.dump(stand_in.answers(), h, ensure_ascii=False)
            NUMBERS = read(KIND, "from skill", "order norway", "numbers.json")
        else: key_path()
        if DO != "go_on": write_skill()
        app = start(); say("the copy works on port", PORT, "with STAND-INS" if FREE else "with real models")
        try:
            if DO == "go_on":
                v = last(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]
                if F: [call("/flow/video/go_on", {"video": v, "agent": a}) for a in F]
                else: call("/flow/video/run", {"video": v})
            else:
                say("shape:", call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}, {"op": "numbers", "set": {"asks": 0}}]})["ok"]); v = call("/flow/video/new", {"skill": N, "branch": "main", "title": TITLE})["video"]
                with open(LAST, "w", encoding="utf-8") as h: h.write(v)
                say("the video", v); call("/flow/video/give", {"video": v, "resource": "idea", "material": {"text": IDEA}}); call("/flow/video/give", {"video": v, "resource": "numbers", "material": {"text": NUMBERS}}); call("/flow/video/run", {"video": v})
            r = follow(v); say("the run ended as", r and r["state"]); r and r["state"] == "finished" and leave(v, r)
        finally: end(app.pid); say("the copy is stopped")
    else: print("say what: rehearse | skill | real | go_on | state | call | stop  (real costs credits)")
