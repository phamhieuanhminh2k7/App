"""Film in Minecraft through the film mod (C:\\Users\\<user>\\mc-film\\mod), with nobody playing.

A job is a list of frames; each frame may run commands, set the camera and save a picture.
The mod (started with `gradlew runClient`) picks the job up, makes the frames and says "done".

    python tools/mc_film.py test          a 3-second test scene -> cache/mcfilm/test.mp4
"""
import json
import math
import os
import subprocess
import sys
import time
import uuid

HOME = os.path.join(os.path.expanduser("~"), "mc-film")
FILM = os.path.join(HOME, "mod", "run", "film")
# Several games run side by side, each a copy of the mod with its own world and its own line of jobs.
# A job goes to the game of its name; any other name goes to the first game. All games report into one folder.
GAMES = {"figure": "mod2", "camera": "mod3", "clock": "mod4", "sets": "mod5"}


def line(name):
    """The folder of waiting jobs for this name."""
    game = GAMES.get(name.split("-")[0].split("_")[0].split(" ")[0], "mod")
    d = os.path.join(HOME, game, "run", "film", "jobs")
    return d if os.path.isdir(os.path.dirname(d)) else os.path.join(FILM, "jobs")


def look(cam, at):
    """Camera pose [x, y, z, yaw, pitch] standing at `cam`, looking at `at` (eye height 1.62 taken off)."""
    dx, dy, dz = at[0] - cam[0], at[1] - cam[1], at[2] - cam[2]
    yaw = math.degrees(math.atan2(-dx, dz))
    pitch = -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    return [cam[0], cam[1] - 1.62, cam[2], round(yaw, 3), round(pitch, 3)]


def sheet(out, png, picks, width=360):
    """Lay some frames (their numbers, from 1) side by side into one picture, to look at."""
    from PIL import Image
    ims = [Image.open(os.path.join(out, f"f{i:05d}.png")) for i in picks]
    h = round(width * ims[0].height / ims[0].width)
    s = Image.new("RGB", (width * len(ims), h))
    for k, im in enumerate(ims):
        s.paste(im.resize((width, h)), (k * width, 0))
    s.save(png)


def status():
    try:
        with open(os.path.join(FILM, "status.txt"), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def run(frames, out, size=None, wait=3600, name="job"):
    """Put the job in the mod's line and wait until it is done. Returns the mod's last word
    ("done N" or "error: ..."). Many jobs may wait at once; the mod takes them one after another."""
    os.makedirs(out, exist_ok=True)
    jobs, done = line(name), os.path.join(FILM, "done")
    os.makedirs(jobs, exist_ok=True)
    job = {"out": out.replace("\\", "/"), "frames": frames}
    if size:
        job["size"] = list(size)
    stem = f"{name}-{int(time.time() * 1000)}-{os.getpid()}-{uuid.uuid4().hex[:6]}"  # two jobs sent at once never share a file
    tmp = os.path.join(jobs, stem + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(job, f)
    os.replace(tmp, os.path.join(jobs, stem + ".json"))
    word = os.path.join(done, stem + ".txt")
    t0 = time.time()
    while time.time() - t0 < wait:
        time.sleep(0.5)
        if os.path.exists(word):
            with open(word, encoding="utf-8") as f:
                return f.read().strip()
    return "timeout: " + status()


def video(out, mp4, fps=30):
    """Join f00001.png, f00002.png ... in `out` into a silent mp4."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i",
                    os.path.join(out, "f%05d.png"), "-pix_fmt", "yuv420p", "-crf", "16", mp4], check=True)


def test():
    g = -60  # the first free layer above the flat ground
    frames = [{"cmd": [
        "gamemode spectator @a", "time set noon", "weather clear", "gamerule spawn_mobs false",
        "kill @e[type=!player]", "tick unfreeze", "gamerule advance_time false",
        f"fill -6 {g} -6 6 {g + 6} 6 air",
        f"setblock 0 {g} 0 crafting_table", f"setblock 2 {g} 0 furnace", f"setblock -2 {g} 0 chest",
        f"summon block_display 0.5 {g + 1.6} 0.5 {{Tags:[\"film\"],block_state:{{id:\"minecraft:diamond_block\"}},"
        "transformation:{translation:[-0.25f,0f,-0.25f],scale:[0.5f,0.5f,0.5f],"
        "left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}",
    ], "cam": look((0, g + 2.5, -6), (0.5, g + 1, 0.5)), "fov": 60, "settle": 40}]
    n = 90
    for i in range(n):
        a = math.radians(-90 + 120 * i / (n - 1) - 60)
        cam = (0.5 + 6 * math.cos(a), g + 2.5 + 1.0 * i / n, 0.5 + 6 * math.sin(a))
        turn = 360 * i / n
        frames.append({
            "cmd": [f"execute as @e[tag=film] run rotate @s {turn:.2f} 0"],
            "cam": look(cam, (0.5, g + 1, 0.5)), "settle": 2, "file": f"f{i + 1:05d}.png"})
    out = os.path.join(HOME, "out", "test")
    for f in os.listdir(out) if os.path.isdir(out) else []:
        os.remove(os.path.join(out, f))
    t0 = time.time()
    print(run(frames, out, size=(720, 1280)), round(time.time() - t0), "s")
    os.makedirs("cache/mcfilm", exist_ok=True)
    video(out, "cache/mcfilm/test.mp4")
    print("cache/mcfilm/test.mp4")


if __name__ == "__main__":
    if sys.argv[1:] == ["test"]:
        test()
    else:
        print(__doc__)
