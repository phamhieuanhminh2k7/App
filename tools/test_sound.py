# Free checks of the sound foundation (no model, no download, no voice paid): credits, the allowance and its ledger and questions,
# the voice service's plain states (daily limit, no network, no key) with stand-ins, the key never in an error, the voice file and
# its word check, duck in the language and the mix, the sound part's shape.   python tools/test_sound.py
import os, sys, json, shutil, tempfile, io, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
T = tempfile.mkdtemp(prefix="test_sound_", dir=os.path.join(APP, "cache") if os.path.isdir(os.path.join(APP, "cache")) else None)
os.environ["SKILLS_HOME"] = os.path.join(T, "skills"); os.environ["VOICE_CACHE"] = os.path.join(T, "voices"); os.environ["FORMATS_HOME"] = os.path.join(T, "formats")
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import numpy as np
import credits as C, resources as R, voice as V, skill_sound as SS, sound
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1
    else: bad += 1; print("FAIL", name, more)

# credits
t("1000 credits a dollar", C.credits(1.0) == 1000 and C.credits(0.0123, "haiku") == 12.3)
t("credits beside dollars", C.add_credits({"worth": 0.5, "x": [{"cost": 0.01}]}) == {"worth": 0.5, "worth_credits": 500.0, "x": [{"cost": 0.01, "cost_credits": 10.0}]})
t("voice credits by characters", 0 < C.voice_credits(1000) < 100)

# the allowance
import formats as F
F.FORMATS = os.path.join(T, "formats")
a = R.set_allowance("demo", storage_mb=1, source="free_licence", credits_per_video=10)
t("allowance set", a["storage_mb"] == 1 and a["source"] == "free_licence")
try: R.check_allowance({"source": "anything"}); t("bad source refused", False)
except ValueError: t("bad source refused", True)
def refused(**k):
    try: R.allow("demo", "a test file", **k); return None
    except R.Over as o: return o
o = refused(mb=5); t("storage refused", o is not None and "MB" in o.why, o)
o2 = refused(source_class="public"); t("source refused", o2 is not None and "source" in o2.why)
o3 = refused(credits_=50, video="v1"); t("credits refused", o3 is not None and "credits" in o3.why)
t("within the allowance passes", refused(mb=0.5, source_class="free_licence", credits_=5, video="v1") is None)
L = R.ledger("demo"); t("each refusal in the ledger", len([x for x in L if x.get("refused")]) == 3, L)
Q = F.queue("demo"); qs = [q for q in (Q.get("items") if isinstance(Q, dict) else Q) if q.get("kind") == "question"]
t("each refusal a question in the waiting list", len(qs) == 3, Q)
R.book("demo", "voice test", dollars=0.004, video="v1", chars=200)
t("ledger in credits", R.ledger("demo")[-1]["credits"] == 4.0)
t("spent per video counted", R.used("demo")["by_video"]["v1"] == 4.0)

# filing and the index
src = os.path.join(T, "x.png")
from PIL import Image; Image.new("RGBA", (8, 8), (255, 0, 0, 255)).save(src)
e = R.file_in("skill", "demo", src, "picture", tags=["Reaction"], for_="a test", source={"site": "test"}, licence="CC0", description="a red square")
t("filed in the skill's folder", os.path.isfile(e["path"]) and "demo resources" in e["path"] and R.items("skill", "demo", "picture", ["reaction"]))
t("material points into the resources", R.material_refs("demo")[0]["resource"].startswith("picture/"))
s2 = os.path.join(T, "y.png"); Image.new("RGB", (4, 4)).save(s2); ev = R.file_in("video", os.path.join(T, "video1"), s2, "footage")
t("per video in the video's folder", os.path.isfile(ev["path"]) and os.path.join("video1", "resources") in ev["path"])

# the finder's type check: what is not media is deleted
import finder
bad_f = os.path.join(T, "evil.mp3"); open(bad_f, "w").write("@echo off\r\necho not media\r\n")
t("a script is not media", finder.media_type(bad_f) is None)
t("a picture is a picture", finder.media_type(e["path"]) == "picture")

# the voice: plain states, never a crash and never a sound made by code
for mode, state in (("limit", "daily_limit"), ("offline", "no_network")):
    try: V.make("hello there", "Puck", svc=V.StandIn(mode), skill="demo", words=False); t(f"stand-in {mode}", False)
    except V.VoiceStopped as x: t(f"stand-in {mode} -> {state}", x.state == state and "waiting" in str(x), str(x))
keyf = os.path.join(T, "fake_key.txt"); FAKE = "FAKEKEY-" + "q" * 30; open(keyf, "w").write(FAKE)
def opener_429(req, timeout=0): raise urllib.error.HTTPError(req.full_url, 429, "Too Many", {}, io.BytesIO(("quota for key " + FAKE).encode()))
def opener_400(req, timeout=0): raise urllib.error.HTTPError(req.full_url, 400, "Bad", {}, io.BytesIO(("bad key " + FAKE).encode()))
def opener_off(req, timeout=0): raise urllib.error.URLError("getaddrinfo failed for " + FAKE)
for op, state in ((opener_429, "daily_limit"), (opener_400, "refused"), (opener_off, "no_network")):
    try: V.Google(opener=op, key_path=keyf).make("hi", "Puck", "calm"); t(state, False)
    except V.VoiceStopped as x: t(f"google {state}", x.state == state, str(x)); t(f"the key is not in the {state} text", FAKE not in str(x) and FAKE not in json.dumps(x.plain()), str(x))
try: V.Google(key_path=os.path.join(T, "none.txt")).make("hi", "Puck", ""); t("no key", False)
except V.VoiceStopped as x: t("no key -> plain state", x.state == "no_key")
try: V.Google(key_path=keyf).make("hi", "Barack", ""); t("only stock voices", False)
except V.VoiceStopped as x: t("only stock voices", x.state == "refused")
seen = {}
def opener_ok(req, timeout=0):
    seen["headers"] = dict(req.header_items()); seen["body"] = req.data.decode()
    raise urllib.error.HTTPError(req.full_url, 429, "x", {}, io.BytesIO(b"{}"))
try: V.Google(opener=opener_ok, key_path=keyf).make("only these words", "Kore", "warm")
except V.VoiceStopped: pass
t("the key only in the request header", FAKE not in seen["body"] and any(FAKE == v for v in seen["headers"].values()))
t("only the words are sent", json.loads(seen["body"])["input"][0]["content"][0]["text"] == "only these words")
L = R.ledger("demo"); t("a refused voice is in the ledger", any("waiting for the voice service's daily limit" in str(x.get("refused")) for x in L))
t("nothing in the voice cache after refusals", not [f for f in os.listdir(os.environ["VOICE_CACHE"]) if f.endswith(".wav")] if os.path.isdir(os.environ["VOICE_CACHE"]) else True)
try: V.make("x " * 4000, "Puck", svc=V.StandIn("replay:none"), skill="demo", video="v1", words=False); t("voice over credits", False)
except V.VoiceStopped as x: t("voice over credits -> over", x.state == "over", str(x))

# the voice file and its word check
vf = "# t: the voice file\n## 01 hook\nVoice: narrator\nSay: Why is the sea salty?\nHow: curious\nPace: 190\nLoud: 0\nGap: 0.2\n## 02 chat\nVoice: chat_1\nSay: trust me\nHow: goofy\nPace: 200\nLoud: 0\nGap: 0.1\n"
B = V.parse(vf); t("parse", [b["voice"] for b in B] == ["narrator", "chat_1"] and B[0]["gap"] == 0.2)
t("every word once", V.check_words("Why is the sea salty? trust me", B) == [])
t("a missing word found", any("missing" in x for x in V.check_words("Why is the sea so salty? trust me", B)))
t("an added word found", any("added" in x for x in V.check_words("Why is the sea salty? trust", B)))
t("plain file by code", V.check_words("a b. c", V.parse(V.plain_file([("narrator", "a b."), ("chat_1", "c")]))) == [])
t("roles", V.voice_of("chat_1", {"chat_1": {"voice": "Puck", "style": "goofy"}})["voice"] == "Puck" and V.voice_of("Kore", {})["voice"] == "Kore")

# the sound part
good = {"voice": {"roles": {"narrator": {"voice": "Charon"}}, "kinds": {"line": "narrator"}}, "music": {"tag": "bed"}, "effects": {"card": {"tag": "hit"}}}
t("sound part ok", SS.check_part(good) == [], SS.check_part(good))
t("a made-up voice refused", SS.check_part({"voice": {"roles": {"n": {"voice": "MyFriendBob"}}}}) != [])
d = {"sound": {"voice": {"kinds": {"line": "narrator", "card": ["c1", "c2"]}, "roles": {"narrator": "Charon", "c1": "Puck", "c2": "Fenrir"}}}}
edl = {"beats": [{"kind": "line", "text": "Hello\\nthere"}, {"kind": "card", "text": "lol"}, {"kind": "card", "text": "XD"}, {"kind": "card", "text": "!!!"}, {"kind": "game"}]}
t("lines: roles in turn, no empty words", SS.lines(d, edl) == [("narrator", "Hello there", 0), ("c1", "lol", 1), ("c2", "XD", 2)], SS.lines(d, edl))

# the picture hangs on the measured words, also when the writer put two lines in one block; voices never overlap
res = {"lines": [("n", "Why is", 0), ("n", "the sea salty?", 1), ("c1", "lol", 3)], "made": {"state": "done", "end": 5.0, "blocks": [
    {"words": [{"w": "Why", "s": 0.1, "e": 0.3}, {"w": "is", "s": 0.35, "e": 0.5}, {"w": "the", "s": 0.9, "e": 1.0}, {"w": "sea", "s": 1.05, "e": 1.3}, {"w": "salty?", "s": 1.35, "e": 1.9}], "length": 2.0, "start": 0.0},
    {"words": [{"w": "lol", "s": 2.6, "e": 3.0}], "length": 1.2, "start": 2.5}]}}
lt = SS.line_times(res); t("line times by word order", lt[1]["s"] == 0.9 and lt[1]["block"] == 0 and lt[3]["block"] == 1, lt)
dd = {"timing": {"start": "a"}, "sound": {"voice": {"kinds": {"x": "n"}, "timing": "voice"}}}
e2 = SS.retime(dd, {"beats": [{"a": 0}, {"a": 1}, {"a": 1.5}, {"a": 3}]}, res); t("beats move to their words", [b["a"] for b in e2["beats"]] == [0.1, 0.9, 1.4, 2.6], e2)
pl = SS.place_voice_on_beats({}, {}, [(0, 1), (0.5, 1), (1, 1), (1.0, 1)], res); t("takes never overlap", pl[1][1] >= pl[0][1] + 2.0, pl)
e3 = SS.retime({"timing": {"length": "dur"}, "sound": {"voice": {"timing": "beats"}}}, {"beats": [{"dur": 0.5}, {"dur": 0.5}, {"dur": 1}, {"dur": 0.2}]}, res)
t("a beat lasts at least as long as its words", e3["beats"][1]["dur"] >= 1.0 and e3["beats"][3]["dur"] >= 0.6, e3)

# duck: the music goes down only while someone speaks
class P: pass
dr = P(); dr.it = {"v1": {"kind": "voice"}, "m": {"kind": "music", "duck": {"by": 12}}}; sp = {"v1": (2.0, 4.0), "m": (0.0, 8.0)}; dr.span = lambda i: sp[i]
g = sound.duck_gain(dr, "m", 8 * sound.SR); at = lambda s: g[int(s * sound.SR)]
t("duck: full before", abs(at(1.0) - 1) < 1e-6); t("duck: down while speaking", abs(sound.db(at(3.0)) + 12) < 0.1); t("duck: back after", abs(at(6.0) - 1) < 1e-6)
t("duck: on its way down before the line", 0.25 < at(1.94) < 1)
sys.path.insert(0, HERE); import check as CK
sch = CK.read(os.path.join(APP, "format", "project.schema.json"))
e1 = []; CK.shape({"by": 10, "attack": 0.1}, sch["$defs"]["audio"]["properties"]["duck"], sch, "d", e1); e2 = []; CK.shape({"by": 99}, sch["$defs"]["audio"]["properties"]["duck"], sch, "d", e2)
e3 = []; CK.shape(True, sch["$defs"]["audio"]["properties"]["duck"], sch, "d", e3); e4 = []; CK.shape({"louder": 1}, sch["$defs"]["audio"]["properties"]["duck"], sch, "d", e4)
t("duck in the language", not e1 and e2 and not e3 and e4, (e1, e2, e3, e4))

# nothing heard is made by code in the new modules
for f in ("voice.py", "resources.py", "finder.py", "skill_sound.py", "credits.py"):
    src_ = open(os.path.join(APP, "engine", f), encoding="utf-8").read()
    t(f"{f} makes no sound", not any(w in src_ for w in ("anoisesrc", "aevalsrc", "sine=", "np.sin(", "lavfi")))
shutil.rmtree(T, ignore_errors=True)
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
