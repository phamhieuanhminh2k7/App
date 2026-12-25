# What the boxes of engine/flow_tools_talkshort.py do: a short of 45 to 60 seconds out of a raw talk, by one or two strong agents (25 December 2026, research/inside the app/talk).
#   listen  the raw talk -> its words with their seconds (the app's own listener, engine/measure.py), where it changes its camera
#   edit    the Editor at its bench: chooses the passages (tool cut), then writes the plan, row by row; code checks the plan; the user approves it
#   lay     the approved cut -> the footage picture by picture, the talk's own sound, where the faces are, the speaker without his background where the plan wants him so
#   make    the Maker at its bench: the page that draws every picture over, under and beside the footage
#   film    every picture, the talk's own sound under it (and the app's own sounds, only where the plan names them), a sheet of two pictures a second, what code saw
import collections, glob, hashlib, json, os, re, shutil, sys, threading, time
import bench as B, bench_talk as K, bench_work as W, safe, programs, places
from flow import Broke, content, clock
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); FPS = 30; SOUND = (".mp4", ".mov", ".mkv", ".webm", ".m4v")
def ff(*a, seconds=1800, what="the picture program"):
    r = programs.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *a], seconds, what)
    if r.returncode: raise Broke(f"{what}: " + (r.stderr or "")[-300:])
def store_of(run): d = os.path.join(places.SKILLS, f"{run.d.get('skill')} (its things)", "store"); return os.path.abspath(d) if os.path.isdir(d) else ""
def data(job, key):
    for x in job.used:
        c = job.read(x).get("data")
        if isinstance(c, dict) and c.get(key): return c[key]
    raise Broke(f"'{key}' is not among what this step reads", True)
def hear(sound, out):
    """a program of its own, so the listener's memory is free again after it"""
    import measure as M
    x = M.samples(sound); H = [h for h in M.hear(x, "") if re.search(r"\w", h[0])]; long = len(x) / M.RATE; S = M.quiet_spans(x); L = []; k = 0
    while k < len(H):                                                          # a long talk in pieces of about a minute, parted where nobody speaks: placing the words is much quicker so
        j = min(len(H), k + 160)
        while j < len(H) and j < k + 400 and H[j][1] - H[j - 1][2] < .35: j += 1
        a, b = max(0, H[k][1] - .3), min(long, (H[j - 1][2] + H[j][1]) / 2 if j < len(H) else long); P = M.placed([h[0] for h in H[k:j]], [(w, s - a, e - a) for w, s, e in H[k:j]], M.quiet_spans(x[int(a * M.RATE):int(b * M.RATE)]), b - a); L += [[p["w"], round(p["s"] + a, 3), round(p["e"] + a, 3)] for p in P]; k = j
    for p, q in zip(L, L[1:]): p[2] = min(p[2], max(p[1] + .03, q[1]))
    safe.write_json(out, L, None)
def views(film, w=96, h=54):
    """the seconds at which the talk itself changes its camera"""
    import numpy as np
    r = programs.run(["ffmpeg", "-v", "error", "-nostdin", "-i", film, "-vf", f"scale={w}:{h}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-threads", "6", "-"], 900, "looking for changes of the camera", binary=True); A = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.float32); D = np.abs(np.diff(A, axis=0)).mean((1, 2))
    return [round((k + 1) / FPS, 3) for k in range(1, len(D) - 1) if D[k] > 12 and D[k] > 4 * (np.median(D[max(0, k - 10):k + 10]) + .5)]

def listen(job, maker):
    f = next((f for x in job.used for f in job.read(x).get("files") or [] if f.lower().endswith(SOUND)), None)
    if not f or not os.path.isfile(f): raise Broke("no talk was given", True)
    d = K.root(job.run.name, "talk"); film, words = os.path.join(d, "talk.mp4"), os.path.join(d, "words.json"); mark = f"{os.path.abspath(f)} {os.path.getsize(f)}"; same = safe.read_json(os.path.join(d, "from.json")) == mark
    if not same or not os.path.isfile(film):
        job.tell("Makes the talk's pictures even")
        with safe.heavy("reading a talk", sort="stills"): ff("-i", f, "-vf", f"fps={FPS}", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", "-threads", "6", film[:-4] + ".mov", what="reading the talk"); ff("-i", film[:-4] + ".mov", "-map", "0:v", "-c", "copy", film); ff("-i", film[:-4] + ".mov", "-vn", "-ac", "2", film[:-4] + ".wav")
        os.remove(film[:-4] + ".mov"); safe.write_json(os.path.join(d, "views.json"), views(film)); safe.write_json(os.path.join(d, "from.json"), mark)
        if os.path.isfile(words) and not same: os.remove(words)
    if not os.path.isfile(words):
        job.tell("Listens to the talk"); t = time.time()
        with safe.heavy("listening to a talk", sort="speech"):
            r = programs.run([programs.PY, os.path.abspath(__file__), "hear", film[:-4] + ".wav", words], 3600, "the listener")
        if not os.path.isfile(words): raise Broke("the talk could not be heard: " + (r.stderr or "")[-400:])
    import watch_reference as R
    L, V, info = safe.read_json(words), safe.read_json(os.path.join(d, "views.json"), []), R.probe(film); up = info["height"] > info["width"]; t = {"film": film, "sound": film[:-4] + ".wav", "words": words, "views": V, "seconds": info["seconds"], "w": 1080 if up else 1920, "h": 1920 if up else 1080, "source": f"{info['width']} x {info['height']}"}
    text = f"The talk is {clock(info['seconds'])} long, {len(L)} words, filmed {t['source']}, {'upright' if up else 'lying'}; the short is made {t['w']} x {t['h']}. The words were heard by a speech model: names and rare words can be wrong. Who speaks is not marked: look.\nThe camera changes at: " + (", ".join(f"{v:.2f}" for v in V) or "never") + " s.\n\nEvery line: from-to in seconds of the talk, the words.\n" + K.spoken(L)
    return {**{g: content(text, [], {"talk": t}) for g in job.gives}, "said": f"{len(L)} words heard, {len(V)} changes of the camera"}

# ---------- the plan ----------
COLUMNS = ("row", "seconds", "sentence", "what the viewer feels or understands", "speaker", "picture", "why this sentence needs it", "stressed word", "comes and goes", "from the store"); SPEAKER = ("full", "beside", "small", "away")
def rows(t):
    out = []
    for l in (t or "").splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if not l.strip().startswith("|") or len(c) < 9 or not re.match(r"\d+$", c[0]): continue
        m = re.search(r"([\d.]+)\s*(?:-|to|–)\s*([\d.]+)", c[1]); out.append({"n": int(c[0]), "a": float(m[1]) if m else None, "b": float(m[2]) if m else None, **dict(zip(COLUMNS[2:], c[2:] + [""] * 10))})
    return out
def bad_plan(t, cut):
    if not cut: return ["no cut was tried yet: the plan stands on the last cut you tried (tool cut)"]
    R, long, bad = rows(t), cut["seconds"], []
    if not K.SHORTEST <= long <= K.LONGEST: bad.append(f"the short is {long:.1f} s long; 45 to 60 seconds are wanted")
    if not R: return bad + ["there is no table with rows like | 1 | 0.00-2.40 | ... |, ten columns"]
    at = 0.0
    for r in R:
        if r["a"] is None or r["b"] <= r["a"]: bad.append(f"row {r['n']}: the seconds cannot be read (from-to)"); continue
        if abs(r["a"] - at) > .35: bad.append(f"row {r['n']} begins at {r['a']:.2f}, the row before it ended at {at:.2f}: the rows follow each other without a hole")
        at = r["b"]
        if not r["speaker"].lower().startswith(SPEAKER): bad.append(f"row {r['n']}: the column speaker begins with one of: " + ", ".join(SPEAKER))
        for c in COLUMNS[2:9]:
            if not r[c]: bad.append(f"row {r['n']}: the column \"{c}\" is empty")
    if abs(at - long) > .4: bad.append(f"the last row ends at {at:.2f}, the short at {long:.2f}")
    return bad[:14]
FORM = ("\n\nWhen the cut stands and you know every moment, answer with the plan and nothing else, in this form:\n=== plan ===\nTitle: ...\nThe thought: one sentence, what a stranger takes away\nThe feeling: one sentence, how it should feel from the first second to the last\n"
        "| " + " | ".join(COLUMNS) + " |\n(one line a moment, its number first; seconds of the short, from-to, the rows follow each other without a hole from 0 to the end. speaker begins with full, beside, small or away; add \"cut out\" where something stands behind him or he stands on a drawn page. A cell never holds the sign |.)\n"
        "What stays the same: two or three lines\nSounds: none, or one line each: - <name of the sound> at <second>\nMusic: none, or <name of the music>")
def bench_of(job, d, extra): safe.write_json(os.path.join(d, "bench.json"), {**(K.setup(d)), **extra, "store": store_of(job.run)})
def notes(job): return ["THE USER'S NOTE\n" + "\n".join("- " + (f"at {x['at']} s: " if x.get("at") is not None else "") + x["text"] for x in job.notes)] if job.notes else []
WORKS = ("Last, for a team that will make the next shorts of this project: a list of the separate works it would need to do what you did alone. For each work: its name, what goes in, what comes out, which work has to be finished before it, how its result is checked, which faults were usual, how often you did it in this short, and whether code can do it, a simple helper with a clear order, or only somebody with your eye. "
         "Name also what must stay in one hand, and what has to stay the same through the whole short. Change nothing any more, call no tool.\n\nCOUNTED BY THE APP (each message is laid to the sort of work that the next entry of the record names)\n")
def edit(job, maker):
    import flow_work as FW
    t = data(job, "talk"); d = K.root(job.run.name, "editor"); bench_of(job, d, {"video": t["film"], "words": t["words"], "views": t["views"], "seconds": t["seconds"], "fps": FPS, "w": t["w"], "h": t["h"]}); before = next((job.earlier(g) for g in job.gives if job.run.Q[g]["gate"]), None); begun = bool(B.lines(d, "calls.jsonl"))
    text = FW.own_things(job.agent) + [FW.told(job.run.Q[x], job.read(x)) for x in job.used]; C = safe.read_json(os.path.join(d, "cut.json"))
    if before and not before.get("none"): text.append("YOUR PLAN AS IT STANDS\n" + before["text"])
    elif begun: text.append("YOU HAVE WORKED ON THIS BEFORE and were broken off: your record is there (log with read: true)." + (f" The last cut you tried: {json.dumps([{'from': p['s'], 'to': p['e']} for p in C['passages']])}." if C else ""))
    text += notes(job) + ["YOUR JOB NOW: " + ("change the plan (and the cut, if the note touches it) as the note says; what it does not touch stays." if job.notes else "choose the passages and write the plan of the short.") + FORM]; w, over = W.hands(job, maker, d, K.EDITOR)
    try:
        said = maker.talk(job, w, "\n\n".join(text))
        for _ in range(4):
            plan = re.split(r"=== ?plan ?===", said)[-1].strip(); C = safe.read_json(os.path.join(d, "cut.json")); bad = bad_plan(plan, C)
            if not bad: break
            said = maker.talk(job, w, "The plan cannot be used yet:\n- " + "\n- ".join(bad) + "\nGive the whole plan again in the same form.")
        else: raise Broke("the plan could not be read after four tries: " + "; ".join(bad[:3]))
        list_ = maker.talk(job, w, WORKS + W.told(d)) if any("work" in (job.run.Q[g]["name"] + g).lower() for g in job.gives) and not job.notes else None
    finally: over.set(); w.close()
    head = f"The short: {C['seconds']:.2f} s, out of the talk " + ", ".join(f"{clock(p['s'])}-{clock(p['e'])}" for p in C["passages"]) + "\n\n"; out = {}
    for g in job.gives:
        n = (job.run.Q[g]["name"] + g).lower()
        if "record" in n: out[g] = content(B.log_text(d) or "(nothing)")
        elif "work" in n: out[g] = content((list_ or (job.earlier(g) or {}).get("text") or "") + ("\n\nCounted by the app\n" + W.told(d) if list_ else ""))
        else: out[g] = content(plan, [], {"cut": C, "plan": plan}) if "plan" in n else content(head + K.spoken(C["words"]), [], {"cut": C})
    return {**out, "said": f"{C['seconds']:.1f} s, {len(rows(plan))} moments"}

# ---------- the footage of the short ----------
def clean_tails(d):
    """the end of a passage may hold the first syllable of a word that was not kept (the listener had not heard that word, so nobody knew): where the voice has died down and rises again before the join, it stays silent. No second moves. -> the seconds that were made silent"""
    import wave, numpy as np
    f, S, keep = os.path.join(d, "voice.wav"), K.setup(d), os.path.join(d, "voice as cut.wav"); W_ = safe.read_json(S["words"], []); out = []
    if os.path.isfile(keep): return []
    shutil.copyfile(f, keep)
    with wave.open(keep) as h: p = h.getparams(); x = np.frombuffer(h.readframes(p.nframes), np.int16).reshape(-1, p.nchannels).astype(np.float32)
    R = p.framerate; hop = R // 100
    for j in S.get("joins") or []:
        end = max((w[2] for w in W_ if w[1] < j - .02), default=j)
        if not .08 <= j - end <= .4: continue                                  # a longer silence was wanted by the Editor: a smile, a laugh
        a, b = int((end - .02) * R), int(j * R); L = np.array([10 * np.log10(np.mean((x[i:i + hop] / 32768) ** 2) + 1e-10) for i in range(a, b - hop + 1, hop)])
        if len(L) < 6: continue
        up = [k for k in range(2, len(L) - 1) if L[k] < -34 and L[k + 1:].max(initial=-99) > L[k] + 9 and L[k + 1:].max(initial=-99) > -36]
        if up: k = min(up, key=lambda q: L[q]); i = a + k * hop; n = min(hop, b - i); x[i:i + n] *= np.linspace(1, 0, n)[:, None]; x[i + n:b] = 0; out.append((round(i / R, 2), j))
    with wave.open(f, "wb") as h: h.setparams(p); h.writeframes(np.clip(x, -32768, 32767).astype(np.int16).tobytes())
    return out
def lay(job, maker):
    t, C, plan = data(job, "talk"), data(job, "cut"), data(job, "plan"); d = K.root(job.run.name, "maker"); P = C["passages"]; mark = hashlib.sha1(json.dumps([[p["s"], p["e"]] for p in P] + [t["film"]]).encode()).hexdigest(); n = sum(round((p["e"] - p["s"]) * FPS) for p in P); film = os.path.join(d, "short.mp4"); foot = os.path.join(d, "footage")
    if safe.read_json(os.path.join(d, "laid.json")) != mark and safe.read_json(os.path.join(d, "talk is cut.json")) != mark:
        for x in ("footage", "cutout", "ref"): shutil.rmtree(os.path.join(d, x), ignore_errors=True)
        if os.path.isfile(os.path.join(d, "voice as cut.wav")): os.remove(os.path.join(d, "voice as cut.wav"))
        os.makedirs(foot); os.makedirs(os.path.join(d, "page"), exist_ok=True); job.tell("Cuts the talk")
        fc = "".join(f"[{2 * i}:v]setpts=PTS-STARTPTS,trim=end_frame={round((p['e'] - p['s']) * FPS)}[v{i}];[{2 * i + 1}:a]asetpts=PTS-STARTPTS,atrim=end={p['e'] - p['s']:.4f},afade=t=in:d=0.012,afade=t=out:st={p['e'] - p['s'] - .02:.4f}:d=0.02[a{i}];" for i, p in enumerate(P)) + "".join(f"[v{i}][a{i}]" for i in range(len(P))) + f"concat=n={len(P)}:v=1:a=1[v][a];[v]scale={t['w']}:{t['h']}:force_original_aspect_ratio=increase:flags=lanczos,crop={t['w']}:{t['h']},setsar=1[o]"
        each = [x for p in P for x in ("-threads", "1", "-ss", f"{max(0, p['s'] - .3 / FPS):.4f}", "-t", f"{p['e'] - p['s'] + .1:.4f}", "-i", t["film"], "-ss", f"{p['s']:.4f}", "-t", f"{p['e'] - p['s'] + .1:.4f}", "-i", t["sound"])]      # an input for each passage: one input for all of them kept up to 5 GB of pictures waiting
        with safe.heavy("cutting a talk", sort="cut"):
            ff(*each, "-filter_complex", fc, "-map", "[o]", "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-g", "15", "-pix_fmt", "yuv420p", "-r", str(FPS), "-threads", "6", film, "-map", "[a]", "-c:a", "pcm_s16le", os.path.join(d, "raw.wav"), what="cutting the talk")
            m = programs.run(["ffmpeg", "-hide_banner", "-nostdin", "-i", os.path.join(d, "raw.wav"), "-af", "ebur128", "-f", "null", "-"], 300, "measuring the voice"); loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m.stderr)[-1]); safe.write_json(os.path.join(d, "loud.json"), loud)
            ff("-i", os.path.join(d, "raw.wav"), "-af", f"volume={-15 - loud:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled", "-ar", "48000", os.path.join(d, "voice.wav"), what="the voice's loudness"); ff("-i", film, "-q:v", "2", "-frames:v", str(n), "-threads", "6", os.path.join(foot, "f%05d.jpg"), what="the footage picture by picture")
        safe.write_json(os.path.join(d, "talk is cut.json"), mark)
    if safe.read_json(os.path.join(d, "laid.json")) != mark:
        loud = float(safe.read_json(os.path.join(d, "loud.json")) or -20)
        job.tell("Finds the faces"); f = os.path.join(d, "faces.json"); tool = os.path.join(APP, "research", "night of roles", "tools for the speaker", "face.py")
        with safe.heavy("finding the faces", sort="cut"): r = programs.run([programs.PY, tool, film, "-o", f[:-5] + ".txt", "--json", f], 900, "finding the faces", env={"HEAVY_LOCK": os.path.join(d, "own lock")})      # the lock is held here for all of it: the tool asks for a turn every ten seconds and stood at the end of the line each time
        F = (safe.read_json(f) or {}).get("rows") or []
        have = len(glob.glob(os.path.join(glob.escape(foot), "*.jpg"))); at, J = 0, []
        for p in P[:-1]: at += round((p["e"] - p["s"]) * FPS); J.append(round(at / FPS, 3))
        safe.write_json(os.path.join(d, "words.json"), C["words"]); bench_of(job, d, {"video": film, "words": os.path.join(d, "words.json"), "seconds": have / FPS, "fps": FPS, "w": t["w"], "h": t["h"], "joins": J, "views_here": K.views_of(t["views"], P), "faces": [[x["t"], *x["faces"]] for x in F if x["faces"]], "loud": loud}); safe.write_json(os.path.join(d, "laid.json"), mark)
    bench_of(job, d, {}); S = K.setup(d); whole = int(round(S["seconds"] * FPS)); want = wanted(plan, whole)
    if want: job.tell("Cuts the speaker out, as drafts"); K.cut_out(d, want, 900, job=job); job.check()
    clean_tails(d)
    made = K.talk_js(d); text = f"The footage of the short: {S['seconds']:.2f} s, {whole} pictures, {S['w']} x {S['h']}, {FPS} a second, with the talk's own sound (its loudness was {S['loud']:.1f} LUFS, now -15; nothing else was changed).\nPassages meet at: " + (", ".join(f"{x:.2f}" for x in S["joins"]) or "nowhere") + " s. The talk changes its camera at: " + (", ".join(f"{x:.2f}" for x in S["views_here"]) or "nowhere") + " s.\nThe speaker without his background is there for: " + (", ".join(f"{a / FPS:.2f}-{b / FPS:.2f}" for a, b in made) or "no second") + " s.\nEvery half second, the faces as x y width height: " + "; ".join(f"{x[0]:.1f}: " + " and ".join(" ".join(map(str, q)) for q in x[1:]) for x in S["faces"]) + "\n\nTHE WORDS IN THE SHORT'S OWN SECONDS\n" + K.spoken(C["words"])
    return {**{g: content(text, [], {"home": d}) for g in job.gives}, "said": f"{S['seconds']:.1f} s, the speaker cut out in {len(want)} pictures"}

def wanted(plan, whole): return sorted({f for r in rows(plan) if "cut out" in r["speaker"].lower() for f in range(max(0, round(r["a"] * FPS) - 4), min(whole, round(r["b"] * FPS) + 5))})
BUDGET = 170                                                                    # pictures the fine model may still make for one short: about ten minutes on the processor
EDGE_TIME = 600                                                                # seconds
def worth_it(d, plan, whole):
    """whole rows, first those in which he stands on another ground (small, beside: there a rough edge is seen), then those with something behind him, as long as the budget lasts; the drafts stay for the rest"""
    got = lambda f: os.path.isfile(os.path.join(d, "cutout_fine", f"f{f + 1:05d}.png")) or f in had; had = set((safe.read_json(os.path.join(d, "edge.json")) or {}).get("pictures") or []); out, left = set(), BUDGET
    for r in sorted((r for r in rows(plan) if "cut out" in r["speaker"].lower()), key=lambda r: (r["speaker"].lower().startswith("full"), r["n"])):
        F = {f for f in range(max(0, round(r["a"] * FPS) - 4), min(whole, round(r["b"] * FPS) + 5))}; new = sum(not got(f) for f in F - out)
        if new <= left: out |= F; left -= new
    return sorted(out)
def fine_edges(job, most=None):
    """the same pictures of the speaker with a fine edge: made in a folder of their own, put in place all at once -> (all, made now)"""
    if K.setup(data(job, "home")).get("drafts"): return 0, 0                  # a try-out that keeps the draft edge (bench.json "drafts": true)
    d = data(job, "home"); S = K.setup(d); now = "cutout"; want = worth_it(d, data(job, "plan"), int(round(S["seconds"] * FPS))); had = (safe.read_json(os.path.join(d, "edge.json")) or {}); mark = safe.read_json(os.path.join(d, "laid.json")); have = set(had.get("pictures") or []) if had.get("of") == mark else set(); todo = [f for f in want if f not in have]; left = len(todo)
    of = os.path.join(d, "cutout_fine", "of.txt")
    if had.get("of") != mark and os.path.isdir(os.path.dirname(of)) and safe.read_json(of) not in (mark, None): shutil.rmtree(os.path.dirname(of), ignore_errors=True)
    os.makedirs(os.path.dirname(of), exist_ok=True); safe.write_json(of, mark, None)
    t0 = time.time(); made = lambda f: os.path.isfile(os.path.join(d, "cutout_fine", f"f{f + 1:05d}.png"))
    while left and (more := (EDGE_TIME if most is None else most) - (time.time() - t0)) > 45:              # with the waiting for room: a film never waits longer for it; the rows that are whole by then get the fine edge
        job.tell(f"Cuts the speaker out with a fine edge: {left} pictures to go", 1 - left / len(todo))
        if not K.give_way(job, more - 30): break
        _, left = K.cut_out(d, [f for f in todo if not made(f)], min(120, more - 20), "fine", "cutout_fine", job); job.check()
    runs = []                                                                  # rows as they lie in the short: a stretch is used only when all of it is there
    for f in todo: runs[-1].append(f) if runs and runs[-1][-1] == f - 1 else runs.append([f])
    todo = [f for r in runs if all(made(f) for f in r) for f in r]
    if todo:
        for f in todo: os.replace(os.path.join(d, "cutout_fine", f"f{f + 1:05d}.png"), K.cut_name(d, f))
        all_, R = sorted(have | set(todo)), []
        for f in all_: R[-1].__setitem__(1, f) if R and R[-1][1] == f - 1 else R.append([f, f])
        safe.write_json(os.path.join(d, "edge.json"), {"of": mark, "pictures": all_, "fine": R}, None); K.talk_js(d)
    return len(want), len(todo)
def edge(job, maker): n, m = fine_edges(job); return {**{g: content(f"{n} pictures of the speaker without his background have the fine edge.", [], {"edge": n}) for g in job.gives}, "said": f"{m} pictures"}

# ---------- the Maker ----------
END = "\n\nWhen you judge that it is done, answer in at most ten short lines: what stands, which rows of the plan came out as planned and which differently, and the seconds that are weakest."
def make(job, maker):
    import flow_work as FW
    d = data(job, "home"); bench_of(job, d, {}); begun = bool([f for f in B.page_files(d) if f != "talk.js"]); text = FW.own_things(job.agent) + [FW.told(job.run.Q[x], job.read(x)) for x in job.used]
    if begun: text.append("YOU HAVE WORKED ON THIS BEFORE. Your page's folder and your record are as you left them (files, read, and log with read: true). " + ("Keep your work; change what the note touches." if job.notes else "The plan or the footage changed since, or you were broken off: change what that touches, go on from there, and begin nothing anew that stands."))
    text += notes(job) + [f"YOUR JOB NOW: {'; '.join(job.step['works']) or 'the whole picture'}." + END]; w, over = W.hands(job, maker, d, K.MAKER)
    try:
        said = maker.talk(job, w, "\n\n".join(text))
        for _ in range(4):
            lack = [] if W.whole(d) else ["the page as it stands now is not filmed whole: call film for the whole length, and look at what came out, before you say that it is done"]
            if not B.lines(d, "log.jsonl"): lack.append("the production record is empty")
            if not lack: break
            said = maker.talk(job, w, "Not yet: " + "; and ".join(lack) + "." + END)
        safe.write_text(os.path.join(d, "last words.md"), said); list_ = maker.talk(job, w, WORKS + W.told(d)); safe.write_text(os.path.join(d, "kinds of work.md"), list_ + "\n\n" + W.told(d))
    finally: over.set(); w.close()
    out = {}
    for g in job.gives:
        n = (job.run.Q[g]["name"] + g).lower(); out[g] = content(B.log_text(d)) if "record" in n else content(list_ + "\n\nCounted by the app\n" + W.told(d)) if "work" in n else content(f"{said}\n\nThe page lies in {os.path.relpath(d, APP)}, state {B.state(d)}:\n" + "\n".join(B.page_files(d)[:200]), [], {"home": d, "state": B.state(d), "plan_v": job.used.get("plan")})
    return {**out, "said": said}

# ---------- the film ----------
def film(job, maker):
    import flow_tools_short as T
    d, plan = data(job, "home"), data(job, "plan"); S = K.setup(d); n = int(round(S["seconds"] * FPS)); F = list(range(n)); f = os.path.join(d, "films"); os.makedirs(f, exist_ok=True); v = len(glob.glob(os.path.join(glob.escape(f), "film v*.mp4"))) + 1; P = {}
    clean_tails(d); fine_edges(job, 0)                                                            # only where the plan names him cut out: a Maker has drafts made of nearly the whole short, that would be hours
    job.tell("Films every picture")
    with safe.heavy("filming a page", sort="stills"):
        for k in range(0, n, 240): P.update(B.mine(d, F[k:k + 240])[0]); job.check()
        q = os.path.dirname(P[0]); silent, out = os.path.join(d, "silent.mp4"), os.path.join(f, f"film v{v}.mp4")
        ff("-framerate", str(FPS), "-i", os.path.join(q, "f%05d.jpg"), "-frames:v", str(n), "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-crf", "16", "-preset", "medium", "-threads", "6", "-movflags", "+faststart", silent, what="joining the film")
        snd, mus = T.cards("sounds"), T.cards("music"); part = lambda name: (re.search(rf"^\W*{name}:(.*?)(?=^\W*[A-Z][a-z ]+:|\Z)", plan, re.M | re.S) or [0, ""])[1]; X = [{"do": "sound", "card": m[1], "at": round(float(m[2]) * FPS) + 1, "under": 10} for m in re.finditer(r"([a-z][a-z0-9-]+) at ([\d.]+)", part("Sounds")) if m[1] in snd]; music = next(({"card": c, "from": 0} for c in mus if re.search(rf"\b{re.escape(c)}\b", part("Music"))), {})
        if X or music:                                                         # the mix comes out with its peaks at the very top: brought down, or it clips in what a phone plays
            mix = os.path.join(d, "mixed.mp4"); told = T.with_sound(job, silent, mix, os.path.join(d, "voice.wav"), music, X, n / FPS, {**T.LOOK, "music_under": 20})
            ff("-i", mix, "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-af", "volume=-1.2dB,alimiter=limit=0.82:attack=2:release=50:level=disabled", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out, what="bringing the peaks down"); os.remove(mix)
        else: told = []; ff("-i", silent, "-i", os.path.join(d, "voice.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{n / FPS:.3f}", "-movflags", "+faststart", out, what="laying the talk's sound")
    job.tell("Lays the sheets"); up = S["h"] > S["w"]; cols, per = (8, 24) if up else (5, 25); sheets = []; L = list(range(0, n, FPS // 2))
    for k in range(0, len(L), per): g = os.path.join(f, f"sheet v{v}, part {k // per + 1}.jpg"); B.board([[(P[x], f"{x / FPS:.1f} s") for x in L[k:k + per][i:i + cols]] for i in range(0, len(L[k:k + per]), cols)], cols, 240 if up else 384).save(g, quality=88); sheets.append(g)
    bad = B.seen_by_code(P, safe.read_json(os.path.join(d, "frames", B.state(d), "letters.json"), []) or [], FPS); safe.write_json(os.path.join(f, f"seen by code v{v}.json"), bad); res = {}
    for g in job.gives:
        k = job.run.Q[g]["kind"]; res[g] = content(f"Version {v}: {n / FPS:.1f} s, {S['w']} x {S['h']}, with the talk's own sound" + (", and from the app's shelf: " + "; ".join([*told, *([music["card"]] if music else [])]) if X or music else "") + ".", [out], {"film": out, "version": v}) if k == "video" else content("Two pictures for every second.", sheets) if k == "list" else content("What code saw in every picture (it does not know what is meant):\n" + ("\n".join("- " + b for b in bad) or "- nothing"))
    return {**res, "said": f"Version {v}: {n / FPS:.1f} s"}
if __name__ == "__main__" and sys.argv[1:2] == ["hear"]: hear(*sys.argv[2:4])
