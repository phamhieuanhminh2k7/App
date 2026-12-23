# The finished video. It refuses a film whose picture is broken, waits for the PC's one lock for heavy work, renders, reads the file back, measures the
# movement, lays a sheet of pictures taken from the finished video. Only the line that begins with DONE means that there is a video.
# usage (from the app's folder): python "research/kinds by skill/map story/tool/make.py" <film.json> <out.mp4> [voice.wav] [--anyway "why these faults are wanted"]
import sys, os, re, subprocess
T = "research/kinds by skill/map story/tool"
if not os.path.isdir(T): sys.exit("NOT MADE: start this from the app's folder, with relative paths")
sys.path.insert(0, "engine"); import safe
a = sys.argv[1:]; why = a[a.index("--anyway") + 1] if "--anyway" in a else ""; a = a[:a.index("--anyway")] if why else a
f, out = a[:2]; snd = ["--sound", a[2]] if len(a) > 2 else []
r = subprocess.run(["node", f"{T}/map.mjs", "check", f], capture_output=True, text=True, encoding="utf-8"); L = r.stdout.splitlines()
bad = [x for x in L if re.match(r"- (THE MAP IS EMPTY|THE TIP|NOT IN THE PICTURE|A SHIP ON LAND|CUT OFF|UNDER THE SUB|TOO LOW|THE GLOBE IS SMALL|THE START|NOTHING HAPPENS|BEHIND)", x)]
if r.returncode in (1, 2): sys.exit("NOT MADE, the film file is wrong:\n" + "\n".join(L[:30]) + r.stderr[-500:])
if len(bad) > 3 and not why: sys.exit(f"NOT MADE: {len(bad)} faults that a viewer sees. Repair them (at most 3 may stay), or say why they are wanted with --anyway \"...\":\n" + "\n".join(bad))
with safe.heavy("map video"): c = subprocess.run(["node", f"{T}/map.mjs", "render", f, out, *snd]).returncode
if c: sys.exit("NOT MADE: the render stopped")
n = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip().strip(",")
if not n.isdigit() or int(n) < 30: sys.exit("NOT MADE: the finished file cannot be read back")
subprocess.run([sys.executable, f"{T}/moves.py", out])
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "0.5", "-i", out, "-vf", "fps=1,scale=216:-1,tile=10x6", "-frames:v", "1", "-q:v", "3", out[:-4] + " sheet.jpg"])
print(f"DONE: {out}, {int(n)} pictures; {len(bad)} faults left; look at \"{out[:-4]} sheet.jpg\" (taken from the video itself)")
