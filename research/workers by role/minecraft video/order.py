"""The orders to the workers (Haiku). Run from the app's folder: python "research/workers by role/minecraft video/order.py" lines|skins|stage"""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "tools")
from role_run import call
D = "research/workers by role/minecraft video/"
R = D + "run"

FACTS = """THE ONE THING: in December 1914, enemy soldiers stopped a war by themselves for one day: the Christmas truce.
FACTS (use only these; add no other names, numbers, quotes, places or dates):
- 1914, the first winter of the First World War. British and German soldiers faced each other in trenches in Belgium and France, in places only a few dozen steps apart.
- The ground between the trenches was called no man's land. It was cold, muddy and frosty.
- On Christmas Eve, German soldiers put small Christmas trees with candles on top of their trenches and sang "Silent Night".
- The British soldiers answered with carols of their own.
- On Christmas morning some soldiers climbed out without weapons and met in the middle. They shook hands.
- They swapped tobacco, chocolate, food, buttons and caps. In some places they buried their dead together.
- In a few places they kicked a ball around.
- Nobody had ordered it. It did not happen everywhere.
- The generals did not like it and made sure it did not happen like that again.
- The war went on until November 1918, almost four more years. Millions of soldiers died.
"""


def parse(text):
    t = re.sub(r"```\w*", "", text)
    return json.loads(t[t.find("{"):t.rfind("}") + 1])


def ask(role, prompt, check, out):
    """one call, code checks, at most one repair with the old file and the faults"""
    best = None
    p = prompt
    for n in (1, 2, 3):
        r = call(R, role, "haiku", p, f"{R}/{role}_{n}.txt", timeout=400)
        if not r["ok"]: print("FAILED", r["error"]); continue
        try: d = parse(r["text"]); faults = check(d)
        except Exception as e: d, faults = None, [f"the answer is not the JSON asked for: {e!r}"]
        print(role, "try", n, "faults:", faults)
        if d is not None and (best is None or len(faults) < len(best[1])): best = (d, faults)
        if not faults: break
        p = prompt + "\n\nYOUR EARLIER ANSWER:\n" + r["text"] + "\n\nFAULTS found by the check. Change only what these need, answer with the whole file:\n- " + "\n- ".join(faults)
    json.dump(best[0], open(D + out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("kept, faults left:", best[1])


# ---------------------------------------------------------------- lines
def words(t): return len(re.findall(r"[A-Za-z0-9']+(?:-[A-Za-z0-9]+)*", t))

def lines():
    prompt = FACTS + """
You write the narrator's lines of a 60 second upright video told with Minecraft figures, for people scrolling on a phone.
Answer with only this JSON: {"lines":[{"text":"..."}]}
RULES:
1. 13 to 15 lines. Each line is 5 to 15 words, one picture's worth: one thing somebody can SEE.
2. All lines together: 138 to 155 words.
3. The first line is a hook of at most 12 words that makes a stranger stay; it must be true by the facts.
4. Told in the order things happened. Short plain spoken English. No "imagine", no "did you know", no greeting, no "subscribe".
5. The last line lands the point quietly; it may not be a question.
6. Write "one British soldier", "a German soldier" etc. No personal names.
7. Every statement is in the facts. Keep "some", "in places", "a few" where the facts have them.
Check every rule before you answer."""
    def check(d):
        L = [l["text"] for l in d["lines"]]
        f = []
        if not 13 <= len(L) <= 15: f.append(f"{len(L)} lines, must be 13 to 15")
        total = sum(map(words, L))
        if not 138 <= total <= 155: f.append(f"{total} words together, must be 138 to 155 ({'add' if total < 138 else 'cut'} words)")
        for i, t in enumerate(L):
            if not 5 <= words(t) <= 15: f.append(f"line {i+1} has {words(t)} words, must be 5 to 15")
        if words(L[0]) > 12: f.append("line 1 has more than 12 words")
        if L[-1].strip().endswith("?"): f.append("the last line is a question")
        for i, t in enumerate(L):
            for num in re.findall(r"\d+", t):
                if num not in ("1914", "1918"): f.append(f"line {i+1}: number {num} is not in the facts")
        return f
    ask("narrator", prompt, check, "lines.json")


# ---------------------------------------------------------------- skins
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
PARTS = ["head", "body", "right_arm", "left_arm", "right_leg", "left_leg"]
def skins():
    prompt = """You design the skins (the painted bodies) of four Minecraft figures for a film about the Christmas truce of 1914.
Code paints the 64x64 skin from your data. The four must be told apart at once on a phone, and the two armies too.
THE FOUR (ids are fixed):
- "tom": a very young British private. British wore khaki (brown-green-tan) wool tunics with brass buttons, a soft khaki cap with a stiff peak, puttees (cloth wound round the shins), dark brown boots.
- "sarge": an older British sergeant, heavy moustache, three chevron stripes on the sleeves.
- "karl": a young German private. Germans wore field grey (grey-green) tunics, a round soft field cap without a peak with a RED band, black leather belt and black boots.
- "otto": an old German soldier with a full grey or ginger beard, a long field grey greatcoat.
Each of the four has ONE personal mark that no other has (for example a knitted scarf of a strong colour, ginger hair, round glasses).
Answer with only this JSON, these exact keys, colours as "#rrggbb", null where there is none:
{"characters":[{"id":"tom",
 "skin":"#e0b090","hair":"#6b4a2a","hair_style":"short|parted|cropped|messy|bald","eyes":"#3a5a8a",
 "facial":"none|moustache|beard|stubble","facial_colour":"#6b4a2a",
 "hat":"peaked_cap|field_cap|none","hat_colour":"#7a6a42","hat_band":"#5a4e30","badge":"#d8b040",
 "coat":"#8a7648","collar":"#6e5e38","buttons":"#d8b040","belt":"#4a3a22","pockets":true,"long_coat":false,
 "strap":"none|diagonal|cross","strap_colour":"#5a4a2c","scarf":null,"gloves":null,"stripes":null,"glasses":null,
 "trousers":"#7a6a42","puttees":"#6a5c3a","boots":"#3a2a1a",
 "marks":[{"part":"body","face":"front","x":1,"y":2,"w":2,"h":1,"colour":"#aa2222"}]}, ...]}
"stripes" = the colour of the sergeant's chevrons on both sleeves, else null. "puttees" null = no puttees.
"marks": 0 to 4 small extra rectangles (a patch, a medal, mud). part is one of head, body, right_arm, left_arm, right_leg, left_leg; face is front, back, left, right.
Sizes in pixels: head faces 8 wide 8 high; body front 8 wide 12 high; arms and legs 4 wide 12 high; x,y from the top left of that face.
On the head, y 0..3 is hat or hair and y 4..5 are the eyes: put no mark there.
Check every rule before you answer."""
    def check(d):
        C = d["characters"]; f = []
        if [c.get("id") for c in C] != ["tom", "sarge", "karl", "otto"]: f.append("characters must be tom, sarge, karl, otto in this order")
        need = "skin hair hair_style eyes facial facial_colour hat hat_colour coat collar buttons belt trousers boots".split()
        for c in C:
            for k in need:
                if k not in c: f.append(f"{c['id']}: key {k} is missing")
            for k, v in c.items():
                if isinstance(v, str) and v.startswith("#") and not HEX.match(v): f.append(f"{c['id']}: {k} is not #rrggbb")
            for m in c.get("marks") or []:
                if m.get("part") not in PARTS or m.get("face") not in ("front", "back", "left", "right"): f.append(f"{c['id']}: a mark has a wrong part or face")
        if len({c.get("scarf") for c in C}) < 2: f.append("personal marks: not every one the same scarf")
        return f
    ask("costumes", prompt, check, "skins.json")


# ---------------------------------------------------------------- what the figures do, line by line
IDS = ["tom", "sarge", "karl", "otto"]
SPOTS = ["brit_a", "brit_b", "ger_a", "ger_b", "mid_w1", "mid_e1", "mid_w2", "mid_e2", "grave_w", "grave_e", "ball_w", "ball_e"]
ACTS = ["walk", "face", "shake", "wave", "crouch", "stand", "hold", "give", "kick"]
ITEMS = ["none", "bread", "cookie", "cocoa_beans", "paper", "gold_nugget", "torch", "spruce_sapling"]
EVENTS = ["trees_light", "crosses", "ball", "snow"]
FRONT = {s: "brit" for s in ("brit_a", "brit_b")} | {s: "ger" for s in ("ger_a", "ger_b")}


def stage_check(lines):
    def check(d):
        L = d["lines"]; f = []
        if [l.get("n") for l in L] != list(range(1, len(lines) + 1)): return [f"one entry for every line, n = 1 to {len(lines)} in order"]
        pos = {"tom": "brit_a", "sarge": "brit_b", "karl": "ger_a", "otto": "ger_b"}
        out = False
        for l, text in zip(L, lines):
            n, t = l["n"], text.lower()
            if l.get("size") not in ("close", "medium", "wide"): f.append(f"line {n}: size must be close, medium or wide")
            on = l.get("on") or []
            if not on or any(o not in IDS + ["middle"] for o in on): f.append(f'line {n}: "on" holds ids of figures, or "middle", at least one')
            if l.get("size") == "close" and len(on) > 2: f.append(f"line {n}: close holds at most 2 figures")
            acts = l.get("do") or []
            for a in acts:
                w, act = a.get("who"), a.get("act")
                if w not in IDS or act not in ACTS: f.append(f"line {n}: unknown figure or act {w} {act}"); continue
                if act == "walk":
                    if a.get("to") not in SPOTS: f.append(f"line {n}: walk to an unknown spot {a.get('to')}")
                    else: pos[w] = a["to"]
                if act in ("shake", "give", "kick") and a.get("to") not in IDS: f.append(f'line {n}: {act} needs "to" = another figure')
                if act == "face" and a.get("to") not in IDS + ["camera"]: f.append(f'line {n}: face needs "to" = a figure or camera')
                if act in ("hold", "give") and a.get("item") not in ITEMS: f.append(f"line {n}: item must be one of {ITEMS}")
            for a in acts:
                if a.get("act") in ("shake", "give", "kick") and a.get("to") in pos and a.get("who") in pos:
                    u, v = pos[a["who"]], pos[a["to"]]
                    if u in FRONT or v in FRONT: f.append(f"line {n}: {a['who']} cannot {a['act']} {a['to']}: one of them is still in a trench ({u}, {v}); walk both to the middle first")
                    elif a["act"] != "kick" and u[:3] == "mid" and v[:3] == "mid" and u[-1] != v[-1]: f.append(f"line {n}: {a['who']} at {u} and {a['to']} at {v} are not side by side; pairs are mid_w1+mid_e1 and mid_w2+mid_e2")
            taken = list(pos.values())
            if len(set(taken)) < 4: f.append(f"line {n}: two figures on one spot: {pos}")
            if not out and "climbed" in t: out = True
            if not out and any(p not in FRONT for p in pos.values()): f.append(f"line {n}: nobody may leave his trench before the line in which they climb out")
            if "climbed" in t and all(p in FRONT for p in pos.values()): f.append(f"line {n}: somebody must walk out to the middle here")
            if "shook" in t and not any(a.get("act") == "shake" for a in acts): f.append(f"line {n}: a shake belongs here")
            if "swapped" in t and sum(a.get("act") == "give" for a in acts) < 2: f.append(f"line {n}: at least two gives (both ways) belong here")
            if "ball" in t and sum(a.get("act") == "kick" for a in acts) < 2: f.append(f"line {n}: at least two kicks belong here")
            ev = l.get("event") or []
            if any(e not in EVENTS for e in ev): f.append(f"line {n}: unknown event")
            if "tree" in t and "trees_light" not in ev: f.append(f"line {n}: the event trees_light belongs here")
            if "buried" in t and "crosses" not in ev: f.append(f"line {n}: the event crosses belongs here")
            if "ball" in t and "ball" not in ev: f.append(f"line {n}: the event ball belongs here")
        return f
    return check


def stage():
    lines = [l["text"] for l in json.load(open(D + "lines.json", encoding="utf-8"))["lines"]]
    listed = "\n".join(f"{i+1}. {t}" for i, t in enumerate(lines))
    prompt = FACTS + f"""
You direct the Minecraft figures of this video. For every narrator line say what is in the picture and what the figures do while it is said.
Code does all positions, seconds and the camera. THE LINES:
{listed}

FIGURES: tom (young British private), sarge (older British sergeant), karl (young German private), otto (old German soldier).
SPOTS (start: tom brit_a, sarge brit_b, karl ger_a, otto ger_b):
- brit_a, brit_b: standing in the British trench (west side). ger_a, ger_b: in the German trench (east side).
- mid_w1 faces mid_e1, mid_w2 faces mid_e2: two pairs of places in the middle of no man's land, w = west, e = east.
- grave_w, grave_e: side by side at the graves. ball_w, ball_e: two places a few steps apart to kick a ball.
ACTS: walk (to a spot), face (to a figure id or "camera"), shake (to a figure: a handshake), wave, crouch, stand, hold (item), give (item, to), kick (to).
ITEMS: {", ".join(ITEMS)} (torch = a candle light, spruce_sapling = a tiny Christmas tree, cocoa_beans = chocolate, paper = tobacco, gold_nugget = a button).
EVENTS: trees_light (the small trees with candles appear on the German trench), crosses (two wooden crosses at the graves), ball (a ball appears), snow (snow begins to fall).
"on" = whom the camera shows (ids, or "middle" = the empty ground between). size: close (1 or 2 figures), medium, wide.
Answer with only this JSON, one entry per line:
{{"lines":[{{"n":1,"on":["tom","karl"],"size":"wide","event":["snow"],"do":[{{"who":"tom","act":"hold","item":"none"}},{{"who":"karl","act":"walk","to":"mid_e1"}}]}}]}}
(that example shows the form only; do not copy its content: in line 1 nobody may walk out.)
RULES:
1. Nobody leaves his trench before the line in which they climb out. A walk takes the whole line.
2. Each line has at least one act or event, so the picture moves.
3. shake, give, kick: both figures already standing in the middle (not in a trench); shake and give between the two of one pair.
4. Never two figures on one spot.
5. Vary the size from line to line; at least 5 lines are close.
6. In the last two lines they walk back to their own trenches; the very last line is a close picture of one or two of them looking at each other or the camera.
Check every rule before you answer."""
    ask("director", prompt, stage_check(lines), "stage.json")


if __name__ == "__main__":
    {"lines": lines, "skins": skins, "stage": stage}[sys.argv[1]]()
