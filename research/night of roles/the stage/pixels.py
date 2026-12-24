# the measures any picture can give, no surface needed: how much is used, what changed since the picture before
import numpy as np
def measure(img, prev=None):
    """img: h x w x 3. used = share of 27x48 (or 48x27) cells that hold something; ext = box of those cells as shares; chg = share of points changed"""
    h, w = img.shape[:2]
    q = (img >> 4).astype(np.int32); key = (q[..., 0] << 8 | q[..., 1] << 4 | q[..., 2]).ravel()
    mode = np.bincount(key, minlength=4096).argmax()
    ground = img.reshape(-1, 3)[key == mode].mean(0)
    diff = np.abs(img.astype(np.float32) - ground).sum(2) > 45
    cw, ch = (27, 48) if h > w else (48, 27)
    ys = (np.arange(ch + 1) * h) // ch; xs = (np.arange(cw + 1) * w) // cw
    s = np.add.reduceat(np.add.reduceat(diff.astype(np.float32), ys[:-1], 0), xs[:-1], 1)
    area = np.outer(np.diff(ys), np.diff(xs))
    used = s / area > .06
    if used.any():
        yy, xx = np.nonzero(used)
        ext = [round(xx.min() / cw, 2), round(yy.min() / ch, 2), round((xx.max() + 1) / cw, 2), round((yy.max() + 1) / ch, 2)]
    else: ext = None
    chg = None if prev is None else round(float((np.abs(img.astype(np.int16) - prev.astype(np.int16)).max(2) > 16).mean()), 4)
    return {"used": round(float(used.mean()), 3), "ext": ext, "chg": chg}
