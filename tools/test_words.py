# Free check of the words on screen: one word for one thing on the PC, on the phone and in what the assistant says (engine/standing.py holds them).
# It reads the files only: every text between quotes in the pages and in the engine's sentences for him. A variant that was given up fails here.
#   python tools/test_words.py
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.dirname(HERE); sys.path[:0] = [os.path.join(APP, "engine")]
import standing
sys.stdout.reconfigure(encoding="utf-8")
ok = bad = 0
def t(name, cond, more=""):
    global ok, bad
    if cond: ok += 1; print("ok  ", name)
    else: bad += 1; print("FAIL", name, ascii(more)[:900])
read = lambda *p: open(os.path.join(APP, *p), encoding="utf-8").read()
# what was given up -> (its pattern, the word that stays)
GONE = [(r"(?i)\bnot now\b", standing.REST + " (the whole video), " + standing.LATER + " (one thing)"), (r"(?i)\bfor later\b", standing.LATER), (r"(?i)\bput(s|ting)? (it |this )?aside\b|\bput \S+ aside\b", standing.LATER + ", or rest"), (r"\bParked\b|(?i:\b(is|was) parked\b)", standing.WORDS["parked"]),
        (r"(?i)\btake it up again\b", "Go on"), (r"(▶|&#9654;) ?Run\b", "Start, Go on"), (r"(?i:\b(video|\}) is ready\b(?!:))|^Ready( to run)?$", standing.WORDS["finished"]), (r"\bbroke$", "stopped"), (r"(?i)\bopen the skill\b|\bnew skill\b|\bthis skill\b|\bwith a skill\b", "project"), (r"(?i)\bvideo at most\b|\bsum for a video\b", "ceiling")]
PAGES = [("preview", f) for f in sorted(os.listdir(os.path.join(APP, "preview"))) if f.endswith((".ts", ".html"))] + [("phone", "h", "app.js"), ("phone", "h", "index.html"), ("phone", "h", "away.js"), ("phone", "api.js")]
ENGINE = [("engine", f + ".py") for f in ("standing", "desk", "phone_app", "phone_link", "lead", "flow_app")]
TEXT = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'|`(?:\\.|[^`\\])*`|>[^<>{}\n]+<')
# what is no word of ours on a screen: what HE may say or once said (the engine still understands it)
MINE = {"engine/phone_app.py": ("Not now", "not now"), "engine/lead.py": ("not now",)}
def found(path, text):
    out = []
    for n, l in enumerate(text.splitlines(), 1):
        code = re.sub(r"(^|\s)(//|#(?=\s)).*$", "", l) if not path.endswith(".html") else l
        if path.startswith("engine/") and re.search(r'^\s*"""|re\.(match|compile|sub)\(', code) or path.startswith("preview/") and "choices.some(c => /^" in code: code = re.sub(r"re\.(match|compile|sub)\(r?\"[^\"]*\"|/\^[^/]*/i|\"\"\".*", "", code)
        for m in TEXT.finditer(code):
            w = m[0][1:-1].strip()
            if w in MINE.get(path, ()): continue
            out += [f"{path}:{n} \"{w[:70]}\" -> {stay}" for p, stay in GONE if re.search(p, w)]
    return out
for L, what in ((PAGES, "the pages of the PC and of the phone"), (ENGINE, "the engine's sentences for him")):
    F = [x for p in L for x in found("/".join(p), read(*p))]; t(f"no word that was given up: {what}", not F, F)
for sample in ('"Not now"', '"Leave it for later"', '"Parked"', '"▶ Run"', '"Open the skill"', '"The video is ready"', "'Ready'", '"broke"'): t(f"  ... it would be found: {sample}", found("preview/x.ts", f"make({sample});"))
table = lambda s, name: dict(re.findall(r'"?(\w+)"?: "([^"]*)"', re.search(name + r"[^{]*\{([^}]*)\}", s)[1])); W = standing.WORDS
pc = table(read("preview", "list.ts"), r"export const SAYS: Record<string, string> ="); t("the states of a video, on the PC", pc == {k: w.lower() for k, w in W.items()}, pc)
ph = table(read("phone", "h", "app.js"), r"var WORD ="); names = {"waits": "waiting", "finished": "done"}; t("  ... and on the phone", ph == {names.get(k, k): w for k, w in W.items()}, ph)
t("both offer the same two ways to put off", all(f'"{standing.REST}"' in read("preview", f) for f in ("video.ts",)) and standing.LATER in read("preview", "place_notifications.ts") and ">Not yet<" in read("phone", "h", "app.js"))
print(f"{ok} passed, {bad} failed"); sys.exit(1 if bad else 0)
