# For the test of the reading only: a small seen.json out of words that were written down before (raw-work/look/<person>/<id>.words.json), without looking for faces; then the stills.
#   python light.py <person> <id begins with> OUT
import os, sys, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reading as R; from core import *; import see
def light(person, id_, out):
    f = glob.glob(f"C:/Users/Quan/raw-work/creators/{person}/{id_}*.mp4")[0].replace("\\", "/"); W_ = load(glob.glob(f"C:/Users/Quan/raw-work/look/{person}/{id_}*.words.json")[0]); I = probe(f); x = sound(f, 16000)
    T = see.marked([{"w": w.strip(), "s": s, "e": e, "p": p} for w, s, e, p in W_ if plain(w)], x); save(os.path.join(out, "seen.json"), {"source": f, "film": I, "words": T, "cuts": [], "stills": [], "seconds": []}); return R.stills(out)
if __name__ == "__main__":
    a = sys.argv[1:]
    for k in range(0, len(a) - 2, 3): print(a[k], a[k + 1], light(*a[k:k + 3]), flush=True)
