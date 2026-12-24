from common import *
import path as P, sys, json
v = Video(sys.argv[1]); v.page("page.html"); rows = P.rows_of(v)
r = P.apply_and_check(v, rows, json.loads(sys.argv[2]), "dev", float(sys.argv[3]), f"{HERE}/runs/dev", "x" + sys.argv[3].replace(".", "_"))
print(repr(r["fault"]), r.get("says"), r.get("fixes"))
