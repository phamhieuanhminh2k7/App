import os, sys, json, time
exec(open(os.path.join(os.path.dirname(__file__), "run.py"), encoding="utf-8").read())
t0 = time.time(); files = {}
for name in ("words", "drawing", "accent"):
    if not role(name, files): print("STILL RED:", name); break
else:
    print("picture:", B.check_picture(files["words"], files["drawing"], files["accent"]))
    open(D + "/timeline.txt", "w", encoding="utf-8").write(summary(files)); print(summary(files))
    look(files, "look")
print("seconds", round(time.time() - t0, 1))
