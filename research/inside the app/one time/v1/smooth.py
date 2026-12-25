"""Is a camera move smooth? Reads the frames, says so in numbers.
    python "research/minecraft film/tests/camera/smooth.py" <folder of f00001.png ...> [...] [--cuts 31]
change = mean difference between a picture and the one before (0..255, after a light blur on a smaller picture)
pace   = change against the 3 steps before and the 3 steps after: 1 when it lies between the two sides (any even or
         eased move does), under 1 when it is smaller than both (0 = the same picture twice), over 1 when bigger than both.
"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageFilter

REPEAT = 0.02      # change below this: the very same picture
LOW, HIGH = 0.55, 1.6   # pace outside this: a picture nearly repeated / a place skipped
END = 0.10         # the same for the very first and very last step, which an eased move makes tiny
CUT = 5.0          # pace above this: a cut (or a picture not yet drawn)


def read(folder):
    out = []
    for p in sorted(glob.glob(os.path.join(folder, "f*.png"))):
        im = Image.open(p).convert("L")
        im = im.resize((im.width // 2, im.height // 2), Image.BOX).filter(ImageFilter.GaussianBlur(3))
        out.append(np.asarray(im, np.float32))
    return out


def check(folder, cuts=()):
    """cuts = numbers of pictures that are the first after a wanted cut."""
    fs = read(folder)
    ch = np.array([np.abs(b - a).mean() for a, b in zip(fs, fs[1:])])     # ch[k]: picture k+2 against k+1
    pace = np.ones(len(ch))
    bad = []
    for k in range(len(ch)):
        no = k + 2
        if no in cuts:
            continue
        before, after = [], []
        for j in range(k - 1, max(-1, k - 4), -1):
            if j + 2 in cuts:
                break
            before.append(ch[j])
        for j in range(k + 1, min(len(ch), k + 4)):
            if j + 2 in cuts:
                break
            after.append(ch[j])
        if before and after:            # an eased move lies between its two sides; a fault lies outside both
            lo, hi = sorted((float(np.median(before)), float(np.median(after))))
            pace[k] = ch[k] / max(hi, 0.15) if ch[k] > hi else ch[k] / lo if ch[k] < lo else 1.0
            low = LOW
        else:                           # first or last step: an eased move may fall to 1/7 there, never to nothing
            side = before or after
            if not side:
                continue
            lo = hi = float(side[0])
            pace[k] = ch[k] / hi if hi > 1e-6 else 1.0
            low = END
        if max(lo, ch[k]) < 0.15:       # so slow that nobody sees it
            pace[k] = 1.0
        elif pace[k] < low:
            bad.append((no, "repeat" if ch[k] < REPEAT else "half step", round(float(pace[k]), 2)))
        elif pace[k] > CUT:
            bad.append((no, "cut", round(float(pace[k]), 2)))
        elif pace[k] > HIGH:
            bad.append((no, "jump", round(float(pace[k]), 2)))
    inner = pace[1:-1]
    return {"pictures": len(fs), "change": ch, "pace": pace, "bad": bad,
            "worst": (round(float(inner.min()), 2), round(float(inner.max()), 2)),
            "ends": [round(float(ch[i]), 2) for i in (0, len(ch) // 2, -1)], "smooth": not bad}


def tell(folder, cuts=()):
    r = check(folder, cuts)
    print(f"{os.path.basename(folder.rstrip('/').rstrip(chr(92))):24} {r['pictures']:3} pictures  pace {r['worst'][0]}..{r['worst'][1]}"
          f"  change first/middle/last {r['ends']}  {'SMOOTH' if r['smooth'] else 'NOT SMOOTH'}  {r['bad'][:8]}"
          + (f" ... {len(r['bad'])} in all" if len(r["bad"]) > 8 else ""), flush=True)
    return r


if __name__ == "__main__":
    a = sys.argv[1:]
    cuts = ()
    if "--cuts" in a:
        i = a.index("--cuts"); cuts = tuple(int(x) for x in a[i + 1].split(",")); a = a[:i]
    for f in a:
        tell(f, cuts)
