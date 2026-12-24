# python go.py first | retry     (from the app's folder)
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]; sys.stdout.reconfigure(encoding="utf-8")
import draw, piececheck as check, retry, specs
R = os.path.relpath(HERE) + "/runs"
if sys.argv[1] == "first":
    draw.draw(R + "/first", "h", "sonnet")
    F = check.check(R + "/first", list(specs.ALL))
else:
    F = retry.retry(R + "/first", R + "/second", "h")
for i, v in F.items():
    print(i, "PASS" if not v else "")
    for x in v: print("   ", x["inputs"], x["kind"], x["where"], x["what"])
print("passed code:", sum(not v for v in F.values()), "of", len(F))
