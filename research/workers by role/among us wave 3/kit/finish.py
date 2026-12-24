# free: take the two giving-away lines out of the made runs, check again, stills of one run. python finish.py <best run>
import sys, json, re
sys.path[:0] = ["engine", "research/workers by role/among us wave 2/kit", "research/workers by role/among us wave 3/kit"]
import checks, stills
W3 = "research/workers by role/among us wave 3"; best = sys.argv[1]
for n in "123":
    f = f"{W3}/runs/{n}"
    for name in ("data", "words", "script"):
        t = open(f"{f}/{name}.json", encoding="utf-8").read()
        t = t.replace(" is thrown out. WRONG!", " is thrown out.")
        t = re.sub(r"Only two are left\. (\w+) wins\.", r"One against one. \1 is left.", t)
        open(f"{f}/{name}.json", "w", encoding="utf-8").write(t)
SECS = [2, 14.5, 17.5, 23, 29.5, 33.5, 37.5, 43, 48, 52.5]
stills.stills([(f"{W3}/runs/{best}/data.json", f"{W3}/runs/{best}/look.js", SECS, f"{W3}/runs/{best}/stills")], "among us wave 3 stills")
for n in "123":
    r = json.load(open(f"{W3}/runs/{n}/result.json", encoding="utf-8"))
    r["checks"] = checks.run(f"{W3}/runs/{n}", f"{W3}/runs/{n}/stills/1.png" if n == best else None)
    open(f"{W3}/runs/{n}/result.json", "w", encoding="utf-8").write(json.dumps(r, indent=1))
    print(n, json.dumps(r["checks"]))
from PIL import Image
S = Image.new("RGB", (2700, 1920), "white")
for i in range(10): S.paste(Image.open(f"{W3}/runs/{best}/stills/{i}.png"), (i % 5 * 540, i // 5 * 960))
S.resize((1620, 1152)).save(f"{W3}/stills_best.jpg", quality=88)
