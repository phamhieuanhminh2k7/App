# the checks Opus listed that code can do. python checks.py <run folder> [still.png of the dark]   (from the app's folder)
import sys, os, json, re
sys.path[:0] = ["research/workers by role/among us wave 2/kit", "research/workers by role/among us wave 3/kit"]
import world, player_math as PM, who as SH
FIG = 120          # a figure's height in world units (the kit's crew, about)
norm = lambda s: re.sub(r"[^a-z ]", "", s.lower()).strip()

def heads(data, w, dy):
    """who has a head under the line w, shown dy lower than its usual place (y 1600)"""
    s = data["story"]; t = w["t0"] + 0.3; half = min(500, 22 * len(w["text"]) + 30)
    while t < w["t1"]:
        if not (s["meeting"]["t"] <= t < s["eject"]["t"] + 4) and t < s["end"]["t"]:
            x, y, z = PM.camera(data, t)
            for c in data["cast"]:
                n = c["name"]
                if t >= data["gone"].get(n, 999): continue
                p = world.pos(data["paths"][n], t); px, py = 540 + (p[0] - x) * z, 900 + (p[1] - y) * z
                if abs(px - 540) < half and 1545 + dy < py - 40 * z and py - 100 * z < 1655 + dy: return n, t
        t += 0.1

def run(folder, dark_png=None):
    rd = lambda n: json.load(open(f"{folder}/{n}.json", encoding="utf-8-sig"))
    data = rd("data"); links = [l for l in rd("map")["links"] if all(r in data["map"]["byname"] for r in l)]
    s = data["story"]; names = [c["name"] for c in data["cast"]]; imp = data["impostor"]; words = data["words"]
    F, can = SH.facts(data, links); out = {}
    add = lambda k, t: out.setdefault(k, []).append(t)
    # 1 win rule
    dead = {s["kill1"]["victim"], s["kill2"]["victim"], s["eject"]["who"]}
    crew_left = [n for n in names if n != imp and n not in dead]
    if len(crew_left) > 1: add("win", f"'impostor wins' while {len(crew_left)} crew live: {', '.join(crew_left)}")
    # 2 'was nearby' against the sheet
    nbr = {s["kill1"]["room"]}
    for a, b in links:
        if a == s["kill1"]["room"]: nbr.add(b)
        if b == s["kill1"]["room"]: nbr.add(a)
    for w in words:
        low = w["text"].lower()
        if re.search(r"\b(near|nearby|close by|next door)\b", low):
            for n in names:
                if re.search(rf"\b{n.lower()}\b", low) and SH.roomat(data, n, s["kill1"]["t"]) not in nbr:
                    add("claim", f"\"{w['text']}\": at the kill {n} was in {SH.roomat(data, n, s['kill1']['t'])}, not by {s['kill1']['room']}")
    # 3 a vote against what the voter saw; 4 a vote with no reason on the sheet
    for v in s["votes"]:
        a, x = v["who"], v["for"]
        if a == imp: continue
        if any(f["type"] == "clears" and f["about"] == [x] and a in f["seen_by"] for f in F): add("saw", f"{a} votes {x}, but {a} saw {x} where he could not have done it")
        known = [f for f in F if f["type"] in SH.SUSPECT and x in f["about"][:1] and f["type"] != "alone" and a in f["seen_by"]]
        if not known and not v.get("fact"): add("noreason", f"{a} votes {x}: {a} saw nothing about {x} and nothing is told")
    # 5 a line far from its event
    for w in words:
        low = w["text"].lower()
        for v in s["votes"]:
            if re.search(rf"\b{v['who'].lower()} votes\b", low) and abs(w["t0"] - v["t"]) > 0.5: add("late", f"\"{w['text']}\" at {w['t0']} s, the vote at {v['t']} s")
        if "in the dark" in low and w["t1"] > s["lights"]["on"] + 0.5: add("late", f"\"{w['text']}\" still shown after the lights are on ({s['lights']['on']} s)")
    # a caption over the head it talks about (caption centre y 1600)
    for w in words:
        hit = None
        t = w["t0"] + 0.3
        while t < w["t1"] and not hit:
            x, y, z = PM.camera(data, t); half = min(500, 22 * len(w["text"]) + 30)
            for n in names:
                if not re.search(rf"\b{n.lower()}\b", w["text"].lower()) or t >= data["gone"].get(n, 999): continue
                p = world.pos(data["paths"][n], t); px, py = 540 + (p[0] - x) * z, 900 + (p[1] - y) * z - w.get("dy", 0)
                if abs(px - 540) < half + 40 * z and 1545 < py + 31 * z and py - 100 * z < 1655: hit = f"\"{w['text']}\" lies over {n} at {t:.1f} s"
            t += 0.25
        if hit: add("cover", hit)
    # a vote whose reason is not on screen
    for v in s["votes"]:
        if not any(abs(w["t0"] - v["t"]) <= 0.5 and v["for"] in w["text"] for w in words): add("untold", f"{v['who']} votes {v['for']}: the screen never says why")
    # the end card too long
    if 60 - s["end"]["t"] > 5: add("card", f"the end card stands {60 - s['end']['t']:.1f} s")
    # a line over ANY figure's head (not only one it names)
    for w in words:
        h = heads(data, w, w.get("dy", 0))
        if h: add("overhead", f"\"{w['text']}\" lies over {h[0]}'s head at {h[1]:.1f} s")
    # still stretches over 2 s at start and end
    def state(t):
        x, y, z = PM.camera(data, t)
        ppl = tuple((round(a), round(b)) for n in names if t < data["gone"].get(n, 999) for a, b in [world.pos(data["paths"][n], t)])
        card = round(min(1, max(0, (t - s["end"]["t"]) / 1.2)), 1)
        return (round(x), round(y), round(z, 2), ppl, tuple(w["text"] for w in words if w["t0"] <= t < w["t1"]), card)
    ts = [i / 10 for i in range(600)]; st = [state(t) for t in ts]
    first = next((t for t, a in zip(ts, st) if a[:4] != st[0][:4] or a[5] != st[0][5]), 60)
    last = 0
    for i in range(1, 600):
        if st[i] != st[i - 1]: last = ts[i]
    if first > 2: add("still", f"nothing moves from 0 to {first} s")
    if 60 - last > 2: add("still", f"nothing changes from {last} to 60 s")
    # the same sentence twice (lines and cards)
    cards = [(f"{s['eject']['who']} was not the impostor", s["eject"]["t"], s["eject"]["t"] + 4), (f"{imp} was the impostor", s["end"]["t"], 60), ("impostor wins", s["end"]["t"], 60)]
    for w in words:
        for c, a, b in cards:
            n = norm(w["text"]).replace("the impostor wins", "impostor wins")
            if norm(c) in n and w["t0"] < b and w["t1"] > a: add("twice", f"line \"{w['text']}\" and the card say the same")
    for i, a in enumerate(words):
        if any(norm(a["text"]) == norm(b["text"]) for b in words[i + 1:]): add("twice", f"line \"{a['text']}\" comes twice")
    # tiny figures: whole-map shots longer than 1.5 s
    run_ = None
    for t in ts + [60]:
        meeting = s["meeting"]["t"] <= t < s["eject"]["t"] + 4
        tiny = t < 60 and not meeting and t < s["end"]["t"] and PM.camera(data, t)[2] * FIG < 90
        if tiny and run_ is None: run_ = t
        if not tiny and run_ is not None:
            if t - run_ > 1.5: add("tiny", f"figures under 90 px from {run_} to {t} s")
            run_ = None
    if dark_png and os.path.exists(dark_png):
        from PIL import Image, ImageStat
        luma = ImageStat.Stat(Image.open(dark_png).convert("L")).mean[0]
        out["_dark_brightness"] = round(luma, 1)
        if luma < 25: add("dark", f"the dark part is {luma:.0f} of 255 bright: rooms vanish")
    return out

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    r = run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(json.dumps(r, indent=1))
