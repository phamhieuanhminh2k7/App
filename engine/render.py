# Makes the video a project file describes.
# usage: python engine/render.py <project.json>                        -> video.mp4 next to the project file
#        python engine/render.py <project.json> --at 1.5,20,63.2       -> look.jpg: those moments side by side
#        python engine/render.py <project.json> --from 10 --to 20      -> part.mp4: only that stretch
import os, sys, json, time, ctypes, argparse, subprocess
from collections import deque
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw
from draw import Drawer, check
from media import font
import sound

CHUNK = 10
def workers():
    """how many helpers draw at the same time: never more than the processor and the free memory allow"""
    free = 8000
    if os.name == "nt":
        class Memory(ctypes.Structure): _fields_ = [("size", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("ram", "ram_free", "all", "all_free", "v", "v_free", "x")]
        m = Memory(); m.size = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); free = min(m.ram_free * 1.5, m.all_free) / 2 ** 20
    return int(max(1, min(6, (os.cpu_count() or 2) - 2, (free - 2500) / 600)))
_dr = None
def start(path): global _dr; _dr = Drawer(path)
def some(ns): return b"".join(_dr.frame(n / _dr.fps).tobytes() for n in ns)

def look(dr, times, dest):
    dr.media.fetch(dr.needs(times)); cols = min(6 if dr.H > dr.W else 3, len(times)); w = round((360 if len(times) < 5 else 270) * max(1, dr.W / dr.H)); h = round(w * dr.H / dr.W); sheet = Image.new("RGB", (cols * w, -(-len(times) // cols) * h))
    for n, t in enumerate(times):
        im = dr.frame(t).resize((w, h), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), f"{t:.2f}", font=font("Arial Bold", 24), fill=(255, 255, 0), stroke_width=3, stroke_fill=(0, 0, 0)); sheet.paste(im, (n % cols * w, n // cols * h))
    sheet.save(dest, quality=88); return dest

def video(path, dr, dest, a=0.0, b=None):
    t0 = time.time(); first, last = int(round(a * dr.fps)), dr.count if b is None else min(dr.count, int(round(b * dr.fps))); frames = range(first, last)
    if not frames: raise SystemExit("there is nothing between those seconds")
    print("reading the footage...", flush=True); dr.media.fetch(dr.needs([n / dr.fps for n in frames]))
    print("mixing the sound...", flush=True); x, loud = sound.finish(sound.mix(dr), dr.p["sound"]["final_loudness"])
    wav = os.path.join(dr.media.cache, "mix.wav"); sound.write(wav, x[int(first / dr.fps * sound.SR):int(last / dr.fps * sound.SR)])
    tmp = dest[:-4] + ".making.mp4"
    out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{dr.W}x{dr.H}", "-r", str(dr.fps), "-i", "-", "-i", wav,
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    done = 0; chunks = iter([frames[k:k + CHUNK] for k in range(0, len(frames), CHUNK)]); waiting = deque()
    n_workers = workers(); print(f"drawing with {n_workers} helper(s)...", flush=True)
    with Pool(n_workers, start, (path,)) as pool:
        while True:
            while len(waiting) < 2 * n_workers and (c := next(chunks, None)) is not None: waiting.append((len(c), pool.apply_async(some, (c,))))
            if not waiting: break
            n, r = waiting.popleft()
            try: out.stdin.write(r.get()); done += n
            except OSError: raise SystemExit("the video file could not be written: the PC may be out of memory or disk space. Close some programs and try again")
            if done % 300 < CHUNK: print(f"picture {done} of {len(frames)} ({time.time() - t0:.0f} s)", flush=True)
    out.stdin.close()
    if out.wait(): raise SystemExit("the video file could not be written")
    os.replace(tmp, dest); return {"file": dest, "seconds": round(len(frames) / dr.fps, 2), "loudness": loud, "took": round(time.time() - t0)}

def main():
    sys.stdout.reconfigure(encoding="utf-8"); ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--at"); ap.add_argument("--from", dest="a", type=float, default=0.0); ap.add_argument("--to", dest="b", type=float); ap.add_argument("--out")
    g = ap.parse_args(); dr = Drawer(g.project); here = os.path.dirname(os.path.abspath(g.project))
    if g.at: print(look(dr, [float(x) for x in g.at.split(",")], g.out or os.path.join(here, "look.jpg"))); return
    part = g.a > 0 or g.b is not None
    print(json.dumps(video(g.project, dr, g.out or os.path.join(here, "part.mp4" if part else "video.mp4"), g.a, g.b), ensure_ascii=False))

if __name__ == "__main__": main()
