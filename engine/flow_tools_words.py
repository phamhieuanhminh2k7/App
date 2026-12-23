# The code tools of a "words on screen" short (the narrator's words are the picture): ws_voice, ws_look, ws_film, and the checks ws_script and ws_score.
# Loaded by its line at the end of engine/flow_tools.py. First used on 23 December 2026 (research/kinds by skill/words on screen/app run).
#   ws_voice  the script -> the voice, made ONCE through engine/voice.py, its true word times and its pauses; told as phrases with the silence after each
#   ws_look   the score -> sheets of pictures, one picture per new word, with the screen's own lines under them
#   ws_film   the score -> the film with the voice, sheets of one picture a second, and what was measured in it
# The score is data (JSON), never code: a score that names a file of code is refused here. The drawing itself is done by kinetic.py, in a process of its own.
import hashlib, json, os, re, shutil, subprocess, sys
import safe
from flow import Broke, content
from flow_tools import tool, CHECKS
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WS = os.path.join(APP, "research", "kinds by skill", "words on screen"); K = os.path.join(WS, "tool", "kinetic.py")
for p in (os.path.join(WS, "tool"), os.path.join(WS, "voice")): p in sys.path or sys.path.append(p)
RUNS_CODE = False
SCREENS_A_SHEET = 3
bare = lambda w: re.sub(r"[^\w]", "", w.lower())
def folder(job): d = os.path.join(job.run.folder, "flow", "words"); os.makedirs(d, exist_ok=True); return d
def find(job, mark):
    for x in job.used:
        t = job.read(x)["text"]
        if re.search(mark, t, re.M): return t
    return ""
def data(job, key):
    for x in job.used:
        d = job.read(x).get("data")
        if isinstance(d, dict) and d.get(key): return d[key]
    return None

# ---------- the script ----------
def script_of(t):
    """-> {voice, style, words (with <short pause> marks), pauses {phrase: seconds}}"""
    g = lambda n: (re.search(rf"^\W*{n}\W*:[ \t*]*(.+)$", t, re.M | re.I) or ["", ""])[1].strip(" *"); m = re.search(r"^#+ *Words[^\n]*\n(.*?)(?=^#+ |\Z)", t, re.M | re.S | re.I); P = re.search(r"^#+ *Silences[^\n]*\n(.*?)(?=^#+ |\Z)", t, re.M | re.S | re.I)
    return {"voice": g("Voice"), "style": g("Style"), "words": " ".join(m[1].split()) if m else "", "pauses": {a.strip(): float(b) for a, b in re.findall(r"^\W*after \"([^\"]+)\"\W+([\d.]+)", P[1] if P else "", re.M | re.I)}}
def ws_script(job, out):
    t = next((x for x in out.values() if re.search(r"^#+ *Words", x, re.M | re.I)), None)
    if t is None: return ["the part \"## Words\" with the words of the voice is missing"] if not job.mode else []
    import voice as V
    S = script_of(t); W = V.spoken_words(S["words"]).split(); bad = []; q = [bare(w) for w in W]
    if not 105 <= len(W) <= 140: bad.append(f"the script has {len(W)} words; between 110 and 135 is right")
    if S["voice"] not in V.Google.VOICES: bad.append(f"there is no voice '{S['voice']}'; there is: {', '.join(V.Google.VOICES)}")
    if not S["style"]: bad.append("the line \"Style:\" is missing")
    if re.search(r"[*#\[\]{}]", S["words"]): bad.append("the words hold signs that nobody can speak (* # [ ] { })")
    for p, s in S["pauses"].items():
        z = [bare(w) for w in p.split()]; n = sum(q[i:i + len(z)] == z for i in range(len(q) - len(z)))
        if n != 1: bad.append(f"silence after \"{p}\": these words stand {n} times in the script (not counting its end); take the last 2 to 4 words before the silence, so that they stand there once")
        at = next((i + len(z) - 1 for i in range(len(q) - len(z)) if q[i:i + len(z)] == z), None); raw = S["words"].split(); seen = -1
        for k, w in enumerate(raw):                                            # inside a sentence the voice speaks on: only a mark makes it stop there
            if re.fullmatch(r"<\w+|pause>", w): continue
            seen += bool(bare(w))
            if at is not None and seen == at:
                if not re.search(r"[.,!?:;]\W*$", w) and not (k + 1 < len(raw) and raw[k + 1].startswith("<")): bad.append(f"silence after \"{p}\": the voice speaks on there; write <long pause> after these words in the text")
                break
        if not .3 <= s <= 1.5: bad.append(f"silence after \"{p}\": {s} seconds; between 0.3 and 1.5 is right")
    if not S["pauses"]: bad.append("the part \"## Silences\" has no line of the form: - after \"then it is\": 1.1")
    return bad
CHECKS["ws_script"] = ws_script
@tool("ws_voice", "The script -> the voice (once), every word timed on the sound itself, and its silences set")
def ws_voice(job, maker):
    import numpy as np, voice as V, make_voice as M, flow_skill as FS
    from scipy.io import wavfile
    S = script_of(find(job, r"^#+ *Words")); d = folder(job)
    if not S["words"]: raise Broke("there is no script to speak", True)
    job.tell("The voice is made")
    try: r = V.make(S["words"], S["voice"], S["style"], skill=FS.slug(job.run.d.get("skill") or "") or None, video=job.run.name)
    except V.VoiceStopped as e: raise Broke(e.plain()["words"] + (f" ({e.detail[:120]})" if e.detail else ""), e.state not in ("no_network", "busy"))
    job.tell("Times the words", .7); sr, x = wavfile.read(r["file"]); x = x / 32768.0; W = M.true_times(r["words"], M.silences(x, sr))
    M.MISSED.clear()
    try: y, W = M.paced(x, sr, W, .24, S["pauses"])
    except SystemExit as e: raise Broke(str(e), True)
    n = hashlib.sha256((r["file"] + json.dumps(S["pauses"])).encode()).hexdigest()[:8]; wav, tf = os.path.join(d, f"voice {n}.wav"), os.path.join(d, f"times {n}.json"); wavfile.write(wav, sr, (np.clip(y, -1, 1) * 32767).astype(np.int16)); long = len(y) / sr
    safe.write_json(tf, {"source": f"voice {S['voice']}, {r['model']}", "audio": os.path.basename(wav), "length": round(long, 3), "words": [{"w": w["w"], "s": round(w["s"], 3), "e": round(w["e"], 3)} for w in W]}); L, cur = [], []
    for a, b in zip(W, W[1:] + [None]):
        cur.append(a["w"]); gap = b["s"] - a["e"] if b else 9
        if gap > .12: L.append(f"{' '.join(cur)}   [{len(cur)} words" + (f", then {gap:.2f} s of silence]" if b else ", the end]")); cur = []
    T = f"The voice lasts {long:.1f} s, {len(W)} words, {len(W) / (W[-1]['e'] - W[0]['s']) * 60:.0f} words a minute. As it is spoken, one breath a line:\n" + "\n".join(L) + "".join(f"\nNOT SET: the wanted silence after {w!r}: the voice speaks on there" for w in M.MISSED); f = {"times": tf.replace("\\", "/")}
    return {g: content(T, [wav], f) for g in job.gives} | {"said": f"{long:.1f} s, {len(W)} words" + ("" if r["paid"] else ", the take was there already")}

# ---------- the score ----------
def score_of(t):
    m = re.search(r"```(?:json)?\s*\n(.*?)```", t, re.S); t = m[1] if m else t[t.find("{"):t.rfind("}") + 1]; return json.loads(t)
def put(job, d, times):
    """the score as a file beside its times -> path"""
    if d.get("code"): raise ValueError("a score here has no \"code\": use what the card offers")
    d["times"] = os.path.basename(times); t = json.dumps(d, ensure_ascii=False, indent=1); f = os.path.join(os.path.dirname(times), f"score {hashlib.sha256(t.encode()).hexdigest()[:8]}.json")
    if not os.path.isfile(f): safe.write_text(f, t)
    return f
def ws_score(job, out):
    t = next((x for x in out.values() if '"screens"' in x), None); times = data(job, "times")
    if t is None or not times: return ["there is no score (JSON with \"screens\")"] if out and not job.mode else []
    import kinetic as Q
    try: d = score_of(t); F = Q.Film(put(job, d, times))
    except json.JSONDecodeError as e: return [f"the score is no correct JSON: {e}"]
    except (Q.Wrong, ValueError, KeyError, TypeError, IndexError, AttributeError) as e: return [str(e) if isinstance(e, (Q.Wrong, ValueError)) else f"the score cannot be read: {type(e).__name__} {e}"]
    bad, tell = F.check(); bad += [x for x in tell if "only a little word" in x or "not seen whole" in x]; X = F.screens
    if len(X) < 14: bad.append(f"only {len(X)} screens; 16 to 26 is right")
    if sum(bool(x.q.get("poster")) for x in X) < len(X) * .5: bad.append("fewer than half of the screens are posters: the words have to fill the phone")
    if sum(not x.q.get("poster") for x in X) < 2: bad.append("no quiet screen: at least 2 screens without poster, where the voice is quiet")
    if len({x.ground for x in X}) < 2: bad.append("the ground never changes: change it at the turns of the story")
    n = sum(bool(x.q.get("acts") or x.q.get("marks") or x.q.get("shapes") or x.q.get("paint") or any(t.kind in ("dots", "bar", "count", "circle") for t in x.things)) for x in X)
    if n < 6: bad.append(f"only {n} screens act their meaning; at least 6 do (acts, marks, dots, bar, count, shapes, a ready paint)")
    return bad[:14]
CHECKS["ws_score"] = ws_score
def score_file(job):
    t, times = find(job, r'"screens"'), data(job, "times")
    if not t or not times: raise Broke("there is no score, or no voice", True)
    return put(job, score_of(t), times)
def panel(F, xs, png, notes):
    """the pictures of some screens, one per new word, and under them what the score says of them"""
    from PIL import Image, ImageDraw, ImageFont
    P = []
    for x in xs:
        N = sorted({min(x.t1 - 1, t.born + 8) for t in x.things if t.born is not None} | {x.t1 - 1}); N = [n for i, n in enumerate(N) if i == len(N) - 1 or N[i + 1] - n > 2]; P += [(F.picture(f, .3), x.n, f) for f in N[-9:]]
    w, h, cols = 230, 409, 7; rows = -(-len(P) // cols); f = ImageFont.truetype("arial.ttf", 19); L = []
    for x in xs:
        s = f"SCREEN {x.n}: " + json.dumps({k: v for k, v in x.q.items() if k != "note"}, ensure_ascii=False)
        while s: L.append(s[:165]); s = s[165:]
    L += notes; im = Image.new("RGB", (cols * (w + 6), rows * (h + 6) + 24 * len(L) + 16), (120, 120, 120)); d = ImageDraw.Draw(im); b = ImageFont.truetype("arialbd.ttf", 20)
    for i, (p, n, q) in enumerate(P): x, y = i % cols * (w + 6), i // cols * (h + 6); im.paste(Image.fromarray(p).resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 6, y + 4), f"{n} at {q / 30:.1f} s", font=b, fill=(255, 230, 0), stroke_width=3, stroke_fill=(0, 0, 0))
    d.rectangle([0, rows * (h + 6), im.width, im.height], fill=(245, 245, 240)); [d.text((8, rows * (h + 6) + 8 + 24 * i), l, font=f, fill=(150, 0, 0) if l.startswith("CODE") else (15, 15, 15)) for i, l in enumerate(L)]; im.save(png)
@tool("ws_look", "The score -> pictures of every screen at every new word, on sheets")
def ws_look(job, maker):
    import kinetic as Q
    f = score_file(job); F = Q.Film(f); bad, tell = F.check(); d = os.path.join(folder(job), "looks"); os.makedirs(d, exist_ok=True); files = []; X = F.screens
    for i in range(0, len(X), SCREENS_A_SHEET):
        job.check(); job.tell(f"Pictures of screen {i + 1} of {len(X)}", i / len(X)); xs = X[i:i + SCREENS_A_SHEET]; notes = ["CODE: " + n[:160] for n in bad + tell if any(n.startswith(f"screen {x.n}:") for x in xs)]
        png = os.path.join(d, f"screens {xs[0].n} to {xs[-1].n} {hashlib.sha256(json.dumps([[x.q, x.t0, x.t1] for x in xs] + [F.look], sort_keys=True).encode()).hexdigest()[:8]}.png"); files.append(png)
        if not os.path.isfile(png): panel(F, xs, png, notes)
    T = f"{len(X)} screens on {len(files)} sheets.\n" + "\n".join(f"- {n}" for n in bad + tell); return {g: content(T, files, {"score": f.replace("\\", "/")}) for g in job.gives} | {"said": f"{len(X)} screens"}
@tool("ws_film", "The score -> the film with the voice, sheets of one picture a second, and what was measured in it")
def ws_film(job, maker):
    from PIL import Image
    f = score_file(job); d = folder(job); name = os.path.join(d, "film " + os.path.basename(f)[6:-5]); mp4 = name + ".mp4"; log = name + ".txt"
    if not os.path.isfile(mp4) or not os.path.isfile(log):
        job.tell("Makes the film: some minutes")
        with safe.heavy("the film of words"): r = subprocess.run([sys.executable.replace("pythonw.exe", "python.exe"), K, "make", f, mp4], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=2400, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if not os.path.isfile(mp4): raise Broke("the film could not be made: " + (r.stdout + r.stderr)[-300:])
        safe.write_text(log, r.stdout)
    M = [l for l in open(log, encoding="utf-8").read().splitlines() if l.lower().startswith("measured")]; im = Image.open(name + " sheet.png"); h = im.height // 390; files = []
    for i in range(0, h, 3): p = f"{name} part {i // 3 + 1}.png"; im.crop((0, i * 390, im.width, min(h, i + 3) * 390)).save(p); files.append(p)
    T = "One picture a second; the yellow number is the second.\n" + "\n".join(M); Q = job.run.Q
    return {g: content("The film with the voice", [mp4]) if Q[g]["kind"] == "video" else content(T, files) for g in job.gives} | {"said": f"the film is made; {len([m for m in M if m.startswith('MEASURED')])} things measured"}
