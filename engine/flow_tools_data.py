# The code tools of "a data story" (charts drawn by code, a narrator, subtitles): data_voice, data_draft, data_film, and the checks data_script, data_story.
# Loaded by the last lines of engine/flow_tools.py. First used on 23 December 2026 (research/kinds by skill/data story/app run).
# An agent writes one file, story.json (in the words of kit/CARD.md of that folder: posters, each with one picture, numbers only as references into the table,
# movements hung on spoken words). kit/story.py there draws it; this file only calls it, in a process of its own (story.json is data: nothing an agent wrote is run).
#   data_voice   the script -> the voice in one take, only through engine/voice.py, and the real second of every word, listened to WITHOUT digits
#                (the app's own timing loses numbers); without a voice estimated seconds, said plainly. The same words are never paid twice.
#   data_draft   story.json -> sheets of the moments that matter, for a crew's eyes, and what code found
#   data_film    story.json -> the mp4, with the voice when there is one, sheets of one picture a second, and how it moves by numbers
#   data_script  (check) lines and words of the script, no digits, and every number said is one of the table's
#   data_story   (check) story.json can be drawn, and the faults code can measure go back to the agent before anybody pays for eyes
import glob, hashlib, json, os, re, shutil, subprocess, sys
import safe
from flow import Broke, content
from flow_tools import tool, made, CHECKS
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); KIT = os.path.join(APP, "research", "kinds by skill", "data story", "kit")
WORK = os.environ.get("DATA_WORK") or os.path.join(os.path.expanduser("~"), "kinds-work", "data story", "app"); LEAST, MOST, LINES = 100, 140, (7, 12)
QUIET = {"creationflags": getattr(subprocess, "CREATE_NO_WINDOW", 0)}; mark = lambda *x: hashlib.sha1("\n".join(map(str, x)).encode("utf-8")).hexdigest()[:8]
def folder(job):
    n = re.sub(r"[^A-Za-z0-9]+", "-", os.path.basename(job.run.folder)).strip("-")[:40] or "video"; d = os.path.join(WORK, f"{n} {mark(os.path.abspath(job.run.folder))}"); os.makedirs(d, exist_ok=True); return d
def run(job, args, seconds):
    p = subprocess.Popen([sys.executable.replace("pythonw.exe", "python.exe"), *args], cwd=APP, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, **QUIET)
    def kill():
        if p.poll() is None: subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, **QUIET) if os.name == "nt" else p.kill()
    job.procs.append(kill)
    try: out, _ = p.communicate(timeout=seconds)
    except subprocess.TimeoutExpired: kill(); p.communicate(); raise Broke(f"the drawing did not finish in {seconds} seconds")
    finally: job.procs.remove(kill)
    job.check(); return p.returncode, (out or "").strip()
def read(job, rid, need=True):
    for x in job.reads:
        if x == rid: return job.read(x)
    if need: raise Broke(f"this step does not read '{rid}'", True)
def json_of(text):
    m = re.search(r"```(?:json)?[ \t]*\n(.*?)\n[ \t]*```", text, re.S | re.I); t = m[1] if m else text; a, b = t.find("{"), t.rfind("}")
    if a < 0 or b < a: return None, "there is no JSON object in the answer, from { to }"
    try: D = json.loads(t[a:b + 1])
    except ValueError as e: return None, f"it is no valid JSON: {e}"
    return (D, "") if isinstance(D, dict) else (None, "it must be one JSON object")
def table(job):
    D, bad = json_of(read(job, "numbers")["text"])
    if bad or "series" not in D and "facts" not in D: raise Broke("the numbers given for this video are no table (series, facts): " + bad, True)
    return D

# ---------- the script ----------
lines_of = lambda t: [" ".join(l.split()) for l in t.splitlines() if l.strip() and not re.match(r"\s*(#|title\s*:|```)", l, re.I)]
def _said():
    import importlib.util as U; s = U.spec_from_file_location("data_said", os.path.join(KIT, "said.py")); m = U.module_from_spec(s); s.loader.exec_module(m); return m.spoken      # by its path: the kit's other files have names like the app's own
def data_script(job, out):
    bad = []
    try: D = table(job)
    except Broke: D = None
    for g, t in out.items():
        if job.run.Q[g]["kind"] != "text" or g != "script": continue
        L = lines_of(t); n = sum(len(l.split()) for l in L)
        if not LEAST <= n <= MOST: bad.append(f"the script has {n} words, counted by code; it must have {LEAST} to {MOST}")
        if not LINES[0] <= len(L) <= LINES[1]: bad.append(f"the script has {len(L)} lines; it must have {LINES[0]} to {LINES[1]}, one picture a line")
        if re.search(r"\d", " ".join(L)): bad.append("numbers are written as words, as they are said: 'ninety-seven', 'twenty twenty-five'")
        if any(re.match(r"\s*([-*] |\[)", l) for l in L): bad.append("only spoken words: no lists, no notes")
        if D:
            vals = [abs(v) / k for s in D.get("series", {}).values() for v in s["points"].values() if v is not None for k in (1, 1e3, 1e6, 1e9)] + [abs(f["value"]) for f in D.get("facts", {}).values()]; years = {int(float(y)) for s in D.get("series", {}).values() for y in s["points"] if re.fullmatch(r"\d{4}", y)}
            odd = [f"'{w}' (line {i})" for i, l in enumerate(L, 1) for w, v in _said()(l) if v > 12 and v not in (20, 50, 100) and v not in years and not any(abs(x - v) <= .55 for x in vals if x >= 1)]
            if odd: bad.append("numbers said that are not in the table (a sum of yours, or a mistake?): " + ", ".join(odd[:6]) + ". Use the table's numbers and years; a span of years ('fourteen years') is right only if you worked it out from two years of the table: then say it and answer again with the same words")
    return bad
CHECKS["data_script"] = data_script

# ---------- the voice ----------
VOICE, STYLE, SPEED = "Charon", "calm, clear and curious, close to the microphone; a small pause before each surprise", 1.08
def put(job, d): f = folder(job); shown = f"The narration ends at {d['end']:.1f} s. The seconds are {'those of the real voice' if d['from'] == 'voice' else 'estimated: there is no voice, the film is silent'}. One line = one sentence line of the script (its number is the \"line\" of a beat).\n" + "\n".join(f"{i}. " + " | ".join(f"{w['w']} {w['s']:.1f}" for w in l["words"]) for i, l in enumerate(d["lines"], 1)); return f, shown
@tool("data_voice", "The narrator's voice of a whole script in one take (the voice service, through the app's own code), with the real second of every word, numbers too; without a voice the estimated seconds")
def data_voice(job, maker):
    import voice as V
    L = lines_of(read(job, "script")["text"]); f = folder(job); t = " ".join(L); no = os.path.join(f, "no voice.json"); refused = safe.read_json(no, {}) or {}; why = ""
    KITS = KIT.replace("\\", "/"); safe.write_text(os.path.join(f, "script.txt"), "\n".join(L)); m = mark(t, VOICE, STYLE, SPEED); keep = os.path.join(f, f"words {m}.json"); wav = os.path.join(f, f"voice {m}.wav"); dollars = 0
    if not os.path.isfile(keep) and (m not in refused or job.again):
        svc = V.service(); cached = os.path.isfile(os.path.join(V.CACHE, V._hash(svc, t, VOICE, STYLE) + ".wav"))
        if not cached: job.room(svc.price(len(t)), "google_voice")
        job.tell("The narrator speaks" if not cached else "Takes the voice that is there")
        try:
            r = V.make(t, VOICE, STYLE, 1.0, "google", None, job.run.name, words=False); dollars = r["dollars"]; job.spend(dollars, "google_voice"); job.tell("Listens for the second of every word")
            code, out = run(job, ["-c", "import sys, json; sys.path[:0] = [sys.argv[1]]; from kit import *; import listen, os; a = sys.argv; W, lost, heard = listen.times(a[2], a[3]); k = float(a[4]); L = open(a[5], encoding='utf-8').read().splitlines(); d = from_voice(L, {'file': a[6], 'words': [{**w, 's': w['s'] / k, 'e': w['e'] / k} for w in W]}, a[7]); d['lost'] = lost; json.dump(d, open(a[8], 'w', encoding='utf-8'), indent=1)",
                                      KITS, r["file"], t, str(SPEED), os.path.join(f, "script.txt"), at_speed(V, r["file"], f), wav, keep], 1500)
            if code: why = "the voice is there, but its words could not be timed: " + out[-200:]
        except V.VoiceStopped as e: why = e.plain()["words"]
        if why: safe.write_json(no, {**refused, m: why})
    d = safe.read_json(keep)
    if not d:
        code, out = run(job, ["-c", "import sys, json; sys.path[:0] = [sys.argv[1]]; from kit import *; json.dump(estimate(open(sys.argv[2], encoding='utf-8').read().splitlines()), open(sys.argv[3], 'w', encoding='utf-8'), indent=1)", KITS, os.path.join(f, "script.txt"), os.path.join(f, "words now.json")], 120)
        if code: raise Broke("the seconds could not be worked out: " + out[-200:])
        d = safe.read_json(os.path.join(f, "words now.json")); why = why or refused.get(m, "")
    _, text = put(job, d); lost = d.get("lost") or []
    if lost: text += "\nNot heard clearly, their seconds are guesses: " + ", ".join(lost[:12])
    return {**made(job, {"*": content(text, [], {"words": d, "voice": wav.replace("\\", "/") if d["from"] == "voice" else ""})}), "said": (f"NO VOICE: {why}. The film stays silent." if d["from"] != "voice" else f"Voice of {VOICE}: {d['end']:.1f} s; words not heard: {len(lost)}")}
def at_speed(V, src, f): dest = os.path.join(f, "take fast.wav"); V.at_speed(src, dest, SPEED); return dest

# ---------- the story ----------
def laid(job, D):
    """story.json with its words, numbers and voice in one folder where the kit reads them"""
    k = (read(job, "seconds").get("data") or {}); w = k.get("words")
    if not w: raise Broke("the seconds of the words are not there", True)
    T = table(job); d = os.path.join(folder(job), "story " + mark(json.dumps([D, w, T], sort_keys=True))); os.makedirs(d, exist_ok=True)
    for n, x in (("story", D), ("words", w), ("numbers", T)): safe.write_json(os.path.join(d, n + ".json"), x)
    v = k.get("voice")
    if v and not os.path.isfile(os.path.join(d, "voice.wav")): shutil.copyfile(v, os.path.join(d, "voice.wav"))
    return d
def kit(job, d, do, seconds):
    """-> (does it work, [what code found], what was said)"""
    code, out = run(job, [os.path.join(KIT, "story.py"), d, do], seconds); L = [l.strip() for l in out.splitlines() if l.strip()]
    if code and not out.startswith("STORY.JSON"): raise Broke("the drawing broke: " + out[-400:])
    return not code, [l for l in L if not re.match(r"(no fault|out/|STORY\.JSON|\d+ beats)", l)], out
def data_story(job, out):
    bad = []
    for g, t in out.items():
        if g != "story": continue
        D, b = json_of(t)
        if b: bad.append(b); continue
        ok, F, _ = kit(job, laid(job, D), "check", 400); bad += [("IT CANNOT BE DRAWN: " if not ok else "found by code: ") + x for x in F]
    return bad[:19] + ([f"and {len(bad) - 19} more"] if len(bad) > 19 else [])
CHECKS["data_story"] = data_story
def story(job):
    D, b = json_of(read(job, "story")["text"])
    if b: raise Broke("story.json: " + b)
    return laid(job, D)
def plain(files, d, name):
    """names without the folder's changing mark: a sheet that looks the same is not asked, and paid, again"""
    out = []
    for i, f in enumerate(files, 1):
        with open(f, "rb") as h: m = hashlib.sha1(h.read()).hexdigest()[:8]
        to = os.path.join(d, f"{name} {i} {m}.png"); os.path.isfile(to) or shutil.copyfile(f, to); out.append(to.replace("\\", "/"))
    return out
def own(job): d = os.path.join(job.run.folder, "flow", "data"); os.makedirs(d, exist_ok=True); return d
@tool("data_draft", "Sheets of the moments of a data story that matter (after each change, in the middle of each movement, before the next change), and what code found")
def data_draft(job, maker):
    d = story(job); job.tell("Draws the stills"); ok, F, out = kit(job, d, "stills", 1500)
    if not ok: raise Broke("the story cannot be drawn: " + "; ".join(F[:4]))
    P = plain(sorted(glob.glob(os.path.join(d, "out", "stills *.png")), key=lambda f: int(re.search(r"(\d+)\.png$", f)[1])), own(job), "sheet")
    return {**made(job, {"*": content("Found by code: " + ("; ".join(F) or "nothing") + f"\n{len(P)} sheets, their pictures in the order of the film, the second in yellow.", P)}), "said": f"{len(P)} sheets, {len(F)} things found by code"}
@tool("data_film", "The finished data story: every picture drawn, the voice laid under it, and how it moves by numbers")
def data_film(job, maker):
    d = story(job); job.tell("Draws the film")
    with safe.heavy("a data story is drawn"): ok, F, out = kit(job, d, "film", 3000)
    f = os.path.join(d, "out", "film.mp4")
    if not ok or not os.path.isfile(f): raise Broke("the film was not made: " + out[-300:])
    to = os.path.join(own(job), f"film {mark(d)}.mp4"); shutil.copyfile(f, to); s = plain([os.path.join(d, "out", "sheet.png")], own(job), "film sheet"); m = re.search(r"\{'still_share.*\}", out)
    return {**made(job, {"video": content("", [to.replace("\\", "/")]), "list": content("One picture a second of the finished film. Movement by numbers: " + (m[0] if m else "?") + ". Found by code: " + ("; ".join(F) or "nothing"), s), "text": content(m[0] if m else "")}), "said": "The film is made"}
