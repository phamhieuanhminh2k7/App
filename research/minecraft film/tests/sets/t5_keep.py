from common import *
# how long building, clearing and bringing back take: read from the times of the pictures around them
cam, at = (X - 1.5, G + 1.4, Z - 13), (X + 0.5, G + 4, Z + 10)
f = [warm(X, Z)] + build(env("noon")) + [{"settle": 40}]
n = 0; names = []
def shot(tag, wait=20):
    global n; n += 1; names.append((tag, wait)); f.append(still(cam, at, n, 65, wait))
shot("start")
f += build(clear(X, Z)); shot("clear whole plot")
f += build(outdoor(X, Z)); shot("build outdoor stage", 60)
f += build(keep(X - 24, G - 1, Z - 10, X + 23, G + 24, Z + 37, "sets_stage")); shot("keep 48x26x48")
f += build(clear(X, Z)); shot("clear again")
f += build(bring("sets_stage", X - 24, G - 1, Z - 10)); shot("bring back")
f += build([f"clone {X-6} {G-1} {Z+8} {X+6} {G+9} {Z+16} {X-20} {G-1} {Z-6}"]); shot("clone the house to the left")
out, lines = shoot("keep", f)
t = [os.path.getmtime(out + "\\" + pic(i + 1)) for i in range(n)]
for i in range(1, n): print(f"{names[i][0]:30s} {t[i] - t[i-1] - names[i][1] / 20:.1f} s")
print([l for l in lines if "emplate" in l or "tructure" in l][-5:], "biggest answers:", sorted({int(m.group(1)) for l in lines for m in [re.search(r"filled (\d+)", l)] if m})[-3:])
print("clear =", len(clear(X, Z)), "commands, outdoor =", len(outdoor(X, Z)))
mc_film.sheet(out, HERE + "keep and bring back sheet.png", range(1, n + 1), 260)
