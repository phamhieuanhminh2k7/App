"""free test of a job file: python research/foundation/designs/try_job.py <id> [...]"""
import sys, os, json, importlib, traceback, xml.etree.ElementTree as ET
sys.path[:0] = ["research/foundation/designs", "engine"]; sys.stdout.reconfigure(encoding="utf-8")
NEED = "ID TITLE PROPERTIES PREDICT INPUT GOAL RULES FORM EXAMPLE LAYERS STRONG PIECES join CHOICE_FORM CHOICE_EXAMPLE build check NOTES W H STILLS svg text GOOD BAD GOOD_CHOICE".split()
def one(name):
    j = importlib.import_module("jobs." + name); bad = []
    for n in NEED:
        if not hasattr(j, n): bad.append("missing " + n)
    if bad: return bad
    cp = lambda x: json.loads(json.dumps(x)); f = j.check(cp(j.GOOD))
    if f: bad.append(f"GOOD has faults: {f}")
    keys = [k for l in j.LAYERS for k in l["keys"]]
    if sorted(keys) != sorted(j.GOOD): bad.append(f"LAYERS keys {sorted(keys)} are not the result's keys {sorted(j.GOOD)}")
    if j.STRONG not in [l["name"] for l in j.LAYERS]: bad.append("STRONG is no layer")
    for i, (b, word) in enumerate(j.BAD):
        try: f = j.check(cp(b))
        except Exception as e: bad.append(f"check crashed on BAD {i}: {e!r}"); continue
        if not any(word.lower() in x["text"].lower() for x in f): bad.append(f"BAD {i}: no fault says '{word}': {f}")
    for junk in ({}, {k: None for k in keys}, {k: 5 for k in keys}, {k: [1, "x", None] for k in keys}, {k: [{}] for k in keys}, {k: [{"id": "a", "name": "a"}] for k in keys}, {k: {"a": "x"} for k in keys}):
        try:
            if not j.check(cp(junk)): bad.append(f"check finds nothing in {str(junk)[:80]}")
        except Exception as e: bad.append(f"check crashed on nonsense {str(junk)[:80]}: {e!r} {traceback.format_exc()[-300:]}")
    try:
        r = j.build(cp(j.GOOD_CHOICE)); f = j.check(cp(r))
        if f: bad.append(f"build(GOOD_CHOICE) has faults: {f}")
        json.dumps(r)
    except Exception as e: bad.append(f"build crashed: {traceback.format_exc()[-600:]}")
    for junk in ({}, {"a": 1}):
        try: j.build(junk); 
        except ValueError: pass
        except Exception as e: bad.append(f"build({junk}) must raise ValueError with plain words, gave {e!r}")
    try: json.loads(j.EXAMPLE); json.loads(j.CHOICE_EXAMPLE)
    except ValueError as e: bad.append(f"an example is not JSON: {e}")
    for i, n in enumerate(j.NOTES):
        try:
            if n["done"](cp(j.GOOD), cp(j.GOOD)): bad.append(f"note {i} says done when nothing changed")
        except Exception as e: bad.append(f"note {i} done() crashed: {e!r}")
        if not n.get("may"): bad.append(f"note {i} has no may")
    for t in j.STILLS:
        for r in (j.GOOD, j.build(cp(j.GOOD_CHOICE))):
            s = j.svg(cp(r), t)
            if s is not None:
                try: ET.fromstring(s)
                except Exception as e: bad.append(f"svg at {t} is broken: {e}")
    if not isinstance(j.text(cp(j.GOOD)), str): bad.append("text() gives no text")
    if len(j.BAD) < 5: bad.append("fewer than 5 BAD")
    print(f"{name}: words in INPUT {len(j.INPUT.split())}, rules {len(j.RULES)}, layers {[l['name'] for l in j.LAYERS]}, pieces {[p['name'] for p in j.PIECES]}, predicted {j.PREDICT['design']}")
    return bad
if __name__ == "__main__":
    for n in sys.argv[1:]:
        try: b = one(n)
        except Exception: b = [traceback.format_exc()[-900:]]
        print(n, "OK" if not b else "NOT OK\n  - " + "\n  - ".join(b))
