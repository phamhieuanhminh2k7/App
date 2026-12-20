# The engine's hands on the media files: footage frames, pictures, fonts. It only reads them; copies of the frames a
# video needs are kept in the project's own "cache" folder.
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                  # else numpy reserves a gigabyte of memory it never uses here
import os, subprocess, glob, hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageSequence, ImageFont, ImageOps
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
VISOR = (149, 202, 220)                       # what green means in the game's own character sheets

def ff(*args, **kw): return subprocess.run(["ffmpeg", "-v", "error", "-nostdin", *map(str, args)], check=True, **kw)

class Media:
    def __init__(self, project_file, p, measured):
        self.p, self.m = p, measured
        self.cache = os.path.join(os.path.dirname(os.path.abspath(project_file)), "cache")
        self._frames, self._pics, self._open, self._home, self._mark = {}, {}, {}, {}, {}
    def path(self, rn):
        folder, rel = self.p["resources"][rn]["file"].split(":", 1)
        return os.path.join(self.p["folders"][folder], rel)

    def mark(self, rn):
        """changes when the file itself does"""
        if rn not in self._mark: s = os.stat(self.path(rn)); self._mark[rn] = hashlib.sha1(f"{os.path.abspath(self.path(rn))} {s.st_size} {s.st_mtime}".encode()).hexdigest()[:8]
        return self._mark[rn]

    # ---------- footage ----------
    def index(self, rn, sec):
        m = self.m[rn]; last = int(round(m["length"] * m["fps"])) - 1
        return min(last, max(0, int(round(sec * m["fps"]))))
    def frame_file(self, rn, i):
        if rn not in self._home: self._home[rn] = os.path.join(self.cache, "frames", rn + "_" + self.mark(rn))      # named after the file itself: another recording under the same name never shows old pictures
        return os.path.join(self._home[rn], f"f_{i:07d}.jpg")
    def runs(self, needed):
        """the frames that are not there yet, as stretches: [(resource, first, last)]"""
        out = []
        for rn, want in needed.items():
            for i in sorted(i for i in want if not os.path.exists(self.frame_file(rn, i))):
                if out and out[-1][0] == rn and 0 <= i - out[-1][2] <= 20 and i - out[-1][1] < 150: out[-1][2] = i
                else: out.append([rn, i, i])
        return [tuple(r) for r in out]
    def take(self, run):
        """takes one stretch of frames out of the footage"""
        rn, a, b = run; fps = self.m[rn]["fps"]; big = self.m[rn]["height"] >= 720; os.makedirs(os.path.dirname(self.frame_file(rn, 0)), exist_ok=True)
        # a quarter of a frame early, so the first picture that comes out is number a
        ff("-ss", max(0.0, (a - 0.25) / fps), "-i", self.path(rn), "-frames:v", b - a + 1, "-an", "-vf",
           f"fps={fps},scale=in_color_matrix={'bt709' if big else 'bt601'}:out_color_matrix=bt601:out_range=full,format=yuvj420p",
           "-q:v", 2, "-start_number", a, "-atomic_writing", 1, "-y", self.frame_file(rn, 0).replace("0000000", "%07d"))
        if not os.path.exists(self.frame_file(rn, b)): raise RuntimeError(f"could not read frame {b} of '{rn}'")
    def fetch(self, needed):
        """needed: {resource: set of frame numbers}. Takes the missing ones out of the footage."""
        with ThreadPoolExecutor(4) as pool: list(pool.map(self.take, self.runs(needed)))
    def frame(self, rn, sec):
        key = (rn, self.index(rn, sec))
        if key not in self._frames:
            if len(self._frames) > 24: self._frames.pop(next(iter(self._frames)))
            self._frames[key] = Image.open(self.frame_file(*key)).convert("RGB")
        return self._frames[key]

    # ---------- pictures and animations ----------
    def opened(self, rn):
        """-> the frames of a picture (one, or those of an animation), and where its piece was on the sheet"""
        if rn not in self._open:
            r = self.p["resources"][rn]; im = Image.open(self.path(rn)); off = (0, 0)
            fr = [f.convert("RGBA").copy() for f in ImageSequence.Iterator(im)] if r["type"] == "animation" else [im.convert("RGBA")]
            if "piece_at" in r:                # a sheet with many drawings: keep only the one at this pixel
                a = np.asarray(fr[0]).copy(); lab, _ = ndimage.label(a[..., 3] > 40); x, y = map(int, r["piece_at"])
                if not lab[y, x]: raise RuntimeError(f"'{rn}': there is no drawing at pixel {x}, {y}")
                mine = lab == lab[y, x]; ys, xs = np.where(mine); off = (int(xs.min()), int(ys.min())); a[~mine] = 0
                fr = [Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1])]
            self._open[rn] = (fr, off)
        return self._open[rn]
    def animation_frame(self, rn, sec):
        n = len(self.opened(rn)[0]); k = int(sec / self.m[rn]["length"] * n)
        return k % n if self.p["resources"][rn].get("loop") else min(n - 1, max(0, k))       # a loop (a walk cycle) starts again
    def picture(self, rn, color=None, left=False, k=0):
        """-> RGBA picture, the point that stands on x y, the height that 'height' means (all in its own pixels)"""
        key = (rn, color, left, k)
        if key not in self._pics:
            r = self.p["resources"][rn]; fr, off = self.opened(rn); im = fr[k]
            if color: im = recolor(im, *(r.get("recolor") or self.p["resources"][r["same_colors_as"]]["recolor"])[color])
            an = r.get("anchor", "center")
            ax, ay = (im.width / 2, im.height / 2) if an == "center" else (im.width / 2, im.height) if an == "bottom" else (an[0] - off[0], an[1] - off[1])
            if left: im = ImageOps.mirror(im); ax = im.width - ax
            if len(self._pics) > 300: self._pics.clear()
            self._pics[key] = (im, ax, ay, r.get("tall", im.height))
        return self._pics[key]

def recolor(im, body, shade):
    """the game's own way: red = main colour, blue = shade, green = visor; grey (outline, floor shadow, glint) stays"""
    a = np.asarray(im).astype(float); r, g, b = a[..., 0] / 255, a[..., 1] / 255, a[..., 2] / 255
    grey = (np.abs(r - g) < 0.13) & (np.abs(g - b) < 0.13); out = a.copy()
    for c in range(3): out[..., c] = np.where(grey, a[..., c], np.clip(r * body[c] + b * shade[c] + g * VISOR[c], 0, 255))
    return Image.fromarray(out.astype(np.uint8))

# ---------- fonts, by the name Windows shows ----------
WIN = "C:/Windows/Fonts/"
KNOWN = {"arial bold": "arialbd.ttf", "arial": "arial.ttf", "segoe ui bold": "segoeuib.ttf", "segoe ui": "segoeui.ttf"}
_fonts, _names = {}, {}
def font_file(name):
    n = name.lower()
    if n in KNOWN and os.path.exists(WIN + KNOWN[n]): return WIN + KNOWN[n]
    if not _names:
        for f in glob.glob(WIN + "*.[to]tf"):
            try: fam, st = ImageFont.truetype(f, 10).getname()
            except OSError: continue
            _names[f"{fam} {st}".lower()] = f
            if st == "Regular": _names[fam.lower()] = f
    if n not in _names: raise RuntimeError(f"there is no font called '{name}' on this PC")
    return _names[n]
def font(name, size):
    key = (name, max(6, int(round(size))))
    if key not in _fonts: _fonts[key] = ImageFont.truetype(font_file(name), key[1])
    return _fonts[key]
