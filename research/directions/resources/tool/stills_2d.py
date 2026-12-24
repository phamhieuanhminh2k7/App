# Draws one still of every item of the drawing kit: writes one long video.js (2 s an item) and asks the kit's film.mjs for one moment of each.
#   python stills_2d.py write            the folder, no program
#   python stills_2d.py draw [id ...]    inside the PC's line only (turn.py)
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..")); sys.path.insert(0, HERE); W = "C:/Users/Quan/raw-work/resources/2d/"; KIT = os.path.join(APP, "research", "kinds by skill", "animation 2d", "kit"); import items_2d as I
R = [r for r in I.R if r["section"] != "transitions"]; T = [r for r in I.R if r["section"] == "transitions"]; EARLY = {"impact-star": 1.12, "sparks": 1.15, "startle": 1.2, "jump": 1.25, "fall": 1.6, "walk": 1.3, "face-shocked": 1, "impact-star": 1.16, "picture-sum": .78, "clap": 1.44, "iris-between": .76}
LAY = """
function lay(n, code) { let f = null, wrong = null; try { f = eval("((g, t, a, b) => { const k = clamp((t - a) / 1.1), A = a + 1; " + code + "\\n})"); } catch (e) { wrong = String(e.message); }
  scene(n * 2, n * 2 + 2, (g, t) => { g.fill(["#d6ebf6", "#f1f7fa"]); g.ground(1310, "#bcd8a6"); g.c.save(); try { if (wrong) throw Error(wrong); f(g, t, n * 2, n * 2 + 2); } catch (e) { g.c.restore(); g.c.save(); g.c.setTransform(1, 0, 0, 1, 0, 0); g.fill("#7a1010"); g.text(String(e.message).replace(/(.{1,30})(\\s|$)/g, "$1\\n"), 540, 800, { size: 54, color: "#fff", quiet: true }); } g.c.restore(); }); }
"""
def write():
    for name, rows in (("items", R), ("turns", T)):
        d = W + name; os.makedirs(d, exist_ok=True); L = 2 * len(rows) + 1; json.dump({"fps": 30, "length": L, "lines": [{"text": "", "s": 0, "e": .01}], "words": [{"w": "", "s": 0, "e": .01, "line": 1}]}, open(d + "/times.json", "w"))
        if name == "items": js = LAY + "\n".join(f"lay({n}, {json.dumps(r['call'])});" for n, r in enumerate(rows))
        else:
            js = ""
            for n, r in enumerate(rows): a = 2 * n; js += f"scene({a}, {a + 1}, (g, t) => outdoors(g, {{ hour: 12, season: 1, cut: false }}, (g, L) => thing(g, 'clock', 540, 1300, 900, {{}})));\nscene({a + 1}, {a + 2}, (g, t) => room(g, {{ hour: 20, lamp: 1 }}, (g, L) => thing(g, 'globe', 540, 1050, 400, {{}})));\n{r['call'].replace('from(3)', str(a + 1))}\n"
        open(d + "/video.js", "w", encoding="utf-8").write(js)
def draw(only=()):
    from PIL import Image
    for name, rows in (("items", R), ("turns", T)):
        todo = [(n, r) for n, r in enumerate(rows) if not only or r["id"] in only]
        for q in range(0, len(todo), 15):
            part = todo[q:q + 15]; at = [f"{2 * n + EARLY.get(r['id'], 1.0 if name == 'turns' else 1.55):.2f}" for n, r in part]; at += [at[-1]] * (9 - len(at)) if len(at) < 9 else []
            r_ = subprocess.run(["node", os.path.join(KIT, "film.mjs"), "look", W + name, *at], cwd=APP, capture_output=True, text=True, encoding="utf-8"); print(r_.stdout[-200:], r_.stderr[-600:], flush=True)
            im = Image.open(W + name + "/look.jpg").convert("RGB")
            for i, (n, r) in enumerate(part): x, y = i % 5 * 346, i // 5 * (604 + 36); im.crop((x, y + 30, x + 340, y + 634)).save(f"{W}{r['id']}.png")
write()
if "draw" in sys.argv: draw(sys.argv[2:])
print(len(R), len(T))
