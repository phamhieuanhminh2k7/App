# Stills, box checks and the video, each a short turn at the PC's one lock.
#   python shoot.py stills RUN "t,t,..." sheet.png [cols]   |  boxes RUN  |  video RUN "video v1.mp4"
import json, os, sys, tempfile, shutil, time
H = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(H, "../../.."))
sys.path[:0] = [H, os.path.join(APP, "engine")]
from safe import heavy
import programs
sys.stdout.reconfigure(encoding="utf-8")
FPS = 25
def node(job, *args, what="example kind"):
    with heavy(what):
        r = programs.run(["node", os.path.join(H, "render.mjs"), job, *args], 600, what)
    if r.returncode: raise SystemExit(r.stderr[-2000:])
def stills(run, ts, out, cols=4, labels=None, w=480):
    from PIL import Image, ImageDraw, ImageFont
    tmp = tempfile.mkdtemp(prefix="exk-"); node(os.path.join(H, "runs", run, "job.json"), "stills", ",".join(f"{t:.2f}" for t in ts), tmp)
    h = w * 9 // 16; rows = (len(ts) + cols - 1) // cols
    im = Image.new("RGB", (cols * (w + 6), rows * (h + 30)), (50, 50, 55)); d = ImageDraw.Draw(im); font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)
    for i, t in enumerate(ts):
        x, y = (i % cols) * (w + 6), (i // cols) * (h + 30)
        im.paste(Image.open(os.path.join(tmp, f"s{i:02d}.jpg")).resize((w, h), Image.LANCZOS), (x, y + 26))
        d.text((x + 4, y + 4), labels[i] if labels else f"{t:.1f} s", font=font, fill=(255, 220, 60))
    im.save(out); shutil.rmtree(tmp, True); print("sheet", out)
def boxes(run):
    film = json.load(open(os.path.join(H, "runs", run, "film.json"), encoding="utf-8"))
    ts = [round(max(m["s"] + .2, m["e"] - .2), 2) for m in film]
    out = os.path.join(H, "runs", run, "boxes.json"); node(os.path.join(H, "runs", run, "job.json"), "boxes", ",".join(map(str, ts)), out)
    return film, ts, json.load(open(out, encoding="utf-8"))
def checks(run):
    """what code can say about the drawn film"""
    from talk import words
    W = words(); film, ts, B = boxes(run); faults = []
    def hit(a, b):
        x = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]); y = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
        return max(0, x) * max(0, y)
    for m, t in zip(film, ts):
        bx = B[str(t)] if str(t) in B else B[list(B)[ts.index(t)]]
        ws = [b for b in bx if b["kind"] == "word"]; where = f"{t:.1f} s {m['agent']}"
        for i, a in enumerate(ws):
            for b in ws[i + 1:]:
                if hit(a, b) > .06 * min(a["w"] * a["h"], b["w"] * b["h"]): faults.append(f"{where}: words on words '{a['name']}' / '{b['name']}'")
            if a["x"] < 20 or a["x"] + a["w"] > 1900 or a["y"] < 10 or a["y"] + a["h"] > 1070: faults.append(f"{where}: '{a['name']}' leaves the picture")
            for f in [b for b in bx if b["kind"] == "face"]:
                if hit(a, f) > .05 * a["w"] * a["h"]: faults.append(f"{where}: '{a['name']}' over the face box")
        for c in [b for b in bx if b["kind"] in ("card", "thing")]:
            for f in [b for b in bx if b["kind"] == "face"]:
                if c["kind"] == "card" and hit(c, f) > 0: faults.append(f"{where}: card over the face box ({c['name']})")
            for a in ws:
                inside = a["name"] in c["name"] or (c["kind"] == "card")
                if not inside and c["kind"] == "thing" and hit(a, c) > .2 * a["w"] * a["h"]: faults.append(f"{where}: '{a['name']}' over the {c['name']}")
        names = [b["name"].lower().strip(".,?") for b in ws]
        for n in set(names):
            said = sum(W[i]["w"].lower().strip(".,?") == n for i in range(m["from"], m["to"] + 1))
            if len(n) > 3 and names.count(n) > max(1, said): faults.append(f"{where}: the word '{n}' stands twice")
        if m.get("obj") and m["agent"] not in ("talk", "punch_in") and not any(b["name"] == m["obj"] or m["obj"] in b["name"] for b in bx):
            faults.append(f"{where}: the planned object {m['obj']} is not on screen")
        if m.get("slant") is not None and not any(b["name"].strip(".,?") == W[m["slant"]]["w"].strip(".,?") for b in ws): faults.append(f"{where}: slanted word '{W[m['slant']]['w']}' not drawn")
    dur = film[-1]["e"]; pics = sum(m["agent"] not in ("talk", "punch_in") for m in film)
    summary = {"changes_a_minute": round(len(film) / dur * 60), "pictures": pics, "longest_s": round(max(m["e"] - m["s"] for m in film), 2), "faults": faults}
    with open(os.path.join(H, "runs", run, "checks.json"), "w", encoding="utf-8") as h: json.dump(summary, h, indent=1, ensure_ascii=False)
    return summary
def video(run, out):
    film = json.load(open(os.path.join(H, "runs", run, "film.json"), encoding="utf-8")); n = round(film[-1]["e"] * FPS)
    tmp = tempfile.mkdtemp(prefix="exk-"); t0 = time.time(); job = os.path.join(H, "runs", run, "job.json")
    for a in range(0, n, 250): node(job, "frames", str(a), str(min(n, a + 250)), tmp, what="example kind: frames")
    t1 = time.time()
    with heavy("example kind: encode"):
        r = programs.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f%05d.jpg"), "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "6", os.path.join(H, out)], 600, "encode")
    if r.returncode: raise SystemExit(r.stderr[-2000:])
    shutil.rmtree(tmp, True); print(f"{n} frames, drawing {t1 - t0:.0f} s, encoding {time.time() - t1:.0f} s -> {out}")
if __name__ == "__main__":
    cmd, run = sys.argv[1], sys.argv[2]
    if cmd == "stills": stills(run, [float(x) for x in sys.argv[3].split(",")], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 4)
    elif cmd == "boxes": print(json.dumps(checks(run), indent=1, ensure_ascii=False))
    elif cmd == "video": video(run, sys.argv[3])
