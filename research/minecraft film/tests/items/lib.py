"""Small helpers for filming items, words and markers. Run every script from the app's folder."""
import glob, math, os, sys
sys.path.insert(0, "tools")
import mc_film

MX, G = 2000, -60                       # the plot's middle, the first free layer
CX, CY = 2000.5, -54.0                  # the middle of the picture
HERE = "research/minecraft film/tests/items/"
OUT = r"C:\Users\Quan\mc-film\out\items" + "\\"
LOG = r"C:\Users\Quan\mc-film\mod\run\logs\latest.log"


def front(dist=8.0, x=CX, y=CY, z=0.5, side=0.0, up=0.0):
    """Camera south of the thing, looking north: the picture's right is +x."""
    return mc_film.look((x + side, y + up, z + dist), (x, y, z))


def reset(wall="light_blue_concrete", floor="grass_block"):
    """Commands: a clean plot with a wall behind the stage (z = -4)."""
    c = ["tick unfreeze", "tick rate 20", "gamerule advance_time false", "time set noon", "weather clear",
         f"execute positioned {MX} -60 0 run kill @e[type=!player,distance=..70]",
         f"fill {MX-15} {G} -15 {MX+15} {G+20} 15 air"]
    if wall:
        c.append(f"fill {MX-12} {G} -4 {MX+12} {G+16} -4 {wall}")
    if floor:
        c.append(f"fill {MX-12} {G-1} -4 {MX+12} {G-1} 12 {floor}")
    return c


def start(cmds, cam, fov=60, settle=40, **kw):
    """Three frames without a picture: go there and hold the land loaded, clean and build, wait."""
    hold = f"forceload add {MX-32} -32 {MX+32} 32"
    return [{"cmd": ["say items-begin", "tick unfreeze", "tick rate 20", hold], "cam": cam, "fov": fov, "settle": 100}, {"cmd": reset(**kw), "cam": cam, "settle": 10},
            {"cmd": cmds, "cam": cam, "settle": settle}]


def quat(axis, deg):
    a = math.radians(deg) / 2
    s = math.sin(a)
    return [axis[0]*s, axis[1]*s, axis[2]*s, math.cos(a)]


def tr(scale=1.0, move=(0, 0, 0), rot=(0, 0, 0, 1)):
    s = scale if isinstance(scale, (list, tuple)) else (scale,) * 3
    f = lambda v: "[" + ",".join(f"{q:.4f}f" for q in v) + "]"
    return (f"transformation:{{translation:{f(move)},scale:{f(s)},left_rotation:{f(rot)},"
            "right_rotation:[0f,0f,0f,1f]}")


def item(tag, id, pos, scale=1.0, ctx="gui", rot=(0, 0, 0, 1), more="", yaw=180):
    """yaw 180 turns the item's front to a camera in the south; the brightness keeps it bright in any shade."""
    return (f"summon item_display {pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f} {{Tags:[\"items_all\",\"items_{tag}\"],"
            f"item:{{id:\"minecraft:{id}\",count:1}},item_display:\"{ctx}\",{tr(scale, rot=rot)},Rotation:[{yaw}f,0f],"
            f"brightness:{{sky:15,block:15}}{more}}}")


def text(tag, words, pos, scale=1.0, color="white", bg=0, more="", bold=False):
    """bg: the background colour as a signed whole number (ARGB); 0 = none."""
    b = ",bold:true" if bold else ""
    return (f"summon text_display {pos[0]:.3f} {pos[1]:.3f} {pos[2]:.3f} {{Tags:[\"items_all\",\"items_{tag}\"],"
            f"text:{{text:\"{words}\",color:\"{color}\"{b}}},background:{bg},{tr(scale)}{more}}}")


def argb(a, r, g, b):
    v = a << 24 | r << 16 | g << 8 | b
    return v - (1 << 32) if v >= 1 << 31 else v


def merge(tag, nbt):
    return f"data merge entity @e[tag=items_{tag},limit=1,x={MX},y=-60,z=0,distance=..70] {{{nbt}}}"


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def pop(t):
    """0 -> 1 with a small overshoot."""
    t = max(0.0, min(1.0, t)) - 1
    return 1 + 2.7 * t ** 3 + 1.7 * t ** 2


def shoot(name, frames, picks=None, video=True, again=2):
    out = OUT + name
    for f in glob.glob(glob.escape(out) + "\\*.png"):
        os.remove(f)
    at = os.path.getsize(LOG)
    n = 0
    for f in frames:
        if f.get("file"):
            n += 1
            f["file"] = f"f{n:05d}.png"
    word = mc_film.run(frames, out, size=(720, 1280), name="items")
    print(name, word)
    with open(LOG, encoding="utf-8", errors="replace") as f:      # the log is shared, but one job runs at a time
        f.seek(at)
        lines = f.read().split("items-begin")[-1].splitlines()[1:]
        skip = ("Modified entity", "Summoned new", "Rotated", "Teleported", "Killed", "Successfully", "Set the",
                "Displaying")
        seen = []
        for l in lines:
            m = l.split("System chat: ")[-1].strip()
            if not any(s in l for s in skip) and m not in seen:
                seen.append(m)
        print("\n".join(seen[-25:]))
    if "That position is not loaded" in seen and again:
        print("the land was not loaded: once more")
        return shoot(name, frames, picks, video, again - 1)
    if n > 1 and video:
        mc_film.video(out, HERE + name + ".mp4")
    mc_film.sheet(out, HERE + name + " sheet.png", picks or [1])
    mc_film.sheet(out, OUT + name.split()[0] + ".png", picks or [1], 288)


def box(tag, id, mid, size, bright=15, more="", rot=(0, 0, 0, 1)):
    """A box of any block, `size` (w, h, d) big, its middle at `mid` (when not turned)."""
    w, h, d = size
    return (f"summon block_display {mid[0]:.3f} {mid[1]:.3f} {mid[2]:.3f} {{Tags:[\"items_all\",\"items_{tag}\"],"
            f"block_state:{{id:\"minecraft:{id}\"}},{boxtr(size, rot)},"
            f"brightness:{{sky:{bright},block:{bright}}}{more}}}")


def boxtr(size, rot=(0, 0, 0, 1), move=(0, 0, 0)):
    """The transformation of a box turned round its own middle (a block display grows from its corner)."""
    x, y, z, w = rot
    v = [-s / 2 for s in size]                                   # corner, turned by rot
    t = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])]
    r = [v[0] + w * t[0] + y * t[2] - z * t[1], v[1] + w * t[1] + z * t[0] - x * t[2],
         v[2] + w * t[2] + x * t[1] - y * t[0]]
    return tr(size, move=[r[i] + move[i] for i in range(3)], rot=rot)


def tp(tag, p):
    return f"tp @e[tag=items_{tag},limit=1,x={MX},y=-60,z=0,distance=..70] {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}"


def mix(a, b, t):
    return [p + (q - p) * t for p, q in zip(a, b)]
