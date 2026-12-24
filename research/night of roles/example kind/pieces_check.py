# Every piece the video did not use, drawn once with made-up settings: do they draw? -> pieces.png
import os, sys, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import pipeline as P
from shoot import stills
W = P.W
def m(agent, k, lo, hi, set_, **more):
    return {"agent": agent, "s": k * 4.0, "e": k * 4.0 + 4, "from": lo, "to": hi, "slant": None, "big": None, "at": "top", "in": "cut", "obj": None, "view": 0, "ms": [k + 1], "set": set_, **more}
sets = [("big_word", {}), ("pop_tags", {"tags": [{"text": "yes", "on": 0}, {"text": "no", "on": 1}]}), ("tick_list", {"items": [{"text": "Invoices", "on": 0}, {"text": "Prices", "on": 1}, {"text": "Calls", "on": 9}]}),
        ("name_badges", {"roles": [{"text": "Owner", "on": 0}, {"text": "New hire", "on": 1}]}), ("flow_drawing", {"nodes": [{"label": "you", "on": 0, "obj": "standing-man"}, {"label": "a page", "on": 1, "obj": "pile-of-paper"}, {"label": "the team", "on": 2, "obj": "group-of-three"}]}),
        ("speaker_crowd", {"count": 16}), ("speaker_army", {"obj": "standing-man", "number": "200", "on": 0}), ("giant_tiny", {"big_obj": "pile-of-paper", "small_obj": "standing-man", "number": "200", "on": 0}),
        ("tangle_arrow", {"word": "answer", "on": 4}), ("phone_playing", {"left_word": "you", "right_word": "watching", "on": 0})]
film = [m(a, k, 0, 7, s) for k, (a, s) in enumerate(sets)]
film[8].update({"from": 0, "to": 7})
run = os.path.join(H, "runs", "pieces"); P.save_job(run, film)
stills("pieces", [f["e"] - .3 for f in film], os.path.join(H, "pieces.png"), 2, [f["agent"] for f in film], w=400)
