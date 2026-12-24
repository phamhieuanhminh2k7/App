# Puts the second set into the app's resource database (section objects): files, small stills, cards. Run again after a redraw.   python cards.py
import os, sys, json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); RES = os.path.join(APP, "resources")
SECOND = "2026-12-24 by a second agent that opened the pages (Haiku, not the finder)"
def made(what="shapes written by Claude, drawn on this PC with Blender; no other people's file in it"):
    return {"kind": "made here", "by": "the object program of this app (" + what + ")", "when": "2026-12-24"}
def people(): return {"kind": "CC0", "by": "MakeHuman system assets (author named there: makehuman_system); posed, turned grey and drawn by this app", "page": "https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html",
                      "words": "CC0; 'All core assets are shared under Creative Commons, CC0.' (static.makehumancommunity.org/about/license.html)", "got": "2026-12-24", "checked": SECOND}
def haven(a, by): return {"kind": "CC0", "by": by + " (Poly Haven); turned grey and drawn by this app", "page": "https://polyhaven.com/a/" + a, "words": "CC0; 'Our assets are all licensed as CC0' (polyhaven.com/license)", "got": "2026-12-24", "checked": SECOND}
EARTH = {"kind": "public domain", "by": "land shapes: Natural Earth; the globe itself made by this app", "page": "https://www.naturalearthdata.com/about/terms-of-use/", "words": "All versions of Natural Earth raster + vector map data found on this website are in the public domain.", "got": "2026-12-24", "checked": SECOND}
# name: (what, looks, search words, mood, fits, not for, rights)
C = {
 "man": ("a grey clay man in a suit and tie, with a face", "Sculpted man, short hair, eyes and mouth, jacket, shirt, striped tie, trousers, shoes; stands with arms down.", ["individual", "one person", "businessman", "founder", "boss", "figure", "3d"], ["serious"], "one person said on a light page: a founder, a boss, a customer", "a known person; small on screen the face is lost", people()),
 "woman": ("a grey clay woman in a blouse and skirt, with a face", "Sculpted woman, short hair, face, striped blouse, knee skirt, shoes; stands with arms down.", ["individual", "one person", "businesswoman", "founder", "manager", "figure", "3d"], ["serious"], "one woman said on a light page", "a known person", people()),
 "man-casual": ("a grey clay man in casual clothes, with a face", "Sculpted young man, short hair, striped shirt, jeans, shoes.", ["person", "guy", "customer", "creator", "user", "figure", "3d"], ["calm"], "an ordinary man, a user, a customer", "a formal business person", people()),
 "woman-casual": ("a grey clay young woman in sportswear, with a face", "Sculpted young woman, ponytail, short sport top, leggings, shoes.", ["person", "girl", "customer", "creator", "user", "figure", "3d"], ["calm"], "a young woman, a user, a creator", "a formal business person", people()),
 "man-older": ("a grey clay older man in work clothes", "Sculpted older man, very short hair, work overall, boots.", ["worker", "expert", "craftsman", "mechanic", "father", "figure", "3d"], ["serious"], "a worker, a craftsman, an older expert", "a child or a young person", people()),
 "group-of-three": ("three grey clay people with faces and clothes who stand together", "A woman and two men side by side, each dressed differently.", ["team", "partners", "three", "cofounders", "staff", "people", "3d"], ["calm"], "a small team, partners", "a large number of people", people()),
 "crowd": ("a loose crowd of grey clay people", "About thirty-four dressed men and women standing loosely in an oval, seen a little from above.", ["audience", "public", "customers", "followers", "market", "people", "many", "3d"], ["busy"], "an audience, customers, everybody", "counting exact people", people()),
 "army-in-rows": ("an army of grey clay people in straight rows", "Forty-eight equal men in suits in six rows of eight, seen from above.", ["workforce", "troops", "staff", "scale", "hundreds", "agents", "many", "3d"], ["strict", "big"], "a large workforce, many equal helpers", "a mixed audience", people()),
 "infinity-of-people": ("an infinity sign made of grey clay people", "Small dressed figures standing on the line of a lying figure eight, seen from above.", ["forever", "endless", "unlimited", "loop", "symbol", "3d"], ["big"], "without end, unlimited", "a small size on screen: the figures become dots", people()),
 "office-tower": ("a tall grey clay office tower", "Slim tower of many floors with a white window grid, plant and mast on the roof, a small blue light on the mast.", ["company", "corporation", "empire", "business", "headquarters", "skyscraper", "building", "3d"], ["big"], "a large company, an empire", "a home; a real known building", made()),
 "house": ("a small grey clay house", "House with a tiled pitched roof, chimney, door and windows.", ["home", "family", "property", "real estate", "building", "3d"], ["warm"], "a home, a property", "a company building", made()),
 "door": ("a grey clay door that stands open", "A panelled door in a frame on a step, standing partly open, dark behind.", ["opportunity", "chance", "entrance", "start", "access", "exit", "3d"], ["neutral"], "an opportunity, a way in", "a whole room", made()),
 "pile-of-paper": ("a pile of grey and white paper", "A leaning stack of sheets, the top one with lines of writing, three loose sheets beside it.", ["paperwork", "documents", "bureaucracy", "workload", "files", "stack", "3d"], ["heavy"], "too much paperwork", "readable text", made()),
 "desk-with-computer": ("a grey clay office desk with a computer", "Metal desk with drawers, monitor with an empty screen, keyboard, mouse, mug and papers.", ["work", "workplace", "office", "job", "monitor", "workstation", "3d"], ["calm"], "work, an office job; a picture can be put on the screen", "a person at the desk (nobody sits there)", haven("metal_office_desk", "desk model by Ulan Cabanilla")),
 "phone": ("a grey clay phone with an empty screen", "Upright smartphone with rounded corners, a light empty screen and a dark slot on top, no logo.", ["smartphone", "mobile", "content", "app", "video", "mockup", "3d"], ["neutral"], "content, an app; a picture can be put on the screen", "a brand's phone", made()),
 "name-badge": ("a grey clay name badge on a strap", "White card with a head-and-shoulders sign, a blue line and two bars, on a clip and strap.", ["role", "title", "identity", "id card", "pass", "3d"], ["neutral"], "a role or a title: ask for it with a name and role", "a real person's pass", made("shapes by Claude; letters: Anton, OFL 1.1")),
 "coins": ("stacks of grey clay coins", "Three stacks of coins of different height and one in front.", ["money", "revenue", "profit", "savings", "cost", "capital", "3d"], ["neutral"], "money, revenue, growth", "a real currency", made()),
 "light-bulb": ("a grey clay light bulb with rays", "A round bulb with its screw base standing upright, short rays around it.", ["idea", "insight", "solution", "lamp", "inspiration", "3d"], ["bright"], "an idea", "a lamp that lights a room", haven("lightbulb_01", "bulb model by Josh Dean")),
 "rocket": ("a grey clay rocket taking off, with a blue band", "Rounded rocket with three fins, a round window, a blue band under the nose, standing on round puffs of smoke.", ["launch", "startup", "growth", "space", "start", "fast", "3d"], ["bright"], "a launch, a start, fast growth", "a real spacecraft", made()),
 "trophy": ("a grey clay trophy cup with a blue star", "Two-handled cup on a two-step base with a blank plate and a blue star.", ["win", "winner", "award", "best", "prize", "success", "champion", "3d"], ["bright"], "winning, the best", "a real award", made()),
 "brain": ("a grey clay brain", "Two folded halves with deep grooves, small back part and stem.", ["mind", "think", "intelligence", "smart", "ai", "knowledge", "3d"], ["neutral"], "thinking, intelligence", "a medical diagram: the anatomy is not exact", made()),
 "globe": ("a grey clay globe on a stand", "Desk globe with light land on a darker sea, a half ring and a round foot.", ["world", "earth", "global", "international", "country", "travel", "3d"], ["big"], "the whole world, global", "showing borders or one country exactly", EARTH),
 "magnifying-glass": ("a grey clay magnifying glass", "A hand lens with a handle, lying, seen from above.", ["search", "find", "inspect", "research", "detective", "look closer", "3d"], ["curious"], "searching, looking closely", "reading through the glass", haven("magnifying_glass_01", "model by Nazar Borodavka")),
 "megaphone": ("a grey clay megaphone", "Hand megaphone with a grip, seen from the side.", ["announce", "marketing", "shout", "news", "promotion", "message", "3d"], ["loud"], "an announcement, marketing", "a sound", haven("Megaphone_01", "model by Ethan Simon-Law")),
 "alarm-clock": ("a grey clay alarm clock with two bells", "Round clock with numbers, hands and two bells on top.", ["time", "deadline", "morning", "clock", "hours", "late", "3d"], ["urgent"], "time, a deadline", "showing an exact hour", haven("alarm_clock_01", "model by James Ray Cock, rig by Yann Kervran")),
 "ladder": ("a grey clay step ladder", "Wooden step ladder standing open.", ["steps", "climb", "career", "growth", "level", "3d"], ["neutral"], "climbing, steps, a career", "a person on the ladder", haven("wooden_ladder", "model by Miroslav Turura")),
 "books": ("a row of grey clay books", "A set of thick bound books standing side by side.", ["knowledge", "learn", "study", "education", "library", "course", "3d"], ["calm"], "knowledge, learning", "one open book; readable titles", haven("book_encyclopedia_set_01", "model by John Malcolm")),
}
FACES = {"front": "almost straight at the viewer", "turned": "three quarters, turned to the right"}
def main():
    for d in ("files/objects", "pictures"): os.makedirs(os.path.join(RES, d), exist_ok=True)
    cards = []; total = 0
    for name, (what, looks, words, mood, fits, notfor, rights) in C.items():
        i = "clay-" + name; info = {}; files = []
        for a, out in (("front", i), ("turned", i + "-turned")):
            src = os.path.join(HERE, "out", f"{name}--{a}"); im = Image.open(src + ".png"); assert im.mode == "RGBA" and im.getpixel((0, 0))[3] == 0, src
            im.save(os.path.join(RES, "files", "objects", out + ".png"), optimize=True); files.append(out + ".png")
            d = json.load(open(src + ".json", encoding="utf-8"))
            info[a] = {"file": out + ".png", "picture": [d["W"], d["H"]], "stands": d["stands"], "object": d["object"], "faces": FACES[a], **({"corners": d["marks"]} if d["marks"] else {})}
        with open(os.path.join(RES, "files", "objects", i + ".json"), "w", encoding="utf-8", newline="\n") as h: json.dump(info, h, indent=1)
        still = Image.new("RGB", (720, 400), (223, 223, 225))
        for k, f in enumerate(files):
            im = Image.open(os.path.join(RES, "files", "objects", f)); im.thumbnail((350, 390), Image.LANCZOS); still.paste(im, (5 + k * 360 + (350 - im.width) // 2, (400 - im.height) // 2), im)
        still.save(os.path.join(RES, "pictures", i + ".jpg"), quality=82)
        F = info["front"]; marks = "".join(f" It has an empty {k}: its four corners stand in {i}.json." for k in F.get("corners", {}))
        size = sum(os.path.getsize(os.path.join(RES, "files", "objects", f)) for f in files); total += size + os.path.getsize(os.path.join(RES, "pictures", i + ".jpg"))
        cards.append({"id": i, "section": "objects", "what": what, "looks": looks, "mood": mood, "words": words, "fits": fits, "not_for": notfor,
            "use": {"kind": "file", "file": f"files/objects/{i}.png", "with": [f"files/objects/{i}-turned.png", f"files/objects/{i}.json"]},
            "size": {"place": f"see-through picture {F['picture'][0]} x {F['picture'][1]}, it stands at point {F['stands']} of it; {i}.png faces {FACES['front']}, {i}-turned.png {FACES['turned']}." + marks, "picture": F["picture"]},
            "restyle": "size, mirrored; another angle or other numbers (rows, floors, pose, a picture on the screen) by asking research/night of roles/objects 2/ask.py",
            "picture": f"pictures/{i}.jpg", "bytes": size, "rights": rights})
    f = os.path.join(RES, "cards", "objects.json"); old = [c for c in json.load(open(f, encoding="utf-8")) if not c["id"].startswith("clay-")]
    with open(f, "w", encoding="utf-8", newline="\n") as h: json.dump(old + cards, h, indent=1, ensure_ascii=False)
    print(len(cards), "cards,", round(total / 1e6, 1), "MB")
if __name__ == "__main__": main()
