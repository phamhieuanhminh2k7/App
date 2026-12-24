# strips of the fast places, straight from the score: python strips.py out.png from to step [from to step ...] (frames; only for looking)
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../tool")); sys.dont_write_bytecode = True
import kinetic as K
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__":
    a = [int(v) for v in sys.argv[2:]]; N = [f for i in range(0, len(a), 3) for f in range(a[i], a[i + 1], a[i + 2])]; s = os.path.join(HERE, "score.json")
    import numpy as np
    with Pool(6) as p: R = p.map(K._one, [(s, f, .4) for f in N])
    K.sheet([(np.frombuffer(b, np.uint8).reshape(768, 432, 3), f) for b, f in zip(R, N)], 12, sys.argv[1], 160)
