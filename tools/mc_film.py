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
# Several games can run side by side: each is a copy of the mod's folder (mod2, mod3 ...) with its own world
# and its own line of jobs, started the same way. They report into the first game's folder "done" (a link) or into their own.


def line(game="mod"):
    """The folder of waiting jobs of one game."""
    d = os.path.join(HOME, game, "run", "film", "jobs")
    os.makedirs(d, exist_ok=True)
    return d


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


def run(frames, out, size=None, wait=3600, name="job", game="mod"):
    """Put the job in the mod's line and wait until it is done. Returns the mod's last word
    ("done N" or "error: ..."). Many jobs may wait at once; a game takes them one after another.
    `game` names the game that films it ("mod", "mod2" ...): it must be running."""
    os.makedirs(out, exist_ok=True)
    jobs, done = line(game), os.path.join(FILM, "done")
    os.makedirs(jobs, exist_ok=True)
    job = {"out": out.replace("\\", "/"), "frames": frames}
    if size:
        job["size"] = list(size)
    stem = f"{name}-{int(time.time() * 1000)}-{os.getpid()}-{uuid.uuid4().hex[:6]}"  # two jobs sent at once never share a file
    tmp = os.path.join(jobs, stem + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(job, f)
    os.replace(tmp, os.path.join(jobs, stem + ".json"))
    words = [os.path.join(d, stem + ".txt") for d in (done, os.path.join(os.path.dirname(jobs), "done"))]  # a copy without the link reports in its own folder
    t0 = time.time()
    while time.time() - t0 < wait:
        time.sleep(0.5)
        word = next((w for w in words if os.path.exists(w)), None)
        if word:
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
