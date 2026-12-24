# A WORDS-ON-SCREEN SHORT MADE COMPLETELY BY THE APP'S OWN WORKFLOW: agents on Sonnet 5.6 and three code tools (engine/flow_tools_words.py), in a TEST COPY
# of the app with its own skills, projects, settings and port. No gates. "real" costs credits and one request to the voice service (only the key file's PATH is handed over).
# usage (from the app's folder): python "research/kinds by skill/words on screen/app run/run_in_app.py" rehearse     everything with stand-ins, free
#   ... real     the run with real models      ... go_on     after a break      ... skill     only writes the skill and flow.json      ... state | call <path> ['<json>'] | stop
import os, re, sys, json, time, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, *[".."] * 4)); KIND = os.path.dirname(HERE); DO = sys.argv[1] if len(sys.argv) > 1 else ""; FREE = DO == "rehearse"
sys.path[:0] = [os.path.join(APP, "engine")]; sys.stdout.reconfigure(encoding="utf-8")
T, PORT = os.path.join(APP, "cache", "words app run", "rehearsal" if FREE else "app"), 8792 if FREE else 8791; note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); LAST = os.path.join(T, "video.txt"); N = "Words on Screen"
if "APP_NOTE" not in os.environ and not FREE and DO in ("real", "go_on"):
    # the PATH only, nobody opens the file. Asked in a process of its own: engine/places.py settles on the owner's real folders the moment it is imported before APP_NOTE is set
    KEY_PATH = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'engine'); import voice; sys.stdout.reconfigure(encoding='utf-8'); print(voice.key_file())"], cwd=APP, capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()
os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None)
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), LOGS_HOME=os.path.join(T, "logs"), APP_NOTE=note, LEARN_WAIT="999999", VOICE_CACHE=os.path.join(APP, "cache", "voices"))
for k in ("SKILLS_HOME", "PROJECTS_HOME", "LOGS_HOME"): os.makedirs(os.environ[k], exist_ok=True)
read = lambda *p: open(os.path.join(*p), encoding="utf-8").read()
TITLE = "Cramming loses, by the agents"
IDEA = """Subject: why learning a little on several days beats learning everything in one night. For everybody who ever had an exam. One single thought, argued with the two numbers of the study, and an end that makes the viewer want to do it.
FACTS, checked (nothing else may be claimed as a fact):
- Cepeda and others, 2006, put together the results of hundreds of comparisons of learning in one block against learning spread out in time. Spread out: about 47 percent remembered. In one block: about 37 percent. (Averages over many experiments with word lists and similar; not a promise for one exam.)
- Hermann Ebbinghaus, around 1885, learned lists of nonsense syllables on himself. After one day, learning a list again saved him only about a third of the work. (He measured work saved, on one person: himself. Never say "we forget two thirds in a day".)"""
SKILL = read(APP, ".claude", "skills", "words-on-screen", "SKILL.md"); CARD = SKILL[SKILL.index("## The score"):SKILL.index("## Not proven")]; CARD = re.sub(r"^- (Facts: write|The picture reader|Words painted).*\n", "", CARD, flags=re.M); WAY = re.search(r"^1\. \*\*Read.*?(?=^5\.)", SKILL, re.M | re.S)[0]

WRITER = """You write the words of a short vertical video (about 45 seconds) in which the spoken words themselves are the picture: they appear, grow and act while one voice says them. So write words that can be SEEN.

- 112 to 130 words. Short sentences, 2 to 8 words, with full stops: every full stop is a place where the picture can change.
- The first sentence is a picture or a claim that stops somebody who scrolls. No greeting, no "did you know".
- One thought. It builds: small thing, trouble, a turn, the proof with its numbers, what it means for you. The last sentence is 2 to 5 words and answers the first.
- Concrete verbs that a word can act: fall, stack, crumble, split, grow, vanish, double. One word comes back again and again (the hero).
- At least two numbers that can be compared; write them as they are spoken ("forty-seven percent").
- One place where the voice is silent for a second before the most important word.
- Only facts you were given, worded as carefully as they are given. Study results are "on average" or "across hundreds of comparisons"; name whoever found it only if it helps.
- Plain spoken English. No dashes, no brackets, no signs nobody can speak.

Then direct the voice (a stock voice of the service): one of Charon (informative), Kore (firm), Puck (upbeat), Sulafat (warm), Achird (friendly), Sadaltager (knowledgeable), Algieba (smooth). The style in one or two sentences: natural talking speed, where it is quiet, where it rises.

Answer form, exactly:
Voice: name
Style: ...
## Words
the whole text, nothing else
## Silences
- after "the last words before it": 1.1
(3 to 6 lines: at the turns 0.4 to 0.6, before the most important word 1.0 to 1.2. The words in quotes stand only once in the text. In the middle of a sentence the voice stops only where you write <long pause> into the text.)"""
READER = """You read the script of a short video before the voice is recorded: after you it cannot be changed cheaply. You did not write it. Compare it with the facts that were given.
Send it back to the Writer only for: a claim the facts do not carry, or carry less strongly (numbers, "always", "you will", causes); a number that is wrong; a sentence nobody understands when hearing it once; a beginning that would not stop anybody; an end that has nothing to do with the beginning. At most four faults, each with the exact words to put instead. Taste is not a fault. If it holds, give an empty list."""
COMPOSER = """You make the picture of a short vertical video: the narrator's own words, set large, coming and acting in time with the voice, with a few simple shapes. You write ONE file, the score (JSON); code draws it, puts every word on the moment it is heard and checks it. You get the words as they are spoken, one breath a line, with the silence after each. You cannot see the result; the card says what each thing does, so use it exactly.

How to work:
""" + WAY + """
End screens at full stops, best where the silence after it is longest. Leave out "times"; use no "code" and no "painted".
Give the video its own look: choose one of the colour sets of the card, or your own of the same strength. Say in "title" what it is.
When remarks come back, change what they name and leave the rest as it is.
Answer with the whole score in one ```json block and nothing else."""
JUDGE = """You look at a few screens of a video whose picture is the spoken words. You did not make it. You see each screen at every new word (yellow: the screen's number and the second), and under the pictures the lines of the score they came from, and what code found.
Say to yourself what a stranger sees who has the sound off. Then send back to the Composer only what a viewer would notice:
- a word that is cut, covered, unreadable or too small on a phone (the pictures here are as large as a phone at arm's length);
- lines that lie on each other; a shape over words;
- more than half a second with one small word in an empty picture, when the screen is not meant to be the quiet one;
- a stressed word that is not the one that matters; a little word (and, the, it) that is the largest;
- an act that says the opposite of the word, or that hides it before it was read;
- two screens in a row that look the same.
At most three faults, the worst first. In "item" write exactly: Screen and its number. In "fix" say what to write instead, in the words of the score. Small matters of taste are not faults. If the screens work, give an empty list."""
LAST_EYES = """You look at a part of the finished film, one picture a second, with what code measured. You did not make it. You see single pictures, never the movement, and you hear nothing: say so when it matters.
Name for the owner, at most four lines: what works, what is weak (a second in which nothing can be read, neighbours that look the same, a hole), each with its second. Faults that a viewer would certainly notice go into the list, with the second and what to change."""

def skill():
    def one(id, name, reads, works, gives, text, x, y, kind="one", rule=None, check=None, fixed=(), **k):
        st = {"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}
        return {"id": id, "name": name, "kind": kind, "model": "sonnet", "reads": reads, "steps": [st], "instructions": text, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k}
    def code(id, name, tool, reads, works, gives, x, y): return {"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"}
    res = lambda id, name, kind, about, x, y, type="made": {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y}
    return {"resources": [
        res("idea", "Idea and facts", "text", "what the video is about, and the facts it may use", 0, 200, "variable"),
        res("script", "Script", "text", "the words, how they are spoken, and where the voice is silent", 520, 200), res("script_check", "Remarks on the script", "list", "faults of the script", 1040, 60),
        res("spoken", "Voice and word times", "text", "the voice, and when each word is heard", 1560, 200), res("score", "Score", "text", "every screen: its words, look, acts", 2080, 200),
        res("looks", "Pictures of the screens", "list", "every screen at every new word", 2600, 200), res("look_check", "Remarks on the screens", "list", "faults in the pictures", 3120, 60),
        res("seconds", "The film, second by second", "list", "a picture a second, and what was measured", 3640, 380), res("video", "The video", "video", "the finished film with the voice", 3640, 200), res("film_check", "Remarks on the film", "list", "what is good and weak", 4160, 380)],
        "agents": [
        one("writer", "Writer", ["idea"], ["write the words and direct the voice"], ["script"], WRITER, 260, 200, check="ws_script", effort="medium"),
        one("reader", "First reader", ["idea", "script"], ["hold the script against the facts"], ["script_check"], READER, 780, 60, finds="send_back", back=["writer"], effort="medium"),
        code("speaker", "Makes the voice", "ws_voice", ["script", "script_check"], ["makes the voice once, times every word, sets the silences"], ["spoken"], 1300, 200),
        one("composer", "Composer", ["script", "spoken"], ["write the score of the whole video"], ["score"], COMPOSER, 1820, 200, check="ws_score", fixed=[("The card for scores", CARD)], effort="high"),
        code("look", "Draws the screens", "ws_look", ["spoken", "score"], ["draws every screen at every new word"], ["looks"], 2340, 200),
        one("judge", "Picture judge", ["looks"], ["look at your screens"], ["look_check"], JUDGE, 2860, 60, kind="crew", rule="one subagent per given picture", finds="send_back", back=["composer"], effort="low"),
        code("film", "Makes the film", "ws_film", ["spoken", "score", "look_check"], ["makes the film with the voice and measures it"], ["video", "seconds"], 3380, 200),
        one("eyes", "Last eyes", ["seconds"], ["look at your part of the film"], ["film_check"], LAST_EYES, 3900, 380, kind="crew", rule="one subagent per given picture", finds="tell_me", effort="low")]}
def stand_in():
    """free answers that make the usual mistakes once: a script with too few words, a score with a wrong word"""
    sp = read(KIND, "voice", "spoken 2.txt").strip(); st = "A warm friend telling you a secret with a small smile; natural talking speed, lively, clear stress on the important words; short pauses between sentences; at the end soft and encouraging."
    sc = f'Voice: Sulafat\nStyle: {st}\n## Words\n{sp}\n## Silences\n- after "the truth": 0.6\n- after "go on": 0.7'; put = lambda r, t: f"=== {r} ===\n{t}"; d = json.loads(read(KIND, "from skill", "haiku 1", "score.json")); d.pop("times", None); w = json.loads(json.dumps(d)); w["screens"][0]["lines"][0] = "Wrong words"
    ok = json.dumps({"issues": [], "feedback": "stand-in: works"}); js = lambda x: put("score", "```json\n" + json.dumps(x, ensure_ascii=False) + "\n```")
    return {"real": ["ws_voice", "ws_look", "ws_film"], "hooks": True, "writer.0": [put("script", sc.replace(sp, "Too short.")), put("script", sc)], "reader.0": ok, "composer.0": [js(w), js(d), js(d), js(d)], "judge.0": ok, "eyes.0": ok}

# ---------- the copy of the app ----------
def say(*a):
    t = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a); print(t, flush=True)
    with open(LOG, "a", encoding="utf-8") as f: f.write(t + "\n")
def call(path, body=None):
    k = json.load(open(note, encoding="utf-8")); q = urllib.request.Request(k["address"] + path, None if body is None else json.dumps(body).encode(), {"X-Key": k["key"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(q, timeout=60) as a: return json.loads(a.read() or b"null")
    except urllib.error.HTTPError as e: raise RuntimeError(f"{path}: {e.code} {e.read().decode('utf-8', 'replace')[:600]}")
def run_of(v): return call("/flow/video?name=" + urllib.parse.quote(v))["run"]
def start():
    app = subprocess.Popen([sys.executable, os.path.join(APP, "engine", "app.py"), "--no-open", "--port", str(PORT)], env={**os.environ, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PYTHONIOENCODING": "utf-8"}, cwd=APP, stdout=open(os.path.join(T, "app out.txt"), "a", encoding="utf-8"), stderr=subprocess.STDOUT, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    for _ in range(240):
        time.sleep(0.25)
        try: call("/videos"); return app
        except (OSError, ValueError, KeyError, RuntimeError): pass
    app.kill(); raise SystemExit("the test copy did not start")
def follow(v, minutes=300):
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
        time.sleep(2)
def write_skill():
    import flow_skill as FS
    if not os.path.abspath(FS.path(N)).startswith(os.path.abspath(T)): raise SystemExit('stop: the skill would be written outside the test copy')
    d = skill()
    for x in d["agents"]: x["kind"] == "crew" and len(x["instructions"]) > 20000 and sys.exit(f"{x['id']}: too long for a command line")
    for f in [FS.path(N)]: os.path.isfile(f) and os.remove(f)                  # only in the test copy's own folder
    FS.new(N, d); json.dump({"name": N, **d}, open(os.path.join(HERE, "flow.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return d

if __name__ == "__main__":
    do = DO
    if do == "call": print(json.dumps(call(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 else None), ensure_ascii=False, indent=1)[:20000])
    elif do == "state": print(json.dumps(run_of(open(LAST, encoding="utf-8").read().strip()), ensure_ascii=False, indent=1)[:20000])
    elif do == "stop": import signal; os.kill(json.load(open(note, encoding="utf-8"))["pid"], signal.SIGTERM)
    elif do == "skill": d = write_skill(); print("written:", len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
    elif do not in ("real", "rehearse", "go_on"): print("say what: rehearse | skill | real | go_on | state | call | stop")
    else:
        json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); not FREE and json.dump({"voice_key_file": KEY_PATH.replace("\\", "/")}, open(os.path.join(T, "state", "settings.json"), "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)
        if do != "go_on": write_skill()
        if FREE: os.environ['FLOW_STAND_IN'] = os.path.join(T, 'answers.json'); json.dump(stand_in(), open(os.environ['FLOW_STAND_IN'], 'w', encoding='utf-8'))
        app = start(); say("the copy works on port", PORT)
        try:
            if do == "go_on":
                v = open(LAST, encoding="utf-8").read().strip(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]
                if F: [call("/flow/video/go_on", {"video": v, "agent": a}) for a in F]
                else: call("/flow/video/run", {"video": v})
            else:
                say("shape:", call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}]})["ok"])
                v = call("/flow/video/new", {"skill": N, "branch": "main", "title": TITLE})["video"]; open(LAST, "w", encoding="utf-8").write(v); say("the video", v)
                call("/flow/video/give", {"video": v, "resource": "idea", "material": {"text": IDEA}}); call("/flow/video/run", {"video": v})
            r = follow(v); say("the run ended as", r and r["state"])
        finally:
            app.terminate(); say("the copy is stopped")
