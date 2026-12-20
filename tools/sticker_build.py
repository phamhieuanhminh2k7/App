# Builds the sticker library of the skill among_us_short with the app's own find-and-fetch (engine/finder.py): every emoji and object of
# tools/sticker_spec.py, then the game's own pictures and a few caption stickers. Free: no model is called. Written to the log as it goes.
#   SKILLS_HOME=D:/Claude/App/skills python tools/sticker_build.py [emoji|objects|game|captions]...
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import resources as R, finder, sticker_spec as S
SKILL = "among_us_short"
LOG = os.path.join(APP, "cache", "sticker_build.log")
def say(x):
    with open(LOG, "a", encoding="utf-8") as f: f.write(x + "\n")
    print(x, flush=True)
def have(): return {(x.get("source") or {}).get("title") for x in R.items("skill", SKILL)}
def emoji():
    done = have()
    for feeling, names in S.EMOJI.items():
        for q in dict.fromkeys(names):
            if q in done or q + " (animated)" in done: continue
            t = time.time()
            try: r = finder.fetch(q, "picture", 2, skill=SKILL, tags=["emoji", feeling, q], model=None, sources=["emoji"], describe=False, option="public")
            except Exception as e: say(f"ERR {q}: {type(e).__name__}: {e}"); continue
            say(f"{feeling:14} {q:45} got {[g['id'] for g in r['got']]} {r['problems'][:1]} {r['refused'][:1]} {time.time()-t:.1f}s")
def objects():
    tagged = {t for x in R.items("skill", SKILL, "picture", ["object"]) for t in x.get("tags") or []}
    for q, feeling in S.OBJECTS:
        t = time.time()
        if R.slug(q) in tagged: continue
        try: r = finder.fetch(f"{q} png sticker", "picture", 2, skill=SKILL, tags=["object", feeling, q], model=None, sources=["openverse", "commons"], ext="png", describe=False, option="public")
        except Exception as e: say(f"ERR {q}: {type(e).__name__}: {e}"); continue
        say(f"object {q:25} got {[g['id'] for g in r['got']]} {r['problems'][:1]} {r['refused'][:1]} {time.time()-t:.1f}s")
RES = "D:/Claude/Among us (2)/resources"
def game():
    """the game's own art the owner already has (read only; a copy is filed). Not looked at yet: the cards decide what is kept"""
    done = have(); n = 0
    files = [os.path.join(RES, "influencer", "pictures", f) for f in sorted(os.listdir(os.path.join(RES, "influencer", "pictures"))) if f.endswith(".png")]
    files += [os.path.join(RES, "characters", f) for f in ("Lime.png", "Green.png", "Red.png", "gh_se_ejected.png", "gh_se_idle.png", "gh_hand.png", "gh_yes_crewLeft.png", "gh_yes_crewRight.png", "crewmate_run.webp")]
    files += [os.path.join(RES, "shapeshift", f) for f in ("egg animation.gif", "shapeshift.gif", "transform in game.gif", "role icon.png", "egg.png")]
    for f in files:
        title = "game: " + os.path.splitext(os.path.basename(f))[0]
        if title in done or not os.path.isfile(f): continue
        try:
            out = finder.cut(f, "picture", os.path.join(finder.TMP, "g_" + str(n))) if (os.makedirs(finder.TMP, exist_ok=True) or True) else None
            e = R.file_in("skill", SKILL, out, "picture", tags=["game", "among us"], for_="the game's own art", source={"site": "owner's own resources (Among Us art)", "title": title, "page": f.replace("\\", "/")},
                          licence="the game's own art, the owner's own copy (not posted by the app)", description=title, facts={}); n += 1; say(f"game {title} -> {e['id']}")
        except Exception as ex: say(f"ERR {title}: {type(ex).__name__}: {ex}")
CAPTIONS = [("SUS", "suspicion"), ("?!", "shock"), ("CAUGHT", "alert"), ("LIAR", "lying"), ("BRUH", "tired"), ("...", "tired"), ("WAIT WHAT", "shock"), ("NO WAY", "shock"), ("LOL", "laughing"),
            ("OOF", "crying"), ("CAP", "lying"), ("BIG BRAIN", "idea"), ("PLOT TWIST", "alert"), ("GG", "victory"), ("RIP", "dead"), ("TRUST ME", "lying"), ("OH NO", "fear"), ("EZ", "victory")]
def captions():
    """caption stickers (meme style: white capitals with a black edge, see-through) drawn here with the picture library: they carry the words the narrator would not say"""
    from PIL import Image, ImageDraw, ImageFont
    done = have(); os.makedirs(finder.TMP, exist_ok=True)
    for text, feeling in CAPTIONS:
        title = "caption: " + text
        if title in done: continue
        font = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", 150); im = Image.new("RGBA", (640, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        w = d.textlength(text, font=font); size = 150 if w < 600 else int(150 * 600 / w); font = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", size)
        d.text((320, 130), text, font=font, fill=(255, 255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0, 255))
        p = os.path.join(finder.TMP, "cap.png"); im.save(p)
        e = R.file_in("skill", SKILL, p, "picture", tags=["caption", feeling, text.lower()], for_="a meme caption", source={"site": "drawn by tools/sticker_build.py (Pillow, Impact font)", "title": title},
                      licence="made by the app, free", description=f"caption {text}", facts={"width": 640, "height": 260}); say(f"caption {text} -> {e['id']}")
if __name__ == "__main__":
    for step in sys.argv[1:] or ["emoji", "objects"]: globals()[step]()
