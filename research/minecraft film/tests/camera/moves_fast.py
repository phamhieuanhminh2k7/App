"""The same moves in two jobs instead of ten (the line is long), then checked. python "research/minecraft film/tests/camera/moves_fast.py" 1|2"""
import sys
from moves import *
from smooth import tell
JOBS = {"1": ["pull out", "slide", "rise", "orbit"], "2": ["turn", "zoom whole degrees", "zoom raw", "cut"], "zoom": ["zoom raw"], "push": ["push in constant", "push in eased"]}
for j in sys.argv[1:]:
    film_many(".", {n: [dict(f, settle=3) for f in CLIPS[n]] for n in JOBS[j]})
    for n in JOBS[j]:
        o = os.path.join(OUT, n)
        tell(o, (31,) if n == "cut" else ())
        if n == "zoom raw":
            zoom_finish(o, o + " done", want, filmed)
            tell(o + " done")
            o, n = o + " done", "zoom exact"
        mc_film.video(o, f"{HERE}/{n}.mp4")
        mc_film.sheet(o, f"{HERE}/{n} sheet.png", [1, 15, 30, 31, 60] if n == "cut" else [1, 15, 30, 45, 60], width=270)
