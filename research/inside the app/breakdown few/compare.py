# Opus's film above, this workflow's film below, one pair for every second: python compare.py <A|B> [version]
import glob, os, subprocess, sys; sys.path.insert(0, "engine"); sys.stdout.reconfigure(encoding="utf-8")
import bench as B
k = sys.argv[1]; o, m = {"A": ("two_astronauts", "two_astronauts_few"), "B": ("daniel_speaks", "daniel_speaks_few")}[k]; root = os.path.join("cache", "talk short")
new = lambda n: max(glob.glob(os.path.join(root, n, "maker", "films", "*.mp4")), key=os.path.getmtime)
O, M = new(o), new(m) if len(sys.argv) < 3 else os.path.join(root, m, "maker", "films", f"film v{sys.argv[2]}.mp4"); out = os.path.join(root, "compare few"); T = os.path.join(out, "t"); os.makedirs(T, exist_ok=True); L = {}
for who, f in (("o", O), ("m", M)):
    for x in glob.glob(os.path.join(T, who + "*.jpg")): os.remove(x)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "0.5", "-i", f, "-vf", "fps=1", "-q:v", "3", "-threads", "4", os.path.join(T, who + "%03d.jpg")]); L[who] = sorted(glob.glob(os.path.join(T, who + "*.jpg")))
n = max(map(len, L.values())); cols, per, w = (6, 18, 320) if k == "A" else (10, 20, 192); print(O, "|", M)
for p in range(0, n, per):
    rows = []
    for i in range(p, min(n, p + per), cols):
        for who, name in (("o", "Opus"), ("m", "Sonnet")): rows.append([(f, f"{name} {j}.5 s") for j, f in list(enumerate(L[who]))[i:i + cols]])
    f = os.path.join(out, f"{k} {os.path.basename(M)[:-4]}, part {p // per + 1}.jpg"); B.board([r for r in rows if r], cols, w).save(f, quality=85); print(f)
