# The pair judge (skill video-judge): two whole videos of the same input, blind, both orders, two or more judges, faults per moment.
#   python tools/format_pair.py judge <a.mp4> <b.mp4> [--labels flagship,crew] [--fmt f] [--judges sonnet,haiku] [--fps 2] [--w 180] [--about "..."]
#   python tools/format_pair.py channel <a.mp4> <b.mp4> <reference.mp4>[,ref2.mp4] [--fmt f] [--judges sonnet]   which one looks more like the channel
#   python tools/format_pair.py spoil <in.mp4> <out.mp4> crop|caption|beat --at <s> [--len 2.5]                     a copy with one fault on purpose
#   python tools/format_pair.py render <project folder> <out.mp4>                                                    the video file (heavy: takes the lock)
# Frames come from the video FILE (ffmpeg), so the same judge reads the app's videos and a channel's real ones. The reader measured
# (video-reader NUMBERS.md) that words and inserts are read at 2 frames a second and 180-240 px; effects need 4, transitions 8.
import os, sys, re, json, time, glob, random, shutil, subprocess, tempfile, argparse, io
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
os.environ.setdefault("FORMAT_SPEND", os.path.join(APP, "cache", "formats-test", "spend2.jsonl"))
from format_lib import formats, ask, json_in, book
from PIL import Image, ImageDraw, ImageFont
LOCK = os.environ.get("HEAVY_LOCK") or os.path.join(APP, "cache", "heavy.lock")

def heavy(fn, *a):
    """one heavy job at a time on this PC: waits while another's lock is younger than 20 minutes; removes only its own (engine/safe.py)"""
    import safe
    with safe.heavy("format_pair"): return fn(*a)
def render(project_dir, out):
    def go():
        r = subprocess.run([sys.executable, os.path.join(APP, "engine", "render.py"), os.path.join(project_dir, "project.json"), "--out", out], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if not os.path.exists(out): raise RuntimeError(r.stdout[-400:] + r.stderr[-400:])
        return out
    return heavy(go)
def length(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip() or 0)
def frames(f, fps=2.0, w=180, a=0.0, b=None):
    """the video at fps frames a second, each w px wide -> [(second, Image)]"""
    import safe
    d = safe.tmpdir("pair_"); b = b or length(f)
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-to", str(b), "-i", f, "-vf", f"fps={fps},scale={w}:-2", os.path.join(d, "%04d.jpg")], check=True)
        return [(round(a + (k + 0.5) / fps, 2), Image.open(p).copy()) for k, p in enumerate(sorted(glob.glob(os.path.join(d, "*.jpg"))))]
    finally: shutil.rmtree(d, ignore_errors=True)
def sheets(F, name, cols=6, rows=4):
    """frames in sheets of cols x rows, each with its second written under it -> [jpeg bytes]"""
    out = []; per = cols * rows
    try: font = ImageFont.truetype("arial.ttf", 18)
    except OSError: font = ImageFont.load_default()
    for k in range(0, len(F), per):
        G = F[k:k + per]; w, h = G[0][1].size; S = Image.new("RGB", (cols * w, rows * (h + 22)), (40, 40, 40)); d = ImageDraw.Draw(S)
        for i, (t, im) in enumerate(G):
            x, y = i % cols * w, i // cols * (h + 22); S.paste(im, (x, y)); d.text((x + 4, y + h + 2), f"{name} {t:.1f}s", fill=(255, 255, 0), font=font)
        b = io.BytesIO(); S.save(b, "JPEG", quality=80); out.append(b.getvalue())
    return out

ASK = """You judge two short vertical videos made from the SAME game moment, as an experienced Shorts editor would. You do not know who or what made them.
{about}
{inp}
The pictures: first {na} sheet(s) of video {X}, then {nb} sheet(s) of video {Y}; {fps} frames a second, each frame labelled with its video and second.
For EACH video list its faults, each at its second: text cut off by the frame edge, text too small or dim to read on a phone, the thing that matters
not shown or badly framed, a beat of the story missing or out of order, a shot that holds too long or is dull, clutter, something broken or empty.
First list, for each video, which beats of the moment (above) it shows and which it leaves out; a beat the joke needs that is missing is a big fault, however tight the video is.
Then say which is the better finished video. Say "tie" only if you truly cannot choose. Keep each fault under 15 words, at most 8 faults a video.
Answer with JSON only: {{"beats_missing": {{"{X}": ["..."], "{Y}": ["..."]}}, "faults": {{"{X}": [{{"at": 1.5, "what": "...", "bad": 2}}], "{Y}": []}}, "better": "{X}" or "{Y}" or "tie", "sure": 1 to 3, "why": "one sentence"}}"""
def parse(a):
    """the JSON of an answer, also when something follows it; a cut-off answer still gives its verdict"""
    k = a.find("{")
    if k >= 0:
        try: return json.JSONDecoder().raw_decode(a[k:])[0]
        except ValueError: pass
    m = re.search(r'"better"\s*:\s*"(\w+)"', a); s = re.search(r'"sure"\s*:\s*(\d)', a)
    if m: return {"faults": {}, "better": m[1], "sure": int(s[1]) if s else 1, "why": "(answer cut off; verdict read from it)"}
    raise ValueError("no JSON")
def one(model, about, A, B, fps, what, inp=""):
    """one judge, one order: A shown first as X, B second as Y"""
    pics = A["sheets"] + B["sheets"]
    a, w = ask(what, model, "You judge video edits strictly and fairly.", ASK.format(about=about, inp=("THE MOMENT (what the material holds, and the joke)\n" + inp) if inp else "", na=len(A["sheets"]), nb=len(B["sheets"]), X="X", Y="Y", fps=fps), pics)
    try: d = parse(a)
    except ValueError: d = {"faults": {}, "better": "failed", "sure": 0, "why": "unreadable answer: " + a[:150]}     # never a tie: a judge that could not answer proves nothing
    if a.startswith("(failed"): d = {"faults": {}, "better": "failed", "sure": 0, "why": a[:200]}
    return d, w
def judge(fa, fb, labels=("A", "B"), fmt=None, judges=("sonnet", "opus"), fps=2.0, w=180, about="", rid=None, keep=True, inp="", crew=None):
    """blind pair: each judge sees both orders. -> record (judge/<id>.json of the format, or cache/formats-test/judge/)"""
    V = [{"label": labels[0], "path": fa}, {"label": labels[1], "path": fb}]
    for v in V: v["F"] = frames(v["path"], fps, w)
    out = {"id": rid or "j" + time.strftime("%m%d_%H%M%S"), "a": {"label": labels[0], "path": fa.replace("\\", "/")}, "b": {"label": labels[1], "path": fb.replace("\\", "/")}, "fps": fps, "w": w, "judges": [], "made": formats.now()}
    for m in judges:
        for order in ("ab", "ba"):
            A, B = (V[0], V[1]) if order == "ab" else (V[1], V[0])
            A["sheets"], B["sheets"] = sheets(A["F"], "X"), sheets(B["F"], "Y")
            d, cost = one(m, about, A, B, fps, f"pair {out['id']} {m} {order}", inp)
            win = "failed" if d.get("better") == "failed" else {"X": "a" if order == "ab" else "b", "Y": "b" if order == "ab" else "a"}.get(d.get("better"), "tie")
            F = d.get("faults") or {}; faults = {("a" if (k == "X") == (order == "ab") else "b"): F.get(k, []) for k in ("X", "Y")}
            BM = d.get("beats_missing") or {}; missing = {("a" if (k == "X") == (order == "ab") else "b"): BM.get(k, []) for k in ("X", "Y")}
            out["judges"].append({"who": m, "order": order, "winner": win, "sure": d.get("sure"), "faults": faults, "missing": missing, "why": d.get("why", ""), "worth": round(cost, 4)})
    per = {}
    for m in judges:
        W = [j["winner"] for j in out["judges"] if j["who"] == m]; per[m] = "failed" if "failed" in W else W[0] if len(set(W)) == 1 else "split"
    out["per_judge"] = per; vals = set(per.values())
    out["verdict"] = "failed" if "failed" in vals else vals.pop() if len(vals) == 1 else "split"; out["agree"] = len(set(per.values())) == 1 and not ({"split", "failed"} & set(per.values()))
    out["worth"] = round(sum(j["worth"] for j in out["judges"]), 4)
    out["faults"] = {s: sorted({(round(float(f.get("at", 0) or 0)), f.get("what", "")) for j in out["judges"] for f in j["faults"].get(s, []) if isinstance(f, dict)}) for s in ("a", "b")}
    out["crew"] = crew; out["to_human"], out["why"] = hand_over(out, crew)
    if keep:
        if fmt: formats.write(fmt, f"judge/{out['id']}.json", out)
        else: os.makedirs(os.path.join(APP, "cache", "formats-test", "judge"), exist_ok=True); json.dump(out, open(os.path.join(APP, "cache", "formats-test", "judge", out["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out
def hand_over(r, crew=None):
    """the measured rule (skill video-judge, NUMBERS.md). crew: the label of the workflow's video when the other is the flagship's.
    Settled by agents only when every judge says the same in both orders; Sonnet alone misses a missing story beat (Opus catches it)"""
    if r["verdict"] == "failed": return True, "a judge could not answer (failed or unreadable): nothing is settled, the pair goes to you"
    if r["verdict"] == "split" or not r["agree"]: return True, "the judges do not agree (or one changes its mind when the order changes)"
    if r["verdict"] == "tie": return (False, "the judges cannot tell them apart: the crew holds") if crew else (True, "the judges call it a tie: a matter of taste")
    win = r[r["verdict"]]["label"]
    if crew and win != crew and "opus" not in r["per_judge"]: return True, f"only Sonnet judged and it prefers {win}: Opus must confirm (Sonnet misses story beats)"
    return False, f"all judges, both orders: {win} is better"

CH = """Below: first {nr} sheet(s) of frames of a REAL video of the channel we want to look like; then {na} sheet(s) of video X; then {nb} sheet(s) of video Y (X and Y are two edits of the same game moment).
Which of X and Y looks and feels more like the channel's video (layout, captions, cards, reaction pictures, pace, effects, ending)? Then list what each still lacks against the channel.
Answer with JSON only: {{"closer": "X"|"Y"|"tie", "score": {{"X": 0-10, "Y": 0-10}}, "missing": {{"X": ["..."], "Y": ["..."]}}, "why": "one sentence"}}"""
def channel(fa, fb, refs, labels=("A", "B"), fmt=None, judges=("sonnet",), fps=2.0, w=180, rid=None):
    R = []
    for f in refs: R += sheets(frames(f, fps, w, 0, min(length(f), 24)), "REF")[:2]
    out = {"id": rid or "c" + time.strftime("%m%d_%H%M%S"), "kind": "channel", "a": {"label": labels[0], "path": fa.replace("\\", "/")}, "b": {"label": labels[1], "path": fb.replace("\\", "/")}, "refs": [r.replace("\\", "/") for r in refs], "judges": [], "made": formats.now()}
    for m in judges:
        for order in ("ab", "ba"):
            P, Q = (fa, fb) if order == "ab" else (fb, fa); SP, SQ = sheets(frames(P, fps, w), "X"), sheets(frames(Q, fps, w), "Y")
            a, cost = ask(f"channel {out['id']} {m} {order}", m, "You know YouTube Shorts editing styles well.", CH.format(nr=len(R), na=len(SP), nb=len(SQ)), R + SP + SQ)
            try: d = parse(a)
            except ValueError: d = {"closer": "tie", "score": {}, "missing": {}, "why": a[:150]}
            mp = {"X": "a" if order == "ab" else "b", "Y": "b" if order == "ab" else "a"}
            out["judges"].append({"who": m, "order": order, "closer": mp.get(d.get("closer"), "tie"), "score": {mp[k]: v for k, v in (d.get("score") or {}).items() if k in mp}, "missing": {mp[k]: v for k, v in (d.get("missing") or {}).items() if k in mp}, "why": d.get("why", ""), "worth": round(cost, 4)})
    C = {j["closer"] for j in out["judges"]}; out["verdict"] = C.pop() if len(C) == 1 else "split"; out["worth"] = round(sum(j["worth"] for j in out["judges"]), 4)
    for s in ("a", "b"):
        S = [j["score"].get(s) for j in out["judges"] if isinstance(j["score"].get(s), (int, float))]; out[f"score_{s}"] = round(sum(S) / len(S), 1) if S else None
    if fmt: formats.write(fmt, f"judge/{out['id']}.json", out)
    return out

def spoil(src, dst, kind, at, n=2.5):
    """one fault on purpose: crop (the picture slides 35% left for n s: words cut off at the edge), caption (the top fifth covered for n s:
    the caption cut off), beat (n s cut out: a beat of the story missing)"""
    a, b = at, at + n
    if kind == "crop": vf = f"[0:v]split[m][s];[s]crop=iw*0.65:ih:iw*0.35:0,pad=iw/0.65:ih:0:0:black[o];[m][o]overlay=0:0:enable='between(t,{a},{b})'"
    elif kind == "caption": vf = f"[0:v]drawbox=x=0:y=0:w=iw:h=ih*0.2:color=black:t=fill:enable='between(t,{a},{b})'"
    elif kind == "beat":
        vf = f"[0:v]trim=0:{a},setpts=PTS-STARTPTS[v1];[0:v]trim={b},setpts=PTS-STARTPTS[v2];[0:a]atrim=0:{a},asetpts=PTS-STARTPTS[a1];[0:a]atrim={b},asetpts=PTS-STARTPTS[a2];[v1][a1][v2][a2]concat=n=2:v=1:a=1"
    else: raise ValueError("crop, caption or beat")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", vf] + ([] if kind == "beat" else ["-c:a", "copy"]) + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", dst]
    heavy(lambda: subprocess.run(cmd, check=True)); return dst

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(); ap.add_argument("what"); ap.add_argument("args", nargs="*"); ap.add_argument("--labels", default="A,B"); ap.add_argument("--fmt"); ap.add_argument("--judges", default="sonnet,opus"); ap.add_argument("--crew", help="the label of the workflow's video (the other is the flagship's)")
    ap.add_argument("--fps", type=float, default=2.0); ap.add_argument("--w", type=int, default=180); ap.add_argument("--about", default=""); ap.add_argument("--at", type=float, default=5.0); ap.add_argument("--len", type=float, default=2.5); ap.add_argument("--id"); ap.add_argument("--input", help="the input.md of the moment: the judges check its beats"); g = ap.parse_args()
    if g.what == "judge":
        r = judge(g.args[0], g.args[1], tuple(g.labels.split(",")), g.fmt, tuple(g.judges.split(",")), g.fps, g.w, g.about, g.id, True, open(g.input, encoding="utf-8").read() if g.input else "", g.crew)
        print(json.dumps({k: r[k] for k in ("id", "per_judge", "verdict", "agree", "to_human", "why", "worth")}, ensure_ascii=False)); [print(" ", j["who"], j["order"], j["winner"], j["sure"], j["why"][:160]) for j in r["judges"]]
    elif g.what == "channel":
        r = channel(g.args[0], g.args[1], g.args[2].split(","), tuple(g.labels.split(",")), g.fmt, tuple(g.judges.split(",")), g.fps, g.w, g.id)
        print(json.dumps({k: r.get(k) for k in ("id", "verdict", "score_a", "score_b", "worth")}, ensure_ascii=False)); [print(" ", j["who"], j["order"], j["closer"], j["score"], j["missing"]) for j in r["judges"]]
    elif g.what == "spoil": print(spoil(g.args[0], g.args[1], g.args[2], g.at, g.len))
    elif g.what == "render": print(render(g.args[0], g.args[1]))
