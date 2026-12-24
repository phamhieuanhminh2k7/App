# The owner's argument tested: the same five items of the shelf, drawn for two different people by their own rules (day in pieces/PERSON.md = jason, watch/person/moxxi/PERSON.md = moxxi).
#   python sameness.py      inside the PC's line -> C:/Users/Quan/raw-work/resources/for the owner/same shelf two people.jpg (and each still alone in resources/same/)
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); OUT = "C:/Users/Quan/raw-work/resources/"; S = OUT + "same/"; os.makedirs(S + "2d", exist_ok=True); KIT = os.path.join(APP, "research", "raw to short", "kit"); sys.path.insert(0, KIT)
import make as MK, cv2; from PIL import Image, ImageDraw, ImageFont
skin = json.load(open(os.path.join(APP, "research", "raw to short", "watch", "skins", "moxxi.json"), encoding="utf-8")); teal = skin["colours"]["teal"]
WHO = {"jason": {"look": os.path.join(APP, "research", "raw to short", "day in pieces", "looks", "jason.json"), "adjust": {}, "ink": "#2b3230", "line": 4, "cup": "#4C653D", "shirt": "#485D84", "ground": ["#c9d2cf", "#eef0ec"], "head": "PERSON 1: a quiet man alone in the wild (small white letters, muted season colours, nothing jumps)"},
 "moxxi": {"look": "playful", "adjust": {"colours": {"text": "#FFFFFF", "edge": skin["colours"]["edge"], "accent": teal, "accent text": skin["colours"]["edge"], "second": teal, "paper": skin["colours"]["edge"], "ink": skin["colours"]["edge"]}, "type": {"font": "black", "loud": "black", "quiet": "black", "case": "upper"}, "motion": {"turned": 0}, "surface": {"kind": "sticker", "shadow": 0, "corner": 0}, "line": {"wobble": 0, "wide": 14}}, "ink": "#12211F", "line": 13, "cup": teal, "shirt": "#12211F", "ground": [teal, "#c8fff6"], "head": "PERSON 2: a woman who films her dog (heavy teal and white capitals, black edge, hard cuts, dry jokes)"}}
ITEMS = [("number", "a number with a note", {"thing": "number", "from": "it cost", "to": "three pounds", "value": "3 km", "note": "to the creek", "on": "two"}), ("list", "a short list with ticks", {"thing": "list", "from": "it cost", "to": "every single morning", "title": "Today", "points": [{"t": "one walk", "on": "cost", "mark": "tick"}, {"t": "one swim", "on": "two", "mark": "tick"}, {"t": "no rain", "on": "now", "mark": "cross"}]}),
 ("words", "the spoken words, large", {"thing": "words", "how": "insert", "from": "it cost", "to": "two pounds", "stress": ["two"]}), ("sticker", "a drawn cup laid on the footage", {"thing": "sticker", "from": "it cost", "to": "three pounds", "file": "@", "wide": .42, "say": "time for tea", "where": "bottom"})]
F_ = json.load(open(OUT + "raw/base.json"))["face"]; assert F_[0][0] == 318, "the stills of raw come first"
js = "function put(n, f) { scene(n * 2, n * 2 + 2, (g, t) => f(g, t)); }\n"
for n, w in enumerate(WHO.values()):
    look = f"const i = LOOK.ink, l = LOOK.line; LOOK.ink = '{w['ink']}'; LOOK.line = {w['line']};"; back = " LOOK.ink = i; LOOK.line = l;"
    js += f"put({2 * n}, (g, t) => {{ {look} g.fill('#ffffff'); thing(g, 'cup', 540, 1290, 780, {{ color: '{w['cup']}', hot: 0, line: {w['line']} }});{back} }});\nput({2 * n + 1}, (g, t) => {{ {look} g.fill({json.dumps(w['ground'])}); man(g, {{ id: 'who', x: 540, y: 1500, h: 1050, turn: .4, style: 'short', shirt: '{w['shirt']}', pants: '{w['ink']}', face: {{ mood: 'happy' }}, do: [wavePose(1, t)] }});{back} }});\n"
open(S + "2d/video.js", "w", encoding="utf-8").write(js); json.dump({"fps": 30, "length": 8, "lines": [{"text": "", "s": 0, "e": .01}], "words": [{"w": "", "s": 0, "e": .01, "line": 1}]}, open(S + "2d/times.json", "w"))
if "check" not in sys.argv: subprocess.run(["node", os.path.join(APP, "research", "kinds by skill", "animation 2d", "kit", "film.mjs"), "look", S + "2d", "1", "3", "5", "7"], cwd=APP, check=True); P = Image.open(S + "2d/look.jpg").convert("RGB"); cell = lambda i: P.crop((i * 466, 30, i * 466 + 460, 30 + 817))
base = OUT + "raw/base.mp4"
for n, (k, w) in enumerate(WHO.items()):
    if "check" not in sys.argv: cell(2 * n).crop((40, 240, 420, 580)).save(S + f"{k} cup.png"); cell(2 * n + 1).save(S + f"{k} person.png")
    elif not os.path.isfile(S + f"{k} cup.png"): Image.new("RGB", (200, 200), "white").save(S + f"{k} cup.png")
    for i, _, row in ITEMS:
        row = dict(row); row.get("file") and row.update(file=S + f"{k} cup.png"); m = MK.Maker(base, {"look": w["look"], "adjust": w["adjust"], "captions": False, "turns": [], "moves": [], "things": [row]}); m.stop(); f = m.things[0].f1 - 14
        if "check" in sys.argv: print("ok", k, i); continue
        for q in (f - 1, f):
            for b in MK.frames(base, 1080, 1920, start=q / 30 - .004, n=1): a = m.picture(b, q)
        Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).resize((460, 818), Image.LANCZOS).save(S + f"{k} {i}.png")
if "check" in sys.argv: sys.exit()
C = [i for i, _, _ in ITEMS] + ["person"]; names = [n for _, n, _ in ITEMS] + ["a drawn person who waves"]; w, h = 360, 640; im = Image.new("RGB", (len(C) * (w + 14) + 14, 2 * (h + 60) + 70), "#f4f2ec"); d = ImageDraw.Draw(im); F = lambda z: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", z)
for x, n in enumerate(names): d.text((14 + x * (w + 14) + w / 2, 34), n, font=F(24), fill="#222", anchor="mm")
for y, (k, v) in enumerate(WHO.items()):
    top = 66 + y * (h + 60); d.text((14, top + 20), v["head"], font=F(26), fill="#222", anchor="lm")
    for x, c in enumerate(C): im.paste(Image.open(S + f"{k} {c}.png").convert("RGB").resize((w, h), Image.LANCZOS), (14 + x * (w + 14), top + 46))
im.save(OUT + "for the owner/same shelf two people.jpg", quality=90); print("DONE")
