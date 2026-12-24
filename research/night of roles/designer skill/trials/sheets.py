# Stills a few a second from our own reference videos, laid into sheets with their seconds. ffmpeg only inside the app's heavy lock, short turns.
import os, sys, json, glob, shutil, tempfile
sys.path.insert(0, "engine")
import safe, programs
from PIL import Image, ImageDraw, ImageFont
HERE = "research/night of roles/designer skill/trials/refs"
REFS = {"A": "research/kinds by skill/words on screen/remake/hero/remake voice.mp4",
        "B": "research/workers by role/among us wave 3/best.mp4",
        "C": "research/kinds by skill/data story/remake/poster/film voice.mp4"}
FPS = {"A": 3, "B": 2, "C": 2}
def words(name):
    if name == "A": return json.load(open("research/kinds by skill/words on screen/remake/times.json", encoding="utf-8"))["words"]
    if name == "C": return [w for l in json.load(open("research/kinds by skill/data story/remake/words.json", encoding="utf-8"))["lines"] for w in l["words"]]
    return []
font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17)
for name, video in REFS.items():
    out = f"{HERE}/{name}"; os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="stills_"); fps = FPS[name]
    with safe.heavy(f"designer skill: small stills {name}"):
        r = programs.run(["ffmpeg", "-v", "error", "-threads", "2", "-i", video, "-vf", f"fps={fps},scale=216:-2", "-threads", "2", f"{tmp}/%04d.png"], 300)
    assert r.returncode == 0, r.stderr
    files = sorted(glob.glob(f"{tmp}/*.png")); w, h = Image.open(files[0]).size; cols, rows = 8, 4
    for k in range(0, len(files), cols * rows):
        sheet = Image.new("RGB", (cols * (w + 4), rows * (h + 22)), (128, 0, 128)); d = ImageDraw.Draw(sheet)
        for i, f in enumerate(files[k:k + cols * rows]):
            x, y = i % cols * (w + 4), i // cols * (h + 22)
            sheet.paste(Image.open(f), (x, y + 20)); d.text((x + 4, y + 1), f"{(k + i + 0.5) / fps:.1f} s", font=font, fill=(255, 255, 255))
        sheet.save(f"{out}/sheet {k // (cols * rows) + 1}.png")
    shutil.rmtree(tmp)
    ws = words(name)
    text = "\n".join(f"{i+1}\t{x['s']:.2f}\t{x['e']:.2f}\t{x['w']}" for i, x in enumerate(ws))
    open(f"{out}/words.txt", "w", encoding="utf-8").write(("n\tstart\tend\tword\n" + text + "\n") if ws else "This reference has no spoken words: it is silent.\n")
    print(name, len(files), "stills", len(ws), "words", w, h, flush=True)
