# lays the stills into research/workers by role/pictures/explainer wave 2.png (rows = runs, columns = seconds)
import json, os, sys, glob
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "pictures", "work")); sys.path.insert(0, H)
import sheet as S, measure as M
NAMES = {"W1": "1. One Sonnet alone", "W2": "2. Sonnet kit, 2 Haiku fill it", "W3": "3. Nine Haiku roles draw (wave 1)", "W4": "4. Sonnet kit, 1 Haiku fills it", "W5": "5. Sonnet one big stage, Haiku camera"}
AT = M.AT
rows = []
for n in ["W1a", "W1b", "W2a", "W2b", "W3a", "W3b", "W4a", "W4b", "W5a", "W5b"]:
    r = json.load(open(f"{H}/{n}/run.json"))
    rows.append((f"{NAMES[n[:2]]} (run {n[2]})", f"\n${r['dollars'] / 62.3 * 60:.2f} a video minute\n{r['minutes']:.1f} min on the clock\nfaults by code: {r['final']}", [f"{H}/stills/{n}/{i}.png" for i in range(len(AT))]))
S.make("Explainer wave 2: how a fridge moves heat, 62 s (column = second; no voice)", [f"{t} s" for t in AT], rows, os.path.join(H, "..", "pictures", "explainer wave 2.png"), tw=230)
