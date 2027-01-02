# The film studio for the agents (the tool "studio" in hand_tools.py): films a plain text, film.txt, in a hidden browser with Minecraft's look, without the game. The studio itself: studio/ (how it works: for the builders/notes/THE FILM STUDIO, TECHNICAL.md; what an agent is told: studio/GUIDE.md).
# Its data (block pictures, movements, the wardrobe) lie in <data>\Studio: they belong to other people or are big, so they are never in the app's folder. The block pictures are taken once from the game on this PC.
import os, re, sys, glob, json, shutil, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); HOME = os.path.join(APP, "studio")
import places, safe
DO = ("guide", "look", "draft", "film", "still", "check", "aim", "log", "names", "people"); MINUTES = {"film": 60, "draft": 20}
ROOM = {"film": "studio", "draft": "studio", "look": "look", "still": "look", "aim": "look"}      # what each holds (engine/safe.py SORTS): a hidden browser takes 3 to 4 GB also for one picture, so looks stand in the line too (the night of 1 January 2027: 97 % of the memory)
def data(): return os.path.join(places.DATA, "Studio")
def game():
    """the newest game on this PC -> its jar, "" when there is none"""
    J = [j for j in glob.glob(os.path.join(os.environ.get("APPDATA") or "", ".minecraft", "versions", "*", "*.jar")) if re.fullmatch(r"\d+(\.\d+)+", os.path.basename(j)[:-4])]
    return max(J, key=lambda j: [int(x) for x in os.path.basename(j)[:-4].split(".")]) if J else ""
def ready():
    """the block pictures are there, or are taken from the game now"""
    p = os.path.join(data(), "packs", "minecraft")
    if not os.path.isfile(os.path.join(p, "blocks.json")):
        j = game()
        if not j: raise ValueError("the studio has no block pictures yet, and no Minecraft (Java) is installed on this PC to take them from")
        os.makedirs(p, exist_ok=True); r = subprocess.run([python(), os.path.join(HOME, "take", "blocks.py"), j, p], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
        if r.returncode: raise ValueError("the block pictures could not be taken from the game: " + r.stderr[-300:])
        m = os.path.join(data(), "more", "trenchline")                         # what the game does not have: sandbags, barbed wire, trench boards (a free mod, MIT)
        if os.path.isdir(m): subprocess.run([python(), os.path.join(HOME, "take", "more.py"), m, p], capture_output=True, timeout=300)
    if not os.path.isfile(os.path.join(data(), "motion", "motion.bin")): raise ValueError(f"the studio's movements are missing in {data()}\\motion")
def python(): return sys.executable.replace("pythonw.exe", "python.exe")
def casts(project):
    """the people this project's own agents made; the studio's wardrobe is there for everybody"""
    return sorted(d for d in glob.glob(places.project(project, places.CODE, "*", "cast")) if os.path.isdir(d)) if project else []
def guide(): return open(os.path.join(HOME, "GUIDE.md"), encoding="utf-8").read()
def run(do, project, folder, film="film.txt", more=()):
    """-> what it says; the files lie beside the film script"""
    ready(); env = {**os.environ, "STUDIO_DATA": data(), "STUDIO_CAST": ";".join(casts(project)), "FFMPEG": shutil.which("ffmpeg") or "ffmpeg"}; f = film if os.path.isabs(film) else os.path.join(folder, film)
    if do == "people": cmd = [python(), os.path.join(HOME, "wardrobe", "wardrobe.py"), *more]
    else: cmd = ["node", "--no-warnings", os.path.join(HOME, "studio.mjs"), do, *([f] if do != "names" else []), *more]
    def work(h=None):
        p = subprocess.Popen([str(x) for x in cmd], cwd=folder, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
        if h: h.started(p)                                                     # its memory is measured, so the next one knows what it takes
        try: out, err = p.communicate(timeout=MINUTES.get(do, 10) * 60)
        except BaseException: p.kill(); p.communicate(); raise
        return subprocess.CompletedProcess(cmd, p.returncode, out, err)
    if do in ROOM:
        with safe.heavy("filming in the studio" if do in MINUTES else "a look in the studio", sort=ROOM[do]) as h: r = work(h)
    else: r = work()
    if r.returncode: raise ValueError((r.stderr or r.stdout).strip()[-1500:] or "the studio stopped without a word")
    return r.stdout.strip()
