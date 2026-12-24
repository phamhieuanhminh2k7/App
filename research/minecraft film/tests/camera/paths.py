"""Camera paths for film jobs. Every function returns a list of poses [x, y, z, yaw, pitch], one per picture.
    from paths import *
    cams = move((0,-57,-12), (0,-57,-5), (0,-58,0), (0,-58,0), 60, ease=smooth)
    frames = shots(cams, settle=2)            # ready for mc_film.run
"""
import math
import mc_film


# ---- easing: t runs 0..1, the answer runs 0..1
def linear(t): return t
def smooth(t): return t * t * t * (t * (6 * t - 15) + 10)      # slow start, slow end (no kick at either end)
def slow_start(t): return t * t * t
def slow_end(t): return 1 - (1 - t) ** 3


def ts(n, ease=linear):
    return [ease(i / (n - 1)) for i in range(n)] if n > 1 else [0.0]


def mix(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def move(cam0, cam1, at0, at1, n, ease=linear):
    """Stand point and look-at point both go from their first to their second place, eased together."""
    return [mc_film.look(mix(cam0, cam1, t), mix(at0, at1, t)) for t in ts(n, ease)]


def orbit(at, radius, height, a0, a1, n, ease=linear):
    """Round the point `at`, `height` above it. Angles in degrees: -90 = north side (low z), 0 = east, 90 = south."""
    out = []
    for t in ts(n, ease):
        a = math.radians(a0 + (a1 - a0) * t)
        out.append(mc_film.look((at[0] + radius * math.cos(a), at[1] + height, at[2] + radius * math.sin(a)), at))
    return out


def turn(eye, yaw0, yaw1, pitch0, pitch1, n, ease=linear):
    """Stand still, turn the head. Yaw 0 = south (+z), 90 = west, -90 = east; pitch + is down."""
    return [[eye[0], eye[1] - 1.62, eye[2], round(yaw0 + (yaw1 - yaw0) * t, 4), round(pitch0 + (pitch1 - pitch0) * t, 4)]
            for t in ts(n, ease)]


def shots(cams, first=1, settle=2, fovs=None):
    out = []
    for i, c in enumerate(cams):
        f = {"cam": c, "settle": settle, "file": f"f{first + i:05d}.png"}
        if fovs:
            f["fov"] = int(fovs[i])
        out.append(f)
    return out


# ---- zoom: the game takes whole degrees only. Film half a degree to one and a half wider, then cut the picture's
# middle to the exact angle. True for a flat (perspective) picture. Every picture is cut a little, never none:
# one uncut picture among cut ones is sharper, and shows as a jump. Below 30 it only enlarges, so it gets softer.
def zoom(f0, f1, n, ease=linear):
    """The exact angles, and the whole angles to film at."""
    want = [f0 + (f1 - f0) * t for t in ts(n, ease)]
    return want, [min(110, max(30, math.floor(w + 1.5))) for w in want]     # the game takes 30..110 only


def zoom_finish(folder, out, want, filmed):
    import os
    from PIL import Image
    os.makedirs(out, exist_ok=True)
    for i, (w, f) in enumerate(zip(want, filmed), 1):
        im = Image.open(os.path.join(folder, f"f{i:05d}.png")).convert("RGB")
        k = math.tan(math.radians(w / 2)) / math.tan(math.radians(f / 2))
        W, H = im.size
        dx, dy = W * (1 - k) / 2, H * (1 - k) / 2
        im.resize((W, H), Image.LANCZOS, box=(dx, dy, W - dx, H - dy)).save(os.path.join(out, f"f{i:05d}.png"))


# ---- roll: the game has none. Film with a wider angle, turn every picture round its middle, cut to size.
def roll_finish(folder, out, angles):
    """angles in degrees, one per picture. The enlargement is fixed by the biggest angle (12 degrees = 1.35 times)."""
    import os
    from PIL import Image
    os.makedirs(out, exist_ok=True)
    big = math.radians(max(abs(a) for a in angles))
    for i, a in enumerate(angles, 1):
        im = Image.open(os.path.join(folder, f"f{i:05d}.png")).convert("RGB")
        W, H = im.size
        k = math.cos(big) + max(W, H) / min(W, H) * math.sin(big)
        r = math.radians(a)
        c, s = math.cos(r) / k, math.sin(r) / k
        im.transform((W, H), Image.AFFINE, (c, s, W / 2 - c * W / 2 - s * H / 2, -s, c, H / 2 + s * W / 2 - c * H / 2),
                     Image.BICUBIC).save(os.path.join(out, f"f{i:05d}.png"))
    return out
