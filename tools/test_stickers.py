# Free checks of the sticker chooser (engine/stickers.py) and the emoji source of the finder: no model, no network.   python tools/test_stickers.py
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine")]
import stickers as K, finder
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1
    else: bad += 1; print("FAIL", name, more)
def piece(i, feeling, group=None, tone="quiet", shows="", tags=()):
    return K.prepare({"id": i, "file": f"picture/{i}.png", "feeling": feeling, "group": group or i, "tone": tone, "shows": shows or i, "tags": list(tags)})
LIB = [piece("think1", "thinking", shows="thinking face"), piece("think2", "thinking", shows="monocle face"), piece("sus1", "suspicion", shows="eyes looking"), piece("sus2", "suspicion", "eyes"),
       piece("sus2_anim", "suspicion", "eyes"), piece("shock1", "shock", shows="open mouth"), piece("sweat1", "sweat"), piece("lie1", "lying", shows="lying face nose"), piece("win1", "victory")]
t("not kept: no card or keep false", K.prepare({"id": "x", "file": "a"}) is None and K.prepare({"id": "x", "file": "a", "feeling": "shock", "keep": False}) is None)
t("a plain fact has no feeling", K.choose("Green stopped beside the table.", lib=LIB, use_usage=False)["picks"] == [])
t("none says why", K.choose("Green stopped beside the table.", lib=LIB, use_usage=False)["none"])
r = K.choose("I saw Yellow vent and I was suspicious of everyone.", lib=LIB, use_usage=False)
t("a clear feeling gives pieces of that feeling first", r["picks"] and r["picks"][0]["feeling"] == "suspicion", r)
t("the 3 are never the same emoji (still and moving count as one)", len({p["id"].split("_anim")[0] for p in r["picks"]}) == len(r["picks"]), r)
v = K.Video(); p = r["picks"][0]; K.commit(v, p, 10.0, LIB)
r2 = K.choose("Everyone was suspicious of me, I saw it in their eyes.", t=20.0, video=v, lib=LIB, use_usage=False)
t("never the same piece or emoji twice", all(x["id"] not in (p["id"], "sus2_anim") or x["id"] != p["id"] for x in r2["picks"]) and all(x["feeling"] != "suspicion" for x in r2["picks"]), r2)
t("never two of one feeling in a row", all(x["feeling"] != p["feeling"] for x in r2["picks"]))
r3 = K.choose("I was suspicious of the eyes on the screen, I saw it.", t=12.0, video=v, lib=LIB, use_usage=False)
t("too soon after the last one: none, with the reason", r3["picks"] == [] and "ago" in r3["none"], r3)
w = K.Video(K.Rules(per_minute=2, min_gap=1.0)); K.commit(w, {"id": "a", "feeling": "x"}, 1.0, LIB); K.commit(w, {"id": "b", "feeling": "y"}, 10.0, LIB)
r4 = K.choose("Nobody could believe the plan had worked.", t=30.0, video=w, lib=LIB, use_usage=False)
t("at most N in a minute", r4["picks"] == [] and "minute" in r4["none"], r4)
r5 = K.choose("Nobody could believe the plan had worked.", t=80.0, video=w, lib=LIB, use_usage=False)
t("a minute later it may again", r5["picks"] != [], r5)
r6 = K.choose("I saw it and I was suspicious of everyone.", lib=LIB, avoid=[[740, 40, 1000, 300]], canvas=(1080, 1920), use_usage=False)
b = r6["picks"][0]["box"]; t("not on top of text: another corner is taken", not K.overlap(b, [740, 40, 1000, 300]) and b != [int(0.74 * 1080), int(0.04 * 1920), int(0.74 * 1080) + 237, int(0.04 * 1920) + 237], r6)
r7 = K.choose("I saw it and I was suspicious of everyone.", lib=LIB, avoid=[[0, 0, 1080, 1920]], use_usage=False)
t("no free place: none", r7["picks"] == [] and "place" in r7["none"], r7)
t("feelings of a sentence come from its words", "time" in K.feelings("The clock was running, five seconds left.") and "lying" in K.feelings("I lied. Trust me, I swear."))
t("the neighbours count a quarter", K.feelings("Okay.", around=("I was so scared and nervous",)).get("sweat", 0) < 1)
# the emoji source: names from the Unicode table, the words people say through the aliases, nothing downloaded
c, _ = finder.emoji("thinking face", animated=False); t("emoji: the exact name first", c and c[0]["title"] == "thinking face" and c[0]["url"].endswith("/1f914/512.png"), c[:1])
c, _ = finder.emoji("hot face", animated=False); t("emoji: a name people say reaches the Unicode one", c and c[0]["url"].endswith("/1f975/512.png"), c[:1])
c, _ = finder.emoji("zzzz nothing", animated=False); t("emoji: no match, no result", c == [])
t("emoji: a joined emoji by its name", finder.emoji("face exhaling", animated=False)[0][0]["url"].endswith("1f62e_200d_1f4a8/512.png"))
c, _ = finder.search("thinking face", "sound", "public", sources=["emoji"]); t("emoji: only for pictures", c == [])
pl = K.for_lines([{"id": "l1", "text": "Green stopped beside the table.", "a": 0.0, "b": 2.0}, {"id": "l2", "text": "I saw it, and I was caught on camera, I saw them watch me.", "a": 2.0, "b": 5.0}, {"id": "l3", "text": "Five seconds too early.", "a": 5.0, "b": 7.0}], lib=LIB)
t("for_lines: a plain line gets none, a feeling gets a piece, the rate rule holds", pl[0]["pick"] is None and pl[1]["pick"] is not None and pl[2]["pick"] is None and "ago" in pl[2]["none"], pl)
t("as_text names only the lines that have a piece", K.as_text(pl).count("sticker ") == 1 and "l2" in K.as_text(pl) and "l1" not in K.as_text(pl).split("\n", 1)[1])
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
