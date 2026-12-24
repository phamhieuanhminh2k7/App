"""TEST MATERIAL for the first built workflow: the person's long film is finished, not raw. This takes out of it (1) the talk at the table WITHOUT the cutaways he laid over it himself (whole sentences in which every looked-at
picture is the table), joined to one "raw" talk, and (2) single shots from elsewhere in the film, as "your other clips". Nothing is made up; it is said in NOT PROVEN.md."""
import glob, json, os, subprocess, sys
W = "C:/Users/Quan/raw-work/from a reference"; O = W + "/given/shifter"; SRC = glob.glob("C:/Users/Quan/raw-work/creators/shifter/0b0ed890*.mp4")[0]; T = json.load(open(glob.glob("C:/Users/Quan/raw-work/look/shifter/0b0ed890*.words.json")[0]))
sys.path.insert(0, "C:/Users/Quan/raw-work/lib")
import numpy as np, cv2
def frames(fps, w, h):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-threads", "6", "-i", SRC, "-an", "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:"], stdout=subprocess.PIPE); n = w * h * 3; out = []
    while len(b := p.stdout.read(n)) == n: out.append(np.frombuffer(b, np.uint8).reshape(h, w, 3))
    return out
R = 10; F = frames(R, 64, 36); d = np.array([0] + [np.abs(a.astype(int) - b).mean() for a, b in zip(F, F[1:])]); cut = [0] + [i for i in range(1, len(d)) if d[i] > 14 and d[i] > 2.2 * np.median(d[max(0, i - 6):i + 7])] + [len(F)]
edge = lambda f: f[:14].astype(int); REF = [edge(F[int(t * R)]) for t in (290, 130, 160, 355)]; table = [min(np.abs(edge(f) - r).mean() for r in REF) < 16 for f in F]
S, c = [], []
for q in T:
    c.append(q)
    if q[0][-1] in ".?!": S.append((c[0][1], c[-1][2], " ".join(x[0] for x in c))); c = []
keep = [s for s in S if 118 < s[0] < 372 and all(table[int(max(0, s[0] - .1) * R):int((s[1] + .1) * R) + 1])]
J = []
for a, b, t in keep:
    if J and a - J[-1][1] < 1.2 and all(table[int(J[-1][1] * R):int(a * R)]): J[-1][1] = b; J[-1][2] += " " + t
    else: J.append([a, b, t])
print("talk:", [(round(a, 1), round(b, 1)) for a, b, _ in J], round(sum(b - a for a, b, _ in J)), "s"); print(" / ".join(t for *_, t in J))
def cutout(a, b, to, sound=True): subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-threads", "6", "-ss", f"{a:.3f}", "-i", SRC, "-t", f"{b - a:.3f}", *([] if sound else ["-an"]), "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", to], check=True)
P = []
for k, (a, b, _) in enumerate(J): P.append(f"{O}/part{k}.mp4"); cutout(max(0, a - .12), b + .2, P[-1])
open(O + "/parts.txt", "w").write("".join(f"file '{p}'\n" for p in P)); subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", O + "/parts.txt", "-c", "copy", O + "/talk.mp4"], check=True); [os.remove(p) for p in P]
n = 0
for t in (2, 12, 18, 26, 61, 76, 82, 140, 155, 186, 249, 262, 270, 381, 393, 455, 461, 476, 496, 561, 591, 596, 621, 632, 641, 646, 655, 666, 675, 701, 751):
    i = int(t * R); a = max(x for x in cut if x <= i); b = min(x for x in cut if x > i)
    if b - a < 14: print("too short", t); continue
    n += 1; cutout(a / R + .1, min(b / R - .15, a / R + 6), f"{O}/clips/clip {n:02}.mp4", False)
print(n, "clips"); G = []
for f in sorted(glob.glob(O + "/clips/*.mp4")): v = cv2.VideoCapture(f); m = int(v.get(7)); v.set(1, m // 2); ok, im = v.read(); im = cv2.resize(im, (420, 236)); cv2.rectangle(im, (0, 0), (46, 30), (0, 0, 0), -1); cv2.putText(im, f[-6:-4], (5, 23), 0, .8, (0, 255, 255), 2); G.append(im)
while len(G) % 4: G.append(np.zeros_like(G[0]))
half = (len(G) // 4 + 1) // 2 * 4
for k, L in enumerate((G[:half], G[half:]), 1): cv2.imwrite(f"{O}/clips sheet {k}.jpg", np.vstack([np.hstack(L[i:i + 4]) for i in range(0, len(L), 4)]))
E2 = {**os.environ, "PYTHONIOENCODING": "utf-8"}
subprocess.run([sys.executable, "research/raw to short/kit/see.py", O + "/talk.mp4", O + "/SEEN"], check=True, env=E2); subprocess.run([sys.executable, "research/raw to short/pack/reading.py", "stills", O + "/SEEN"], check=True, env=E2); print("DONE")
