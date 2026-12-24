# plan + drawings -> a score of the app's words tool -> stills or ONE film.
#   python video.py build bees | still bees | render bees
import json, os, re, shutil, sys, time, subprocess
from common import *
sys.path.insert(0, os.path.join(D.APP, "engine"))
ZONES = {"big": [90, 1205, 950, 1440], "low": [90, 290, 950, 780], "top": [90, 1000, 950, 1440], "small": [90, 290, 950, 1080], None: [90, 360, 950, 1400]}
plain = K.plain
def vdir(name): p = os.path.join(H, "videos", name); os.makedirs(p, exist_ok=True); return p
def shots_of(P, W):
    """the A lines -> shots in order; each holds until the next begins if the gap is short"""
    F = lambda i: max(0, round(W[i]["s"] * 30) - 3); raw = sorted((a, b, pl, d["name"]) for d in P["drawings"] for a, b, pl in d["at"])
    N = len(W); ends = [0] + [i + 1 for i in range(N - 1) if re.search(r"[.!?:,]$", W[i]["w"])]; out = []
    for a, b, pl, name in raw:
        near = min(ends, key=lambda e: abs(e - a)); a = near if abs(near - a) <= 4 else a      # a picture changes where the voice breathes
        if out and a <= out[-1][1] and a > out[-1][0]: out[-1][1] = a - 1
        if out and a <= out[-1][1]: a = out[-1][1] + 1
        if b >= a: out.append([a, b, pl, name])
    for i, s in enumerate(out):
        nxt = out[i + 1][0] if i + 1 < len(out) else len(W)
        if nxt - s[1] - 1 <= 6: s[1] = nxt - 1
    return out
def screens_of(W, shots):
    """code cuts: at every change of the drawing's place, at sentence ends, and before a screen is too full for the room it has"""
    N = len(W); place = [None] * N
    for n, (a, b, pl, name) in enumerate(shots):
        for i in range(a, b + 1): place[i] = pl
    edges = {a for a, *_ in shots} | {b + 1 for a, b, *_ in shots}
    hard = sorted({0, N} | {i for i in edges if 0 < i < N} | {i for i in range(1, N) if re.search(r"[.!?:]$", W[i - 1]["w"])})
    gap = lambda i: W[i]["s"] - W[i - 1]["s"]                                   # how long the word before stays
    def split(a, b):
        most = 5 if place[a] == "big" else 9
        if b - a <= most: return [a]
        spots = [i for i in range(a + 2, b - 1) if not (plain(W[i - 1]["w"]) in K.LITTLE)]
        if not spots: return [a]
        best = max(spots, key=lambda i: min(gap(i), .6) * 4 - (3 if gap(i) < .47 else 0) + (1 if W[i - 1]["w"].endswith(",") else 0) - abs((i - a) - (b - a) / 2) / (b - a) * 2)
        return split(a, best) + split(best, b)
    starts = [s for a, b in zip(hard, hard[1:]) for s in split(a, b)]
    return [(a, b, place[a]) for a, b in zip(starts, starts[1:] + [N])]
def typeset(name, screens, W, run):
    text = "\n".join(f"screen {a} (at most {2 if pl == 'big' else 3} lines): " + " ".join(f"{i}:{W[i]['w']}" for i in range(a, b)) for a, b, pl in screens)
    p = f"""You set type for a "words on screen" phone video. For each screen below, group its words into lines and choose the word to stress.
{text}
Rules:
- A line holds 1 to 4 words that belong together. Little words (a, of, the, it, is, and, to, so, you) never stand alone on a line.
- Never part two words that are one thing (twelve bees, full jar, one thousand dollars).
- Every number:word of the screen is used once, in order.
- Stress at most ONE word on a screen, or none. Ranking: not, never, a number, then the noun or verb that carries the screen.
Check your answer against every rule before you give it.
Answer with only JSON: {{"screens": [{{"screen": number, "lines": [[word numbers], ...], "stress": word number or null}}]}}"""
    t = ask(run, "typesetter", "haiku", p, os.path.join(run, "type.txt"), effort="low")
    try: got = {s["screen"]: s for s in json.JSONDecoder().raw_decode(t[t.index("{"):])[0]["screens"]}
    except (ValueError, KeyError, TypeError): got = {}
    out = []; mended = 0
    for a, b, pl in screens:
        g = got.get(a, {}); L = g.get("lines") or []; flat = [i for l in L if isinstance(l, list) for i in l]
        little = any(isinstance(l, list) and len(l) == 1 and plain(W[l[0]]["w"]) in K.LITTLE for l in L if isinstance(l, list) and l and isinstance(l[0], int) and 0 <= l[0] < len(W)) and len(L) > 1
        if flat != list(range(a, b)) or len(L) > (2 if pl == "big" else 4) or little:
            mended += 1; half = (b - a + 1) // 2; L = [list(range(a, b))] if b - a <= 3 else [list(range(a, a + half)), list(range(a + half, b))]
        out.append((a, b, pl, L, g.get("stress") if isinstance(g.get("stress"), int) and a <= g.get("stress") < b else None))
    return out, mended
def build(name, plan_tag=None, drawings=None, tag=None, style=None, palette=None):
    """drawings: {name in the plan: path (relative to H)}"""
    tag = tag or name; P = json.load(open(os.path.join(H, "plans", (plan_tag or name) + ".json"), encoding="utf-8")); times(name); W = times(name)["words"]; d = vdir(tag)
    drawings = drawings or json.load(open(os.path.join(H, "videos", name, "drawings.json"), encoding="utf-8"))
    run = os.path.join(H, "runs", "video " + name); os.makedirs(run, exist_ok=True)
    shots = shots_of(P, W); F = lambda i: max(0, round(W[i]["s"] * 30) - 3); total = round(times(name)["length"] * 30) + 1
    screens, mended = typeset(name, screens_of(W, shots), W, run)
    pal = palette or P["palette"]; col = D.PALETTES.get(pal, D.PALETTES["blue"]); light = pal == "paper"
    stage = {"palette": pal if pal in D.PALETTES else "blue", "style": style, "shots": [{"from": 0 if n == 0 else F(a), "to": F(b + 1) if b + 1 < len(W) else total, "place": pl, "name": nm} for n, (a, b, pl, nm) in enumerate(shots)],
             "drawings": {x["name"]: {"path": drawings[x["name"]], "label": x["label"], "goes": sorted([F(w), s] for s, w in x["goes"] if s < len(x["states"]))} for x in P["drawings"] if x["name"] in drawings}}
    stage["shots"] = [s for s in stage["shots"] if s["name"] in stage["drawings"]]
    for nm, dr in stage["drawings"].items():                                     # a state must be seen: it starts at least 1 s before its picture leaves
        for g in dr["goes"]:
            for sh in stage["shots"]:
                if sh["name"] == nm and sh["from"] <= g[0] < sh["to"] and g[0] > sh["to"] - 30: g[0] = max(sh["from"], sh["to"] - 30)
    S = []
    for a, b, pl, L, st in screens:
        lines = [{"say": " ".join(f"*{W[i]['w']}*" if i == st else W[i]["w"] for i in l)} for l in L]
        S.append({"poster": True, "enter": "cut", "ground": "ground", "text": "ink" if light else "paper", "zone": ZONES[pl], "paint": "stage", "lines": lines})
    colours = dict(col)
    score = {"title": name, "times": os.path.relpath(os.path.join(H, "plans", name + " times.json"), d).replace("\\", "/"), "code": "stage.py", "look": {"font": "impact", "accent": "accent", "ground": "ground", "text": "paper", "gap": 24, "colours": colours}, "screens": S}
    json.dump(score, open(os.path.join(d, "score.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False); json.dump(stage, open(os.path.join(d, "stage.json"), "w", encoding="utf-8"), indent=1)
    shutil.copy(os.path.join(H, "stage.py"), os.path.join(d, "stage.py"))
    film = K.Film(os.path.abspath(os.path.join(d, "score.json"))); bad, _ = film.check()
    print(tag, len(S), "screens,", len(stage["shots"]), "shots, typesetter lines mended by code:", mended, "| tool faults:", bad or "none")
    return d
def still(tag, secs=None, out=None, cols=8):
    from safe import heavy
    from PIL import Image, ImageDraw, ImageFont
    with heavy("the drawer film stills"):
        F = K.Film(os.path.abspath(os.path.join(H, "videos", tag, "score.json"))); secs = secs or [(i + .6) * F.frames / 30 / 16 for i in range(16)]
        w, h = 216, 384; rows = -(-len(secs) // cols); im = Image.new("RGB", (cols * (w + 4), rows * (h + 4)), (40, 40, 40)); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16)
        for i, s in enumerate(secs):
            x, y = (i % cols) * (w + 4), (i // cols) * (h + 4); im.paste(Image.fromarray(F.picture(min(F.frames - 1, round(s * 30)), .25)).resize((w, h)), (x, y)); d.text((x + 4, y + 4), f"{s:.1f}", font=f, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    out = out or os.path.join(H, "stills", f"film {tag}.png"); im.save(out); print("sheet", os.path.basename(out))
def render(tag, out):
    import kinetic
    from safe import heavy
    real = subprocess.Popen
    class Few(real):
        def __init__(s, cmd, *a, **k):
            if isinstance(cmd, list) and cmd and cmd[0] == "ffmpeg": cmd = cmd[:-1] + ["-threads", "6", cmd[-1]]
            super().__init__(cmd, *a, **k)
    kinetic.subprocess.Popen = Few; t = time.time()
    with heavy("the drawer film " + tag):
        waited = time.time() - t; t = time.time()
        F = kinetic.Film(os.path.abspath(os.path.join(H, "videos", tag, "score.json"))); m = kinetic.make(F, os.path.join(H, out), procs=3)
    kinetic.subprocess.Popen = real
    print(f"{out}: {F.frames / 30:.1f} s; waited {waited:.0f} s, rendered in {time.time() - t:.0f} s"); print("\n".join(m) or "measured: every word is seen when it is heard")
if __name__ == "__main__":
    cmd, name = sys.argv[1], sys.argv[2]
    if cmd == "build": build(name)
    elif cmd == "still": still(name)
    elif cmd == "render": render(name, sys.argv[3] if len(sys.argv) > 3 else name + ".mp4")
