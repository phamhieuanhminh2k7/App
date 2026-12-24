import os, sys, json, time
exec(open(os.path.join(os.path.dirname(__file__), "run.py"), encoding="utf-8").read())
t0 = time.time()
files = {n: json.load(open(f"{D}/{n}.json", encoding="utf-8")) for n in ("words", "drawing", "accent")}
v = parse(open(D + "/look.txt", encoding="utf-8").read())
ok = role("drawing", files, tag="drawing.look", start=files["drawing"], note="FAULT seen in the joined video:\n" + v["change"] + "\n(Only your own rows; dur of eq_numbers may be up to 4.0.)")
json.dump(files["drawing"], open(D + "/drawing.json", "w", encoding="utf-8"), indent=1)
f = check("accent", files["accent"], files); print("accent against new drawing:", [x for _, x in f])
if f:
    ok = role("accent", files, tag="accent.look", start=files["accent"], note="FAULTS in your file (the drawing changed):\n" + "\n".join(x for _, x in f)) and ok
    json.dump(files["accent"], open(D + "/accent.json", "w", encoding="utf-8"), indent=1)
print("green:", ok, B.check_picture(files["words"], files["drawing"], files["accent"]))
open(D + "/timeline.txt", "w", encoding="utf-8").write(summary(files)); print(summary(files))
print("seconds", round(time.time() - t0, 1))
