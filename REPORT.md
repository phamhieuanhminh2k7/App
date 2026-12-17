# Step 1: the editing language, tried on "I Solved It. They Voted Me Out."

The test video is video 03, version 4 (the full file, 172.57 s), the one uploaded on 2026-12-16.

| File | What it is |
|---|---|
| `format/project.schema.json` | The strict rules of the project file |
| `format/measured.schema.json` | The strict rules of the measured facts (lengths, levels, word times, the 1 FPS analysis) |
| `format/FUNCTIONS.md` | The 13 rule cards |
| `example/i_solved_it/project.json` | The Short, written by hand |
| `example/i_solved_it/measured.json` | Its measured facts, filled in by a script |
| `tools/check.py` | The checker |
| `tools/test_check.py` | 29 deliberate mistakes the checker must catch, 3 good edits it must accept |
| `tools/fill_measured.py` | Fills in the measured facts. Made for this example; the engine will do this later |

`example/` is kept out of git: it holds the private footage analysis.

## 1. The things in the Short
333 items on 6 tracks.

| Thing | How many | Notes |
|---|---|---|
| Shots | 91 | One after the other, no holes. Nearly all start on a spoken word |
| - moving footage | 43 | 37 have a camera move; 2 are one still frame, others are nearly still |
| - chat scenes | 19 | One to three chat lines cut out alone |
| - cards and screens | 20 | A vote card, a banner, the role screen, over the blurred game |
| - made-up scenes | 9 | Characters on a dark stage |
| Voice lines | 44 | 624 words, each with its time |
| Cut-outs | 62 | 33 chat bubbles, 29 cards and screens |
| Characters | 40 | 37 standing, 2 fallen bodies, 1 thrown out, in 11 colours |
| Stickers | 14 | 5 watches, 4 question marks, 2 warning signs, message, stop, influencer |
| Shapeshift animations | 3 | At the game's own speed |
| Words on screen | 33 | Title card, headings, figures, name tags, names |
| White boxes around a row | 5 | |
| Light clips | 5 | 2 reactions, 3 stares |
| Music | 1 song in 3 pieces | Start, jump back, muffled ending |
| Sound effects | 31 | 8 long whooshes, 19 short, 4 game alarms |
| The game's own sound | under 6 shots | |
| Effects | | red edges, shake, dim, flash, rewind, drained colours, fade to black, dissolve |

No captions of the speech: this Short has none.

## 2. The changes asked for in past edits, and the function for each

| What was asked | Function |
|---|---|
| "The first ding was in 49s" | show |
| Remove the ding, the boom, the red cross, the tag's line | remove |
| Text becomes a sticker (the clock, the message) | remove + add |
| Drawn pictures become the real ones; other takes of "What" and "Dang it" | bring_in + replace |
| All the red and yellow text looks cheap | style |
| The row of suspects at the top, not below | set |
| Louder, then less loud; leave the music alone | set |
| Nearly a second of silence after the reaction | move |
| Shapeshift at normal speed; walking at one speed | set (and the egg is now protected) |
| Stop the scene, zoom on the first White, then the second | trim + set |
| Other music in the ending, then the same music muffled | cut + set, or replace |
| Too long: the Pink part as one flow, a shorter ending | remove + move, and often new voice takes |
| Accuse them before being voted out | move or add, with new voice takes |
| Keep the banner whole; no teleport frame (older Shorts) | trim |
| Several options to choose from by ear (came up four times) | left out for now: maybe an app feature later |
| Say it disappointed, not sad; not a shout | **no function: a new recording** |

## 3. What changed from the starting shape
- **Measured facts are in a second file.** They are 181 KB; the edit is 73 KB. An agent changing a caption should not read 700
  moments of footage.
- **Times hang on words, not only on items:** `line_04.say(four Engineers).start - 0.05`. 4 of the starts are plain
  seconds; nearly everything else hangs on something.
- **Loudness is said against the voice:** `voice - 14.3`. Music was once set about 9 dB too loud because the file's own
  level was not counted. The engine does that sum.
- **Parts lie on their shot.** A sticker moves and ends with its shot. A name is stuck to its character, so it cannot be
  left behind.
- **Decisions can be locked:** the music carries the owner's own words, and a call that changes it is refused.

## 4. What did NOT fit
**The format cannot say it**
1. **Options to choose from.** Left out on purpose (the owner, 2026-12-16): maybe a feature of the app later, not part of the
   language. Nothing in the language depends on it.
2. **How the voice acts.** "Disappointed, not sad" is a new recording. The file holds only a note on how a take was made.
3. **Building blocks.** A shapeshift is 3 to 5 separate parts, written out 3 times. A watch with its number is 2 parts,
   written 5 times. There is no "shapeshift from Banana to White" in one line.
4. **Following a moving player.** A tag sits on one spot of the footage. It works here only because those shots are nearly
   still. The analysis does not say where on the screen a player is.
5. **Taste rules:** white words only, at most two reactions, graphics at the top, no dings. They belong in the skill that
   agents read; the checker does not know them.

**It fits, but with a catch**
6. **The 1 FPS analysis is a map, not a ruler.** All 1,009 seconds fit (as 705 moments and 7 meeting markers). But banners
   change within tenths of a second, so exact cut points and crop areas still had to be found by looking closely. The
   list of players and roles at the top of the analysis was not brought over.
7. **Word times are sometimes estimates.** The machine missed some words, among them "Send" and "cyan". The checker lists
   the 6 lines where something hangs on such a word.
8. **Footage stretches to fit the words.** A longer sentence silently slows the picture. So every answer must say the new speed.
9. **The game's own sound:** the old script switched it on by itself when footage ran near real speed. Here it is
   written on 6 shots by hand and will not switch itself off.
10. **Looks are names.** "Drained" or "red edges" say what, not exactly how. The engine has to copy the old code to match.
11. **The file is not smaller than the old code** (73 KB against 78 KB of Python). Tokens are saved only because agents
    call functions and read small answers. That saving is not measured yet.

## 5. What was checked, and what was not
- All 91 shots start within 0.003 s of the original; all 31 sounds, the 5 Light clips and the video's length match too.
- The checker says VALID, and catches all 29 deliberate mistakes.
- The checker cannot tell if a sticker covers a face or a word leaves the screen.
- Nothing in "Among us (2)" was changed (every file outside the frame folders was compared before and after).

## 6. The engine (2026-12-16)
The engine (folder `engine`, Python) turns a project file into a finished video. Tested on the Short:
- **Same video:** 172.57 s, 5,177 pictures, sound in sync, same final loudness (-16 LUFS), and within about 1 dB of the
  posted one in every half second. About 50 moments were looked at side by side: they match. It took about 5 minutes.
- **Different, small:** some blurred backgrounds behind cards show another part of the screen; a cut can fall one picture
  earlier; the colours of stickers and characters are now exactly those of their files (the old way shifted them a little).
- **The functions can make it alone:** the whole Short was made again from an empty project with calls only. The engine timed
  the words itself: 20 words not heard, against 35 in the old timing. Half of all things start within 0.02 s of before, the furthest 0.47 s.
- **Fixed on the way:** one chat line was too wide in the hand-written file. The format got three new fields for characters cut from
  a sheet: which drawing (`piece_at`), where it stands (`anchor` as a spot), how tall it is (`tall`).
- **Since the evening of 2026-12-16 also built:** changing an existing video (section 8), sound at another speed, bringing in the 1 FPS
  analysis. Not built: making the voice itself (it is made with the owner's own tool, as before). What it cannot do, it says before it starts.

## 7. The app (2026-12-16)
Double-click `Open the app.cmd`: a window of its own, with the preview on the left and Claude Code on the right. It
ends by itself about a minute after the window is closed. Dropping a `project.json` on the file opens that video.
- **The preview** plays straight from the project file; nothing is rendered. Under it lies the whole video as one strip: drag the white line
  to any moment. No rows and no editing tools: the owner did not want a CapCut-like timeline (2026-12-16, evening; the first version had one).
- **Pointing:** click a thing in the picture, or draw a box around a part of it. The piece goes to Claude with the next message, together with the
  moment, the word being said and the exact names of the things inside. Without a mark, the moment alone goes along. Up to six marks a message.
- **Every animation is its own thing:** "In the picture now" lists the stickers, words, cut-outs, scenes and effects of the moment, and how each
  is animated. Only the game footage itself is baked in. Claude's recipes for animating are in the skill (`PATTERNS.md`).
- **Claude's changes are seen at once:** the picture follows after 0.4 s (before: 5 s), the sound after 2 s (before: 9 s). What changed lights up.
- **The panel is the real Claude Code** of this PC: the owner's sign-in, plan and model. It starts in `D:\Claude\Among us (2)`, so it has
  the rules, the notes and the skill `game-timeline` from there, may read all of `D:\Claude`, and gets four tools of the app: `edit`, `look`,
  `videos`, `export`. The skill `video-editor` (in `.claude/skills/`) teaches it the way from a recording to a finished video.
- **Choosing the folder (2026-12-17):** the button with the folder, above the conversation. The choice stays until it is changed, also after closing the app. Claude takes the
  rules and skills of the chosen folder; `video-editor` comes along everywhere, because the app adds its own folder. Each folder has its own conversation
  about a video, and it comes back with the folder. Outside the app, "Among us (2)" does not have `video-editor`, and the tools exist only in the app.
- **Like Claude itself (2026-12-17, evening):** the model menu shows every model with its version, the older ones under "More models", and the effort. The list
  comes from Claude Code, so a new model appears by itself. Changing it holds at once, in the middle of a conversation too. Under the message box: how
  full the conversation is (context window) and how much of the plan is used (5 hours, week); a click shows the details.
- **Files for Claude:** the + button, dropping them on the window, or pasting a picture. A file chosen with + stays where it is; a dropped or pasted one is copied into
  the video's folder `files/`. Claude sees pictures at once, may read the given files without asking, and can put them in the video.
- **Subagents (2026-12-17, night):** each one has its own line while it works: its name, its model, what it does right now, how long. Opened: all its steps, what it
  was told, its report, and a button to stop it. "Stop all" stands above them, and a line above the message box says how many work or wait for an answer. The app stays
  awake while they work, also when its window is closed, and asks before another video or a new chat would stop them. A question from a subagent says
  who asks; "Always in this chat" also answers the same question of the others.
- **Steps of Claude** are one line that can be opened. Stop sits where Send is. The line between the preview and the conversation can be dragged.
- **Opening twice** used to start two apps on one address; now the second click only opens a window of the first. A new version replaces an old one that has no window.
- **Questions:** changing the video needs no question (it can be undone). Other new steps become a card: Allow, Always in this
  chat, No. "Always" ends with the conversation; nothing is written to the settings.
- **Closed to others:** only this PC, and only the window that the app opened itself, gets an answer.
- **Built as:** `engine/app.py` (the server), `engine/chat.py` (Claude Code), `engine/tools.py` (its tools; any agent that speaks MCP can use
  them), `engine/preview.py`, and the page in TypeScript (`preview/`). Nothing was installed.

## 8. The functions that change a video (2026-12-16)
remove, cut, trim, pause (a break in the telling, right here), move, set, replace, find, undo, redo, and take_over (the looks and files of another video). Cards: `format/FUNCTIONS.md`.
- **Cut is exact:** of the Short's 91 shots, 76 can be cut in their middle; the halves look and sound as before (one in nine of those was
  compared picture by picture, with the whole sound). The other 15 are refused, with the reason.
- **Undo** goes back up to 300 changes, also after the app was closed.

## 9. What was tested in the app, and what was not
- Claude Haiku (the cheapest) was told "make this sticker a bit bigger, and give the sentence after it a longer pause": right, in 17 s.
- Pointing, with Haiku: a box around the watch and its words, "let it drop in from above and bounce, then shake a little on the word nine": right, 25 s.
  Two clicks (words, and the red edges), "the first should say 9 minutes, take the second away": right, 6 s. No mark, "a short break right here": right, but by a
  detour; it showed a mistake in `cut`, now mended, and led to the function `pause` (tested on all 44 voice lines).
- Haiku built a new 15 s video from nothing (three finished takes, the recording, its analysis) in about 1.5 minutes. It worked, but the editing was
  weak: one picture for 8 s, the last second black. The pace of the owner's Short (a shot every 2 s) was then added to the skill; not tried again since.
- The preview against the engine, at 87 moments of a video with cuts: 0.7 of 255 apart on average, 1.4 at worst. 30 pictures a second, no stops.
- The folder choice, with Haiku in two test folders: the right rules and skills in each, the conversation kept on coming back and after a restart.
- Uploads: a 300 MB file in about 1 s; a broken-off one leaves nothing behind; without the key nothing gets in. Haiku read a picture and a text file that were dropped
  on the window, and put the picture in a video. Models from Opus 5.5 down to Haiku 4.5 were switched while the conversation went on.
- Subagents: 8 at once (4 Sonnet watchers, 4 Haiku place-followers, as in the skill `game-timeline`, on small test files): seen live, one stopped, all stopped, four file
  questions answered with one click, the window reloaded in between. Not tried with a real recording.
- **Not tested:** a whole new Short from a raw recording (the analysis, the script, the voice). How anything sounds. It does not open on the phone.
- **Memory:** every engine process used to reserve over 1 GB that it never used, and making a file ran seven of them. Now it does not, and the number of
  helpers follows the free memory.
- A look changed in `engine/draw.py` must also be changed in `preview/player.ts`; `preview.check([seconds])` in the page compares the two.
