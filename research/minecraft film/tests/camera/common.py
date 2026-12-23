"""The set, and how a clip is filmed. Run every script from the app's folder."""
import os, sys, time
sys.path.insert(0, "tools")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mc_film
X, G = 3000, -60
HERE = "research/minecraft film/tests/camera"
OUT = r"C:\Users\Quan\mc-film\out\camera"
SIZE = (720, 1280)
WORLD = ["gamemode spectator @a", "tick unfreeze", "tick rate 20", "time set noon", "gamerule advance_time false",
         "weather clear", "gamerule spawn_mobs false"]


def build():
    c = [f"execute positioned {X} {G} 0 run kill @e[type=!player,distance=..70]",
         f"fill {X-24} {G} -24 {X+24} {G+20} 24 air",
         f"fill {X-10} {G-1} -10 {X+10} {G-1} 10 smooth_stone"]
    for x in range(-10, 11):
        for z in range(-10, 11):
            if (x + z) % 2:
                c.append(f"setblock {X+x} {G-1} {z} gray_concrete")
    c += [f"fill {X} {G} 0 {X} {G+9} 0 bricks", f"setblock {X} {G+10} 0 gold_block"]          # the tall thing
    for x, z, b in [(-3, -2, "crafting_table"), (3, -2, "diamond_block"), (-4, 3, "furnace"), (4, 3, "oak_log"),
                    (-2, -5, "red_wool"), (2, -5, "lime_wool"), (0, -4, "tnt"), (-6, 0, "blue_wool"),
                    (6, 0, "yellow_wool"), (-3, 7, "orange_wool"), (3, 7, "purple_wool")]:
        c.append(f"setblock {X+x} {G} {z} {b}")
    c.append(f"fill {X-6} {G+1} 0 {X-6} {G+3} 0 blue_wool")
    return c


def film(name, frames, first=None, fov=70, size=SIZE, pre=60, cmds=(), mp4=True, picks=None):
    """One hidden first frame (world set, camera at its first place, long wait), then the pictures."""
    out = os.path.join(OUT, name)
    if os.path.isdir(out):
        for f in os.listdir(out):
            os.remove(os.path.join(out, f))
    cam = first or frames[0]["cam"]
    # commands fail with "That position is not loaded" until the camera has been there a while: go first, build then
    head = [{"cmd": WORLD, "cam": cam, "fov": fov, "settle": pre}]
    if cmds:
        head.append({"cmd": list(cmds), "settle": 40})
    t0 = time.time()
    word = mc_film.run(head + frames, out, size=size, name="camera")
    print(name, word, round(time.time() - t0), "s", flush=True)
    n = sum("file" in f for f in frames)
    if mp4 and word.startswith("done"):
        mc_film.video(out, f"{HERE}/{name}.mp4")
        mc_film.sheet(out, f"{HERE}/{name} sheet.png", picks or [1, n // 4, n // 2, 3 * n // 4, n], width=270)
    return out


def film_many(job, clips, fov=70, size=SIZE, cmds=(), pre=40):
    """Several clips in one job, each into its own folder: {name: frames}. Fewer waits in the line."""
    root = os.path.join(OUT, job)
    frames = [{"cmd": WORLD + list(cmds), "settle": pre}]
    for k, (name, fr) in enumerate(clips.items()):
        d = os.path.join(root, name)
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
        cam = next(f["cam"] for f in fr if "cam" in f)
        if k == 0:
            frames[0].update(cam=cam, fov=fov)
        frames.append({"cam": cam, "fov": fr[0].get("fov", fov), "settle": 20})
        frames += [dict(f, file=f"{name}/{f['file']}") if "file" in f else f for f in fr]
    t0 = time.time()
    word = mc_film.run(frames, root, size=size, name="camera")
    print(job, word, round(time.time() - t0), "s,", len(frames), "frames", flush=True)
    return root
