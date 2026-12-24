NAME = "quiet_line"
LINE = "small calm words in a mostly empty screen, for talk that needs nothing or right after something loud"
KEYS = {}
ASK = ""
from _base import *
def draw(m, st): return {"lines": [{**ln, "size": 170 if "*" in ln["say"] else 115} for ln in lines(m, st)]}
