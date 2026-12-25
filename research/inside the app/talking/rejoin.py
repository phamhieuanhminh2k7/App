# The tables a finished film keeps, joined once more by the code as it is now: no model.   GIVEN=given3 python "research/inside the app/talking/rejoin.py" <video> <copy> -> writes <video>_joined beside it, to be filmed
import os, sys, json, glob, types
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..")); os.environ.setdefault("APP_NOTE", os.path.join(APP, "cache", "talking", "x", "app.json")); sys.path[:0] = [os.path.join(APP, "engine"), os.path.join(APP, "tools")]; sys.stdout.reconfigure(encoding="utf-8")
import flow_tools, flow_block_mc as X
v, copy = sys.argv[1:3]; V = os.path.join(APP, "cache", "talking", "videos"); d = json.load(open(os.path.join(V, v, "flow.json"), encoding="utf-8")); K = d["blocks"]["worker.0"]; G = os.path.join(HERE, os.environ.get("GIVEN") or "given")
sh = glob.glob(os.path.join(glob.escape(os.path.join(APP, "cache", "talking", copy, "skills")), d["skill"].replace("_", " ") + " shelf.json")); ctx = {"plan": open(os.path.join(G, "plan.md"), encoding="utf-8").read(), "_shelf": json.load(open(sh[0], encoding="utf-8")) if sh else {}}
want = {r["id"]: r for r in K.get("kinds", {"out": {"kinds": []}})["out"]["kinds"]}
for k in K:                                                                    # its own things, also when another film took them off the shelf
    for r in K[k]["out"].get("code", []) if k.startswith("build") and isinstance(K[k]["out"], dict) else []: ctx["_shelf"].setdefault(r["id"], {"code": r["code"], "sig": want.get(r["id"], {}).get("call", ""), "size": [want.get(r["id"], {}).get(x, 1) for x in ("wide", "high", "deep")], "states": want.get(r["id"], {}).get("states"), "blocks": [], "from": v})
if sh: json.dump(ctx["_shelf"], open(sh[0], "w", encoding="utf-8"))
ctx.update({k: K[k]["out"] for k in ("list", "kinds", "things", "acts", "cameras") if k in K}); ctx["film"] = X.k_join(ctx); T = X.k_text(ctx)
o = os.path.join(V, v + "_joined", "flow", "shots"); os.makedirs(o, exist_ok=True); json.dump({"text": T}, open(os.path.join(o, "v1.json"), "w", encoding="utf-8")); json.dump({"skill": d["skill"]}, open(os.path.join(V, v + "_joined", "flow.json"), "w", encoding="utf-8"))
bad = [f["text"] for f in X.c_join({**ctx["things"], **ctx["acts"], **ctx["cameras"], "code": ctx["film"]["code"]}, ctx, {})] + [f["text"] if isinstance(f, dict) else f for f in X.c_code(ctx["film"], ctx, {})]; print(v, len(ctx["film"]["code"]), "shots;", len(bad), "found by code:", *bad, sep="\n  ")
