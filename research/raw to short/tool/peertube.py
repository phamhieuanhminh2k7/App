"""PeerTube: servers where people host their own films, open to everybody without a sign-in.
  python peertube.py sweep                      many everyday words through the public search; people with many short own films first -> raw-work/work/people.json
  python peertube.py list <account@host>        their films: length s | shape (wide/tall) | date | licence | name | address
  python peertube.py fetch <name> <address> ... into raw-work/creators/<name>/ with yt-dlp, at most 720p, with .info.json
A server that refuses or asks for a sign-in is left alone and written to raw-work/refused.txt."""
import sys, os, json, time, subprocess, urllib.request, urllib.parse, collections, concurrent.futures as cf
sys.stdout.reconfigure(encoding="utf-8", errors="replace"); ROOT = "C:/Users/Quan/raw-work"
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "raw-research/1.0", "Accept": "application/json"}), timeout=30))
def refused(s): open(ROOT + "/refused.txt", "a", encoding="utf-8").write(time.strftime("%Y-%m-%d %H:%M ") + s + "\n"); print("REFUSED", s)
WORDS = """vlog;phone vlog;short;shorts;quick update;my day;day in the life;pc build;computer repair;retro computer;laptop;linux phone;unboxing;review;quick tip;cooking;recipe;baking;bread;kitchen;dinner;workout;gym;running;run;climbing;cycling;bike ride;bike commute;bicycle repair;motorcycle;car repair;van life;camping;hiking;walk;walking;travel;train;market;thrift;flea market;workshop;woodworking;welding;blacksmith;repair;fix;soldering;3d printing;garden;allotment;chickens;goats;farm;sheep;dog;cat;horse;beekeeping;bees;fishing;foraging;homestead;story time;rant;thoughts;talking;lesson;maths;science experiment;teacher;how to;guitar lesson;drawing;painting;knitting;sewing;pottery;leather;knife;restoration;house renovation;plumbing;electrician;solar;ham radio;keyboard;shop;product;coffee;tea;beer;food review;taste test;kayak;sailing;boat;skate;winter;snow;storm;behind the scenes;studio;art""".split(";")
if sys.argv[1] == "sweep":
    P = collections.defaultdict(dict)
    def ask(a):
        w, lo, hi = a
        for k in range(3):
            try: return get("https://sepiasearch.org/api/v1/search/videos?" + urllib.parse.urlencode({"search": w, "languageOneOf": "en", "count": 100, "durationMin": lo, "durationMax": hi, "nsfw": "false", "sort": "-match"}))["data"]
            except Exception as e: time.sleep(2 + 3 * k)
        return []
    with cf.ThreadPoolExecutor(3) as ex:
        for V in ex.map(ask, [(w, lo, hi) for w in WORDS for lo, hi in ((12, 180), (240, 1500))]):
            for v in V: P[v["account"]["name"] + "@" + v["account"]["host"]][v["url"]] = [v["duration"], v["name"], v["publishedAt"][:10], v.get("aspectRatio")]
    json.dump(P, open(ROOT + "/work/people.json", "w", encoding="utf-8"))
    L = [(sum(x[0] <= 180 for x in V.values()), sum(x[0] >= 240 for x in V.values()), a, V) for a, V in P.items()]
    for s, l, a, V in sorted(L, key=lambda x: -min(x[0], 12) - min(x[1], 5)):
        if s >= 4: print(s, l, a, "|", " / ".join(x[1][:38] for x in sorted(V.values(), key=lambda x: x[0])[:7]))
elif sys.argv[1] == "list":
    a, h = sys.argv[2].split("@"); st = 0; n = 0
    while st < 300:
        try: D = get(f"https://{h}/api/v1/accounts/{a}/videos?count=100&start={st}&sort=-publishedAt")
        except Exception as e: refused(f"{h} list {a}: {e}"); break
        for v in D["data"]: print(v["duration"], "|", {None: "?"}.get(v.get("aspectRatio"), "tall" if (v.get("aspectRatio") or 1) < 1 else "wide"), "|", v["publishedAt"][:10], "|", v["licence"]["label"][:22], "|", v["name"][:80], "|", v["url"])
        st += 100
        if st >= D["total"]: break
else:
    out = f"{ROOT}/creators/{sys.argv[2]}"; os.makedirs(out, exist_ok=True)
    for u in sys.argv[3:]:
        if sum(os.path.getsize(os.path.join(d, f)) for d, _, F in os.walk(ROOT + "/creators") for f in F) > 5.7e9: sys.exit("the 5.7 GB limit is reached")
        host = u.split("/")[2]; r = subprocess.run([sys.executable, "-m", "yt_dlp", "--no-warnings", "-f", "b[height<=720]/bv*[height<=720]+ba/b[width<=720]/bv*[width<=720]+ba/wb/w", "--merge-output-format", "mp4", "--remux-video", "mp4", "--write-info-json", "-o", out + "/%(id)s.%(ext)s", "peertube:" + host + ":" + u.rstrip("/").split("/")[-1]], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT + "/work")
        if r.returncode: refused(f"{u}: {r.stderr.strip()[-250:]}")
        else: print("ok", u)
