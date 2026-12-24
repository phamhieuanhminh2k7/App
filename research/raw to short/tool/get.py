"""Lists and downloads a creator's own public TikTok videos with plain yt-dlp requests (no cookies, no account, no proxy, no impersonation).
  python get.py list <handle> [how many]          one line per video: id | length s | views | date | text
  python get.py fetch <name> <handle> <id> [...]  into C:/Users/Quan/raw-work/creators/<name>/  (<id>.mp4 and <id>.info.json)
One request at a time for everybody (a lock) and a rest between two. At a bot wall, a captcha or a sign-in demand it writes
C:/Users/Quan/raw-work/STOP-tiktok.txt and from then on refuses to work: that is the owner's rule, nobody deletes the file."""
import sys, os, re, time, json, subprocess, datetime
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = "C:/Users/Quan/raw-work"; STOP = ROOT + "/STOP-tiktok.txt"; LOCK = ROOT + "/get.lock"; REST = 2.5; LIMIT = 5.5e9
WALL = re.compile(r"not a bot|captcha|log ?in|sign ?in|cookies|blocked|HTTP Error 4(03|29)|verify", re.I)
def run(args):
    while True:
        if os.path.exists(STOP): sys.exit("STOPPED: " + open(STOP, encoding="utf-8").read())
        try: os.close(os.open(LOCK, os.O_CREAT | os.O_EXCL)); break
        except (FileExistsError, PermissionError):
            try:
                if time.time() - os.path.getmtime(LOCK) > 400: os.remove(LOCK)
            except OSError: pass
            time.sleep(0.4)
    try:
        r = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-warnings", "--retries", "2"] + args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=380, cwd=ROOT + "/work")
        bad = "\n".join(l for l in r.stderr.splitlines() if "ERROR" in l)
        if bad and WALL.search(bad): open(STOP, "w", encoding="utf-8").write(f"{datetime.datetime.now():%Y-%m-%d %H:%M} {args[-1]}\n{bad}"); sys.exit("WALL, stopped for everybody: " + bad)
        time.sleep(REST); return r.stdout, bad
    finally:
        try: os.remove(LOCK)
        except OSError: pass
def size(): return sum(os.path.getsize(os.path.join(d, f)) for d, _, F in os.walk(ROOT) for f in F)
if __name__ == "__main__":
    if sys.argv[1] == "list":
        n = sys.argv[3] if len(sys.argv) > 3 else "30"
        out, bad = run(["--flat-playlist", "-I", "1:" + n, "--print", "%(id)s | %(duration)s | %(view_count)s | %(timestamp>%Y-%m-%d)s | %(title).110s", "https://www.tiktok.com/@" + sys.argv[2].lstrip("@")])
        print(out or "nothing", bad)
    else:
        name, handle, ids = sys.argv[2], sys.argv[3].lstrip("@"), sys.argv[4:]; os.makedirs(f"{ROOT}/creators/{name}", exist_ok=True)
        for i in ids:
            if os.path.exists(f"{ROOT}/creators/{name}/{i}.mp4"): print(i, "already here"); continue
            if size() > LIMIT: sys.exit("the 5.5 GB limit is reached")
            _, bad = run(["-f", "b[vcodec=h264][width<=720]/b[width<=720]/b[height<=1280]", "--write-info-json", "-o", f"{ROOT}/creators/{name}/%(id)s.%(ext)s", f"https://www.tiktok.com/@{handle}/video/{i}"])
            print(i, "ok" if os.path.exists(f"{ROOT}/creators/{name}/{i}.mp4") else "NOT downloaded " + bad)
