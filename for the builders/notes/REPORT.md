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
- **The start page (2026-12-18):** the app opens with all videos as cards (cover, length, when it was changed); the editor only appears when a video is opened or a new
  one is started (short, full upright or wide). Rename, copy, show in folder, move to the recycle bin of Windows. Settings: dark, light or like Windows, five colours, text size, the
  folder for finished videos, and what Claude may do by itself (below).
- **The finished video** goes where the owner wants: the button asks for the name and the folder, and remembers the folder. Never over a file that is there. On request also
  a copy under 30 MB for the phone.
- **Full screen** (button or F), with the controls fading out while it plays; a volume control for the preview only.
- **Less usage (2026-12-18):** see section 10. A long chat that has rested goes on from short notes; "Shorten it now" in the context menu does it on request.
  Under each answer stands how much of the 5-hour limit it took.
- **The limit:** the numbers fall to 0 at the reset time by themselves, and move while Claude works. If the limit stops Claude in the middle of a job, it goes on by itself a minute
  after the reset (if that is less than 6 hours away and the app is open); the PC is kept awake meanwhile. Both can be switched off.
- **Notes while watching:** the button Note (or N) stops at the moment and takes a few words; Enter plays on. All notes go to Claude in one message, which is cheaper than one by one.
- **What YouTube covers:** a button shows roughly where the title and the buttons of a Short lie. Only a guide, with rounded numbers; never in the video.
- **Earlier versions** (the clock beside Undo) lists every change with the owner's words that led to it; a click goes back, or forward again. **Earlier chats** (the clock
  beside New chat) keeps every chat that was left. **The camera** saves the moment as a picture in full size, for a thumbnail.
- **Beginning with a recording:** the window for a new video lists the recordings of the folder; the first message to Claude is then written already.
- **Stopping a job that takes too much** (Settings): off, or at 15, 30 or 50% of the 5-hour limit. Every 10% is said in the chat in any case.
- **The page History** tells each day in plain words: what was asked, what Claude did, how much of the limit it took, what went wrong.
- **The diary:** everything that happens in the chats is written to `logs/<day>.jsonl` (only on this PC). History reads it; `python tools/what_happened.py` tells it in more detail, with its worth.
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
- 2026-12-18: a reached limit was played with a stand-in for Claude Code (the real one was not driven into the limit): it went on by itself, and the numbers fell to 0.
  A finished file in a chosen folder, with a strange name; the phone copy (28.8 MB, 720 x 1280); rename, copy, recycle bin, wrong names refused; dark and light.
- 2026-12-18: two reviews of the code (14 mistakes found and mended) and two agents that used a copy of the app like the owner would, with clicks and keys (about 25 requests and
  buttons that were wrong or unclear; the wrong ones are mended). After Undo or another version, Claude is now told that the video is not as it remembers.
- **Not tested:** the Windows message when Claude is done, with the real window. Before: a whole new Short from a raw recording (the analysis, the script, the voice). How anything sounds. It does not open on the phone.
- **Memory:** every engine process used to reserve over 1 GB that it never used, and making a file ran seven of them. Now it does not, and the number of
  helpers follows the free memory.
- A look changed in `engine/draw.py` must also be changed in `preview/player.ts`; `preview.check([seconds])` in the page compares the two.

## 10. What costs usage, measured (2026-12-18)
Read from Claude Code's own record of the owner's chats, with the prices of December 2026. One whole 5-hour limit of the Max plan was worth about $50, so $0.50 is about 1%.

| What | Worth | Part of a 5-hour limit |
|---|---|---|
| "2 small things" in the app, in a chat that was 480,000 to 545,000 tokens long (with the new script lines and voice) | $3.9 | about 8% |
| "continue" after 83 minutes of rest: the whole chat (532,000 tokens) was taken in again | $9.0 | about 18% by price; the owner saw 20% |
| The same chat started from notes instead (9,800 tokens), two small changes included | about $1.2 | 3% |
| Two small changes on "I Solved It", new chat, in the app | $0.64 | 1.3%; 34 seconds |
| The same two changes on the same video, plain Claude Code with the Python files (it must make the whole video again to see it) | $2.24 | 4.5%; about 10 minutes |
| A whole video in the app, from the recording to the preview ("If I'm Wrong") | $14.3, and $1.9 for 8 subagents | about 32% |
| Only building that video in the app, Fable 5.2 (from "I approve" to the preview, with the voice; in a chat that was 250,000 to 470,000 tokens long) | $8.4 | about 17% |
| Building it again from the same script and the same takes, Opus 5.5, in a new chat | $3.6 | 6 to 7%; 17 minutes |
| A whole video the Python way (14 and 15 December) | $31.5 and $50 | 60 to 100% |

- So the app itself is not what costs more. Two things were: one chat that grew without end, and a rest of more than an hour. Claude Code keeps a chat ready for one hour; after that
  everything is taken in again at the dearest price. The same happened in the Python chats (once 726,000 tokens, $11.6).
- All chats of the PC share one limit. Between 20:20 and 01:20 that night: the Among Us chat 40%, the chat that built this app 29%, the Chinese channel 18%, Minecraft 13%.
- What changed: notes instead of the whole chat after a rest or with another model (`engine/memory.py`); smaller pictures from `look`; habits in the skill ("Keep it cheap").
- The Opus test was not only cheaper because of the model: it also had a new chat, smaller pictures and the new habits, and the voice was there already. In 28 moments side by side it looks as
  complete as Fable's (but it has fewer things: 92 picture parts and 18 sounds, against 109 and 29 in Fable's first version); whether it tells the story as well is for the owner to judge.
- Fable costs twice as much as Opus 5.5, four times as much as Sonnet 5.5.

## 11. The crew: cheap agents that build together (2026-12-18)
The owner asked for subagents that are mostly Haiku or Sonnet, with checkers, reviewers and one final reviewer, and for the work to be handed on by what depends on what.
- **How it is built.** A flow (`crew/flows/*.json`) says who needs whose work; each agent is one small file (`crew/agents/*.md`: its model, its tools, what it is told). The app
  itself runs the flow (`engine/crew.py`): no model is paid for handing work around. Each agent is a small Claude Code of its own that gets only what its job needs (its lines, its
  part of the plan, the notes of those seconds), not the chat, the skills or the owner's files, and only the tools of its job. What needs no thinking is code: laying out the voice,
  the music and the title, measuring, setting the speed of footage right, making the pictures the checkers look at.
- **Build the video** (`build_video`): Lay it out (code) -> Plan (director, Opus; left out when there is a plan) -> Shots (one builder for each part of the story, in parallel) -> Check
  (one Haiku checker for each part, sends mistakes back to its builder once) -> Sounds (Haiku) and Measure (code) -> Final review (Opus: sees every shot, sends mistakes back at most
  twice, writes the feedback). A builder that cannot do its part is replaced once by the next stronger model.
- **Write the script** (`write_script`): Read the game (code) -> Write (Opus) -> Hook (Haiku) -> Facts (Sonnet) -> Final review (Opus) -> shows it and stops. The owner approves every script.
- **Analyze the recording** (`analyze`): from the raw recording to its state file. Prepare (code: one frame a second, the owner's own tools for sounds and room names, meetings found
  by their timer on screen, the game cut into parts) -> for each part a Watcher (Sonnet: what happens) and a Place follower (Haiku: where, who is near) -> a Haiku checker for each part,
  back to its watcher once -> one Opus reviewer who sees close pictures of only the key moments (banners, votes, ejections, the seconds before a body) -> code builds the state file with
  the owner's `game_state.py` and saves it in the work folder. Agents have no tools: they get pictures and answer in text.
  On the game of 2026-12-17 (6 min) against the state file Fable made: 46 of 48 story facts right (players, what happened to each, the four meetings, who called, who was alive, the
  end), place right in 25 of 30 sampled seconds, who is near exactly right in 17 of 30. $0.97 and about 5 minutes, against about $7.8 the old way ($5.9 main chat, $1.9 subagents).
  A review of this part found that a wrong work folder could have had its notes deleted: now the crew only works in a folder that is new, empty or its own, and deletes only what it made itself; Stop ends its tools at once. After those repairs: $0.55, the same 46 of 48. It missed one death time: Pink's melting body in the hall, the very moment the owner's video stands on; Fable found that one by looking itself. Tested on one game only.
- **Prepare the voice** (`prepare_voice`): after the script is approved. Read the script (code) -> Voice writer (Sonnet: the voice file in the form of the last video's) -> Voice
  checker (Haiku: every word once, nothing added) -> saved as `script/2 - voice.md`, and it stops: the voice itself is a paid service that needs the owner's yes. Three test runs: all
  570 words right and in order, $0.07 to $0.12, under a minute. It cut the script into 34 to 37 blocks where the owner's own file has 41.
- **Do my notes** (`apply_notes`): small, clear changes on a finished video. Sort the notes (code: each note goes to the part of the video it speaks about) -> Fixer (Haiku, one for
  each part that has notes; picture and sound) -> Note checker (Haiku: was each note really done; sends back once). In the chat box the send button has a choice: Claude, or the crew.
  Three notes, one about sound: 30 seconds, $0.014. Two small changes in the main chat with Fable: $0.64 in a new chat, $3.9 in a very long one.
- **In the app:** the page Crew (the flow as a graph, each agent's model, instructions and last cost, all changeable), a live card in the chat and a big live view (who works, who waits,
  what was found, what it costs, Stop, Do it again). Claude starts a crew with its tool `crew`; a mentioned agent (@Checker) gets one job. The skill `crew-builder` makes new agents and
  flows from the chat; `python tools/crew_check.py` checks them and draws them.
- **Mentions** are chips inside the sentence now: @ opens the list (things in the picture, this moment, shots, voice lines, sounds, crew, recordings, files); a click in the video or the
  key N puts a chip at the cursor. Several in one message. Only a dragged box sends pictures; a clicked thing sends its exact name, which costs almost nothing.

Measured on "If I'm Wrong, Eject Me" (164 s, 42 lines), always the same script, takes and plan. $0.50 is about 1% of a 5-hour limit of the Max plan.

| Who builds | Worth | Time | Shots |
|---|---|---|---|
| Fable 5.2 alone, in the chat (the owner's version 1) | about $7.5 | not measured | 109 picture parts |
| Opus 5.5 alone, in a new chat | $3.56 | 17 min | 92 |
| Crew, Sonnet builders | $1.44 (other runs: $1.60 to $2.99 before an engine fault was found) | 4 min | 85 |
| Crew, Haiku builders | $0.49 | 8 min | 95 |
| Crew, Haiku builders, and the director makes the plan too | $0.84 | 9 min | 88 |
| Script crew (not the video): writer, hook, facts, review | $0.75 | 2.5 min | - |
| Analysis crew (6-minute game): watchers, place followers, checkers, reviewer | $0.97 (old way about $7.8) | 5 min | - |
| Voice file crew: writer and checker | $0.07 to $0.12 | under 1 min | - |
| Do my notes: 3 small changes, checked | $0.014 | 30 s | - |

- Nine Haiku checkers together cost about 1 cent; the Opus final reviewer about 22 cents. Most of the rest is the builders.
- The crew found a fault of the engine: removing the first shot set the next one to second 0 at once, also when new shots for the beginning came in the same call. So the builder
  of the opening could never finish when another part was done first. Mended in `engine/changes.py` and `engine/edit.py`.
- Judged on 40 moments side by side: both crew videos tell the story with the right chat lines, cards and banners. They have fewer made-up scenes than Fable's, and some frames sit
  less well. Whether they are good enough is the owner's call: both were made into files (`cache/crew videos/`).
- Two reviews of the crew's code (10 faults, mended) and three rounds of an agent using it like the owner (about 40 things, the wrong ones mended): a lone checker's card said "no
  problems" while it had found some; Claude wrote agent files by hand into the wrong folder (now the app's tool writes and checks them); a stopped crew could have gone on changing
  a video; a stopped run can now go on and builds only what is missing.
- A whole Short with crews only, added up: analysis $0.97 + script $0.75 + voice file $0.10 + build $0.50 = about $2.3 (under 5% of a 5-hour limit), not counting the main chat's own
  turns that start them. The same with Fable in the main chat was measured at about $16 (analysis and script $5.9 + $1.9, voice files $0.9, build $7.5).
- Not tested: a recording no crew has seen before; a whole new video made with the crews from start to end in one go.

## 12. Can a cheaper model do it with clearer instructions? (2026-12-18)
An experiment on "I Solved It. They Voted Me Out.": 6 effects (flash and shake, sticker drop with bounce, whip pan, punch-in, freeze frame with label, numbers on a moment), 87 runs,
each on a fresh copy, scored 0 to 10: half by code (timing, values, nothing else changed), half by a blind judge who saw frames without knowing model or level. Instructions in five
levels, each holding the one before: L0 two sentences; L1 the functions; L2 one recipe per kind of effect; L3 exact numbers and a fixed way of working; L4 a whole worked example.

| Model | L0 | L1 | L2 | L3 | L4 |
|---|---|---|---|---|---|
| Haiku | 5.7, $0.025 | 6.7, $0.004 | 7.8, $0.003 | 8.0, $0.003 | 8.2, $0.004 |
| Sonnet | 5.2, $0.113 | 7.3, $0.058 | 6.8, $0.051 | 8.2, $0.052 | 8.2, $0.070 |
| Opus (3 tasks only) | 6.7, $0.207 | - | 8.3, $0.101 | - | 8.0, $0.129 |

- Yes: with one page of recipes Haiku reached Opus (8.2 against 8.3 on Opus's three tasks) at about a thirty-fifth of the cost.
- More instructions stop helping after the recipes (L2) for Haiku and Opus, after the fixed way of working (L3) for Sonnet. The worked examples (L4) never beat L3 and made Sonnet a third dearer.
- Too few instructions cost the most: at L0 the agents guess (Haiku about 20 refused calls a run, six times the cost).
- Hard whatever the instructions: aiming at the right player, where a label goes, the freeze frame. Those need eyes on the result, not more words.
- The engine cannot do: glitch, motion blur, mask or iris wipes, push or slide between shots, smooth speed ramps, typewriter or count-up text, 3D flips, colour grading.
- Weak points of the test: one run in most cells, differences under 1 point are noise, shakes and whip pans are hard to judge from stills, Opus did 3 of the 6 tasks.
- From it: `crew/effects.md` (the recipes that earned their place) and the agent Animator (Haiku). Everything else: `cache/experiment/` (report, every run, the five texts, pictures).

## 13. Any video, not only the owner's Shorts (2026-12-18, afternoon)
The owner: the app and their own videos are two projects that support each other; work should be handed out from the script and the editing notes, to whoever does it well at the
point where more instructions stop helping; kinds of video need different branches; fixed instructions per resource and effect, variable ones written for cheaper agents, in layers.
- **New editing functions** (language, checker, engine, preview, skills): transitions between shots as `enter` on the later shot (dissolve, push, slide, whip, zoom, wipe, iris, mask),
  speed ramps (`ramp`), text that comes by letters, words or counting (`reveal`, also with a voice line), effects vignette, glitch, grade, motion_blur, a card flip (`turn`), eases in,
  out, back, bounce, elastic. Preview against engine at 58 moments: 0.2 to 0.9 of 255. A video without any voice works (seconds and markers). Example: `cache/fxtest/new effects.mp4`.
- **Plans** (`engine/crew.py`, tool `crew` with `plan` and `check_plan`, skill `crew-director`): the main Claude writes parts with a branch (text, footage, mix, title, whole), timed beats
  and a terse brief; code makes the jobs, what each waits for (a transition waits for both neighbours, sound for all pictures) and who does it, from `crew/capability.json` (which model at
  which amount of instructions reached the level where more stopped helping; `tools/crew_calibrate.py` measures a new kind). Fixed instructions come from cards in `crew/library/` and
  the recipes of `crew/effects.md`, put together by code. Variable instructions can go down in layers (each tier widens the brief for the one below); each layer's text is kept.
- **A promise check by code:** every effect and every quoted text the script names is looked up in the video as it really is; what is missing or doubled goes back to its builder once,
  what is still missing stands in the report. Notes to the crew know what is on screen at their second, and what "this caption" or "the last cut" means.
- **Measured** on two made-up videos of about 25 s (A text animation, B footage with transitions), Opus standing in for the flagship, one run each (differences under 1 point are noise):

| How | Flagship, A / B | Crew, A / B | Score of 10, A / B |
|---|---|---|---|
| The flagship does it all | $0.16 / $0.24 | - | 7.1 / 8.0 |
| It writes full instructions for Haiku | $0.053 / $0.073 | $0.28 / $0.15 | 7.1 / 8.0 |
| Terse brief, a Sonnet layer, Haiku | $0.038 / $0.035 | $0.25 / $0.51 | 7.3 / 7.8 |
| Terse brief, Opus and Sonnet layers, Haiku | $0.038 / - | $0.47 / - | 7.7 / - |
| Terse brief straight to Haiku, library only | $0.038 / $0.035 | $0.12 / $0.15 | 6.7 / 7.6 |

- Saving flagship tokens: terse briefs only (full instructions cost it 3 to 3.5 times as much and asked for things the engine cannot do); the library carries the fixed part (without
  its recipes Haiku made 2 of 4 transitions, with them 4 of 4); code does the graph, the choice of model and the checks. Layers cost 2.5 cents (Sonnet) to 8 cents (Opus) a job with no
  gain in score that the test could show; their one clear effect was fewer overlapping words. So they are off unless asked for. The Opus final review costs more than all Haiku workers.
- A test as the owner (one chat message for a 20 s reel with six named effects): first 16 Haiku jobs, 43 s, $0.02, but the whip was faked, the typed title was 12 texts, a note
  changed the wrong caption, and Claude had switched the final review off. After the repairs, two runs: all six effects there and right, $0.09 and about a minute each.
- Two code reviews (22 faults, mended). Not good yet: captions of different parts get different sizes; "go on" after stopping a plan run is not there; one run per measurement.
- The costs are what Claude Code itself reports for each agent; they were not checked against a bill.

## 14. Formats, round 2: a better judge, the price-quality curve, a style learnt from another channel (2026-12-18, evening)
The owner: the first videos of a kind are made by the flagship with his notes, then copied at once by cheaper agents, a different one per job; the aim is to know where the price can
fall a lot, where a lower price means lower quality, and where that is acceptable. Agents judge first, the owner later; the app never says "I can't": what it is unsure of becomes a
try-out with one question.
- **A judge that compares** (`tools/format_pair.py`, skill `video-judge`): two videos of the same input as files, 2 frames a second at 180 px, every judge in both orders, the input
  given (what happens, the joke), faults per second, the beats each leaves out. Checked on itself with copies spoiled on purpose:

| Check | Sonnet | Opus | Haiku |
|---|---|---|---|
| flagship against round 1's crew video (twice) | flagship, flagship | flagship | flagship, then flips |
| words cut off at the edge / caption covered | caught / caught | - | caught / flips |
| a key beat cut out | flips | caught | - |
| identical copy | tie | - | - |
| without the input given | tie, flips | - | flips |

  Cost of a pair (21 s): Sonnet $0.09, Opus $0.18, Haiku $0.005; the same pair again a quarter. 1 frame a second is too few (verdicts flip). Rule: settled only when every judge says
  the same in both orders; Sonnet first, Opus whenever the verdict decides something (Sonnet prefers the shorter video and misses story beats); Haiku is not a judge; splits, ties
  between variants, sound and the first 3 videos of a new workflow version go to the owner.
- **The curve on meme_short** (clip 3 and a new moment "meme 4"; the edit list by Opus, $0.10-0.11, is inside every price; flagship $1.3 and $2.4):

| Step | Price a video | Clip 3: Sonnet / Opus | Meme 4: Sonnet |
|---|---|---|---|
| S0 one pass (Haiku aims, code sends the calls) | $0.12 | flagship / flagship | flagship |
| S1 + Haiku checker that sees the result, faults back once | $0.14 | split / flagship | not judged |
| S2 + Sonnet checker | $0.18 | flagship / - | not judged |
| S3 Sonnet aims + Sonnet checker | $0.51 | split / flagship | run broke |
| S4 + Opus final review with one repair round | $0.75 | flagship / flagship | stopped (cap) |
| S5 the flagship's OWN edit list, Haiku aims, code | $0.01 | flagship / flagship | flagship |

  No step reached the flagship: 0 wins, 0 ties. What differs, as the judges wrote it: cut-outs cropped or dimmed, small chat text, the reveal or Victory dark or missing. S5 shows the
  gap is in the build (cut-out boxes, layout, dimming) and not in the edit list or in eyes added afterwards; the flagship gets it right because it looks at each result and corrects in
  its chat. Per job: sending the fixed calls comes down to code at the same quality (new: the plan field `calls`, $0.03 to $0.01 a video); the edit list stays with Opus; aiming
  does not come down - not to Haiku, and Sonnet plus checkers plus an Opus review at $0.75 still lose. For this format today: the flagship, or the owner accepts a clearly weaker video
  at a tenth of the price.
- **Fixed from round 1:** the judge (above); a job handed down on replay alone is marked unconfirmed until a whole video is pair-judged (`formats.unconfirmed`, `formats.confirm`);
  a still frame no longer gets sound (its calls were refused); code sends exact calls instead of paying Haiku to pass them on.
- **A style learnt from another channel, the whole journey** (format `pov_meme`, from the reader's YASB style; `tools/format_pov.py`): Opus in the app's chat made two examples from
  the owner's recordings (35 s and 28 s; game band on black, POV bubble, one chat card at a time with flash, zoom punch and hit, Light reactions, typed ejection text, Victory, a last
  card as the punchline), one owner note each (cards too small, eject text typed in; eject over the map, Game Complete instead of Victory). Diary estimate: $3.6 and $6.5 (the second
  in the same long chat; fresh chats for the later ones cost $2.3 and $2.1). Taken apart by code into beats (game, card, react, votes, eject, victory); code builds every call from the
  beats. Replay: the beats writer Haiku/Sonnet/Opus 9.3/9.0/8.8 and 7.4/8.9/10 of 10 on shape only (unconfirmed); aiming the cards: code (the bottom chat slot) 4.8/4.5, Sonnet
  4.9/4.0 at $0.12-0.20, Haiku 0 (boxes elsewhere). One further moment ("trust me") made by the workflow: Opus beats $0.09 + code, against the flagship's $2.3: Sonnet both orders
  prefers the flagship (the crew's cards showed wrong or empty lines: code's bottom slot); "like the channel" (frames of a real YASB video as reference): split, 4.5 and 4.5 of 10;
  what both lack: the channel's rounded pill with emoji, a watermark, meme pictures, voices, faster cuts. The second moment ("the Judge has spoken", a defeat) has a flagship video
  but no crew video: the cap was reached.
- **Material the owner would have to give** (`format.json` `material_missing`): the channel's meme pictures (anime screams, a streamer with headphones, L), voices that read the
  chat (no text-to-speech: paid), a watermark of his own. Used instead: the Light clips and his "what"/"dang it" reactions.
- **Try-outs and the waiting list:** `formats/<name>/queue.json` (contract in `formats/README.md`, for the page agent) with `formats.ask` and `formats.answer`; `tools/format_tryout.py`.
  The finding "pointing stickers" became two versions of the votes stretch, with and without the red arrow, in 30 s and two short renders, no model: one question waits in the list.
  The answer makes it sure (a rule with its source) or removes it. Three items wait: the try-out, the "trust me" pair, the material question; meme_short has the S4 pair.
- **The runner** (`engine/crew.py`): plan fields `calls` (exact calls per job, sent by code; a job with `who: "code"` pays no model; refused calls go to the job's model to mend),
  `promise: false` (plan or part), `check_by` and `review_by` (the checker's and reviewer's models); the promise check sees repeats and an `enter` on things other than shots.
- **Spend:** about $22.7 against the cap of $22 (flagship chats by the diary $17.0, of which $6.5 one long chat; agents $5.8). Stopped there: meme 4 S3/S4, the second pov crew run.
- **Not verified:** one run per cell; the beats replay scores only the shape; the Sonnet checker with re-aiming in `format_pov.py run` was written but never run; nobody listened to
  any sound; meme 4's S1 and S2 were made but not judged; the costs are what Claude Code reports, not a bill.

## 15. Formats, round 3: code finds, agents choose (2026-12-18, night)
Round 2 left one narrow gap: the crew put the wrong or an empty chat line on a card, or cut a line off. The flagship gets it right by looking
again and again. So the job is FINDING THE RIGHT THING ON SCREEN AT THE RIGHT SECOND, not taste.
- **`find`** (`engine/find.py`; tool `find` on the app's "editor" server, done in `engine/tools.py`, no change to app.py): Windows' own OCR
  (on this PC, nothing leaves it; pip package `winrt`, about 350 KB, no model) reads every text on a frame as lines and blocks with their
  words and boxes; image processing finds the plain strips and cards they sit in; over a stretch it says when each text first appears and how
  long it stays. "Where and when is 'O YELLOW' between 0 and 10 s" is one call: second, box, the box of only those words. At one second it gives
  the numbered blocks and a picture with the numbers drawn on, for an agent to choose one. 0.2-0.3 s a frame; a 47 s stretch every 0.5 s in 27 s.
  On rendered text (the captions of two crew videos) it found 22 of 22 at their seconds. `find.cut` turns a found line into the box a format cuts (whole strip, card = avatar + words, or only the words) and moves the hold second to
  when the line is readable and not sliding.
- **Aiming the 36 accepted cut-outs** (pov_meme 23 cards, meme_short 13; right = the card's words whole in the box and no other message half
  in it, checked by code and by eye on a sheet of all crops; the flagship's own boxes score 35 of 36):

| Who aims | Right | Overlap with the flagship's box | Price a card |
|---|---|---|---|
| code, the fixed slot (round 2) | 15 of 36 | 0.36-0.47 | $0 |
| Haiku guesses a box on a gridded frame, looks again up to 3 times | 3 of 36 | 0.05 | $0.001 |
| Sonnet the same | 33 of 36 | 0.56-0.68 | $0.015-0.018 |
| Opus the same | 28 of 29 | 0.63-0.69 | $0.02-0.025 |
| `find`, Haiku chooses a numbered block | 34 of 36 | 0.48-0.64 | $0.0005 |
| `find`, Sonnet chooses | 34 of 36 | 0.73-0.88 | $0.01 |
| **`find` alone + the format's rule (the words come from the edit list)** | **36 of 36** | **0.80-0.88** | **$0** |

  Models are poor at pixel boxes and good at choosing; when the words are known no model is needed at all.
- **Whole videos, pair-judged** (Sonnet and Opus, both orders, input given; "split" = a judge changes its mind with the order):

| Format, moment | Setup | Price a video | Sonnet | Opus | What still differs |
|---|---|---|---|---|---|
| pov_meme "trust me" (flagship $2.3) | round 2: code's slot | $0.09 | flagship | - | wrong or empty cards |
| | **`find`** (Opus beats, code builds) | **$0.09** | split (twice) | **crew, both orders** | beat order ("Lie" after the win), the ending |
| | Opus aims only, looks and corrects | $0.33 | split | crew, both orders | the same |
| | Sonnet aims only, looks and corrects | $0.28 | flagship | split | |
| pov_meme "the Judge has spoken" (flagship $2.1) | **`find`** | **$0.07** | split | split | crew tighter; flagship keeps more lines |
| meme_short clip 3 (flagship $1.3) | round 2, best of 6 setups | $0.12-0.75 | flagship | flagship | |
| | `find` cut-outs + Haiku camera | $0.12 | flagship | flagship | Haiku's crops, white flashes |
| | **`find` cut-outs + camera by rule, no aimer** | **$0.11** | flagship | split | cropped opening and Victory, a repeated O YELLOW |
| meme_short meme 4 (flagship $2.4) | `find` cut-outs + Haiku camera | $0.11 | flagship | flagship | |
| | **`find` + rule, no aimer** | **$0.11** | split | split | edit-list order of the confession, small chat |

- **What this means:** no setup is a settled tie (that needs every judge the same in both orders). But pov_meme no longer loses: with `find`
  the crew's video at $0.07-0.09 is preferred by Opus in both orders on one moment and splits both judges on the other, against $2.1-2.3 for
  the flagship. A strong model on the aim job alone (Opus, $0.33) bought nothing over `find` at $0. meme_short moved from "loses everywhere"
  to "split" once the camera also came from a rule; what is left there is the edit list (order, length) and framing, not finding things.
  Both pairs of each format wait for the owner in `queue.json` (pov_meme q4, q5; meme_short q2, q3).
- **Found on the way:** meme_short's cut-outs were laid as parts of their shot, and the shot's dim darkens its parts (engine/draw.py), so the
  crew's cut-outs and reveal were dark in every round-2 video; the flagship's lie above the shot. Code now lays found cut-outs on
  `over_picture`. And a hold second written by a model is often a second off (the chat slides in and scrolls): `find.cut` moves it.
- **Workflows:** pov_meme v3 (aim = `find`, confirmed by the whole-video pair: Opus prefers the crew), meme_short v6 (`find: "all"`: cut-outs
  found, camera by rule, no aimer; pairs split, marked unconfirmed for the owner). Skill workflow-builder 6d: give the cheap agent better hands
  (found candidates) before a stronger model; read the flagship's session for what it used its eyes for.
- **Spend:** $5.60 of the $12 cap (aim tests $2.17, 11 pairs $3.2, runs $0.25). Files: `cache/formats-test/find/` (aim.json, scripts,
  logs), `formats/*/judge/r3_*.json`, runs `formats/pov_meme/runs/1218_183021`, `1218_183307`, `1218_184237`, `1218_184500`,
  `formats/meme_short/runs/1218_185818`, `1218_185859`.
- **Not verified:** one run per cell; the "right" check uses the same OCR as `find` (the sheet of all 36 crops was checked by eye);
  OCR misses short or outlined words now and then (the strip is read a second time alone, larger, which fixed the two misses); only
  Among Us chat, ejection text and the app's own rendered captions were tried (22 of 22 captions of two crew videos found at their
  seconds; the made-up gentest material holds pictures without words, nothing for `find`); nobody listened to the sound.

## 16. Skills: the app creates them itself (2026-12-18, late night)
The owner: what was a "format" is now a SKILL to him, kept as ONE file he chooses when editing; creating one must be a function of
the APP, not a script an agent writes. Until now every new kind of video needed its own Python (`tools/format_pov.py`, `format_fact.py`).
- **A skill is data in one file**, `skills/<Name>.skill` (contract `skills/README.md`, written first for the page agent): style
  (sure/unsure), inputs typed for a form, material (have / missing, `skills.give`), jobs with who and `proven`, PIECES (the fixed look
  as templates of the app's edit calls with slots), BEAT kinds (what the writer fills), FIND rules (which words to look for, which box
  to cut), checks, judge rule, learnt rules, prices, the path (learn / first videos / build / trial / automated) with ONE next step,
  30 versions. No Python, no video: examples are named by path with a fingerprint. A small expression language (`skills/LANGUAGE.md`)
  fills the slots; it can do nothing but compute values.
- **One runner** (`tools/skill_run.py`): the writer the skill names writes the beats; code checks them (one retry), finds things on
  screen, expands the pieces and sends the calls through the crew runner as a plan of exact calls (`who: "code"`); render; check by code;
  pair judge when a flagship video of the same input exists, otherwise the first 3 videos go to the owner as "watch" items.
- **One creator** (`engine/skills.py`, `tools/skill_create.py`): plan and cost first, nothing paid until `go`; then gather, take apart
  (Opus once), test by code (each example rebuilt from its own beats, offline, against the accepted project; differences and any
  position the writer would have to guess go back to Opus, at most twice), who writes the beats (Opus, Sonnet, Haiku again on the
  examples), save. Live state in `formats/<name>/create.json`; stop and resume keep finished steps.

| Proof | How made | Cost to create | Time | Result |
|---|---|---|---|---|
| A. POV memes anew (`pov_yasb.skill`), from the 2 pov_meme examples + the YASB style already read | creator alone | $4.39 spent, of it about $2.2 wasted on reruns while I fixed the creator; a clean run about $1.9 | about 12 min clean | examples rebuilt 9.8 and 9.8 of 10; find 16 of 25 boxes right |
| B. Text explainer (`text_explainer.skill`), from the 2 fact_explainer examples | creator alone | $1.46 (clean about $1.1) | about 6 min | rebuilt 10 and 10; Haiku writes the beats as well as Opus (9.99 vs 10), $0.002 a video |
| C1. From finished videos only (`yasb_learning.skill`, the YASB style reused) | temporary skill | $0.07 | 28 s | stage "first videos": the flagship follows it in fresh chats |
| C2. From words only (`calm_story_rules.skill`) | rules by code | $0 | 1 s | 5 sure rules for the chat's Claude |

- **A, the pairs** (Sonnet and Opus, both orders, input given):

| Moment | Skill against | Sonnet | Opus | Hand-written script (round 3) against the flagship |
|---|---|---|---|---|
| "trust me" | flagship ($2.3) | split | **skill, both orders** | split / crew both orders |
| "the Judge has spoken" | flagship ($2.1) | split | split | split / split |
| "trust me" | hand-written script | split | split | |
| "the Judge has spoken" | hand-written script | split | split | |

  The general way is no worse than the hand-written script: the same verdicts against the flagship, and no judge can tell the two apart
  in both orders. A video costs about $0.20 (the skill's writer is Opus WITH a contact sheet of the clip; the hand-written one sent no
  pictures, $0.09). Three pairs wait for the owner.
- **B**: on the onions input Opus prefers the skill's video to the flagship's in both orders, Sonnet splits; on a new input (yawns) it
  built cleanly for $0.004 and waits as a "watch" item.
- **D, one note "from now on"** ("the POV bubble bigger, the punchline card at least 2 s"): $0.14, 26 s, version 4 -> 5, `pov_yasb.skill`
  re-saved, examples still rebuild 9.8/9.8. It changed the card piece, the writer and a check; the style sits in the frame, which the
  learn step could not touch then, so it re-sent the style from the last card (works, untidy; the learn step now may change the frame).
- **Where the general way falls short:** Opus first made crops a named slot the writer would guess (the round-2 mistake): the creator now
  catches positions the writer would guess and sends them back. `find` with Opus's own rule found 16 of 25 accepted boxes (round 3's
  hand-made rule 36 of 36): the misses are lines typed in the owner's box and cards cut "card" where the flagship cut the strip. The
  replay of the writer scores shape only (Opus 7.1, Sonnet 6.4, Haiku 6.0 of 10). The pov skill names no "sounds" input: its sound files
  must be given with the clip (the hand-written script took them from the clip's folder). The crew runner adds a text and a sound job
  to every part; the runner now gives them a harmless exact call so no model invents captions (it did once).
- **Bugs found and fixed on the way:** a `new` call in the frame; `take_over` from an example's project (a skill must work without
  its examples); region names vs boxes; a slot called `from` (a word of Python) and one called `num` (a function); `gives` written
  either way round; a run judged although its build had failed (now skipped). Each first cost a paid rerun.
- **Kept working:** formats pov_meme, meme_short, fact_explainer and their scripts are unchanged; `pov_yasb.skill` and
  `text_explainer.skill` are the skill files for the first and the third kind. Crew agents now run with auto-memory off.
- **Spend:** $8.60 of the $15 cap (creating $5.96, runs $0.41, 6 pairs $2.14, one note $0.14).
- **Not verified:** one run per cell; no human has judged any pair; nothing listened to; the reader crew path for NEW finished videos
  (`--video <file>`) was wired but not run (only the style already read was reused); `skills.give` and stop/resume were tried only by code.

## 17. Sound: voices, music, effects, resources, credits (2026-12-18/19, night)
Rule: nothing heard is made by Claude or by code. Voices come only from the voice service (Google's stock voices), music and effects
only from real files (given or fetched). Cutting, fading, volume, speed, ducking and mixing are editing.
- **Built**: `engine/credits.py` (1000 credits = $1, a rate per model/service), `engine/resources.py` (per skill
  `skills/<name> resources/` and per video `<video>/resources/`, index, allowance: storage MB, source option, credits per video,
  checked before every download and paid call, ledger, plain questions into the waiting list), `engine/finder.py` + agent
  `crew/agents/finder.md` (Openverse, Wikimedia Commons, Internet Archive; YouTube by yt-dlp only when the option is "free to
  download"; real type checked by content; cut, measured, pictures described by a model, sounds marked "not listened to"),
  `engine/voice.py` (service interface, Google, hash cache, plain states daily_limit/no_network/no_key/refused/over, word times),
  the voice writer in general form (`voice_writer.md`, `voice_checker.md`; the word check is code), `duck` in the language,
  `engine/skill_sound.py` + steps in `tools/skill_run.py`, the sound check in `engine/sound.py`, `reader.hearing` and
  `reader.sound_findings`, tools `fetch` and `voice` (engine/tools.py). Free checks: `tools/test_sound.py` (56).
- **A** (text explainer, narrator Charon, a CC BY 4.0 music bed from Wikimedia Commons, 24.8 MB): -14.1 LUFS, peak -0.94 dB,
  0 clipped, voice 25.1 dB over the music while speaking, 42 of 44 words heard back (YAWN: and 5 not), 138.7 words a minute.
  The 12 beats moved to their words (e.g. SPREAD 1.2 -> 1.06 s, "Did you yawn yet?" 21.5 -> 18.71 s).
- **B** (POV meme, "trust me"): 11 chat lines by Puck, Fenrir and Leda; 3 hits and 5 reaction clips fetched from YouTube (4.2 MB):
  -14.1 LUFS, peak -1.0 dB, 0 clipped, 19 of 22 words heard back, 9 of 17 effects within 4 hundredths of the nearest cut (10 after
  one repair round). The voices were made once in the first try and not paid again.
- **C/D**: refused for storage, for the source option (twice: "only what I give"; a clip needs "free to download"), and over the
  credits per video; the daily limit and no network by a stand-in: 6 ledger lines, 4 questions. All in: about 19 credits of
  models and voices, 804 voice characters, 29 MB downloaded.
- **Found**: `cache/gentest/make_material.py` makes `whoosh.wav` from pink noise (anoisesrc): sound made by code; not extended.
  Openverse allows 10 searches a day without an account (used up on the first evening). The first B try showed two faults the
  check caught (all voices refused for overlapping, then hits measured at their start instead of their peak); both fixed.

## 18. The pages of sound, resources and credits (2026-12-19)
Every price on a page is in credits (1,000 = $1 for now; `preview/credits.ts` on the page, `formats_ui.dwords` on the server, and every text sent to a window passes `nomoney_deep`). "Create a skill" asks the allowance (storage, source, credits a video) before the plan; a skill's page has the tabs Resources, Voice and Log; the waiting list knows "listen" and "over the allowance" (Allow this once, Change the allowance); Settings says what a credit is and keeps only the path of the voice key.
Free smoke test of the pages (no model, nothing paid, about a minute): run `node tools/test_pages.mjs [port]` from `D:\Claude\App`.
It starts a test copy on its own port with its own state and skills folder (under `cache\test_pages\`), drives the pages in headless Chrome, checks for dollar signs and console errors, and removes what it started.

## 19. The simple app: a skill is one workflow (2026-12-20, evening)
The owner: the app was confusing and the work was split into small cheap subagents; each step he named is ONE agent, all on Opus 5.5 to
start, each with its own skill text that he builds with that agent one-to-one; branches like git; nothing but what makes a video.
- **The file** (`skills/<Name>.skill`, `engine/skills.py`, `skills/README.md`): agents (model, effort, skill text, place on the grid), links,
  branches (only what differs from main; "up to main" writes it in with one history line), history; signed by this PC.
- **A run** (`engine/workflow.py`): one agent per box, in the order of the links, through the crew engine. Code steps are the agents' tools:
  the script's code check (back to the same writer once), the voice service and word times, laying the slots and cut-outs, captions, music
  and sounds by rule, the fit check. The owner's stops (script approved? side footage? make the voice?) are asked in the workflow's chat.
  What is in the folder already is used. One box can run alone on a folder (`only`). Removed: copies per part, the hook critic, fact checker,
  side checker, voice checker, Sonnet inside the sticker step (the effects agent now picks among the pieces code finds).
- **The chats** (`engine/skill_chat.py`): the workflow's chat (tool `workflow`); one agent's chat on its own model with its own skill text,
  tools `my_skill` (only its own text, on the page's branch), `run_my_step`, `look`.
- **Removed**: formats, the skill creator, learn, first videos, build, trial, proofs, drafts, the waiting list, try-outs, the video reader,
  the old flows and their agents, the Crew page's routes. Kept unreachable: the plan machinery in `engine/crew.py`.
- **Proven**: `tools/test_skills.py` (55 free checks, stand-in agents); a free dry run of every code step on video 05's material with
  stand-in agents; two smoke chats ($0.24). **Not done, as the owner said:** no whole video with real agents, no model comparisons. What
  the earlier tests showed per job: `MODEL NOTES.md`.
