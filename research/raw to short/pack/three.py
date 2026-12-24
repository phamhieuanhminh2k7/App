# HOW MUCH ANIMATION? One cut of about 20 seconds made three ways: none (the pack), these few, more. For the owner to judge.
#   python slow.py three.py OUT raw.mp4 from to  [again]        again: the cut is there already, only the three films are made anew
import os, sys, glob, subprocess, shutil; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reading as R, pack as P, ask; from core import *
OUT, RAW, A, B = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); AGAIN = "again" in sys.argv; KIT = os.path.join(R.PACK, "..", "kit"); os.makedirs(OUT, exist_ok=True); own = os.path.join(OUT, "for the owner"); os.makedirs(own, exist_ok=True)
def kit(*a):
    r = subprocess.run([sys.executable, os.path.join(KIT, a[0] + ".py"), *a[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8"}); print(a[0], a[1][:40], r.stdout[-300:], r.stderr[-400:], flush=True)
    if r.returncode and a[0] != "check": raise SystemExit("stopped at " + a[0])
seen, raw = os.path.join(OUT, "seen"), os.path.join(OUT, "raw.mp4").replace("\\", "/"); base = os.path.join(OUT, "base.mp4"); st = P.settings("pace: natural")
if not AGAIN:
    subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-ss", str(A), "-i", RAW, "-t", str(B - A), "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-threads", "6", "-c:a", "aac", "-b:a", "192k", raw], check=True); kit("see", raw, seen)
    f = os.path.join(OUT, "stills.json"); d = load(os.path.join(seen, "seen.json"))
    if os.path.isfile(f): d["stills"] = [{**s, "t": s["t"] - A} for s in load(f) if A <= s["t"] <= B]; save(os.path.join(seen, "seen.json"), d)
    R.stills(seen); os.remove(os.path.join(seen, "reading", "stills.json")) if os.path.isfile(f) else None; R.script(seen); print(ask.read(seen, "sonnet", "medium")); shutil.copy(os.path.join(seen, "reading", "sonnet medium.json"), os.path.join(seen, "reading", "reading.json")); n = len(load(os.path.join(seen, "reading", "reading.json"))["pieces"])
    p, w = P.plan(seen, open(os.path.join(OUT, "keep.txt")).read() if os.path.isfile(os.path.join(OUT, "keep.txt")) else f"KEEP 1-{n} | all", st); p["seen"] = seen.replace("\\", "/"); save(os.path.join(OUT, "plan.json"), p); kit("cut", seen, os.path.join(OUT, "plan.json"), base)
if "recut" in sys.argv:
    n = len(load(os.path.join(seen, "reading", "reading.json"))["pieces"]); p, w = P.plan(seen, open(os.path.join(OUT, "keep.txt")).read() if os.path.isfile(os.path.join(OUT, "keep.txt")) else f"KEEP 1-{n} | all", st); p["seen"] = seen.replace("\\", "/"); save(os.path.join(OUT, "plan.json"), p); kit("cut", seen, os.path.join(OUT, "plan.json"), base)
p = load(os.path.join(OUT, "plan.json")); F = {}
# "little" gets three things in this short stretch, so that each of the three kinds is seen once; the project itself keeps to 3.5 a minute
for k, name in (("none", "1 none"), ("little", "2 these few"), ("more", "3 more")): e = os.path.join(OUT, k + ".json"); save(e, P.edit(base, p, {**st, "animation": k, **({"things": 3} if k == "little" else {})})); F[k] = os.path.join(OUT, name + ".mp4"); kit("make", "film", base, e, F[k]); kit("check", F[k])
L = {k: load(f[:-4] + ".places.json") for k, f in F.items()}; ev = lambda k: sorted(round((min(r["f1"] - 4, r["f0"] + 14)) / FPS, 2) for r in L[k]["log"] if r["what"] in ("move", "thing")) + [round(P_, 2) for P_ in []]
un = [load(base[:-4] + ".json")["words"][i]["s"] + .2 for i in load(os.path.join(OUT, "little.json"))["captions"].get("underline", [])]; T = sorted([1.] + ev("little") + un + ev("more")[:12]); Q = []
for t in T:
    if not Q or t - Q[-1] > .9: Q.append(t)
must = sorted(set([1.] + ev("little") + un)); Q = sorted(must + [t for t in Q if all(abs(t - m) > .9 for m in must)][:max(0, 8 - len(must))]); w, h = 270, 480; x0 = 230; im = Image.new("RGB", (x0 + len(Q) * (w + 10) + 20, 90 + 3 * (h + 24)), "#FFFFFF"); d = ImageDraw.Draw(im); d.text((20, 20), "How much animation? The same moment in three versions", font=font("clean", 34), fill="#1B1B1F"); n = lambda k: len([r for r in L[k]["log"] if r["what"] in ("move", "thing")]) + len(load(os.path.join(OUT, k + ".json"))["captions"].get("underline", []))
for r, (k, a) in enumerate((("none", "None"), ("little", "These few"), ("more", "More"))):
    y = 84 + r * (h + 24); d.text((20, y + 180), a, font=font("clean", 32), fill="#1B1B1F"); d.text((20, y + 224), "only cuts and\nsubtitles" if k == "none" else f"{n(k)} things in\n{L[k]['n'] / FPS:.0f} seconds", font=font("clean thin", 24), fill="#5B6168")
    for c, t in enumerate(Q): pic = next(frames(F[k], w, h, start=t, n=1)); im.paste(Image.fromarray(pic[:, :, ::-1]), (x0 + c * (w + 10), y)); r == 0 and d.text((x0 + c * (w + 10), 60), f"{t:.1f} s", font=font("clean thin", 18), fill="#8A8F95")
im.save(os.path.join(own, "how much animation.jpg"), quality=90)
for k, f in F.items(): subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", "-i", f, "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "24", "-preset", "veryfast", "-threads", "6", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", os.path.join(own, os.path.basename(f))], check=True)
print("DONE", Q)
