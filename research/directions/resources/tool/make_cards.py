# items_2d.py + items_more.py + what an agent wrote after looking at the stills (looked/*.json) -> resources/cards/<section>.json, resources/pictures/*.jpg, kits.json, sections.json
import os, sys, json, glob, re
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); sys.path.insert(0, HERE); W = "C:/Users/Quan/raw-work/resources/"; HOME = os.path.join(APP, "resources"); import items_2d as A, items_more as B
from PIL import Image
SECTIONS = {
 "characters": ["people, animals and living things that act", "animators"], "poses": ["what a drawn person does with the body, and faces with their moods", "animators"], "clothes": ["what a drawn person wears or holds", "animators"], "places": ["whole grounds for a picture, outdoors and indoors", "animators"],
 "things": ["single drawn objects and nature", "animators"], "effects": ["what the eye cannot see made visible: cut open, flowing, growing, hitting", "animators"], "marks": ["arrows, rings, crosses, labels, bubbles, counters drawn by hand", "animators, effects agents"], "stickers": ["things laid on filmed footage: price tags, lists, cut-outs", "effects agents"],
 "transitions": ["from one picture to the next", "animators, effects agents"], "looks": ["a whole look: colours, letters, lines, movement", "effects agents, map agents"], "maps": ["the ground of a map and what happens on it", "map agents"], "signs": ["small flat drawings for a map", "map agents"], "charts": ["numbers shown as pictures that move on a word", "chart agents"],
 "words": ["words that are themselves the picture", "word agents"], "fonts": ["letters as files", "every agent that writes in the picture"], "sounds": ["short sounds, measured, not listened to", "sound agents"], "music": ["music under a video", "sound agents"]}
KITS = {"2d": ("research/kinds by skill/animation 2d/kit", ["kit.js", "figures.js", "inside.js", "movement.js", "words.js", "worlds.js", "boxes.js", "film.mjs", "check.mjs"], "drawn in a browser without a window", ["Segoe UI", "Segoe Print"]), "map": ("research/kinds by skill/map story/tool", ["film.js", "map.mjs", "make.py", "world.json"], "drawn in a browser without a window", ["Segoe UI", "Georgia"]),
 "data": ("research/kinds by skill/data story/kit", ["kit.py", "bars.py", "lines.py", "units.py", "look.py", "story.py", "said.py", "subtitles.py", "check.py", "CARD.md"], "drawn by Python", ["Segoe UI", "Bahnschrift", "Sitka", "Cambria"]), "words": ("research/kinds by skill/words on screen/tool", ["kinetic.py", "paints.py", "CARD.md"], "drawn by Python", ["Impact", "Bahnschrift", "Georgia", "Segoe Print", "Courier New"]),
 "raw": ("research/raw to short/kit", ["core.py", "thing.py", "things.py", "things_ground.py", "things_more.py", "things_track.py", "lasting.py", "steps.py", "moves.py", "turns.py", "captions.py", "make.py", "looks/_base.json", "looks/raw.json", "looks/clean.json", "looks/playful.json", "looks/calm.json"], "drawn by Python; it also needs OpenCV and, to cut a person out, MediaPipe (43 MB, outside the app)", ["Segoe Print", "Comic Sans", "Segoe UI", "Arial Black", "Georgia", "Impact"])}
BY = {"characters": "the helper for figures", "poses": "the helper for figures", "clothes": "the helper for figures", "places": "the helper for worlds", "things": "the helper for worlds", "effects": "the helper for the unseen", "marks": "the helper for words and numbers", "transitions": "the helper for movement"}
RE = {("2d", "characters"): "colours of hair, skin and clothes or fur, height, mood; LOOK.ink and LOOK.line change the outline of the whole film", ("2d", "poses"): "works on every person and living thing; k says how far", ("2d", "clothes"): "the colour is the last number given", ("2d", "places"): "hour (0 to 24) and season (0 to 4) change light and colours; the room takes a wall colour", ("2d", "things"): "color, h, the moving part, a face or none; LOOK.line for a thicker or thinner outline",
 ("2d", "effects"): "colours, size, number of parts", ("2d", "marks"): "color, w (thickness), size", ("2d", "transitions"): "direction and seconds", ("map", "maps"): "color, width, and the style of the whole map: paper, night or atlas", ("map", "signs"): "color, size", ("map", "charts"): "colours, place", ("map", "looks"): "a style is taken as a whole", ("data", "charts"): "the paper (night, black, slate, cream, ice); colours of the hero in the kit's look.py",
 ("words", "words"): "font, five named colours, capital or small letters, size", ("raw", "stickers"): "one row, drawn anew in the person's own look: torn paper, dark glass, sticker with a rim, or bare letters; colours and letters from the look", ("raw", "marks"): "one row, drawn anew in the person's own look: marker, exact line, sticker, hairline", ("raw", "transitions"): "frames (how long); colours from the look", ("raw", "looks"): "every single setting can be changed for one person (\"adjust\")"}
def cards():
    L = {}
    for f in glob.glob(os.path.join(HERE, "looked", "*.json")): L.update({x["id"]: x for x in json.load(open(f, encoding="utf-8"))})
    out = {s: [] for s in SECTIONS}; lost = []
    for r in A.R + B.R:
        if r["section"] == "none": continue
        k = r.get("kit", "2d"); png = f"{W}{k}/{r['id']}.png"; x = L.get(r["id"])
        if not x or not os.path.isfile(png): lost.append(r["id"] + ("" if x else " (not looked at)") + ("" if os.path.isfile(png) else " (no still)")); continue
        if x.get("refuse"): lost.append(f"{r['id']} REFUSED BY ITS LOOKER: {x['refuse']}"); continue
        jpg = f"pictures/{r['id']}.jpg"; Image.open(png).convert("RGB").resize((270, 480), Image.LANCZOS).save(os.path.join(HOME, jpg), quality=80, optimize=True); call = re.sub(r"^~(\w+) ", "", r["call"]).replace('"file": "@cup"', '"file": "<your picture>"')
        what = "a person " + r["name"] if r["section"] == "poses" and r["group"] == "gestures" and not r["name"].startswith("a ") else r["name"]
        c = {"id": r["id"], "section": r["section"], "what": what, "looks": x["looks"], "mood": x["mood"], "words": x["words"], "fits": x["fits"], "not_for": x["not_for"], "use": {"kind": "call" if k == "2d" else "row", "kit": k, "call": call}, "size": {"place": x["place"], "picture": [1080, 1920]}, "restyle": RE[(k, r["section"])],
             "picture": jpg, "bytes": os.path.getsize(os.path.join(HOME, jpg)), "rights": {"kind": "made here", "by": f"{BY.get(r['section'], 'a helper')} of the {dict(map='map story', data='data story', words='words on screen', raw='raw footage').get(k, '2D explainer')} kit (Claude, for this app)", "when": "2026-12-24" if k == "raw" else "2026-12-23"}}
        if k == "map": c["rights"]["note"] = "the land's shapes are Natural Earth, public domain (card country-shapes)"
        out[r["section"]].append(c)
    return out, lost
if __name__ == "__main__":
    os.makedirs(HOME + "/cards", exist_ok=True); D = lambda f, d: open(os.path.join(HOME, f), "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=1) + "\n"); out, lost = cards()
    D("sections.json", {k: {"what": a, "who": b} for k, (a, b) in SECTIONS.items()}); D("kits.json", {k: {"folder": f, "files": F, "how": h, "letters of Windows it draws with": z, "bytes": sum(os.path.getsize(os.path.join(APP, f, x)) for x in F)} for k, (f, F, h, z) in KITS.items()})
    for s, C in out.items():
        f = os.path.join(HERE, "files", s + ".json"); C += json.load(open(f, encoding="utf-8")) if os.path.isfile(f) else []
        if C: D(f"cards/{s}.json", C)
    print({s: len(C) for s, C in out.items()}, sum(map(len, out.values()))); print("NOT ENTERED:", lost)
