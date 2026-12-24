"""Take one file into a set, with where it comes from.
python add.py "set 03 train journey" footage|reference "short name" --file URL --page URL --licence "CC BY 4.0" --author "Name" [--from SEC --take SEC]
--from/--take keep only a part (cut without re-encoding), for a very long recording."""
import argparse, json, os, re, subprocess, sys, time
sys.stdout.reconfigure(encoding="utf-8")
a = argparse.ArgumentParser(); [a.add_argument(x) for x in ("set", "role", "name")]
for x in ("file", "page", "licence", "author"): a.add_argument("--" + x, required=True)
a.add_argument("--from", dest="start", type=float); a.add_argument("--take", type=float); a = a.parse_args()
assert a.role in ("footage", "reference") and re.match(r"set \d\d \S", a.set)
D = os.path.join(r"C:\Users\Quan\raw-work\bench", a.set, a.role); os.makedirs(D, exist_ok=True)
ext = os.path.splitext(a.file.split("?")[0])[1].lower() or ".mp4"; out = os.path.join(D, re.sub(r"[^\w .-]", "", a.name).strip() + ext); part = out + ".part" + ext
for k in range(4):
    r = subprocess.run(["curl", "-fsSL", "--max-filesize", "320000000", "--max-time", "900", "-A", "VideoBenchResearch/1.0 (research script)", "-o", part, a.file], capture_output=True, text=True)
    if r.returncode == 0: break
    if "429" not in r.stderr and r.returncode not in (28, 56, 18): sys.exit("FAILED " + r.stderr.strip())
    time.sleep(20 * (k + 1))
else: sys.exit("FAILED " + r.stderr.strip())
if a.start is not None or a.take:
    cut = part + ".cut" + ext
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a.start or 0), "-i", part, *(["-t", str(a.take)] if a.take else []), "-c", "copy", cut], check=True); os.replace(cut, part)
os.replace(part, out)
p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", out], capture_output=True, text=True, check=True).stdout)
rec = {"role": a.role, "file": a.role + "/" + os.path.basename(out), "source": a.file, "page": a.page, "licence": a.licence, "author": a.author, "part": [a.start, a.take] if a.start is not None or a.take else None}
with open(os.path.join(os.path.dirname(D), "sources.jsonl"), "a", encoding="utf-8") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
print("OK", out, round(os.path.getsize(out) / 1e6), "MB", p)
