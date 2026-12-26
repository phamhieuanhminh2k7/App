---
name: next-morning-log
description: "Where the log of open work lies when a session ends on a usage limit, and the owner's standing wish about it"
metadata:
  node_type: memory
  type: project
  originSessionId: 39ebfdb1-05b1-491a-8d2a-2c021c91782e
  modified: 2026-12-23T17:48:39.632Z
---

On 24 December 2026 the owner asked: when the 5-hour usage reaches 95%, log every piece of work so agents can run it the next morning. The log is `for the builders/notes/NEXT MORNING.md` in the app's folder (moved there on 26 December 2026 when the folder was arranged; pushed to GitHub, branch `build-2`). Start a new session by reading it after `CLAUDE.md`, `USER.md` (a short index) and the three files under `for the builders/the owner/`.

**Why:** he runs many helpers at once and the session limit cuts them off mid-work; work must be resumable from disk, not from a helper's memory.

**How to apply:** check the plan limits with the session-management usage tool before starting wide work and when helpers report; tell him the weekly numbers too (weekly all models was 88%, weekly Fable 75% on that night). Keep `for the builders/notes/NEXT MORNING.md` current whenever the state of open work changes. Git may be pushed (he removed the never-push rule on 23 December 2026). Related: [[time-before-tokens]], [[second-pc-state]].
