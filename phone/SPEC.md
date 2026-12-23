# The phone app: the brief (2026-12-23)

## What it is, in the owner's words
The app is a SaaS for people who make videos with agents; first for short-form creators. "PC or computer in general
are still the workspace, but the phone will be the one helping user controlling the agents." "The phone version is not
for editing itself. It's not ... where agents live. It's to communicate, preview, uploading." "There will be where
claude message you, and ask for permission and ask something. there will be project to track what agents are working,
and they can teach the agent responsible for that one job like we do on computer now." "I want the UI/UX to look like
a complete app with a complete workflow." "This is an app for power user ... You can see the proportion of the design
in the desktop app right now ... it look like for power user. So I would want it to somehow bring the feeling to the
phone." "I don't want it to be some kind of AI slop."

## The logic of the app (the words on screen must follow it)
- A PROJECT is one workflow of agents that makes one kind of video. A VIDEO runs that workflow.
- An AGENT is one model (Opus 5.6 / Sonnet 5.6), a CREW of subagents, or a TOOL (code, no model). Its states:
  waiting, working (with a share 0..1), asked (it asked the user something), done, stopped, failed.
- A GATE: an agent's work stops for the user's approval. A QUESTION has choices and often a guess; it may wait or go
  on with its guess. A NOTE goes to the agent that made the thing; it has a REACH (this video / this kind of video /
  always) and may have a REASON. Teaching an agent = a note whose reach is wider than this video.
- Money on screen is credits (1000 = 1 dollar). Nothing asks before it spends, except the credit warning and ceiling.

## The whole path (every direction builds ALL of it, clickable, on the made-up data)
1. Sign in (email + continue; no real account behind it), then pair with the PC: type the six-digit code the PC shows
   (any six digits work in the demo). A scan button may be drawn, it need not scan.
2. Home: the projects, and the videos with their state; what waits for the user must be findable in one glance.
3. New video: pick a project, name it, send files from the phone (a real file input; progress per file; a missing
   material of the video can be filled this way).
4. A video: its agents with states, share and credits; the preview (9:16; in the demo there is no file: draw a frame
   placeholder with a play control and the length); the materials; credits against expected and ceiling; run / stop.
5. Inbox: everything agents want or told: approve (shows the text to approve, read with PhoneAPI.resource), question
   with choices and the guess marked, permission, credit warning, a missing material, plain news. Each item says which
   video and which agent, and what a wrong yes costs (`cost`). Answered items stay readable.
6. One agent: the one-to-one talk. Write to it; a note carries its reach (this video / this kind / always) and an
   optional reason. Its state, model and credits are visible.
7. Notifications: shown as the app's own list/badges (the real push comes later through Apple and Google).
8. Account: credits, plan, bills, the paired PC with its state (on / asleep / off, last seen, usage limits), unpair,
   sign out, demo/live switch (a field for the PC's address; empty = demo).
Not on the phone: building workflows, the timeline, fine editing.

## The data (do not change it; ask for nothing else)
`phone/api.js` is finished and shared. Load it with a plain script tag: `<script src="../api.js"></script>`.
- `PhoneAPI.state()` -> a promise of the whole picture: `{v, signed, paired, account, pc, projects, videos, inbox,
  chats, uploads}`. Read the file for the exact fields: the made-up data in it IS the contract. Poll it every 2 s
  and after every action; draw from it only (no second copy of the truth in the page).
- `PhoneAPI.do(what, body)`: `signin {email}`, `signout`, `pair {code}`, `unpair`, `approve {id}` (an inbox id),
  `answer {id, choice, text}`, `note {video, agent, text, reach: "video"|"kind"|"always", reason}`, `run {video}`,
  `stop {video}`, `new_video {project, title}` -> `{video}`.
- `PhoneAPI.upload(video, file, need, heard)`, `PhoneAPI.preview(video)` (a URL, empty in the demo),
  `PhoneAPI.resource(video, id)` -> `{text}`, `PhoneAPI.mode()`, `PhoneAPI.connect(base)`.
Do NOT edit `api.js`. If something is truly missing, write it in your `NOTES.md` and work around it.

## The feeling: the desktop app, carried to a phone
Look at `preview/style.css`, `preview/flow.css` and the pictures `research/minecraft film/app run/video page.png` and
`boxes.png`. Its marks: near-black ground, thin 1 px lines instead of shadows, small exact type, one clay accent used
sparingly, state shown by a small dot and a word, numbers in tabular figures, crews in teal, no decoration.
Use these values (dark is the main theme; light must work through the same variables):
`--back #0e0f11; --side #16181b; --card #1e2125; --lift #282c32; --line #2b2f35; --line2 #3d424a; --line3 #6b7079;
--text #eceef1; --soft #a7aeb8; --faint #868e99; --good #57b583; --bad #ff9b8a; --red #e0705c; --warn #e6b34d;
--accent #d97757; --accent2 #e58b6d; --on-accent #1a110d; --crew #5bbfc8; --blue #6aa7f0; --mark #ffd84a`
light: `--back #f6f5f2; --side #efede8; --card #fff; --lift #e8e6e1; --line #dedbd4; --line2 #c9c5bc; --text #1d1f22;
--soft #4b5057; --faint #5d6168; --accent #b5522f; --on-accent #fff; --good #2c7a52; --bad #b3361f; --warn #b07a00;
--crew #1b6f7a`. Font: system UI ("Segoe UI Variable Text", -apple-system, "SF Pro Text", Roboto, sans-serif), base
14-15 px, radius 8-10 px, icons as thin 1.5 px stroke SVG.

## Rules
- For a power user: dense and exact. No explanations, tips, onboarding tours, slogans or praise on any screen. No
  emoji. No gradients, glows, glass, big rounded cartoon cards or stock illustrations. No text that describes the
  app to its user. Empty states say one plain line.
- Plain words, the app's own words (project, video, agent, crew, tool, approve, note, credits). Never invent features
  the data does not hold.
- A real phone: 390 x 844 is the test size; it must also hold at 360 x 740. Touch targets at least 40 px high even
  when the row looks dense. Respect the safe areas (`env(safe-area-inset-*)`). One-hand use: the main actions low.
  No horizontal page scroll. The keyboard must not hide the field being typed in.
- Plain HTML, CSS and JavaScript: no framework, no build, no packages, no network. Classic scripts (no modules), so
  the page also opens from a file. Navigation by `location.hash` (so every screen has an address and the back button
  works). Keep your files inside your own folder only.
- Nothing that is heard. No sound.

## What you leave in your folder
`index.html` (+ your css/js), `shots/` with one PNG per screen (at least: signin, pair, home, new, video, inbox,
approve, question, agent, account, and one in light theme), and `NOTES.md` (under 40 lines: the idea of your
direction in three lines, what is weak, what you could not check).
Pictures: headless Chrome, for example
`"C:/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --hide-scrollbars --window-size=390,844 --screenshot=<abs png> "file:///<abs index.html>?demo=signed#inbox"`
Give your page a query `?demo=signed` that starts signed in and paired (call the two actions at load), so a screen
can be pictured directly by its hash. LOOK at every picture you take (read the PNG) and repair what you see: text cut
off, rows too tall, things touching, low contrast, anything that looks like a template. Do this at least twice.
The pictures are how you are judged: by the owner, on his phone.
