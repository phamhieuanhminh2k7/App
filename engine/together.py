# CODE PUTS THE VIDEO TOGETHER (30 December 2026), so that no agent needs another agent's video (engine/structure.py). An agent with assigned work gives its change as pieces, each with its place and its seconds:
#   piece: <file> | from 12.4 | to 15.2                         a whole picture of the video (see-through where it lets the others through)
#   piece: <file> | from 12.4 | to 15.2 | x 540 | y 300 | w 400     smaller: its left upper corner and its width, in points of the video
#   sound: <file> | from 12.4 | to 15.2 | db -8                  music, a sound effect
# The same lines in the Assignments are what lies under all changes (the recording as the Allocator cut it). A voice made in the workflow is laid by itself. Who reads another's change log lies on top of it.
# After each agent the video as it stands with its change is made small, for the owner; at the end the whole one. It is made in parts of ten seconds: after a correction only the parts it touches are made again.
import concurrent.futures, filecmp, hashlib, json, math, os, re, shutil
import safe, structure, layered as Y, kit as K, flow_skill as FS
from flow import Broke, content
LINE = re.compile(r"^[ \t]*(?:[-*][ \t]*)?`?(piece|sound):[ \t]*(.+?)`?[ \t]*$", re.M | re.I); PART, LOUD, PEAK = 10, -14, -1.2; IMAGE = ("png", "jpg", "jpeg", "webp", "bmp")
def size(run): return K.SIZE[run.skill.get("shape") or (FS.read(run.d["skill"]).get("shape")) or FS.SHAPES[0]]
def probe(f):
    """a picture, a film or a sound -> {w, h, seconds, fps, codec, clear, space, sound}"""
    import programs
    r = programs.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,pix_fmt,color_space,avg_frame_rate,duration:stream_tags=alpha_mode,ALPHA_MODE:format=duration", "-of", "json", f], 60, "looking at a file")
    try: j = json.loads(r.stdout or "{}")
    except ValueError: j = {}
    S = j.get("streams") or []; v = next((s for s in S if s["codec_type"] == "video"), {}); a, b = (list(map(float, (v.get("avg_frame_rate") or "0/1").split("/"))) + [1])[:2]; T = v.get("tags") or {}; still = os.path.splitext(f)[1].lower().lstrip(".") in IMAGE
    return {"w": v.get("width") or 0, "h": v.get("height") or 0, "seconds": 0 if still else float((j.get("format") or {}).get("duration") or v.get("duration") or 0), "still": still, "fps": a / b if a and b else 0, "codec": v.get("codec_name") or "", "clear": "1" in (T.get("alpha_mode"), T.get("ALPHA_MODE")), "yuv": str(v.get("pix_fmt") or "").startswith("yuv"), "space": v.get("color_space") or "", "sound": any(s["codec_type"] == "audio" for s in S)}
def read(text, folder, wh=None, kept=()):
    """the lines of a change -> ([piece], what is wrong with them). kept: the pieces of its version before: a file it cleared from its folder since is taken from there"""
    L, bad, had = [], [], {p.get("named"): p["file"] for p in kept}
    for kind, rest in LINE.findall(text or ""):
        kind = kind.lower(); f, *more = [x.strip().strip("`\"'") for x in rest.split("|")]; n = f; f = f if os.path.isabs(f) else os.path.join(folder, f); n = named(f, folder); p = {"kind": kind, "named": n}; f = f if os.path.isfile(f) else had.get(n, f); say = lambda t: bad.append(f"{os.path.basename(f)}: {t}")
        for x in more:
            m = re.fullmatch(r"(from|to|x|y|w|db)[ :=]*(-?\d+(?:\.\d+)?)[ ]*(?:s|px|db)?", x, re.I)
            if m: p[m[1].lower()] = float(m[2])
            elif x: say(f"'{x}' is not understood; a line is {kind}: <file> | from <second> | to <second>" + (" | x .. | y .. | w .." if kind == "piece" else " | db .."))
        if not os.path.isfile(f): say("this file is not there"); continue
        q = probe(f); p.update(file=f, **{k: q[k] for k in ("still", "seconds", "fps", "codec", "clear", "yuv", "space")})
        if kind == "sound":
            if not q["sound"]: say("has no sound in it"); continue
            p.setdefault("from", 0.0); p.setdefault("to", p["from"] + q["seconds"]); p["to"] = min(p["to"], p["from"] + q["seconds"])
        else:
            if not q["w"]: say("is no picture and no film"); continue
            if "from" not in p or "to" not in p: say("says no from and to"); continue
            if p["to"] - p["from"] < .02: say("ends before it begins"); continue
            if not q["still"] and q["seconds"] < p["to"] - p["from"] - .12: say(f"is {q['seconds']:.2f} s long and shall be seen for {p['to'] - p['from']:.2f} s"); continue
            if not any(k in p for k in "xyw"):
                if wh and abs(q["w"] / q["h"] / (wh[0] / wh[1]) - 1) > .02: say(f"is {q['w']} x {q['h']}, so it does not fill the picture of {wh[0]} x {wh[1]}. Give it that shape, or say x, y and w"); continue
            else: p.setdefault("x", 0.0); p.setdefault("y", 0.0); p.setdefault("w", float(q["w"]))
        if p["from"] < 0: say("begins before the video"); continue
        L.append(p)
    return L, bad
def named(f, folder):
    """a file as its maker names it: from its own folder on"""
    f, d = os.path.abspath(f), os.path.abspath(folder); return (os.path.relpath(f, d) if safe.inside(f, d) else f).replace("\\", "/")
def lines(text, folder):
    """the same words, each line in one form, so that a later correction finds them as they were"""
    def one(m): f, *more = [x.strip().strip("`\"'") for x in m[2].split("|")]; return f"{m[1].lower()}: " + " | ".join([named(f if os.path.isabs(f) else os.path.join(folder, f), folder), *more])
    return LINE.sub(one, text)
# ---------- what lies in a video now ----------
def of(run, rid):
    r = run.R.get(rid) or {}; c = run.load_content(rid, r.get("v") or 0) or {}; return [dict(p) for p in (c.get("data") or {}).get("pieces") or [] if os.path.isfile(p["file"])]
def whole(p): return p["kind"] == "piece" and "w" not in p and p["yuv"] and not p["clear"]      # it fills the picture and lets nothing through
def again(p, u):
    """is it what the Assignments lay under everything already? An agent that names it once more among its own pieces would hide the work of all the others with it (30 December 2026: 64 effects gone)"""
    return whole(p) and abs(p["from"] - u["from"]) < .02 and os.path.getsize(p["file"]) == os.path.getsize(u["file"]) and filecmp.cmp(p["file"], u["file"], shallow=False)
def side_by_side(C):
    """the pieces of agents that do not know of each other -> one list: the whole pictures of all of them, over these what lets something through (a flash, a sign). Inside the pieces of one agent its own order holds"""
    if len(C) < 2: return [p for L in C for p in L]
    low = [[whole(p) or any(whole(q) and q["from"] < p["to"] and p["from"] < q["to"] for q in L[k + 1:]) for k, p in enumerate(L)] for L in C]
    return [p for want in (True, False) for L, M in zip(C, low) for p, m in zip(L, M) if m == want]
def layers(run, own=None, mine=None):
    """everything from the bottom to the top. own: the resource that is just being given, mine: its pieces -> (pieces, the voice or None)"""
    o = run.skill; Q = run.Q; L = mine if own == structure.BOX else of(run, structure.BOX); L = [{**p, "by": "assignments"} for p in L or []]
    if own != structure.BOX:
        under = [p for p in L if whole(p)]
        for group in structure.levels(o):
            C = [[{**p, "by": a["id"]} for g in structure.gives(a) if g in Q and Q[g]["kind"] == "change" for p in (mine if g == own else of(run, g)) if not any(again(p, u) for u in under)] for a in group]; L += side_by_side(C)
    v = next((f for a in o["agents"] if not a.get("rests") for g in structure.gives(a) if g in Q and Q[g]["kind"] == "sound" and run.R[g]["v"] for f in (run.load_content(g, run.R[g]["v"]) or {}).get("files") or []), None); return L, v
def ends(L, voice): return probe(voice)["seconds"] if voice else max([p["to"] for p in L if p["by"] == "assignments"] or [p["to"] for p in L] or [0])
def rate(L):
    """pictures a second: 60 when a whole picture has them, as many as the recording under everything has when that is a film's 24 or 25 (it would stutter otherwise), else 30"""
    if any(p["kind"] == "piece" and p["fps"] > 45 and "w" not in p for p in L): return 60
    F = {round(p["fps"]) for p in L if p["by"] == "assignments" and whole(p) and not p["still"]}; return F.pop() if len(F) == 1 and F <= {24, 25} else 30
def as_it_is(S, voice): return not voice and len(S) == 1 and S[0].get("by") == "assignments" and not S[0].get("db")      # the sound of the recording and nothing else: its loudness stays as it is
# ---------- the pictures ----------
def mark(L, a, b, wh, fps, small):
    # a piece is copied from version to version with its time: the same name, size and time are the same piece
    st = lambda f: (lambda s: (s.st_size, s.st_mtime_ns))(os.stat(f)); return hashlib.sha1(json.dumps([a, b, wh, fps, small, 2, [[os.path.basename(p["file"]), st(p["file"]), *(p.get(k) for k in ("from", "to", "x", "y", "w"))] for p in L]]).encode()).hexdigest()[:16]
def part(L, a, b, wh, fps, small, to):
    """the pictures a up to b (counted in pictures of the video), everything that is seen in them laid on each other"""
    W, H = (n // 2 // 2 * 2 for n in wh) if small else wh; z = W / wh[0]; n = b - a; I, G, last = ["-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={fps}"], ["[0:v]format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[v0]"], "v0"
    for k, p in enumerate(L, 1):
        x, y = max(a, round(p["from"] * fps)), min(b, round(p["to"] * fps)); skip = (x - round(p["from"] * fps)) / fps
        if p["codec"] in ("vp8", "vp9") and p["clear"]: I += ["-c:v", "libvpx" if p["codec"] == "vp8" else "libvpx-vp9"]      # only these read its see-through part
        I += (["-loop", "1", "-framerate", fps, "-t", (y - x) / fps + .2] if p["still"] else ["-ss", f"{skip:.4f}"]) + ["-i", p["file"]]
        s = (f"{max(2, round(p['w'] * z / 2) * 2)}:-2" if "w" in p else f"{W}:{H}") + ":flags=" + ("bilinear" if small else "lanczos") + ":out_color_matrix=bt709:out_range=tv" + (":in_color_matrix=bt709" if p["yuv"] and p["space"] in ("", "unknown", "bt709") else "")
        G += [f"[{k}:v]fps={fps},scale={s},format=yuva420p,trim=end_frame={y - x},setpts=PTS-STARTPTS+{x - a}/{fps}/TB[p{k}]", f"[{last}][p{k}]overlay={round(p.get('x', 0) * z)}:{round(p.get('y', 0) * z)}:eof_action=repeat:enable='between(n,{x - a},{y - a - 1})'[v{k}]"]; last = f"v{k}"
    g = to + ".txt"; safe.write_text(g, ";\n".join(G)); tmp = to + ".new.mp4"
    try: Y.ff("-threads", 3, *I, "-/filter_complex", g, "-map", f"[{last}]", "-frames:v", n, "-r", fps, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-crf", 26 if small else 17, "-preset", "veryfast" if small else "medium", "-threads", 4, tmp, what="putting the video together"); os.replace(tmp, to)
    finally: os.path.isfile(g) and os.remove(g); os.path.isfile(tmp) and os.remove(tmp)
def pictures(job, L, seconds, wh, fps, small, d, to):
    n = max(1, round(seconds * fps)); step = PART * fps; os.makedirs(d, exist_ok=True); P = [p for p in L if p["kind"] == "piece"]; X = []
    for a in range(0, n, step):
        b = min(n, a + step); on = [p for p in P if round(p["from"] * fps) < b and round(p["to"] * fps) > a]
        for k in range(len(on) - 1, -1, -1):                                   # what lies wholly under a picture that lets nothing through is not laid at all
            p = on[k]
            if whole(p) and round(p["from"] * fps) <= a and round(p["to"] * fps) >= b: on = on[k:]; break
        X.append((on, a, b, os.path.join(d, mark(on, a, b, wh, fps, small) + ".mp4")))
    todo = [x for x in X if not os.path.isfile(x[3])]; done = [len(X) - len(todo)]
    def one(x): job.check(); part(x[0], x[1], x[2], wh, fps, small, x[3]); done[0] += 1; job.tell(f"Puts the video together: {done[0]} of {len(X)} parts", done[0] / len(X))
    with concurrent.futures.ThreadPoolExecutor(3) as T: list(T.map(one, todo))
    names = to + ".list.txt"; safe.write_text(names, "".join("file '" + os.path.abspath(x[3]).replace("\\", "/").replace("'", "'\\''") + "'\n" for x in X))
    try: Y.ff("-f", "concat", "-safe", 0, "-i", names, "-c", "copy", to, what="joining the video")
    finally: os.remove(names)
    return {os.path.basename(x[3]) for x in X}, len(todo), len(X)
# ---------- the sound ----------
def sounds(L, voice, seconds, to, small):
    """voice, music and sounds in one; the whole video at the loudness the platforms want -> True when there is any"""
    S = [{"file": voice, "from": 0, "to": seconds, "db": 0}] * bool(voice) + [p for p in L if p["kind"] == "sound" and p["from"] < seconds]
    if not S: return False
    I, G = [], []
    for k, p in enumerate(S): I += ["-i", p["file"]]; G.append(f"[{k}:a:0]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:{min(p['to'], seconds) - p['from']:.4f},asetpts=PTS-STARTPTS,volume={p.get('db', 0)}dB,adelay={round(p['from'] * 1000)}:all=1[a{k}]")
    G.append("".join(f"[a{k}]" for k in range(len(S))) + f"amix=inputs={len(S)}:normalize=0:duration=longest,apad,atrim=0:{seconds:.4f}[m]"); g, w = to + ".txt", to + ".wav"; safe.write_text(g, ";\n".join(G))
    try:
        Y.ff(*I, "-/filter_complex", g, "-map", "[m]", "-c:a", "pcm_f32le", w, what="laying the sounds"); more = []
        if not small and not as_it_is(S, voice):
            m = loudness(w)
            if m and m["input_i"] > -60: more = ["-af", f"loudnorm=I={LOUD}:TP={PEAK}:LRA=20:linear=true:" + ":".join(f"{a}={m[b]}" for a, b in (("measured_I", "input_i"), ("measured_TP", "input_tp"), ("measured_LRA", "input_lra"), ("measured_thresh", "input_thresh"), ("offset", "target_offset")))]
        Y.ff("-i", w, *more, "-ar", 48000, "-c:a", "aac", "-b:a", "128k" if small else "256k", to, what="the sound of the video")
    finally: [os.remove(x) for x in (g, w) if os.path.isfile(x)]
    return True
def loudness(f):
    import programs
    r = programs.run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", f, "-af", f"loudnorm=I={LOUD}:TP={PEAK}:LRA=20:print_format=json", "-f", "null", "-"], 600, "measuring the sound"); m = re.search(r"\{[^{}]*input_i[^{}]*\}", r.stderr or "")
    try: return {k: float(v) for k, v in json.loads(m[0]).items() if k != "normalization_type"} if m else None
    except ValueError: return None
# ---------- the video ----------
def made(job, L, voice, small, to):
    run = job.run; wh = size(run); s = ends(L, voice)
    if s <= 0 or not any(p["kind"] == "piece" for p in L): return None
    d = os.path.join(run.folder, "Made", "together", "small" if small else "whole"); quiet, snd = to + ".quiet.mp4", to + ".m4a"; os.makedirs(os.path.dirname(to), exist_ok=True)
    try:
        used, new, all_ = pictures(job, L, s, wh, rate(L), small, d, quiet); heard = sounds(L, voice, s, snd, small)
        Y.ff("-i", quiet, *(["-i", snd, "-map", "0:v", "-map", "1:a"] if heard else []), "-c", "copy", "-movflags", "+faststart", to, what="the video with its sound")
    finally: [os.remove(x) for x in (quiet, snd) if os.path.isfile(x)]
    if not small: [os.remove(os.path.join(d, x)) for x in os.listdir(d) if x not in used]
    return {"seconds": s, "parts": all_, "new": new, "heard": heard, "wh": wh}
def given(job, g, text, folder, keep):
    """an agent gives its change, or the Assignments: its pieces are kept with the video as a version of its own, and the video as it stands with them is made for the owner -> content"""
    L, bad = read(text, folder, size(job.run), of(job.run, g))
    if bad: raise Broke("; ".join(bad[:4]))
    there = {}
    for p in L:
        if p["file"] not in there: there[p["file"]] = keep(p["file"])
        p["file"] = there[p["file"]].replace("\\", "/")
    A, voice = layers(job.run, g, L); first = []
    if any(p["kind"] == "piece" for p in L) or job.run.Q[g]["kind"] == "change":
        to = os.path.join(job.run.folder, "Made", g, f"v{job.run.R[g]['v'] + 1} with it.mp4"); job.tell("Shows the video with it")
        with safe.heavy("putting the video together", sort="stills"): first = [to] if made(job, A, voice, True, to) else []
    return content(lines(text, folder).strip(), first + list(there.values()), {"hands": True, "pieces": L})
def film(job, maker):
    """all changes together: the whole video"""
    L, voice = layers(job.run); v = job.run.R[structure.VIDEO]["v"] + 1; to = os.path.join(job.run.folder, "Made", structure.VIDEO, f"v{v}.mp4")
    with safe.heavy("putting the video together", sort="stills"): r = made(job, L, voice, False, to)
    if not r: raise Broke("no agent gave a picture: there is nothing to put together")
    who = {a["id"]: a["name"] for a in job.run.skill["agents"]}; n = {}
    for p in L: n[p["by"]] = n.get(p["by"], 0) + 1
    t = f"Version {v}: {r['seconds']:.1f} s, {r['wh'][0]} x {r['wh'][1]}, " + ("with sound" if r["heard"] else "silent") + ". " + ", ".join(f"{who.get(k, 'Assignments')}: {x}" for k, x in n.items()) + "."
    return {structure.VIDEO: content(t, [to]), "said": t + (f" {r['new']} of {r['parts']} parts made anew." if r["new"] < r["parts"] else "")}
