import os, sys, json, time, shutil
exec(open(os.path.join(os.path.dirname(__file__), "run.py"), encoding="utf-8").read())
t0 = time.time()
files = {n: json.load(open(f"{D}/{n}.json", encoding="utf-8")) for n in ("words", "drawing", "accent")}
for n in files: shutil.copy(f"{D}/{n}.json", f"{D}/{n}.before-fix.json")
old = json.loads(json.dumps(files))
USER = ('THE USER ASKS: "Line four should say: Five by five makes twenty-five little squares. And give a one second breath before the last line: '
        'line five starts at 13.0, not 12.0. Its words stay."')
ok = role("words", files, tag="words.change", start=files["words"], note=USER)
def rows(w): return {l["id"]: l for l in w["lines"]}
a, b = rows(old["words"]), rows(files["words"])
changed = [f'{i} {k}: was {a[i][k]!r}, now {b[i][k]!r}' for i in b for k in b[i] if a[i].get(k) != b[i][k]]
print("CHANGED in words:", changed)
note = "The narrator file changed (words.json above is the new one):\n" + "\n".join(changed)
for name in ("drawing", "accent"):
    before = check(name, files[name], files)
    print(name, "old file against new words:", [x for _, x in before])
    ok = role(name, files, tag=name + ".change", start=files[name], note=note + ("\nFAULTS now in your file:\n" + "\n".join(x for _, x in before) if before else "")) and ok
pic = B.check_picture(files["words"], files["drawing"], files["accent"])
print("green:", ok and not pic, pic)
for n in files:
    json.dump(files[n], open(f"{D}/{n}.json", "w", encoding="utf-8"), indent=1)
    key = "lines" if n == "words" else "rows"
    o, m = [json.dumps(r, sort_keys=True) for r in old[n][key]], [json.dumps(r, sort_keys=True) for r in files[n][key]]
    print(n, "rows changed:", sum(x not in o for x in m), "of", len(m), "| removed", sum(x not in m for x in o))
open(D + "/timeline.txt", "w", encoding="utf-8").write(summary(files)); print(summary(files))
print("seconds", round(time.time() - t0, 1))
