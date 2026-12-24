from common import *
import rows as R, re
def export(v):
    p = v.page("page.html"); r, s, w = see.look([{"page": p, "rows": True}], "rows of " + v.name)
    cat = {}
    try: cat = {n: a["line"].split(" - ", 1)[1].split("|")[0].strip() for n, a in floor.catalogue(v.job).items()}
    except SystemExit: pass
    ab = v.job.o("about.json"); about = J(ab)["items"] if os.path.exists(ab) else {}
    L = R.rows_of(r[0]["rows"], v.words["words"], (v.W, v.H), v.drawings, cat, about)
    json.dump({"video": v.name, "frame": [v.W, v.H], "length": v.length, "rows": L}, open(v.job.o("rows.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return L, s
if __name__ == "__main__":
    for n in sys.argv[1:] or JOBS:
        v = Video(n); L, s = export(v); print(f"== {n}: {len(L)} rows, {s:.1f} s")
        for r in L[:60]: print(f"  {r['id']:4} {r['kind']:8} {r['born']:5}-{r['gone']:5} {r['colour']:9} {r['place']:16} {r['name'][:60]} | {r['seat']} | states {[x['word'] for x in r['states']][:4]}")
