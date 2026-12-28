# The code tools of "a short cut from one long talk" (sound only): talk_ears, talk_piece, talk_cut, and the check talk_plan of the editor's list.
# Loaded by the last line of engine/flow_tools.py; it adds itself to TOOLS and CHECKS there. First used on 23 December 2026 (research/three kinds/long talk cut).
#   talk_ears   the given recording -> its words with times, told as numbered sentences. It reads a words.json that lies beside the recording; it does not hear by itself yet.
#   talk_piece  the chosen passages (numbers of sentences) -> the words of the piece in a row, with its length: what a reader who does not know the talk gets.
#   talk_cut    the chosen passages -> the video file (sound of the recording, captions on a dark ground) and the list of its joins by second.
# The editor's list, one passage per line:   - 101 to 117 | why        and, only when needed, | starts at "words" | ends at "words"
import os, re, glob, json
import safe, programs
from flow import Broke, content, clock
from flow_tools import tool, made, CHECKS
BEFORE, AFTER, FADE, MARK, QUIET, RATE = 0.15, 0.25, 0.03, 0.5, -42, 16000     # seconds round a word, of a fade, of the time mark; dB that count as silence; of the listening copy
SHORTEST, LONGEST, MANY = 270, 330, 10                                        # seconds of the whole piece; passages
MAX_WORDS, MAX_CHARS, LONG_LINE = 6, 36, 45
SOUND = (".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".opus", ".mp4", ".mkv", ".mov", ".webm")
bare = lambda t: re.sub(r"[^a-z0-9]", "", str(t).lower())

# ---------- the words ----------
def glued(W):
    """"$20" "-ish", "robot" "-ics": a piece that starts with - or % belongs to the word before"""
    out = []
    for w in W:
        if out and re.match(r"[-%,.]\S", w["word"]) and w["start"] - out[-1]["end"] < 0.3: out[-1] = {**out[-1], "word": out[-1]["word"] + w["word"], "end": w["end"]}
        else: out.append({k: w[k] for k in ("word", "start", "end")})
    return out
def sentences(W):
    """[(first word, last word)]: up to a full stop; a very long one is parted at a comma or a pause"""
    out, a = [], 0
    for i, w in enumerate(W):
        n = i - a + 1; gap = W[i + 1]["start"] - w["end"] if i + 1 < len(W) else 9
        if w["word"][-1] in ".?!" and not w["word"].endswith("...") or gap > 1.2 or n >= LONG_LINE and (w["word"][-1] in ",;:" or gap > 0.3) or i + 1 == len(W): out.append((a, i)); a = i + 1
    return out
@tool("talk_ears", "The words of a long recording with their times, as numbered sentences", analysis=True)
def talk_ears(job, maker):
    f = next((f for x in job.used for f in job.read(x).get("files") or [] if f.lower().endswith(SOUND)), None)
    if not f or not os.path.isfile(f): raise Broke("no recording was given", True)
    ready = os.path.join(os.path.dirname(f), "words.json")
    if not os.path.isfile(ready): raise Broke("the words of this recording are not there yet (words.json beside it), and this tool cannot hear by itself yet", True)
    job.tell("Reads the timed words"); W = glued([w for s in json.load(open(ready, encoding="utf-8")) for w in s["words"] if w["word"]]); S = sentences(W); long = length(f)
    d = os.path.join(job.run.folder, "Made", "talk"); os.makedirs(d, exist_ok=True); own = os.path.join(d, "words.json"); safe.write_json(own, {"source": os.path.abspath(f), "words": W, "sentences": S}, None); end = W[-1]["end"]
    head = f"The recording is {clock(long)} long. " + (f"Only the first {clock(end)} were turned into words; nothing is known of the rest.\n" if end < long - 30 else "All of it was turned into words.\n") + "The words were heard by a small speech model: names and rare words can be wrong. Who is speaking is not marked.\nEach line: [number] minute:second of the talk (how many seconds it takes) the words. A line that does not end with a full stop goes on in the next one."
    job.tell("Looks where the talk pauses", 0.4); loud = Loud(f, end + 1); runs = [n for n, (a, b) in enumerate(S, 1) if a and not loud.pause(W[a - 1]["end"], W[a]["start"])]; del loud      # there a cut would be heard
    head += "\nA ~ before a line: it follows the line before it without a pause. No passage can begin cleanly at that line, and none can end cleanly at the line before it."
    T = head + "\n\n" + "\n".join(f"{'~' if n in runs else ''}[{n}] {clock(W[a]['start'])} ({W[b]['end'] - W[a]['start']:.1f} s) " + " ".join(w["word"] for w in W[a:b + 1]) for n, (a, b) in enumerate(S, 1))
    return {**made(job, {"*": content(T, [own], {"talk": own})}), "said": f"{len(W)} words in {len(S)} sentences, up to {clock(end)}; {len(runs)} of them follow without a pause"}
def length(f): return float(programs.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], 60, "reading the recording").stdout or 0)
def heard(job):
    for x in job.used:
        f = (job.read(x).get("data") or {}).get("talk") if isinstance(job.read(x).get("data"), dict) else None
        if f and os.path.isfile(f): return safe.read_json(f)
    raise Broke("the words of the recording are not among what this step reads", True)

# ---------- the list of passages ----------
ROW = re.compile(r"^\s*(?:[-*]|\d+[.)])\s*~?\[?(\d+)\]?\s*(?:to|-|–)\s*\[?(\d+)\]?\s*(\|.*)?$", re.M)
def field(t, name): m = re.search(rf"^\W*{name}\W*:\W*(.+?)\W*$", t, re.M | re.I); return m[1].strip() if m else ""
def passages(text, H):
    """-> ([{a, b: words; first, last: sentences; start, end: seconds}], [what is wrong, in plain words])"""
    W, S, out, bad = H["words"], H["sentences"], [], []
    for m in ROW.finditer(text):
        n, k = int(m[1]), int(m[2]); more = m[3] or ""
        if not 1 <= n <= k <= len(S): bad.append(f"passage {n} to {k}: there are only the sentences 1 to {len(S)}, and the first number comes first"); continue
        a, b = S[n - 1][0], S[k - 1][1]
        for what, at_end in (("starts at", False), ("ends at", True)):
            q = re.search(what + r'\s*["“]([^"”]+)["”]', more, re.I)
            if not q: continue
            want = [bare(x) for x in q[1].split() if bare(x)]; r = range(*S[(k if at_end else n) - 1]); r = range(r.start, r.stop + 1); hit = [i for i in r if want and [bare(w["word"]) for w in W[i:i + len(want)]] == want]
            if not hit: bad.append(f"passage {n} to {k}: the words \"{q[1]}\" are not in sentence {k if at_end else n}")
            elif at_end: b = hit[-1] + len(want) - 1
            else: a = hit[0]
        if out and a <= out[-1]["b"]: bad.append(f"passage {n} to {k} begins before the passage above it ends: keep the order of the talk, each sentence once")
        out.append({"a": a, "b": b, "row": m[0], "first": n, "last": k, "start": W[a]["start"], "end": W[b]["end"]})
    if not out: bad.append("no passage could be read: one line each, like \"- 101 to 117 | why\"")
    return out, bad
seconds = lambda P: sum(p["end"] - p["start"] + BEFORE + AFTER for p in P)
def talk_plan(job, out):
    """the editor's list against the words: numbers, order, the length counted exactly"""
    bad = []
    for g, t in out.items():
        if not ROW.search(t) and "title" not in t.lower(): continue
        H = heard(job); P, b = passages(t, H); bad += b; s = seconds(P)
        if P and not SHORTEST <= s <= LONGEST: bad.append(f"the piece is {clock(s)} long; it must be between {clock(SHORTEST)} and {clock(LONGEST)}. Counted: " + ", ".join(f"{p['first']} to {p['last']} = {p['end'] - p['start']:.0f} s" for p in P))
        if P and any("no pause" not in p["row"].lower() for p in P):           # an edge inside running speech is heard as a chopped word: he moves it, or says why it stays
            W = H["words"]; loud = Loud(H["source"], P[-1]["end"] + 2)
            for p in P:
                if "no pause" in p["row"].lower(): continue
                x, y = p["a"], p["b"]; who = f"passage {p['first']} to {p['last']}"; how = "Move this edge to a place with a pause, or, when the sense needs it there, write \"no pause, because ...\" in its row"
                if x and not loud.pause(W[x - 1]["end"], W[x]["start"]): bad.append(f"{who} begins at \"{W[x]['word']}\" in the middle of running speech (after \"{W[x - 1]['word']}\"), without a pause. {how}")
                if y + 1 < len(W) and not loud.pause(W[y]["end"], W[y + 1]["start"]): bad.append(f"{who} ends at \"{W[y]['word']}\" in the middle of running speech (before \"{W[y + 1]['word']}\"), without a pause. {how}")
            del loud
        if len(P) > MANY: bad.append(f"{len(P)} passages are too many; at most {MANY}")
        if not field(t, "title"): bad.append("the line \"Title: ...\" is missing")
    return bad
CHECKS["talk_plan"] = talk_plan
def chosen(job, H):
    for x in job.used:
        t = job.read(x)["text"]
        if (job.read(x).get("data") or {}) == {} and ROW.search(t):
            P, bad = passages(t, H)
            if bad: raise Broke("the list of passages cannot be used: " + "; ".join(bad[:4]), True)
            return t, P
    raise Broke("there is no list of passages to work from", True)
@tool("talk_piece", "The words of the chosen passages in a row, with the exact length")
def talk_piece(job, maker):
    H = heard(job); t, P = chosen(job, H); W, S = H["words"], H["sentences"]; out = [f"Title: {field(t, 'title')}", f"Length: {clock(seconds(P))}, {len(P)} passages"]; at = 0.0
    for n, p in enumerate(P, 1):
        if n > 1: out.append(f"(cut: {p['start'] - P[n - 2]['end']:.0f} seconds of the talk are left out here)")
        L = [" ".join(w["word"] for w in W[max(a, p["a"]):min(b, p["b"]) + 1]) for a, b in S[p["first"] - 1:p["last"]]]
        out.append(f"PASSAGE {n}, from {clock(at)} of the piece\n" + "\n".join(f"[{p['first'] + i}] {x}" for i, x in enumerate(L))); at += p["end"] - p["start"] + BEFORE + AFTER
    return {**made(job, {"*": content("\n\n".join(out), [], {"piece": True})}), "said": out[1]}

# ---------- the captions: groups of 3 to 6 words (the hand-made cut.py of the first night) ----------
WEAK = set("a an the to of and or but in on at for with that is it i you we as if so because like which be have has do can this there's they your my its those these each very most much are was were would wouldn't don't haven't just kind little general one maybe what how actually".split())
OPENS = set("because that which and but or if to in of with for so when where whereas how what than on under from as is".split())
def groups(ws):
    parts, cur, out = [], [], []
    for w in ws:
        cur.append(w)
        if w["word"][-1] in ".?!": parts.append(cur); cur = []
    if cur: parts.append(cur)
    for s in parts:
        n = len(s); best = [(0, 0)] + [(1e9, 0)] * n
        for j in range(1, n + 1):
            for i in range(max(0, j - MAX_WORDS), j):
                g = s[i:j]; cost = 2 + {1: 30, 2: 12, 3: 1}.get(len(g), 0) + (50 if len(" ".join(x["word"] for x in g)) > MAX_CHARS else 0) + 8 * sum(g[k + 1]["start"] - g[k]["end"] > 0.45 for k in range(len(g) - 1))
                if j < n: cost += (-2 if g[-1]["word"][-1] in ",;:" else 3 if bare(g[-1]["word"]) in WEAK else 0) - (1.5 if bare(s[j]["word"]) in OPENS else 0)
                if best[i][0] + cost < best[j][0]: best[j] = (best[i][0] + cost, i)
        j, found = n, []
        while j: i = best[j][1]; found.append(s[i:j]); j = i
        out += found[::-1]
    return out
def fixes(text): return [(m[1].strip(), m[2].strip()) for m in re.finditer(r'["“]([^"”\n]+)["”]\s*(?:->|→|=>)\s*["“]([^"”\n]+)["”]', text)]
HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,2,60,60,70,1
Style: Mark,Arial,30,&H00B8B0A8,&H00B8B0A8,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def stamp(t): t = max(0, round(t * 100)); return f"{t // 360000}:{t // 6000 % 60:02d}:{t // 100 % 60:02d}.{t % 100:02d}"

# ---------- the cut ----------
class Loud:
    """how loud a recording is round a moment, in dB"""
    def __init__(self, f, till):
        import numpy as np
        self.np = np; r = programs.run(["ffmpeg", "-v", "error", "-nostdin", "-i", f, "-t", f"{till:.2f}", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"], 900, "reading the recording", binary=True)
        if r.returncode: raise Broke("the recording cannot be read: " + r.stderr.decode("utf-8", "replace")[:200])
        self.x = np.frombuffer(r.stdout, np.int16)
    def at(self, t):
        x = self.x[max(0, int((t - 0.02) * RATE)):max(0, int((t + 0.02) * RATE))].astype(float) / 32768; return float(20 * self.np.log10(self.np.sqrt((x ** 2).mean()) + 1e-6)) if len(x) else -120.0
    def still(self, t): return max(self.at(t - 0.03), self.at(t), self.at(t + 0.03)) < QUIET      # 0.1 s of it: the short stop inside a "t" or a "k" is none
    def pause(self, end, start):
        """is there a silent moment between two words? (their times are off by a little)"""
        lo, hi = end - 0.05, max(end, start) + 0.05; return any(self.still(lo + 0.01 * k) for k in range(int((hi - lo) / 0.01) + 1))
    def edge(self, t, lo, hi):
        """the silent moment nearest to t between lo and hi, else the quietest one -> (second, is it silent)"""
        if lo <= t <= hi and self.still(t): return t, True
        spots = [lo + 0.01 * k for k in range(int((hi - lo) / 0.01) + 1)]; calm = [x for x in spots if self.still(x)]; return (min(calm, key=lambda x: abs(x - t)), True) if calm else (min(spots, key=self.at), False)
def into(before, start): return max(0.0, start - 0.35, min(before - 0.05, start - 0.1)), start + (0.05 if start - before > 0.15 else 0.03)      # never back into the word before, which is not wanted
def out_of(end, after): lo = end - (0.02 if after - end > 0.15 else 0.06); return lo, max(lo + 0.05, min(end + 0.5, after + 0.03))
@tool("talk_cut", "Cuts the chosen passages out of the recording, each edge in the nearest silence, joins them and burns in the captions; gives the video and the list of joins")
def talk_cut(job, maker):
    H = heard(job); t, P = chosen(job, H); W, F = [dict(w) for w in H["words"]], fixes(t); src = H["source"]
    if not os.path.isfile(src): raise Broke("the recording is not there any more", True)
    job.tell("Measures the silences", 0.1); loud = Loud(src, P[-1]["end"] + 2); parts, events, rows, at = [], [], [], 0.0
    for n, p in enumerate(P):
        a, b = W[p["a"]], W[p["b"]]; before, after = (W[p["a"] - 1]["end"] if p["a"] else 0.0), (W[p["b"] + 1]["start"] if p["b"] + 1 < len(W) else b["end"] + 9)
        # the word times are off by up to 0.4 s: aim into the middle of the gap when it is short, then go to the silence nearest to it
        t0 = max(a["start"] - BEFORE, (before + a["start"]) / 2); t1 = min(b["end"] + AFTER, (b["end"] + after) / 2); start, ok0 = loud.edge(t0, *into(before, a["start"])); end, ok1 = loud.edge(t1, *out_of(b["end"], after))
        g0 = {**a, "start": max(a["start"], start), "word": a["word"][0].upper() + a["word"][1:]}; ws = [g0] + W[p["a"] + 1:p["b"] + 1]
        if n: o = int(start); events += [("Mark", at, at + MARK, f"{{\\an8\\pos(640,60)\\fad(80,120)}}{o // 60}:{o % 60:02d}"), ("Mark", at, at + MARK, r"{\an7\pos(560,104)\fad(80,120)\p1}m 0 0 l 160 0 160 2 0 2{\p0}")]
        G = groups(ws)
        for i, g in enumerate(G):
            s, e = at + g[0]["start"] - start, at + min(g[-1]["end"], end) - start
            if i + 1 < len(G): ns = at + G[i + 1][0]["start"] - start; e = ns if ns - e < 0.2 else e      # tiny gaps are bridged, so the captions do not flicker
            words = " ".join(w["word"] for w in g)
            for was, now in F: words = re.sub(rf"(?<!\w){re.escape(was)}(?!\w)", lambda m: now, words)
            events.append(("Cap", s, e, words.replace("{", "(").replace("}", ")")))
        parts.append((start, end)); rows.append({"at": round(at, 2), "from": round(start, 2), "to": round(end, 2), "first": a["word"], "last": b["word"], "start_dB": round(loud.at(start)), "end_dB": round(loud.at(end)), "start_silent": ok0, "end_silent": ok1}); at += end - start
    del loud; d = os.path.join(job.run.folder, "Made", "talk"); os.makedirs(d, exist_ok=True); v = len(glob.glob(os.path.join(glob.escape(d), "cut v*.mp4"))) + 1; ass, name = f"captions v{v}.ass", f"cut v{v}.mp4"
    safe.write_text(os.path.join(d, ass), HEAD + "".join(f"Dialogue: 0,{stamp(s)},{stamp(e)},{k},,0,0,0,,{x}\n" for k, s, e, x in events))
    C = [f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={FADE},afade=t=out:st={e - s - FADE:.3f}:d={FADE}[a{i}]" for i, (s, e) in enumerate(parts)] + ["".join(f"[a{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=0:a=1[a]", f"[1:v]subtitles='{ass}'[v]"]
    job.tell("Joins the passages and draws the captions", 0.3)
    with safe.heavy("the cut of a talk", sort="render"):
        r = programs.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", src, "-f", "lavfi", "-t", f"{at:.3f}", "-i", "color=c=0x14161A:s=1280x720:r=30", "-filter_complex", ";".join(C), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", name], 1500, "writing the video", job, cwd=d, binary=True)
    if r.returncode: raise Broke("the video could not be written: " + r.stderr.decode("utf-8", "replace")[-300:])
    said = f"{field(t, 'title')}\n{clock(at)}, {len(parts)} passages, {sum(k == 'Cap' for k, *_ in events)} captions"; hard = lambda x: not x["start_silent"] or not x["end_silent"]
    J = "\n".join(f"- {clock(y['at'])} ({y['at']:.2f} s): from {clock(x['to'])} of the talk (\"{x['last']}\", {x['end_dB']} dB{'' if x['end_silent'] else ', NO SILENCE'}) to {clock(y['from'])} (\"{y['first']}\", {y['start_dB']} dB{'' if y['start_silent'] else ', NO SILENCE'})" for x, y in zip(rows, rows[1:])) or "- there is no join: one passage"
    return {**made(job, {"video": content(said, [os.path.join(d, name)], {"joins": rows}), "*": content(f"The joins, by second of the video. Listen to them; first to those without a silence.\n{J}", [], {"joins": rows})}), "said": f"{clock(at)}, {len(rows) - 1} joins, {sum(map(hard, rows))} passages with an edge that has no silence"}
