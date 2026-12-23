# The code tools of "a story told on a map" (kind "map story"): map_voice, map_words, map_draft, map_film, and the checks map_script and map_plan.
# Loaded by the last lines of engine/flow_tools.py. First used on 23 December 2026 (research/kinds by skill/map story/app run).
# An agent writes one film file (JSON, in the words of tool/CARD.md of that folder); everything is drawn by tool/map.mjs there, which this file only calls:
#   map_voice  the script -> the narrator's voice in one take, only through engine/voice.py, and the real second of every word. No voice, or words that do not
#              match: the estimated seconds of map_words, said plainly, and the film stays silent. The same words are never asked for twice.
#   map_words  the script -> estimated seconds of every word, each written as the film file may name it ("ship#2"): only while there is no voice
#   map_draft  the film file -> what its check says, and sheets for a crew's eyes: 15 pictures each, one a second, with the words of that second
#   map_film   the film file -> the mp4, with the voice when there is one, and how it moves by numbers (tool/moves.py)
#   map_plan   (check) the film file can be read, nothing in it is WRONG, and the faults its numbers show go back to the agent before anybody pays for eyes
#   map_script (check) the number of words, and that nothing but spoken words stands in the script
# Node gets paths below the app's folder as relative ones and everything else in a folder without accents (WORK): the app's own path has odd accents.
import os, re, sys, json, math, time, shutil, hashlib, subprocess
import safe
from flow import Broke, content, clock
from flow_tools import tool, made, CHECKS
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); TOOL = "research/kinds by skill/map story/tool"
WORK = os.environ.get("MAP_WORK") or os.path.join(os.path.expanduser("~"), "kinds-work", "map", "app")
VOICE, STYLE = "Puck", "a quick, curious narrator of a short map video: dry humour, lively, close to the microphone, clear names, no announcer's tone; brisk pace with short breaths between sentences"      # as tool/voice.py of the kind has them: the same words are then the same take
UNHEARD = 0.2                                                                 # more than this share of the words not heard in the take: it is not this script. The app's word times give every word a second, heard or guessed
PACE, FEWEST, MOST_WORDS, FPS = 190, 130, 155, 30                             # words a minute while there is no voice; words of a script; pictures a second
ON_SHEET, COLS, TW, TH = 15, 5, 226, 402                                      # pictures on one sheet, side by side, and the size of one: a sheet stays under the 1400 points a crew's eyes get
OURS = re.compile(r"Chrome did not start|ffmpeg stopped|ECONN|EADDR|ENOSPC|fetch failed|WebSocket", re.I)      # these are faults of this PC, not of the film
QUIET = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}
hashed = lambda *x: hashlib.sha1("\n".join(map(str, x)).encode("utf-8")).hexdigest()[:8]

# ---------- calling the map tool ----------
def run(job, cmd, seconds):
    """a program of the map tool, from the app's folder -> (its number, what it said). It ends with the job, and takes its Chrome with it"""
    p = subprocess.Popen(cmd, cwd=APP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", **QUIET)
    def kill():
        if p.poll() is None: subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, **QUIET) if os.name == "nt" else p.kill()
    job.procs.append(kill)
    try: out, _ = p.communicate(timeout=seconds)
    except subprocess.TimeoutExpired: kill(); p.communicate(); raise Broke(f"the map tool did not finish in {seconds} seconds ({' '.join(cmd[1:3])[-40:]})")
    finally: job.procs.remove(kill)
    job.check(); return p.returncode, (out or "").strip()
def map_tool(job, *args, seconds=240):
    if args[0] != "words" and not os.path.isfile(os.path.join(APP, TOOL, "world.json")): raise Broke("the map's shapes are missing: run build_world.py in " + TOOL, True)
    for k in (0, 1):
        code, out = run(job, ["node", f"{TOOL}/map.mjs", *map(str, args)], seconds)
        if code != 1 or not OURS.search(out): return code, out
    raise Broke("the map tool could not work on this PC: " + out[-300:])
def folder(job):
    """where the tool works: a folder without accents, one for each video of each copy of the app"""
    n = re.sub(r"[^A-Za-z0-9]+", "-", os.path.basename(job.run.folder)).strip("-")[:40] or "video"; d = os.path.join(WORK, f"{n} {hashed(os.path.abspath(job.run.folder))}"); os.makedirs(d, exist_ok=True); return d.replace("\\", "/")
def own(job): d = os.path.join(job.run.folder, "flow", "map"); os.makedirs(d, exist_ok=True); return d

# ---------- the words ----------
bare = lambda s: re.sub(r"[^\w]|_", "", str(s).lower())
def spoken(text): return re.sub(r"[\s<>]+", " ", "\n".join(l for l in text.splitlines() if not re.match(r"\s*(#|title\s*:|```)", l, re.I))).strip()
def map_script(job, out):
    bad = []
    for g, t in out.items():
        if g != "script": continue
        n = len([w for w in spoken(t).split() if bare(w)])
        if not FEWEST <= n <= MOST_WORDS: bad.append(f"the script has {n} words, counted by code; it must have {FEWEST} to {MOST_WORDS}: {'take out' if n > MOST_WORDS else 'add'} at least {n - MOST_WORDS if n > MOST_WORDS else FEWEST - n}")
        odd = [l.strip()[:60] for l in t.splitlines() if re.match(r"\s*(#|[-*] |\d+[.)] |\[|title\s*:)", l, re.I)]
        if odd: bad.append("the script holds only words that are spoken: no headings, lists or notes. Take out: " + " / ".join(odd[:4]))
        if re.search(r"https?://|\[-?\d", t): bad.append("the script holds an address or a point of the map: they belong to the facts")
    return bad
CHECKS["map_script"] = map_script
def named(W):
    """every word as the film file may name it: the second time a word comes it is "ship#2" """
    seen, out = {}, []
    for w in W: b = bare(w["word"]); seen[b] = seen.get(b, 0) + 1; out.append(w["word"].strip("\"“”.,;:!?()") + (f"#{seen[b]}" if seen[b] > 1 else ""))
    return out
def script_of(job):
    t = next((spoken(job.read(x)["text"]) for x in job.used if x == "script"), None) or next((spoken(job.read(x)["text"]) for x in job.reads if job.read(x)["text"].strip()), "")
    if not t: raise Broke("there is no script to say", True)
    return t
def listed(job, W, how, voice=None, note=""):
    """the words with their seconds, for the agents: one line for each sentence"""
    rows, row = [], []
    for w, n in zip(W["words"], named(W["words"])):
        row.append(f"{n} {w['start']:.2f}")
        if w["word"].rstrip("\"”")[-1:] in ".?!": rows.append(row); row = []
    if row: rows.append(row)
    text = (note + "\n" if note else "") + f"The narration is {W['length']:.1f} seconds long, {len(W['words'])} words. {how}\nEvery word as the film file can name it, and the second on which it begins. One line is one sentence.\n" + "\n".join(f"{k}. " + " | ".join(r) for k, r in enumerate(rows, 1))
    return made(job, {"*": content(text, [], {"map_words": W, **({"voice": voice} if voice else {})})})
def estimated(job, t, note=""):
    d = folder(job); h = hashed(t, PACE); a, b = f"{d}/script {h}.txt", f"{d}/words {h}.json"; safe.write_text(a, t); code, out = map_tool(job, "words", a, b, PACE); W = safe.read_json(b)
    if code or not W: raise Broke("the seconds could not be made: " + out[-200:])
    return {**listed(job, W, "The seconds are estimated: there is no voice, so name words in the film file, not seconds.", note=note), "said": f"{note + ' ' if note else ''}{len(W['words'])} words, {W['length']:.1f} s (estimated)"}
@tool("map_words", "The seconds of every word of a script, estimated from its length: only while there is no voice")
def map_words(job, maker): return estimated(job, script_of(job))
def matched(t, H, length):
    """the script's own words with the seconds they are heard at -> the words file of the map tool, or None when they do not match one by one"""
    import voice as V
    T, H = [w for w in t.split() if V.NORM(w)], [h for h in H if V.NORM(h["w"])]
    if [V.NORM(w) for w in T] != [V.NORM(h["w"]) for h in H]: return None
    return {"length": round(length + 0.5, 2), "estimated": False, "words": [{"word": w, "start": round(h["s"], 2), "end": round(max(h["e"], h["s"] + 0.05), 2)} for w, h in zip(T, H)]}
@tool("map_voice", "The narrator's voice of a whole script in one take (the voice service, through the app's own code), with the second of every word; without a voice the estimated seconds")
def map_voice(job, maker):
    import voice as V
    from flow import Stopped, Paused
    t = script_of(job); d = own(job); f = os.path.join(d, "no voice.json"); mark = hashed(t, VOICE, STYLE); no = safe.read_json(f, {}) or {}
    silent = lambda why: estimated(job, t, f"NO VOICE: {why}. The film stays silent and the seconds are estimated.")
    if mark in no and not job.again: return silent(no[mark] + " (asked before for these very words, not asked again)")
    def none(why): safe.write_json(f, {**no, mark: why}); return silent(why)
    svc = V.service(); cached = os.path.isfile(os.path.join(V.CACHE, V._hash(svc, t, VOICE, STYLE) + ".wav"))
    if not cached: job.room(svc.price(len(t)), "google_voice")
    job.check(); job.tell("The narrator speaks" if not cached else "Takes the voice that is there")
    try: r = V.make(t, VOICE, STYLE, 1.0, "google", None, job.run.name, words=False)      # one call, no second try
    except V.VoiceStopped as e: return none(e.plain()["words"])
    job.spend(r["dollars"], "google_voice")                                   # paid: written down before anything else can fail
    try: job.tell("Times every word"); r = {**V.make(t, VOICE, STYLE, 1.0, "google", None, job.run.name), "dollars": r["dollars"]}; W = matched(t, r["words"], r["length"])      # the take is kept: this only listens
    except (Stopped, Paused): raise
    except Exception as e: return none(f"the voice is there, but its words could not be timed ({type(e).__name__})")
    if W and len(r.get("not_heard") or []) > UNHEARD * len(W["words"]): return none(f"the voice is there, but {len(r['not_heard'])} of its {len(W['words'])} words were not heard in it")
    if not W: return none("the voice is there, but the words heard in it are not the words of the script one by one")
    wav = os.path.join(d, f"voice {mark}.wav"); shutil.copyfile(r["file"], wav); safe.write_json(os.path.join(d, f"take {mark}.json"), {k: r.get(k) for k in ("length", "dollars", "voice", "style", "speed", "model", "words", "not_heard")}); n = len(W["words"]); shy = r.get("not_heard") or []
    how = "The seconds are those of the real voice" + (f"; for {len(shy)} of them it was not heard clearly, they are guessed from their neighbours: {' '.join(shy[:12])}" if shy else "") + ". Name words in the film file, not seconds."
    return {**listed(job, W, how, wav.replace("\\", "/")), "said": f"The voice of {VOICE}: {r['length']:.1f} s, {n / r['length'] * 60:.0f} words a minute, {'made now' if r['dollars'] else 'taken from what was there, nothing paid'}; not heard clearly: {len(shy)}"}
def words_of(job):
    for x in job.used:
        D = job.read(x).get("data"); W = D.get("map_words") if isinstance(D, dict) else None
        if W: return W
    raise Broke("the seconds of the words are not among what this step reads", True)

def voice_of(job):
    for x in job.used:
        D = job.read(x).get("data"); f = D.get("voice") if isinstance(D, dict) else None
        if f and os.path.isfile(f): return f
        if f: raise Broke("the file of the narrator's voice is not there any more", True)
    return None

# ---------- the film file ----------
def film_of(text):
    """the film file out of an answer, also from a fenced block with words round it -> (the film or None, what is wrong with it)"""
    m = re.search(r"```(?:json)?[ \t]*\n(.*?)\n[ \t]*```", text, re.S | re.I); t = m[1] if m else text; a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < a: return None, "there is no film file in the answer: one JSON object, from { to }"
    t = t[a:b + 1]
    if "<" in t: return None, "the sign < stands in the film file: it is not needed anywhere in it, take it out"      # tool/map.mjs lays the film into a page as it is: "</script>" in a label would run there
    try: F = json.loads(t)
    except ValueError as e:
        L = t.splitlines(); near = L[e.lineno - 1][max(0, e.colno - 60):e.colno + 25].strip() if getattr(e, "lineno", 0) and e.lineno <= len(L) else ""
        return None, f"the film file is no valid JSON: {e.msg} at line {e.lineno}, letter {e.colno}, near: {near}"
    if not isinstance(F, dict) or not all(isinstance(F.get(k), list) and all(isinstance(x, dict) for x in F[k]) for k in ("camera", "things")): return None, "the film file needs \"camera\" and \"things\", each a list of {...}"
    F.pop("length", None); return F, ""                                       # the narration says how long it is
def written(job, F, W):
    """the film file and its words, side by side where the tool reads them -> (path, its mark)"""
    d = folder(job); w = f"words {hashed(json.dumps(W, sort_keys=True))}.json"; F = {**F, "words": w}; h = hashed(json.dumps(F, sort_keys=True, ensure_ascii=False)); f = f"{d}/film {h}.json"
    safe.write_json(f"{d}/{w}", W); safe.write_json(f, F); return f, h
def checked(job, text, W):
    """-> {film, path, mark, wrong: [...], faults: [...], told}. wrong: it cannot be made; faults: the numbers of the picture"""
    F, bad = film_of(text)
    if bad: return {"film": None, "path": "", "mark": hashed(text), "wrong": [bad], "faults": [], "twice": [], "told": ""}
    f, h = written(job, F, W); code, out = map_tool(job, "check", f); rows = lambda head: [l[2:].strip() for l in (re.search(rf"^{head}[^\n]*\n((?:- [^\n]*(?:\n|$))+)", out, re.M) or ["", ""])[1].splitlines()]
    wrong, faults = rows("WRONG"), rows("FAULTS IN THE PICTURE")
    if code not in (0, 2, 3) or code == 2 and not wrong: wrong = wrong or ["the drawing broke on this film file: " + out.replace("BROKE: ", "")[-400:]]
    return {"film": F, "path": f, "mark": h, "wrong": wrong, "faults": faults, "twice": rows("SAID MORE THAN ONCE"), "told": out}
def film_text(job): return next((job.read(x)["text"] for x in job.used if x == "film"), None) or next((job.read(x)["text"] for x in job.reads if '"camera"' in job.read(x)["text"]), "")
def map_plan(job, out):
    """asked once for each answer (engine/flow_work.py understood): what is left after the correction goes on, to the eyes"""
    bad, twice = [], []
    for g, t in out.items():
        if job.run.Q[g]["kind"] != "text": continue
        R = checked(job, t, words_of(job)); job.tell("The numbers of the picture are counted")
        twice += R["twice"]; bad += [f"WRONG, the film cannot be made with it: {x}" for x in R["wrong"]] + [f"A FAULT IN THE PICTURE, measured by code: {x}" for x in R["faults"]]
    if bad and twice: bad = bad[:18] + ([f"and {len(bad) - 18} more faults of these sorts: look for them yourself"] if len(bad) > 18 else []) + ["No fault, only look whether you mean the right one, words that are said more than once: " + "; ".join(twice[:12])]      # alone they are not worth a correction
    if len(bad) > 20: bad = bad[:19] + [f"and {len(bad) - 19} more faults of these sorts: look for them yourself"]      # the engine tells twenty
    return bad
CHECKS["map_plan"] = map_plan

# ---------- the sheets ----------
def font(n, bold=False):
    from PIL import ImageFont
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", n)
def lines(dr, text, f, wide, most):
    out, row = [], ""
    for w in text.split():
        if row and dr.textlength(f"{row} {w}", font=f) > wide: out.append(row); row = w
        else: row = f"{row} {w}".strip()
    out += [row] if row else []; return out if len(out) <= most else out[:most - 1] + [out[most - 1] + " ..."]
def saved(im, d, name):
    """a sheet that looks as it did keeps its file: who looked at it already is not asked, and paid, again"""
    from PIL import Image, ImageChops
    f = os.path.join(d, f"{name} {hashlib.sha1(im.tobytes()).hexdigest()[:8]}.jpg"); half = f + ".tmp"; im.save(half, "JPEG", quality=88)
    with Image.open(half) as new:
        for x in sorted(os.listdir(d)):                                       # Chrome draws the same picture twice with a few points a shade off: that is no change
            if not x.startswith(name + " ") or not x.endswith(".jpg"): continue
            with Image.open(os.path.join(d, x)) as old:
                if old.size == new.size and max(b for _, b in ImageChops.difference(old.convert("RGB"), new.convert("RGB")).getextrema()) <= 30: os.remove(half); return os.path.join(d, x)
    os.replace(half, f); return f
def red_card(d, wrong):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1100, 900), (120, 20, 24)); dr = ImageDraw.Draw(im); y = 30; dr.text((30, y), "THIS FILM CANNOT BE MADE. NO PICTURES.", font=font(34, True), fill="white"); y += 60
    for x in wrong[:12]:
        for l in lines(dr, "- " + x, font(22), 1040, 4): dr.text((30, y), l, font=font(22), fill="white"); y += 29
    return saved(im, d, "red card")
def of_second(fault, a, b):
    """does a fault the check names belong to these seconds? One that names no second stands on every sheet"""
    t = re.sub(r"\([^)]*\)", "", fault); R = [(float(x), float(y)) for x, y in re.findall(r"from (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?) s\b", t)] or [(float(x), float(x)) for x in re.findall(r"(\d+(?:\.\d+)?) s\b", t)]; return not R or any(x < b and y >= a for x, y in R)
def sheets(job, R, W):
    """one picture a second, fifteen to a sheet, under each what is said in that second; below, the faults code measured there"""
    from PIL import Image, ImageDraw
    d, long = own(job), W["length"]; T = [round(0.5 + k, 2) for k in range(max(1, math.ceil(long - 0.5)))]; n = math.ceil(len(T) / ON_SHEET); per = math.ceil(len(T) / n); out = []
    for k in range(n):
        S = T[k * per:(k + 1) * per]; job.tell(f"Draws sheet {k + 1} of {n}", k / n); raw = f"{folder(job)}/stills {R['mark']} {k + 1}.jpg"; code, said = map_tool(job, "stills", R["path"], raw, *S)
        if code or not os.path.isfile(raw): raise Broke("the pictures could not be drawn: " + said[-300:])
        big = Image.open(raw).convert("RGB"); cols = min(4, len(S)); cw, ch = big.width // cols, big.height // math.ceil(len(S) / cols); a, b = S[0] - 0.5, S[-1] + 0.5
        L = [x for x in R["faults"] if of_second(x, a, b)]; probe = ImageDraw.Draw(big); foot = [l for x in L[:4] for l in lines(probe, "measured: " + x, font(17), COLS * TW - 20, 2)]
        im = Image.new("RGB", (COLS * TW, math.ceil(len(S) / COLS) * (TH + 44) + len(foot) * 21 + (10 if foot else 0)), (17, 17, 17)); dr = ImageDraw.Draw(im)
        for i, s in enumerate(S):
            x, y = i % COLS * TW, i // COLS * (TH + 44); X, Y = i % cols * cw, i // cols * ch; im.paste(big.crop((X, Y + 26, X + cw - 4, Y + ch)).resize((TW - 4, TH), Image.LANCZOS), (x, y + 22)); dr.text((x + 4, y + 1), f"{s:.1f} s", font=font(18, True), fill=(255, 230, 0))
            say = " ".join(w["word"] for w in W["words"] if s - 0.5 <= w["start"] < s + 0.5); f = font(16); dr.text((x + 4, y + TH + 23), next(iter(lines(dr, say, f, TW - 8, 9)), ""), font=f, fill="white")
        for i, l in enumerate(foot): dr.text((8, im.height - (len(foot) - i) * 21 - 3), l, font=font(17), fill=(255, 150, 140))
        big.close(); os.remove(raw); out.append(saved(im, d, f"seconds {a:.0f} to {min(b, long):.0f}"))
    return out
@tool("map_draft", "The film file of a map story -> what its check says in words, and sheets of one picture a second with the words of that second")
def map_draft(job, maker):
    W = words_of(job); t = film_text(job); job.tell("Counts the faults of the picture"); R = checked(job, t, W); d = own(job)
    if R["wrong"]: told = "THE FILM CANNOT BE MADE. What is wrong:\n" + "\n".join(f"- {x}" for x in R["wrong"]); return {**made(job, {"*": content(told, [red_card(d, R["wrong"])], {"wrong": True})}), "said": f"the film cannot be made: {len(R['wrong'])} things are wrong"}
    with safe.heavy("sheets of a map film"): job.check(); F = sheets(job, R, W)
    safe.write_json(os.path.join(d, "last film that can be made.json"), {"film": R["film"], "words": W})
    return {**made(job, {"*": content(f"WHAT CODE FOUND IN THE FILM FILE\n{re.split(r'(?m)^FAULTS IN THE PICTURE', R['told'])[0].strip()}\nFAULTS IN THE PICTURE\n" + ("\n".join(f"- {x}" for x in R["faults"]) or "- none by the numbers"), F, {"faults": R["faults"]})}), "said": f"{len(F)} sheets; {len(R['faults'])} faults by the numbers"}

# ---------- the video ----------
def moves(job, f):
    """tool/moves.py in plain words"""
    code, out = run(job, [sys.executable.replace("pythonw.exe", "python.exe"), f"{TOOL}/moves.py", f], 300)
    if code: return "How it moves could not be measured: " + out[-200:]
    get = lambda k: (re.search(rf"^\s*{k} (.*)$", out, re.M) or ["", "?"])[1]; none = lambda k, no: no if get(k) == "[]" else get(k)
    return ("HOW THE FILM MOVES, measured by code (nobody has watched it move)\n" + f"Pictures: {get('pictures')}\nSudden steps, a jump or something that appears at once (second, size): {none('steps', 'none')}\nStutters, one picture that stands between two that move (second, share): {none('stutters', 'none')}\n"
            f"Standing pictures, 3 seconds or more with next to no change (from, to): {none('standing', 'none')}\nChange in each second: {get('change a second')}")
@tool("map_film", "The film file of a map story -> the video, 1080 x 1920, 30 pictures a second, with the narrator's voice when there is one, and how it moves by numbers")
def map_film(job, maker):
    W = words_of(job); R = checked(job, film_text(job), W); note = ""
    if R["wrong"]:                                                            # it was corrected to the end and still cannot be made: the last one that could, and it is said aloud
        old = safe.read_json(os.path.join(own(job), "last film that can be made.json"))
        if not old or old["words"] != W: raise Broke("the film cannot be made: " + "; ".join(R["wrong"][:4]), True)
        note = "THIS IS NOT THE LAST FILM FILE. The last one cannot be made (" + "; ".join(R["wrong"][:3]) + "), so the one before it was filmed.\n"; f, h = written(job, old["film"], W); R = {**R, "path": f, "mark": h, "faults": [], "told": ""}
    snd = voice_of(job); more = []
    if snd: near = f"{folder(job)}/{re.sub(r'[^A-Za-z0-9.]+', '-', os.path.basename(snd))}"; shutil.copyfile(snd, near); more = ["--sound", near]; R["mark"] += " " + hashed(near, os.path.getsize(snd))
    name = f"map story {R['mark']}.mp4"; big, half, to = f"{folder(job)}/{name}", f"{folder(job)}/half {R['mark']}.mp4", os.path.join(own(job), name)
    took = 0
    if not os.path.isfile(big):
        with safe.heavy("the film of a map story"):
            job.check(); job.tell("Draws every picture of the film", 0.1); took = time.time(); code, said = map_tool(job, "render", R["path"], half, *more, seconds=1500); took = time.time() - took
        if code or not os.path.isfile(half): raise Broke("the film could not be drawn: " + said[-300:])
        os.replace(half, big)
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,duration", "-of", "json", big], capture_output=True, text=True, timeout=60, **QUIET); D = json.loads(p.stdout or "{}"); long = float((D.get("format") or {}).get("duration") or 0); S = D.get("streams") or []
    if abs(long - W["length"]) > 0.5 or not any((s.get("width"), s.get("height")) == (1080, 1920) for s in S): raise Broke(f"the film is not whole: {long:.1f} s instead of {W['length']:.1f}")
    heard = next((s for s in S if s.get("codec_type") == "audio"), None)
    if snd and not heard: raise Broke("the film was drawn without the voice that belongs to it")
    sound = "silent"
    if heard:
        v = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", big, "-map", "0:a", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, errors="replace", timeout=120, **QUIET).stderr; dB = lambda k: (re.search(rf"{k}_volume: (-?[\d.]+) dB", v) or ["", "?"])[1]
        sound = f"with the narrator's voice ({float(heard.get('duration') or 0):.1f} s of sound, {dB('mean')} dB on average, {dB('max')} dB at the loudest; nobody has listened to it)"
    if not os.path.isfile(to): shutil.copyfile(big, to)
    job.tell("Measures how it moves", 0.9); M = moves(job, big); left = "\n".join(f"- {x}" for x in R["faults"]) or "- none"
    told = f"{note}{clock(long)} ({long:.1f} s), 1080 x 1920, {sound}\n{M}\n\nFAULTS OF THE PICTURE BY NUMBERS THAT ARE STILL IN IT\n{left}"
    return {**made(job, {"video": content(f"{note}{clock(long)}, {sound}, with subtitles", [to]), "*": content(told, [], {"faults": R["faults"]})}), "said": f"{note}{long:.1f} s of film, {'with the voice' if snd else 'silent'}, drawn in {took:.0f} s; {len(R['faults'])} faults by the numbers are left"}
