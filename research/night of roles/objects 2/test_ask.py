# The free check of asking by settings: nothing is drawn.   python test_ask.py
import sys, os, json, subprocess, ask
ok = bad = 0
def check(name, cond):
    global ok, bad
    if cond: ok += 1
    else: bad += 1; print("FAILED:", name)
def refused(thing, **given):
    try: ask.check(thing, given); return False
    except ask.Wrong as e: return str(e)
HERE = os.path.dirname(os.path.abspath(__file__))
S, yaw, pitch, size = ask.check("army-in-rows", {"rows": "5", "cols": "8"}); check("army of 5 rows of 8", S == {"rows": 5, "cols": 8} and size == 1024 and pitch == 24)
check("a tower of 20 floors", ask.check("office-tower", {"floors": "20"})[0] == {"floors": 20})
check("the man seen from the left", ask.check("man", {"view": "left"})[1] == -72)
check("a view in degrees", ask.check("man", {"view": "-20"})[1] == -20)
check("a picture on the phone", ask.check("phone", {"picture": os.path.join(HERE, "out", "man--front.png")})[0]["picture"].endswith("man--front.png"))
check("coins", ask.check("coins", {"stacks": "3,7"})[0] == {"stacks": [3, 7]})
check("unknown thing", "no object" in refused("unicorn"))
check("unknown setting", "no setting" in refused("house", floors="3"))
check("too many floors", "3..40" in refused("office-tower", floors="400"))
check("not a number", refused("army-in-rows", rows="many"))
check("no such pose", "one of" in refused("man", pose="dance"))
check("no such picture", "no picture" in refused("phone", picture="nothing.png"))
check("long name", refused("name-badge", name="x" * 40))
check("bad view", refused("man", view="sideways"))
check("big size", refused("man", size="9000"))
# things.py and ask.py name the same objects (read as text: things.py needs Blender)
import re
t = open(os.path.join(HERE, "things.py"), encoding="utf-8").read(); named = set(re.findall(r'"([a-z-]+)":', t[t.index("THINGS = {"):]))
check("every object can be built", named == set(ask.THINGS))
j = ask.job("house", {}, "a.png"); check("same ask, same key", ask.key(j) == ask.key(dict(j, out="b.png"))); check("other ask, other key", ask.key(j) != ask.key(ask.job("house", {"view": "left"}, "a.png")))
r = subprocess.run([sys.executable, os.path.join(HERE, "ask.py"), "office-tower", "floors=999"], capture_output=True, text=True); check("the command says what is wrong", r.returncode == 2 and "wrong" in json.loads(r.stdout))
r = subprocess.run([sys.executable, os.path.join(HERE, "ask.py"), "list"], capture_output=True, text=True); check("list", "army-in-rows" in r.stdout)
print(f"{ok} ok, {bad} failed"); sys.exit(1 if bad else 0)
