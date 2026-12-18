# Mixes the sound of a project: mix(drawer) -> samples, 48000 a second, two sides. finish() brings it to the final loudness.
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                  # else numpy reserves a gigabyte of memory it never uses here
import os, re, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy import signal, ndimage
from scipy.io import wavfile

SR = 48000
CEILING = 0.89                                 # the highest a sample may go (-1 dB)
def db2(x): return 10 ** (x / 20)
def db(x): return 20 * np.log10(x + 1e-9)
def rms(x): return float(np.sqrt(np.mean(x ** 2))) if x.size else 0.0

def read(path, start=0.0, length=None, sides=2):
    cmd = ["ffmpeg", "-v", "error", "-nostdin", "-ss", str(max(0, start))] + (["-t", str(length)] if length else []) + ["-i", path, "-vn", "-f", "f32le", "-ac", str(sides), "-ar", str(SR), "pipe:"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(float).reshape(-1, sides)

def speech_level(x):
    """the level only where someone speaks"""
    hop = int(0.01 * SR); n = len(x) // hop
    if not n: return rms(x)
    env = np.sqrt(np.mean(x[:n * hop].reshape(n, -1) ** 2, axis=1)); used = env[env >= max(env.max() * 0.03, 0.002)]
    return float(np.sqrt(np.mean(used ** 2))) if len(used) else 0.0

def faster(x, speed):
    """another speed, the same pitch"""
    steps = []
    while speed > 2: steps.append(2.0); speed /= 2
    while speed < 0.5: steps.append(0.5); speed /= 0.5
    r = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[1]), "-i", "pipe:", "-af", ",".join(f"atempo={s:.5f}" for s in steps + [speed]), "-f", "f32le", "pipe:"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(float).reshape(-1, x.shape[1])

def played(dr, i):
    """the part of the file an item plays, with its effects -> samples and their level"""
    it = dr.it[i]; a, b = dr.span(i); kind = it["kind"]; speed = it.get("source", {}).get("speed", 1); x = read(dr.media.path(it["resource"]), dr.proj.from_to(i)[0], (b - a) * speed, 1 if kind == "voice" else 2)
    if speed != 1: x = faster(x, speed)
    x = x[:int(round((b - a) * SR))]
    for e in it.get("effects", []):
        s = dr.proj.time(e["start"], i) if "start" in e else a; f = dr.proj.time(e["end"], i) if "end" in e else s + e["length"] if "length" in e else b
        low = signal.sosfilt(signal.butter(4, e.get("strength", 1400), "low", fs=SR, output="sos"), x, axis=0)
        p, q = int((s - a) * SR), int((f - a) * SR); x = np.concatenate([x[:p], low[p:q], x[q:]])
    return x, speech_level(x) if kind == "voice" else rms(x) if kind == "music" else float(np.abs(x).max()) if len(x) else 0.0
def level_of(dr, i): return played(dr, i)[1]

def one(dr, i):
    """the samples of one voice line, piece of music or sound, ready to lay at its start"""
    it = dr.it[i]; a, b = dr.span(i); kind = it["kind"]; x, level = played(dr, i)
    goal = float(re.sub(r"[ voice]", "", it.get("loudness", "voice")) or 0) + dr.p["sound"]["voice_level"]
    if level: x = x * db2(goal - db(level))
    x = x * it.get("volume", 1.0)
    if any("volume" in c["set"] for c in it.get("changes", [])):
        step = np.arange(0, len(x) + 480, 480); v = np.array([dr.val(i, "volume", 1.0, a + s / SR) for s in step]); x = x * np.interp(np.arange(len(x)), step, v)[:, None]
    if it.get("duck") and kind == "music": x = x * duck_gain(dr, i, len(x))[:, None]
    return fades(x, it.get("fade_in", 0.002 if kind == "voice" else 0.01), it.get("fade_out", 0.002 if kind == "voice" else 0.01))

DUCK = {"by": 10.0, "attack": 0.12, "release": 0.35, "bridge": 0.6}
def voice_spans(dr, bridge=0.6):
    """where someone speaks: the voice lines, a gap shorter than `bridge` seconds counted as speaking (the music does not jump up between two lines)"""
    sp = sorted(dr.span(i) for i, it in dr.it.items() if it["kind"] == "voice"); out = []
    for a, b in sp:
        if out and a - out[-1][1] < bridge: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out
def duck_gain(dr, i, n):
    """the music's gain while the voice speaks: down by `by` dB, going down `attack` s before a line and back up over `release` s after it"""
    d = {**DUCK, **(dr.it[i].get("duck") if isinstance(dr.it[i].get("duck"), dict) else {})}; a = dr.span(i)[0]
    t = a + np.arange(n) / SR; low = db2(-abs(float(d["by"]))); g = np.ones(n)
    for s, e in voice_spans(dr, d["bridge"]):
        ramp = np.clip(np.minimum((t - (s - d["attack"])) / max(d["attack"], 1e-3), ((e + d["release"]) - t) / max(d["release"], 1e-3)), 0, 1)
        g = np.minimum(g, 1 - (1 - low) * ramp)
    return g

def fades(x, fin, fout):
    x = x.copy(); p, q = min(int(fin * SR), len(x)), min(int(fout * SR), len(x))
    if p: x[:p] *= np.linspace(0, 1, p)[:, None]
    if q: x[-q:] *= np.linspace(1, 0, q)[:, None]
    return x

def key_of(dr, i):
    """everything the samples of an item depend on: the same key, the same sound"""
    it = dr.it[i]; a, b = dr.span(i); on = lambda c, k: round(dr.proj.time(c[k], i) - a, 4) if k in c else None
    return ("sound", dr.media.mark(it["resource"]), it["kind"], round(dr.proj.from_to(i)[0], 4), round(b - a, 4), str([it.get(k) for k in ("loudness", "volume", "fade_in", "fade_out", "own_sound")]), it.get("source", {}).get("speed"),
            str([(e, on(e, "start"), on(e, "end")) for e in it.get("effects", [])]) if it["kind"] in ("voice", "music", "sound") else "", str([(on(c, "at"), c.get("over"), c.get("ease"), c["set"]) for c in it.get("changes", []) if "volume" in c["set"]]), dr.p["sound"]["voice_level"],
            str((it.get("duck"), [(round(x, 3), round(y, 3)) for x, y in voice_spans(dr)])) if it.get("duck") and it["kind"] == "music" else "")

def mix(dr, kinds=("voice", "music", "sound", "own")):
    n = int(round(dr.total * SR)); out = np.zeros((n, 2))
    def lay(x, at):
        s = int(round(at * SR))
        if s < 0: x = x[-s:]; s = 0
        x = x[:max(0, n - s)]; out[s:s + len(x)] += x
    def piece(i):
        it = dr.it[i]; a, b = dr.span(i); key = key_of(dr, i)
        if key not in dr.known:                 # (the footage's own sound always plays at real speed)
            dr.known[key] = (one(dr, i) if it["kind"] in kinds else fades(read(dr.media.path(it["resource"]), dr.proj.from_to(i)[0], b - a) * it["own_sound"]["volume"], 0.03, 0.03)).astype(np.float32)
        return dr.known[key], a
    with ThreadPoolExecutor(6) as pool:
        for x, at in pool.map(piece, [i for i, it in dr.it.items() if it["kind"] in kinds or ("own_sound" in it and "own" in kinds)]): lay(x, at)
    return out

def lufs(x):
    """the loudness of finished sound, as the platforms measure it"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "pipe:", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr.decode("utf-8", "replace"))[-1])

def limit(x):
    """turns down only the moments that would go over the ceiling, gently before and after"""
    need = np.minimum(1.0, CEILING / np.maximum(np.abs(x).max(axis=1), 1e-9)); w = int(0.005 * SR) | 1
    return x * np.minimum(1.0, ndimage.uniform_filter1d(ndimage.minimum_filter1d(need, 2 * w + 1), w))[:, None]

def finish(x, target, known=None):
    """known: where the gain of last time is kept, so a small change to the project is heard sooner"""
    if not np.abs(x).max(): return x, None
    gain = known["gain"] if known and "gain" in known else target - lufs(x)
    for _ in range(4):
        y = limit(x * db2(gain)); off = target - lufs(y)
        if abs(off) < 0.1: break
        gain += off
    else: off = target - lufs(y)
    if known is not None: known["gain"] = gain
    return y, target - off

def write(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True); wavfile.write(path, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))

# ---------- the sound check: nobody but the owner can hear, so it is measured and read back by speech-to-text ----------
# check(project_json, video_file, script) -> {"measured": {...}, "faults": [...], "repairs": [calls], "listen": [...], "lines": [plain words]}
# It never says the sound is good: it says what was measured. What only ears can judge becomes a "listen" item.
TARGETS = {"lufs": -14.0, "lufs_off": 1.5, "peak": -1.0, "voice_over_music": 12.0, "silence": 1.2, "hit_off": 0.04, "lost_words": 0.05, "wpm": (130, 210)}

def _stem(dr, kinds):
    try: return mix(dr, kinds)
    except Exception: return np.zeros((int(round(dr.total * SR)), 2))

def _level(x, spans, inside=True):
    """dB of x inside (or outside) the spans"""
    n = len(x); m = np.zeros(n, bool)
    for a, b in spans: m[int(a * SR):int(b * SR)] = True
    if not inside: m = ~m
    y = x[m]; return float(db(np.sqrt(np.mean(y ** 2)))) if len(y) else None

def onset_near(x, t, window=0.25):
    """the time an effect really starts near t: the first moment within the window its sound passes a fifth of its loudest"""
    a, b = max(0, int((t - window) * SR)), min(len(x), int((t + window) * SR)); y = np.abs(x[a:b]).max(axis=1) if b > a else np.zeros(1)
    if not len(y) or y.max() < 1e-4: return None
    return round((a + int(np.argmax(y > y.max() * 0.2))) / SR, 3)

def peak_near(x, t, window=0.25):
    a, b = max(0, int((t - window) * SR)), min(len(x), int((t + window) * SR)); y = np.abs(x[a:b]).max(axis=1) if b > a else np.zeros(1)
    if not len(y) or y.max() < 1e-4: return None
    w = int(0.03 * SR); y = np.convolve(y, np.ones(w) / w, "same"); return round((a + int(np.argmax(y))) / SR, 3)

def own_time(dr, i, peak=False):
    """where one sound item really starts (or peaks), in video time, measured on its own samples as the mixer lays them"""
    try: x = one(dr, i)
    except Exception: return None
    y = np.abs(x).max(axis=1) if len(x) else np.zeros(1)
    if not len(y) or y.max() < 1e-4: return None
    if peak:
        w = max(1, int(0.03 * SR)); y = np.convolve(y, np.ones(w) / w, "same"); k = int(np.argmax(y))
    else: k = int(np.argmax(y > y.max() * 0.2))
    return round(dr.span(i)[0] + k / SR, 3)

def check(project, video, script=None, targets=None, hits=None, transcribe=True):
    """project: the project.json the video was made from; video: the finished file; script: the words the voice should say.
    hits: [(time it should land, item id)] for effects (default: every sound item, at its start, against the nearest cut)."""
    from draw import Drawer
    dr = Drawer(project); T = {**TARGETS, "lufs": float(dr.p.get("sound", {}).get("final_loudness", TARGETS["lufs"])), **(targets or {})}; out = {"measured": {}, "faults": [], "repairs": [], "listen": [], "lines": []}; M = out["measured"]     # the loudness aim: the project's own, unless the skill names one
    final = read(video); M["length"] = round(len(final) / SR, 2)
    M["lufs"] = round(lufs(final), 1); pk = float(np.abs(final).max()) if len(final) else 0.0; M["peak_db"] = round(float(db(pk)), 2)
    M["clipped_samples"] = int((np.abs(final) >= 0.999).sum())
    if abs(M["lufs"] - T["lufs"]) > T["lufs_off"]:
        out["faults"].append({"kind": "loudness", "what": f"the whole is {M['lufs']} LUFS; the aim is {T['lufs']}", "fix": "number"})
        out["repairs"].append({"do": "set", "items": "video", "final_loudness": T["lufs"]})
    if M["clipped_samples"]: out["faults"].append({"kind": "clipping", "what": f"{M['clipped_samples']} samples at full scale (clipped)", "fix": "number"})
    if M["peak_db"] > T["peak"] + 0.3: out["faults"].append({"kind": "peak", "what": f"peaks reach {M['peak_db']} dB, above {T['peak']} dB", "fix": "number"})
    # voice against music, only where someone speaks
    spans = voice_spans(dr, 0.3); vo = [i for i, it in dr.it.items() if it["kind"] == "voice"]; mu = [i for i, it in dr.it.items() if it["kind"] == "music"]
    M["voice_lines"] = len(vo); M["speaking_s"] = round(sum(b - a for a, b in spans), 2)
    if vo and mu:
        V, Mm = _stem(dr, ("voice",)), _stem(dr, ("music",))
        lv, lm, lm_out = _level(V, spans), _level(Mm, spans), _level(Mm, spans, False)
        M["voice_db_speaking"] = round(lv, 1) if lv is not None else None; M["music_db_speaking"] = round(lm, 1) if lm is not None else None
        M["music_db_between"] = round(lm_out, 1) if lm_out is not None else None
        if lv is not None and lm is not None:
            gap = lv - lm; M["voice_over_music_db"] = round(gap, 1)
            if gap < T["voice_over_music"]:
                need = round(T["voice_over_music"] - gap + 1, 1)
                out["faults"].append({"kind": "music under voice", "what": f"while someone speaks the voice is only {gap:.1f} dB over the music (aim: {T['voice_over_music']} dB)", "fix": "number"})
                for i in mu:
                    d = dr.it[i].get("duck"); by = (d.get("by", DUCK["by"]) if isinstance(d, dict) else DUCK["by"] if d else 0) + need
                    out["repairs"].append({"do": "set", "items": i, "duck": {**(d if isinstance(d, dict) else {}), "by": round(min(by, 30), 1)}})
    # silences of the whole
    hop = int(0.05 * SR); n = len(final) // hop
    env = db(np.sqrt(np.mean(final[:n * hop].reshape(n, -1) ** 2, axis=1))) if n else np.zeros(0)
    quiet = env < -50; sil, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j] == quiet[i]: j += 1
        if quiet[i] and (j - i) * 0.05 >= T["silence"]: sil.append([round(i * 0.05, 2), round(j * 0.05, 2)])
        i = j
    M["silences"] = sil
    for a, b in sil: out["listen"].append({"at": a, "until": b, "question": f"{b - a:.1f} s of near silence from {a:.1f} s: is it meant?"})
    # effects on their beats
    sounds = [i for i, it in dr.it.items() if it["kind"] == "sound"]
    if sounds:
        cuts = sorted({round(dr.span(i)[0], 3) for i, it in dr.it.items() if dr.proj.track[i]["kind"] == "shots" and not dr.proj.parent.get(i)} | {round(t, 3) for t, _ in (hits or [])})
        want = hits or [(min(cuts, key=lambda c: abs(c - dr.span(i)[0])) if cuts else dr.span(i)[0], i) for i in sounds]
        offs = []
        for t, i in want:
            if i not in dr.it: out["faults"].append({"kind": "effect", "what": f"the effect {i} is not in the video", "fix": "listen"}); continue
            peak = dr.it[i].get("align") == "peak"                  # laid so that its loudest point is on the beat: its peak is measured
            o = own_time(dr, i, peak)                               # measured on its OWN sound: another effect nearby is never taken for it
            if o is None: out["faults"].append({"kind": "effect", "what": f"no effect is heard near {t:.2f} s ({i})", "fix": "listen"}); continue
            offs.append(round(o - t, 3))
            if abs(o - t) > T["hit_off"]:
                out["faults"].append({"kind": "effect", "what": f"{i} {'peaks' if peak else 'starts'} at {o:.2f} s, {abs(o - t) * 100:.0f} hundredths {'after' if o > t else 'before'} its beat at {t:.2f} s", "fix": "number"})
                out["repairs"].append({"do": "move", "item": i, "by": round(t - o, 3)})
        M["effects"] = len(want); M["effect_offsets_s"] = offs; M["effects_on_beat"] = sum(1 for x in offs if abs(x) <= T["hit_off"])
        M["effects_per_minute"] = round(len(want) / max(dr.total, 1e-6) * 60, 1)
    # the final mix read back against the script
    if script and transcribe:
        import measure, safe
        tmp = os.path.join(safe.tmpdir("check_"), "mix.wav"); write(tmp, final)          # on the app's drive (C: has little room)
        try: W = measure.word_times(tmp, " ".join(script.split()), M["length"])
        finally:
            try: os.remove(tmp); os.rmdir(os.path.dirname(tmp))
            except OSError: pass
        lost = [w for w in W if w.get("guessed")]; M["words"] = len(W); M["words_lost"] = len(lost); M["lost"] = [f"{w['w']} ({w['s']:.1f} s)" for w in lost[:30]]
        M["share_heard"] = round(1 - len(lost) / max(1, len(W)), 3)
        if spans: M["words_per_minute"] = round(len(W) / max(M["speaking_s"], 1e-6) * 60, 1)
        if len(lost) / max(1, len(W)) > T["lost_words"]:
            under = [w for w in lost if mu and any(dr.span(i)[0] <= w["s"] <= dr.span(i)[1] for i in mu)]
            out["faults"].append({"kind": "words lost", "what": f"{len(lost)} of {len(W)} words were not heard back by speech-to-text" + (f"; {len(under)} of them under music: the music may be too loud there" if under else ""), "fix": "number" if under else "listen"})
        wpm = M.get("words_per_minute")
        if wpm and not T["wpm"][0] <= wpm <= T["wpm"][1]: out["faults"].append({"kind": "pace", "what": f"{wpm} words a minute while speaking (usual {T['wpm'][0]} to {T['wpm'][1]})", "fix": "listen"})
    # what only ears can judge
    if vo: out["listen"].append({"at": 0.0, "question": "Does the voice sound right for this video (the voices chosen, their acting, the speed)?"})
    if mu: out["listen"].append({"at": round(dr.span(mu[0])[0], 1), "question": "Does the music fit the mood, and is it right under the voice?"})
    if sounds: out["listen"].append({"at": round(dr.span(sounds[0])[0], 1), "question": "Do the sound effects fit the moments they are on?"})
    L = out["lines"]
    L.append(f"Measured: {M['lufs']} LUFS overall, peak {M['peak_db']} dB, {M['clipped_samples']} clipped samples, length {M['length']} s.")
    if "voice_over_music_db" in M: L.append(f"While someone speaks the voice is {M['voice_over_music_db']} dB over the music (music {M.get('music_db_speaking')} dB under the voice, {M.get('music_db_between')} dB between lines).")
    if "effects" in M: L.append(f"{M['effects_on_beat']} of {M['effects']} effects start within {T['hit_off'] * 100:.0f} hundredths of their beat; {M['effects_per_minute']} effects a minute.")
    if "words" in M: L.append(f"Speech-to-text of the final mix heard {M['words'] - M['words_lost']} of {M['words']} words of the script" + (f"; not heard: {', '.join(M['lost'][:8])}" if M["lost"] else "") + (f"; {M.get('words_per_minute')} words a minute while speaking." if M.get("words_per_minute") else "."))
    if sil: L.append(f"{len(sil)} silence(s) of over {T['silence']} s: " + ", ".join(f"{a}-{b} s" for a, b in sil[:5]) + ".")
    L.append(f"{len(out['faults'])} fault(s) found by measurement; {len(out['listen'])} thing(s) only your ears can judge.")
    return out
