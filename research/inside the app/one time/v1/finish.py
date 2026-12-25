"""Subtitles in the game's own letters over the pictures, the workflow's voice under them. finish.py out.mp4"""
import re, subprocess, sys
from PIL import Image
from kit import OUT, os
HERE = os.path.dirname(os.path.abspath(__file__)); N, S, Y = 1035, 8, 690             # pictures, one point of a letter in pixels, the middle of the line
VOICE = "cache/inside the app/user/projects/what_your_inventory_really_weighs/flow/mc/voice aaa760b9.wav"
F = Image.open(os.path.join(HERE, "ascii.png")).convert("RGBA"); C = F.width // 16
def glyph(c):
    i = ord(c); g = F.crop((i % 16 * C, i // 16 * C, i % 16 * C + C, i // 16 * C + C)).getchannel("A"); b = g.getbbox(); return g.crop((b[0], 0, b[2], C)) if b else Image.new("L", (3, C), 0)
def text(t):
    G = [glyph(c) for c in t]; w = sum(g.width + 1 for g in G); m = Image.new("L", (w + 3, C + 3), 0); x = 1
    for g in G: m.paste(g, (x, 1)); x += g.width + 1
    s = min(S, 640 // m.width); m = m.resize((m.width * s, m.height * s), Image.NEAREST); im = Image.new("RGBA", m.size, (0, 0, 0, 0)); k = Image.new("RGBA", m.size, (15, 15, 15, 255))
    for dx in (-s, 0, s, 2 * s if 0 else s):
        for dy in (-s, 0, s): im.paste(k, (dx, dy), m)
    im.paste(Image.new("RGBA", m.size, (255, 255, 255, 255)), (0, 0), m); return im
W = [(w, int(p)) for l in open("research/inside the app/user/topics/1 seconds.txt", encoding="utf-8") if l.startswith("Line") for w, p in re.findall(r"(\S+)@(\d+)", l)]
E = [int(re.search(r"-(\d+):", l)[1]) for l in open("research/inside the app/user/topics/1 seconds.txt", encoding="utf-8") if l.startswith("Line")]
L, i = [], 0
while i < len(W):
    w, a = W[i]; two = i + 1 < len(W) and w[-1] not in ".,?!" and len(w) + len(W[i+1][0]) <= 11; j = i + (2 if two else 1)
    end = min([W[j][1] if j < len(W) else N + 1] + [e + 8 for e in E if e >= a][:1]); L.append((a, end, " ".join(x[0] for x in W[i:j]).rstrip(",."))); i = j
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-threads", "6", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "720x1280", "-r", "30", "-i", "-", "-i", VOICE, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", sys.argv[1]], stdin=subprocess.PIPE)
T = {t: text(t) for _, _, t in L}
for f in range(1, N + 1):
    im = Image.open(os.path.join(OUT, f"f{f:05d}.png")).convert("RGB")
    for a, b, t in L:
        if a <= f < b: g = T[t]; im.paste(g, (360 - g.width // 2, Y - g.height // 2), g)
    p.stdin.write(im.tobytes())
QUESTION = sys.argv[2] if len(sys.argv) > 2 else ""                             # from now on every video ends with a question on screen: the last picture stays 1.5 seconds
if QUESTION:
    for i, l in enumerate(QUESTION.split("|")): g = text(l); im.paste(g, (360 - g.width // 2, 960 + 100 * i), g)
    for _ in range(45): p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print(sys.argv[1], len(L), "subtitles")
