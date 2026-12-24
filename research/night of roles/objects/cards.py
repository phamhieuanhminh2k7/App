# Puts the drawn objects into the app's resource database: files, small stills, cards. Run again after a redraw.   python cards.py
import os, sys, json, shutil
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); RES = os.path.join(APP, "resources")
# name: (id, what, looks, search words, mood, fits, not for, extra)
C = {
 "standing-man": ("grey-man-standing", "a grey clay man who stands, full figure", "Smooth grey clay doll of a man, short hair, shirt with collar and buttons, trousers, shoes, arms at the sides, no eyes or mouth.", ["individual", "one person", "founder", "owner", "employee", "figure", "3d"], ["calm", "serious"], "one person said on a light page: an individual, a founder, a customer", "a known person, a face, acting or walking"),
 "standing-woman": ("grey-woman-standing", "a grey clay woman who stands, full figure", "Smooth grey clay doll of a woman, hair to the shoulders, dress with a flared skirt, arms at the sides, no eyes or mouth.", ["individual", "one person", "founder", "owner", "employee", "figure", "3d"], ["calm", "serious"], "one person said on a light page", "a known person, a face, acting or walking"),
 "group-of-three": ("grey-group-of-three", "three grey clay people who stand together", "One woman and two men as smooth grey clay dolls, side by side, one a little in front.", ["team", "partners", "three", "cofounders", "staff", "people", "3d"], ["calm"], "a small team, partners, a family business", "a large number of people"),
 "crowd": ("grey-crowd", "a grey clay crowd of many people", "About twenty-six small grey clay men and women standing loosely in an oval, seen a little from above.", ["audience", "public", "customers", "followers", "market", "people", "many", "3d"], ["busy"], "an audience, customers, followers, everybody", "an orderly army; counting exact people"),
 "army-in-rows": ("grey-army-in-rows", "an army of grey clay people in straight rows", "Forty-eight equal small grey figures in six rows of eight, seen from above and in front.", ["workforce", "troops", "staff", "scale", "hundreds", "agents", "many", "3d"], ["strict", "big"], "a large workforce, scale, many equal helpers", "a mixed audience"),
 "infinity-of-people": ("grey-infinity-of-people", "an infinity sign made of grey clay people", "Small grey figures standing on the line of a lying figure eight, seen from above.", ["forever", "endless", "unlimited", "loop", "symbol", "3d"], ["big"], "without end, unlimited, again and again", "a small size on screen: the figures become dots"),
 "office-tower": ("grey-office-tower", "a grey clay office tower", "Tall grey tower of many floors with dark window bands and white frames, a mast on the roof, on a plinth.", ["company", "corporation", "empire", "business", "headquarters", "skyscraper", "3d"], ["serious", "big"], "a large company, an empire, headquarters", "a home; a real known building"),
 "pile-of-paper": ("grey-pile-of-paper", "a tall pile of paper, grey and white", "A high uneven stack of white and grey sheets, the top one with grey lines of writing.", ["paperwork", "documents", "bureaucracy", "workload", "files", "stack", "3d"], ["heavy"], "too much paperwork, much work, documents", "a single page; readable text"),
 "name-badge": ("grey-name-badge", "a name badge on a lanyard with an empty field for a name", "White card with a grey head-and-shoulders sign, a blue line under it and an empty white field, hanging from a grey strap.", ["role", "title", "identity", "id card", "pass", "position", "3d"], ["neutral"], "a role or title: put the word into the empty field", "a real person's pass"),
 "phone-blank-screen": ("grey-phone-blank-screen", "a grey clay phone with an empty screen for a video", "Upright grey smartphone with a plain light screen and a small dark slot on top, no logo.", ["smartphone", "mobile", "content", "app", "video", "mockup", "3d"], ["neutral"], "content, an app, a video inside a phone", "a brand's phone"),
 "desk-with-computer": ("grey-desk-with-computer", "a grey clay desk with a computer and a chair", "White desk with a monitor with an empty screen, keyboard, mouse, mug and a drawer box; a grey office chair pulled out at the right.", ["work", "workplace", "office", "job", "monitor", "workstation", "3d"], ["calm"], "work, an office job, a solo workplace", "a person at the desk (nobody sits there)"),
 "coin-stacks": ("grey-coin-stacks", "stacks of grey coins", "Three stacks of plain grey coins of different height and one coin lying in front.", ["money", "revenue", "profit", "savings", "cost", "capital", "3d"], ["neutral"], "money, revenue, savings, growth", "a real currency; a counted amount"),
 "light-bulb": ("grey-light-bulb", "a white clay light bulb with rays", "A large white bulb with a grooved grey screw base and five short grey rays around it, floating over its shadow.", ["idea", "insight", "solution", "lamp", "inspiration", "3d"], ["bright"], "an idea, an insight", "a lamp that lights a room"),
}
FACES = {"front": "almost straight at the viewer, a little to the left", "turned": "three quarters, turned to the right"}
def main():
    for d in ("files/objects", "pictures"): os.makedirs(os.path.join(RES, d), exist_ok=True)
    cards = []
    for name, (i, what, looks, words, mood, fits, notfor) in C.items():
        info = {}; files = []
        for a, out in (("front", i), ("turned", i + "-turned")):
            src = os.path.join(HERE, "out", f"{name}--{a}")
            im = Image.open(src + ".png"); assert im.mode == "RGBA" and im.getpixel((0, 0))[3] == 0, src
            shutil.copyfile(src + ".png", os.path.join(RES, "files", "objects", out + ".png")); files.append(out + ".png")
            d = json.load(open(src + ".json", encoding="utf-8"))
            info[a] = {"file": out + ".png", "picture": [d["W"], d["H"]], "stands": d["stands"], "object": d["object"], "faces": FACES[a], **({"corners": d["marks"]} if d["marks"] else {})}
        with open(os.path.join(RES, "files", "objects", i + ".json"), "w", encoding="utf-8", newline="\n") as h: json.dump(info, h, indent=1)
        still = Image.new("RGB", (720, 400), (223, 223, 225))
        for k, f in enumerate(files):
            im = Image.open(os.path.join(RES, "files", "objects", f)); im.thumbnail((350, 390), Image.LANCZOS); still.paste(im, (5 + k * 360 + (350 - im.width) // 2, (400 - im.height) // 2), im)
        still.save(os.path.join(RES, "pictures", i + ".jpg"), quality=82)
        F = info["front"]; marks = "".join(f" It has an empty {k}: its four corners stand in {i}.json, lay the video or the words there." for k in F.get("corners", {}))
        cards.append({"id": i, "section": "objects", "what": what, "looks": looks, "mood": mood, "words": words, "fits": fits, "not_for": notfor,
          "use": {"kind": "file", "file": f"files/objects/{i}.png", "with": [f"files/objects/{i}-turned.png", f"files/objects/{i}.json"]},
          "size": {"place": f"see-through picture {F['picture'][0]} x {F['picture'][1]}, it stands at point {F['stands']} of it; {i}.png faces {FACES['front']}, {i}-turned.png {FACES['turned']}." + marks, "picture": F["picture"]},
          "restyle": "size, mirrored left to right, drawn again from another angle or with other numbers (floors, rows, people) by the app's object program",
          "picture": f"pictures/{i}.jpg", "bytes": sum(os.path.getsize(os.path.join(RES, "files", "objects", f)) for f in files),
          "rights": {"kind": "made here", "by": "the object program of this app (shapes written by Claude, drawn on this PC; no other people's file in it)", "when": "2026-12-24"}})
    with open(os.path.join(RES, "cards", "objects.json"), "w", encoding="utf-8", newline="\n") as h: json.dump(cards, h, indent=1, ensure_ascii=False)
    f = os.path.join(RES, "sections.json"); raw = open(f, encoding="utf-8").read()
    if '"objects"' not in raw:
        cut = raw.rstrip().rfind("}"); raw = raw[:cut].rstrip() + ',\n "objects": {\n  "what": "grey clay-like 3D objects on a see-through ground, for a light page",\n  "who": "animators, effects agents"\n }\n}\n'
        open(f, "w", encoding="utf-8", newline="\n").write(raw)
    print(len(cards), "cards")
if __name__ == "__main__": main()
