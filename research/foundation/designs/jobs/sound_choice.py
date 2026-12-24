"""Music and sounds for a 45 second story, chosen from the app's own shelf (resources/cards). Nothing is played or made here."""
import json, re
ID = "sound_choice"; TITLE = "music and sounds for a story of 45 seconds, from the app's shelf"
PROPERTIES = {"new": "chosen", "shared": True, "check": "part", "reading": "short"}
PREDICT = {"design": "form", "why": "Haiku matches cards to moments well; the faults will be in the sums (level of the card plus gain, a sound's end before the next, "
           "dips that cover their sound), and code can work all of them out from the pick alone. Side by side should lose: the pieces share one time line."}
_card = lambda f: json.load(open(f"resources/cards/{f}.json", encoding="utf-8"))
def _read(f):
    out = {}
    for c in _card(f):
        s = re.search(r"asts ([\d.]+) s", c["looks"]); d = re.search(r"average (-?[\d.]+) dB", c["looks"])
        if s and d: out[c["id"]] = {"what": c["what"], "sec": float(s[1]), "db": float(d[1]), "fits": c["fits"], "not": c["not_for"], "mood": c["mood"], "pace": (re.search(r"minute \((\w+)", c["looks"]) or [0, ""])[1]}
    return out
MUSIC, SOUNDS = _read("music"), _read("sounds"); END = 45.0
# id, from, to, words, the word a sound belongs on, its second, moods
M = [("m1", 0.0, 3.0, "In the winter of 1911, a small bakery had one coin left.", "coin", 2.2, "sad, serious"),
     ("m2", 3.0, 6.4, "Every night the baker sat by the fire and counted it again.", "fire", 4.6, "sad, serious, night"),
     ("m3", 6.4, 9.4, "Then a page came from the landlord: pay by morning.", "page", 7.0, "tense, serious, night"),
     ("m4", 9.4, 12.6, "The clock ran. He had eight hours.", "clock", 9.7, "tense, serious, night"),
     ("m5", 12.6, 16.0, "Outside, a storm came down on the roof.", "storm", 13.4, "tense, serious, night"),
     ("m6", 16.0, 19.0, "He shut the door of the shop. For good, he thought.", "shut", 16.3, "sad, serious, night"),
     ("m7", 19.0, 23.0, "And then he sat in the dark, and said nothing.", "nothing", 21.4, "THE QUIET MOMENT, sad, night"),
     ("m8", 23.0, 25.8, "At four in the morning, somebody knocked.", "knocked", 24.9, "THE TURN, night"),
     ("m9", 25.8, 28.8, "It was the whole street, forty people, all talking.", "talking", 27.9, "glad"),
     ("m10", 28.8, 32.2, "They had thrown all their coins into one tin box.", "coins", 30.2, "glad"),
     ("m11", 32.2, 35.4, "He wrote every single name on the wall.", "wrote", 32.5, "glad"),
     ("m12", 35.4, 38.4, "By six, the oven was hot again.", "hot", 37.0, "glad"),
     ("m13", 38.4, 41.4, "The sun came up over a street that smelled of bread.", "sun", 38.8, "glad, day"),
     ("m14", 41.4, 45.0, "That bakery is still open. The first coin hangs above the door.", "open", 42.7, "glad, day")]
MOM = {m[0]: m for m in M}; QUIET, TURN = (19.0, 23.0), 23.0
OK = {"m1": ({"sound-coin-single"}, "one coin"), "m5": ({"sound-rain", "sound-thunder", "sound-wind"}, "a storm, its rain or its wind"), "m8": ({"sound-door-knock"}, "a knock on the door"),
      "m10": ({"sound-coins-moneybox", "sound-coins-floor", "sound-coins-bag"}, "many coins"), "m11": ({"sound-pencil-writing", "sound-pen-felt"}, "somebody writing")}
NOTFOR = {"sad": ["a sad moment", "a sad story", "grief", "bad news", "a heavy loss", "a dark story"], "serious": ["a serious moment", "a serious subject", "a serious fact"], "tense": ["a tense moment", "a sad story", "bad news", "a dark story"],
          "night": ["night"], "glad": ["a cheerful scene", "a joyful scene", "a happy moment", "a celebration", "cheerful news", "a win", "a success", "a friendly video"], "day": ["a day scene", "a sunny scene"]}
DARK = "sad tense serious dark lonely uneasy dramatic melancholy mystery struggle".split(); LIGHT = "hopeful calm happy warm joyful peaceful cheerful gentle".split()
SND, MUS, GAIN = (-34.0, -20.0), (-40.0, -28.0), (-40.0, 26.0)
INPUT = """THE STORY (45 seconds, one narrator; his voice is already recorded, at about -16 dB on average):
moment | from - to in seconds | what he says | the word a sound belongs on, and its second | moods
""" + "\n".join(f"{i} | {a} - {b} | {t} | {w} {s} | {mo}" for i, a, b, t, w, s, mo in M) + """

THE SHELF, MUSIC: id | what it is: moods | seconds it lasts | average level in dB | pace | fits | not for
""" + "\n".join(f"{i} | {c['what']} | {c['sec']:g} | {c['db']:g} | {c['pace']} | {c['fits']} | {c['not']}" for i, c in MUSIC.items()) + """

THE SHELF, SOUNDS: id | what it is | seconds it lasts | average level in dB | fits | not for
""" + "\n".join(f"{i} | {c['what']} | {c['sec']:g} | {c['db']:g} | {c['fits']} | {c['not']}" for i, c in SOUNDS.items()) + """

HOW IT IS LAID: code cuts the empty beginning off every file, so what you place at a second is heard at that second. A sound is cut to the seconds you give it. Level heard = the card's average level + your gain."""
GOAL = ("Choose the music and the few sounds for this story and put them on its time line. GOOD means: one feels the worry in the first half, the silence of the quiet moment is really silent and hurts, "
        "the knock breaks it, and the second half is warm. A few sounds that belong to what is said, each exactly on its word; the voice stays the most important thing. No decoration: a moment without a sound is fine.")
RULES = [
    "Only ids from the shelf: music rows take music cards, sounds rows take sound cards. No card is used more than twice.",
    "Exactly two pieces of music, two different cards. The FIRST begins at 0 to 1 s, plays to at least 15 s and is over when the silence begins. The SECOND begins at the turn, 22.5 to 24.5 s, and ends at 43 to 45 s. A piece never plays longer than its card lasts.",
    "The first piece has at least one of these moods in its card: " + ", ".join(DARK) + ". The second at least one of: " + ", ".join(LIGHT) + ".",
    "Exactly one silence, inside the quiet moment (19 to 23 s), at least 2.5 s long. No music and no sound plays while it lasts, not even the end of a longer one.",
    "5 to 9 sounds. Each belongs to one moment and begins inside it, at most 0.5 s away from the second of the moment's word. No sound in m7.",
    "Five moments must have the sound of what is said: m1 (one coin), m5 (a storm), m8 (the knock), m10 (many coins), m11 (writing). The others only if it helps.",
    "Each sound plays 0.3 to 5 s, never longer than its card lasts, and is over at least 0.2 s before the next sound begins and before 45 s.",
    "Level heard (the card's average + gain): each sound -34 to -20 dB, each piece of music -40 to -28 dB. gain itself lies between -40 and +26.",
    "Never a card whose `not for` names a mood of the moment or of the half it plays in. The first half is sad, serious and tense, m2 to m8 are at night, m9 to m14 are glad, m13 and m14 by day. So `not for a sad story`, `a serious moment`, `grief`, `bad news` keeps a card out of the first half; `not for a cheerful scene`, `a win`, `a celebration`, `a joyful scene`, `a happy moment` out of the second.",
    "2 to 4 dips: places where the music goes down under a sound. Each names its sound, begins no later than 0.2 s after the sound does, lasts until the sound ends or at least 1 s of it, is at most 6 s long, lies where music plays, and takes 3 to 12 dB away.",
    "(eyes) The two pieces belong to one story: the second answers the first, it does not turn it into a joke.",
    "(eyes) Dips are where the sound matters most, and the loudest sounds are the ones the story turns on."]
FORM = """{"music": [{"id": "first" or "second", "card": id from the shelf, "from": second, "to": second, "gain": dB added to the card's level (usually below 0), "fade_in": seconds, 0 to 3, "fade_out": seconds, 0 to 3 (the fade lies inside from - to)}],
 "silence": [{"id": "silence", "from": second, "to": second}],
 "sounds": [{"id": short name of your own, "moment": "m1" to "m14", "card": id from the shelf, "at": second it begins, "seconds": how long it plays, "gain": dB added to the card's level}],
 "dips": [{"id": short name, "under": the id of a row in sounds, "from": second, "to": second, "by": dB the music goes down, 3 to 12}]}
All seconds are seconds of the video, with one decimal."""
EXAMPLE = json.dumps({"music": [{"id": "first", "card": "music-the-swamp", "from": 0, "to": 18.5, "gain": -13, "fade_in": 1, "fade_out": 1.5}, {"id": "second", "card": "music-sweet-sun", "from": 23, "to": 44.5, "gain": -22, "fade_in": 0.5, "fade_out": 2}],
    "silence": [{"id": "silence", "from": 19, "to": 22.4}],
    "sounds": [{"id": "steps", "moment": "m1", "card": "sound-footsteps-church", "at": 1.4, "seconds": 2.5, "gain": -8}, {"id": "squeak", "moment": "m3", "card": "sound-door-squeak", "at": 7.8, "seconds": 2, "gain": 1},
               {"id": "heart", "moment": "m5", "card": "sound-heartbeat", "at": 14, "seconds": 3, "gain": -9}, {"id": "switch", "moment": "m8", "card": "sound-bass-whoom", "at": 24, "seconds": 1.5, "gain": -8},
               {"id": "clap", "moment": "m13", "card": "sound-applause", "at": 39.5, "seconds": 3.5, "gain": 7}],
    "dips": [{"id": "d1", "under": "heart", "from": 13.8, "to": 17, "by": 5}, {"id": "d2", "under": "clap", "from": 39.3, "to": 43, "by": 6}]})
LAYERS = [{"name": "music and silence", "keys": ["music", "silence"], "order": "Set the silence in the quiet moment, then choose the two pieces of music, when they play and how loud."},
          {"name": "sounds", "keys": ["sounds"], "order": "Choose the 5 to 9 sounds, each on its word, how long it plays (over before the next one) and how loud."},
          {"name": "dips", "keys": ["dips"], "order": "Choose the 2 to 4 sounds that matter most and let the music go down under each."}]
STRONG = "sounds"
PIECES = [{"name": "music", "order": "Make only the rows of music and silence. Leave sounds and dips as empty lists: two others make them."},
          {"name": "sounds before the quiet", "order": "Make only the sounds for m1 to m6: 2 to 4 of them, all over before 19 s, and 1 or 2 dips under your own sounds (music plays from 0 to about 18.5 s). Leave music and silence as empty lists."},
          {"name": "sounds from the turn", "order": "Make only the sounds for m8 to m14: 3 to 5 of them, and 1 or 2 dips under your own sounds (music plays from about 23.5 to 44.5 s). Leave music and silence as empty lists."}]
def join(parts):
    out = {k: [] for k in ("music", "silence", "sounds", "dips")}
    for name, p in parts.items():
        names, p = {}, p if isinstance(p, dict) else {}
        for k in out:
            for r in p.get(k) if isinstance(p.get(k), list) else []:
                if not isinstance(r, dict): out[k].append(r); continue
                r = dict(r); old = str(r.get("id")); i = old
                while i in {str(x.get("id")) for x in out[k] if isinstance(x, dict)}: i += "_2"
                r["id"] = i
                if k == "sounds": names[old] = i
                if k == "dips": r["under"] = names.get(str(r.get("under")), r.get("under"))
                out[k].append(r)
    for k in ("sounds", "dips"): out[k].sort(key=lambda r: (_num(r.get("at", r.get("from"))) if isinstance(r, dict) else None) or 0)
    return out
def _num(v):
    if isinstance(v, bool): return None
    try: v = float(v)
    except (TypeError, ValueError): return None
    return v if abs(v) < 1e6 else None
def _clash(card, moods): return next((x.strip() for x in card["not"].split(",") for m in moods if x.strip() in NOTFOR.get(m, ())), None)
def _moods(m): return [x.strip() for x in MOM[m][6].split(",")]
def check(result):
    F = []
    def f(key, text, piece=None): F.append({"key": key, "text": text, **({"piece": piece} if piece else {})})
    if not isinstance(result, dict): return [{"key": "sounds", "text": "the result is no JSON object"}]
    def table(key, nums):
        v = result.get(key)
        if not isinstance(v, list): f(key, f"{key} is missing or no list"); return []
        out, ids = [], []
        for r in v:
            if not isinstance(r, dict) or not isinstance(r.get("id"), (str, int)): f(key, f"{key}: the row {str(r)[:50]} is no object with an id"); continue
            if str(r["id"]) in ids: f(key, f"{key}: the id {r['id']} is used twice")
            ids.append(str(r["id"])); n = {k: _num(r.get(k)) for k in nums}; miss = [k for k in nums if n[k] is None]
            if miss: f(key, f"{key} row {r['id']}: {', '.join(miss)} is no number"); continue
            out.append({**r, **n, "id": str(r["id"])})
        return out
    mus = sorted(table("music", ("from", "to", "gain", "fade_in", "fade_out")), key=lambda r: r["from"])
    sil = table("silence", ("from", "to")); snd = sorted(table("sounds", ("at", "seconds", "gain")), key=lambda r: r["at"]); dips = table("dips", ("from", "to", "by"))
    def level(key, r, card, lim):
        x = card["db"] + r["gain"]
        if not lim[0] - .3 <= x <= lim[1] + .3: f(key, f"{key} row {r['id']}: heard at {x:.1f} dB (card {card['db']:g} + gain {r['gain']:g}), allowed are {lim[0]:g} to {lim[1]:g}", pc(r) if key == "sounds" else None)
        elif not GAIN[0] <= r["gain"] <= GAIN[1]: f(key, f"{key} row {r['id']}: gain {r['gain']:g} lies outside {GAIN[0]:g} to {GAIN[1]:g}")
    def pc(r): return "sounds before the quiet" if r["at"] < 21 else "sounds from the turn"
    # music
    if len(mus) != 2: f("music", f"there are {len(mus)} pieces of music, there must be two")
    good = []
    for k, r in enumerate(mus[:2]):
        c = MUSIC.get(str(r.get("card")))
        if not c: f("music", f"music row {r['id']}: {r.get('card')} is no music card of the shelf"); continue
        good.append(str(r["card"])); level("music", r, c, MUS)
        if r["to"] - r["from"] > c["sec"] + .05 or r["to"] <= r["from"]: f("music", f"music row {r['id']} plays {r['to'] - r['from']:.1f} s, its card lasts {c['sec']:g} s")
        if not (0 <= r["fade_in"] <= 3 and 0 <= r["fade_out"] <= 3): f("music", f"music row {r['id']}: fades must be 0 to 3 s")
        x = _clash(c, ("sad", "serious", "tense") if k == 0 else ("glad",)); want = DARK if k == 0 else LIGHT
        if x: f("music", f"music row {r['id']}: {r['card']} is not for {x}, and this half of the story is that")
        elif not set(c["mood"]) & set(want): f("music", f"music row {r['id']}: {r['card']} ({', '.join(c['mood'])}) has none of the moods this half needs ({', '.join(want)})")
        if k == 0 and (not -.05 <= r["from"] <= 1.05 or r["to"] < 14.95): f("music", f"the first music plays {r['from']:g} to {r['to']:g} s, it must begin at 0 to 1 s and play to at least 15 s")
        if k == 1 and not 22.45 <= r["from"] <= 24.55: f("music", f"the music does not change at the turn: the second piece begins at {r['from']:g} s, allowed are 22.5 to 24.5")
        if k == 1 and not 42.95 <= r["to"] <= END + .05: f("music", f"the second music ends at {r['to']:g} s, allowed are 43 to 45")
    if len(good) == 2 and good[0] == good[1]: f("music", f"both pieces of music are {good[0]}, they must be two different cards")
    if len(mus) > 1 and mus[0]["to"] > mus[1]["from"]: f("music", "the two pieces of music play at the same time")
    # silence
    if len(sil) != 1: f("silence", f"there are {len(sil)} silences, there must be one")
    for q in sil[:1]:
        if q["from"] < QUIET[0] - .05 or q["to"] > QUIET[1] + .05 or q["to"] - q["from"] < 2.45: f("silence", f"the silence is {q['from']:g} to {q['to']:g} s; it must lie inside 19 to 23 s and last at least 2.5 s")
        for r in mus:
            if r["from"] < q["to"] - .05 and r["to"] > q["from"] + .05: f("music", f"music row {r['id']} ({r['from']:g} to {r['to']:g} s) plays into the silence ({q['from']:g} to {q['to']:g} s)")
        for r in snd:
            if r["at"] < q["to"] - .05 and r["at"] + r["seconds"] > q["from"] + .05: f("sounds", f"sound {r['id']} ({r['at']:g} to {r['at'] + r['seconds']:g} s) plays into the silence ({q['from']:g} to {q['to']:g} s)", pc(r))
    # sounds
    if not 5 <= len(snd) <= 9: f("sounds", f"there are {len(snd)} sounds, allowed are 5 to 9")
    for k, r in enumerate(snd):
        c, m = SOUNDS.get(str(r.get("card"))), MOM.get(str(r.get("moment")))
        if not c: f("sounds", f"sound {r['id']}: {r.get('card')} is no sound card of the shelf", pc(r))
        if not m: f("sounds", f"sound {r['id']}: there is no moment {r.get('moment')}", pc(r))
        if c:
            good.append(str(r["card"])); level("sounds", r, c, SND)
            if not .29 <= r["seconds"] <= min(5, c["sec"]) + .05: f("sounds", f"sound {r['id']} plays {r['seconds']:g} s, allowed are 0.3 to {min(5, c['sec']):g} (its card lasts {c['sec']:g} s)", pc(r))
        nxt = snd[k + 1] if k + 1 < len(snd) else None; e = r["at"] + r["seconds"]
        if nxt and e > nxt["at"] - .2 + .051: f("sounds", f"sound {r['id']} ends at {e:.1f} s, it must be over 0.2 s before {nxt['id']} begins at {nxt['at']:g} s", pc(r))
        if e > END + .05: f("sounds", f"sound {r['id']} ends at {e:.1f} s, after the end of the video", pc(r))
        if m:
            if m[0] == "m7": f("sounds", f"sound {r['id']} lies in m7, the quiet moment, where nothing may be heard", pc(r))
            if abs(r["at"] - m[5]) > .55 or not m[1] - .05 <= r["at"] <= m[2] + .05: f("sounds", f"sound {r['id']} begins at {r['at']:g} s, off its word: \"{m[4]}\" in {m[0]} is said at {m[5]:g} s (0.5 s allowed)", pc(r))
            x = c and _clash(c, _moods(m[0]))
            if x: f("sounds", f"sound {r['id']}: {r['card']} is not for {x}, and {m[0]} is that", pc(r))
    for m, (ids, what) in OK.items():
        if not any(r.get("moment") == m and r.get("card") in ids for r in snd): f("sounds", f"{m} has no sound of {what}, which is what is said there", "sounds before the quiet" if m in ("m1", "m5") else "sounds from the turn")
    for i in sorted({i for i in good if good.count(i) > 2}): f("sounds", f"{i} is used {good.count(i)} times, at most twice is allowed")
    # dips
    if not 2 <= len(dips) <= 4: f("dips", f"there are {len(dips)} dips, allowed are 2 to 4")
    by = {r["id"]: r for r in snd}
    for d in dips:
        s = by.get(str(d.get("under")))
        if not s: f("dips", f"dip {d['id']}: there is no sound {d.get('under')}"); continue
        if d["from"] > s["at"] + .25 or d["to"] < s["at"] + min(s["seconds"], 1) - .05 or d["to"] - d["from"] > 6.05: f("dips", f"dip {d['id']} ({d['from']:g} to {d['to']:g} s) does not cover its sound {s['id']} ({s['at']:g} to {s['at'] + s['seconds']:g} s) or is longer than 6 s")
        if not 3 <= d["by"] <= 12: f("dips", f"dip {d['id']} takes {d['by']:g} dB away, allowed are 3 to 12")
        if mus and not any(r["from"] <= s["at"] + .3 and r["to"] >= s["at"] for r in mus): f("dips", f"dip {d['id']}: no music plays at {s['at']:g} s")
    return F[:12]
CHOICE_FORM = """{"first_music": id of a music card, "second_music": id of a music card, "music_level": "low" | "middle" | "high",
 "sounds": [{"moment": "m1" to "m14", not m7, "card": id of a sound card, "level": "soft" | "middle" | "loud", "length": "short" | "long", "dip": true if the music goes down under it, else false}]}
One sound per moment, 5 to 9 in all, 2 to 4 of them with dip true. You write no seconds and no dB: code puts every sound on its word, ends it before the next one, works out all gains, the silence, the fades and the dips."""
CHOICE_EXAMPLE = json.dumps({"first_music": "music-the-swamp", "second_music": "music-sweet-sun", "music_level": "middle", "sounds": [
    {"moment": "m1", "card": "sound-footsteps-church", "level": "middle", "length": "long", "dip": False}, {"moment": "m3", "card": "sound-door-squeak", "level": "soft", "length": "short", "dip": False},
    {"moment": "m5", "card": "sound-heartbeat", "level": "middle", "length": "long", "dip": True}, {"moment": "m8", "card": "sound-bass-whoom", "level": "loud", "length": "short", "dip": False},
    {"moment": "m13", "card": "sound-applause", "level": "loud", "length": "long", "dip": True}]})
def build(choice):
    if not isinstance(choice, dict): raise ValueError("the choice is no JSON object")
    a, b = choice.get("first_music"), choice.get("second_music")
    for k, v in (("first_music", a), ("second_music", b)):
        if not isinstance(v, str) or v not in MUSIC: raise ValueError(f"{k}: {v} is no music card of the shelf")
    if a == b: raise ValueError("first_music and second_music must be two different cards")
    ml = {"low": -37, "middle": -34, "high": -30}; sl = {"soft": -31, "middle": -27, "loud": -22}
    if choice.get("music_level") not in ("low", "middle", "high"): raise ValueError("music_level must be low, middle or high")
    rows = choice.get("sounds"); seen = {}
    if not isinstance(rows, list): raise ValueError("sounds is missing or no list")
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("moment"), str) or r["moment"] not in MOM or r["moment"] == "m7": raise ValueError(f"the sound {str(r)[:70]} names no moment m1 to m14 (never m7)")
        if not isinstance(r.get("card"), str) or r["card"] not in SOUNDS: raise ValueError(f"{r['moment']}: {r.get('card')} is no sound card of the shelf")
        if r["moment"] in seen: raise ValueError(f"{r['moment']} has two sounds, only one is allowed")
        if r.get("level") not in ("soft", "middle", "loud") or r.get("length") not in ("short", "long"): raise ValueError(f"{r['moment']}: level must be soft, middle or loud, length short or long")
        seen[r["moment"]] = r
    if not 5 <= len(rows) <= 9: raise ValueError(f"there are {len(rows)} sounds, allowed are 5 to 9")
    if not 2 <= sum(r.get("dip") is True for r in rows) <= 4: raise ValueError("2 to 4 sounds must have dip true")
    rows = [seen[m[0]] for m in M if m[0] in seen]; snd, dips = [], []
    gain = lambda c, x: round(max(GAIN[0], min(GAIN[1], x - c["db"])), 1)
    for i, r in enumerate(rows):
        c, at = SOUNDS[r["card"]], MOM[r["moment"]][5]
        stop = min([MOM[rows[i + 1]["moment"]][5] - .3] if i + 1 < len(rows) else [END - .1]); stop = min(stop, 18.9) if at < 19 else stop
        n = int(min(c["sec"], 1.6 if r["length"] == "short" else 4, stop - at) * 10 + 1e-6) / 10
        snd.append({"id": "on_" + r["moment"], "moment": r["moment"], "card": r["card"], "at": at, "seconds": n, "gain": gain(c, sl[r["level"]])})
        if r.get("dip") is True: dips.append({"id": "dip_" + r["moment"], "under": "on_" + r["moment"], "from": round(at - .2, 1), "to": round(at + max(n, 1) + .2, 1), "by": 6})
    v = ml[choice["music_level"]]
    return {"music": [{"id": "first", "card": a, "from": 0, "to": 18.8, "gain": gain(MUSIC[a], v), "fade_in": .8, "fade_out": 1.5},
                      {"id": "second", "card": b, "from": 23.4, "to": 44.8, "gain": gain(MUSIC[b], v), "fade_in": .6, "fade_out": 2}],
            "silence": [{"id": "silence", "from": 19, "to": 23}], "sounds": snd, "dips": dips}
def _rows(r, k): return [x for x in (r.get(k) if isinstance(r, dict) and isinstance(r.get(k), list) else []) if isinstance(x, dict)]
def _at(r, m, ids=None): return next((x for x in _rows(r, "sounds") if x.get("moment") == m and (ids is None or x.get("card") in ids)), None)
def _loud(x): return SOUNDS[x["card"]]["db"] + (_num(x.get("gain")) or 0) if x and x.get("card") in SOUNDS else -99
def _second(r): return max(_rows(r, "music"), key=lambda x: _num(x.get("from")) or 0, default={})
NOTES = [
    {"text": "I hardly hear the knock on the door. Louder please.", "may": lambda b: [f"sounds[{(_at(b, 'm8', OK['m8'][0]) or {}).get('id')}].gain"],
     "done": lambda a, b: _loud(_at(b, "m8", OK["m8"][0])) >= _loud(_at(a, "m8", OK["m8"][0])) + 1.5},
    {"text": "The music after the knock doesn't touch me. Take another one there.", "may": lambda b: [f"music[{_second(b).get('id')}].{k}" for k in ("card", "gain", "fade_in", "fade_out")],
     "done": lambda a, b: _second(b).get("card") in MUSIC and _second(b).get("card") != _second(a).get("card")},
    {"text": "The storm is the wrong kind of storm. Use a different storm sound there.", "may": lambda b: [f"sounds[{(_at(b, 'm5', OK['m5'][0]) or {}).get('id')}].{k}" for k in ("card", "gain", "seconds")],
     "done": lambda a, b: bool(_at(b, "m5", OK["m5"][0])) and _at(b, "m5", OK["m5"][0])["card"] != (_at(a, "m5", OK["m5"][0]) or {}).get("card")}]
W, H = 540, 960
STILLS = [1, 10, 17, 21, 30, 43]
def svg(result, t): return None
def text(result):
    line = []
    for k in ("music", "silence", "sounds", "dips"):
        for r in _rows(result, k):
            c = (MUSIC if k == "music" else SOUNDS).get(str(r.get("card"))) if k in ("music", "sounds") else None; g = _num(r.get("gain"))
            lv = f"heard at {c['db'] + g:.0f} dB" if c and g is not None else "level unknown"; a = _num(r.get("at", r.get("from"))) or 0; w = f"{r.get('from')} to {r.get('to')} s"
            line.append((a, {"music": f"MUSIC {w}: {c['what'] if c else r.get('card')}, {lv}, fades {r.get('fade_in')} / {r.get('fade_out')} s", "silence": f"SILENCE {w}",
                             "sounds": f"SOUND at {r.get('at')} s for {r.get('seconds')} s ({r.get('moment')}): {c['what'] if c else r.get('card')}, {lv}", "dips": f"the music goes down by {r.get('by')} dB, {w}, under {r.get('under')}"}[k]))
    line += [(m[1] - .01, f"\n{m[1]:g} s  \"{m[3]}\"") for m in M]
    return "The voice is at about -16 dB.\n" + "\n".join(x for _, x in sorted(line, key=lambda y: y[0]))
def _s(i, m, c, at, n, g): return {"id": i, "moment": m, "card": "sound-" + c, "at": at, "seconds": n, "gain": g}
GOOD = {"music": [{"id": "first", "card": "music-sad-walk-with-sad-piano", "from": 0, "to": 18.8, "gain": -22, "fade_in": 1, "fade_out": 1.5},
                  {"id": "second", "card": "music-fresh-pastures", "from": 23.6, "to": 44.8, "gain": -21.5, "fade_in": .5, "fade_out": 2}],
        "silence": [{"id": "silence", "from": 19, "to": 23}],
        "sounds": [_s("coin", "m1", "coin-single", 2.2, 1.8, -5), _s("clock", "m4", "clock-ticking", 9.7, 3, 3), _s("storm", "m5", "thunder", 13.4, 2.6, -1), _s("shut", "m6", "door-old-close", 16.3, 2.4, 18),
                   _s("knock", "m8", "door-knock", 24.9, 2.2, 3), _s("coins", "m10", "coins-moneybox", 30.2, 2, 7), _s("names", "m11", "pen-felt", 32.5, 2.6, 0), _s("birds", "m13", "bird-morning", 38.8, 4, -11)],
        "dips": [{"id": "d1", "under": "storm", "from": 13.2, "to": 16, "by": 5}, {"id": "d2", "under": "knock", "from": 24.7, "to": 27.2, "by": 8}, {"id": "d3", "under": "coins", "from": 30, "to": 32.3, "by": 5}]}
def _bad(fn):
    g = json.loads(json.dumps(GOOD)); fn(g); return g
BAD = [(_bad(lambda g: g["sounds"][0].update(card="sound-golden-coin")), "no sound card"),
       (_bad(lambda g: g["music"][0].update(card="music-yippee")), "not for bad news"),
       (_bad(lambda g: g["sounds"][3].update(seconds=4.5)), "silence"),
       (_bad(lambda g: g["sounds"][1].update(seconds=4.5)), "must be over"),
       (_bad(lambda g: g["sounds"][4].update(gain=14)), "heard at"),
       (_bad(lambda g: g["music"][1].update({"from": 28})), "turn"),
       (_bad(lambda g: g["sounds"][5].update(card="sound-coin-single")), "many coins"),
       (_bad(lambda g: g["sounds"][6].update(at=34)), "off its word"),
       (_bad(lambda g: g["dips"][0].update({"from": 5, "to": 7})), "cover"),
       (_bad(lambda g: g["sounds"].append(_s("clap", "m2", "applause", 4.6, 1.5, 5))), "not for a sad moment")]
GOOD_CHOICE = {"first_music": "music-facing-it", "second_music": "music-sweet-sun", "music_level": "middle", "sounds": [
    {"moment": m, "card": "sound-" + c, "level": l, "length": n, "dip": d} for m, c, l, n, d in (("m1", "coin-single", "middle", "short", False), ("m2", "fire-fireplace", "soft", "long", False), ("m5", "rain", "middle", "long", True),
     ("m8", "door-knock", "loud", "long", True), ("m10", "coins-floor", "middle", "short", False), ("m11", "pencil-writing", "middle", "short", False), ("m14", "ting", "soft", "short", False))]}
