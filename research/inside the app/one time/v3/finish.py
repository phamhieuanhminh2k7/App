"""Subtitles and measures in the game's own letters over the filmed pictures, the voice under them, the sheet."""
import glob, subprocess, zipfile, io
from PIL import Image, ImageDraw
from multiprocessing import Pool
import shots as Q
from kit import *
Z_ = glob.glob(os.path.expanduser("~/.gradle/caches/fabric-loom/26.4.1/minecraft-client.jar"))[0]
FONT = Image.open(io.BytesIO(zipfile.ZipFile(Z_).read("assets/minecraft/textures/font/ascii.png"))).convert("RGBA").split()[3]
U = FONT.width // 16
def glyph(ch):
    i = 0xF8 if ch == "°" else ord(ch); g = FONT.crop((i % 16 * U, i // 16 * U, i % 16 * U + U, i // 16 * U + U)); b = g.getbbox(); return g, (b[2] if b else 3)
def write(s, px, color="white"):
    """The text as a picture: px screen points per font point, with a dark shadow and rim."""
    ws = [glyph(c) for c in s]; w = sum(a[1] + 1 for a in ws); m = Image.new("L", (w + 1, U + 1)); x = 0
    for g, k in ws: m.paste(g.crop((0, 0, k, U)), (x, 0)); x += k + 1
    m = m.resize((round(m.width * px), round(m.height * px)), Image.NEAREST); p = max(2, round(px)); im = Image.new("RGBA", (m.width + 3 * p, m.height + 3 * p))
    dark = Image.new("RGBA", m.size, (20, 20, 24, 255))
    for dx in (0, p, 2 * p):
        for dy in (0, p, 2 * p): im.paste(dark, (dx, dy), m)
    im.paste(Image.new("RGBA", m.size, color), (p, p), m); return im
def groups():
    out = []
    for li, line in enumerate(T):
        g = []
        for i, (w, n) in enumerate(line):
            if g and (len(g) >= 2 or len(" ".join(q[0] for q in g) + " " + w) > 12 or g[-1][0][-1] in ".,"): out.append(g); g = []
            g.append((w, n))
        out.append(g)
    r = []
    for k, g in enumerate(out): e = out[k + 1][0][1] if k + 1 < len(out) else END + 1; r.append((g[0][1], min(e, g[-1][1] + 26), " ".join(w for w, _ in g).rstrip(".,")))
    return r
GR = groups(); CAM = {}
for s in Q.SH:
    sc = Scene(s.o, s.light)
    for f in range(s.a, s.b + 1): CAM[f] = s.draw(f, sc)
SUB = 640                                               # the middle of the subtitles (was 778)
def paint(f, src=None):
    im = Image.open(src or f"{OUT}/full/f{f:05d}.png").convert("RGB"); d = ImageDraw.Draw(im); c, fov = CAM[f]
    for l in Q.LAB.get(f, []):
        if l[0] == "text":
            _, p, s, k, *col = l
            if k <= .05: continue
            t = write(s, 6.4 * k, col[0] if col else "white"); x, y = project(c, fov, p); x = clamp(x, t.width / 2 + 24, 696 - t.width / 2); y = clamp(y, 150, 1100); y = SUB + 98 if SUB - 100 < y < 870 else y; im.paste(t, (round(x - t.width / 2), round(y - t.height / 2)), t)
        else:
            _, a, b, s = l; (x0, y0), (x1, y1) = project(c, fov, a), project(c, fov, b); n = math.hypot(x1 - x0, y1 - y0)
            if n < 6: continue
            px, py = -(y1 - y0) / n * 13, (x1 - x0) / n * 13
            for col, w in (((20, 20, 24), 13), ((255, 255, 255), 6)):
                d.line([(x0, y0), (x1, y1)], fill=col, width=w)
                for x, y in ((x0, y0), (x1, y1)): d.line([(x - px, y - py), (x + px, y + py)], fill=col, width=w)
            t = write(s, 5.6); vert = abs(y1 - y0) > abs(x1 - x0); mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            q = (mx + 22, my - t.height / 2) if vert else (mx - t.width / 2, my - t.height - 18)
            im.paste(t, (round(clamp(q[0], 10, 710 - t.width)), round(q[1])), t)
    for a, b, s in GR:
        if a <= f < b:
            k = 1 + .16 * max(0, 1 - (f - a) / 4); px = min(8.0, 640 / (len(s) * 6)) * k; t = write(s, px); im.paste(t, (360 - t.width // 2, SUB - t.height // 2), t)
    im.save(f"{OUT}/done/f{f:05d}.png", compress_level=1); return f
if __name__ == "__main__":
    os.makedirs(OUT + "/done", exist_ok=True); missing = [f for f in range(1, END + 1) if not os.path.exists(f"{OUT}/full/f{f:05d}.png")]; print("missing", missing[:20], len(missing)); assert not missing
    with Pool(6) as p: p.map(paint, range(1, END + 1), chunksize=20)
    voice = sys.argv[1] if len(sys.argv) > 1 else None
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-start_number", "1", "-i", OUT + "/done/f%05d.png"] + (["-i", voice, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"] if voice else []) +
                   ["-frames:v", str(END), "-c:v", "libx264", "-threads", "6", "-pix_fmt", "yuv420p", "-crf", "17", "-movflags", "+faststart", D + "film.mp4"], check=True)
    n = list(range(1, END + 1, 30)); w, h, cols = 180, 320, 10; s = Image.new("RGB", (w * cols, h * -(-len(n) // cols)))
    for k, f in enumerate(n): s.paste(Image.open(f"{OUT}/done/f{f:05d}.png").resize((w, h)), (w * (k % cols), h * (k // cols)))
    s.save(D + "sheet.png"); print("film", END, "pictures", "voice" if voice else "SILENT")
