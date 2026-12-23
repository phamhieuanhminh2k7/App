"""The basic moves, two seconds each, and the easing pair. python "research/minecraft film/tests/camera/moves.py" [name]"""
import sys
from common import *
from paths import *
N = 60
mid = (X + .5, G + 3, .5)
S, L = smooth, linear
far, near = (X + .5, G + 4, -17), (X + .5, G + 4, -8)
def F(cams, **k): return shots(cams, **k)
want, filmed = zoom(70, 35, N, S)
CLIPS = {
 "push in constant": F(move(far, near, mid, mid, N, L)),
 "push in eased": F(move(far, near, mid, mid, N, S)),
 "pull out": F(move(near, far, mid, mid, N, S)),
 "slide": F(move((X - 6, G + 3, -12), (X + 7, G + 3, -12), (X - 6, G + 3, 0), (X + 7, G + 3, 0), N, S)),
 "rise": F(move((X + 5, G + 1.5, -11), (X + 5, G + 14, -11), (X + .5, G + 2, .5), (X + .5, G + 6, .5), N, S)),
 "orbit": F(orbit(mid, 13, 3, -90, 30, N, L)),
 "turn": F(turn((X + .5, G + 3, -12), 35, -35, 15, -10, N, S)),
 "zoom whole degrees": F(move(far, far, mid, mid, N), fovs=[round(w) for w in want]),
 "zoom raw": F(move(far, far, mid, mid, N), fovs=filmed),
 "cut": F(move(far, near, mid, mid, 30, L)) + F(orbit(mid, 13, 3, 20, 60, 30, L), first=31),
}
if __name__ == "__main__":
    names = sys.argv[1:] or list(CLIPS)
    built = False
    for n in names:
        out = film(n, CLIPS[n], cmds=() if built else build(), pre=60 if built else 120, mp4=n != "zoom raw")
        built = True
        if n == "zoom raw":
            zoom_finish(out, out + " done", want, filmed)
            mc_film.video(out + " done", f"{HERE}/zoom exact.mp4")
            mc_film.sheet(out + " done", f"{HERE}/zoom exact sheet.png", [1, 15, 30, 45, 60], width=270)
