"""Which filmed pictures show the game's pause menu (its grey buttons, compared with one known menu picture)?"""
import os, sys, numpy as np
from PIL import Image
R = "C:/Users/Quan/mc-film/out/ot/v3/"; REF = R + "menu_ref.png"; BOX = (160, 350, 560, 560)
def bad(files):
    r = np.asarray(Image.open(REF).convert("RGB").crop(BOX), float)
    return [f for f in files if (np.abs(np.asarray(Image.open(f).convert("RGB").crop(BOX), float) - r).max(2) < 14).mean() > .35]
