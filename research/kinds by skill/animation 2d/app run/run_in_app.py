# A 2D EXPLAINER MADE COMPLETELY BY THE APP'S OWN WORKFLOW, all agents Sonnet 5.6, three of them crews, and four code tools (engine/flow_tools_explainer.py).
# It starts a TEST COPY of the app (engine/app.py) with its own skills, projects, note, settings and port. No gates. This costs credits and one voice take.
# usage (from the app's folder): python "research/kinds by skill/animation 2d/app run/run_in_app.py"     the copy + the skill + a video + the run, followed to its end
#   ... state | call <path> ['<json>'] | stop      beside it, while it works
#   ... go_on                                      starts the copy again and goes on with the last video (after a break)
#   ... skill                                      only writes the skill and flow.json, without a model
import os, re, sys, json, time, subprocess, urllib.request, urllib.parse, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); KIND = os.path.dirname(HERE); APP = os.path.abspath(os.path.join(KIND, "..", "..", "..")); T, PORT = os.environ.get("EX_RUN_HOME") or os.path.join(APP, "cache", "explainer app run", "app"), 8776
note = os.path.join(T, "state", "app.json"); LOG = os.path.join(T, "run log.txt"); LAST = os.path.join(T, "video.txt"); N = "2D Explainer"
IDEA = os.environ.get("EX_IDEA") or "Why do we get goosebumps?"
sys.stdout.reconfigure(encoding="utf-8"); os.makedirs(os.path.dirname(note), exist_ok=True); os.environ.pop("FLOW_STAND_IN", None); sys.path[:0] = [os.path.join(APP, "engine")]
KEY = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'engine'); import voice; print(voice.key_file())"], capture_output=True, text=True, encoding="utf-8", cwd=APP, env={k: v for k, v in os.environ.items() if k != "APP_NOTE"} | {"PYTHONIOENCODING": "utf-8"}).stdout.strip()      # the PATH only: the copy has settings of its own
os.environ.update(SKILLS_HOME=os.path.join(T, "skills"), PROJECTS_HOME=os.path.join(T, "projects"), APP_NOTE=note, LEARN_WAIT="999999"); [os.makedirs(os.environ[k], exist_ok=True) for k in ("SKILLS_HOME", "PROJECTS_HOME")]
read = lambda *p: open(os.path.join(KIND, *p), encoding="utf-8").read()

# ---------- what the skill explainer-2d knows, for agents that cannot run code ----------
CARD = read("CARD.md"); CARD = "THE CARD OF THE DRAWING KIT\n" + CARD[CARD.index("## Picture and clock"):CARD.index("## From scene to scene")].replace("Subtitles come by themselves", "The subtitles are laid on by themselves"); CARD = re.sub(r"```js\nscene\(from.*?```\n", "", CARD, count=1, flags=re.S)
GOOD = """WHAT A GOOD PICTURE OF THIS KIND HAS
- With the sound off it SAYS the sentence. A noun beside a word is decoration; draw the verb. "Ice cannot hold air" = a block of ice with arms, and a bubble that slips out of its hug.
- Large: the main thing is 600 to 950 points high or fills the width of 1080. The whole upright picture (1080 x 1920) is filled, also the part under the subtitles.
- The band y 1385 to 1515 belongs to the subtitles: no face, no label, no point of the picture there.
- One main movement at a time, and it happens ON the word that says it. First the cause, then the effect. After a great moment half a second of rest.
- Somebody feels it: one main actor with a face goes through the whole video, with one wish and one enemy; his face and body change with what happens.
- A colour means the same in every picture. The same thing looks the same in every picture.
- Neighbouring pictures differ in size, place or colour. The kinds of picture, mixed: the actor in its place; a very close face; inside (cut open, dived into, enlarged); two things compared; a joke that is also true.
- The first picture shows the actor and the trouble at once. The last one shows the actor again, changed.
- At most 6 labels in the video, of 1 to 3 words, never the word that is just spoken."""
CANDO = """WHAT CAN BE DRAWN (by code; no photos, no 3D)
Places: outdoors (any season, any hour of the day), under the ground, room, kitchen, city, under water, space, a sheet of paper or a school board for diagrams, inside a blood vessel; or an own simple place.
Actors: people (walk, wave, point, shiver, think, cheer, sit, jump, fall, laugh, are startled ...; hats, scarf, glasses, coat), dogs, cats, bears, foxes, birds, trees; and ANY drawn thing with a face, arms and legs. Moods: calm happy joy sad worried scared shocked angry cold sleepy proud think.
Things: house car phone cup book lamp window bulb clock battery magnifier heart brain lungs fridge plant thermometer bottle germ globe pot cloud bed, sun, drops, snow, rain; and own things from simple forms.
The unseen: dive into a thing and out again, cut it open, an enlarged round window, pipes with something flowing, a chain that tears, living cells, ice crystals, a level that rises, heat, flames, sparks, a wire with current, gears.
Signs: a label with a line, a counting number, cross, tick, ring, thought bubble with a picture in it, two pictures one above the other, thermometer, clock, calendar.
Not possible: likenesses of real people, crowds of detailed people, hands doing fine work, written pages."""

WRITER = """You write the words of a vertical animated explainer of 45 to 52 seconds, spoken by one warm voice.

- 12 or 13 sentences, 122 to 142 words in all, 5 to 15 words in a sentence. One sentence is one picture idea.
- Line 1 is a small riddle, a threat or an odd fact about something everybody knows. No greeting, no "did you know", no "imagine".
- Then a chain of "but" and "so": what is odd about it, how it works inside, why it is so, what follows. Every sentence causes or answers the next.
- Every sentence has a verb that can be SEEN: something pulls, runs, melts, hides, pushes. No sentence that only states a feeling or a general truth.
- Spoken to one person ("you"), plain words a child of ten knows, numbers written as words. Contractions are fine.
- The last line pays off the first and makes one smile.
- Only what you know to be true beyond doubt. Where there are exceptions say "can", "most", "many". Not a word about studies.

Answer with the sentences only, one a line, no numbers before them, no title."""

DIRECTOR = """You turn the words of a short animated explainer into its pictures. Other agents draw exactly what you write and have only your plan; each shot is drawn by somebody who sees no other shot. Be exact and short.

First "## Cast": the things and places that come more than once, 4 to 8 of them, one line each: "- name: what it is, its form and colours, its character". Names are one small word. The main actor first. A person belongs here with hair, skin and clothes.
Then "## Colours": 5 or 6 colours with ONE meaning each.
Then 16 to 24 shots. A shot is one picture that lasts 1 to 5 seconds. Its heading names the word with which it begins: the number of the line, a colon, the word as it stands in that line. A sentence with two beats is two shots, divided at the word where something new is seen. For every shot:

## Shot 7 | 3:thousands
Seen: who and what, in which place, how large (in points of the picture, 1080 wide and 1920 high), what stands in front of what
Happens: on the word "...": what changes, from what to what; then who reacts and how
Mood: the face of the actor before and after
View: whole, close or inside; from which picture it comes over: a hard cut, or a dive into a named spot
Label: its words and on which word, or none

Before you answer ask of every shot: with the sound off, does it say the sentence? What is different before the word and after it? Is it another picture than the one before? Two alike: change one."""

JUDGE = """You check the plan of a short animated explainer before anything is drawn. You did not make it. Nobody has drawn a picture yet.

Go through it shot by shot with the words beside it:
1. Is it true? The picture must not show something false (a wrong order of cause and effect, a wrong part of the body, a thing where it is not).
2. Sound off: would a stranger know from the picture what the sentence says? If it only shows the noun, say which verb to draw and how.
3. Is there a change on a word, and is it the right word?
4. Three shots in a row that would look alike (same place, same size)? Say which one becomes what.
5. Is the main actor in the first and the last shot, changed at the end?
6. Can it be drawn with what is listed as possible? Is anything important tiny, or in the band of the subtitles (y 1385 to 1515)?

Send back only what makes the video wrong, unclear or dull: at most eight faults, the worst first. Say which shot, and exactly what to write instead. Small matters of taste are not faults. If the plan holds, give an empty list."""

CASTER = """You draw the cast of an animated explainer as JavaScript functions: the actors, things and places that all shots share. Others will call your functions in their shots; they see only your code. You cannot see the result; a card says what you can call.

- One function for each line of the plan's "## Cast", with exactly its name in small letters. An actor or thing: function hero(g, t, o = {}) { ... }. It takes x, y (where it STANDS, the ground under it), a size (h or s), and passes on what the card's man() or alive() take: face, do, turn, go, hold. Give every one a default, so that hero(g, t, { x: 540, y: 1310 }) already works. Write its id into it.
- A place: function kitchenview(g, t, o, act) { ... }: it paints the whole picture, then calls act(g, L) for what stands in it. Ground first, down to y 1920.
- Use the ready things of the card wherever they fit (man, alive, beast, thing, outdoors, room ...) and only draw by hand what they cannot give: then with an ink line (the usual one), 3 to 12 simple forms, one darker side (shade: true). A drawing by hand is made round its own 0, 0 inside g.at.
- A face stands where the drawing has room for it: not over an edge, not under the arms.
- Do not use names of the kit for your own functions. Plain function declarations at the beginning of a line, no classes, nothing outside functions except constants.
- For every one of them also a function that shows it for the check, two seconds long, t from 0 to 2, filling the whole picture: function show_hero(g, t) { g.fill(["#cfe8f5", "#eef6fa"]); g.ground(1310, "#b9d6a0"); hero(g, t, { x: 540, y: 1310, face: { mood: t < 1 ? "calm" : "shocked" }, do: t < 1 ? [] : [cheer(1, t)] }); }

Answer with one JavaScript block, and after it one line for each function: how to call it, how large it is at its default, where its hands and top are."""

SEECAST = """You look at one drawing that an animated explainer will use again and again. The sheet shows six moments of it. You did not make it.

Send it back to the Cast builder only for what a viewer would notice:
- a red picture: the code does not run (give the error word for word);
- it cannot be recognised as what its name says, or it looks broken: parts that do not join, arms growing out of the face, a face over an edge or half hidden, legs in the ground, a thing cut off by the edge of the picture;
- it is small or lost in an empty picture (a place that leaves large bare fields);
- its mood is not to be seen, or it does not differ between the first and the last moments although it should.
Name the drawing in "item". Say exactly what to change, with numbers when you can. Taste is not a fault. If it serves, give an empty list."""

SHOTS = """You draw ONE shot of an animated explainer, as one JavaScript function. You belong to a crew: each of you has one shot of the plan. The function is called anew for every picture of your shot, 30 times a second: function shot_NN(g, t, a, b), NN = the number in the heading of YOUR shot with two digits: t = the second of the video, a and b = the seconds between which your shot is seen. You cannot see the result; a card says what you can call, and the cast is given as code: use its functions for everything that is in the cast.

How to work:
1. Find the seconds of the words of your shot. Tie every movement to its word with at("3:thousands"), always with the number of the line before the colon. Never write bare seconds.
2. Paint the whole picture first: the place, or g.fill and what fills the lower part, down to y 1920. What is not painted shows bright pink.
3. Put the main thing in, LARGE (600 to 950 points high, or the whole width). Is the scene of a place too small? Lay g.cam({ x, y, zoom: 1.4 }, g => { ... }) round everything: x, y is the spot that comes to the middle.
4. The change happens on its word: before it the old state has been seen, after it stays to be seen. The face and body of the actor answer to it.
5. Something lives all the time: a slow push (drift), a wave of the hand, breathing, snow.
6. Things that appear come with pop, out or land; things that leave fade or fly out. Nothing stands there from one picture to the next, except at the beginning of your shot.

Check before you answer: is anything of worth in y 1385 to 1515 (the subtitles)? Do two things lie on each other that should not? Is a head, a hand or a word cut by the edge of the picture? Does every number come out right at t = a, when most of the movements are still 0? Is every name you call on the card, in the cast, or your own?

Answer with the function only, in one JavaScript block, named with the number of your shot: function shot_NN(g, t, a, b) { ... }. Little functions of your own stand inside it. No words round it."""

SEESHOT = """You look at ONE shot of a vertical animated explainer. You did not make it. The sheet shows six pictures of the shot in their order, with the second over each; the white words are the subtitles. Under them stands the plan of this shot, and in red what the code complained of or what numbers found (numbers are sometimes wrong: look yourself).

First say to yourself what a stranger would see in these six pictures with the sound off. Then compare with the plan. Send it back to the Shot artist only when a viewer would notice:
- a red picture with an error: give its words exactly;
- the picture does not say what the sentence says, or the change does not happen on its word;
- the main thing is small, cut off, hidden behind another thing, or lies under the subtitles;
- things lie over each other by mistake: an arm over a face, a label over a head, two actors in one spot; something floats that should stand;
- bright pink fields, large bare fields, a drawing that nobody can recognise;
- the six pictures are nearly the same although something should happen.
You see single pictures, never the movement. Small differences from the plan that work are not faults. At most three faults, the worst first.

In "item" write exactly: Shot and its number, like "Shot 7". In "fix" say what to change in plain words with places (x, y) and sizes, for somebody who cannot see the picture: what is where now, and where it should be. Never use the words all, every, each, other, whole, both or rest in item, problem or fix, and name no second shot: your words are sent by code to the artist of the shot they name.
If the shot works, give an empty list."""

SEEFILM = """You are the last pair of eyes on a vertical animated explainer. You did not make it. You get about half of it as one picture a second, with the second over each and the subtitles in it. Under them stands which shot is seen when. You also get the plan. You see single pictures, never the movement, and you hear nothing.

Look for what only the film shows, and what is plainly wrong:
- a red card: a shot is missing;
- the same actor or thing that suddenly looks different; a picture that says something untrue;
- neighbouring shots that look the same, so that nothing new is seen for many seconds;
- a picture in which the subject cannot be found, is cut off, or lies under the subtitles.
At most four faults, the worst first, one item for each shot. In "item" write exactly: Shot and its number, like "Shot 7". In "fix" say exactly what to change, for somebody who cannot see it. Never use the words all, every, each, other, whole, both or rest in item, problem or fix, and name only one shot in each: your words are sent by code to the artist of the shot they name.
The feedback for the owner: at most two plain sentences on this part of the film."""

def skill():
    def one(id, name, reads, works, gives, text, x, y, kind="one", rule=None, check=None, fixed=(), **k):
        st = {"works": works, "gives": gives, "after": None, **({"check": check} if check else {})}
        return {"id": id, "name": name, "kind": kind, "model": "sonnet", "reads": reads, "steps": [st], "instructions": text, "x": x, "y": y, "breaks": "retry_once", "fixed": [{"name": n, "text": t} for n, t in fixed], **({"crew": {"rule": rule, "size": "", "jobs": []}} if rule else {}), **k}
    def code(id, name, tool, reads, works, gives, x, y): return {"id": id, "name": name, "kind": "tool", "tool": tool, "model": None, "reads": reads, "steps": [{"works": works, "gives": gives, "after": None}], "x": x, "y": y, "breaks": "retry_once"}
    res = lambda id, name, kind, about, x, y, type="made": {"id": id, "name": name, "type": type, "kind": kind, "gate": False, "about": about, "x": x, "y": y}
    good, can, card = ("What a good picture has", GOOD), ("What can be drawn", CANDO), ("The card of the drawing kit", CARD)
    return {"resources": [
        res("idea", "The idea", "text", "what to explain", 0, 200, "variable"), res("script", "Script", "text", "12 or 13 sentences, one a line", 520, 200), res("seconds", "Voice and seconds", "text", "the narrator's voice, and when every word begins", 1040, 200),
        res("plan", "Picture plan", "list", "the cast, the colours, and shot by shot what is seen", 1560, 200), res("plan_check", "Remarks on the plan", "list", "faults of the plan", 2080, 60),
        res("cast", "Cast", "text", "the code of the actors, things and places all shots share", 2600, 60), res("cast_pics", "Pictures of the cast", "list", "a sheet for each", 3120, 60), res("cast_check", "Remarks on the cast", "list", "faults of the cast", 3640, 60),
        res("shots", "Shots", "text", "for every shot the function that draws it", 3640, 420), res("stills", "Stills of the shots", "list", "six pictures of every shot", 4160, 420), res("shot_check", "Remarks on the shots", "list", "faults in the stills", 4680, 420),
        res("film", "The video", "video", "with voice and subtitles", 5200, 200), res("film_pics", "Pictures of the film", "list", "one a second", 5200, 420), res("film_check", "Remarks on the film", "list", "faults in the film", 5720, 200)],
        "agents": [
        one("writer", "Writer", ["idea"], ["write the words of the voice"], ["script"], WRITER, 260, 200, check="ex_script", effort="high"),
        code("speak", "Speaks the words", "ex_voice", ["script"], ["records the voice once and measures the second of every word"], ["seconds"], 780, 200),
        one("director", "Director", ["script", "seconds"], ["give every sentence its pictures, on its words"], ["plan"], DIRECTOR, 1300, 200, check="ex_plan", fixed=[good, can], effort="high"),
        one("plan_judge", "Plan judge", ["script", "plan"], ["hold the plan against the words and the rules"], ["plan_check"], JUDGE, 1820, 60, fixed=[good, can], finds="send_back", back=["director"], effort="medium"),
        one("cast_builder", "Cast builder", ["plan", "plan_check"], ["write the function of every thing and place of the cast"], ["cast"], CASTER, 2340, 60, check="ex_parts", fixed=[card], effort="medium"),
        code("draw_cast", "Draws the cast", "ex_cast", ["cast"], ["draws every one on a sheet"], ["cast_pics"], 2860, 60),
        one("cast_judge", "Cast judge", ["cast_pics"], ["look at the drawing: is it whole, large and to be recognised?"], ["cast_check"], SEECAST, 3380, 60, kind="crew", rule="one subagent per given picture", finds="send_back", back=["cast_builder"], effort="low"),
        one("artist", "Shot artist", ["plan", "seconds", "cast", "cast_check"], ["write the function that draws your shot"], ["shots"], SHOTS, 3380, 420, kind="crew", rule="one subagent per shot", fixed=[good, card], effort="medium"),
        code("draft", "Draws the stills", "ex_draft", ["plan", "seconds", "cast", "shots"], ["runs every shot's code and draws six stills of it"], ["stills"], 3900, 420),
        one("shot_judge", "Shot judge", ["stills"], ["look at the stills of your shot and hold them against its plan"], ["shot_check"], SEESHOT, 4420, 420, kind="crew", rule="one subagent per given picture", finds="send_back", back=["artist"], effort="low"),
        code("draw_film", "Draws the video", "ex_film", ["plan", "seconds", "cast", "shots", "shot_check"], ["draws every picture and puts the voice under it"], ["film", "film_pics"], 4940, 200),
        one("film_judge", "Film judge", ["plan", "film_pics"], ["look at your part of the film, one picture a second"], ["film_check"], SEEFILM, 5460, 200, kind="crew", rule="one subagent per given picture", finds="send_back", back=["artist"], effort="medium")]}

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
    d = skill()
    for x in d["agents"]: x["kind"] == "crew" and len(x["instructions"]) > 20000 and sys.exit(f"{x['id']}: too long for a command line")
    for f in [FS.path(N)]: os.path.isfile(f) and os.remove(f)                  # only in the test copy's own folder
    FS.new(N, d); json.dump({"name": N, **d}, open(os.path.join(HERE, "flow.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return d

if __name__ == "__main__":
    do = sys.argv[1] if len(sys.argv) > 1 else "all"
    if do == "call": print(json.dumps(call(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 else None), ensure_ascii=False, indent=1)[:20000])
    elif do == "state": print(json.dumps(run_of(open(LAST, encoding="utf-8").read().strip()), ensure_ascii=False, indent=1)[:20000])
    elif do == "stop": import signal; os.kill(json.load(open(note, encoding="utf-8"))["pid"], signal.SIGTERM)
    elif do == "skill": d = write_skill(); print("written:", len(d["agents"]), "agents and tools,", len(d["resources"]), "resources")
    else:
        json.dump({"work": os.path.join(T, "work").replace("\\", "/")}, open(note, "w", encoding="utf-8")); os.makedirs(os.path.join(T, "work"), exist_ok=True)
        sf = os.path.join(T, "state", "settings.json"); st = json.load(open(sf, encoding="utf-8")) if os.path.isfile(sf) else {}; json.dump({**st, "voice_key_file": KEY.replace("\\", "/")}, open(sf, "w", encoding="utf-8"))
        if do != "go_on": write_skill()
        app = start(); say("the copy works on port", PORT)
        try:
            if do == "go_on":
                v = open(LAST, encoding="utf-8").read().strip(); r = run_of(v); F = [k.split(".")[0] for k, s in r["steps"].items() if s["state"] == "failed"]
                if F: [call("/flow/video/go_on", {"video": v, "agent": a}) for a in F]
                else: call("/flow/video/run", {"video": v})
            else:
                say("shape:", call("/flow/skill", {"name": N, "ops": [{"op": "shape", "to": "upright"}]})["ok"])
                v = call("/flow/video/new", {"skill": N, "branch": "main", "title": os.environ.get("EX_TITLE") or IDEA.rstrip("?")})["video"]; open(LAST, "w", encoding="utf-8").write(v); say("the video", v)
                call("/flow/video/give", {"video": v, "resource": "idea", "material": {"text": IDEA}}); call("/flow/video/run", {"video": v})
            r = follow(v); say("the run ended as", r and r["state"])
        finally:
            app.terminate(); say("the copy is stopped")
