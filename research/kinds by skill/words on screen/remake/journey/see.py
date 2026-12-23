# pictures: python see.py out.png 10,20,30  or  a-b/step ; writes to the plain folder for looking
import sys, os; sys.path.insert(0, "../../tool"); import kinetic as K
if __name__ == "__main__":
    from multiprocessing import Pool
    F = []
    for q in sys.argv[2].split(","):
        if "-" in q: a, r = q.split("-"); b, st = (r.split("/") + ["1"])[:2]; F += list(range(int(a), int(b), int(st)))
        else: F.append(int(q))
    with Pool(6) as p: R = p.map(K._one, [("score.json", f, .4) for f in F])
    import numpy as np; K.sheet([(np.frombuffer(b, np.uint8).reshape(768, 432, 3), f) for b, f in zip(R, F)], int(sys.argv[3]) if len(sys.argv) > 3 else 9, "C:/Users/Quan/kinds-work/words/see/journey/" + sys.argv[1])
