import os, json, glob, shutil, tempfile, sys
exec(open("research/night of roles/designer skill/trials/sheets.py", encoding="utf-8").read().split("REFS = ")[0])
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17)
S = "research/kinds by skill/data story/from skill"
JOBS = [("D", "research/kinds by skill/screen tutorial/remake/model v2/film.mp4", None)] + [(f"E/video {i}", f"{S}/{n}/out/film.mp4", f"{S}/{n}/words.json") for i, n in ((1, "sonnet 1"), (2, "sonnet 2"), (3, "haiku 1"))]
for name, video, wj in JOBS:
    out = f"{HERE}/{name}"; os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp(prefix="stills_")
    with safe.heavy(f"designer skill: small stills {name}"):
        r = programs.run(["ffmpeg", "-v", "error", "-threads", "2", "-i", video, "-vf", "fps=2,scale=216:-2", f"{tmp}/%04d.png"], 300)
    assert r.returncode == 0, r.stderr
    files = sorted(glob.glob(f"{tmp}/*.png")); w, h = Image.open(files[0]).size
    for k in range(0, len(files), 32):
        sheet = Image.new("RGB", (8 * (w + 4), 4 * (h + 22)), (128, 0, 128)); d = ImageDraw.Draw(sheet)
        for i, f in enumerate(files[k:k + 32]):
            x, y = i % 8 * (w + 4), i // 8 * (h + 22); sheet.paste(Image.open(f), (x, y + 20)); d.text((x + 4, y + 1), f"{(k + i + 0.5) / 2:.1f} s", font=font, fill=(255, 255, 255))
        sheet.save(f"{out}/sheet {k // 32 + 1}.png")
    shutil.rmtree(tmp)
    ws = []
    if wj:
        d = json.load(open(wj, encoding="utf-8")); ws = d.get("words") or [x for l in d.get("lines", []) for x in l.get("words", [])]
    text = "n\tstart\tend\tword\n" + "".join(f"{i+1}\t{x.get('s', x.get('start',0)):.2f}\t{x.get('e', x.get('end',0)):.2f}\t{x.get('w', x.get('word',''))}\n" for i, x in enumerate(ws))
    open(f"{out}/words.txt", "w", encoding="utf-8").write(text if ws else "This reference has no spoken words: it is silent.\n")
    print(name, len(files), "stills", len(ws), "words", flush=True)
