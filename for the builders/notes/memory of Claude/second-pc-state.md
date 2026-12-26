---
name: second-pc-state
description: "State of the video app on the owner's second PC (Documents\\Claude\\App) as of 2026-12-23: tools installed, branch, what is missing"
metadata:
  node_type: memory
  type: project
  originSessionId: 39ebfdb1-05b1-491a-8d2a-2c021c91782e
  modified: 2026-12-22T17:30:11.476Z
---

The owner's video app was cloned to a second PC on 2026-12-22 (`Documents\Claude\App` under OneDrive; the first PC has it at `D:\Claude\App`).

- Installed here on 2026-12-22: Git, Python 3.13, Node 26, FFmpeg, the Python packages, Whisper medium.en, Claude Code CLI (signed in, Max). Open terminals may need a refreshed PATH.
- Work is on the local branch `build-2` (ahead of origin; the repo's rule is commit, never push). Build 2 was joined to the real engine on 2026-12-23 (`node tools\test_flowpages.mjs 8799 --count`, 100 checks).
- Not on this PC: `cache\voices`, `example\`, `projects\`, the voice key file, `D:\Claude\Among us (2)`, and the owner's Minecraft film mod (`D:\Claude\Minecraft\film-mod`). Checks that need real voice takes skip here.
- The folder path has accented letters stored decomposed: absolute paths typed by hand fail in Read/Write; use paths relative to the working directory.
- Minecraft: the launcher and Bedrock are installed; Java Edition 26.4.1 had never been started and no shader packs were found (2026-12-23).

**Why:** a new session on this PC would otherwise assume the first PC's folders and checks.
**How to apply:** read `CLAUDE.md` and `USER.md` in the app first; see [[half-slab-picture-test]] for the running test.
