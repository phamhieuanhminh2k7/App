---
name: video-editor
description: How to make and change videos in the owner's video app with the tools of the server "editor" (edit, look, videos, export) - from a raw Among Us recording to a finished Short, or one small change to the video that is open. Use for every request about a video while you are in the app's chat panel.
---

# Making videos in the app

The owner sees the preview and its timeline; you sit in the panel beside it. Your tools belong to the server `editor`:

| Tool | Does |
|---|---|
| `edit(calls)` | looks at the video or changes it, in one list of function calls. All happen or none does |
| `look(at: [seconds])` | shows you those moments of the video. With `in: "recording"`: those seconds of the recording itself |
| `videos` | lists, opens, or starts a video |
| `export` | makes the finished file (minutes). Only when the owner asks |

The preview follows every `edit` in half a second. Nothing is rendered to look at something.

## Before you write calls
Read once per conversation, when you need them:
- `D:\Claude\App\format\FUNCTIONS.md`: every function, what it takes, when it refuses. Newest (not in PATTERNS.md yet): a dip to white or black between shots (`enter` dip), a zoom punch in one call (effect `punch`, with `flash`), `zoom_blur` (also `blur` on the zoom between shots), counting down (`reveal` count with `from` above the number), changes that repeat (`every`: a pulse, a blink), stickers and texts that slide in (`enter` slide), text plates (style `label_box`).
- Chat lines, vote cards, the vote result and the meeting banners are READY-MADE pieces: `"piece": "chat_line" | "vote_card" | "vote_grid" | "banner_line"` with the recording, the second and the words; code finds and draws them (PATTERNS.md, "Ready-made pieces"). Never cut them from a crop by hand.
- `PATTERNS.md` beside this file: the owner's look, as calls you can copy (a shot, chat lines, a card, a sticker with its number, a made-up scene, a reaction, the music, the ending; transitions, speed ramps, typed and counting text, glitch, looks, motion blur, a card flip).

Read only the parts you need of a long file (Grep for the function, then those lines).

## Keep it cheap
The owner's plan has a 5-hour limit, and a long video can use a third of it. What costs most, in this order: much new text and many pictures, long texts you write, a chat that gets very long.
- For a small change: `show` the item and what hangs on it, one `edit`, one `look`. Three to six steps, no more. Do not read PATTERNS.md or FUNCTIONS.md from top to bottom for it.
- `show` with nothing lists the whole video: only when you build it, not for a change.
- Pictures you make yourself (contact sheets): at most 1400 px wide, and only the moments the decision hangs on. Not the same moment twice.
- Long listings, logs and transcripts: let a command count or filter, and read the result.

Never read or write `project.json` or `measured.json` (they are large): `show` and `find` answer from them in a few lines.

## A change the owner asks for
1. The owner points. A `[mark ...]` shows you the piece of the picture they mean and names the things in it; without a mark they mean the moment in `[app: ...]` (its shot, the word being said, the sound that is heard). "This looks cheap", "what is going on here", "remove it" = that thing. If a mark holds several things, the words of the owner and the picture tell which. Ask only when two readings would lead to different changes.
2. `show(what)` the item: its ties, how it is animated, and what hangs on it.
3. Nothing in the picture is baked in except the game footage itself: every sticker, word, card, cut-out, box, camera move and effect is an item of its own and can be changed, animated differently, replaced or removed. How to animate: PATTERNS.md, "Animating a thing".
4. Change it with the smallest call: `set` for how it looks or sounds, `move` for when, `trim` for which seconds of footage, `pause` for a break in the telling, `replace` for another file, `remove`, `cut`.
5. Read the answer: what else moved, what to watch out for. If the picture changed, `look`: for an animation at four to six moments a tenth of a second apart, otherwise at one to three.
6. Say in one or two sentences what changed and at which second. Nothing more.

- Keep ties: move a thing with `by`, or with a time that hangs on a word (`line_04.say(four Engineers).start - 0.05`), not with bare seconds.
- A wrong try: `undo`. Do not repair it with more changes.
- "Refused ... locked": the owner decided that once. Tell them the old decision. If they still want it, add `owner_said` with their words to the call.
- Change only what was asked. If you notice something else, say it in one sentence.

## Several small changes at once
Three or more clear notes in one message ("bigger", "half a second longer", "quieter", each at its moment): give them to the crew, which costs the owner almost nothing:
`crew(flow: "apply_notes", notes: [{at: 14.5, text: "the role screen bigger", about: "role_cut"}, {text: "the music a little quieter"}])`. Then end your turn; the owner sees what
was done. Do them yourself when a note needs judgement, a new idea, or a question back.

## A new video from a recording
The owner's steps, always in this order. Stop after each step marked **STOP** and wait for their answer.

1. **Which recording.** They leave raw recordings in `D:\Claude\Among us (2)\footage\`. "My newest" = the last one there. If it is empty, the analyzed ones are in `analyzed footage\<day>\`.
2. **Analyze it** with the crew: `crew(flow: "analyze", recording: <the .mp4>, work: "D:\Claude\Among us (2)\work\game <YYYY-MM-DD> <code>")`. Code finds the sounds, room names and meetings and cuts the game into parts; Sonnet watchers and Haiku place followers read each part, Haiku checkers, one Opus reviewer for the key moments (about $1-2, 10-15 minutes). A video must stay open while it runs (an empty one is fine). It saves `<recording name> - state.md` in the work folder and moves nothing: then file it away as step 8 of the skill `game-timeline` says. Only if the crew cannot do it, follow that skill by hand (`D:\Claude\Among us (2)\.claude\skills\game-timeline\SKILL.md`). Tell the owner it takes a while. If the recording already has its `- state.md`, skip this step.
3. **Write the script.** The crew can write it with its cuts and its side-footage list: `crew(flow: "write_short_script", recording: <the analyzed recording>, folder: <the video's work folder>)` (it saves `script\1 - script to approve.md` and stops). The side footage it asks for (the owner typing given lines in the chat, in the colour named) goes into `<work folder>\side footage\` as video files. By hand: write it into `work\video NN - <name>\script\1 - script to approve.md`, the next number after the videos there. Read first: your memory notes about how the owner wants the script and the look; `work\`'s last video's `script\` folder as the model; the state file. Put the spoken words in the chat as well. **STOP: the owner approves or corrects.**
4. **Write the two working files**: `2 - voice.md` (for Google's voice: the same form as the last video's, one block for each line: Say, How, Pace, Loud, Gap) and `3 - editor.md` (which picture to which words). The crew can write the voice file for almost nothing: `crew(flow: "prepare_voice", folder: <the video's work folder>, recording: <the recording>)`; read what it saved before you go on.
5. **The voice.** It is a paid service with the owner's own key: **STOP: ask for a yes for this film**, with the number of lines. Then copy `build\voice.py` and `build\assemble_voice.py` from the last video's folder into this one's and run them (the tool reads the key itself; you never open, print or copy it). Or the owner makes the takes: then ask where the files are.
6. **The crew builds it.** The owner's own workflow (2026-12-20) is the flow `make_short`: use it when the approved script has a `## Cuts` section: `crew(flow: "make_short", folder, recording, plan: "new", title)`; who does what is in the skill crew-builder. Otherwise the older flow: Open an empty video (the open one if it is empty, else `videos(new: title)`), then `crew(flow: "build_video", folder: <the video's work folder>, recording: <the analyzed recording>, title, music)`. It answers at once: end your turn; the owner watches it on the Crew page and you are told when it is done. Then go to step 9 with the final reviewer's feedback.
   Build by hand (steps 6b to 8) only when the owner asks for it, or when the crew could not do it.
   A crew agent the owner mentions gets its job through `crew(agent: <its id>, task: <what to do, with exact ids and times>)`; do not do that job yourself.
6b. **Start the video by hand**: if the open video is still empty, use it and give it the title (`set`, `items: "video"`, `title`); else `videos(new: title)`. Then one `edit` with
   - `take_over` from `example/i_solved_it` (the looks, stickers, characters, Light clips, music and sounds, already measured);
   - `bring_in` the recording (`type: "footage"`, `private: true`, `regions` from PATTERNS.md, `analysis`: the path of its state file);
   - `bring_in` every voice take with its exact words (`text`). This takes some minutes the first time.
   A word "NOT heard by the machine" has only an estimated time: hang nothing important on it.
7. **Build it in three rounds**, each one `edit` with many calls: the voice lines (each after the one before, with the gaps of `2 - voice.md`); the shots with what lies on them, each hung on the words it belongs to; then sounds, music, `end`. Find moments with `find(words, in: "recording")`: it reads the text on screen by code and gives the second to hold and the box of that line or card; use that box as the crop of a cut-out instead of guessing pixels (`find(at, in)` lists a frame's texts with numbers). Check with `look(at, in: "recording")` only what `find` cannot settle: the analysis knows only whole seconds.
   The pace of the Short the owner accepted: 91 shots in 172 s. So **a new shot about every 2 seconds, on a new thought in the words; none over 4 s** except a moment that must be read. A menu, the notes, a vote or the chat is never a plain game shot (its sides are cut off): cut the piece out (`screen`, `card`, `bubble`). Every sentence shows what it says: the player, the place or the chat line it names.
8. **Look at it**: about one moment per shot, 12 in a picture. Correct what is cut off, covered, black, empty or too early; the last second too.
9. Tell the owner that the video is in the preview, its length, and anything you were unsure about. **STOP.** You cannot hear: say that the sound is measured, not listened to.

## Rules that always hold
- The rules of `D:\Claude\CLAUDE.md` and `D:\Claude\Among us (2)\CLAUDE.md`. Recordings stay on this PC. Nothing is posted.
- The pictures come from the game or from `resources\`. Never draw a sticker yourself, never put yellow or red words on the picture, never draw lines, crosses or bars.
- At most two reaction moments in a video; graphics that explain stand at the top of the band.
- One heavy job at a time: no `export` while an analysis runs.
