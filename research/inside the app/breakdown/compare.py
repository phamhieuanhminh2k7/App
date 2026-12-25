# The film of the new workflow beside Opus's film, every picture and the sound checked, and the prices side by side. Free. All pictures under cache/talk short/compare/ (never in git).
#   compare.py <A|B> <film> [name]                     the sheets (one pair a second, Opus above), the film of both (sound: the SECOND film's), the checks of research/inside the app/watched
#   compare.py strip <A|B> <film> <out name> <from s> <to s> [every n-th]     consecutive pictures, Opus above, the other below
#   compare.py opus                                     opus.json and OPUS PRICES.md out of Opus's own message logs
#   compare.py prices <project folder of the video> [A|B]       the price table of one video of a new workflow
# words of the other film: words.json is looked for in the folder of the film and up to three folders above it
import collections, glob, json, os, re, subprocess, sys
HERE = os.path.join("research", "inside the app", "breakdown"); WATCHED = os.path.join("research", "inside the app", "watched"); TALK = os.path.join("cache", "talk short"); OUT = os.path.join(TALK, "compare")
sys.path[:0] = ["engine", WATCHED, os.path.join("research", "inside the app", "one time"), os.path.join("research", "inside the app", "talk")]; sys.stdout.reconfigure(encoding="utf-8")
import safe, bench as B
NAME = {"A": "two_astronauts", "B": "daniel_speaks"}; NOTE = {"A": "19:24:00", "B": "19:24:00"}; FIRST = {"A": "18:58:33", "B": "19:04:09"}      # the user's note; when the rows stood for the first time
maker = lambda k: os.path.join(TALK, NAME[k], "maker")
def opus_film(k):
    L = glob.glob(os.path.join(maker(k), "films", "film v*.mp4")); return max(L, key=lambda f: int(re.findall(r"v(\d+)\.mp4", f)[0])) if L else os.path.join(maker(k), "films", "before the note.mp4")
def info(f):
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type", "-of", "json", f], capture_output=True, text=True).stdout); v = next(s for s in r["streams"] if s["codec_type"] == "video"); return float(r["format"]["duration"]), v["width"], v["height"]
def beside(film, n):
    d = os.path.dirname(os.path.abspath(film))
    for _ in range(4):
        if os.path.isfile(os.path.join(d, n)): return os.path.join(d, n)
        d = os.path.dirname(d)
def words(film): f = beside(film, "words.json"); return safe.read_json(f, []) if f else []
def ff(*a):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-nostdin", *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: raise SystemExit("ffmpeg: " + r.stderr[-400:])
def frames(film, w, h, a=0, b=None, fps=None):
    import numpy as np
    p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-threads", "4", "-ss", f"{a:.3f}", *(["-t", f"{b - a:.3f}"] if b else []), "-i", film, "-vf", (f"fps={fps}," if fps else "") + f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; return np.frombuffer(p, np.uint8).reshape(-1, h, w, 3)
def sheets(k, film, out):
    from PIL import Image
    one = opus_film(k); up = k == "B"; w, h, cols = (300, 534, 6) if up else (480, 270, 4); made = []; X = [(who, frames(f, w, h, fps=1), words(f)) for who, f in (("Opus", one), ("new", film))]; n = max(len(v) for _, v, _ in X)
    def cell(who, V, W, s):
        said = " ".join(x[0] for x in W if s <= (x[1] + x[2]) / 2 < s + 1); im = Image.fromarray(V[s]) if s < len(V) else Image.new("RGB", (w, h), (24, 24, 24)); return im, f"{who} {s}s {said}"[:34 if up else 56]
    per = cols * 3
    for q in range(0, n, per):
        rows = [[cell(*x, s) for s in range(i, min(n, i + cols, q + per))] for i in range(q, min(n, q + per), cols) for x in X]; f = f"{out} side by side {q // per + 1}.jpg"; B.board(rows, cols, w).save(f, quality=88); made.append(f)
    return made
def both(k, film, out):
    one = opus_film(k); up = k == "B"; w, h = (720, 1280) if up else (960, 540); T = max(info(one)[0], info(film)[0]); f = out + " both.mp4"; p = lambda i: f"[{i}:v]fps=30,scale={w}:{h},setsar=1,tpad=stop=-1:stop_mode=clone[v{i}];"
    ff("-i", one, "-i", film, "-filter_complex", p(0) + p(1) + "[v0][v1]hstack=inputs=2[v]", "-map", "[v]", "-map", "1:a?", "-t", f"{T:.3f}", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-threads", "6", "-movflags", "+faststart", f); return f
def strip(k, film, name, a, b, step=1):
    from PIL import Image
    up = k == "B"; w, h, cols = (216, 384, 8) if up else (384, 216, 5); X = [(who, frames(f, w, h, a, b + .02)) for who, f in (("Opus", opus_film(k)), ("new", film))]; n = max(len(v) for _, v in X); I = list(range(0, n, step)); rows = []
    for i in range(0, len(I), cols): rows += [[(Image.fromarray(V[min(j, len(V) - 1)]), f"{who} {a + j / 30:.2f}") for j in I[i:i + cols]] for who, V in X if len(V)]
    f = os.path.join(OUT, name + ".jpg"); B.board(rows, cols, w).save(f, quality=88); return f
def checks(k, film, out):
    """the measures of research/inside the app/watched: movement of every picture, the sound in numbers, the film heard again beside its own words"""
    argv, sys.argv = sys.argv, sys.argv[:1]; import films as F, motion, hearing
    sys.argv = argv; W = words(film); v = beside(film, "voice.wav"); F.film = lambda _: film; F.voice = lambda _: v; F.words = lambda _: [(w, round(b * 30) + 1) for w, b, e, *_ in W]; n = "cat" if k == "A" else "z"; r = {"film": film}
    with safe.heavy("checking a finished film", sort="stills"): r["movement"] = motion.look(n); r["sound"] = hearing.numbers(n)
    if W: r["heard"] = hearing.said(n); t = r["heard"].pop("times"); r["heard"]["words_off_by_more_than_3_pictures"] = [(w, p, q - p) for w, p, q, e, g in t if abs(q - p) > 3]      # takes its own turn in the line
    f = out + " checks.json"; safe.write_text(f, json.dumps(r, indent=1, ensure_ascii=False, default=str)); m, s = r["movement"], r["sound"]
    print("movement:", {q: m[q] for q in ("pictures", "cuts", "shot_middle_s", "still_runs", "still_total_s", "doubled_pictures", "one_picture_flash", "camera_jerks", "cuts_to_the_same_view", "camera_pct_width_a_s")}); print("sound:", {q: s.get(q) for q in ("lufs", "range_lu", "true_peak", "clipped", "silent_over_quarter_s", "voice_over_rest_middle", "voice_less_than_6db_over_rest")}); print("heard:", r.get("heard", {}).get("differences", "no words beside the film")); return f

# ---------- the prices ----------
WORKS = ("Read the store and the style", "Look at the footage, measure, cut-outs", "Stage", "Things", "Rows (with words and passages)", "Look at it and correct", "Last words, list of works")
STAGE, THING, ROW = r"(gl|text|main|lib)\.js$|index\.html$", r"(geo|map|things|core)\.js$|\.html$", r"(shots|film)\.js$"
def of_file(f): return "Stage" if re.search(STAGE, f) else "Rows (with words and passages)" if re.search(ROW, f) else "Things" if re.search(THING, f) else "Stage"
def size(a): return sum(int(x[1].replace(",", "")) if (x := re.match(r"\(([\d,]+) letters\)", str(v))) else len(json.dumps(v)) for q, v in a.items() if q in ("text", "changes"))
def opus():
    import capture
    whole = {}
    for k, v in NAME.items():
        S = safe.read_json(os.path.join("projects", v, "flow.json"))["run"]["steps"]; whole[k] = {}
        for g in ("editor", "maker"):
            d = os.path.join(TALK, v, g); C = B.lines(d, "calls.jsonl"); G = capture.messages(d); T = {"before": collections.defaultdict(collections.Counter), "note": collections.defaultdict(collections.Counter)}; i = 0; end = 0
            for x in G:
                mine = []
                for t in x["does"]:
                    if i < len(C) and C[i]["tool"] == t: mine.append(C[i]); i += 1
                K = {c["tool"] for c in mine}; files = collections.Counter(); [files.update({of_file(str(c["asked"].get("file") or c["asked"].get("page") or "")): size(c["asked"]) + 200}) for c in mine if c["tool"] in ("write", "change", "draw")]; when = "note" if g == "maker" and x["at"] >= NOTE[k] else "before"
                if g == "editor": share = {"Choose the passages, plan the rows": 1}
                elif when == "note": share = {"The user's note": 1}
                elif not mine: share = {WORKS[6]: 1}
                elif x["at"] > FIRST[k]: share = {WORKS[5]: 1}
                elif files: q = sum(files.values()); share = {n: c / q for n, c in files.items()}
                elif K & {"footage", "cutout", "shelf"}: share = {WORKS[1]: 1}
                else: share = {WORKS[0]: 1}
                for n, c in share.items(): T[when][n].update({"credits": x["used"]["worth"] * 1000 * c, **{q: x["used"][q] * c for q in ("new", "read", "out")}, "messages": c, "calls": len(mine) * c, "tool_s": sum(y["seconds"] for y in mine) * c})
            t = [c["t"] for c in C]; b = [c["t"] + c["seconds"] for c in C if g == "editor" or c["at"] < NOTE[k]]; whole[k][g] = {"step_credits": S[f"{g}.0"]["credits"], "step_minutes": round(S[f"{g}.0"]["seconds"] / 60, 1), "clock_to_first_done_min": round((max(b) - min(t)) / 60, 1), "works": {w: {n: {q: round(c[q], 1) for q in ("credits", "new", "read", "out", "messages", "calls", "tool_s")} for n, c in T[w].items()} for w in T if T[w]}}
        whole[k]["code"] = {n: round(S[n + ".0"]["seconds"] / 60, 1) for n in ("listen", "lay", "edge", "film") if n + ".0" in S}
    safe.write_text(os.path.join(HERE, "opus.json"), json.dumps(whole, indent=1, ensure_ascii=False)); L = ["# What each work cost under Opus (out of its own message logs; `python compare.py opus` makes this file again)", "",
        "1000 credits = 1 dollar. **How it was split:** every message of the model carries its tokens. A message goes to the work its calls did: files of the stage, of the things, of the rows (by the letters written, where one message wrote several). Everything after the rows stood for the first time (A 18:58, B 19:04) is \"look at it and correct\": corrections of stage, things, rows and passages cannot be parted there. What it thought before a call is in that call's message. Exact: the sums. Rough: the borders."]
    for k in whole:
        L += ["", f"## {k} ({NAME[k]})", "| Work | Credits | New tokens | Read again | Written | Messages | Minutes its tools ran |", "|---|---|---|---|---|---|---|"]; s = collections.Counter()
        for g in ("editor", "maker"):
            for w, T in whole[k][g]["works"].items():
                for n, c in sorted(T.items(), key=lambda x: -x[1]["credits"]): L.append(f"| {n} | {c['credits']:,.0f} | {c['new']:,.0f} | {c['read']:,.0f} | {c['out']:,.0f} | {c['messages']:.1f} | {c['tool_s'] / 60:.1f} |"); s.update(c)
        L.append(f"| **All** | **{s['credits']:,.0f}** | {s['new']:,.0f} | {s['read']:,.0f} | {s['out']:,.0f} | {s['messages']:.0f} | {s['tool_s'] / 60:.1f} |"); e, m = whole[k]["editor"], whole[k]["maker"]
        L += ["", f"The app's own count of the steps: Editor {e['step_credits']:,.0f} credits, {e['step_minutes']} min; Maker {m['step_credits']:,.0f} credits, {m['step_minutes']} min with the note (first call to \"done\" before the note: {m['clock_to_first_done_min']} min). Code: " + ", ".join(f"{n} {x} min" for n, x in whole[k]["code"].items()) + " (much of it waiting for its turn)."]
    safe.write_text(os.path.join(HERE, "OPUS PRICES.md"), "\n".join(L) + "\n"); return whole
# the new agents by a word in their name or id -> the works of Opus they took over
TOOK = {"edit": ("Choose the passages, plan the rows",), "thing": ("Things",), "scene": ("Rows (with words and passages)",), "word": (), "eye": ("Look at it and correct",), "lay": ("Look at the footage, measure, cut-outs",)}
def prices(video, k=None, show=True):
    """video: the folder under projects/. A step's credits and minutes come from its run, the tokens from the app's diary (only new, read, written of whole talks) -> the rows"""
    import diary
    v = os.path.basename(str(video).rstrip("/\\")); d = safe.read_json(os.path.join("projects", v, "flow.json")); S = d["run"]["steps"]; O = safe.read_json(os.path.join(HERE, "opus.json")); k = k or next((q for q in NAME if NAME[q] in v), None) or ("B" if re.search("person|daniel|word", v) else "A"); tok = collections.defaultdict(collections.Counter); mod = collections.defaultdict(set); was = {}
    for x in diary_lines(v):
        t = x.get("tokens") or {}; key = x["step"]; o = was.get(key, {}); D = {q: t.get(q, 0) - (o.get(q, 0) if all(t.get(p, 0) >= o.get(p, 0) for p in ("new", "read", "out")) else 0) for q in ("new", "read", "out")}; was[key] = t; tok[key].update({**D, "calls": 1}); mod[key].add(str(x.get("model")))      # a talk that goes on counts from its beginning
    W = collections.Counter()
    for g in ("editor", "maker"):
        for T in O[k][g]["works"].values(): W.update({n: c["credits"] for n, c in T.items()})
    rows, s = [], collections.Counter()
    for key, x in S.items():
        i = key.split(".")[0]; names = next((n for q, n in TOOK.items() if q in i.lower()), None); was_ = sum(W[n] for n in names) if names else None; t = tok[key]; rows.append((i, "/".join(sorted(mod[key])) or "code", was_, x["credits"], t["new"], t["read"], t["out"], t["calls"], x["seconds"] / 60)); s.update({"c": x["credits"], "new": t["new"], "read": t["read"], "out": t["out"], "m": x["seconds"] / 60})
    L = ["| Agent | Model | The same work under Opus, credits | Credits now | Tokens new / read again / written | Asked | Minutes |", "|---|---|---|---|---|---|---|"] + [f"| {i} | {m} | {'-' if w is None else 'inside the rows' if not w else format(w, ',.0f')} | {c:,.0f} | {n:,} / {r:,} / {o:,} | {q} | {t:.1f} |" for i, m, w, c, n, r, o, q, t in rows]
    L.append(f"| **All** | | **{sum(W.values()):,.0f}** (with the stage {W['Stage']:,.0f}, the store {W['Read the store and the style']:,.0f}, the note {W[chr(84) + 'he user' + chr(39) + 's note']:,.0f}, last words {W['Last words, list of works']:,.0f}: no agent has these now) | **{s['c']:,.0f}** | {s['new']:,} / {s['read']:,} / {s['out']:,} | | {s['m']:.1f} |"); show and print("\n".join(L)); return rows
def diary_lines(v):
    import diary
    out = []
    for f in sorted(glob.glob(os.path.join(diary.LOGS, "**", "*.jsonl"), recursive=True)):
        try:
            with open(f, encoding="utf-8") as h: out += [x for l in h if '"flow job"' in l and v in l and isinstance(x := json.loads(l), dict) and x.get("video") and os.path.basename(x["video"]) == v]
        except (OSError, ValueError): pass
    return out
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]
    if a[0] == "opus": w = opus(); print(open(os.path.join(HERE, "OPUS PRICES.md"), encoding="utf-8").read())
    elif a[0] == "prices": prices(*a[1:3])
    elif a[0] == "strip": print(strip(a[1], a[2], a[3], float(a[4]), float(a[5]), int(a[6]) if len(a) > 6 else 1))
    else:
        k, film = a[0], a[1]; out = os.path.join(OUT, a[2] if len(a) > 2 else f"{k} {os.path.splitext(os.path.basename(film))[0]}")
        with safe.heavy("laying two films beside each other", sort="stills"): print("\n".join(sheets(k, film, out) + [both(k, film, out)]))
        print(checks(k, film, out))
