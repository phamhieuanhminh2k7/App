"""Where the dark hair is (the shirt is no good: the swinging arm covers it) in each picture (middle, in pixels), and how far it moved since the last one: even steps = smooth.
   python measure.py <scene>"""
from common import *
import numpy as np
from PIL import Image
xs = []
for f in sorted(glob.glob(os.path.join(OUT, sys.argv[1], "f*.png"))):
    a = np.asarray(Image.open(f).convert("RGB")).astype(int)
    a = a[505:560]
    m = (a[..., 0] < 75) & (a[..., 1] < 55) & (a[..., 2] < 40)
    xs.append(np.nonzero(m)[1].mean() if m.sum() > 60 else np.nan)
print(np.round(np.diff(xs), 1).tolist())
