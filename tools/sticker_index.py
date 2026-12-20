# Looks at every piece of the sticker library and writes its card into the index: a cheap model (Haiku) looks, six pieces on one numbered sheet;
# code measures the see-through part; a moving piece takes the card of its still twin. Then Sonnet looks at 30 of Haiku's cards and says
# whether it agrees. What Haiku marks "keep: false" is thrown out (file and entry).
#   SKILLS_HOME=D:/Claude/App/skills python tools/sticker_index.py look | check | throw
import os, sys, json, random, re
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import resources as R, finder, safe
SKILL = "among_us_short"; OUT = os.path.join(APP, "cache", "sticker_index.json")
def say(x): print(x, flush=True)
def facts(path):
    """-> animated, see-through (the corners and a good part of the picture are empty), width, height"""
    from PIL import Image; import numpy as np
    with Image.open(path) as im:
        n = getattr(im, "n_frames", 1); a = np.array(im.convert("RGBA"))[..., 3]; h, w = a.shape
        corners = [a[:4, :4].mean(), a[:4, -4:].mean(), a[-4:, :4].mean(), a[-4:, -4:].mean()]
        return {"animated": n > 1, "transparent": bool(max(corners) < 20 and (a < 20).mean() > 0.05), "empty": round(float((a < 20).mean()), 2), "width": w, "height": h}
def mine(): return [e for e in R.items("skill", SKILL, "picture") if "animkit" not in e["id"]]          # another agent files its own animation pictures in this folder
def group_of(e):
    t = (e.get("source") or {}).get("title") or e["id"]; return re.sub(r" \(animated\)$", "", t)
def look(model="haiku"):
    items = mine(); money = 0.0; todo = []
    for e in items:
        f = facts(e["path"]); R.update("skill", SKILL, e["id"], group=group_of(e), **f); e.update(f, group=group_of(e))
    firsts = {}
    for e in mine():
        if not e.get("feeling") or e.get("card_by") != model:
            if e["group"] not in firsts or (firsts[e["group"]].get("animated") and not e.get("animated")): firsts[e["group"]] = e
    todo = [e for e in firsts.values() if not e.get("card_by")]; say(f"{len(items)} pieces, {len(firsts)} to look at (still twins first)")
    for k in range(0, len(todo), 6):
        chunk = todo[k:k + 6]
        try: cs, w = finder.cards([e["path"] for e in chunk], model)
        except Exception as ex: say(f"ERR sheet {k}: {type(ex).__name__}: {str(ex)[:150]}"); continue
        money += w
        for i, e in enumerate(chunk, 1):
            c = cs.get(i)
            if not c: say(f"no card for {e['id']}"); continue
            R.update("skill", SKILL, e["id"], feeling=str(c.get("feeling", "other")).lower(), tone=c.get("tone", "quiet"), shows=str(c.get("shows", ""))[:80], use_when=str(c.get("use_when", ""))[:100], never_when=str(c.get("never_when", ""))[:100],
                     small_ok=bool(c.get("small_ok", True)), keep=bool(c.get("keep", True)), why_not=str(c.get("why_not", ""))[:100], card_by=model)
        say(f"sheet {k // 6 + 1}/{(len(todo) + 5) // 6} ${money:.4f}")
    byg = {}
    for e in mine():
        if e.get("card_by"): byg[e["group"]] = e
    for e in mine():                             # a moving piece has the card of its still twin
        if not e.get("card_by") and e["group"] in byg:
            c = byg[e["group"]]; R.update("skill", SKILL, e["id"], **{k: c[k] for k in ("feeling", "tone", "shows", "use_when", "never_when", "small_ok", "keep", "why_not") if k in c}, card_by="twin")
    say(f"looked: ${money:.4f}"); return money
def check(n=30, model="sonnet"):
    """Sonnet looks at n of Haiku's cards (6 to a sheet, the card written under the number) -> how many it agrees with"""
    E = [e for e in R.items("skill", SKILL, "picture") if e.get("card_by") == "haiku"]; random.Random(7).shuffle(E); E = E[:n]; agree = []; money = 0.0; wrong = []
    for k in range(0, len(E), 6):
        ch = E[k:k + 6]; rows = "\n".join(f"{i}. shows: {e['shows']} | feeling: {e['feeling']} | tone: {e['tone']} | keep: {e['keep']}" for i, e in enumerate(ch, 1))
        d, w = finder._ask("finder: check cards", f"CHECK\\nThe picture shows numbered cells. Another reader wrote these cards:\\n{rows}\\nFor each cell say whether the card is right (agree: true or false; the feeling is right if a reasonable person would say it too; keep is right if it is not ugly, cut off, watermarked, a real person or unfit). Answer {{\"checks\": [{{\"n\": 1, \"agree\": true, \"better_feeling\": \"\", \"note\": \"\"}}]}}", [finder.sheet([e["path"] for e in ch])], model=model); money += w
        for c in d.get("checks") or []:
            try: e = ch[int(c["n"]) - 1]
            except (KeyError, ValueError, IndexError, TypeError): continue
            agree.append(bool(c.get("agree")))
            if not c.get("agree"): wrong.append({"id": e["id"], "haiku": [e["feeling"], e["shows"], e["keep"]], "sonnet": [c.get("better_feeling"), c.get("note")]})
    r = {"checked": len(agree), "agree": sum(agree), "dollars": round(money, 4), "disagreed": wrong}; safe.write_json(os.path.join(APP, "cache", "sticker_check.json"), r); say(json.dumps(r, indent=1)[:3000]); return r
SPEC_FEELING = {"brain_idea": "idea", "question_alert": "alert", "gesture": "other", "creature": "other"}
GAME = {"question mark": "question", "eye": "suspicion", "magnifying glass": "suspicion", "stopwatch": "time", "watch": "time", "stop sign": "alert", "caution sign": "alert", "lightbulb": "idea", "broken light bulb": "idea",
        "scales": "thinking", "fire": "danger", "saw": "danger", "acid bones": "dead", "snake": "lying", "emergency button": "alert", "vitals": "alert", "reverse": "shock", "lightning": "shock", "flag": "alert",
        "medkit": "calm", "phone": "calm", "notes": "thinking", "map": "thinking", "wires": "thinking", "wires connected": "thinking", "wrench and gavel": "alert", "tv": "suspicion", "computer": "thinking",
        "balloons": "victory", "birthday cake": "victory", "ring": "love", "pizza": "love", "clouds": "calm", "rainbow": "calm", "arrow": "alert", "ink arrow": "alert", "hat": "cool", "plunger bow": "laughing", "bowling": "laughing",
        "rock skipping": "calm", "fish": "calm", "starfish": "calm", "kettle": "calm", "cooking": "calm", "bacon": "love", "banana and tomato": "laughing", "marshmallow": "love", "painting": "calm", "ladder": "alert", "chair": "calm", "checkbox": "calm", "h2o": "calm", "mountain": "calm", "broom": "calm", "tic tac toe": "thinking", "shapeshifter": "lying", "vent": "lying"}
def fix():
    """the feeling Haiku calls "other" gets the one the name of the emoji gave (the spec), a game icon the one of its name; what Sonnet corrected is taken"""
    chk = safe.read_json(os.path.join(APP, "cache", "sticker_check.json"), {"disagreed": []}); better = {d["id"]: d["sonnet"] for d in chk["disagreed"]}; n = 0
    for e in mine():
        f = e.get("feeling"); tg = set(e.get("tags") or [])
        if e["id"] in better and better[e["id"]][0] and better[e["id"]][0] in FEELS: f = better[e["id"]][0]
        if f == "other":
            for sf, m in SPEC_FEELING.items():
                if sf in tg and m != "other": f = m
            if "game" in tg:
                nm = e["group"].replace("game: ", "").lower(); f = GAME.get(nm, f)
            if f == "other":
                for t_ in ("thinking", "suspicion", "shock", "sweat", "lying", "laughing", "crying", "anger", "victory", "time"):
                    if t_ in tg: f = t_
        if f != e.get("feeling"): R.update("skill", SKILL, e["id"], feeling=f); n += 1
    say(f"feelings mended: {n}")
FEELS = "thinking suspicion shock fear sweat lying laughing crying anger victory time idea question alert danger dead calm love cool tired disgust other".split()
def throw():
    gone = []
    for e in R.items("skill", SKILL, "picture"):
        if "animkit" in e["id"]: continue
        if e.get("keep") is False or ("object" in (e.get("tags") or []) and e.get("transparent") is False):
            if "object" in (e.get("tags") or []) and e.get("transparent") is False and e.get("keep") is not False: e["why_not"] = "a checkerboard is drawn into the picture (not really see-through)"
            R.remove("skill", SKILL, e["id"]); gone.append((e["id"], e.get("why_not") or "not see-through"))
    say(f"thrown out {len(gone)}"); [say("  " + str(g)) for g in gone]
if __name__ == "__main__":
    for step in sys.argv[1:] or ["look"]: globals()[step]()
