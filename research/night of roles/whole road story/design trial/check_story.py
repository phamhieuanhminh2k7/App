# python "<folder>/check_story.py" <story.json> [map.json]   Runs STORY CHECKS.md (S1 to S20) on the story table alone. No model.
import json, sys, os
KINDS = {"stand", "walk", "work", "switch", "take", "put", "attack", "light out", "light back", "find", "alarm", "claim", "thrown out", "nobody goes", "unmask", "end"}
CLUES = {"seen elsewhere", "piece left", "thing left", "thing carried", "seen near", "empty place"}
WEARS = {"cap", "scarf", "bag", "flower"}
ENDS = {"culprit out", "culprit equals others", "culprit gets away", "thing back", "nobody knows"}

def check(s, m):
    F = []; bad = lambda n, t: F.append(f"S{n}: {t}")
    P = {p["id"]: p for p in s["people"]}; T = {t["id"]: t for t in s["things"]}; R = {r["id"] for r in m["rooms"]}
    door = {frozenset(d) for d in m["doors"]}; E = s["events"]; ev = {e["id"]: e for e in E}; at = {e["id"]: i for i, e in enumerate(E)}
    C = {c["id"]: c for c in s["clues"]}
    for e in E:
        if e["kind"] not in KINDS: bad(1, f"{e['id']} kind {e['kind']}")
        if any(w not in P for w in e["who"]) or e["room"] not in R | {None}: bad(1, f"{e['id']} unknown person or room")
    for c in C.values():
        if c["kind"] not in CLUES or c["event"] not in ev: bad(1, f"{c['id']} kind or event")
    if any(p["wears"] not in WEARS for p in P.values()) or s["ending"]["kind"] not in ENDS: bad(1, "wears or ending")
    if s["secret"]["culprit"] not in P or s["secret"]["deed"] not in ev or s["secret"]["told_at"] not in ev: bad(1, "secret")
    if F: return F
    if [e["beat"] for e in E] != sorted(e["beat"] for e in E): bad(2, "events not in the order of their beats")
    # replay
    where = {p: m["meeting"] for p in P}; alive = set(P); lit = True; hold = {}; lies = {t: T[t]["room"] for t in T}; had = {t: set() for t in T}
    POS, LIT, LIVE = {}, {}, {}
    for b in sorted({e["beat"] for e in E}):
        now = [e for e in E if e["beat"] == b]; busy = [w for e in now if e["kind"] not in ("claim", "alarm", "end", "stand") for w in e["who"]]
        if len(busy) != len(set(busy)): bad(3, f"beat {b}: one person does two things")
        moved = {}
        for e in now:
            for w in e["who"]:
                if w not in alive and e["kind"] != "end": bad(4, f"{e['id']}: {w} is gone")
            if e["kind"] == "walk":
                p = e["path"]
                if p[0] != where[e["who"][0]] or p[-1] != e["room"] or len(p) > 4 or any(frozenset(x) not in door for x in zip(p, p[1:])): bad(3, f"{e['id']}: impossible walk")
                moved.update({w: p for w in e["who"]})
            elif e["kind"] == "alarm": moved.update({w: [m["meeting"]] for w in alive})
            elif e["kind"] not in ("claim", "end", "light out", "light back", "thrown out", "nobody goes"):
                for w in e["who"]:
                    if where[w] != e["room"]: bad(3, f"{e['id']}: {w} is in {where[w]}, not {e['room']}")
            if e["kind"] == "light out": lit = False
            if e["kind"] == "light back": lit = True
            if e["kind"] == "take":
                if lies.get(e["thing"]) != e["room"]: bad(5, f"{e['id']}: {e['thing']} is not there")
                hold[e["thing"]] = e["who"][0]; had[e["thing"]].add(e["who"][0]); lies[e["thing"]] = None
            if e["kind"] == "put":
                if hold.get(e["thing"]) != e["who"][0]: bad(5, f"{e['id']}: not in that hand")
                lies[e["thing"]] = e["room"]; hold.pop(e["thing"], None)
            if e["kind"] == "attack":
                if where[e["to"]] != e["room"]: bad(3, f"{e['id']}: the attacked one is elsewhere")
        POS[b] = {p: set(moved.get(p, [where[p]])) for p in P}; LIT[b] = lit; LIVE[b] = set(alive)
        where.update({p: v[-1] for p, v in moved.items()})
        alive -= {e["to"] for e in now if e["kind"] in ("attack", "thrown out")}
        shown = {e["room"] for e in now if e["caption"] and e["room"]}
        for e in now:
            if e["hidden"] and (e["room"] in shown or e["caption"]): bad(6, f"{e['id']}: hidden, but its room or caption is on screen")
    # causes
    for e in E:
        c = e["cause"]
        if c.startswith("want "):
            if c[5:] not in e["who"]: bad(7, f"{e['id']}: a wish of somebody not in it")
        elif c != "start" and (c not in at or at[c] >= at[e["id"]]): bad(7, f"{e['id']}: cause {c} is not an earlier event")
        if e["kind"] in ("light out", "light back") and (c not in ev or ev[c]["kind"] != "switch"): bad(8, f"{e['id']}: the light needs a hand at the switch")
    # clues
    deed = ev[s["secret"]["deed"]]; cul = s["secret"]["culprit"]; sus = LIVE[deed["beat"]] - {deed.get("to")}
    if cul not in deed["who"]: bad(9, "the culprit does not do the deed")
    def leaves(c):
        k = c["kind"]
        if k == "seen elsewhere": return sus - {c["who"]}
        if k == "piece left": return {p for p in sus if P[p]["wears"] == c["what"]}
        if k == "thing left": return had[c["what"]] & sus
        return set(sus)
    points = lambda c: {c["who"]} if c["kind"] in ("seen near", "thing carried") else set()
    for c in C.values():
        e = ev[c["event"]]; b = e["beat"]; i = c["id"]
        if e["hidden"]: bad(10, f"{i}: its event is hidden, the viewer cannot see it")
        if at[e["id"]] >= at[s["secret"]["told_at"]] and s["secret"]["told"] != "start": bad(10, f"{i}: shown after the secret is told")
        for w in c["seen_by"]:
            if w not in LIVE[b] or c["room"] not in POS[b][w]: bad(11, f"{i}: {w} was not in {c['room']}")
            if not LIT[b]: bad(11, f"{i}: {w} cannot see it, the light is off")
        if c.get("who") and c["room"] not in POS[b][c["who"]]: bad(12, f"{i}: {c['who']} is not in the picture")
        if c["kind"] == "seen elsewhere" and (b != deed["beat"] or deed["room"] in POS[b][c["who"]]): bad(12, f"{i}: does not clear {c['who']} at the moment of the deed")
        if c["kind"] == "piece left" and (c["room"] != deed["room"] or b < deed["beat"]): bad(12, f"{i}: not at the place after the deed")
        if c["kind"] in ("piece left", "thing left") and cul not in leaves(c): bad(12, f"{i}: it was not the culprit who left it")
        if set(c["leaves"]) != leaves(c): bad(13, f"{i}: leaves {sorted(c['leaves'])}, the picture leaves {sorted(leaves(c))}")
    rest = set(sus)
    for c in C.values(): rest &= leaves(c)
    if rest != {cul}: bad(14, f"all clues together leave {sorted(rest)}")
    for c in C.values():
        if len(leaves(c)) < 2: bad(14, f"{c['id']} alone gives the culprit away")
    # false trail
    f = s["false_trail"]; on = f["on"]; good = lambda c, w: w in points(c) or (w in leaves(c) and leaves(c) != sus)
    if on == cul or not f["clues"] or any(not good(C[x], on) for x in f["clues"]): bad(15, "the trail does not lead to its person, or leads to the culprit")
    if on not in ev[f["true_reason"]]["who"] or ev[f["true_reason"]]["cause"] == "start": bad(15, "no harmless reason")
    if on in leaves(C[f["undone_by"]]): bad(15, "nothing clears this person")
    # votes
    rounds = {}
    for v in s["votes"]:
        b = ev[v["after"]]["beat"]; w, x = v["voter"], v["for"]; i = v["id"]; key = v["round"]
        if w in rounds.setdefault(key, {}): bad(16, f"{i}: votes twice")
        rounds[key][w] = x
        if w not in LIVE[b] or x and x not in LIVE[b] or w == x: bad(16, f"{i}: somebody gone, or oneself")
        told = {e["clue"] for e in E if e["kind"] == "claim" and at[e["id"]] <= at[v["after"]]}
        seen = {c["id"] for c in C.values() if w in c["seen_by"] and at[c["event"]] <= at[v["after"]]}
        knows = told | seen; open_ = set(sus) - {w}
        for k in knows: open_ &= leaves(C[k])
        if x is None: 
            if len(open_) < 2: bad(18, f"{i}: votes for nobody, but knows enough")
        elif v["because"] == "hides":
            if w != cul or not any(good(C[k], x) for k in told): bad(17, f"{i}: only the culprit hides, and only behind a claim already spoken")
        else:
            if not v["because"] or not set(v["because"]) <= knows: bad(17, f"{i}: a reason {w} neither saw nor heard")
            elif not any(good(C[k], x) for k in v["because"]): bad(17, f"{i}: the reasons do not lead to {x}")
            if x not in open_: bad(18, f"{i}: {w} knows a clue that clears {x}")
    for e in E:
        if e["kind"] == "claim" and (e["clue"] not in C or not (e["who"][0] in C[e["clue"]]["seen_by"] or e["lie"] and e["who"][0] == cul)): bad(17, f"{e['id']}: the speaker did not see it (only the culprit may lie)")
        if e["kind"] in ("thrown out", "nobody goes"):
            r = rounds.get(e.get("round"), {}); n = {}
            for x in r.values(): n[x] = n.get(x, 0) + 1
            top = [x for x in n if n[x] == max(n.values())] if n else []
            if set(r) != LIVE[e["beat"]]: bad(19, f"{e['id']}: not every living person voted")
            if (e["kind"] == "thrown out") != (len(top) == 1 and top[0] is not None) or e["kind"] == "thrown out" and top != [e["to"]]: bad(19, f"{e['id']}: the count {n} says something else")
    # ending
    z = s["ending"]; out = {e["to"] for e in E if e["kind"] == "thrown out"}; k = z["kind"]
    if set(z["left"]) != alive: bad(20, f"left are {sorted(alive)}")
    need = {"culprit out": cul in out, "culprit equals others": cul in alive and len(alive) == 2, "culprit gets away": cul in alive and len(alive) > 2 and cul not in out,
            "thing back": any(lies[t] == T[t]["room"] and had[t] for t in T), "nobody knows": s["secret"]["told"] == "end" and not out}
    if not need[k] or E[-1]["kind"] != "end": bad(20, f"'{k}' does not follow, or the last event is no end")
    n = sum(bool(e["caption"]) for e in E) + len(s["votes"])
    if not 12 <= n <= 18: bad(20, f"{n} captions, 12 to 18 wanted")
    if [e["id"] for e in E if len(e["caption"]) > 48]: bad(20, "a caption over 48 letters")
    return F

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    r = check(json.load(open(sys.argv[1], encoding="utf-8")), json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "map.json"), encoding="utf-8")))
    print("STORY HOLDS" if not r else "\n".join(r)); sys.exit(bool(r))
