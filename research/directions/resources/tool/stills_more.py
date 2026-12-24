# One still of every item of the map, the charts, the acting words and the things for footage.  python stills_more.py map|data|words|raw [check] [id ...]     drawing only inside the PC's line (turn.py)
import os, sys, json, subprocess, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); sys.path.insert(0, HERE); OUT = "C:/Users/Quan/raw-work/resources/"; KINDS = os.path.join(APP, "research", "kinds by skill"); import items_more as M
sys.stdout.reconfigure(encoding="utf-8"); part = sys.argv[1]; CHECK = "check" in sys.argv; ONLY = [a for a in sys.argv[2:] if a != "check"]; rows = [r for r in M.R if r["kit"] == part and (not ONLY or r["id"] in ONLY)]; os.makedirs(OUT + part, exist_ok=True)
from PIL import Image
def keep(im, i): im.convert("RGB").resize((340, 604), Image.LANCZOS).save(f"{OUT}{part}/{i}.png")
if part == "map":
    for style in ("paper", "night", "atlas"):
        L = [r for r in rows if r.get("style", "paper") == style]
        for q in range(0, len(L), 12):
            P = L[q:q + 12]; cam, th = [], []
            for n, r in enumerate(P):
                c = {"at": n * 3.0, **r["cam"], "drift": 0}; n and c.update(cut=True); cam.append(c)
                for t in r["things"]: t = {**t, "at": n * 3.0 + .15, "until": n * 3.0 + 2.8}; "rows" in t and t.update(rows=[{**x, "at": n * 3.0 + .15} for x in t["rows"]]); th.append(t)
            f = f"{OUT}map/{style} {q}.json"; json.dump({"style": style, "length": len(P) * 3, "camera": cam, "things": th}, open(f, "w", encoding="utf-8"), ensure_ascii=False)
            if CHECK: continue
            o = f"{OUT}map/{style} {q}.jpg"; r = subprocess.run(["node", os.path.join(KINDS, "map story", "tool", "map.mjs"), "stills", f, o, *[f"{n * 3 + 2.3:.1f}" for n in range(len(P))]], cwd=APP, capture_output=True, text=True, encoding="utf-8"); print(r.stdout[-900:], r.stderr[-600:], flush=True)
            if os.path.isfile(o): im = Image.open(o); print(im.size, len(P))
elif part == "data":
    sys.path.insert(0, os.path.join(KINDS, "data story", "kit")); import story as S, kit as K
    a, b = (json.load(open(os.path.join(KINDS, "data story", "tests", "numbers", n), encoding="utf-8")) for n in ("norway cars.json", "co2 race.json")); src = {"s1": a["sources"]["s1"], "s2": b["sources"]["s1"]}
    T = {"sources": src, "series": {**a["series"], **{"co_" + k: {**v, "source": "s2"} for k, v in b["series"].items()}}, "facts": {"third": {"value": .33, "unit": "coins", "what": "an example", "source": "s1"}}}
    for r in rows:
        try:
            d = f"{OUT}data/{r['id']}"; os.makedirs(d, exist_ok=True); st = {"source": "Our World in Data", "beats": [{"line": 1, "paper": r["paper"], "title": r["title"], "picture": r["pic"]}]}
            for n, x in (("numbers", T), ("words", K.estimate([r["line"]])), ("story", st)): json.dump(x, open(f"{d}/{n}.json", "w", encoding="utf-8"), ensure_ascii=False)
            s = S._load(d)
            if CHECK: print("ok", r["id"]); continue
            s.clock.lines and setattr(s, "sub", None); keep(K.picture(s.draw, s.end - .4), r["id"])
        except Exception as e: print("NOT", r["id"], type(e).__name__, str(e)[:300])
elif part == "words":
    sys.path.insert(0, os.path.join(KINDS, "words on screen", "tool")); import kinetic as K, re
    for r in rows:
        try:
            said = " ".join(re.sub(r"[*\[\]{}]", "", l if isinstance(l, str) else l.get("say", "")) for l in r["screen"]["lines"]); f = f"{OUT}words/{r['id']}.json"; json.dump(K.estimate(said + "."), open(f"{OUT}words/{r['id']} t.json", "w", encoding="utf-8"))
            json.dump({"title": r["id"], "times": f"{r['id']} t.json", "look": {"colours": {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", "night": "#12131A"}}, "screens": [r["screen"]]}, open(f, "w", encoding="utf-8")); F = K.Film(f)
            if CHECK: print("ok", r["id"], [b[:200] for b in F.check()[0]]); continue
            x = F.screens[0]; keep(Image.fromarray(F.picture(x.t1 - (14 if r["id"] == "letters-drop" else 1), .5)), r["id"])
        except Exception as e: print("NOT", r["id"], type(e).__name__, str(e)[:300])
else:
    KIT = os.path.join(APP, "research", "raw to short", "kit"); sys.path.insert(0, KIT); base = OUT + "raw/base.mp4"; N = 300
    w = [{"w": x, "db": -20, "force": 0, "s": round(.1 + .4 * i, 2), "e": round(.42 + .4 * i, 2), "src": .1 + .4 * i, "gap": .08} for i, x in enumerate(M.BASE)]
    json.dump({"n": N, "long": 10, "words": w, "joins": [], "face": [[318, 300, 842, 800]] * N, "source": "", "talk_db": -22, "whole": True, "film": {"w": 1080, "h": 1920, "fps": 30, "long": 10, "sound": False, "hdr": False, "turned": 0}}, open(OUT + "raw/base.json", "w"))
    if not CHECK or not os.path.isfile(base):
        if not os.path.isfile(OUT + "2d/_base.png"): raise SystemExit("the 2D stills come first")
        Image.open(OUT + "2d/_base.png").resize((1080, 1920), Image.LANCZOS).save(OUT + "raw/base.png"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-r", "30", "-i", OUT + "raw/base.png", "-t", "10", "-c:v", "libx264", "-pix_fmt", "yuv420p", base], check=True)
    import make as MK, cv2
    for r in rows:
        try:
            look, row = r["call"].split(" ", 1); look = look[1:]; row = json.loads(row); e = {"look": look, "captions": False, "turns": [], "things": [], "moves": []}
            if row.get("file") == "@cup": Image.open(OUT + "2d/cup.png").crop((40, 170, 330, 430)).save(OUT + "raw/cup.png"); row["file"] = OUT + "raw/cup.png"
            if "turn" in row: e["things"] = [{"thing": "chart", "how": "insert", "from": "it cost", "to": "every single morning", "bars": [{"name": "before", "value": "£2", "on": "cost"}, {"name": "now", "value": "£3", "on": "two"}], "stress": "now"}]; e["turns"] = [{"at": "it cost", "do": row["turn"]}]
            elif "move" in row: row["do"] = row.pop("move"); e["moves"] = [row]
            elif "look" in row: e["captions"] = True; e["things"] = [{"thing": "number", "from": "it cost", "to": "three pounds", "value": "£3", "strike": "£2", "note": "a cup of tea", "on": "three", "where": "top"}]
            else: e["things"] = [row]
            m = MK.Maker(base, e); m.stop()
            if CHECK: print("ok", r["id"]); continue
            f = m.turns[0].f0 + int((m.turns[0].f1 - m.turns[0].f0) * {"scribble": .3, "hand": .3, "spin": .25}.get(row.get("turn"), .5)) if "turn" in row else (m.moves[0].f1 - 4) if m.moves else m.things[0].f1 - 14
            for q in range(max(0, f - 1), f + 1):
                for b in MK.frames(base, 1080, 1920, start=max(0, q / 30 - .004), n=1): a = m.picture(b, q)
            keep(Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)), r["id"])
        except BaseException as e: print("NOT", r["id"], type(e).__name__, str(e)[:400])
