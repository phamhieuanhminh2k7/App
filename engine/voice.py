# Voice: text + voice name + style and speed -> a sound file, made by a VOICE SERVICE through code. Never by Claude, never by
# a generator: if no service answers, there is no voice (a plain state, never a made-up sound).
#   make(text, voice, style, speed, skill=, video=) -> {"file", "words", "length", "chars", "credits", "paid", ...}
#   make_file(voice_file_text, folder, roles, ...) -> every block of a voice file made, measured, laid one after another
# The same text and settings are never paid twice (kept by hash in cache/voices/). Characters are counted and turned into
# credits (engine/credits.py); every call is checked against the skill's allowance and written to its ledger (engine/resources.py).
# The service sits behind one small interface (Service: make, voices, price) so another voice model can be added later.
#
# THE KEY: the owner's own file (setting `voice_key_file` in cache/settings.json; default below). It is opened only at the
# moment of a call, sent only to Google in a request header, and never printed, logged, stored or passed to another program.
# Every error text is cleaned of it before anyone sees it.
import os, sys, io, re, json, time, base64, hashlib, subprocess, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [HERE]
import numpy as np
from scipy.io import wavfile
import safe, places, credits as C

DEFAULT_KEY_FILE = os.path.join(places.SHARED, "google_voice_key.txt")      # the app's memory, also for the copies chats work in
CACHE = os.environ.get("VOICE_CACHE") or os.path.join(places.STATE, "voices")
STATES = {"daily_limit": "waiting for the voice service's daily limit", "no_network": "waiting for the network: the voice service cannot be reached",
          "no_key": "the voice service has no key: set where it is in the settings (voice_key_file)", "refused": "the voice service refused this text", "over": "over the allowance",
          "busy": "the voice service is busy (its limit per minute): try again in a minute", "bad_key": "the voice service does not accept the key: check the key file (voice_key_file)"}
KEYLIKE = re.compile(r"AIza[0-9A-Za-z_\-]{20,}|AQ\.[0-9A-Za-z_\-]{20,}")                  # what a Google key looks like: never shown, whoever's it is
def _clean(s, k=None):
    """a text with any key in it made safe: the key itself and anything shaped like a Google key become [key]"""
    s = str(s or "")
    if k: s = s.replace(k, "[key]")
    return KEYLIKE.sub("[key]", s)
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None             # the key header never follows a redirect to another place
def _open_direct(req, timeout=180): return urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout)

class VoiceStopped(Exception):
    """the service did not give a voice: state is daily_limit | no_network | no_key | refused | over. Never a crash, never a made-up voice."""
    def __init__(self, state, detail="", until=None):
        super().__init__(STATES.get(state, state) + (f": {detail}" if detail else "")); self.state, self.detail, self.until = state, detail, until
    def plain(self): return {"state": self.state, "words": STATES.get(self.state, self.state), "detail": self.detail, "until": self.until}

def settings_file(): return os.path.join(places.STATE, "settings.json")
def key_file():
    s = safe.read_json(settings_file(), {}) or {}
    return s.get("voice_key_file") or DEFAULT_KEY_FILE

class Service:
    """one voice model: make(text, voice, style) -> (mono float samples, rate, model); voices(); price(chars) -> dollars"""
    name = "?"
    def make(self, text, voice, style): raise NotImplementedError
    def voices(self): return []
    def price(self, chars): return C.voice_dollars(chars, self.name)
    def model(self): return "?"

class Google(Service):
    """Google's directed voice (Gemini text-to-speech), the stock voices only. Request shape as the owner's tool
    animation channels/shared/tools/google_voice.py. One model for a whole video: a voice never changes model in the middle."""
    name = "google"; URL = "https://generativelanguage.googleapis.com/v1beta/interactions"; TIMEOUT = 180
    TITLE = "Gemini 3.8 Flash TTS"                                             # what the owner reads: the first of MODELS
    MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-3.1-flash-tts-preview"]
    VOICES = {"Zephyr": "bright", "Puck": "upbeat", "Charon": "informative", "Kore": "firm", "Fenrir": "excitable", "Leda": "youthful", "Orus": "firm",
              "Aoede": "breezy", "Callirrhoe": "easy-going", "Autonoe": "bright", "Enceladus": "breathy", "Iapetus": "clear", "Umbriel": "easy-going",
              "Algieba": "smooth", "Despina": "smooth", "Erinome": "clear", "Algenib": "gravelly", "Rasalgethi": "informative", "Laomedeia": "upbeat",
              "Achernar": "soft", "Alnilam": "firm", "Schedar": "even", "Gacrux": "mature", "Pulcherrima": "forward", "Achird": "friendly",
              "Zubenelgenubi": "casual", "Vindemiatrix": "gentle", "Sadachbia": "lively", "Sadaltager": "knowledgeable", "Sulafat": "warm"}
    def __init__(self, model_name=None, opener=None, key_path=None):
        self._model = model_name or self.MODELS[0]; self._open = opener or _open_direct; self._key_path = key_path
    def model(self): return self._model
    def voices(self): return [{"name": k, "about": v} for k, v in self.VOICES.items()]
    def _key(self):
        """the key, read at the moment of the call and never kept: one word of plain visible characters (a stray line or character in the
        file is never sent, so the request library can never refuse the header and print it)"""
        p = self._key_path or key_file()
        try:
            with open(p, encoding="utf-8-sig") as f: raw = f.read(4096)
        except (OSError, ValueError): raise VoiceStopped("no_key", "the key file cannot be opened") from None
        toks = [w for w in raw.split() if re.fullmatch(r"[\x21-\x7e]{20,400}", w)]; raw = None        # plain visible characters only: nothing a header could choke on
        words = [w for w in toks if KEYLIKE.fullmatch(w)] + toks                                   # the file is the key alone; else a Google-shaped word first
        if not words: raise VoiceStopped("no_key", "the key file holds no key (one line: the key alone)")
        return words[0]
    def make(self, text, voice, style):
        if voice not in self.VOICES: raise VoiceStopped("refused", f"'{voice}' is not one of the service's stock voices")
        k = self._key(); err = None
        try: return self._call(k, text, voice, style)
        except VoiceStopped as e: err = (e.state, _clean(e.detail, k)[:300], e.until)
        except Exception as e: err = ("refused", f"the voice service's answer could not be read ({type(e).__name__})", None)
        finally: k = None
        raise VoiceStopped(*err)                  # raised outside the handlers: no chained exception, no frame that held the key
    def _call(self, k, text, voice, style):
        body = {"model": self._model, "input": [{"type": "user_input", "content": [{"type": "text", "text": text, "annotations": [{"type": "speech_metadata", "style": style or "natural"}]}]}],
                "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": voice}]}}
        req = urllib.request.Request(self.URL, data=json.dumps(body).encode("utf-8"), headers={"x-goog-api-key": k, "Content-Type": "application/json"}, method="POST")
        try:
            with self._open(req, timeout=self.TIMEOUT) as r: raw = r.read(64 << 20)
        except urllib.error.HTTPError as e:
            try: msg = e.read(20000).decode("utf-8", "replace")
            except Exception: msg = ""
            try: msg = str((json.loads(msg).get("error") or {}).get("message") or msg)
            except (ValueError, AttributeError): pass
            msg = " ".join(_clean(msg, k).split()); low = msg.lower()       # cleaned BEFORE it is cut: a key across the cut is never half shown
            if e.code == 429:
                if "minute" in low: raise VoiceStopped("busy", msg[:200])
                raise VoiceStopped("daily_limit", "Google's daily limit for this voice is reached; it resets at midnight Pacific time (15:00 here)", until="15:00")
            if e.code in (500, 502, 503, 504): raise VoiceStopped("no_network", f"Google answered {e.code}")
            if e.code in (401, 403) or "api key" in low or "api_key" in low: raise VoiceStopped("bad_key", f"HTTP {e.code} {msg[:200]}")
            if 300 <= e.code < 400: raise VoiceStopped("refused", f"HTTP {e.code}: the voice service sent the call elsewhere; not followed")
            raise VoiceStopped("refused", f"HTTP {e.code} {msg[:200]}")
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            raise VoiceStopped("no_network", " ".join(_clean(getattr(e, "reason", e), k).split())[:200])
        try:
            out = json.loads(raw.decode("utf-8"))
            data = [c["data"] for s in out.get("steps", []) if s.get("type") == "model_output" for c in s.get("content", []) if c.get("type") == "audio"]
        except (ValueError, AttributeError, TypeError, KeyError): raise VoiceStopped("refused", "the voice service's answer could not be read")
        if not data: raise VoiceStopped("refused", "Google answered without sound")
        try:
            raw = base64.b64decode(data[-1], validate=False)
            if raw[:4] == b"RIFF": sr, x = wavfile.read(io.BytesIO(raw))
            else: sr, x = 24000, np.frombuffer(raw[:len(raw) // 2 * 2], dtype="<i2")
        except Exception: raise VoiceStopped("refused", "the voice service's sound could not be read")
        if not len(x): raise VoiceStopped("refused", "Google answered an empty sound")
        x = x.astype(float) / (32768 if x.dtype == np.int16 or x.dtype == "<i2" else 1)
        return (x if x.ndim == 1 else x.mean(axis=1)), sr, self._model

class StandIn(Service):
    """for tests only: it never makes a sound. mode limit -> the daily-limit refusal; offline -> no network; replay:<wav> -> hands back
    a copy of a real voice file made earlier by the real service (so the cache, ledger and timing can be tested without paying)"""
    name = "standin"
    def __init__(self, mode="limit"): self.mode = mode
    def price(self, chars): return C.voice_dollars(chars, "google")          # priced as the real one, so the allowance is tested too
    def model(self): return "standin"
    def voices(self): return Google.VOICES and Google().voices()
    def make(self, text, voice, style):
        if self.mode == "limit": raise VoiceStopped("daily_limit", "stand-in: the daily limit", until="15:00")
        if self.mode == "offline": raise VoiceStopped("no_network", "stand-in: no network")
        if self.mode.startswith("replay:"):
            sr, x = wavfile.read(self.mode[7:]); x = x.astype(float) / (32768 if x.dtype == np.int16 else 1)
            return (x if x.ndim == 1 else x.mean(axis=1)), sr, "standin"
        raise VoiceStopped("refused", "stand-in")

SERVICES = {"google": Google}
def service(name="google", **k):
    if isinstance(name, Service): return name
    if os.environ.get("VOICE_STANDIN"): return StandIn(os.environ["VOICE_STANDIN"])      # tests only: limit | offline (never a made-up sound)
    if name not in SERVICES: raise VoiceStopped("refused", f"there is no voice service '{name}' (there is: {', '.join(SERVICES)})")
    return SERVICES[name](**k)

SPOKEN_TAG = re.compile(r"<(sigh|laugh|gasp|breath|short pause|long pause)>", re.I)
def spoken_words(text): return " ".join(SPOKEN_TAG.sub(" ", text).split())
def chars(text): return len(text)

def _hash(svc, text, voice, style): return hashlib.sha256(json.dumps([svc.name, svc.model(), voice, style or "", text]).encode("utf-8")).hexdigest()[:20]

def at_speed(src, dest, speed):
    """the same take, faster or slower, same pitch (editing a real file); written beside, then put in place (a killed run leaves no half file)"""
    steps, s = [], float(speed)
    while s > 2: steps.append(2.0); s /= 2
    while s < 0.5: steps.append(0.5); s /= 0.5
    part = dest + ".part.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", src, "-af", ",".join(f"atempo={x:.4f}" for x in steps + [s]), part], check=True)
    os.replace(part, dest)

MAX_CHARS = 1500                       # longer texts are said in parts (cut at sentence ends), each paid once and kept, then joined
def split_text(text, most=None):
    """-> parts of at most `most` characters, cut at sentence ends (else at commas, else between words); every word kept, in order"""
    most = most or MAX_CHARS
    text = " ".join(str(text).split())
    if len(text) <= most: return [text]
    out, cur = [], ""
    def pieces(sent):
        if len(sent) <= most: return [sent]
        bits = re.split(r"(?<=[,;:])\s+", sent) if "," in sent or ";" in sent or ":" in sent else sent.split(" ")
        if max(len(b) for b in bits) > most: bits = sent.split(" ")
        res, c = [], ""
        for b in bits:
            if c and len(c) + 1 + len(b) > most: res.append(c); c = b
            else: c = f"{c} {b}".strip()
        return res + ([c] if c else [])
    for sent in re.split(r"(?<=[.!?…])\s+", text):
        for p in pieces(sent):
            if cur and len(cur) + 1 + len(p) > most: out.append(cur); cur = p
            else: cur = f"{cur} {p}".strip()
    return out + ([cur] if cur else [])

def _join(files, dest, gap=0.25):
    """takes said one after another, a short silence between (a gap, not a sound), written whole or not at all"""
    xs, sr = [], None
    for f in files:
        r, x = wavfile.read(f); sr = sr or r
        if r != sr: raise VoiceStopped("refused", "the parts of a long text came back at different rates")
        xs += [x, np.zeros(int(gap * sr), dtype=x.dtype)]
    wavfile.write(dest + ".part.wav", sr, np.concatenate(xs[:-1])); os.replace(dest + ".part.wav", dest)

def make(text, voice, style="", speed=1.0, svc="google", skill=None, video=None, words=True, folder=None):
    """one take. -> {file, length, chars, credits, paid, words, model, voice}. Raises VoiceStopped (a plain state) when there is no voice."""
    import resources as R
    svc = service(svc); text = " ".join(str(text).split())
    if not text: raise VoiceStopped("refused", "there are no words to say")
    names = {v["name"] for v in svc.voices()}
    if names and voice not in names: raise VoiceStopped("refused", f"'{voice}' is not one of the service's stock voices")
    h = _hash(svc, text, voice, style); os.makedirs(CACHE, exist_ok=True); raw = os.path.join(CACHE, h + ".wav"); paid = 0.0; n = chars(text); cr_paid = 0.0
    meta_f = os.path.join(CACHE, h + ".json"); meta = safe.read_json(meta_f, {}) or {}
    pieces = split_text(text, MAX_CHARS) if len(text) > MAX_CHARS else [text]
    if not os.path.isfile(raw) and len(pieces) > 1:                       # a long text: in parts, each its own take (paid once, kept), then joined
        parts = [make(p, voice, style, 1.0, svc, skill, video, words=False) for p in pieces]
        _join([p["file"] for p in parts], raw); paid = sum(p["dollars"] for p in parts); cr_paid = sum(p["credits"] for p in parts)
        meta = {"service": svc.name, "model": parts[0]["model"], "voice": voice, "style": style, "text": text, "chars": n, "parts": len(parts), "made": time.strftime("%Y-%m-%d %H:%M")}
        safe.write_json(meta_f, meta)
    elif not os.path.isfile(raw):
        cost = svc.price(n); cr = C.credits(cost, "google_voice" if svc.name == "google" else svc.name)
        try: hold = R.allow(skill, f"voice: {text[:40]}", credits_=cr, video=video)       # also with no skill: the app's own allowance
        except R.Over as o: raise VoiceStopped("over", o.why)
        try: x, sr, model = svc.make(text, voice, style)
        except VoiceStopped as e:
            R.book(skill, f"voice: {text[:60]}", source=f"{svc.name} voice", refused=e.plain()["words"], video=video, chars=n, hold=hold); raise
        except BaseException: R.end_hold(skill, hold); raise
        paid = cost; cr_paid = cr                                         # paid: in the ledger at once, before anything else can fail
        R.book(skill, f"voice ({voice}): {text[:60]}", source=f"{svc.name} voice {model}", dollars=cost, credits_=cr, video=video, chars=n, scope="video" if video else None, file=raw, hold=hold)
        wavfile.write(raw + ".part.wav", sr, (np.clip(x, -1, 1) * 32767).astype(np.int16)); os.replace(raw + ".part.wav", raw)
        meta = {"service": svc.name, "model": model, "voice": voice, "style": style, "text": text, "chars": n, "dollars": cost, "made": time.strftime("%Y-%m-%d %H:%M")}
        safe.write_json(meta_f, meta)
    out = raw
    if speed and abs(float(speed) - 1) > 0.01:
        out = os.path.join(CACHE, f"{h}_x{float(speed):.3f}.wav")
        if not os.path.isfile(out): at_speed(raw, out, speed)
    if folder:
        os.makedirs(folder, exist_ok=True); dest = os.path.join(folder, os.path.basename(out))
        if not os.path.isfile(dest):
            import shutil; shutil.copy2(out, dest + ".part"); os.replace(dest + ".part", dest)
        out = dest
    sr, y = wavfile.read(out); length = round(len(y) / sr, 3)
    res = {"file": out.replace("\\", "/"), "length": length, "chars": n, "dollars": round(paid, 6), "credits": round(cr_paid, 3), "paid": bool(paid),
           "model": meta.get("model"), "voice": voice, "style": style, "speed": speed, "text": text}
    if words:
        wf = os.path.splitext(out)[0] + ".words.json"; W = safe.read_json(wf)
        if W is None:
            import measure
            with safe.heavy("voice word times", sort="speech"): W = measure.word_times(out, spoken_words(text), length)
            safe.write_json(wf, W)
        res["words"] = W; res["not_heard"] = [w["w"] for w in W if w.get("guessed")]
    return res

# ---------- the voice file: blocks, each with its voice ----------
# ## NN <part>          the block (two digits from 01)
# Voice: <role>        (optional; a role of the skill's `sound.voice.roles`, or a stock voice name; default: narrator)
# Say: <the exact words>      How: <the acting>      Pace: <words a minute, 0 = its own speed, or not recorded when How says so>      Loud: <dB>      Gap: <seconds after>      Keep: <optional: pauses kept inside>
# Base: <optional: its own character line instead of the narrator's>
BLOCK = re.compile(r"^##\s+(\d+)\s+(.*)$")
def parse(text):
    """voice file -> [{n, part, voice, say, how, pace, loud, gap}]"""
    out, cur = [], None
    for line in str(text).splitlines():
        m = BLOCK.match(line.strip())
        if m: cur = {"n": int(m[1]), "part": m[2].strip(), "voice": "narrator", "say": "", "how": "", "pace": 0, "loud": 0.0, "gap": 0.12}; out.append(cur); continue
        if cur is None: continue
        m = re.match(r"^(Voice|Say|How|Pace|Loud|Gap|Keep|Base):\s*(.*)$", line.strip())
        if not m: continue
        k, v = m[1].lower(), m[2].strip()
        try: cur[k] = float(v) if k in ("pace", "loud", "gap", "keep") else v
        except ValueError: cur[k] = 0.0
    return out

NORM = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))
def check_words(script_words, blocks):
    """the code check of a voice file: every word of the script there once, in order, nothing added -> [problems]"""
    want = [NORM(w) for w in str(script_words).split() if NORM(w)]; have = [NORM(w) for b in blocks for w in spoken_words(b["say"]).split() if NORM(w)]
    import difflib; out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, want, have, autojunk=False).get_opcodes():
        if op == "delete": out.append(f"missing: {' '.join(want[i1:i2])}")
        elif op == "insert": out.append(f"added: {' '.join(have[j1:j2])}")
        elif op == "replace": out.append(f"changed: '{' '.join(want[i1:i2])}' became '{' '.join(have[j1:j2])}'")
    for b in blocks:
        if not b["say"].strip(): out.append(f"block {b['n']:02d} says nothing")
    ns = [b["n"] for b in blocks]
    if ns != list(range(1, len(ns) + 1)): out.append("the blocks are not numbered 01, 02, ... without a hole")
    return out

def voice_of(role, roles):
    """a role of the skill (narrator, chat_1, ...) -> {voice, style, speed}; a stock voice name stands for itself"""
    r = (roles or {}).get(role)
    if isinstance(r, str): r = {"voice": r}
    if r: return {"voice": r.get("voice", "Charon"), "style": r.get("style", ""), "speed": r.get("speed", 1.0)}
    if role in Google.VOICES: return {"voice": role, "style": "", "speed": 1.0}
    n = (roles or {}).get("narrator") or {"voice": "Charon"}; n = {"voice": n} if isinstance(n, str) else n
    return {"voice": n.get("voice", "Charon"), "style": n.get("style", ""), "speed": n.get("speed", 1.0)}

def make_file(voice_file, folder, roles, svc="google", skill=None, video=None, start=0.0, tell=None):
    """every recorded block (Pace 0 = not recorded) made and measured, laid one after another with its Gap.
    -> {"blocks": [{n, part, role, file, start, end, words:[{w,s,e}] in video time}], "end", "chars", "credits", "paid", "state"}
    Stops at the first block the service does not give, with the plain state; what was made is kept (and never paid again)."""
    blocks = parse(voice_file); t = float(start); out = []; tot = {"chars": 0, "credits": 0.0, "dollars": 0.0, "paid": 0}
    for b in blocks:
        if b.get("pace") == 0 and b.get("how", "").lower().startswith("not recorded"): continue
        v = voice_of(b.get("voice") or "narrator", roles); style = "; ".join(x for x in (v["style"], b.get("how", "")) if x)
        if tell: tell(len(out) + 1, sum(1 for x in blocks if not (x.get("pace") == 0 and x.get("how", "").lower().startswith("not recorded"))))
        try: r = make(b["say"], v["voice"], style, v.get("speed", 1.0), svc, skill, video, folder=folder)
        except VoiceStopped as e: return {"blocks": out, "end": round(t, 3), **tot, "state": e.state, "words": e.plain()["words"], "detail": e.detail, "until": e.until}
        tot["chars"] += r["chars"]; tot["credits"] += r["credits"]; tot["dollars"] += r["dollars"]; tot["paid"] += r["paid"]
        out.append({"n": b["n"], "part": b["part"], "role": b.get("voice") or "narrator", "voice": v["voice"], "file": r["file"], "start": round(t, 3), "end": round(t + r["length"], 3), "length": r["length"],
                    "loud": b.get("loud", 0), "say": b["say"], "words": [{**w, "s": round(w["s"] + t, 3), "e": round(w["e"] + t, 3)} for w in r.get("words", [])], "not_heard": r.get("not_heard", [])})
        t += r["length"] + float(b.get("gap") or 0.12)
    return {"blocks": out, "end": round(t, 3), **{k: round(v, 4) if isinstance(v, float) else v for k, v in tot.items()}, "state": "done"}

def words_per_minute(blocks):
    n = sum(len(spoken_words(b["say"]).split()) for b in blocks); s = sum(b["length"] for b in blocks)
    return round(n / s * 60, 1) if s else 0.0

# ---------- the voice writer (crew agent voice_writer, general form) and its checker ----------
def plain_file(lines, title="the video"):
    """the voice file by code alone: one block per line, the role's acting, no model (also the fallback when the writer fails twice)"""
    out = [f"# {title}: the voice file"]
    for n, (role, text) in enumerate(lines, 1):
        out += [f"## {n:02d} {role}", f"Voice: {role}", f"Say: {' '.join(str(text).split())}", "How: as the role says", "Pace: 190", "Loud: 0", "Gap: 0.15"]
    return "\n".join(out) + "\n"

def write_file(lines, roles, title="the video", model="haiku", what="voice writer"):
    """lines: [(role, words)] in order -> (voice file text, dollars, problems). The writer agent writes it; the CODE checks every word
    is there once and nothing was added (exact, free); one round back to the writer; still wrong -> the plain file by code."""
    import skills as S
    roles_txt = "\n".join(f"- {k}: {voice_of(k, roles)['voice']}; acting: {voice_of(k, roles)['style'] or 'natural'}" for k in dict.fromkeys([r for r, _ in lines]))
    words_txt = "\n".join(f"[{r}] {t}" for r, t in lines); script = " ".join(t for _, t in lines)
    if not model: return plain_file(lines, title), 0.0, []
    a = ("You write the voice file for Google's voice: one block per line given, in order, every word exactly once and nothing added. Each block:\n"
         "## NN role\nVoice: <one of THE VOICES>\nSay: <the words>\nHow: <the acting in a few plain words>\nPace: <words a minute, 150-240>\nLoud: <dB, -2 to 2>\nGap: <seconds of silence after it>\nAnswer with the file only.")
    task = f"Write the voice file (there is NO example: use the general form).\nTITLE: {title}\nTHE VOICES\n{roles_txt}\nTHE WORDS TO SAY\n{words_txt}"
    spent = 0.0; text = ""
    for round_ in range(2):
        ans, w = S.ask(what, model, a, task, step="voice_writer"); spent += w; text = re.sub(r"^```\w*\s*|\s*```\s*$", "", ans.strip())
        blocks = parse(text); bad = check_words(script, blocks) + [f"block {b['n']:02d}: '{b['voice']}' is not one of the voices" for b in blocks if b["voice"] not in roles and b["voice"] not in Google.VOICES]
        if blocks and not bad: return text, spent, []
        task = f"{task}\n\nTHE SCRIPT AS IT IS NOW\n{text}\n\nISSUES (found by code; fix only these and answer with the whole file):\n" + "\n".join(f"- {x}" for x in bad[:12])
    return plain_file(lines, title), spent, bad
