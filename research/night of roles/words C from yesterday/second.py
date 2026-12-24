# Is the dear director needed from the second video on? Opus writes a rule sheet ONCE from its first plan; Sonnet and Haiku plan a new script from it.
#   python second.py          (answers kept in planning/answers; stills: python second.py stills)
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "../../../tools")); sys.path.insert(0, os.path.join(H, "../../../engine"))
from role_run import call
from build import K
from cards import PALETTES
P_ = os.path.join(H, "planning"); RUN = os.path.relpath(P_); ANS = os.path.join(P_, "answers"); os.makedirs(ANS, exist_ok=True)
SCRIPT = ("One spoonful of honey. It looks like nothing. But that spoonful is twelve bees. Their whole lives. One bee makes one twelfth of a teaspoon, then it dies. "
          "Now fill one jar. The bees fly fifty-five thousand miles. That is twice around the Earth. They visit two million flowers. Not one bee ever sees the jar full. "
          "Not one. So if your work feels tiny today, maybe you are one bee. Keep flying.")
times = K.estimate(SCRIPT, 165); json.dump(times, open(os.path.join(P_, "times.json"), "w", encoding="utf-8"), indent=0)
W = times["words"]; N = len(W); plain = K.plain
numbered = " ".join(f"{i}:{w['w']}" for i, w in enumerate(W))
CATALOGUE = {"giant": "the stressed word alone, as big as the picture", "counter": "a number counts up under the words and ends on a word; settings: to (the number), until (word)", "bar": "a bar fills to a share; settings: share 0 to 1",
 "dots": "a field of n dots, some of them light up; settings: n (at most 48), lit", "disc": "a round thing is drawn above the words (a planet, a coin, a jar lid) with a short name on it; settings: label",
 "strike": "a word is struck through", "underline": "a line under a word", "ring": "a ring is drawn around a word", "box": "a filled box behind a word", "fall": "a word falls out of the picture", "shake": "a word shakes",
 "split": "a word splits in two", "repeat": "a word is repeated many times down the picture", "shrink": "a word becomes small", "slam": "a word arrives hard", "punch": "a word bumps"}
FORM = """Answer with only JSON:
{"palette": "blue|red|green|black|warm", "screens": [{"from": first word number, "ground": "blue|night|paper", "enter": "cut|push|flood|zoom", "stress": word number or null, "quiet": true or false,
  "agents": [{"agent": "name", "on": word number, "...settings": "..."}]}]}
Screens in order, the first from 0; a screen runs to the word before the next one. Code sets type, sizes, places and seconds."""
def ask(role, model, prompt, tag, timeout=900):
    out = os.path.join(ANS, tag + ".txt")
    if not os.path.exists(out):
        r = call(RUN, role, model, prompt, out, timeout=timeout)
        if not r["ok"]: raise RuntimeError(r["error"])
    return open(out, encoding="utf-8").read()
def parse(t): return json.JSONDecoder().raw_decode(t[t.index("{"):])[0]
catalogue = "\n".join(f"- {k}: {v}" for k, v in CATALOGUE.items())
def sheet():
    first = open(os.path.join(H, "runs/v1/answers/plan.txt"), encoding="utf-8").read()
    return ask("sheet writer (once)", "opus", f"""You directed a "words on screen" short. Below is your plan for it (a sheet of paper story). The video was judged very good for one reason: pictures act out what is said, not words alone.
From the second video of this kind a CHEAPER model plans alone, from a sheet you write now, with this catalogue:
{catalogue}
It plans screens (a new screen for each thought), each with ground, how it enters, the stressed word, and which agents work at which word.
Write the sheet: at most 45 short lines. Rules that carry to ANY subject: the one thing and how it comes back, which sort of sentence gets which agent, where the ground turns, where to stay quiet, what comes before the biggest moment, how many screens per 10 words, the usual mistakes to avoid. Nothing about paper. Do not explain yourself.

YOUR FIRST PLAN
{first}""", "sheet")
def plan(model, tag, rules):
    return parse(ask(f"planner {tag}", model, f"""You plan a 30 second upright "words on screen" short. Follow the rule sheet.
RULE SHEET
{rules}

AGENTS (call one only where it shows what the words say)
{catalogue}

SCRIPT (number:word) : {numbered}

{FORM}""", "plan_" + tag))

def lines_of(a, b, stress):
    out = [[]]
    for i in range(a, b):
        if i == stress and out[-1]: out.append([])
        out[-1].append(i)
        little = plain(W[i]["w"]) in K.LITTLE
        if i == stress or (not little and (len(out[-1]) >= 3 or re.search(r"[.,:!?]$", W[i]["w"]))) or len(out[-1]) >= 4: out.append([])
    return [l for l in out if l]
def build(P, tag):
    """the plan -> a score of the app's words tool; -> what code found"""
    faults = []; S = []; screens = sorted(P.get("screens", []), key=lambda s: s.get("from", 0))
    screens = [s for s in screens if isinstance(s.get("from"), int) and 0 <= s["from"] < N]
    if not screens: return ["no screens"], None
    if screens[0]["from"] != 0: faults.append("the first screen does not start at word 0"); screens[0]["from"] = 0
    pal = PALETTES.get(P.get("palette"), PALETTES["blue"]); last_agents = set(); pictured = 0
    for k, s in enumerate(screens):
        a = s["from"]; b = screens[k + 1]["from"] if k + 1 < len(screens) else N
        if b <= a: continue
        ground = s.get("ground") if s.get("ground") in ("blue", "night", "paper") else "blue"; stress = s.get("stress") if isinstance(s.get("stress"), int) and a <= s["stress"] < b else None
        ags = [g for g in s.get("agents", []) if isinstance(g, dict)]; unknown = [g.get("agent") for g in ags if g.get("agent") not in CATALOGUE]; ags = [g for g in ags if g.get("agent") in CATALOGUE]
        if unknown: faults.append(f"screen {k + 1}: unknown agent {unknown}")
        names = {g["agent"] for g in ags} - {"giant"}
        if names & last_agents: faults.append(f"screen {k + 1}: {sorted(names & last_agents)} twice running")
        last_agents = names; pictured += bool(names)
        name = lambda i: f"{plain(W[i]['w'])}#{sum(plain(W[j]['w']) == plain(W[i]['w']) for j in range(a, i + 1))}"
        light = ground == "paper"
        lines = [{"say": " ".join(("*" + W[i]["w"] + "*") if i == stress and not light else W[i]["w"] for i in l), **({"colour": "blue"} if light and stress in l else {})} for l in lines_of(a, b, stress)]
        entry = {"ground": ground, "text": "ink" if light else "paper", "lines": lines, "enter": s.get("enter") if s.get("enter") in ("cut", "push", "flood", "zoom") else "cut"}
        if entry["enter"] == "push": entry["enter"] = {"how": "push", "to": "up"}
        if entry["enter"] == "flood": entry["enter"] = "cut"
        acts, marks, shapes, rows = [], [], [], False
        for g in ags:
            kind = g["agent"]; on = g.get("on") if isinstance(g.get("on"), int) and a <= g["on"] < b else (stress if stress is not None else b - 1)
            if kind in ("counter", "bar", "dots"):
                rows = True
                if kind == "counter":
                    try: to = float(str(g.get("to")).replace(",", ""))
                    except ValueError: faults.append(f"screen {k + 1}: counter without a number"); continue
                    u = g.get("until") if isinstance(g.get("until"), int) and a <= g["until"] < b else b - 1
                    if to not in (12, 55000, 2000000, 2, 1): faults.append(f"screen {k + 1}: counter to {to:g}, a number the script does not say")
                    entry["lines"].append({"row": "count", "from": 0, "to": to, "at": name(a), "until": name(u), "h": 260, "format": "{:,.0f}"})
                elif kind == "bar": entry["lines"].append({"row": "bar", "from": 0, "to": float(g.get("share", .5)), "at": name(on), "h": 60})
                else: entry["lines"].append({"row": "dots", "n": max(1, min(48, int(g.get("n", 12)))), "lit": max(0, min(48, int(g.get("lit", g.get("n", 12))))), "h": 320, "until": name(on)})
            elif kind == "disc":
                entry["zone"] = [90, 900, 950, 1440]; shapes += [{"kind": "circle", "x": 540, "y": 560, "r": 250, "colour": "accent", "at": name(on)}]
                if g.get("label"): entry["lines"].append({"show": str(g["label"])[:14], "xy": [540, 560], "size": 90, "colour": "ink", "at": name(on)})
            elif kind in ("underline", "ring", "box"): marks.append({"do": kind, "of": name(on), "colour": "accent" if kind != "box" else ("blue" if light else "night")})
            elif kind == "slam":
                pass
            elif kind != "giant": acts.append({"do": kind, "of": name(on), "at": name(on) + ("+5" if kind in ("strike", "fall") else "")})
        entry["poster"] = not (rows or s.get("quiet") or "disc" in names)
        if s.get("quiet"):
            for l in entry["lines"]:
                if "say" in l: l["size"] = 130
        if acts: entry["acts"] = acts
        if marks: entry["marks"] = marks
        if shapes: entry["shapes"] = shapes
        S.append(entry)
    look = {"font": "impact", "lead": 1, "accent": "accent", "ground": "blue", "text": "paper", "colours": {"paper": pal["paper"], "ink": pal["ink"], "accent": pal["sun"], "blue": pal["blue"], "night": pal["night"]}}
    path = os.path.join(P_, f"score_{tag}.json"); json.dump({"title": "bees", "times": "times.json", "look": look, "screens": S}, open(path, "w", encoding="utf-8"), indent=1)
    try: F = K.Film(path); bad, _ = F.check()
    except Exception as e: return faults + [f"does not build: {e}"], None
    turns = sum(x["ground"] != y["ground"] for x, y in zip(S, S[1:]))
    return faults, {"screens": len(S), "screens_with_a_picture": pictured, "ground_turns": turns, "tool_faults": bad}

def main():
    rules = sheet(); res = {}
    for model, tag in (("sonnet", "sonnet"), ("haiku", "haiku"), ("opus", "opus_yardstick")):
        P = plan(model, tag, rules); faults, info = build(P, tag); res[tag] = {"faults": faults, **(info or {})}
    json.dump(res, open(os.path.join(P_, "result.json"), "w"), indent=1); print(json.dumps(res, indent=1))
def stills():
    from safe import heavy
    from PIL import Image, ImageDraw, ImageFont
    w, h, n = 216, 384, 10; rows = ["sonnet", "haiku", "opus_yardstick"]
    im = Image.new("RGB", (n * (w + 4), len(rows) * (h + 30)), (60, 60, 60)); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    with heavy("words C planning stills"):
        for r, tag in enumerate(rows):
            F = K.Film(os.path.join(P_, f"score_{tag}.json")); d.text((6, r * (h + 30) + 5), "planned by " + tag, font=f, fill=(255, 255, 255))
            for i in range(n):
                fr = int((i + .72) / n * F.frames); im.paste(Image.fromarray(F.picture(min(F.frames - 1, fr), .2)).resize((w, h), Image.LANCZOS), (i * (w + 4), r * (h + 30) + 28))
    im.save(os.path.join(H, "planning sheet.png")); print("planning sheet.png")
stills() if sys.argv[1:] == ["stills"] else main()
