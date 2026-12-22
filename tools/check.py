# The checker: is this project file well formed, and does everything in it make sense?
# usage: python tools/check.py <project.json>           problems and warnings, in plain words
#        python tools/check.py <project.json> --times   also the start and end of every item
# It changes nothing. Exit code 0 = no problems. It needs nothing but Python.
import sys, os, json, re, time

HERE = os.path.dirname(os.path.abspath(__file__))
FORMAT = os.path.join(os.path.dirname(HERE), "format")

# =====================================================================================================
# 1. the shape: a small reader of JSON Schema (only the words our two schemas use)
# =====================================================================================================
KNOWN = {"$schema", "$defs", "$ref", "title", "description", "type", "properties", "required", "additionalProperties", "propertyNames", "items",
         "minItems", "maxItems", "minProperties", "enum", "const", "pattern", "minimum", "maximum", "exclusiveMinimum", "minLength", "anyOf"}
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool}

def is_type(v, t):
    if t == "number": return isinstance(v, (int, float)) and not isinstance(v, bool)
    if t == "integer": return isinstance(v, int) and not isinstance(v, bool)
    return isinstance(v, TYPES[t])

def shape(v, s, root, path, out):
    unknown = set(s) - KNOWN
    if unknown: raise ValueError(f"the schema uses a word this checker does not know: {unknown}")
    if "$ref" in s:
        t = root
        for k in s["$ref"].lstrip("#/").split("/"): t = t[k]
        shape(v, t, root, path, out)
    if "const" in s and v != s["const"]: out.append((path, f"must be {s['const']!r}, not {v!r}"))
    if "enum" in s and v not in s["enum"]: out.append((path, f"{v!r} is not one of: {', '.join(map(str, s['enum']))}"))
    if "type" in s:
        ts = s["type"] if isinstance(s["type"], list) else [s["type"]]
        if not any(is_type(v, t) for t in ts): out.append((path, f"must be a {' or '.join(ts)}")); return
    if isinstance(v, str):
        if "pattern" in s and not re.search(s["pattern"], v): out.append((path, f"{v!r} is not written the way this field needs"))
        if len(v) < s.get("minLength", 0): out.append((path, "is empty"))
    if is_type(v, "number"):
        if "minimum" in s and v < s["minimum"]: out.append((path, f"{v} is below {s['minimum']}"))
        if "maximum" in s and v > s["maximum"]: out.append((path, f"{v} is above {s['maximum']}"))
        if "exclusiveMinimum" in s and v <= s["exclusiveMinimum"]: out.append((path, f"{v} must be above {s['exclusiveMinimum']}"))
    if isinstance(v, dict):
        props = s.get("properties", {})
        for k in s.get("required", []):
            if k not in v: out.append((path, f"'{k}' is missing"))
        if len(v) < s.get("minProperties", 0): out.append((path, "is empty"))
        for k, x in v.items():
            if "propertyNames" in s: shape(k, s["propertyNames"], root, f"{path}/{k} (the name)", out)
            if k in props: shape(x, props[k], root, f"{path}/{k}", out)
            elif s.get("additionalProperties") is False: out.append((path, f"'{k}' does not belong here"))
            elif isinstance(s.get("additionalProperties"), dict): shape(x, s["additionalProperties"], root, f"{path}/{k}", out)
    if isinstance(v, list):
        if len(v) < s.get("minItems", 0) or len(v) > s.get("maxItems", 10 ** 9): out.append((path, f"has {len(v)} entries, which is not allowed"))
        if "items" in s:
            for i, x in enumerate(v): shape(x, s["items"], root, f"{path}/{x['id'] if isinstance(x, dict) and 'id' in x else i}", out)
    if "anyOf" in s:
        tries = []
        for b in s["anyOf"]:
            t = b
            while "$ref" in t:
                name = t["$ref"]; t = root
                for k in name.lstrip("#/").split("/"): t = t[k]
            e = []; shape(v, b, root, path, e)
            if not e: break
            kind = t.get("properties", {}).get("kind", {})
            fits = isinstance(v, dict) and "kind" in v and (kind.get("const") == v["kind"] or v["kind"] in kind.get("enum", []))
            tries.append((not fits, any(x[0] == path and x[1].startswith("must be a ") for x in e), len(e), e))
        else:
            if isinstance(v, dict) and "kind" in v and all(x[0] for x in tries): out.append((path, f"kind {v['kind']!r} is not allowed here"))
            else: out += min(tries, key=lambda x: x[:3])[3]

def no_doubles(pairs):
    d = {}
    for k, v in pairs:
        if k in d: raise ValueError(f"the name {k!r} is used twice in the same place")
        d[k] = v
    return d
def real(x): return isinstance(x, (int, float)) and not isinstance(x, bool)
def read(path):
    for k in range(20):                                                       # Windows: a file that is being put in place at this moment cannot be opened: it is a moment later
        try:
            with open(path, encoding="utf-8") as f: return json.load(f, object_pairs_hook=no_doubles)
        except PermissionError:
            if k == 19: raise
            time.sleep(0.05 * (k + 1))

# =====================================================================================================
# 2. the meaning
# =====================================================================================================
class Refused(Exception): pass
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
BETWEEN = ("dissolve", "push", "slide", "whip", "zoom", "wipe", "iris", "mask", "dip")       # ways from one shot into the next: half before, half after the cut
PUNCH = 0.2           # a punch without length or end: how long it takes to settle

NUMBER = re.compile(r"\d[\d,]*(\.\d+)?")
TIME = re.compile(r"^(?:marker\((?P<marker>[a-z0-9_]+)\)|(?P<item>[a-z][a-z0-9_]*)(?:\.say\((?P<say>[^()#]+?)(?: #(?P<nth>\d+))?\))?\.(?P<edge>start|end))(?: (?P<sign>[+-]) (?P<sec>[0-9.]+))?$")

def merged(style, own):
    out = dict(style)
    for k, v in own.items(): out[k] = {**out[k], **v} if isinstance(v, dict) and isinstance(out.get(k), dict) and k == "layout" else v
    return {k: v for k, v in out.items() if not (k in ("enter", "exit") and v == "none")}       # "none": not even the one of its style

class Project:
    def __init__(self, p, m):
        self.p, self.m = p, m["resources"]
        self.items, self.parent, self.track, self.next, self.order = {}, {}, {}, {}, []
        self.problems, self.warnings, self.guessed = [], [], {}
        for tr in p["tracks"]:
            for i, it in enumerate(tr["items"]):
                self.put(it, tr, None)
                if tr["kind"] == "shots": self.next[it["id"]] = tr["items"][i + 1]["id"] if i + 1 < len(tr["items"]) else None
                for part in it.get("parts", []): self.put(part, tr, it["id"])
        self.known, self.busy = {}, []
    def bad(self, where, what): self.problems.append((where, what))
    def put(self, it, tr, parent):
        i = it["id"]
        if i in self.items: self.bad(i, "this id is used twice: every id must be its own"); return
        st = it.get("style")
        if st is not None and st not in self.p["styles"]: self.bad(i, f"there is no style '{st}'"); st = None
        self.items[i] = merged({k: v for k, v in self.p["styles"].get(st, {}).items() if k != "note"}, it)
        self.parent[i], self.track[i] = parent, tr; self.order.append(i)

    # ---------- times ----------
    def time(self, expr, who):
        """the second an expression means"""
        if not isinstance(expr, str): return float(expr)
        g = TIME.match(expr)
        if g["marker"]:
            if g["marker"] not in self.p["markers"]: raise Refused(f"there is no marker '{g['marker']}'")
            t = self.when(("marker", g["marker"]))
        else:
            i = g["item"]
            if i not in self.items: raise Refused(f"it hangs on '{i}', which does not exist")
            if g["say"]: t = self.word(i, g["say"], int(g["nth"]) if g["nth"] else None, g["edge"], who)
            else: t = self.when((g["edge"], i))
        return t + (float(g["sec"]) if g["sec"] else 0.0) * (-1 if g["sign"] == "-" else 1)
    def word(self, i, phrase, nth, edge, who):
        ws = self.m.get(self.items[i].get("resource"), {}).get("words")
        if not ws: raise Refused(f"'{i}' has no spoken words to hang on")
        have, want = [norm(w["w"]) for w in ws], [norm(x) for x in phrase.split()]
        hits = [k for k in range(len(have) - len(want) + 1) if have[k:k + len(want)] == want]
        if not hits: raise Refused(f"'{i}' does not say \"{phrase}\"")
        if len(hits) > 1 and nth is None: raise Refused(f"'{i}' says \"{phrase}\" {len(hits)} times: write #1, #2...")
        if nth and nth > len(hits): raise Refused(f"'{i}' says \"{phrase}\" only {len(hits)} time(s)")
        w = ws[hits[(nth or 1) - 1] + (len(want) - 1 if edge == "end" else 0)]
        if w.get("guessed"): self.guessed.setdefault((i, w["w"]), []).append(who)
        s = self.items[i].get("source", {}); a = s.get("from", 0)
        if w["s"] < a - 0.02 or w["e"] > s.get("to", 9e9) + 0.02: raise Refused(f"'{i}' does not say \"{phrase}\" any more: that part of its take is cut away")
        return self.when(("start", i)) + (w["e" if edge == "end" else "s"] - a) / s.get("speed", 1)
    def when(self, key):
        if key in self.known: return self.known[key]
        if key in self.busy: raise Refused("the times go round in a circle: " + " -> ".join(k[1] for k in self.busy[self.busy.index(key):] + [key]))
        self.busy.append(key)
        try: t = self.compute(*key)
        finally: self.busy.pop()
        self.known[key] = t
        return t
    def compute(self, what, i):
        if what == "marker": return self.time(self.p["markers"][i]["at"], i)
        if what == "project": return self.time(self.p["end"], "the end")
        it, par = self.items[i], self.parent[i]
        res = self.m.get(it.get("resource"), {}); on = it.get("place", {}).get("on") or it.get("on")
        if what == "start":
            if "start" in it:
                t = self.time(it["start"], i)
                return t - (res.get("peak_at", 0.0) - it.get("source", {}).get("from", 0)) / it.get("source", {}).get("speed", 1) if it.get("align") == "peak" else t
            if on in self.items: return self.when(("start", on))
            if par: return self.when(("start", par))
            raise Refused("it has no start")
        if "end" in it: return self.time(it["end"], i)
        if "length" in it: return self.when(("start", i)) + it["length"]
        if i in self.next: return self.when(("start", self.next[i])) if self.next[i] else self.when(("project", ""))
        kind = it["kind"]; r = self.p["resources"].get(it.get("resource"), {})
        if kind in ("voice", "sound"):
            s = it.get("source", {}); whole = (s["to"] if "to" in s else res.get("length", 0)) - s.get("from", 0)
            return self.when(("start", i)) + whole / s.get("speed", 1)
        if kind == "image" and r.get("type") == "animation" and not r.get("loop"): return self.when(("start", i)) + res["length"] / it.get("source", {}).get("speed", 1)
        if on in self.items: return self.when(("end", on))
        if par: return self.when(("end", par))
        return self.when(("project", ""))
    def span(self, i): return self.when(("start", i)), self.when(("end", i))

    # ---------- the checks ----------
    def check(self):
        p = self.p; W = p["canvas"]
        zones = {"frame": [0, 0, W["width"], W["height"]], **W["zones"]}
        for n, z in zones.items():
            if z[0] < 0 or z[1] < 0 or z[0] + z[2] > W["width"] or z[1] + z[3] > W["height"]: self.bad(n, "this zone sticks out of the frame")
        for n, r in p["resources"].items():
            folder, rel = r["file"].split(":", 1)
            if folder not in p["folders"]: self.bad(n, f"there is no folder '{folder}'"); continue
            if not os.path.exists(os.path.join(p["folders"][folder], rel)): self.bad(n, f"the file is not there: {rel}")
            if n not in self.m: self.bad(n, "it was never measured"); continue
            if r["type"] == "voice":
                if not self.m[n].get("words"): self.bad(n, "a voice take without word times")
                elif [norm(x) for x in r.get("text", "").split()] != [norm(w["w"]) for w in self.m[n]["words"]]: self.bad(n, "its text is not the words that were measured")
            w, h = self.m[n].get("width"), self.m[n].get("height")
            for rn, a in r.get("regions", {}).items(): self.area(f"{n} / {rn}", a, w, h)
            for k in ("piece_at", "anchor"):
                if isinstance(r.get(k), list) and w and not (0 <= r[k][0] <= w and 0 <= r[k][1] <= h): self.bad(n, f"its {k} lies outside the picture ({w} x {h})")
            if "same_colors_as" in r and "recolor" not in p["resources"].get(r["same_colors_as"], {}): self.bad(n, "same_colors_as points at nothing with colours")
        try: total = self.when(("project", ""))
        except Refused as e: self.bad("the end of the video", str(e)); total = None
        for n in p["markers"]:
            try: self.when(("marker", n))
            except Refused as e: self.bad(f"marker {n}", str(e))
        for i in self.order: self.one(i, zones, total)
        for tr in p["tracks"]: self.whole_track(tr, total)
        for (line, w), who in self.guessed.items():
            self.warnings.append((line, f"the machine did not hear \"{w}\", its time is an estimate. Hanging on it: {', '.join(dict.fromkeys(who))}"))
        return total
    def area(self, where, a, w, h):
        if a[0] >= a[2] or a[1] >= a[3]: self.bad(where, "this area is empty or inside out")
        elif w and (a[0] < 0 or a[1] < 0 or a[2] > w or a[3] > h): self.bad(where, f"this area sticks out of the picture ({w} x {h})")
    def one(self, i, zones, total):
        it, tr, par = self.items[i], self.track[i], self.parent[i]; R = self.p["resources"]
        rn = it.get("resource"); r = R.get(rn); m = self.m.get(rn, {})
        kind = it["kind"]
        allowed = {"shots": ("clip", "scene"), "overlay": ("clip", "scene", "cutout", "image", "text", "fill"), "voice": ("voice",), "music": ("music",), "sound": ("sound",)}
        if not par and kind not in allowed[tr["kind"]]: self.bad(i, f"a {kind} does not belong on the track '{tr['id']}'")
        if rn is not None:
            if r is None: self.bad(i, f"there is no resource '{rn}'"); return
            fits = {"clip": ("footage",), "cutout": ("footage",), "image": ("image", "animation"), "voice": ("voice",), "music": ("music",), "sound": ("sound",)}[kind]
            if r["type"] not in fits: self.bad(i, f"a {kind} cannot show or play '{rn}', which is {r['type']}")
        try: a, b = self.span(i)
        except Refused as e: self.bad(i, str(e)); return
        if b - a <= 0: self.bad(i, f"it ends ({b:.2f} s) before it starts ({a:.2f} s)"); return
        if total is not None and (a < -0.001 or b > total + 0.05) and kind != "sound": self.bad(i, f"it runs outside the video ({a:.2f} to {b:.2f} s of {total:.2f} s)")
        if "length" in it and "end" in it: self.bad(i, "it has both an end and a length")
        if i in self.next and ("end" in it or "length" in it): self.bad(i, "on this track an item lasts until the next one starts: no end or length")
        if par:
            pa, pb = self.span(par)
            if a < pa - 0.001 or b > pb + 0.001: self.bad(i, f"it shows from {a:.2f} to {b:.2f} s, but its shot '{par}' lasts only from {pa:.2f} to {pb:.2f} s")
        if tr["kind"] in ("shots", "overlay") and tr.get("zone", "frame") not in zones: self.bad(i, f"there is no zone '{tr.get('zone')}'")
        for k in ("on",):
            on = it.get(k) or it.get("place", {}).get("on")
            if on and (on not in self.items or self.parent[on] != par): self.bad(i, f"it is stuck on '{on}', which is not in the same shot")
        if "on_footage" in it.get("place", {}) and self.items[par or i]["kind"] != "clip" and "picture" not in self.items[par or i].get("background", {}): self.bad(i, "it is stuck on a spot of footage, but there is no moving footage or picture under it")
        if kind == "scene" and "picture" in it.get("background", {}): self.picture_view(i, it["background"])
        if kind == "text" and not ("size" in it and "font" in it): self.bad(i, "this text has no size or no font")
        if it.get("duck") and kind != "music": self.bad(i, "only music goes down under the voice (duck); a voice or a sound does not")
        if kind == "image" and "recolor" in it:
            c = r.get("recolor") or R.get(r.get("same_colors_as"), {}).get("recolor", {})
            if it["recolor"] not in c: self.bad(i, f"'{rn}' has no colour '{it['recolor']}'")
        for key, holder in (("crop", rn), ("around", (self.items.get(it.get("on")) or {}).get("resource"))):
            if key in it:
                regions = R.get(holder, {}).get("regions", {})
                if isinstance(it[key], str) and it[key] not in regions: self.bad(i, f"'{holder}' has no region '{it[key]}'")
                elif not isinstance(it[key], str): self.area(i, it[key], self.m.get(holder, {}).get("width"), self.m.get(holder, {}).get("height"))
        if "view" in it:
            w = [k[0] for k in it["view"]]
            if "camera_part" in it and not 0 <= it["camera_part"][0] < it["camera_part"][1] <= 1: self.bad(i, "its camera_part must go from a smaller to a larger share")
            if w != sorted(set(w)) or w[0] != 0 or w[-1] > 1: self.bad(i, "the camera's steps must begin at 0 and go up to 1")
            for k in it["view"]:
                if not (0 <= k[1] <= m.get("width", 9e9) and 0 <= k[2] <= m.get("height", 9e9) and k[3] > 0): self.bad(i, f"the camera looks outside the footage: {k}")
        for what in ("changes", "effects"):
            for c in it.get(what, []):
                try:
                    t = self.time(c.get("at", c.get("start", a)), i); e = self.time(c["end"], i) if "end" in c else t + c.get("over", c.get("length", PUNCH if c.get("type") == "punch" else 0))
                    if "every" in c:                                        # a change that repeats: till 'until' or the end of the item
                        u = self.time(c["until"], i) if "until" in c else b; e = t
                        if c["every"] <= 0: self.bad(i, "a repeating change needs every: the seconds of one round, above 0")
                        elif c.get("over", 0) > c["every"] / 2 + 1e-9: self.bad(i, f"a repeating change goes there and back in every {c['every']} s, so its over can be at most half of that ({c['every'] / 2:g} s)")
                        if u <= t + 1e-6: self.bad(i, f"a repeating change stops (until, {u:.2f} s) before it begins ({t:.2f} s)")
                        elif u > b + 0.05: self.warnings.append((i, f"a repeating change is cut short by {u - b:.2f} s: the item ends first"))
                        if "glow" in c.get("set", {}): self.bad(i, "a background's glow cannot repeat; repeat a sticker's scale or opacity instead")
                    elif "until" in c: self.bad(i, "until goes with every (a change that repeats)")
                    if t < a - 0.001 or t > b + 0.001: self.bad(i, f"one of its {what} begins at {t:.2f} s, outside the item ({a:.2f} to {b:.2f} s)")
                    elif e > b + 0.05: self.warnings.append((i, f"one of its {what} is cut short by {e - b:.2f} s"))
                except Refused as err: self.bad(i, f"one of its {what}: {err}")
        self.moves(i, it, tr, par, a, b)
        if m.get("length"): self.source(i, it, r, m, a, b)
    def picture_view(self, i, bg):
        """a scene seen through a camera on a large picture (a map): the picture must be an image, the camera inside it"""
        r = self.p["resources"].get(bg["picture"]); m = self.m.get(bg["picture"], {})
        if not r or r["type"] != "image": self.bad(i, f"its background picture '{bg['picture']}' is not an image of the project"); return
        keys = bg.get("view") or []; w = [k[0] for k in keys]
        if keys and (w != sorted(set(w)) or w[0] != 0 or w[-1] > 1): self.bad(i, "the camera's steps must begin at 0 and go up to 1")
        for k in keys:
            if not (0 <= k[1] <= m.get("width", 9e9) and 0 <= k[2] <= m.get("height", 9e9) and k[3] > 0): self.bad(i, f"the camera looks outside the picture: {k}")
    def moves(self, i, it, tr, par, a, b):
        """the newer ways in, ramps, reveals and effects: what each needs"""
        R = self.p["resources"]; e = it.get("enter") if isinstance(it.get("enter"), dict) else {}; how = e.get("how"); shot = tr["kind"] == "shots" and not par
        thing = it["kind"] in ("image", "text", "cutout") and not shot
        if how == "slide" and thing:                                        # a sticker, a text or a cut-out slides in from a side of its zone
            if isinstance(e.get("from"), (int, float)): self.bad(i, "'slide' comes from a side: left, right, up or down")
        elif how in BETWEEN and how != "dissolve":
            if not shot: self.bad(i, f"'{how}' goes from one shot to the next, so only a shot has it. A thing comes in with pop, fade or slide, or with changes")
            elif tr["items"][0]["id"] == i: self.warnings.append((i, f"it is the first shot: its way in ('{how}') has no shot before it and is not seen"))
            else:
                prev = tr["items"][[x["id"] for x in tr["items"]].index(i) - 1]["id"]; pa, pb = self.span(prev)
                if e["length"] / 2 > min(b - a, pb - pa) + 0.001: self.bad(i, f"its '{how}' ({e['length']} s) lies half in this shot and half in '{prev}': at most {2 * min(b - a, pb - pa):.2f} s here")
            if how == "mask" and R.get(e.get("shape"), {}).get("type") != "image": self.bad(i, "a mask needs shape: a picture (image resource) of the project")
            if isinstance(e.get("from"), (int, float)): self.bad(i, f"'{how}' comes from a side: left, right, up or down")
        elif isinstance(e.get("from"), str): self.bad(i, f"'from' as a side is for push, slide, whip and wipe; for '{how}' it is a size")
        for w in ("enter", "exit"):
            x = it.get(w) if isinstance(it.get(w), dict) else {}
            if "color" in x and x.get("how") not in ("dip", "flash"): self.bad(i, f"a colour goes with dip or flash, not with '{x.get('how')}'")
            if "blur" in x and x.get("how") != "zoom": self.bad(i, f"blur goes with the zoom between shots, not with '{x.get('how')}'")
            if w == "exit" and x.get("how") in ("dip", "slide"): self.bad(i, f"'{x['how']}' is a way in: a shot dips into the next with the next shot's enter; a thing goes out with shrink or fade")
        ids = [x["id"] for x in tr["items"]]
        if shot and how in BETWEEN and real(e.get("length")) and ids.index(i) > 1:      # the way into the shot before must be over before this one begins
            prev = ids[ids.index(i) - 1]; pe = self.items[prev].get("enter") if isinstance(self.items[prev].get("enter"), dict) else {}; pa, pb = self.span(prev)
            if pe.get("how") in BETWEEN and real(pe.get("length")) and pe["length"] / 2 + e["length"] / 2 > pb - pa + 0.001:
                self.bad(i, f"its '{how}' ({e['length']} s) and the '{pe['how']}' into '{prev}' ({pe['length']} s) overlap: half of each lies in '{prev}', which is only {pb - pa:.2f} s long. Make one of them shorter, or '{prev}' longer")
        if "ramp" in it:
            w = [k[0] for k in it["ramp"]]
            if w != sorted(set(w)) or w[0] != 0 or w[-1] > 1: self.bad(i, "the ramp's steps must begin at 0 and go up to 1")
            if any(k[1] <= 0 for k in it["ramp"]): self.bad(i, "a speed in the ramp must be above 0 (for a still frame use trim with hold)")
            if "own_sound" in it: self.bad(i, "a ramped shot has no own sound (its sound would not follow the picture): take own_sound away, or lay a sound over it")
            if "hold" in it.get("source", {}): self.bad(i, "a still frame cannot be ramped")
            if R.get(it.get("resource"), {}).get("fixed_speed"): self.bad(i, f"this must keep its own speed. {R[it['resource']]['fixed_speed']}")
        rv = it.get("reveal")
        if rv:
            if rv["how"] == "count" and not NUMBER.search(it.get("text", "")): self.bad(i, "count needs a number in the text, for example \"1,000,000 views\"")
            if "with" in rv:
                if rv["how"] != "words": self.bad(i, "with goes with how: words")
                elif self.items.get(rv["with"], {}).get("kind") != "voice": self.bad(i, f"with must name a voice line; '{rv['with']}' is not one")
            elif "length" not in rv: self.bad(i, f"reveal {rv['how']} needs a length (seconds)" + (", or with: a voice line" if rv["how"] == "words" else ""))
        for x in it.get("effects", []):
            if it["kind"] in ("image", "text") and x["type"] != "motion_blur": self.bad(i, f"{'an image' if it['kind'] == 'image' else 'a text'} has only the effect motion_blur; '{x['type']}' goes on its shot")
            if x["type"] in ("grade",) and not ({"look", "brightness", "contrast", "saturation", "color"} & set(x)): self.bad(i, "grade needs a look (warm, cold, vintage, punchy, noir) or brightness, contrast, saturation or color")
            if x["type"] == "motion_blur" and it["kind"] in ("scene", "cutout", "box", "fill"): self.bad(i, f"motion_blur goes on moving footage, a sticker or a text, not on a {it['kind']}")
            if x["type"] in ("punch", "zoom_blur") and it["kind"] not in ("clip", "scene"): self.bad(i, f"{x['type']} goes on a shot or a picture over the frame (clip or scene), not on a {it['kind']}")
            if x["type"] == "punch" and real(x.get("strength")) and not 1 < x["strength"] <= 4: self.bad(i, "a punch's strength is the size it jumps to: above 1 (1.6 = 160%), at most 4")
            if x["type"] == "zoom_blur" and real(x.get("strength")) and not 0 < x["strength"] <= 1: self.bad(i, "a zoom_blur's strength is how far the smear reaches: above 0, at most 1 (0.2 = 20% larger)")
            if "flash" in x and x["type"] != "punch": self.bad(i, "flash (a strength 0 to 1) goes with punch; a flash alone is the effect flash")
    def from_to(self, i, seen=()):
        """which seconds of its resource an item plays"""
        it = self.items[i]; s = it.get("source", {}); a, b = self.span(i)
        if "hold" in s: return s["hold"], s["hold"]
        if "to" in s: return s["from"], s["to"]
        if "continues" in s:
            o = s["continues"]
            if o not in self.items or o in seen + (i,): raise Refused(f"it continues '{o}', which does not work")
            if self.items[o].get("resource") != it["resource"]: raise Refused(f"it continues '{o}', which plays something else")
            speed = self.items[o].get("source", {}).get("speed", 1)
            x = self.from_to(o, seen + (i,))[0] + (a - self.span(o)[0]) * speed
            return x, x + (b - a) * speed
        x = s.get("from", 0); return x, x + (b - a) * s.get("speed", 1)
    def source(self, i, it, r, m, a, b):
        try: x, y = self.from_to(i)
        except Refused as e: self.bad(i, str(e)); return
        if r.get("loop") and min(x, y) >= 0: return                        # a loop plays on as long as it is asked to
        if max(x, y) > m["length"] + 0.05 or min(x, y) < 0:
            if it["kind"] == "clip" and r["type"] == "footage" and "to" not in it["source"] and "hold" not in it["source"]: self.warnings.append((i, f"the footage ends {max(x, y) - m['length']:.2f} s too early: its last frame stands still"))
            else: self.bad(i, f"it needs second {max(x, y):.2f} of '{it['resource']}', which is {m['length']:.2f} s long")
        s = it.get("source", {})
        if "to" in s and s["from"] == s["to"]: self.bad(i, "from and to are the same: use hold")
        if r.get("fixed_speed") and ("to" in s or s.get("speed", 1) != 1): self.bad(i, f"this must keep its own speed. {r['fixed_speed']}")
        if r.get("fixed_speed") and r["type"] == "animation" and b - a < m["length"] - 0.001: self.warnings.append((i, f"the animation is cut off after {b - a:.2f} of {m['length']:.2f} s"))
        if "own_sound" in it and "hold" in s: self.bad(i, "a still frame has no sound")
    def whole_track(self, tr, total):
        spans = []
        for it in tr["items"]:
            try: spans.append((it["id"], *self.span(it["id"])))
            except Refused: return
        if tr["kind"] == "shots" and spans:
            if abs(spans[0][1]) > 0.001: self.bad(spans[0][0], f"the picture starts at {spans[0][1]:.2f} s: there is a hole before it")
            for (i, a, _), (j, c, _) in zip(spans, spans[1:]):
                if c <= a: self.bad(j, f"it starts at {c:.2f} s, not after '{i}' ({a:.2f} s)")
        if tr["kind"] == "voice":
            s = sorted(spans, key=lambda x: x[1])
            for (i, _, b), (j, c, _) in zip(s, s[1:]):
                if c < b - 0.001: self.bad(j, f"it speaks over '{i}' for {b - c:.2f} s")

def load(path):
    """-> (project or None, problems)"""
    out = []
    try: p = read(path)
    except ValueError as e: return None, [("the file", str(e))]
    shape(p, read(os.path.join(FORMAT, "project.schema.json")), read(os.path.join(FORMAT, "project.schema.json")), "", out)
    if out: return None, out
    mp = os.path.join(os.path.dirname(os.path.abspath(path)), p["measured"])
    if not os.path.exists(mp): return None, [("the measured file", f"is not there: {p['measured']}")]
    m = read(mp); s = read(os.path.join(FORMAT, "measured.schema.json")); shape(m, s, s, "measured", out)
    if out: return None, out
    return Project(p, m), []

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    proj, problems = load(sys.argv[1]); total = None
    if proj: total = proj.check(); problems = proj.problems
    for w, t in problems: print(f"PROBLEM  {w or 'the file'}: {t}")
    if proj:
        for w, t in proj.warnings: print(f"warning  {w}: {t}")
        if "--times" in sys.argv and not problems:
            for tr in proj.p["tracks"]:
                print(f"--- {tr['id']}")
                for it in tr["items"]:
                    a, b = proj.span(it["id"]); print(f"{a:7.2f} - {b:7.2f}  {it['id']}")
        kinds = {}
        for i in proj.order: kinds[proj.items[i]["kind"]] = kinds.get(proj.items[i]["kind"], 0) + 1
        print(f"{len(proj.order)} items ({', '.join(f'{n} {k}' for k, n in sorted(kinds.items(), key=lambda x: -x[1]))}), {total or 0:.2f} s")
    print("NOT VALID: " + str(len(problems)) + " problem(s)" if problems else "VALID")
    sys.exit(1 if problems else 0)

if __name__ == "__main__": main()
