from common import *
from PIL import Image
for n in sys.argv[1:] or JOBS:
    v = Video(n); p = v.page("page.html"); ts = [round(v.length * (i + .5) / 8, 2) for i in range(8)]
    r, s, w = see.look([{"page": p, "stills": ts, "rows": True, "width": 200}]); ims = [see.image(x) for x in r[0]["stills"]]
    S = Image.new("RGB", (8 * 204, ims[0].height), (255, 0, 255))
    for i, im in enumerate(ims): S.paste(im, (i * 204, 0))
    S.save(v.job.o("sheet.png")); json.dump(r[0]["rows"], open(v.job.o("things.json"), "w"))
    print(n, len(r[0]["rows"]), "things", r[0]["faults"][:4], round(s, 1), "s, waited", round(w, 1))
