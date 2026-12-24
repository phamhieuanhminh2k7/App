# The careful hand of the skill find-resource: looks in sources whose licence stands on every single item, takes ONE file, writes down everything about it. Nothing is signed in to, nothing found is run.
#   python .claude/skills/find-resource/fetch_one.py look fonts "heavy narrow"            open fonts (Google Fonts' own store on GitHub): name, kind, licence
#   python .claude/skills/find-resource/fetch_one.py look sounds|pictures "paper rustle"  Wikimedia Commons, only CC0 and public domain, with what else the page warns of
#   python .claude/skills/find-resource/fetch_one.py take <video folder> font <name> "what for" [--skill NAME]
#   python .claude/skills/find-resource/fetch_one.py take <video folder> commons "File:Name.ogg" "what for" [--skill NAME]
# It lands in <video folder>/fetched/<id>/ with a line in <video folder>/fetched/fetched.json. It is that video's; into the shared database it comes only by the check at the end of SKILL.md.
import os, re, sys, json, html, time, hashlib, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); sys.path.insert(0, os.path.join(APP, "engine")); sys.stdout.reconfigure(encoding="utf-8")
import finder as F, resources as R, safe
RAW, API = "https://raw.githubusercontent.com/google/fonts/main/", "https://commons.wikimedia.org/w/api.php?"
HOSTS = ("raw.githubusercontent.com", "upload.wikimedia.org", "commons.wikimedia.org"); MOST = 20e6; DAY = time.strftime("%Y-%m-%d")
OPEN = re.compile(r"^(cc0|cc-zero|pd|public domain)", re.I); STAND_OFF = re.compile(r"trademark|personality|insignia|costume|currency|communist|nazi", re.I); NEVER = re.compile(r"\b(logo|screenshot|film still|movie|trailer|celebrity|portrait of|minecraft|pokemon|nintendo|among us|disney|marvel|star wars|anime)\b", re.I)
START = {".ttf": (b"\0\1\0\0", b"true"), ".otf": (b"OTTO",), ".ogg": (b"OggS",), ".oga": (b"OggS",), ".wav": (b"RIFF",), ".flac": (b"fLaC",), ".mp3": (b"ID3", b"\xff\xfb", b"\xff\xf3"), ".png": (b"\x89PNG",), ".jpg": (b"\xff\xd8",), ".jpeg": (b"\xff\xd8",)}
def stop(t): print("NOT TAKEN: " + t); sys.exit(1)
def get(url, most=MOST):
    if urllib.parse.urlsplit(url).hostname not in HOSTS: stop("this address is none of the sources of the skill")
    try:
        with F._open(url, 60) as r: b = r.read(int(most) + 1)
    except F.urllib.error.HTTPError as e:
        if e.code == 429: stop(f"the source says: too many requests. Ask it nothing for {e.headers.get('Retry-After') or 'some'} seconds or more (it is no answer that nothing was found)")
        raise
    return b if len(b) <= most else stop(f"it is larger than {most / 1e6:.0f} MB")
def commons(**q): return json.loads(get(API + urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", **q}), 8e6)).get("query", {}).get("pages", {}).values()
def facts(p):
    i = (p.get("imageinfo") or [{}])[0]; m = {k: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(v.get("value", ""))))).strip() for k, v in (i.get("extmetadata") or {}).items()}
    return {"title": p.get("title", ""), "url": i.get("url", ""), "page": i.get("descriptionurl", ""), "bytes": i.get("size", 0), "seconds": i.get("duration"), "licence": m.get("LicenseShortName", ""), "terms": m.get("UsageTerms", ""), "licence page": m.get("LicenseUrl", ""), "by": m.get("Artist", "")[:120], "credit": m.get("Credit", "")[:200], "about": m.get("ImageDescription", "")[:240], "warns of": m.get("Restrictions", ""), "date": m.get("DateTimeOriginal", "")[:30]}
def why_not(x): return f"its licence is \"{x['licence']}\", not CC0 or public domain" if not OPEN.match(x["licence"]) else f"the page warns of: {x['warns of']}" if STAND_OFF.search(x["warns of"]) else f"its name or text speaks of something never taken: {NEVER.search(x['title'] + ' ' + x['about'])[0]}" if NEVER.search(x["title"] + " " + x["about"]) else ""
def font(name):
    n = re.sub(r"[^a-z0-9]", "", name.lower()); meta = get(f"{RAW}ofl/{n}/METADATA.pb", 1e6).decode("utf-8"); one = lambda k: (re.search(rf'^\s*{k}: "([^"]*)"', meta, re.M) or [0, ""])[1]; files = re.findall(r'^\s*filename: "([^"]+)"', meta, re.M); w = dict(zip(files, re.findall(r"^\s*weight: (\d+)", meta, re.M)))
    return {"dir": n, "name": one("name"), "by": one("designer"), "licence": one("license"), "kind": one("category") or ", ".join(re.findall(r'category: "([^"]+)"', meta)), "files": files, "weights": w, "copyright": one("copyright")}
def note(folder, i, d, blobs):
    d_ = os.path.join(folder, "fetched", i); os.makedirs(d_, exist_ok=True); [open(os.path.join(d_, n), "wb").write(b) for n, b in blobs.items()]; f = os.path.join(folder, "fetched", "fetched.json"); L = [x for x in safe.read_json(f, []) or [] if x["id"] != i]
    x = {"id": i, **d, "files": {n: {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()} for n, b in blobs.items()}, "taken": time.strftime("%Y-%m-%d %H:%M"), "shelf": "fetched for this video", "in the shared database": "no: its licence was not checked by a second one yet"}; safe.write_json(f, L + [x]); print(json.dumps(x, ensure_ascii=False, indent=1))
a = sys.argv[1:]; skill = a[a.index("--skill") + 1] if "--skill" in a else None
if len(a) >= 3 and a[0] == "look":
    if a[1] == "fonts":
        for n in [x for x in re.split(r"[,;]", a[2]) if x.strip()]:
            try: x = font(n); print(f"{x['name']} | {x['kind']} | {x['licence']} | by {x['by']} | {', '.join(x['files'][:4])} | {x['copyright'][:120]}")
            except Exception as e: print(f"{n}: not in the open part of the store ({str(e)[:60]})")
    else:
        for p in sorted(commons(generator="search", gsrsearch=f"{a[2]} filetype:{'audio' if a[1] == 'sounds' else 'bitmap|drawing'}", gsrnamespace=6, gsrlimit=30), key=lambda p: p.get("index", 0)): x = facts(p); w = why_not(x); print(("NO  " + w if w else "ok  ") + f" | {x['title']} | {x['licence']} | by {x['by'][:50]} | {x['bytes'] / 1e6:.2f} MB" + (f" {x['seconds']:.1f} s" if x["seconds"] else "") + f" | {x['about'][:110]} | {x['page']}")
elif len(a) >= 5 and a[0] == "take":
    folder, what, name, purpose = a[1:5]
    if what == "font":
        x = font(name)
        if x["licence"] != "OFL": stop(f"its licence is {x['licence']}, not OFL")
        file = max(x["files"], key=lambda f: (x["weights"].get(f) == "400", -len(f))); lic = get(f"{RAW}ofl/{x['dir']}/OFL.txt", 1e5)
        if b"SIL OPEN FONT LICENSE Version 1.1" not in lic.upper().replace(b"SIL OPEN FONT LICENSE VERSION 1.1", b"SIL OPEN FONT LICENSE Version 1.1"): stop("the licence text beside it is not the Open Font License 1.1")
        blobs = {file: get(f"{RAW}ofl/{x['dir']}/{urllib.parse.quote(file)}"), "OFL.txt": lic}; i = "font-" + re.sub(r"[^a-z0-9]+", "-", x["name"].lower()); d = {"what": x["name"], "for": purpose, "kind": "font", "by": x["by"], "licence": "OFL 1.1", "words": re.search(r"^Copyright.*$", lic.decode("utf-8"), re.M)[0], "page": f"https://github.com/google/fonts/tree/main/ofl/{x['dir']}", "address": f"{RAW}ofl/{x['dir']}/{file}"}
    else:
        x = next((facts(p) for p in commons(titles=name)), None)
        if not x or not x["url"]: stop("there is no such file")
        if w := why_not(x): stop(w)
        if x["bytes"] > MOST: stop(f"{x['bytes'] / 1e6:.0f} MB is too large")
        e = os.path.splitext(urllib.parse.urlsplit(x["url"]).path)[1].lower(); file = "file" + e; blobs = {file: get(x["url"])}; i = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(name[5:])[0].lower()).strip("-")[:40]; d = {"what": x["title"], "for": purpose, "kind": "sound" if e in (".ogg", ".oga", ".wav", ".flac", ".mp3") else "picture", "by": x["by"], "licence": x["licence"], "words": x["terms"] or x["licence"], "page": x["page"], "address": x["url"], "about": x["about"], "credit": x["credit"], "warns of": x["warns of"], "seconds": x["seconds"]}
    e = os.path.splitext(file)[1].lower()
    if not any(blobs[file].startswith(s) for s in START.get(e, ())): stop(f"what came is no {e or 'known'} file")
    mb = sum(map(len, blobs.values())) / 1e6
    try: hold = R.allow(skill, f"{d['what']} ({d['licence']})", mb, 0, "free_licence", folder)
    except R.Over as o: stop(o.why)
    note(folder, i, d, blobs); R.book(skill, d["what"], d["page"], mb, video=folder, scope="video", file=os.path.join(folder, "fetched", i, file), hold=hold)
else: print(open(__file__, encoding="utf-8").read().split("\nimport")[0])
