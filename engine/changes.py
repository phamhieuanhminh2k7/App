# The functions that change, find and take back: remove, cut, trim, move, set, replace, find; and the history for undo, redo.
# They work on the project as written (with its ties), never on bare seconds, so what hung together stays together.
import os, re, json, gzip, time, copy, hashlib, difflib
import check
from check import Refused, TIME, BETWEEN, PUNCH, norm

line = lambda x: json.dumps(x, ensure_ascii=False)
mmss = lambda s: f"{int(s) // 60}:{int(s) % 60:02d}"
def close(name, names): c = difflib.get_close_matches(name, list(names), 3, 0.5); return f" (close: {', '.join(c)})" if c else ""
def as_list(x): return list(x) if isinstance(x, (list, tuple)) else [x]
def number(x): x = round(x, 3); return int(x) if x == int(x) else x

# ---------- times as they are written ----------
def split(expr):
    """a time -> what it hangs on ('' = nothing) and the seconds added"""
    if not isinstance(expr, str): return "", float(expr)
    g = TIME.match(expr)
    if not g: raise Refused(f"'{expr}' is not a time. Write seconds, or for example line_04.end + 0.2, line_04.say(the words).start, marker(name)")
    return re.sub(r" [+-] [0-9.]+$", "", expr), float(g["sec"] or 0) * (-1 if g["sign"] == "-" else 1)
def join(anchor, off):
    if not anchor: return max(0, number(off))
    return anchor + (f" {'+' if off > 0 else '-'} {number(abs(off))}" if abs(off) >= 0.0005 else "")
def shift(expr, d): a, o = split(expr); return join(a, o + d)
def anchor_item(expr): g = TIME.match(expr) if isinstance(expr, str) else None; return g["item"] if g else None
def edge_of(expr): g = TIME.match(expr); return "say" if g["say"] else g["edge"]

class Changes:
    # ---------- finding one's way in the project as written ----------
    def raw(self, i):
        """-> the item as written, the list it lies in, its track, the shot it lies on (or None)"""
        self.need()
        for t in self.p["tracks"]:
            for it in t["items"]:
                if it["id"] == i: return it, t["items"], t, None
                for c in it.get("parts", []):
                    if c["id"] == i: return c, it["parts"], t, it
        raise Refused(f"there is no item '{i}'" + close(str(i), self.all_ids()))
    def all_ids(self): return [x["id"] for t in self.p["tracks"] for it in t["items"] for x in [it] + it.get("parts", [])]
    def times(self):
        """every time written anywhere: (who it belongs to, the place it is written, its key)"""
        for t in self.p["tracks"]:
            for top in t["items"]:
                for it in [top] + top.get("parts", []):
                    for k in ("start", "end"):
                        if k in it: yield it["id"], it, k
                    for c in it.get("changes", []):
                        for k in ("at", "until"):
                            if k in c: yield it["id"], c, k
                    for e in it.get("effects", []):
                        for k in ("start", "end"):
                            if k in e: yield it["id"], e, k
        for n, m in self.p["markers"].items(): yield f"marker({n})", m, "at"
        yield "the end", self.p, "end"
    def own_start(self, i):
        """the start of an item as a time, also when it takes it from what it lies on"""
        it, _, _, par = self.raw(i); on = it.get("place", {}).get("on") or it.get("on")
        return it["start"] if "start" in it else f"{on}.start" if on else f"{par['id']}.start"
    def stuck_on(self, i): it = self.raw(i)[0]; return it.get("place", {}).get("on") or it.get("on")
    def free(self, name):
        ids = set(self.all_ids()); n = 2
        while f"{name}_{n}" in ids: n += 1
        return f"{name}_{n}"

    # ---------- remove ----------
    def remove(self, items, then="stop"):
        """takes things out. then: stop (refuse if anything hangs on them), close (those hang on what came before), with (they go too)"""
        self.need(); items = as_list(items)
        if then not in ("stop", "close", "with"): raise Refused("then is one of: stop, close, with")
        for r in [x for x in items if x not in self.all_ids() and x in self.p["resources"]]:
            used = [i for i, it in self.project().items.items() if it.get("resource") == r]
            if used: raise Refused(f"'{r}' is still used by: {', '.join(used[:10])}")
            del self.p["resources"][r]; self.m["resources"].pop(r, None); items.remove(r); self.did.append(f"the file '{r}' is no longer part of the project")
        if not items: return
        was = self.project(); gone = set()
        def take(i): it = self.raw(i)[0]; gone.add(i); gone.update(c["id"] for c in it.get("parts", []))
        for i in items: take(i)
        chain = lambda who: who not in was.items or was.items[who]["kind"] == "voice"       # the telling goes on: later lines, markers and the end are never taken along
        hanging = lambda: [(w, d, k) for w, d, k in self.times() if w not in gone and anchor_item(d[k]) in gone]
        stuck = lambda: [i for i in self.all_ids() if i not in gone and self.stuck_on(i) in gone]
        if then == "stop" and (hanging() or stuck()):
            tell = list(dict.fromkeys([f"{w} ({d[k]})" for w, d, k in hanging()] + [f"{i} (stuck on it)" for i in stuck()]))
            raise Refused(f"{len(tell)} thing(s) hang on it: {'; '.join(tell[:12])}{' ...' if len(tell) > 12 else ''}. Say then: \"close\" (they hang on what came before) or then: \"with\" (they go too)")
        if then == "with":
            while True:
                more = {w for w, d, k in hanging() if k == "start" and d.get("id") == w and not chain(w)} | set(stuck())
                if not more: break
                for i in more: take(i)
            for i in [x for x in self.all_ids() if x not in gone]:      # a change or an effect that hung on it goes, the item itself stays
                it = self.raw(i)[0]
                for what, keys in (("changes", ("at", "until")), ("effects", ("start", "end"))):
                    if what in it:
                        it[what] = [c for c in it[what] if not any(anchor_item(c.get(k)) in gone for k in keys)]
                        if not it[what]: del it[what]
        shots = {t["id"]: [i["id"] for i in t["items"]] for t in self.p["tracks"] if t["kind"] == "shots"}; lost, tied = [], []
        def before(expr):
            while anchor_item(expr) in gone:
                x = anchor_item(expr); e = edge_of(expr); off = split(expr)[1]
                if e == "say": return None
                if e == "end" and x in was.next:
                    L = shots[was.track[x]["id"]]; after = next((y for y in L[L.index(x) + 1:] if y not in gone), None)
                    if not after: return None
                    expr = join(f"{after}.start", off); continue
                a, o = split(self.own_start(x)); expr = join(a, (o if e == "start" or not a else 0) + off)      # the same gap, behind what came before
            return expr
        for w, d, k in hanging():
            new = before(d[k])
            if new is None: lost.append(f"{w} ({d[k]})")
            else: d[k] = new; tied.append(f"{w} -> {new}")
        lost += [f"{i} (stuck on it)" for i in stuck()]
        if lost: raise Refused(f"these hang on words or things that would be gone; remove them too, or move them first in the same list of calls: {'; '.join(lost[:15])}")
        for i in self.all_ids():                                            # what went on from where a removed one stopped keeps its place in the footage or music
            it = self.raw(i)[0]
            if i not in gone and it.get("source", {}).get("continues") in gone: it["source"] = {"from": number(was.from_to(i)[0])}
        for t in self.p["tracks"]:
            first = t["items"][0]["id"] if t["items"] else None; t["items"] = [i for i in t["items"] if i["id"] not in gone]
            for i in t["items"]:
                if "parts" in i:
                    i["parts"] = [c for c in i["parts"] if c["id"] not in gone]
                    if not i["parts"]:
                        if i["kind"] == "scene": raise Refused(f"nothing would be left in the scene '{i['id']}': remove the scene itself")
                        del i["parts"]
            if t["kind"] == "shots" and first in gone and t["items"]: self.opened.add(t["id"])      # the picture must begin at 0: seen to at the end of the calls, when new shots may have taken that place
        self.did.append(f"removed {', '.join(sorted(gone))}" + (f"; now tied: {'; '.join(tied[:8])}{' ...' if len(tied) > 8 else ''}" if tied else ""))

    # ---------- cut ----------
    def cut(self, item, at, name=None):
        """splits an item in two. Together the halves look and sound as before"""
        it, lst, tr, par = self.raw(item); was = self.project()
        if it["kind"] == "box": raise Refused("a box follows what it is around: cut that")
        if par: raise Refused(f"'{item}' lies on the shot '{par['id']}': cut the shot (what lies on it is cut too)")
        new = name or self.free(item)
        if new in self.all_ids(): raise Refused(f"there is already an item '{new}'")
        split(at); a, b = was.span(item); t = was.time(at, item); fr = 1 / self.p["canvas"]["fps"]
        if it["kind"] == "voice" and not isinstance(at, str):               # meant is the gap between two words: exactly there
            near = min((e for _, s, f in self.words_at(was, item) for e in (s, f)), key=lambda e: abs(e - t), default=t)
            if abs(near - t) < 0.03: at = t = round(near, 4)
        if not a + fr - 1e-6 <= t <= b - fr + 1e-6: raise Refused(f"{t:.2f} s is not inside '{item}' ({a:.2f} to {b:.2f} s)")
        if anchor_item(at) == item and edge_of(at) == "end": at = number(t)
        names = {item: new}; shot = tr["kind"] == "shots"; second = self.half(was, it, t, new, at, shot)
        if "parts" in it:
            left, parts = [], []
            for c in it["parts"]:
                s, e = was.span(c["id"])
                if e <= t + fr / 2:
                    left.append(c)
                    if e > t: c.pop("end", None); c.pop("length", None)
                elif s >= t - fr / 2:
                    parts.append(c)
                    if s < t: c.pop("start", None)
                else: names[c["id"]] = self.free(c["id"]); left.append(c); parts.append(self.half(was, c, t, names[c["id"]], None, False))
            if was.items[item].get("layout", {}).get("stack") and not all(c["id"] in names for c in it["parts"] if c["kind"] == "cutout"): raise Refused(f"'{item}' lays its pieces out together, and they do not all show at {t:.2f} s: cutting here would move them")
            if it["kind"] == "scene" and not (left and parts): raise Refused("one half would be an empty scene")
            here = {c["id"] for c in parts}
            for c in parts:
                for holder in (c.get("place", {}), c):
                    h = holder.get("on")
                    if h in names: holder["on"] = names[h]
                    elif h and h not in here: raise Refused(f"'{c['id']}' is stuck on '{h}', which would stay in the first half")
            for x, v in ((it, left), (second, parts)):
                x.pop("parts", None)
                if v: x["parts"] = v
        for i in self.all_ids():                                            # things lying freely over the picture, stuck on the one that is cut
            g = self.raw(i)[0]
            if not par and i != item and g.get("place", {}).get("on") == item:
                s, e = was.span(i)
                if s >= t - fr / 2: g["place"]["on"] = new
                elif e > t + fr / 2: raise Refused(f"'{i}' is stuck on '{item}' and shows at {t:.2f} s: cut it first, or stick it to something else")
        lst.insert(lst.index(it) + 1, second)
        for w, d, k in self.times():                                        # what hung on the end hangs on the second half; what hung on a word follows the word
            h = anchor_item(d[k])
            if h in names and (edge_of(d[k]) == "end" or (edge_of(d[k]) == "say" and was.time(split(d[k])[0], w) >= t - 0.02)): d[k] = names[h] + d[k][len(h):]
        if it["kind"] in ("voice", "music", "sound"): self.same_loudness(was, item, (item, new))
        self.did.append(f"cut {item} at {t:.2f} s: {item} and {new}" + (f" (and on it: {', '.join(v for k, v in names.items() if k != item)})" if len(names) > 1 else "")); self.quiet |= set(names) | set(names.values())
    def words_at(self, was, i):
        """the words of a voice line with their seconds in the video"""
        a, b = was.span(i); s = was.items[i].get("source", {}); at = lambda x: a + (x - s.get("from", 0)) / s.get("speed", 1); return [(w["w"], at(w["s"]), at(w["e"])) for w in was.m[was.items[i]["resource"]]["words"] if a - 0.02 <= at(w["s"]) < b]
    def pause(self, at, length):
        """a break in the telling at this moment (a time in the video), at the nearest gap between two words or lines"""
        self.need(); was = self.project(); t = was.time(at, "the pause"); L = sorted(((*was.span(i["id"]), i["id"]) for tr in self.p["tracks"] if tr["kind"] == "voice" for i in tr["items"]), key=lambda x: x[0])
        if not L or not isinstance(length, (int, float)) or length <= 0: raise Refused("pause takes: at (a moment while somebody speaks), length (seconds)")
        inside = [x for x in L if x[0] <= t < x[1]]; gaps = [(x[0], x[2], None) for x in L[1:]]                # (the moment, the line that waits, the word before it)
        for _, _, i in inside: ws = self.words_at(was, i); gaps += [(q[1], i, p[0]) for p, q in zip(ws, ws[1:]) if q[1] - p[2] > -0.001]
        g, i, word = min(gaps, key=lambda x: abs(x[0] - t), default=(0, None, None))
        if i is None or abs(g - t) > 1.5: raise Refused(f"nobody speaks around {t:.2f} s")
        if word is None: self.move(i, by=length); return
        self.cut(i, round(g, 4)); second = [x["id"] for tr in self.p["tracks"] for x in tr["items"]]; new = second[second.index(i) + 1]
        self.raw(new)[0]["start"] = f"{i}.end + {number(length)}"; self.did.append(f"{length} s of silence after \"{word}\" ({g:.2f} s); the line goes on as {new}")
    def half(self, was, it, t, new, at, shot):
        """shortens the item to what lies before t, and gives back what lies after it"""
        i = it["id"]; full = was.items[i]; a, b = was.span(i); u = (t - a) / (b - a); kind = it["kind"]; heard = kind in ("voice", "music", "sound"); s = full.get("source", {}); sp = s.get("speed", 1)
        rest = copy.deepcopy(it); rest["id"] = new; rest.pop("parts", None); rest.pop("align", None); rest.pop("start", None); r = self.p["resources"].get(it.get("resource"), {}); style = self.p["styles"].get(it.get("style"), {})
        if at is not None: rest["start"] = at
        if kind == "voice":
            x0 = was.from_to(i)[0]; x = x0 + (t - a) * sp; back = lambda x: a + (x - x0) / sp
            for w in was.m[it["resource"]]["words"]:
                if w["s"] + 0.01 < x < w["e"] - 0.01: raise Refused(f"{t:.2f} s is inside the word \"{w['w']}\". The nearest gaps: {back(w['s']):.2f} s and {back(w['e']):.2f} s")
        if r.get("fixed_speed") and r["type"] == "animation": raise Refused(f"'{i}' must play whole. {r['fixed_speed']}")
        if "reveal" in full:
            if "length" not in full["reveal"] or t < a + full["reveal"]["length"]: raise Refused(f"the words of '{i}' are still coming in (reveal) at {t:.2f} s: cut after they are all there")
            rest.pop("reveal", None)
        if "ramp" in full: raise Refused(f"'{i}' changes its speed inside (ramp): take the ramp away (set ramp: null), cut, then give each half its own ramp")
        for w, s0, e0 in (("enter", a, a + full.get("enter", {}).get("length", 0)), ("exit", b - full.get("exit", {}).get("length", 0), b)):
            if w in full and s0 + 1e-6 < t < e0 - 1e-6 and (full[w]["how"] not in BETWEEN or full["kind"] in ("image", "text", "cutout")): raise Refused(f"{t:.2f} s is in the middle of its way {'in' if w == 'enter' else 'out'} ({s0:.2f} to {e0:.2f} s)")
        for x, w in ((it, "exit"), (rest, "enter")):
            if w in full:
                x.pop(w, None)
                if w in style: x[w] = "none"
        # which part of the file each half plays
        if "hold" not in s and (s or heard or r.get("type") == "animation"):
            x, y = was.from_to(i); m = round(x + (y - x) * u, 6)           # exact: a thousandth can already be the next frame
            if "own_sound" in full and abs((y - x) / (b - a) - 1) > 0.01: raise Refused(f"'{i}' plays its own sound at another speed than its picture: it cannot be cut")
            if "to" in s: it["source"], rest["source"] = {"from": s["from"], "to": m}, {"from": m, "to": s["to"]}
            else: rest["source"] = {"continues": i} if "continues" in s else {"from": m, **({"speed": sp} if sp != 1 else {})}
            if kind in ("voice", "sound"): it["source"] = {"from": number(x), **({"speed": sp} if sp != 1 else {"to": m})}
        # the camera, the slow growth, the changes and the effects go on where they were
        if "drift" in full: p, q = full["drift"]; m = round(p + (q - p) * u, 9); it["drift"], rest["drift"] = [p, m], [m, q]
        if len(full.get("view", [])) > 1 or {"blur", "blur_at"} & set(full.get("background", {})): p, q = full.get("camera_part", [0, 1]); m = round(p + (q - p) * u, 9); it["camera_part"], rest["camera_part"] = [p, m], [m, q]
        self.half_changes(was, full, it, rest, t); self.half_effects(was, full, it, rest, a, b, t, "effects" in style)
        if heard: it["fade_out"] = 0; rest["fade_in"] = 0
        if not shot:
            if "length" in full: rest["length"] = number(b - t)
            it.pop("length", None); it.pop("end", None)
            if kind in ("voice", "sound"):
                if sp != 1: it["length"] = number(t - a)
            elif at is not None: it["end"] = f"{new}.start"
        return rest
    def half_changes(self, was, full, it, rest, t):
        if "changes" not in full: return
        i = full["id"]; one, two, now = [], [], {}; first = f"{rest['id']}.start"
        for s, c in sorted(((was.time(c["at"], i), copy.deepcopy(c)) for c in full["changes"]), key=lambda x: x[0]):
            e = s + c.get("over", 0)
            if s >= t - 1e-6: two.append(c); continue
            if "every" in c:                                                # a change that repeats leaves nothing behind when it stops
                u = was.time(c["until"], i) if "until" in c else None
                if u is None or u > t + 1e-6: raise Refused(f"{t:.2f} s is in the middle of a change of '{i}' that repeats (every {c['every']} s from {s:.2f} s): cut before or after it, or give it until")
                one.append(c); continue
            one.append(c)
            if e <= t + 1e-6: now.update(c["set"]); continue
            start = {p: now.get(p, full.get(p, full.get("place", {}).get(p, 1.0 if p in ("scale", "opacity", "volume") else 0.0 if p in ("rotation", "turn") else None))) for p in c["set"]}
            if c.get("ease", "straight") != "straight" or any(not isinstance(v, (int, float)) for v in start.values()): raise Refused(f"{t:.2f} s is in the middle of a movement of '{i}' ({s:.2f} to {e:.2f} s): cut before or after it")
            k = (t - s) / c["over"]; goal = dict(c["set"]); now.update({p: round(start[p] + (goal[p] - start[p]) * k, 4) for p in goal})
            two.append({"at": first, "over": number(e - t), "set": goal}); c["over"] = number(t - s); c["set"] = {p: now[p] for p in goal}
        if now: two.insert(0, {"at": first, "set": now})
        for x, v in ((it, one), (rest, two)):
            x.pop("changes", None)
            if v: x["changes"] = v
    def half_effects(self, was, full, it, rest, a, b, t, styled):
        if "effects" not in full: return
        i = full["id"]; one, two = [], []
        for e in copy.deepcopy(full["effects"]):
            s = was.time(e["start"], i) if "start" in e else a; f = was.time(e["end"], i) if "end" in e else s + e["length"] if "length" in e else s + PUNCH if e["type"] == "punch" else b
            if f <= t + 1e-6: one.append(e); continue
            if s >= t - 1e-6: two.append(e); continue
            if e["type"] in ("flash", "shake", "punch"): raise Refused(f"{t:.2f} s is in the middle of a {e['type']} of '{i}' ({s:.2f} to {f:.2f} s): cut before or after it")
            x, y = dict(e), dict(e); x.pop("end", None); x.pop("length", None); y.pop("start", None)
            if "length" in e: y["length"] = number(f - t)
            one.append(x); two.append(y)
        for x, v in ((it, one), (rest, two)):
            x.pop("effects", None)
            if v or styled: x["effects"] = v
    def same_loudness(self, was, old, ids):
        """a half is not as loud as the whole on average: 'volume' makes up for it, so nothing is heard at the cut"""
        import sound; from draw import Drawer
        whole = sound.level_of(Drawer(self.path, was), old); dr = Drawer(self.path, self.project())
        for i in ids:
            part = sound.level_of(dr, i)
            if min(part, whole) > 1e-5: self.raw(i)[0]["volume"] = round(was.items[old].get("volume", 1.0) * part / whole, 4)

    # ---------- trim, move ----------
    def trim(self, item, to=None, speed=None, hold=None, **more):
        """which seconds of the footage, music or take are used: from and to; or from and a speed; or hold (one still frame)"""
        start = more.pop("from", None)
        if more: raise Refused(f"trim has no '{next(iter(more))}'. It has: from, to, speed, hold")
        it = self.raw(item)[0]; was = self.project(); full = was.items[item]; kind = it["kind"]; old = full.get("source", {}); picture = kind in ("clip", "cutout")
        if "resource" not in it: raise Refused(f"'{item}' plays nothing that could be trimmed")
        if to is not None and speed is not None: raise Refused("to and speed do not go together: from and to fill the item, so they decide the speed")
        if hold is not None:
            if not picture: raise Refused(f"a {kind} cannot be a still frame")
            it["source"] = {"hold": hold}
        else:
            if start is None: start = number(was.from_to(item)[0])
            sp = speed or (1 if "to" in old else old.get("speed", 1)); pace = {"speed": sp} if sp != 1 else {}
            if picture or kind == "image": it["source"] = {"from": start, "to": to} if to is not None else {"from": start, "to": old["to"]} if "to" in old and speed is None else {"from": start, **pace}
            elif kind in ("voice", "sound") and not pace: it["source"] = {"from": start, **({"to": to} if to is not None else {"to": old["to"]} if "to" in old else {})}
            else: it["source"] = {"from": start, **pace}
            if to is not None and not picture and kind != "image":
                it.pop("end", None); it.pop("length", None)
                if "to" not in it["source"]: it["length"] = number((to - start) / sp)
        now = self.project(); x, y = now.from_to(item); a, b = now.span(item); pace = abs(y - x) / max(1e-6, b - a)
        self.did.append(f"{item} now plays " + (f"one still frame, second {hold}" if hold is not None else f"second {x:.2f} to {y:.2f}" + (f", at {pace:.2f} of real speed" if picture or abs(pace - 1) > 0.005 else "")))
        if picture and hold is None and pace < 0.5: self.warn.append((item, f"it plays at {pace:.2f} of real speed"))
        self.quiet.add(item)
    def move(self, item, to=None, by=None, after=None, gap=None, above=None, below=None):
        """to a time; by some seconds (it keeps its tie); after another item; or above/below another one in the picture"""
        it, lst, tr, par = self.raw(item); was = self.project(); a, b = was.span(item)
        if sum(x is not None for x in (to, by, after, above, below)) != 1: raise Refused("say one of: to (a time), by (seconds), after (an item), above or below (an item)")
        if gap is not None and after is None: raise Refused("gap goes with after")
        if above or below:
            other = above or below; o, lo, t2, _ = self.raw(other)
            if not par and tr["kind"] != "overlay": raise Refused("only things lying over the picture have an above and below")
            if lo is not lst and (par or t2["kind"] != "overlay"): raise Refused(f"'{item}' and '{other}' do not lie on the same thing")
            lst.remove(it); lo.insert(lo.index(o) + (1 if above else 0), it); self.did.append(f"{item} now lies {'above' if above else 'below'} {other}"); return
        if after is not None: return self.move_after(item, after, gap)
        old = self.own_start(item); split(old if to is None else to); it["start"] = shift(old, by) if by is not None else to
        now = self.project(); s, e = now.span(item)
        if tr["kind"] == "shots" and not par:
            ids = [x["id"] for x in lst]; n = ids.index(item); nxt = ids[n + 1] if n + 1 < len(ids) else None
            if n == 0 and s > 0: raise Refused("the first shot starts the video. To put another one first, move this one after it")
            if n and s <= now.when(("start", ids[n - 1])): raise Refused(f"it would pass its neighbour '{ids[n - 1]}'. To change the order, use after")
            if s >= (now.when(("start", nxt)) if nxt else now.when(("project", ""))): raise Refused(f"it would pass its neighbour {nxt or 'the end'}. To change the order, use after")
        elif "end" in it and abs((e - s) - (b - a)) > 0.0005: it["end"] = shift(it["end"], (b - a) - (e - s))      # it shows as long as before
        if ".say(" in str(old) and not isinstance(it["start"], str): self.warn.append((item, "it hung on a word and is now a bare number: it will no longer follow the voice"))
        self.did.append(f"{item} moved from {a:.2f} s to {self.project().span(item)[0]:.2f} s (start: {it['start']})"); self.quiet.add(item)
    def move_after(self, item, after, gap):
        it, lst, tr, par = self.raw(item); o, lo, _, _ = self.raw(after); was = self.project(); a, b = was.span(item)
        if item == after: raise Refused("an item cannot come after itself")
        if tr["kind"] == "shots" and not par:
            if lo is not lst: raise Refused(f"'{after}' is not a shot of the same track")
            ids = [x["id"] for x in lst]; new = [i for i in ids if i != item]; new.insert(new.index(after) + 1, item); moved = [n for n, (x, y) in enumerate(zip(ids, new)) if x != y]
            if not moved: raise Refused(f"'{item}' already comes after '{after}'")
            first, last = moved[0], moved[-1]; head = self.raw(ids[first])[0]["start"]; items = {x["id"]: x for x in lst}; long = {i: was.span(i)[1] - was.span(i)[0] for i in ids}
            for n in range(first, last + 1): items[new[n]]["start"] = head if n == first else f"{new[n - 1]}.start + {number(long[new[n - 1]])}"
            lst[:] = [items[i] for i in new]
            for x in (items[i] for i in new[first:last + 1]):               # what lies on a shot goes with it, also when it hung on a word
                mine = {x["id"], *(c["id"] for c in x.get("parts", []))}
                for w, d, k in self.times():
                    if w in mine and d is not x and anchor_item(d[k]) not in mine: d[k] = join(f"{x['id']}.start", was.time(d[k], w) - was.span(x["id"])[0])
            self.warn.append((item, f"{last - first + 1} shots changed places. They keep their lengths, and no longer start on words: {', '.join(new[first:last + 1][:8])}"))
        elif it["kind"] == "voice":
            mine = [(d, k) for w, d, k in self.times() if k == "start" and w in was.items and was.items[w]["kind"] == "voice" and anchor_item(d[k]) == item and edge_of(d[k]) == "end"]
            for d, k in mine: x, o1 = split(it["start"]); d[k] = join(x, split(d[k])[1] + (0 if x else o1))          # close the hole it leaves
            self.follow(after, item); it["start"] = join(f"{after}.end", 0.1 if gap is None else gap); lst.remove(it); lo.insert(lo.index(o) + 1, it)
        else: it["start"] = join(f"{after}.end", gap or 0)
        if "end" in it: s, e = self.project().span(item); it["end"] = shift(it["end"], (b - a) - (e - s))
        self.did.append(f"{item} now comes after {after}, at {self.project().span(item)[0]:.2f} s (it was at {a:.2f} s)"); self.quiet.add(item)
    def follow(self, old, new):
        """the voice lines that followed old now follow new"""
        kinds = {i["id"]: i["kind"] for t in self.p["tracks"] for i in t["items"]}
        for w, d, k in self.times():
            if k == "start" and w != new and kinds.get(w) == "voice" and anchor_item(d[k]) == old and edge_of(d[k]) == "end": d[k] = new + d[k][len(old):]

    # ---------- set, replace ----------
    def set(self, items, **props):
        """how something looks or sounds. null takes a property away"""
        self.need(); schema = check.read(os.path.join(check.FORMAT, "project.schema.json"))["$defs"]
        if not props: raise Refused("set what? For example volume: 1.4")
        if items == "video":
            for k, v in props.items():
                if k == "title": self.p["title"] = v
                elif k in ("voice_level", "final_loudness"): self.p["sound"][k] = v
                elif k in ("outside", "zones", "width", "height", "fps"): self.p["canvas"][k] = v
                else: raise Refused(f"the video has no '{k}'. It has: title, voice_level, final_loudness, outside, zones, width, height, fps")
            self.did.append("the video: " + ", ".join(f"{k} = {line(v)}" for k, v in props.items())); return
        if isinstance(items, str) and items not in self.all_ids() and items in self.p["resources"]:
            r = self.p["resources"][items]; can = ("regions", "recipe", "piece_at", "anchor", "tall", "recolor", "same_colors_as", "fixed_speed", "private")
            for k, v in props.items():
                if k not in can: raise Refused(f"of a file you can set: {', '.join(can)}")
                if v is None: r.pop(k, None)
                else: r[k] = {**r.get(k, {}), **v} if k in ("regions", "recolor") else v
            self.did.append(f"{items}: " + ", ".join(f"{k} {', '.join(v) if isinstance(v, dict) else line(v)}" for k, v in props.items())); return
        theirs = {"start": "move", "resource": "replace", "source": "trim", "parts": "add and remove", "kind": "remove and add", "id": "remove and add", "camera_part": "cut"}
        for i in as_list(items):
            it, _, tr, par = self.raw(i); full = self.project().items[i]; can = schema["audio" if it["kind"] in ("voice", "music", "sound") else it["kind"]]["properties"]; said = []; style = self.p["styles"].get(it.get("style"), {})
            for k, v in props.items():
                if k in theirs: raise Refused(f"'{k}' is changed with {theirs[k]}")
                old = full.get(k)
                if k in ("x", "y", "dx", "dy"):
                    pl = dict(full.get("place") or {})
                    if k in ("x", "y") and ("on" in pl or "on_footage" in pl): raise Refused(f"'{i}' is stuck to something: use dx and dy, or give it a new place")
                    old = pl.get(k); pl[k] = v; it["place"] = pl
                elif k not in can: raise Refused(f"{it['kind']}: there is no '{k}'. It has: {', '.join(x for x in can if x not in theirs)}")
                elif v is None:
                    it.pop(k, None)
                    if k in style and k in ("enter", "exit"): it[k] = "none"
                    elif k in style and k == "effects": it[k] = []
                else:
                    if k in ("end", "length"):
                        if tr["kind"] == "shots" and not par: raise Refused("a shot lasts until the next one starts: move the next one")
                        it.pop("length" if k == "end" else "end", None)
                    it[k] = v
                full = {**full, k: v} if k not in ("x", "y", "dx", "dy") else {**full, "place": it["place"]}
                said.append(f"{k} {line(old) if old is not None else '(none)'} -> {line(v) if v is not None else '(none)'}")
            self.did.append(f"{i}: " + ", ".join(said)); self.quiet.add(i)
    def replace(self, items, **more):
        """the same job done by another file: items, with (a resource)"""
        self.need(); new = more.pop("with", None); R = self.p["resources"]
        if more or not new: raise Refused("replace takes: items, with (a resource)")
        if new not in R: raise Refused(f"there is no resource '{new}'" + close(new, R) + ": bring it in first")
        for i in as_list(items):
            it = self.raw(i)[0]; old = it.get("resource"); was = self.project(); pictures = {"image", "animation"}
            if not old: raise Refused(f"'{i}' plays no file")
            if R[old]["type"] != R[new]["type"] and {R[old]["type"], R[new]["type"]} != pictures: raise Refused(f"'{old}' is {R[old]['type']} and '{new}' is {R[new]['type']}: use remove and add")
            a, b = was.span(i); it["resource"] = new
            if it["kind"] in ("voice", "sound") or R[new]["type"] in pictures: it.pop("source", None)
            s, e = self.project().span(i); d = (e - s) - (b - a); self.did.append(f"{i} now uses {new} instead of {old}" + (f", {abs(d):.2f} s {'longer' if d > 0 else 'shorter'}" if abs(d) > 0.005 else "")); self.quiet.add(i)

    # ---------- find ----------
    def find(self, words="", when=None, **more):
        """searches the video, or the second-by-second analysis of a recording (in: the recording)"""
        place = more.pop("in", "video"); self.need()
        if more: raise Refused("find takes: words, in, when (a second, or [from, to])")
        want = [w for w in (norm(x) for x in str(words).split()) if w]; hits = []; inside = lambda a, b: when is None or (a <= max(as_list(when)) and b > min(as_list(when)))
        if place == "video":
            pr = self.project()
            for i in pr.order:
                it = pr.items[i]; r = self.p["resources"].get(it.get("resource"), {}); a, b = pr.span(i); said = it.get("text") or r.get("text", "")
                if inside(a, b) and all(w in norm(" ".join([i, it["kind"], it.get("style", ""), it.get("resource", ""), said, it.get("note", ""), r.get("file", "")])) for w in want):
                    hits.append(f"{a:7.2f} s  {i} ({it['kind']}{' ' + it['resource'] if 'resource' in it else ''}){': ' + said if said else ''}")
        else:
            f = self.m["resources"].get(place)
            if not f: raise Refused(f"there is no recording '{place}'" + close(place, self.m["resources"]))
            if "moments" not in f: raise Refused(f"'{place}' has no analysis yet. Give it one: bring_in, id: \"{place}\", analysis: the path of its state file")
            for m in f["moments"]:
                if inside(m["from"], m["to"]) and all(w in norm(" ".join([m["what"], m.get("place", ""), *m.get("who", []), *m.get("tags", []), *(f"{k} {v}" for k, v in m.get("facts", {}).items())])) for w in want):
                    hits.append(f"{m['from']}-{m['to']} s ({mmss(m['from'])})  {m['what']}" + (f" | {m['place']}" if m.get("place") else "") + (f" | with {', '.join(m['who'])}" if m.get("who") else "") + (" | looked at closely" if m.get("checked") else ""))
        most = 40 if when is not None else 10
        self.seen.append("\n".join(hits[:most]) + (f"\n... {len(hits) - most} more: use more words, or when: [from, to]" if len(hits) > most else "") if hits else "no hits")

class History:
    """every version of the project, so any change can be taken back. Kept in the folder 'history' beside the project"""
    MOST = 300
    def __init__(self, folder):
        self.dir = os.path.join(folder, "history"); self.list = os.path.join(self.dir, "steps.json"); self.at, self.steps = -1, []
        if os.path.exists(self.list): d = check.read(self.list); self.at, self.steps = d["at"], d["steps"]
    def keep(self, d):
        s = json.dumps(d, ensure_ascii=False).encode(); name = hashlib.sha1(s).hexdigest()[:16] + ".gz"; f = os.path.join(self.dir, name); os.makedirs(self.dir, exist_ok=True)
        if not os.path.exists(f):
            with gzip.open(f, "wb", 5) as g: g.write(s)
        return name
    def load(self, n):
        out = []
        for k in ("p", "m"):
            with gzip.open(os.path.join(self.dir, self.steps[n][k]), "rb") as g: out.append(json.loads(g.read()))
        return out
    def save(self):
        with open(self.list + ".new", "w", encoding="utf-8") as f: json.dump({"at": self.at, "steps": self.steps}, f, ensure_ascii=False)
        os.replace(self.list + ".new", self.list); used = {s[k] for s in self.steps for k in ("p", "m")}
        for f in os.listdir(self.dir):
            if f.endswith(".gz") and f not in used: os.remove(os.path.join(self.dir, f))
    def push(self, what, who, p, m):
        s = {"what": what, "who": who, "time": time.strftime("%Y-%m-%d %H:%M:%S"), "p": self.keep(p), "m": self.keep(m)}
        if self.at >= 0 and all(self.steps[self.at][k] == s[k] for k in ("p", "m")): return
        self.steps = (self.steps[:self.at + 1] + [s])[-self.MOST:]; self.at = len(self.steps) - 1; self.save()
