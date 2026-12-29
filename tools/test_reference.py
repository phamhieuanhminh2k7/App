# Free check of what becomes of a finished video a workflow is made from (engine/take_apart.py): looked at once, never kept in the project; what was found stays small in the app's memory and is known again
# by the film's content; he clears it; what lay in projects before goes the same way and no film is lost. No model, no sound; the films are plain colours made here.      python tools/test_reference.py
import glob, io, json, os, shutil, subprocess, sys, tempfile, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(prefix="test_reference_"); W_ = os.path.join(T, "work")
os.environ.update(APP_NOTE=os.path.join(T, "state", "app.json"), WORKSPACE=W_, FLOW_STAND_IN=os.path.join(T, "a.json"), HEAVY_LOCK=os.path.join(T, "heavy.lock")); os.makedirs(os.path.join(T, "state")); os.makedirs(W_); open(os.environ["FLOW_STAND_IN"], "w").write("{}")
sys.path[:0] = [os.path.join(os.path.dirname(HERE), "engine"), HERE]
import check, flow_maker as FM, flow_skill as FS, places, project_files as PF, safe, take_apart as A, watch_reference as W
good = bad = 0
def t(name, cond, more=""):
    global good, bad
    if cond: good += 1; print("ok  ", name, flush=True)
    else: bad += 1; print("FAIL", name, ascii(more)[:1200], flush=True)
def wait(c, s=40):
    e = time.time() + s
    while not c() and time.time() < e: time.sleep(.03)
    return bool(c())
def film(name, *colours):
    f = os.path.join(T, name + ".mp4"); I = [x for c in colours for x in ("-f", "lavfi", "-i", f"color=c=0x{c}:s=640x360:r=25:d=2")]; n = len(colours)
    subprocess.run(["ffmpeg", "-y", "-v", "error", *I, "-filter_complex", "".join(f"[{k}:v]" for k in range(n)) + f"concat=n={n}:v=1[v]", "-map", "[v]", "-pix_fmt", "yuv420p", "-threads", "2", f], check=True); return f
def refused(f):
    try: f(); return ""
    except check.Refused as e: return str(e)
films = lambda top: [f for f in glob.glob(os.path.join(glob.escape(top), "**", "*"), recursive=True) if f.lower().endswith((".mp4", ".mov"))]; media = lambda top: [f for f in glob.glob(os.path.join(glob.escape(top), "**", "*"), recursive=True) if f.lower().endswith((".mp4", ".jpg", ".webp", ".png"))]
class Host:
    def __init__(s): s.done, s.said = [], []
    def tell(s, o): s.said.append(o)
    def taken_apart(s, a): s.done.append(a.project)
def give(P, project, f):
    with open(f, "rb") as h: return P.receive(project, os.path.basename(f), os.path.getsize(f), h.read)
try:
    H = Host(); P = A.Aparts(H); [FS.new(n) for n in ("One", "Two", "Three")]; f = film("Round and round", "203040", "d08030"); was = (A.print_of(f), os.stat(f).st_mtime_ns); looks = []; ask = A.Apart.ask; A.Apart.ask = lambda s, m, p, x, role: (looks.append(role), ask(s, m, p, x, role))[1]
    # ---------- given and looked at ----------
    a = give(P, "One", f); t("while it is looked at a copy lies in the app's memory, not in the project", len(films(places.STATE)) == 1 and not films(W_)); wait(lambda: H.done); d = A.HOME(a.id); S = os.listdir(os.path.join(d, "watch", "stills"))
    t("it is taken apart", H.done == ["One"] and P.of("One") is a and a.d["state"] == "done" and len(a.d["code"]["scenes"]) == 1, a.d.get("why"))
    t("then no copy of it is anywhere; his own film is as it was", not films(places.STATE) and not films(W_) and (A.print_of(f), os.stat(f).st_mtime_ns) == was)
    t("the project holds nothing of it but its name", not media(places.project("One")) and os.listdir(places.project("One")) and A.told("One")["title"] == "Round and round" and not os.path.exists(places.project("One", places.REFERENCES)), os.listdir(places.project("One")))
    t("what is kept is small: three pictures a second, any moment can still be seen", len(S) <= 14 and all(x.endswith(".webp") for x in S) and a.still(3.5)[:2] == b"\xff\xd8" and W.still(a.watch, .5).getpixel((9, 9)) != W.still(a.watch, 3.5).getpixel((9, 9)) and not a.view()["film"], S)
    t("sheets for the maker, one look closer, all that was found: from what is kept", a.pictures_at([.5, 3.5])[:2] == b"\xff\xd8" and a.closer([1], "what?") == "(stand-in)" and "MOMENT BY MOMENT" in a.found("picture"))
    P2 = A.Aparts(H); b = P2.of("One"); t("after a start of the app it is there again", b.d["state"] == "done" and b.d["rows"] == a.d["rows"] and b.view()["project"] == "One")
    # ---------- given again ----------
    n = len(looks); g = os.path.join(T, "another name.mp4"); shutil.copy(f, g); b = give(P, "Two", g); wait(lambda: len(H.done) == 2); t("the same film in another project, under another name: known, nothing is looked at again", H.done == ["One", "Two"] and len(looks) == n and b.d["rows"] == a.d["rows"] and not films(places.STATE), (H.done, len(looks) - n)); t("  ... each project says its own name of it, and what it cost stays with the one that paid", (b.d["video"]["title"], P.of("One").d["video"]["title"]) == ("another name", "Round and round"))
    b.paid("opus", 5); b.put("works", "maker", save=True); t("  ... what one project does with it the other does not see", A.told("Two")["credits"]["opus"] == 5 and not A.told("One").get("credits") and not P.of("One").d.get("maker"), A.told("One")); b.put("", "maker", save=True)
    # ---------- broken off ----------
    f3 = film("Three colours", "aa2020", "20aa20", "2020aa"); gate = threading.Event(); rw = A.read_writing; A.read_writing = lambda *k: (gate.wait(20), rw(*k))[1]; c = give(P, "Three", f3); wait(lambda: c.d.get("rows")); c.stop(); gate.set(); wait(lambda: not c.alive); t("stopped before all of it was read: its copy waits, to go on", c.d["state"] == "stopped" and len(films(places.STATE)) == 1, c.d["state"]); A.read_writing = rw
    hold = threading.Event(); quick = A.Apart.ask; A.Apart.ask = lambda s, *k: (hold.wait(20), quick(s, *k))[1]; P.go(c); wait(lambda: c.d.get("read")); t("a film that is being looked at is not begun twice", "taken apart in Three" in refused(lambda: give(P, "Two", f3)) and A.told("Two")["title"] == "another name" and "being taken apart" in refused(P.clear)); c.stop(); hold.set(); wait(lambda: not c.alive); A.Apart.ask = quick
    t("stopped after that: the copy goes at once", c.d["state"] == "stopped" and wait(lambda: not films(places.STATE), 5)); P = A.Aparts(H); c = P.of("Three"); P.go(c); wait(lambda: not c.alive); t("  ... and it goes on without the film", c.d["state"] == "done" and all(r.get("made") for r in c.d["rows"]), c.d.get("why"))
    e = os.path.join(A.HOME(), "arriving x"); os.makedirs(e); open(os.path.join(e, "video.mp4"), "w").close(); os.utime(e, (1, 1)); q = A.HOME("left"); os.makedirs(q); open(os.path.join(q, "video.mp4"), "w").close(); json.dump({"state": "stopped"}, open(os.path.join(q, "apart.json"), "w")); os.utime(os.path.join(q, "apart.json"), (1, 1)); A.tidy(); t("what a closed app left behind goes at a start", not films(places.STATE) and not os.path.exists(e)); shutil.rmtree(q)
    t("a file that is no video is refused and leaves nothing", "could not be read" in refused(lambda: P.receive("One", "x.mp4", 3, io.BytesIO(b"abc").read)) and not glob.glob(A.HOME("arriving*")) and A.told("One")["title"] == "Round and round")
    # ---------- the workflow says its name ----------
    import kit as K
    SL = {"word": {"is": "text", "most": 20, "what": "the word"}}; k = K.clean({"kind": "a stand-in", "shape": "wide", "told_by": "speech", "recording": True, "person": False, "windows": [{"x": 0, "y": 0, "w": 1, "h": 1}], "captions": {"on": False}, "music": {}, "world": None, "pieces": [{"name": "mark", "seat": "effects", "space": "film", "about": "a word", "when": "a word asks for it", "looks": "a white word", "seconds": 2, "slots": SL, "example": {"word": "hello"}, "hard": {"word": "twenty letters here"}}]}); FM.put("One", k); class_ = type("F", (), {"videos": lambda s: [], "aparts": P})(); v = PF.view(class_, "One")["files"]
    t("the page Files: no reference videos, only the name of the one the workflow was made from", v["from"] == "Round and round" and "references" not in v and "references" not in v["room"], v["room"]); shutil.copy(f3, g3 := os.path.join(T, "The third.mp4")); give(P, "One", g3); wait(lambda: not P.of("One").alive); v = PF.view(class_, "One")["files"]; t("  ... another video is given: the workflow that stands still names its own", v["from"] == "Round and round" and P.of("One").d["video"]["title"] == "The third"); time.sleep(1.1); FM.put("One", k); v = PF.view(class_, "One")["files"]; t("  ... made anew: the new name, and the earlier workflow keeps the old one", v["from"] == "The third" and [x["from"] for x in v["earlier"]] == ["Round and round"], (v["from"], v["earlier"])); FM.bring_back("One", v["earlier"][0]["file"]); v = PF.view(class_, "One")["files"]; t("  ... brought back, each name goes with its workflow", v["from"] == "Round and round" and [x["from"] for x in v["earlier"]] == ["The third"] and FS.read("One")["trusted"])
    # ---------- cleared ----------
    L = P.kept(); t("what is remembered is told with its size", len(L) == 2 and all(0 < x["size"] < 3e6 and x["title"] for x in L), L); P.clear(); t("cleared: nothing is left, the workflow and its name stay", not os.listdir(A.HOME()) and P.of("One") is None and PF.view(class_, "One")["files"]["from"] == "Round and round" and FS.read("One")["agents"]); n = len(looks); give(P, "One", f); wait(lambda: not P.of("One").alive); t("given again after that: looked at anew", len(looks) > n and P.of("One").d["state"] == "done")
    # ---------- from before ----------
    P.clear(); R = os.path.join(places.DATA, "References"); own = places.project("Two", places.REFERENCES); os.makedirs(R)
    def before(top, name, film_, **more):
        d = os.path.join(top, name); os.makedirs(os.path.join(d, "watch", "stills")); shutil.copy(film_, os.path.join(d, "video.mp4")); subprocess.run(["ffmpeg", "-v", "error", "-i", film_, "-vf", f"fps={W.STILLS}", os.path.join(d, "watch", "stills", "%05d.jpg")], check=True); json.dump({"id": "abc" + name[:1], "project": "Two", "file": "video.mp4", "video": {"title": name, "seconds": 4}, "state": "done", "rows": [], "given": 5, "credits": {"opus": 7}, **more}, open(os.path.join(d, "apart.json"), "w")); return d
    os.remove(places.project("Two", A.FROM)); os.makedirs(os.path.join(R, "deep")); shutil.copy(f, os.path.join(R, "deep", "my film.mp4")); mine = os.stat(os.path.join(R, "deep", "my film.mp4")).st_mtime_ns; before(own, "Known", f, given=9, made={"at": 1}); before(own, "Only one", f3); FM.put("Two", k); d2 = FS.read("Two"); d2.pop("made_from", None); FS.write("Two", d2); did = A.bring(); A.tidy()
    t("from before: the copy whose film lies in References is gone, that film untouched", not media(places.project("Two")) and not os.path.exists(own) and os.stat(os.path.join(R, "deep", "my film.mp4")).st_mtime_ns == mine, did); t("  ... a film that lay nowhere else is not lost", [os.path.basename(x) for x in films(R)] and sorted(os.path.basename(x) for x in films(R)) == ["Only one.mp4", "my film.mp4"] and A.print_of(os.path.join(R, "Only one.mp4")) == A.print_of(f3), films(R))
    P = A.Aparts(H); b = P.of("Two"); t("  ... what was found is there, small, for the project and for whoever gives the film again", b.id == A.print_of(f) and b.d["credits"]["opus"] == 7 and all(x.endswith(".webp") for x in os.listdir(os.path.join(b.watch, "stills"))) and A.found_in(A.print_of(f3))["state"] == "done" and not films(A.HOME())); t("  ... and its workflow says the name", FS.read("Two")["made_from"] == "Known" and FS.read("Two")["trusted"]); t("  ... done once", A.bring() == [] and len(films(R)) == 2); A.tidy()
    os.remove(places.project("Three", A.FROM)); d3 = before(A.HOME(), "Oldest", f3, project="three"); shutil.rmtree(A.HOME(A.print_of(f3))); A.bring(); A.tidy(); t("the oldest kind, whole in the memory, goes the same way", P.of("Three") and P.of("Three").d["video"]["title"] == "Oldest" and not os.path.exists(d3) and not films(A.HOME())); d3 = before(A.HOME(), "Quiet", f3, project="Three", id="Quiet"); os.remove(os.path.join(d3, "video.mp4")); A.bring(); t("  ... also when its film was gone already: what was found stays", A.found_in("Quiet").get("state") == "done" and "project" not in A.found_in("Quiet"))
    # ---------- out of the trash ----------
    before(places.project("Three", places.REFERENCES), "Back", f, id="b"); t0 = A.told("Three")["title"]; A.bring("Three"); t("a project that comes back out of the trash with such a copy: the same, and the video it has now stays its own", not films(places.project("Three")) and A.told("Three")["title"] == t0)
except Exception as e: import traceback; traceback.print_exc(); t(f"the check broke off: {e!r}", False)
print(f"{good} passed, {bad} failed"); sys.stdout.flush(); time.sleep(.5); shutil.rmtree(T, ignore_errors=True); os._exit(1 if bad else 0)
