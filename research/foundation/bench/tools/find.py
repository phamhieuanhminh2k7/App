"""Search the free sources that answer programs. Prints one line per hit; downloads nothing.
python find.py commons "cooking" [n]    python find.py nasa "launch" [n]    python find.py archive "prelinger travel" [n]
python find.py mixkit "https://mixkit.co/free-stock-video/cooking/"      python find.py commonscat "Category:Videos of cooking" [n]"""
import urllib.error, sys, json, re, time, urllib.parse as U, urllib.request as R
sys.stdout.reconfigure(encoding="utf-8")
def get(u):
    for k in range(6):
        try: t = R.urlopen(R.Request(u, headers={"User-Agent": "VideoBenchResearch/1.0 (research script)"}), timeout=40).read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503): raise
            t = "too-busy"
        if "too-busy" not in t[:300]: return t
        time.sleep(5 * (k + 1))
    sys.exit("the source is too busy: use commonscat (categories), or another source, and come back")
strip = lambda s: re.sub(r"\s+", " ", re.sub("<[^>]+>", "", s or "")).strip()
kind, q = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 20
if kind in ("commons", "commonscat"):
    gen = {"generator": "search", "gsrsearch": "filetype:video " + q, "gsrnamespace": 6, "gsrlimit": n} if kind == "commons" else {"generator": "categorymembers", "gcmtitle": q, "gcmtype": "file", "gcmlimit": n}
    d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + U.urlencode({"action": "query", "format": "json", "prop": "videoinfo", "viprop": "url|size|extmetadata|derivatives", **gen})))
    for p in d.get("query", {}).get("pages", {}).values():
        v = (p.get("videoinfo") or [{}])[0]; m = v.get("extmetadata", {}); g = lambda k: strip(m.get(k, {}).get("value"))
        print(f"\n{p['title']}\n  {v.get('duration')} s  {v.get('width')}x{v.get('height')}  {round(v.get('size', 0) / 1e6)} MB  licence={g('LicenseShortName')}  by={g('Artist')[:60]}\n  page={v.get('descriptionurl')}\n  file={v.get('url')}\n  about={g('ImageDescription')[:200]}")
        for x in v.get("derivatives", []):
            if x.get("height") in (720, 1080) and ".webm" in x.get("src", ""): print(f"  smaller={x['height']}p {x['src']}")
elif kind == "nasa":
    d = json.loads(get("https://images-api.nasa.gov/search?" + U.urlencode({"q": q, "media_type": "video", "page_size": n})))
    for i in d["collection"]["items"]:
        x = i["data"][0]; print(f"\n{x['nasa_id']} | {x['title']} | {x.get('center')} | {x.get('date_created', '')[:10]}\n  about={strip(x.get('description'))[:220]}\n  files: python find.py nasafiles \"{x['nasa_id']}\"")
elif kind == "nasafiles":
    d = json.loads(get("https://images-api.nasa.gov/asset/" + U.quote(q)))
    print("\n".join(i["href"].replace("http://", "https://").replace(" ", "%20") for i in d["collection"]["items"] if i["href"].endswith((".mp4", ".mov", ".srt", ".vtt"))))
elif kind == "archive":
    d = json.loads(get("https://archive.org/advancedsearch.php?" + U.urlencode({"q": f"mediatype:movies AND licenseurl:* AND ({q})", "fl[]": ["identifier", "title", "licenseurl", "creator", "runtime"], "rows": n, "output": "json"}, doseq=True)))
    for x in d["response"]["docs"]: print(x)
elif kind == "archivefiles":
    d = json.loads(get("https://archive.org/metadata/" + q)); m = d["metadata"]; print({k: strip(str(m.get(k)))[:300] for k in ("title", "creator", "licenseurl", "rights", "description")})
    for f in d["files"]:
        if f["name"].lower().endswith((".mp4", ".mpeg", ".webm", ".mov", ".ogv")): print(f.get("length"), f.get("height"), round(int(f.get("size", 0)) / 1e6), "MB", "https://archive.org/download/" + q + "/" + U.quote(f["name"]))
elif kind == "mixkit":
    h = get(q); seen = set()
    print("licences named on page:", set(re.findall(r"Stock Video (?:Free|Restricted) License", re.sub(r"\s+", " ", strip(h)))))
    for a in re.findall(r'href="(/free-stock-video/[a-z0-9-]+-\d+/)"', h):
        if a not in seen: seen.add(a); print("https://mixkit.co" + a, " id", a.rstrip("/").rsplit("-", 1)[1])
    print("file form: https://assets.mixkit.co/videos/<id>/<id>-1080.mp4 or -720.mp4 ; open the clip's page and read its licence (take only 'Free License')")
