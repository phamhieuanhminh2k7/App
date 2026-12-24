# Run from the app's folder: python .claude/skills/designer/measure.py <folder with sheet 1.png ... and words.txt> [scratch folder]
# Cuts the sheets back into stills, prints the seconds where the picture changes much, the longest quiet stretch and the main colours.
# Sheets: 8 columns, 4 rows, 4 px gap, a 20 px label above each still (another layout: give --cols --rows --gap --label).
import sys, glob, os, re, collections
from PIL import Image, ImageChops, ImageStat
a = [x for x in sys.argv[1:] if not x.startswith("--")]
at = [float(v) for x in sys.argv[1:] if x.startswith("--at=") for v in x[5:].split(",")]
opt = {k: int(v) for k, v in (x[2:].split("=") for x in sys.argv[1:] if x.startswith("--") and not x.startswith("--at="))}
cols, rows, gap, label = opt.get("cols", 8), opt.get("rows", 4), opt.get("gap", 4), opt.get("label", 20)
fps = opt.get("fps", 0)
if not fps: sys.exit("say --fps=2 (the stills' rate)")
stills = []
wf = os.path.join(a[0], "words.txt")
if os.path.isfile(wf):
    rows_ = [l.split("\t") for l in open(wf, encoding="utf-8").read().splitlines()[1:] if "\t" in l]
    if rows_ and len({r[1] for r in rows_}) < 2: print("WARNING: the words have no real seconds; ask for them, or read phrase times off the captions and mark them +/- half a second")
for f in sorted(glob.glob(os.path.join(a[0], "sheet *.png")), key=lambda p: int(re.findall(r"\d+", os.path.basename(p))[0])):
    s = Image.open(f).convert("RGB"); w, h = s.width // cols - gap, s.height // rows - label - 2
    for i in range(cols * rows):
        c = s.crop((i % cols * (w + gap), i // cols * (h + label + 2) + label, i % cols * (w + gap) + w, i // cols * (h + label + 2) + label + h))
        if c.getcolors(4) and c.getpixel((0, 0)) == (128, 0, 128): continue          # an empty cell
        stills.append(c)
diff = [sum(ImageStat.Stat(ImageChops.difference(x, y)).mean) / 3 for x, y in zip(stills, stills[1:])]
print("stills", len(stills), "size", stills[0].size)
print("big changes at s:", " ".join(f"{(i + 1.5) / fps:.1f}" for i, d in enumerate(diff) if d > 12))
run = best = end = 0
for i, d in enumerate(diff):
    run = run + 1 if d < 0.6 else 0
    if run > best: best, end = run, i
print(f"longest quiet stretch: {best / fps:.1f} s, ending at {(end + 1.5) / fps:.1f} s")
count = collections.Counter()
exact = collections.defaultdict(collections.Counter)                          # grouped by near colour, each group named by its commonest exact one
for c in stills:
    for n, col in c.resize((54, 96), Image.NEAREST).getcolors(54 * 96):
        key = tuple(v // 16 for v in col); count[key] += n; exact[key][col] += n
total = sum(count.values())
print("colours:", " ".join("#%02X%02X%02X" % exact[k].most_common(1)[0][0] + f":{100 * n / total:.1f}%" for k, n in count.most_common(12)))
if len(a) > 1:
    os.makedirs(a[1], exist_ok=True)
    for i in ([min(len(stills) - 1, max(0, int(t * fps))) for t in at] or range(0, len(stills), max(1, len(stills) // 8))): stills[i].resize((stills[i].width * 3, stills[i].height * 3)).save(os.path.join(a[1], f"big {(i + .5) / fps:.1f}.png"))
