# The material of a free stand-in run of a skill in a project (tools/test_skills.py and tools/test_pages.mjs use it). Nothing is paid,
# nothing is downloaded, no sound is made: the recording is a picture-only test pattern drawn by ffmpeg, the voice takes are three real
# takes the voice service made earlier (copied from the app's cache of voices), the agents are stand-ins (SKILL_STAND_IN).
#   python tools/project_standin.py <box folder>              -> writes the recording, its notes and the stand-ins' answers; prints JSON
#   python tools/project_standin.py <box folder> <work folder> [--approved]   -> also fills a project's work folder (script, voice file, takes)
import os, sys, json, glob, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE)
LINES = [("Hook", "Scientists call it CONTAGIOUS YAWNING."), ("Story", "SEE: your brain spots a yawn."), ("End", "About half of adults catch it within 5 MINUTES.")]
STATE = """# The game
## Players
| Colour | Name |
## Second by second
| Time | Room | Place | Me | Near | Seen | Heard | What happens |
|---|---|---|---|---|---|---|---|
""" + "".join(f"| 0:{s:02d} | Cafeteria | Cafeteria | walks | Lime | - | - | {'the game starts' if s == 1 else 'Lime walks'} |\n" for s in range(1, 30))
SCRIPT = "# I knew it\nTitle on the card at the top: \"I knew it\"\n## 1 Hook (sure)\nScientists call it contagious yawning.\n## Cuts\n- 2-12 (c1): the start\n- 14-24 (c2): the walk\n## Real events told\n- 1 (part 1, c1): the game starts\n## Side footage\n- colour: Rose\n- none\nNever shown: nothing\n"
SLOTS = "\n".join(json.dumps(x) for x in ({"t": 0, "kind": "footage", "from": 2, "to": 5, "note": "the start"}, {"t": 3, "kind": "footage", "from": 6, "to": 9, "note": "lime"}, {"t": 6, "kind": "footage", "from": 14, "to": 17, "note": "the walk"}))
ANSWERS = {"allocator": SLOTS, "effects": "The camera follows the walk. Nothing else was needed.", "animator": "Nothing to animate.", "finisher": "The captions and the music are fine as laid.",
           "workflow_reviewer": json.dumps({"feedback": "Nothing to send back.", "issues": []}), "final_reviewer": json.dumps({"feedback": "A clean short test video.", "issues": []})}

def main_app():
    """the app's main folder (a worktree has no cache of its own)"""
    try: c = subprocess.run(["git", "-C", APP, "rev-parse", "--git-common-dir"], capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError): return APP
    return os.path.dirname(os.path.abspath(os.path.join(APP, c))) if c else APP
def takes():
    """the real takes of the three lines, from a cache of voices -> [file] or None"""
    for root in dict.fromkeys((APP, main_app())):
        found = {}
        for j in glob.glob(os.path.join(root, "cache", "voices", "*.json")):
            if j.endswith(".words.json"): continue                           # the word times beside a take are not takes
            try: t = json.load(open(j, encoding="utf-8")).get("text")
            except (OSError, ValueError, AttributeError): continue      # <take>.words.json is a list, not a take
            w = j[:-5] + ".wav"
            for k, (_, say) in enumerate(LINES):
                if t == say and os.path.isfile(w) and os.path.getsize(w) > 20000: found.setdefault(k, w)
        if len(found) == len(LINES): return [found[k] for k in range(len(LINES))]
    return None
def ready():
    """-> why it cannot be done, or "" """
    if not shutil.which("ffmpeg"): return "no ffmpeg"
    if not takes(): return "no real voice takes of the three test lines in the cache of voices"
    if not os.path.isdir(os.path.join(APP, "example", "i_solved_it")): return "no example/i_solved_it (the looks a new video takes over)"
    try: import faster_whisper  # noqa: F401
    except ImportError: return "no speech-to-text on this PC"
    return ""
def box(folder):
    """the recording (a 30 s test pattern without sound), its notes beside it, the stand-ins' answers -> {recording, state, answers}"""
    os.makedirs(folder, exist_ok=True); rec = os.path.join(folder, "test game.mp4"); st = os.path.join(folder, "test game - state.md"); ans = os.path.join(folder, "stand-in answers.json")
    if not os.path.isfile(rec): subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30:duration=30", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-an", rec], check=True, timeout=300)
    open(st, "w", encoding="utf-8").write(STATE); json.dump(ANSWERS, open(ans, "w", encoding="utf-8"), ensure_ascii=False)
    return {"recording": rec.replace("\\", "/"), "state": st.replace("\\", "/"), "answers": ans.replace("\\", "/")}
def work(folder, approved=False):
    """a project's work folder: the script (approved or not), the voice file, the three takes"""
    for d in ("script", "voice"): os.makedirs(os.path.join(folder, d), exist_ok=True)
    open(os.path.join(folder, "script", "1 - script to approve.md"), "w", encoding="utf-8").write(SCRIPT)
    if approved: open(os.path.join(folder, "script", "approved.txt"), "w", encoding="utf-8").write("1 - script to approve.md\n")
    open(os.path.join(folder, "script", "2 - voice.md"), "w", encoding="utf-8").write("".join(f"## {n} {h}\nSay: {s}\nHow: plain\nPace: 0\nGap: 0.2\n\n" for n, (h, s) in enumerate(LINES, 1)))
    for n, f in enumerate(takes(), 1): shutil.copyfile(f, os.path.join(folder, "voice", f"line{n:02d}.wav"))
    return folder

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    why = ready()
    if why: print(json.dumps({"skip": why})); sys.exit(0)
    out = box(a[0])
    if len(a) > 1: out["work"] = work(a[1], "--approved" in sys.argv).replace("\\", "/")
    print(json.dumps(out))
