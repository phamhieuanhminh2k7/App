# Length, level and beginning of the sound files that are to enter (nobody listens): python measure_sounds.py   inside the PC's line. Writes C:/Users/Quan/raw-work/resources/sounds.json
import os, re, sys, json, glob, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); D = os.path.join(APP, "research", "kinds by skill", "words as a part", "sounds"); out = {}
import array, math; sys.stdout.reconfigure(encoding="utf-8")
for f in sorted(glob.glob(os.path.join(glob.escape(D), "*.*"))) + sorted(glob.glob("C:/Users/Quan/raw-work/resources/trial/fetched/*/file.*")):
    if f.endswith((".md", ".jpg", ".png")): continue
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "48000", "-f", "s16le", "-"], capture_output=True); a = array.array("h", r.stdout); n = len(a); pk = max(map(abs, a), default=1); w = 480; E = [math.sqrt(sum(x * x for x in a[i:i + w]) / w) for i in range(0, n - w, w)]; top = max(E, default=1); loud = [i for i, e in enumerate(E) if e > top * .1]
    hits = [i for i in range(1, len(E)) if E[i] > top * .35 and E[i - 1] <= top * .35 and not any(E[j] > top * .35 for j in range(max(0, i - 12), i))]
    out[f.replace("\\", "/")] = {"seconds": round(n / 48000, 2), "peak db": round(20 * math.log10(pk / 32768), 1), "loudest 10 ms db": round(20 * math.log10(max(top, 1) / 32768), 1), "average db": round(20 * math.log10(max(1, math.sqrt(sum(x * x for x in a) / max(1, n))) / 32768), 1), "sound from": round(loud[0] / 100, 2) if loud else None, "sound to": round((loud[-1] + 1) / 100, 2) if loud else None, "strokes": len(hits), "strokes at": [round(h / 100, 2) for h in hits[:12]], "bytes": os.path.getsize(f)}
json.dump(out, open("C:/Users/Quan/raw-work/resources/sounds.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
