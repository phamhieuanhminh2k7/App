# python pics.py <score> <out.png> <first frame> <last frame> <step> [columns]   frames side by side, no film needed
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tool")); import kinetic as K
F = K.Film(sys.argv[1] + ".json"); a, b, st = map(int, sys.argv[3:6]); K.sheet([(F.picture(f, .25), f) for f in range(a, min(b, F.frames - 1) + 1, st)], int(sys.argv[6]) if len(sys.argv) > 6 else 9, sys.argv[2], 190)
