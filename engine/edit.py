# The functions an agent calls to make a video. It never writes the project file itself.
# usage: python engine/edit.py <project.json> <calls.json>      (or "-" to read the calls from the keyboard/pipe)
#   calls.json: a list like [{"do": "add", "to": "voice", "kind": "voice", "resource": "take_01"}, ...]
# All calls of one list happen, or none does. The answer says what was done, what to watch out for, and the video's length.
# new, bring_in, style, mark, add, end, show are here; remove, cut, trim, move, set, replace, find, undo, redo in changes.py.
# FUNCTIONS.md explains each in plain words.
import os, sys, json, copy, time, hashlib, inspect
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "tools")]
import check, measure, analysis, places, safe
from check import Refused, Project
from changes import Changes, History, line, close, anchor_item, edge_of, split, join
from draw import cannot

CAN = ("new", "take_over", "bring_in", "style", "mark", "end", "add", "show", "remove", "cut", "trim", "pause", "move", "set", "replace", "find", "animate")

def write_project(path, p):
    """one line for each thing, so a person can read it too"""
    def table(d): return "{\n" + ",\n".join(f"  {line(k)}: {line(v)}" for k, v in d.items()) + "\n}" if d else "{}"
    def item(i):
        if not i.get("parts"): return "  " + line(i)
        return "  " + line({k: v for k, v in i.items() if k != "parts"})[:-1] + ', "parts": [\n' + ",\n".join("    " + line(c) for c in i["parts"]) + "]}"
    out = []
    for k, v in p.items():
        if k in ("folders", "resources", "styles", "markers"): v = table(v)
        elif k == "tracks": v = "[\n" + ",\n\n".join(line({a: b for a, b in t.items() if a != "items"})[:-1] + ', "items": [' + ("\n" + ",\n".join(map(item, t["items"])) + "\n" if t["items"] else "") + "]}" for t in v) + "\n]"
        else: v = line(v)
        out.append(f"{line(k)}: {v}")
    save(path, "{\n" + ",\n".join(out) + "\n}\n")
def write_measured(path, m):
    save(path, '{"format": 1, "resources": {\n' + ",\n".join(f"{line(k)}: {line(v)}" for k, v in m["resources"].items()) + "\n}}\n")
def save(path, text):
    with open(path + ".new", "w", encoding="utf-8", newline="\n") as f: f.write(text)
    for k in range(20):                                                       # Windows: somebody who reads the old file at this moment holds it: a moment later it is free
        try: os.replace(path + ".new", path); return
        except PermissionError:
            if k == 19: raise
            time.sleep(0.05 * (k + 1))

class Edit(Changes):
    def __init__(self, path):
        self.path = os.path.abspath(path); self.dir = os.path.dirname(self.path); self.p = self.m = None; self.clean()
        if os.path.exists(self.path): self.stamp = os.stat(self.path).st_mtime_ns; self.p = check.read(self.path); self.m = check.read(os.path.join(self.dir, self.p["measured"]))
        else: self.stamp = 0
    def clean(self): self.did, self.seen, self.warn, self.quiet, self.changed, self.opened = [], [], [], set(), [], set()       # what to tell; quiet: items whose own change was told already

    # ---------- the functions ----------
    def new(self, title, width=1080, height=1920, fps=30, zones=None, picture_zone="frame", outside=None, voice_level=-16.2, final_loudness=-16.0, folders=None, note=None, over=False):
        """starts an empty project with its tracks. over=true starts it again from nothing"""
        if self.p and not over: raise Refused(f"there is already a project here: \"{self.p['title']}\"")
        c = {"width": width, "height": height, "fps": fps, "zones": zones or {}, **({"outside": outside} if outside else {})}
        track = lambda i, k, **kw: {"id": i, "kind": k, **kw, "items": []}
        self.p = {"format": 1, "title": title, **({"note": note} if note else {}), "canvas": c, "end": 1.0, "measured": "measured.json", "folders": folders or {}, "resources": {}, "styles": {}, "markers": {},
                  "sound": {"voice_level": voice_level, "final_loudness": final_loudness},
                  "tracks": [track("picture", "shots", zone=picture_zone), track("over_picture", "overlay", zone=picture_zone), track("over_frame", "overlay", zone="frame"), track("voice", "voice"), track("music", "music"), track("sounds", "sound")]}
        self.m = {"format": 1, "resources": {}}; self.did.append(f"new project \"{title}\", {width} x {height}; tracks, lowest first: " + ", ".join(t["id"] for t in self.p["tracks"]))
    def bring_in(self, id, file=None, type=None, analysis=None, **more):
        """makes a file usable and measures it once. file: 'folder:path' or a full path. analysis: the state file of a recording"""
        self.need()
        if analysis and not file: return self.analyzed(id, analysis)
        if not file or not type: raise Refused("bring_in takes: id, file, type (footage, voice, music, sound, image, animation)")
        if id in self.p["resources"]: raise Refused(f"there is already a resource '{id}'")
        if type == "voice" and not more.get("text"): raise Refused("a voice take needs its text: the words it says")
        short = file.split(":", 1)[0]
        if safe.network(file) or short in self.p["folders"] and safe.network(file.split(":", 1)[1]): raise Refused("a file on another machine is not used: copy it to this PC first")      # told from the text: only to look would make Windows call there
        if short not in self.p["folders"]:
            full = os.path.abspath(file).replace("\\", "/"); d, f = os.path.split(full); have = next((n for n, x in self.p["folders"].items() if os.path.normcase(os.path.abspath(x)) == os.path.normcase(os.path.abspath(d))), None)
            if not have: have = f"files_{len(self.p['folders']) + 1}"; self.p["folders"][have] = d
            file = f"{have}:{f}"; short = have
        path = os.path.join(self.p["folders"][short], file.split(":", 1)[1])
        if not os.path.isfile(path): raise Refused(f"the file is not there: {path}")
        self.p["resources"][id] = {"type": type, "file": file, **more}; f = self.m["resources"][id] = self.measured(path, type, more.get("text"))
        lost = [w["w"] for w in f.get("words", []) if w.get("guessed")]
        if len(lost) > 2 and len(lost) > 0.4 * len(f["words"]): raise Refused(f"the machine heard too few of the words; not heard: {' '.join(lost)}")
        self.did.append(f"{id}: {type}" + (f", {f['length']:.2f} s" if "length" in f else "") + (f", {f['width']} x {f['height']}" if "width" in f else "") + (f", {f['loudness']} dB" if "loudness" in f else "") + (f"; NOT heard by the machine: {' '.join(lost)}" if lost else ""))
        if analysis: self.analyzed(id, analysis)
    def analyzed(self, id, path):
        r = self.p["resources"].get(id)
        if not r or r["type"] != "footage": raise Refused(f"there is no recording '{id}'")
        if not os.path.isfile(path): raise Refused(f"the analysis is not there: {path}")
        rows, marks = analysis.read(path, self.m["resources"][id]["length"])
        if not rows: raise Refused(f"no second-by-second table was found in {path}")
        self.m["resources"][id] = {**self.m["resources"][id], "marks": marks, "moments": rows}; self.did.append(f"{id}: {len(rows)} moments to search with find, {len(marks)} meetings")
    def measured(self, path, type, text):
        """a file that did not change is never measured twice"""
        s = os.stat(path); key = hashlib.sha1(line([os.path.abspath(path), s.st_size, s.st_mtime, type, text]).encode()).hexdigest()[:16]; before, kept = (os.path.join(d, "measured", key + ".json") for d in (os.path.join(self.dir, "cache"), places.STATE))      # kept for all videos of the app
        for k in (kept, before):
            if os.path.exists(k): return check.read(k)
        try: out = measure.facts(path, type, text)
        except (measure.subprocess.CalledProcessError, OSError, StopIteration) as e: raise Refused(f"this file cannot be read as {type}: {path} ({e.__class__.__name__})")
        os.makedirs(os.path.dirname(kept), exist_ok=True); save(kept, line(out)); return out
    def take_over(self, names=None, **more):
        """the looks and the files of another video, already measured: from (its name), names (only these). Not its recordings and voice takes, unless named"""
        self.need(); src = more.pop("from", None); home = os.path.dirname(HERE)
        if more or not src: raise Refused("take_over takes: from (the name of a video), names (styles or resources; left out = all looks, pictures, music and sounds)")
        path = next((f for f in (os.path.join(places.at(src), "project.json"), os.path.join(places.PROJECTS, src, "project.json"), os.path.join(home, "example", src, "project.json"), src) if os.path.isfile(f)), None)
        if not path: raise Refused(f"there is no video '{src}'")
        p = check.read(path); m = check.read(os.path.join(os.path.dirname(path), p["measured"]))["resources"]; R = p["resources"]; looks, files = [], []
        for n in names or list(p["styles"]) + [n for n, r in R.items() if r["type"] != "voice" and not (r["type"] == "footage" and "regions" in r)]:
            if n in p["styles"]: self.p["styles"].setdefault(n, p["styles"][n]); looks.append(n)
            elif n in R:
                if n in self.p["resources"]: continue
                short, rel = R[n]["file"].split(":", 1); folder = p["folders"][short]; here = short
                while self.p["folders"].get(here, folder) != folder: here += "_2"
                self.p["folders"][here] = folder; self.p["resources"][n] = {**R[n], "file": f"{here}:{rel}"}; self.m["resources"][n] = m[n]; files.append(n)
                if "same_colors_as" in R[n] and R[n]["same_colors_as"] not in self.p["resources"]: raise Refused(f"'{n}' takes its colours from '{R[n]['same_colors_as']}': take that over first")
            else: raise Refused(f"'{src}' has no look or file '{n}'" + close(n, list(p["styles"]) + list(R)))
        self.did.append(f"taken over from {src}: looks: {', '.join(looks) or 'none'}; files: {', '.join(files) or 'none'}")
    def style(self, name, **props):
        """makes a look, or changes some of its properties"""
        self.need(); old = self.p["styles"].get(name); self.p["styles"][name] = {**(old or {}), **props}; self.did.append(f"style {name} {'changed' if old else 'made'}")
    def mark(self, name, at=None, note=None):
        """names a moment. Without a time: takes the name away"""
        self.need()
        if at is None:
            if name not in self.p["markers"]: raise Refused(f"there is no marker '{name}'" + close(name, self.p["markers"]))
            on = [f"{w} ({d[k]})" for w, d, k in self.times() if str(d[k]).startswith(f"marker({name})")]
            if on: raise Refused(f"these hang on it: {'; '.join(on[:12])}")
            del self.p["markers"][name]; self.did.append(f"marker {name} gone"); return
        self.p["markers"][name] = {"at": at, **({"note": note} if note else {})}; self.did.append(f"marker {name}")
    def end(self, at):
        """when the video ends"""
        self.need(); self.p["end"] = at; self.did.append(f"the video ends at {at}")
    def add(self, to, kind, id=None, after=None, gap=0.1, **props):
        """puts a thing on a track, or on a shot (to = the shot's id). after: a voice line it follows; what followed that one now follows this one"""
        self.need(); ids = {}
        for t in self.p["tracks"]:
            for i in t["items"]: ids[i["id"]] = i; ids.update((c["id"], c) for c in i.get("parts", []))
        for x in [{"id": id}] + props.get("parts", []):
            if x.get("id") in ids: raise Refused(f"there is already an item '{x['id']}'")
        if not id:
            n = 1
            while f"{kind}_{n}" in ids: n += 1
            id = f"{kind}_{n}"
        it = {"id": id, "kind": kind, **props}; tr = next((t for t in self.p["tracks"] if t["id"] == to), None)
        if tr:
            if after is not None:
                if kind != "voice" or ids.get(after, {}).get("kind") != "voice": raise Refused("after is for a voice line, behind another voice line")
                it["start"] = join(f"{after}.end", gap)
            if kind == "voice" and "start" not in it: it["start"] = f"{tr['items'][-1]['id']}.end + 0.1" if tr["items"] else 0
            before = anchor_item(it["start"]) if kind == "voice" else None
            if before in ids and edge_of(it["start"]) == "end": self.follow(before, id); tr["items"].insert(next((n + 1 for n, x in enumerate(tr["items"]) if x["id"] == before), len(tr["items"])), it)
            else: tr["items"].append(it)
        elif to in ids and ids[to]["kind"] in ("clip", "scene"): ids[to].setdefault("parts", []).append(it)
        else: raise Refused(f"there is no track or shot '{to}'" + close(to, [t["id"] for t in self.p["tracks"]] + list(ids)))
        self.did.append(id)
    def animate(self, piece, id=None, start=None, end=None, length=None, **slots):
        """a piece of the animation kit (engine/animkit.py), drawn with the game's own art on the real map: walk, room, kill, report, shapeshift, vent, ejected, map, go_back"""
        import animkit; animkit.animate(self, piece, id, start, end, length, **slots)
    def show(self, what=None, when=None):
        """what is in the video: everything in short, one item, or what is seen and heard at a second (or between two)"""
        self.need(); pr = self.project(); say = self.seen.append
        def row(i): a, b = pr.span(i); it = pr.items[i]; return f"{a:7.2f} - {b:7.2f}  {i} ({it['kind']}{' ' + it['resource'] if 'resource' in it else ''}){': ' + (it.get('text') or self.p['resources'].get(it.get('resource'), {}).get('text', '')) if it['kind'] in ('text', 'voice') else ''}"
        if what:
            if what in self.p["styles"]: say(line(self.p["styles"][what])); say("Used by: " + (", ".join(i for i in self.all_ids() if self.raw(i)[0].get("style") == what) or "nothing"))
            elif what in ("styles", "resources", "markers"): say("\n".join(f"{k}: {line({x: y for x, y in v.items() if x not in ('regions', 'recolor')})}" + (f" regions: {', '.join(v['regions'])}" if v.get("regions") else "") + (f" colours: {', '.join(v['recolor'])}" if v.get("recolor") else "") for k, v in self.p[what].items()) or "none")
            elif what in self.m["resources"]:
                say(line(self.p["resources"].get(what, {}))); f = self.m["resources"][what]; say(line({k: v for k, v in f.items() if k not in ("words", "moments")}))
                if "words" in f: say(" ".join(f"{w['w']}({w['s']:.2f}{'?' if w.get('guessed') else ''})" for w in f["words"]))
            elif what in pr.items:
                say(row(what)); say(line({k: v for k, v in pr.items[what].items() if k != "parts"})); [say(row(c["id"]) + "  " + line({k: v for k, v in c.items() if k not in ("id", "kind", "resource", "text")})) for c in pr.items[what].get("parts", [])]
                on = [f"{w} ({d[k]})" for w, d, k in self.times() if anchor_item(d[k]) == what] + [f"{i} (stuck on it)" for i in self.all_ids() if self.stuck_on(i) == what]
                if on: say("Hanging on it: " + "; ".join(on[:20]) + (f" and {len(on) - 20} more" if len(on) > 20 else ""))
            else: raise Refused(f"there is no '{what}'" + close(what, list(pr.items) + list(self.m["resources"])))
        else:
            a, b = (when if isinstance(when, list) else [when, when]) if when is not None else (None, None)
            for i in pr.order:
                if a is None and pr.parent[i]: continue
                s, e = pr.span(i)
                if a is None or (s <= b and e > a): say(row(i))

    # ---------- all or nothing ----------
    def need(self):
        if not self.p: raise Refused("there is no project yet: start with new")
    def project(self):
        out = []; s = check.read(os.path.join(check.FORMAT, "project.schema.json")); check.shape(self.p, s, s, "", out)
        if out: raise Refused("\n".join(f"  {w}: {t}" for w, t in out[:8]))
        return Project(copy.deepcopy(self.p), self.m)      # a picture of now: later changes do not touch it
    def run(self, calls, who="Claude"):
        """-> (worked, the answer in plain words)"""
        before = copy.deepcopy((self.p, self.m)); self.clean(); n = None; said = any(isinstance(c, dict) and c.get("owner_said") for c in calls)
        try:
            if any(isinstance(c, dict) and c.get("do") in ("undo", "redo") for c in calls):
                if len(calls) > 1: raise Refused("undo and redo are sent alone")
                return self.back(**{k: v for k, v in calls[0].items() if k != "owner_said"})
            for n, c in enumerate(calls, 1):
                if not isinstance(c, dict): raise Refused('a call looks like {"do": "move", "item": "line_04", "by": 0.5}')
                c = {k: v for k, v in c.items() if k != "owner_said"}; do = c.pop("do", None)
                if do not in CAN: raise Refused(f"there is no function '{do}'. There are: {', '.join(CAN)}, undo, redo")
                f = getattr(self, do)
                try: inspect.signature(f).bind(**c)
                except TypeError as e: raise Refused(f"{do}: {e}. It takes: {', '.join(x for x in inspect.signature(f).parameters if x not in ('more', 'props'))}")
                f(**c)
            n = None; self.need(); pr = self.project()
            for t in self.p["tracks"]:              # the first shot was removed: whichever is first now begins the video
                if t["id"] in self.opened and t["items"]:
                    first = min(t["items"], key=lambda i: pr.when(("start", i["id"])))
                    if pr.when(("start", first["id"])) > 1e-6: first["start"] = 0; pr = self.project()
            for t in self.p["tracks"]:              # shots lie in the order of their starts, whatever order they were added in
                if t["kind"] == "shots": t["items"].sort(key=lambda i: pr.when(("start", i["id"])))
            pr = self.project(); total = pr.check(); bad = [f"  {w}: {x}" for w, x in pr.problems] + [f"  not built yet: {x}" for x in cannot(pr)]
            if bad: raise Refused("\n".join(bad[:8]) + (f"\n  and {len(bad) - 8} more" if len(bad) > 8 else ""))
            if before[0] and not said: self.locked(before[0])
            if self.did and self.stamp != (os.stat(self.path).st_mtime_ns if os.path.exists(self.path) else 0): raise Refused("the project was changed by somebody else in the meantime. Look again (show), then send it again")
        except (Refused, SystemExit) as e:
            self.p, self.m = before; return False, f"Refused{f' at call {n}' if n else ''}, nothing was changed:\n{e}"
        if not self.did: return True, "\n".join(self.seen + [f"The video is {total:.2f} s long."])
        old = Project(*before) if before[0] else None; warned = set(self.old_warnings(old)); moved = self.moved(old, pr) if old else []
        h = History(self.dir)
        if old: h.push("as it was before", "", *before)
        self.save(); h.push("; ".join(self.did)[:200], who, self.p, self.m)
        short = "; ".join(self.did) if len(self.did) <= 60 else "; ".join(self.did[:20]) + f"; and {len(self.did) - 20} more"
        return True, "\n".join(self.seen + [f"Done: {len(self.did)} change(s). {short}"] + moved + [f"Watch out: {w}: {x}" for w, x in self.warn + [y for y in pr.warnings if y not in warned]] + [f"The video is {total:.2f} s long." + (f" (It was {old.total:.2f} s.)" if old and old.total is not None and abs(old.total - total) > 0.005 else "")])
    def save(self):
        os.makedirs(self.dir, exist_ok=True); write_measured(os.path.join(self.dir, self.p["measured"]), self.m); write_project(self.path, self.p); self.stamp = os.stat(self.path).st_mtime_ns
    def old_warnings(self, old):
        if not old: return []
        old.total = old.check(); return old.warnings
    def locked(self, p):
        """what the owner decided changes only with the owner's own words"""
        each = lambda p: {x["id"]: x for t in p["tracks"] for i in t["items"] for x in [i] + i.get("parts", [])}; now = each(self.p)
        for i, it in each(p).items():
            if it.get("locked") and now.get(i) != it: raise Refused(f"'{i}' is locked: \"{it['locked']}\". Change it only if the owner asks for it: then add owner_said with their words to the call")
    def moved(self, old, new):
        """what else is at another time now, in groups; and what appeared, for the screen"""
        out, groups, longer = [], {}, []; old.total = getattr(old, "total", None)
        for i in new.order:
            if i not in old.items: self.changed.append(i); continue
            try: (a, b), (c, d) = old.span(i), new.span(i)
            except Refused: continue
            if old.items[i] != new.items[i]: self.changed.append(i)
            if i in self.quiet: continue
            if abs(c - a) > 0.005:
                if not new.parent[i] or new.parent[i] not in old.items or abs((c - a) - (new.span(new.parent[i])[0] - old.span(new.parent[i])[0])) > 0.005: groups.setdefault(round(c - a, 2), []).append((c, i))
            elif abs((d - c) - (b - a)) > 0.005 and not new.parent[i]: longer.append(f"{i} now lasts {d - c:.2f} s (it was {b - a:.2f})")
        for d, L in sorted(groups.items(), key=lambda x: -len(x[1]))[:6]:
            L.sort(); names = [i for _, i in L]; out.append(f"Also moved, {abs(d):.2f} s {'later' if d > 0 else 'earlier'}: " + (", ".join(names) if len(names) <= 4 else f"{len(names)} things, from {names[0]} ({L[0][0]:.2f} s) to {names[-1]} ({L[-1][0]:.2f} s)") + ", with everything on them")
        if len(groups) > 6: out.append(f"and {sum(map(len, groups.values())) - sum(len(g) for g in sorted(groups.values(), key=len)[-6:])} more by other amounts")
        if longer: out.append("; ".join(longer[:6]) + (f"; and {len(longer) - 6} more" if len(longer) > 6 else ""))
        return out
    def back(self, do, steps=1):
        """undo and redo: the project exactly as it was then"""
        self.need(); h = History(self.dir)
        if h.steps and h.at >= 0 and h.load(h.at)[0] != self.p: h.push("changed outside the functions", "", self.p, self.m)
        to = h.at - steps if do == "undo" else h.at + steps
        if not isinstance(steps, int) or steps < 1 or not 0 <= to < len(h.steps): have = h.at if do == "undo" else len(h.steps) - 1 - h.at; raise Refused(f"there {'is' if have == 1 else 'are'} only {max(0, have)} change(s) to {do}")
        names = [s["what"] for s in (h.steps[to + 1:h.at + 1] if do == "undo" else h.steps[h.at + 1:to + 1])]; old = Project(self.p, self.m); self.p, self.m = h.load(to); self.save(); h.at = to; h.save(); new = Project(self.p, self.m); new.check(); self.moved(old, new); self.did = names
        return True, f"{'Undone' if do == 'undo' else 'Done again'}: {' | '.join(names)}\nThe video is {new.check():.2f} s long."

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    calls = json.load(sys.stdin if sys.argv[2] == "-" else open(sys.argv[2], encoding="utf-8"))
    ok, answer = Edit(sys.argv[1]).run(calls if isinstance(calls, list) else [calls]); print(answer); sys.exit(0 if ok else 1)

if __name__ == "__main__": main()
