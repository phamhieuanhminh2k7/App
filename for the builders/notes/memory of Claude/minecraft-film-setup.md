---
name: minecraft-film-setup
description: "How Minecraft is filmed on the second PC (a mod, nobody plays), the owner's rule about it, what is still missing"
metadata:
  node_type: memory
  type: project
  originSessionId: 39ebfdb1-05b1-491a-8d2a-2c021c91782e
  modified: 2026-12-23T00:56:18.462Z
---

The owner's correction on 2026-12-23, after I had set up a local server and asked him to join it: "Why does it
have to be the first player view? you can change everything through mod you write?" and "I did try on another PC,
and I dont need to be there and set ir up for it." So: filming in Minecraft is done by a mod I write and start
myself. Never ask him to launch the game, join anything or press keys for filming, and never use his Launcher
or account.

**Why:** he works from his phone and is often away; on the first PC this already worked without him.

**How to apply:** the film mod lies in `C:\Users\Quan\mc-film\mod`, started with `gradlew runClient`; jobs are
written by `tools/mc_film.py` in the app. Details: the app's `CLAUDE.md`, section "Minecraft filming on the
second PC". Installing with winget hangs on an admin prompt nobody can click: fetch a plain folder (zip) instead.

Still missing for the picture test (see [[half-slab-picture-test]]): the test video file, which he must bring
(YouTube refuses this PC). He agreed to Mojang's EULA in chat for a local server; that server is no longer used.

Later the same day: the skill `.claude/skills/minecraft-film/SKILL.md` was written from five tests and five
remakes by helpers. The owner said about the helpers sharing one game: "I don't want it to go linearly ... I
think it can run multiple code base at once" (2026-12-23). So work that is meant to run side by side gets a
game per worker from the start (copies `mod2` to `mod5` exist; five fit in 32 GB), and a shared line gets a
watch: it once stood still for an hour unnoticed.
