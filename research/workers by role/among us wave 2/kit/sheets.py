import sys; sys.path[:0] = ["research/workers by role/among us wave 2/kit"]
import sheet, table
from shoot import SECS
B = "research/workers by role/among us wave 2"; R = B + "/runs"
NAME = {1: "1 One Sonnet does everything", 2: "2 Sonnet kit + 6 Haiku roles", 3: "3 = 2 + a Sonnet look", 4: "4 One Haiku + Sonnet kit", 5: "5 Haiku script, code keeps time + Sonnet kit"}
def row(w, i):
    m, kit, res, fx = table.run(f"{w}.{i}")
    usd = m["usd"] + (kit["usd"] if kit else 0); mins = (m["sec"] + (kit["sec"] if kit else 0)) / 60
    small = f"run {i}\n${usd:.2f} a minute" + (f" (${m['usd']:.3f} without the kit)" if kit else "") + f"\n{mins:.1f} min of model work\nfaults by code: {len(res['faults_first'])} first, {len(res['faults_left'])} left"
    return (NAME[w], small, [f"{R}/{w}.{i}/stills/{k}.png" for k in range(10)])
cols = [f"{s} s" for s in SECS]
sheet.make("Among Us, one full minute: five ways, each twice (column = second)", cols, [row(w, i) for w in range(1, 6) for i in (1, 2)], "research/workers by role/pictures/among us wave 2.png", tw=240)
for i in (1, 2): sheet.make(f"run {i}", cols, [row(w, i) for w in range(1, 6)], f"C:/Users/Quan/kinds-work/amw2/run{i}.png", tw=240)
