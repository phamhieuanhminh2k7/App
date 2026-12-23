# a strip of pictures of one movement, straight from the score (no film): python strip.py score.json out.png "3:fold-2" 16 [step 1] [cols 8]
# "3:fold-2" = screen 3, two frames before "fold" is heard
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tool")); sys.dont_write_bytecode = True
import kinetic as K
def strip(score, out, start, n, step=1, cols=8, w=200):
    F = K.Film(score); i, m = start.split(":"); x = F.screens[int(i) - 1]; f0 = round(x.at(m)); K.sheet([(F.picture(f, .4), f) for f in range(f0, f0 + n * step, step)], cols, out, w)
if __name__ == "__main__": a = sys.argv; strip(a[1], a[2], a[3], int(a[4]), int(a[5]) if len(a) > 5 else 1, int(a[6]) if len(a) > 6 else 8)
