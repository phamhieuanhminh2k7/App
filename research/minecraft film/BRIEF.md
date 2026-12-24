# Filming in Minecraft by code: the brief for every helper

## What this is for
The owner's video app makes videos with agents. One kind of video is filmed inside Minecraft (Java 26.4.1) with
nobody playing: code places everything, moves the camera and saves the pictures. We are finding out **what can be
filmed this way and how**, so that it can be written down as one skill for agents. You prove one part of it.
The sound of a video is never made here: you make only the picture.

## The tool you have
A film mod runs inside a game that is already open on this PC. You never start, stop or touch the game, the mod or
`tools/mc_film.py`. You write a small Python script that hands the mod a **job**: a list of frames.

```python
import sys; sys.path.insert(0, "tools")          # run your script from the app's folder
import mc_film
frames = [
  {"cmd": ["time set noon", "setblock 1000 -60 0 crafting_table"],   # any game commands, no leading slash
   "cam": mc_film.look((1000.5, -57, -6), (1000.5, -59, 0.5)),        # stand here, look there
   "fov": 60, "settle": 40},                                         # wait 40 game ticks, save no picture
  {"cmd": ["..."], "cam": [x, y, z, yaw, pitch], "settle": 2, "file": "f00001.png"},
]
word = mc_film.run(frames, r"C:\Users\Quan\mc-film\out\<your name>\<scene>", size=(720, 1280), name="<your name>")
mc_film.video(out, "research/minecraft film/tests/<your name>/<scene>.mp4")       # 30 pictures a second
mc_film.sheet(out, "research/minecraft film/tests/<your name>/<scene> sheet.png", [1, 20, 40, 60])
```
- A frame may have `cmd` (a list), `cam`, `fov` (whole number), `settle` (ticks to wait before the picture; 2 is
  the least that works, use more after big changes), `file` (leave it out to save no picture).
- `run` waits in a line: other helpers use the same game, one job after another. It returns `done N` or `error: ...`.
  Keep a job under about 300 frames and send several jobs rather than one huge one.
- What each command answered (and every mistake in a command) is in the game's log:
  `C:\Users\Quan\mc-film\mod\run\logs\latest.log`. Read its end after a job; search for your own words in it.
- Look at your own pictures (the sheet, or single frames) with the Read tool. **A scene you did not look at is not
  proven.** Say what you saw, not what you meant to make.

## What is already known
- The world is flat: grass on top at y = -61, so the first free layer is **y = -60**. A block's middle is at +0.5.
- With `tick freeze` new things do not appear and do not turn. So the clock runs; `gamerule advance_time false`
  stops only the daytime. (One helper is testing what else `tick` can do: do not rely on it.)
- A display block is written `block_state:{id:"minecraft:diamond_block"}` in this version. Many names changed in
  the 26.x versions (game rules are written like `spawn_mobs`): when a command fails, read the log, do not guess twice.
- The camera is an invisible spectator the mod moves; `mc_film.look` already takes the eye height off.
- 720 x 1280 (upright) is the size to use unless your test is about size.

## Rules
- **Your own plot.** Everything you build and film stays within 60 blocks of the middle you were given
  (x = your number, z = 0). Do not kill, fill or change anything outside it: use `kill @e[distance=..70]` run from
  your middle (`execute positioned <x> -60 0 run kill @e[type=!player,distance=..70]`), never a bare `kill @e`.
- **Your own tags.** Plots loaded at the same time share one list of entities. Every tag you give starts with your
  name (`fig_hero`, not `a`), and every selector names your tag.
- World-wide things (time, weather, game rules, `tick`) belong to everybody: set what you need at the start of
  **every** job, and put back what you changed (`tick unfreeze`, `tick rate 20`) at the end of the job.
- Paths: write files with paths **relative to the app's folder** (`research/minecraft film/...`). The app's folder
  has an accented name that breaks full paths. Frames go to `C:\Users\Quan\mc-film\out\<your name>\`.
- Nothing that is heard: no sound files, no voice, no music.
- Do not use git. Do not install anything. Do not edit files outside your own folder
  `research/minecraft film/tests/<your name>/` (or `online/` for a reading helper).
- Plain words, short sentences. Say what you do not know. A guess is marked as a guess.

## What you leave (in your own folder)
1. Your scripts, runnable again.
2. For each thing you proved: a clip (`.mp4`) and a sheet (`.png`).
3. `FINDINGS.md`, at most 700 words, in this shape:
   - **Works** : each thing that works, with the exact command or code that did it (copy it from your script).
   - **Does not work / traps** : what failed and what the log said.
   - **Not tried**.
   - **What the tool lacks** : what you wished `mc_film` or the mod could do, each in one line, with why.
Your last message to me: five lines at most, what works, what does not, where the files are.
