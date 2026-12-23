# A MAP STORY MADE BY THE APP'S OWN WORKFLOW (23 December 2026): five agents, all Sonnet 5.6 (two of them crews that look at pictures), and three code tools, one of them the narrator's voice
# (engine/flow_tools_map.py). It starts a TEST COPY of the app (engine/app.py) with its own skills folder, its own PROJECTS folder, its own note and port 8781.
# No gates. Without a word behind it, this COSTS CREDITS.
# usage (from the app's folder):  python "research/kinds by skill/map story/app run/run_in_app.py" rehearse     the whole run with stand-in agents (stand_in.py): costs nothing, the film is real
#                                 ... rehearse voice   the same with the words and the film of remake/argument and a voice that is there already (VOICE_STANDIN=replay): costs nothing, the film speaks
#                                 ... skill        only writes the skill and flow.json (the workflow as data) and says whether the engine accepts it: free
#                                 ... real         the real run: the copy + the skill + a video, followed to its end
#   beside it, while it works:    ... state | call <path> ['<json>'] | stop          (put "rehearse" behind it for the rehearsal's copy)
#   after a break:                ... go_on        starts the copy again and goes on with the last video; nothing that is paid is lost
# The engine knows only Opus and Sonnet (engine/flow_skill.py MODELS): Haiku cannot be chosen, not even for the judges.
import os, re, sys, json, time, shutil, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.dirname(HERE); APP = os.path.abspath(os.path.join(KIND, "..", "..", "..")); PORT = 8781
DO = sys.argv[1] if len(sys.argv) > 1 else ""; FREE = "rehearse" in sys.argv[1:]; SPEAKS = FREE and "voice" in sys.argv[1:]
T = os.path.join(APP, "cache", "kinds by skill", "map story", "rehearsal" if FREE else "app"); note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); LAST = os.path.join(T, "video.txt"); N = "Map Story"
TITLE = "The detour round Africa"; os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, PHONE_BIND="127.0.0.1", LEARN_WAIT="999999")
os.environ.pop("VOICE_STANDIN", None)
if FREE:                                                                      # no voice is asked for: the service is refused, or a take that is there is handed back
    os.environ.update(FLOW_STAND_IN=os.path.join(T, "answers.json"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="replay:" + os.path.join(KIND, "remake", "voice", "voice.wav") if SPEAKS else "limit")
sys.path[:0] = [os.path.join(APP, "engine"), HERE]; sys.stdout.reconfigure(encoding="utf-8")
def read(*p):
    with open(os.path.join(APP, *p), encoding="utf-8") as f: return f.read()

# ---------- what is given for this video ----------
IDEA = """The detour round Africa. A ship goes from Shanghai to Rotterdam. The short way leads through the Suez Canal. When the canal is closed, the ship has to go round the whole of Africa. How much longer is that, and what does one thin line in the desert decide? For somebody who has never thought about it."""
def facts():
    """the checked facts of tests/facts: section 1 of FACTS.md, and the lines of facts.json with their sources, the ways of the ship as short lists of points"""
    D = json.loads(read(KIND, "tests", "facts", "facts.json"))["detour"]; M = read(KIND, "tests", "facts", "FACTS.md"); sec = re.search(r"^## 1\..*?(?=^## 2\.)", M, re.M | re.S)[0].strip()
    way = lambda k: "\n".join(f"[{p['lon']}, {p['lat']}] {p['place']}" for p in D[k])
    return ("Marks: PAGE SAYS = read on the page named; WORKED OUT = counted from the others; FROM MEMORY = not looked up.\n\n## The facts\n" + "\n".join(f"- {x['fact']}: {x['value']} ({x['mark']}; {x['source']})" for x in D["facts"]) + "\n\n## Notes of who checked them\n" + "\n".join(sec.splitlines()[1:])
            + "\n\n## The way through Suez, point by point, [longitude, latitude] (FROM MEMORY)\n" + way("route_suez") + "\n\n## The way round the Cape, point by point, [longitude, latitude] (FROM MEMORY)\n" + way("route_cape"))

# ---------- what the film writer knows ----------
def section(n):
    """one part of .claude/skills/map-story/SKILL.md by its number; "" when the skill or the part is not there"""
    f = os.path.join(APP, ".claude", "skills", "map-story", "SKILL.md")
    if not os.path.isfile(f): return ""
    with open(f, encoding="utf-8") as h: m = re.search(rf"^## {n}\. .*?(?=^## |\Z)", h.read(), re.M | re.S)
    return m[0].strip() if m else ""
CANNOT = re.compile(r"\bMS/|map\.mjs|\.py\b|\*\*`(sheet|stills)`", re.I)      # what speaks of commands and paths: these agents have none
def without(t): return "\n".join(l for l in t.splitlines() if not CANNOT.search(l)).strip()
def skill_text():
    """for the film writer: the way of working, the picture's rules, the recipes, the traps, without commands and paths"""
    t = "\n\n".join(x for x in map(without, map(section, (2, 3, 4, 5))) if x); return (t, True) if t else ("(The skill of this kind is not there: work from the card and your instructions.)", False)
def words_text():
    """for the script writer: of the way of working and the picture's rules only what concerns words"""
    pick = lambda t, *keys: "\n".join(l for l in without(t).splitlines() if any(k in l for k in keys)); return "\n".join(x for x in (pick(section(2), "**Facts first", "**Script**", "**Plan**"), "What the picture needs from the words:", pick(section(3), "**First second", "**Something new", "One joke", "**Last picture")) if x)
CARD = re.split(r"^## Commands", read(KIND, "tool", "CARD.md"), flags=re.M)[0].strip()

# ---------- the texts of the agents ----------
WRITER = """You write the words of a short upright video that is told on a map: one voice speaks, a map moves under it. You get the idea and a list of checked facts. You may use ONLY these facts. A number, a date, a name or a cause that is not in the list does not go into the script, also when you are sure of it.

The script:
- 130 to 155 words. Count them; code counts them too.
- Sentence 1 shows something odd that can be SEEN on a map, within the first 10 words. No greeting, no "did you know", no "imagine".
- One line of thought: the simple way, what breaks it, what follows, what it means for a person. Every sentence follows from the one before ("so", "but", "now").
- One new thing in a sentence, and it is a thing with a place: somewhere the camera can go, a line that can be drawn, a land that can be coloured. At least two thirds of the sentences name a place or a way.
- Short spoken sentences, most under 14 words, plain English. Two to four numbers in the whole script, rounded as one says them ("about 6,000 kilometres"). Numbers in digits.
- Where the facts disagree, use the words the notes recommend, or leave it out.
- The last sentence says what it means for somebody. It does not ask for anything and does not repeat.
- Only the spoken words: no heading, no title, no notes for the picture.

The facts it uses, for the agents after you:
## Facts
- "the words of the script": the fact, its number exactly as given (the source)
one line for every claim in the script
## Places
- Name: [longitude, latitude], what is there
one line for every place the script names, east and north are plus. Take the points from the given lists where they are there; a well known city or cape you may place yourself: write "own knowledge" behind it. For a long way write which given list it is, do not copy the points."""

FACT_JUDGE = """You check the script of a short map video against the facts that were given for it. You did not write it. Go through the script sentence by sentence. For every number, date, name, cause and comparison find the line in the given facts that carries it, and work out sums again.

Send it back to the Writer when:
- a claim is not carried by the given facts, or says more than they say (also a hidden one: "always", "the only", "most", "because", costs or prices nobody gave);
- a number is wrong, wrongly rounded, or compares two things that are not alike;
- the facts disagree and the script takes one side as certain;
- a place in the list lies wrong: longitude and latitude changed over, a wrong sign, or more than 1 degree away.
Rounding as one speaks is right ("about 6,000" for 5,926). Common words that claim nothing need no source. Style and taste are not your work, neither is the number of words.
"item": the first words of the sentence. "fix": the sentence as it could stand, about as long as it was. Everything carried: an empty list, and one short sentence that says so."""

FILM = """You make the picture of a short upright video told on a map. You write ONE film file (JSON). Code draws it: a globe, a camera, things on the map, and the subtitles by itself. You cannot run anything and see nothing; code tells you the faults it can measure, and others look at the pictures after you. The card says all that can be drawn; there is nothing else. Where your own resources speak of commands or of looking at sheets: that is done for you.

You get the script, the second of every word, the facts it uses and the given lists of points. The words are fixed.

First, in your head: one row for each sentence: what is SEEN that proves it, where the camera is, which word starts it. Then write the file.
- Tie everything to words of the narration ("Suez", "ship#2", "Cape-0.3"), written exactly as in the list of seconds, never to bare seconds, except 0 for the first camera and what must be there in the first picture.
- Second 0 already shows the subject and something on it. The first new thing comes within 1.5 seconds.
- Something new every 2 to 3 seconds: a line grows, a land is coloured, a name comes, a number counts, the camera goes. No stretch of 4 seconds without it.
- A thing comes ON the word that says it, and goes ("until") when the story leaves it. At most three labels or numbers at a time. A label is a name or a number, never the sentence: the subtitles say that already.
- One colour for one meaning, the same to the end.
- The camera: wide so that one knows where one is, near to see it, wide again for what it means. What is talked about fills the picture. 6 to 11 moves; each ends before the next begins: compare the seconds in the list, "at" plus "take".
- A way that is compared with another stays on the map, paler or thinner, so that both can be seen together once.
- A long way with many given points: put it into "lines" and take all the points that keep it off the land; "by" makes it reach a point on its word.
- Words of the picture inside x 40 to 1040 and y 180 to 1150. Before you answer, think for each label: where is the camera then, and is the place inside the picture?

Answer with the film file only: valid JSON (double quotes, no comments, no comma after the last one, never the sign <). "words" is "words.json"."""

SEE = """You look at one sheet from a short upright video that is told on a map, before it is made. You did not make it. The sheet shows one picture a second, in rows from left to right; above each stands its second in yellow, below it in white what the voice says in that second. The large words low in the pictures are the subtitles. Red lines at the bottom of the sheet are faults code has measured. You also get the whole script.

First say to yourself, for each picture, what a stranger would see. Then hold it against the words. Send it back to the Film writer only for what a viewer on a phone would notice:
- a red card: the film cannot be made. Give its lines word for word;
- the words speak of something that is not in the picture, is cut off, covered, or so small or pale that one has to look for it; or the picture shows the opposite;
- a label, number or sign that is cut, lies over another one or over the subtitles, stands at the wrong place, or stays when the story has gone on;
- a ship's way over land, a wrong country coloured, a line that ends in nothing. (A ship inside the Suez Canal is right, although the map shows land there and code calls it a fault.)
- three or more pictures in a row that are the same, or nearly;
- a picture where one cannot tell what part of the world it is, and nothing says it.
You see single pictures, not the movement: things that are half there may be coming. Taste is not a fault. At most four faults, the worst first.
"agent" is film_writer. "at": the second. "item": the thing. "fix": what to change, in plain words, for somebody who cannot see it: where it is now, where it should be, larger or smaller, sooner or later, on which word. When the sheet works, give an empty list."""

FINAL = """You are the last pair of eyes on a finished short map video. Nothing is changed any more: you tell the owner what it is. You see one picture a second of the whole film, nine to a page, each with its second. You cannot hear it: the measures say whether it has a voice; never judge the sound. You get the script, the facts it uses, and what code measured. You never see it move: do not judge how it moves, only repeat what the measures say when they name a jump, a stutter or a standing picture. Words "read by code" from the pictures are often misread: believe the pictures.

Look for: a claim the picture does not show or contradicts; words cut, covered or too small; a stretch where nothing new comes; a picture that cannot be placed; a number that is not the script's; the first picture (does it make one look?) and the last.
At most six faults, the worst first, with their second, and what would mend each.
The feedback for the owner, at most five plain sentences: can somebody who knows nothing follow it without sound; what is best; what is weakest; a mark from 1 to 10 against good map videos he may know; what you could not judge."""

AWAY = "\n\nThe owner is away and nobody answers: never ask him a question, decide it yourself."      # the engine offers every agent two questions to him; one without a guess would stop the run
def skill():
    def one(id, name, reads, works, gives, text, x, y, kind="one", rule=None, check=None, fixed=(), **k):
        return {"id": id, "name": name, "kind": kind, "model": "sonnet", "reads": reads, "steps": [{"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}], "instructions": text + AWAY, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k}
    def code(id, name, tool, reads, works, gives, x, y): return {"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"}
    res = lambda id, name, kind, about, x, y, type="made": {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y}
    return {"resources": [
        res("idea", "The idea", "text", "what the video tells", 0, 60, "variable"), res("facts", "The given facts", "text", "checked facts with their sources, and points on the map", 0, 340, "variable"),
        res("script", "Script", "text", "the spoken words, nothing else", 520, 60), res("facts_used", "Facts and places of the script", "text", "each claim with its source, each place with [longitude, latitude]", 520, 340), res("fact_check", "Remarks on the facts", "list", "claims that are not carried", 1040, 200),
        res("seconds", "Seconds of the words", "text", "when every word begins", 1560, 60), res("film", "Film file", "text", "the JSON the map is drawn from", 2080, 200), res("sheets", "Sheets of the draft", "list", "one picture a second, and what code measured", 2600, 200),
        res("look_check", "Remarks on the pictures", "list", "faults in the pictures", 3120, 200), res("video", "The video", "video", "with the narrator's voice when there is one, and subtitles", 3640, 60), res("measures", "Measures of the film", "text", "how it moves, by numbers", 3640, 340), res("final_check", "Final remarks", "list", "what the finished film is", 4160, 200)],
        "agents": [
        one("writer", "Researcher and writer", ["idea", "facts"], ["write the script from the given facts, and list what it uses"], ["script", "facts_used"], WRITER, 260, 200, check="map_script", fixed=[("What this kind knows about words", words_text())], effort="medium"),
        one("fact_judge", "Fact judge", ["facts", "script", "facts_used"], ["hold every claim of the script against the given facts"], ["fact_check"], FACT_JUDGE, 780, 200, finds="send_back", back=["writer"], effort="medium"),
        code("narrator", "The narrator's voice", "map_voice", ["script", "fact_check"], ["says the script in one take and times every word; without a voice it estimates the seconds"], ["seconds"], 1300, 60),
        one("film_writer", "Film writer", ["script", "seconds", "facts_used", "facts"], ["write the film file of the whole video"], ["film"], FILM, 1820, 200, check="map_plan", fixed=[("The skill of this kind", skill_text()[0]), ("The card of the film file", CARD)], effort="high"),
        code("draft", "Draws the draft", "map_draft", ["seconds", "film"], ["measures the film file and draws one picture a second"], ["sheets"], 2340, 200),
        one("picture_judge", "Picture judge", ["script", "sheets"], ["look at your sheet and hold it against the words"], ["look_check"], SEE, 2860, 200, kind="crew", rule="one subagent per given picture", finds="send_back", back=["film_writer"], effort="medium"),
        code("shoot", "Makes the video", "map_film", ["seconds", "film", "look_check"], ["draws every picture of the film and measures how it moves"], ["video", "measures"], 3380, 200),
        one("final_judge", "Final judge", ["script", "facts_used", "video", "measures"], ["look at the whole film and tell the owner what it is"], ["final_check"], FINAL, 3900, 200, kind="crew", rule="one subagent per given video", finds="tell_me", effort="medium")]}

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
    """what a finished real run leaves beside this file: the video, the film file, the script, and who cost what"""
    folder = os.path.join(T, "projects", v.split("/")[-1]); d = os.path.join(HERE, "result"); os.makedirs(d, exist_ok=True); newest = lambda rid: max((os.path.join(folder, "flow", rid, x) for x in os.listdir(os.path.join(folder, "flow", rid)) if re.fullmatch(r"v\d+\.json", x)), key=lambda p: int(re.search(r"v(\d+)\.json$", p)[1]))
    for rid, to in (("script", "script.txt"), ("facts_used", "facts used.txt"), ("film", "film.json"), ("measures", "measures.txt"), ("final_check", "final remarks.txt")):
        with open(newest(rid), encoding="utf-8") as f: t = json.load(f)["text"]
        with open(os.path.join(d, to), "w", encoding="utf-8", newline="\n") as h: h.write(t)
    with open(newest("video"), encoding="utf-8") as f: shutil.copyfile(json.load(f)["files"][0], os.path.join(d, "video.mp4"))
    with open(os.path.join(d, "run.json"), "w", encoding="utf-8", newline="\n") as h: json.dump({"credits": r["credits"], "steps": {k: {x: s.get(x) for x in ("credits", "seconds", "tries")} for k, s in r["steps"].items()}}, h, indent=1)
    say("left in", d)

if __name__ == "__main__":
    if DO == "call": print(json.dumps(call(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "rehearse" else None), ensure_ascii=False, indent=1)[:20000])
    elif DO == "state": print(json.dumps(run_of(last()), ensure_ascii=False, indent=1)[:20000])
    elif DO == "stop":
        with open(note, encoding="utf-8") as f: end(json.load(f)["pid"])
    elif DO == "skill": d = write_skill(); print("written:", len(d["agents"]), "agents and tools,", len(d["resources"]), "resources; the skill map-story", "is in it" if skill_text()[1] else "is MISSING, a placeholder stands for it")
    elif DO in ("real", "rehearse", "go_on"):
        json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)
        if FREE:
            import stand_in
            with open(os.environ["FLOW_STAND_IN"], "w", encoding="utf-8") as h: json.dump(stand_in.speaking(read(KIND, "remake", "script.txt"), json.loads(read(KIND, "remake", "argument", "film voice.json"))) if SPEAKS else stand_in.answers(json.loads(read(KIND, "tests", "facts", "facts.json"))["detour"]), h, ensure_ascii=False)
        else: key_path()
        if DO != "go_on": write_skill()
        app = start(); say("the copy works on port", PORT, "with STAND-INS" if FREE else "with real models", "| the skill map-story", "is in it" if skill_text()[1] else "is MISSING (a placeholder)")
        try:
            if DO == "go_on":
                v = last(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]
                if F: [call("/flow/video/go_on", {"video": v, "agent": a}) for a in F]
                else: call("/flow/video/run", {"video": v})
            else:
                say("shape:", call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}, {"op": "numbers", "set": {"asks": 0}}]})["ok"]); v = call("/flow/video/new", {"skill": N, "branch": "main", "title": TITLE})["video"]
                with open(LAST, "w", encoding="utf-8") as h: h.write(v)
                say("the video", v); call("/flow/video/give", {"video": v, "resource": "idea", "material": {"text": IDEA}}); call("/flow/video/give", {"video": v, "resource": "facts", "material": {"text": facts()}}); call("/flow/video/run", {"video": v})
            r = follow(v); say("the run ended as", r and r["state"]); r and r["state"] == "finished" and not FREE and leave(v, r)
        finally: end(app.pid); say("the copy is stopped")
    else: print("say what: rehearse | skill | real | go_on | state | call | stop  (real costs credits)")
