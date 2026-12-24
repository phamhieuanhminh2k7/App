# python judge.py sheets way round    -> contact sheets of every note that passed (two seconds, before over after)
# python judge.py table round         -> the table, from verdicts_<way>_<round>.json {id: "right"|"wrong"} (refused is read from the runs)
from common import *
import sys, json, textwrap
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17); FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 19)
notes = J(f"{HERE}/notes.json")
def sheets(way, rnd, per=8):
    import see
    cells = []
    for n in notes:
        r = J(f"{HERE}/runs/{way}_{rnd}/{n['id']}.json")
        if r["refused"]: continue
        ts, b, a = r["stills"]; b = [see.image(x) for x in b]; a = [see.image(x) for x in a]
        W, H = 180, 320; C = Image.new("RGB", (4 * W + 34, H + 108), (255, 255, 255)); d = ImageDraw.Draw(C)
        for i, (im, x) in enumerate(zip(b + a, [0, W + 4, 2 * W + 26, 3 * W + 30] if len(b) == 2 else [0, 2 * W + 26])): C.paste(im.resize((W, H)), (x, 108))
        d.rectangle([2 * W + 12, 108, 2 * W + 18, H + 108], fill=(220, 0, 200))
        d.text((4, 2), f"{n['id']} @{n['at']:.0f}s [{n['sort']}]  stills {ts}", font=FB, fill=(0, 0, 0))
        for i, l in enumerate(textwrap.wrap('"' + n["note"] + '"', 84)[:4]): d.text((4, 24 + i * 20), l, font=F, fill=(0, 0, 160))
        cells.append(C)
    os.makedirs(f"{HERE}/judge", exist_ok=True)
    for k in range(0, len(cells), per):
        L = cells[k:k + per]; w, h = L[0].size; S = Image.new("RGB", (2 * w + 16, ((len(L) + 1) // 2) * (h + 10)), (90, 90, 90))
        for i, c in enumerate(L): S.paste(c, ((i % 2) * (w + 16), (i // 2) * (h + 10)))
        S.save(f"{HERE}/judge/{way}_{rnd}_{k // per + 1:02d}.png")
    print(len(cells), "passed;", (len(cells) + per - 1) // per, "sheets")
def table(rnd):
    import statistics
    out = {}
    for way in ("plain", "path"):
        if not os.path.exists(f"{HERE}/verdicts_{way}_{rnd}.json"): continue
        V = J(f"{HERE}/verdicts_{way}_{rnd}.json"); led = [json.loads(l) for l in open(f"{HERE}/runs/{way}_{rnd}/ledger.jsonl", encoding="utf-8")]
        rows = []
        for n in notes:
            r = J(f"{HERE}/runs/{way}_{rnd}/{n['id']}.json"); mine = [x for x in led if x["role"].split("|")[-1].split(" ")[0] == n["id"]]
            v = "refused" if r["refused"] else V[n["id"]]
            rows.append(dict(n, v=v, dollars=sum(x["dollars"] for x in mine), model=sum(x["seconds"] for x in mine), check=r.get("sec_check", 0), wait=r.get("wait", 0), drew=any(x["role"].startswith("drawer") for x in mine), why=r.get("why", "")))
        c = lambda L, v: sum(x["v"] == v for x in L)
        print(f"{way}: right {c(rows, 'right')} / refused {c(rows, 'refused')} / wrong-and-passed {c(rows, 'wrong')}  of {len(rows)}; ${sum(x['dollars'] for x in rows):.3f}")
        for g, L in (("all", rows), ("no drawing", [x for x in rows if not x["drew"]]), ("drew", [x for x in rows if x["drew"]])):
            if L: print(f"   {g:11} n={len(L):2}  ${statistics.mean(x['dollars'] for x in L):.4f}  model {statistics.median(x['model'] for x in L):.1f} s  check {statistics.median(x['check'] for x in L):.1f} s  total median {statistics.median(x['model'] + x['check'] for x in L):.1f} s")
        for key in ("video", "sort"):
            for g in dict.fromkeys(x[key] for x in rows):
                L = [x for x in rows if x[key] == g]; print(f"   {g:18} {len(L):2}: {c(L, 'right'):2} / {c(L, 'refused'):2} / {c(L, 'wrong'):2}")
        out[way] = rows
    json.dump(out, open(f"{HERE}/table_{rnd}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sheets(*sys.argv[2:4]) if sys.argv[1] == "sheets" else table(sys.argv[2])
