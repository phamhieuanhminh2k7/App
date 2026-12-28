# Free check of three code tools of the newer kinds, really at work (not their stand-ins) on small material: the cut of a talk, the paid voice of a map story, the
# film of a map story. No model, no voice service, nothing paid. Nothing is made that is heard: the voice is a real take that lies in cache\voices already.
# Which tools still have no check, and the one case each needs: research/code read/TOOLS WITHOUT A CHECK.md
#   python tools/test_tools.py [talk | voice | film ...]      about a minute; the film waits while another heavy job runs on this PC
import os, sys, json, glob, time, types, shutil, tempfile, subprocess, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); T = tempfile.mkdtemp(prefix="test_tools_"); note = os.path.join(T, "state", "app.json"); os.makedirs(os.path.dirname(note))
os.environ.setdefault("HEAVY_LOCK", os.path.join(APP, "cache", "heavy.lock"))      # the PC's own lock, not one of this check: a film drawn here is as heavy as any other
os.environ.update(WORKSPACE=os.path.join(T, "workspace"), VOICE_CACHE=os.path.join(T, "voices"), VOICE_STANDIN="limit", APP_NOTE=note, RESOURCES_HOME=os.path.join(T, "res"), MAP_WORK=os.path.join(T, "map"))
sys.path[:0] = [os.path.join(APP, "engine"), HERE]
import flow_tools as FT, flow_tools_talk as TK, flow_tools_map as MP, voice as V, flow, safe
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:1200], flush=True)
class Job:
    """what a tool sees of its step: what it reads, what it gives, and a book of what it asked and spent"""
    def __init__(self, reads, gives, again=False):
        self.R = reads; self.used = self.reads = list(reads); self.gives = list(gives); self.again = again; self.mode = ""; self.procs, self.did = [], []; self.run = types.SimpleNamespace(folder=os.path.join(T, "video"), name="projects/video", Q={g: {"kind": k} for g, k in gives.items()}, d={"skill": ""})
    def read(self, x): return {"text": "", "files": [], "data": None, **self.R[x]}
    def tell(self, *a): pass
    def check(self): pass
    def room(self, dollars=0, by=None): self.did.append(("room", dollars, by))
    def spend(self, dollars, by=None): self.did.append(("spend", dollars, by))
def take():
    """the shortest real take on this PC whose words are timed -> (the sound, its text, its words) or None"""
    for f in sorted(glob.glob(os.path.join(APP, "cache", "voices", "*.words.json")), key=lambda f: os.path.getsize(f[:-11] + ".wav") if os.path.isfile(f[:-11] + ".wav") else 1 << 40):
        W, d = safe.read_json(f), safe.read_json(f[:-11] + ".json") or {}
        if W and d.get("text") and os.path.isfile(f[:-11] + ".wav") and not any(w.get("guessed") for w in W): return f[:-11] + ".wav", " ".join(d["text"].split()), W
def probe(f): d = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", f], capture_output=True, text=True, timeout=60).stdout); return float(d["format"]["duration"]), {s["codec_type"]: (s.get("width"), s.get("height")) for s in d["streams"]}
def talk(voice):
    """two passages out of a recording: the video is as long as they are, the edges stand in silence, what lies between them is not in it"""
    f, _, W = voice; W = [{"word": w["w"], "start": w["s"], "end": w["e"]} for w in W]; W[1] = {**W[1], "word": "$3"}; S = TK.sentences(W); own = os.path.join(T, "talk.json"); safe.write_json(own, {"source": f, "words": W, "sentences": S})
    ears, plan = {"data": {"talk": own}}, "Title: A test\n- 1 to 1 | the start\n- 4 to 4 | the end"; H = safe.read_json(own); P, wrong = TK.passages(plan, H); t("the cut of a talk: the list is read", not wrong and [(p["first"], p["last"]) for p in P] == [(1, 1), (4, 4)], wrong)
    o = FT.TOOLS["talk_cut"]["fn"](Job({"ears": ears, "plan": {"text": plan}}, {"video": "video", "joins": "text"}), None); mp4 = o["video"]["files"][0]; J = o["video"]["data"]["joins"]; long, kinds = probe(mp4); kept = sum(j["to"] - j["from"] for j in J)
    t("  ... the video is as long as its two passages, with picture and sound", len(J) == 2 and abs(long - kept) < 0.15 and kinds.get("video") == (1280, 720) and "audio" in kinds, (long, kept, kinds))
    inside = lambda j, a, b: j["from"] <= W[a]["start"] + 0.05 and W[b]["end"] - 0.1 <= j["to"]; t("  ... each holds its first and its last word", inside(J[0], *S[0]) and inside(J[1], *S[3]), (J, S[:4])); t("  ... and nothing of the sentences between them", J[0]["to"] <= W[S[1][0]]["start"] + 0.05 and J[1]["from"] >= W[S[2][1]]["end"] - 0.05, J)
    loud = TK.Loud(f, J[1]["to"] + 1); speech = sorted(loud.at(J[0]["from"] + 0.02 * k) for k in range(int((J[0]["to"] - J[0]["from"]) / 0.02)))[-20]; E = [(loud.at(j[k]), j[s]) for j in J for k, s in (("from", "start_silent"), ("to", "end_silent")) if j[k] > 0]
    t("  ... every edge lies far below the speech, and only what is silent is called silent", len(E) == 3 and all(x < speech - 15 and (not calm or x < TK.QUIET + 3) for x, calm in E), (E, speech))
    ass = open(glob.glob(os.path.join(T, "video", "flow", "talk", "captions v1.ass"))[0], encoding="utf-8").read(); spoken = [l.split(",,", 2)[-1] for l in ass.splitlines() if ",Cap," in l]; t("  ... the captions say the words of the passages, \"$3\" as it was written", sum(len(l.split(",0,0,0,,")[-1].split()) for l in ass.splitlines() if ",Cap," in l) == sum(b - a + 1 for a, b in (S[0], S[3])) and "$3" in ass, spoken)
    try: FT.TOOLS["talk_cut"]["fn"](Job({"ears": ears, "plan": {"text": "- 1 to 999"}}, {"video": "video"}), None); why = ""
    except flow.Broke as e: why = str(e)
    t("  ... a passage that does not exist is refused in words", "there are only the sentences" in why, why)
def voice(voice):
    """the voice of a script: the ceiling is asked before, the price is booked once, the same words are not paid twice; without a voice the seconds are estimated and nothing is booked"""
    f, text, W = voice; tool = FT.TOOLS["map_voice"]["fn"]; os.environ["VOICE_STANDIN"] = "replay:" + f; svc = V.service(); h = V._hash(svc, text, MP.VOICE, MP.STYLE); os.makedirs(V.CACHE, exist_ok=True); safe.write_json(os.path.join(V.CACHE, h + ".words.json"), W); price = svc.price(V.chars(text))
    j = Job({"script": {"text": text}}, {"words": "text"}); o = tool(j, None)["words"]; t("the voice of a script: the ceiling is asked first, then its price is booked, once", [x[0] for x in j.did] == ["room", "spend"] and price > 0 and abs(j.did[1][1] - price) < 1e-5 and {x[2] for x in j.did} == {"google_voice"}, (j.did, price))
    M = o["data"]["map_words"]; t("  ... every word of the script has the second it is heard at", [w["word"] for w in M["words"]] == [w for w in text.split() if V.NORM(w)] and [w["start"] for w in M["words"]] == [round(w["s"], 2) for w in W] and not M["estimated"], M["words"][:4]); t("  ... and the sound is the take itself", os.path.isfile(o["data"]["voice"]) and abs(probe(o["data"]["voice"])[0] - probe(f)[0]) < 0.01)
    j = Job({"script": {"text": text}}, {"words": "text"}); o = tool(j, None); t("  ... the same words again: nothing is asked, nothing is paid", sum(x[1] for x in j.did) == 0 and "nothing paid" in o["said"], (j.did, o["said"]))
    os.environ["VOICE_STANDIN"] = "limit"; other = text + " And this is new."; j = Job({"script": {"text": other}}, {"words": "text"}); o = tool(j, None)["words"]; t("  ... the service refuses: nothing is booked, the seconds are estimated, and it is said", not [x for x in j.did if x[0] == "spend"] and o["data"]["map_words"]["estimated"] and "voice" not in o["data"] and o["text"].startswith("NO VOICE") and len(o["data"]["map_words"]["words"]) == len(other.split()), (j.did, o["text"][:200]))
def film(voice):
    """a film file of four seconds -> the video with the voice under it; a film file that cannot be drawn is refused, and the last good one is not passed off as new"""
    f, _, W = voice; words = {"length": 4.0, "estimated": False, "words": [{"word": w["w"], "start": w["s"], "end": w["e"]} for w in W if w["e"] <= 3.6]}; wav = os.path.join(T, "short.wav"); subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", f, "-t", "3.6", wav], check=True, timeout=60)      # the beginning of the real take
    F = {"style": "paper", "camera": [{"at": 0, "look": "EG", "wide": 4000}, {"at": 1.8, "look": "EG", "wide": 1800, "take": 1.8}], "things": [{"do": "paint", "who": "EG", "color": "yellow", "at": 0.5, "take": 1.5}, {"do": "label", "text": "$3 billion", "kind": "tag", "place": [32.4, 30.5], "at": 2.0}]}
    reads = lambda x: {"film": {"text": "Here it is.\n```json\n" + json.dumps(x) + "\n```"}, "words": {"data": {"map_words": words, "voice": wav}}}; tool = FT.TOOLS["map_film"]["fn"]; o = tool(Job(reads(F), {"video": "video", "told": "text"}), None); mp4 = o["video"]["files"][0]; long, kinds = probe(mp4)
    t("the film of a map story: 1080 x 1920, as long as the narration, with the voice", kinds.get("video") == (1080, 1920) and "audio" in kinds and abs(long - 4.0) < 0.2 and "with the narrator's voice" in o["told"]["text"], (long, kinds, o["said"]))
    from PIL import Image, ImageChops, ImageStat
    P = []
    for s in (0.2, 3.7): p = os.path.join(T, f"at {s}.png"); subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", str(s), "-i", mp4, "-frames:v", "1", p], check=True, timeout=60); P.append(Image.open(p).convert("RGB"))
    yellow = lambda im: sum(r > 190 and g > 140 and b < 110 for r, g, b in im.resize((108, 192)).getdata()); t("  ... something is drawn, and it moves: the country turns yellow", max(ImageStat.Stat(P[0]).stddev) > 5 and yellow(P[1]) > yellow(P[0]) + 200, (yellow(P[0]), yellow(P[1])))
    try: tool(Job(reads({**F, "things": [{"do": "explode", "at": 1}]}), {"video": "video", "told": "text"}), None); why = ""
    except flow.Broke as e: why = str(e)
    t("  ... a film file with an unknown thing is refused, with the reason", "cannot be made" in why and "explode" in why, why)
try:
    want = sys.argv[1:]; it = take()
    for f in (talk, voice, film):
        if want and f.__name__ not in want: continue
        if not it: print(f"skip  {f.__name__}: no real voice take with timed words lies in cache/voices on this PC"); continue
        try: f(it)
        except Exception as e: traceback.print_exc(); t(f"{f.__name__} ran to its end", False, repr(e))
finally:
    for _ in range(10):
        shutil.rmtree(T, ignore_errors=True)
        if not os.path.exists(T): break
        time.sleep(0.3)
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
