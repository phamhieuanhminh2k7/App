# Measures a media file once: length, size, loudness, loudest point, silences, and for a voice take the time of every word.
# Nothing is downloaded: the speech-to-text model is the one already on this PC.
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                  # else numpy reserves a gigabyte of memory it never uses here
import re, json, difflib, subprocess
import numpy as np
from PIL import Image
from sound import read, db, SR

norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate,avg_frame_rate", "-of", "json", path], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)

def picture_facts(path, kind):
    if kind == "image":
        with Image.open(path) as im: return {"width": im.width, "height": im.height}
    if kind == "animation" and not path.lower().endswith(".gif"):              # WebP and PNG animations: ffmpeg does not know their length
        with Image.open(path) as im:
            n = getattr(im, "n_frames", 1); long = 0
            for k in range(n): im.seek(k); im.load(); long += im.info.get("duration", 0) or 100
            return {"width": im.width, "height": im.height, "length": round(long / 1000, 3), "fps": round(n / (long / 1000), 3)}
    info = probe(path); v = next(s for s in info["streams"] if s["codec_type"] == "video"); a, b = map(int, v["avg_frame_rate"].split("/"))
    if not a: a, b = map(int, v["r_frame_rate"].split("/"))
    return {"width": v["width"], "height": v["height"], "length": round(float(info["format"]["duration"]), 3), "fps": round(a / b, 3)}

def sound_facts(path, voice):
    x = read(path, sides=1 if voice else 2); hop = int(0.01 * SR)
    env = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x), hop)]); quiet = env < max(env.max() * 0.03, 0.002)
    sil, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j] == quiet[i]: j += 1
        if quiet[i] and (j - i) * 0.01 >= 0.12: sil.append([round(i * 0.01, 2), round(min(j * 0.01, len(x) / SR), 2)])
        i = j
    used = env[~quiet] if voice else env; out = {"length": round(len(x) / SR, 3), "loudness": round(float(db(np.sqrt(np.mean(used ** 2)))), 1), "peak": round(float(db(np.abs(x).max())), 1)}
    if not voice: w = int(0.03 * SR); out["peak_at"] = round(int(np.argmax(np.convolve(np.abs(x).max(axis=1), np.ones(w) / w, "same"))) / SR, 3)
    if sil: out["silences"] = sil
    return out

# ---------- the second of every word ----------
# Three steps. hear(): the listener writes what it hears, and may not write digits ("twenty-five", never "25"). on_sound(): the listener lets a word begin where the
# one before it ended, so a word after a pause "begins" in the pause, up to 1.5 s too early: every silence of the sound itself is found, and the word after it begins where
# the sound begins. placed(): script and hearing are written out the same way (numbers, signs, parts of "thirty-two") and laid beside each other in order.
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORDER = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}
SIGNS = {"%": "percent", "&": "and", "+": "plus", "=": "equals", "@": "at", "\u00b0": "degrees"}; MONEY = {"$": "dollars", "\u00a3": "pounds", "\u20ac": "euros"}
def two(n): return [ONES[n]] if n < 20 else [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
def number(n):
    """how a whole number may be said, the usual way first: 1990 -> nineteen ninety, one thousand nine hundred ninety..."""
    if n < 100: return [two(n)]
    if n < 1000:
        h, r = divmod(n, 100); tail = [[]] if not r else [two(r), ["and"] + two(r)]
        return [x + q for x in ([[ONES[h], "hundred"], ["a", "hundred"]] if h == 1 else [[ONES[h], "hundred"]]) for q in tail]
    out = []
    if n < 10000 and n // 100 % 10: out = [two(n // 100) + (["hundred"] if not n % 100 else (["oh"] if n % 100 < 10 else []) + two(n % 100))]
    if 2010 <= n < 2100: out = [["twenty"] + two(n % 100)]
    for size, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= size:
            if n // size >= 1000: return out + [[ONES[int(c)] for c in str(n)]]
            h, r = divmod(n, size); H = number(h); out += [x + [name] + q for x in H[:2] for q in ([[]] if not r else number(r)[:2] + ([["and"] + two(r)] if r < 100 else []))]; break
    return out + ([["twenty", "oh", ONES[n % 10]]] if 2000 < n < 2010 else [])
def ordinal(q): return q[:-1] + [ORDER.get(q[-1]) or (q[-1][:-1] + "ieth" if q[-1].endswith("y") else q[-1] + "th")]
def spoken(w):
    """the ways one written word may be said, each a list of plain parts: "thirty-two" -> thirty, two; "43%" -> forty, three, percent"""
    ways, money = [[]], []
    for q in re.findall(r"\d+(?:,\d{3})+(?:\.\d+)?(?:st|nd|rd|th|s)?(?![a-z])|\d+(?:\.\d+)?(?:(?:st|nd|rd|th|s)(?![a-z]))?|[^\W\d_]+(?:['\u2019][^\W\d_]+)*|[%&+=@\u00b0$\u00a3\u20ac]", w.lower()):
        if q in MONEY: money = [MONEY[q]]; continue
        if q[0].isdigit():
            m = re.match(r"([\d,]+)(?:\.(\d+))?(st|nd|rd|th|s)?$", q); W = number(int(m[1].replace(",", ""))) if len(m[1]) < 16 else [[ONES[int(c)] for c in m[1] if c != ","]]
            if m[2]: W = [x + ["point"] + [ONES[int(c)] for c in m[2]] for x in W]
            if m[3]: W = [ordinal(x) if m[3] != "s" else x[:-1] + [x[-1][:-1] + "ies" if x[-1].endswith("y") else x[-1] + "s"] for x in W]
        else: W = [[SIGNS.get(q) or norm(q) or q]]
        ways = [x + y for x in ways for y in W][:24]
    return [x + money for x in ways]
def parts(words, other):
    """[(part, number of its word)]: where a number can be said in more than one way, the way the other side says it"""
    text = " " + " ".join(p for w in other for p in spoken(w)[0]) + " "; have = set(text.split()); out = []
    for i, w in enumerate(words):
        W = spoken(w); out += [(p, i) for p in (next((x for x in W if x and " " + " ".join(x) + " " in text), None) or max(W, key=lambda x: sum(p in have for p in x) / max(1, len(x)))) ]
    return out

RATE, STEP = 16000, 0.005
def quiet_spans(x, least=0.055, under=23.0, blip=0.045):
    """the pauses inside a take -> [(from, to)] in seconds: at least `least` s more than `under` dB below the loud part of the voice; a click shorter than `blip` s does not end one"""
    n, hop = int(RATE * 0.01), int(RATE * STEP)
    if len(x) < n * 2: return []
    c = np.concatenate([[0.0], np.cumsum(np.asarray(x, float) ** 2)]); at = np.arange(0, len(x) - n + 1, hop); lev = 10 * np.log10((c[at + n] - c[at]) / n + 1e-12)
    low = lev < np.percentile(lev, 90) - under; edge = np.flatnonzero(np.diff(np.concatenate([[False], low, [False]]).astype(int))).reshape(-1, 2); S = []
    for a, b in edge * STEP:
        if S and a - S[-1][1] < blip: S[-1][1] = b
        else: S.append([a, b])
    return [(round(float(a) + (STEP if a else 0), 3), round(float(b) + (STEP if b < len(low) * STEP else 0.01), 3)) for a, b in S if b - a >= least]
def sounding(a, b, S):
    """the pieces of a..b in which something sounds"""
    out = []
    for u, v in S:
        if v <= a or u >= b: continue
        if u > a: out.append((a, u))
        a = v
    return out + ([(a, b)] if b > a else [])
def shared(a, b, weights, S):
    """a..b shared out by weight, only over what sounds in it -> [(start, end)]"""
    P = sounding(a, b, S) or [(a, max(a, b))]; long = sum(q - p for p, q in P); at = np.concatenate([[0], np.cumsum(weights)]) / max(1e-9, sum(weights)) * long; out = []
    def second(d, start):
        for p, q in P:
            if d < q - p - (0.03 if start and (p, q) != P[-1] else 1e-6) or (not start and d <= q - p + 1e-6): return p + max(0.0, d)
            d -= q - p
        return P[-1][1]
    return [(second(at[k], True), second(at[k + 1], False)) for k in range(len(weights))]
def on_sound(H, S, stops=(), opens=(), after_gap=()):
    """[[start, end, shared?]] of the heard words, in order: after each pause the first word that sounds begins where the sound begins, the word before it ends where the pause begins.
    stops, opens: the numbers of the words with a stop (. , ? ! : ;) after them, before them in the script: they tell on which side of a pause a word lies that the listener
    put wholly into it. after_gap: the words before which the listener left some out"""
    H = [[s, max(s, e), False] for s, e in H]; first, begun, was = 0, -1, 0.0; W = lambda k: H[k][1] - H[k][0] + 0.01
    for n, (u, v) in enumerate(S):
        i = next((k for k in range(first, len(H)) if H[k][1] > v + 0.06 or (H[k][0] > u - 0.05 and H[k][1] > u + 0.06)), None)
        if i is None: break
        while i + 1 < len(H) and H[i][1] - v < (0.07 if i in stops else 0.05) and (i in stops or (i not in opens and H[i][1] <= v and H[i + 1][0] >= v - 0.15 and u - H[max(0, i - 1)][0] > 0.12)):     # it lies in the pause but was said before it
            if u - H[i][0] < 0.025 and i and u - H[i - 1][0] > 0.12:
                for k, (p, q) in zip((i - 1, i), shared(H[i - 1][0], u, [W(i - 1), W(i)], S)): H[k] = [p, q, True]
            i += 1
        if i and v - u >= 0.25 and i - 1 in opens and i - 1 in after_gap and i not in opens and H[i - 1][1] > u: i -= 1; H[i][:2] = v, v      # it took the time of the words left out before it
        s, e, _ = H[i]; before, after = u - s, e - v
        if n + 1 < len(S) and s >= S[n + 1][0] - 0.02 and S[n + 1][1] - S[n + 1][0] >= v - u: continue      # the listener lets it begin in the next, longer pause: that one is its own ("grease, so": the last s sounds alone)
        stop = i in opens; begins = s - v < (0.3 if stop else 0.1) and before <= (0.15 if stop and i != begun else 0.04)
        if (v - u < 0.2 or (i == begun and before > 0.07 and v - u < max(0.25, 2 * was))) and not begins:                    # so short, it is the stop of a letter (t, k, p), unless a word begins there; begun: the word already has its pause, only a much longer one is the true one
            if before > 0 and after <= 0.08 and i + 1 < len(H) and H[i + 1][0] - v < 0.1: H[i][1], H[i + 1][0] = min(e, max(u, s)), v; first = i + 1
            continue
        if before > 0.15 and i + 1 < len(H) and before >= after and H[i + 1][0] - v < 0.4: i += 1         # it sounds mostly before the pause: the next one begins after it
        elif before > 0.15 and (v - u < 0.25 or before > after): continue                                # a stop inside a word
        if H[i][0] - v > 0.4: continue                                                                    # something else sounds there first (a breath)
        if i and (H[i - 1][1] > u or i == begun): H[i - 1][1] = max(H[i - 1][0], u)
        H[i][0] = v; j = i
        while H[j][1] < v + 0.05 and j + 1 < len(H): j += 1                                               # words the listener put wholly into the pause share what sounds after it
        if j > i:
            for k, (p, q) in zip(range(i, j + 1), shared(v, max(H[j][1], v + 0.06 * (j - i + 1)), [1] * (j - i + 1), S)): H[k] = [p, q, True]
        first = begun = i; was = v - u
    return H
STOP = re.compile(r"[.,?!:;]\W*$")
def phrased(a, b, words, S):
    """words the listener did not hear, over a..b: the longest pauses in there lie after the words with a stop (first the ends of sentences), and between two pauses the words share what sounds"""
    n = len(words); stops = [k for k in range(n - 1) if STOP.search(words[k])]; P = [p for p in S if p[1] - p[0] >= 0.15 and p[0] > a + 0.05 and p[1] < b - 0.05]; m = min(len(stops), len(P)); out = []
    at = sorted(sorted(stops, key=lambda k: not re.search(r"[.?!]\W*$", words[k]))[:m]); cut = sorted(sorted(P, key=lambda p: p[0] - p[1])[:m])
    for k0, k1, f, t in zip([0] + [k + 1 for k in at], [k + 1 for k in at] + [n], [a] + [p[1] for p in cut], [p[0] for p in cut] + [b]): out += shared(f, t, [sum(len(p) for p in spoken(w)[0]) + 1 for w in words[k0:k1]], S)
    return out
def placed(want, heard, S, length):
    """want: the words of the script; heard: [(word, start, end)]; S: the pauses -> [{"w", "s", "e"}] for every word of the script.
    "guessed": the listener did not hear it. "estimated": its second is shared out between neighbours, not heard one to one (every guessed word, and a word inside a number written as one)"""
    heard = [h for h in heard if spoken(h[0])[0]]; full = lambda w: "".join(spoken(w)[0])
    M = difflib.SequenceMatcher(None, [full(w) for w in want], [full(h[0]) for h in heard], autojunk=False).get_matching_blocks(); stops = {j + k for i, j, n in M for k in range(n) if STOP.search(want[i + k])}
    opens = {j + k for i, j, n in M for k in range(n) if i + k and STOP.search(want[i + k - 1])}; gap = {j for i, j, n in M if n and i and i - 1 not in {q + k for q, _, z in M for k in range(z)}}
    T = on_sound([h[1:3] for h in heard], S, stops, opens, gap); A, B = parts(want, [h[0] for h in heard]), parts([h[0] for h in heard], want); U = []
    for j, (s, e, est) in enumerate(T):                                        # the parts of one heard word share its time
        P = [p for p, k in B if k == j]; U += [(p, a, b, est or k > 0) for k, (p, (a, b)) in enumerate(zip(P, shared(s, e, [len(p) + 1 for p in P], S)))]
    got = [None] * len(A)
    for tag, i, i2, j, j2 in difflib.SequenceMatcher(None, [a[0] for a in A], [u[0] for u in U], autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i): got[i + k] = U[j + k][1:]
        elif tag == "replace":                                                 # written differently ("Ebbing house", "T shirt"): the same letters, nearly
            a, b = [x[0] for x in A[i:i2]], [x[0] for x in U[j:j2]]
            if difflib.SequenceMatcher(None, "".join(a), "".join(b), autojunk=False).ratio() < 0.6: continue
            if len(a) == len(b): got[i:i2] = [x[1:] for x in U[j:j2]]; continue
            edge = np.cumsum([0] + [len(x) for x in b]) / len("".join(b)); w = np.cumsum([0] + [len(x) for x in a]) / len("".join(a)); near = [float(edge[np.argmin(abs(edge - z))]) for z in w]; w = [n if abs(n - z) * len("".join(b)) < 1.6 else z for n, z in zip(near, w)]     # a word's edge a letter beside a heard edge is that edge
            for k in range(len(a)):
                p = min(len(b) - 1, int(np.searchsorted(edge, w[k] + 1e-9, "right")) - 1); q = max(p, int(np.searchsorted(edge, w[k + 1] - 1e-9, "left")) - 1); f = lambda z, y: U[j + y][1] + (z - edge[y]) / (edge[y + 1] - edge[y]) * (U[j + y][2] - U[j + y][1])
                got[i + k] = (f(w[k], p), f(w[k + 1], q), abs(w[k] - edge[p]) > 1e-6)
    out = [None] * len(want); est = [False] * len(want)
    for i in range(len(want)):
        G = [got[k] for k, a in enumerate(A) if a[1] == i]; h = [g for g in G if g]
        if h: out[i] = [h[0][0], max(g[1] for g in h)]; est[i] = G[0] is None or bool(h[0][2])
    guessed = [t is None and bool(spoken(w)[0]) for t, w in zip(out, want)]; i = 0          # a lone dash is not a word that was missed
    while i < len(want):                                                       # words not heard share what sounds between their neighbours
        if out[i] is not None: i += 1; continue
        a = b = i
        while b < len(want) and out[b] is None: b += 1
        room = lambda: sum(q - p for p, q in sounding(out[a - 1][1] if a else 0.0, out[b][0] if b < len(want) else length, S))
        while room() < 0.08 * (b - a) and (a > 0 or b < len(want)):            # no room: the neighbour whose time theirs was heard in shares too
            if b < len(want) and (not a or out[b][1] - out[b][0] >= out[a - 1][1] - out[a - 1][0]): b += 1
            else: a -= 1
            while b < len(want) and out[b] is None: b += 1
        f, t = out[a - 1][1] if a else 0.0, out[b][0] if b < len(want) else length
        for k, z in zip(range(a, b), phrased(f, t, want[a:b], S)): out[k] = list(z); est[k] = True
        i = b
    last = 0.0
    for k in range(len(out)):                                                  # in order, and no word without a length: two words on one spot share it
        s = min(max(out[k][0], last), length); out[k] = [s, min(max(out[k][1], s), length)]; last = s
        if k and s - out[k - 1][0] < 0.03:
            f = out[k - 1][0]; next_ = next((o[0] for o in out[k + 1:k + 2] if o[0] > f + 0.06), length); t = min(max(out[k][1], f + 0.08), max(next_, f + 0.02), length)
            out[k - 1], out[k] = [list(z) for z in shared(f, t, [len(want[k - 1]) + 1, len(want[k]) + 1], S)]; est[k - 1] = est[k] = True; last = out[k][0]
    for k in range(1, len(out)): out[k][0] = min(max(out[k][0], out[k - 1][0] + 0.01), length)
    out = [(s, max(e, min(s + 0.05, length))) for s, e in out]; out = [(s, min(e, out[k + 1][0]) if k + 1 < len(out) and out[k + 1][0] > s else e) for k, (s, e) in enumerate(out)]
    return [{"w": w, "s": round(float(s), 3), "e": round(float(e), 3), **({"guessed": True} if g else {}), **({"estimated": True} if g or m else {})} for w, (s, e), g, m in zip(want, out, guessed, est)]

_model = None
def samples(path): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(RATE), "pipe:"], capture_output=True, check=True).stdout, np.float32)
def hear(audio, text):
    """what the listener hears -> [(word, start, end)] as it says it, numbers in words"""
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel("medium.en", device="cpu", compute_type="int8", local_files_only=True)
    names = " ".join(dict.fromkeys(w.strip(".,:;!?") for w in text.split() if w[0].isupper()))
    digits = [i for w, i in _model.hf_tokenizer.get_vocab().items() if any(c.isdigit() or c in "%$" for c in w) and i < 50257]     # from 50257 on: the model's own marks (the seconds), not words
    segs, _ = _model.transcribe(audio, language="en", word_timestamps=True, vad_filter=False, condition_on_previous_text=False, initial_prompt=names + "." if names else None, suppress_tokens=[-1] + digits)
    return [(w.word.strip(), float(w.start), float(w.end)) for s in segs for w in s.words]
def word_times(path, text, length):
    """every word of the text with its start and end in the take, see placed()"""
    x = samples(path); return placed(text.split(), hear(x, text), quiet_spans(x), length)

def facts(path, kind, text=None):
    if kind in ("footage", "image", "animation"): return picture_facts(path, kind)
    out = sound_facts(path, kind == "voice")
    if kind == "voice": out["words"] = kept_words(path, text) or word_times(path, text, out["length"])
    return out

def kept_words(path, text):
    """the word times the voice step made for this very take (<take>.words.json beside it): the same words are never timed twice"""
    try: W = json.load(open(os.path.splitext(path)[0] + ".words.json", encoding="utf-8"))
    except (OSError, ValueError): return None
    ok = isinstance(W, list) and W and all(isinstance(x, dict) and isinstance(x.get("s"), (int, float)) and isinstance(x.get("e"), (int, float)) for x in W)
    return W if ok and [x.get("w") for x in W] == str(text or "").split() else None
