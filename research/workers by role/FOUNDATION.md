# The foundation: how a video is written down, watched and fixed (24 December 2026)

## In plain words (for you)
1. You are right that it is fragile. The "editing language" only fits one sort of video: footage with stickers and words.
2. It cannot draw a shape. In the last animation the agents faked roads and bodies out of empty text boxes.
3. There are now 9 different ways of writing a video down. Only 1 of them can be watched inside the PC app.
4. The other 8 make a finished film file at once. On the PC the preview stays empty, with nothing to click.
5. Clicking a thing today does NOT find the agent that made it. Your message goes to whatever box is selected.
6. With no box selected, a different Claude edits the video itself, and the agent that made it learns nothing.
7. Today's preview is good where it works: no render, it plays live. But two separate programs draw it and the final.
8. Option A: one drawing program in the page, each role keeps its own file, a click knows the file. Large.
9. Option B: patch today's language (add shapes and "who made this"). Medium. The other 8 ways stay outside.
10. Option C: agents write drawing code that plays live. Looks best, breaks most with cheap agents. Large.
11. Option D: keep everything and re-render only the changed piece, small. Least work, but still rendering.
12. I would choose A, starting with ONE kind of video, so you can judge it before the rest is moved.
13. First, whatever you choose: make a click reach the right agent, and play finished films in the PC page (small).
14. Not sure: whether Haiku can keep such files right (never tested in the app). My day counts are guesses.

---

Everything below is from reading the code and the reports. Nothing was run or rendered.

## 1. What the "editing language" really is

**The file.** `projects/<video>/project.json`, plus `measured.json` (facts about each media file, word seconds).
It holds: canvas and zones; folders and resources (files); styles; markers; six tracks (picture, over picture, over
frame, voice, music, sounds) with items on them. Item kinds: clip, scene, cutout, image, text, box, fill, voice,
music, sound. Items carry `changes`, `effects`, `enter`/`exit`, `camera`/`view`. Times are seconds or ties such as
`line_04.say(vent).start + 0.2` (`engine/changes.py:14-19`). The shape is `format/project.schema.json` (519 lines,
37 definitions); the calls are explained in `format/FUNCTIONS.md` (273 lines).

**The commands.** An agent never writes the file. It sends a list of calls to the tool `edit`: new, take_over,
bring_in, style, mark, end, add, show, remove, cut, trim, pause, move, set, replace, find, animate, undo, redo
(`engine/edit.py:14`). All calls happen or none (`edit.py:204-205`). Every change is kept for undo with who made it.

**The preview.** Nothing is rendered. `engine/plan.py` works out every time and turns each word and picture into a
small image; `engine/preview.py` takes the needed footage frames out as JPEG files and mixes the whole sound into one
file; the page (`preview/player.ts`) draws each frame on a canvas. Measured earlier (`REPORT.md:183`): 30 pictures a
second, 0.7 of 255 away from the final drawing on average. The skill says a change shows in half a second
(`video-editor/SKILL.md:17`); I found no measured wait for first opening a video.

**The final file.** `engine/render.py` draws every frame again with a second program (`engine/draw.py`, Python) on up
to 6 helpers and pipes them into ffmpeg. It takes minutes; I found no measured time.

## 2. How many ways of writing a video down exist now

| # | Written as | Used by | Watched in the PC page | Click a thing |
|---|---|---|---|---|
| 1 | `project.json` (the editing language) | Among Us, the agents' animation | live, no render | yes |
| 2 | `video.js`, drawing code | 2D explainer | no | no |
| 3 | `film.json` | map story | no | no |
| 4 | `score.json` | words on screen | no | no |
| 5 | `story.json` (drawn by Python) | data story | no | no |
| 6 | shot functions that become game commands | Minecraft | no | no |
| 7 | one order file, filmed from a real web page | screen tutorial | no | no |
| 8 | cut plan and edit plan | raw footage kinds, the pack | no | no |
| 9 | a list of passages | cut from a long talk | no | no |

Where they do not fit: 2-9 do not put items into `project.json` (the talk-cut and Minecraft projects on disk have 0
items). Their film is an mp4 kept as a resource. The phone app can play such a film (`engine/phone_app.py:621-634`);
I found no video player in the PC page. So an `edit` call, a click, undo and a drawn box do not work for them.
(The run's own `flow/<thing>/vN.json` files are handovers between agents, not a tenth video format.) The code of
several kinds also still lives under `research/kinds by skill/`, and `engine/` loads it from there.

## 3. What is fragile

| Fault | Where it shows |
|---|---|
| No shapes, lines or paths. Drawings are faked with blank text in coloured boxes. | `projects/animation_by_the_agents/project.json`: 234 of 277 parts are text with only spaces; styles `road`, `mark` |
| Two drawing programs that must be kept the same by hand (594 and 553 lines). | `preview/player.ts:1-3` |
| The format allows things the engine cannot draw; a list of refusals is kept by hand. | `engine/draw.py:103` (`cannot`) |
| Any agent with the edit tool may change any item, also another agent's. Only items the owner locked are protected. | `engine/flow_work.py:392-397`, `engine/edit.py:218-222` |
| Who made which item is recorded, but only for the agents' own log. The page never gets it. | `flow_work.py:409-416` (`touched`), `engine/flow.py:199-205` (not sent) |
| One wrong call throws away the whole list. Safe, but a cheap model pays for the whole list again. | `engine/edit.py:204-205` |
| The editing skill names folders of the first PC. | `.claude/skills/video-editor/SKILL.md:21`, `:55-58` |
| In the code kinds, a word that is said twice silently means the first one. | `explainer-2d/SKILL.md` section 4; `animation 2d/FAILURES.md` 6 |
| Broken numbers in drawing code drew nothing, with no error (repaired in that kit). | `FAILURES.md` 16 |
| A remark reached every worker because of one word in it (repaired with a `pieces` field). | `FAILURES.md` 22 |

**What cannot be said:** a shape, a path, a walk along a route (only through `animate`, with Among Us art), a chart,
a character with parts, a rule such as "nobody walks here", or anything two roles each know half of.

**What an agent has to learn:** the time ties, ten item kinds, how ties move other things, which effects work on
which kind, the track and scene rules, what `locked` means.

**What a cheap model gets wrong.** I found no test of Haiku with the `edit` calls. What is measured comes from the
code kinds, with fresh agents (their `REPORT.md` files):
- Writing one data file with a tool that refuses broken work: Haiku usable 2 of 2 (words on screen), 2 of 2 (data
  story), 2 of 3 (map story: one good but dull, one usable after refusals, one failed). Screen tutorial: usable,
  clearly behind Sonnet.
- Writing free drawing code (explainer): first try poor; the second, with two new checks, usable but plainer, with
  green leaf cells inside a corn kernel.

This suggests: cheap roles should write small data files with hard checks, not code. It is a small sample.

## 4. How a click finds its agent today, and where that breaks

1. A click on the picture picks the item under the mouse and puts a chip in the message box with its id and second
   (`preview/marks.ts:51,96`). A drawn box adds two pictures.
2. On send, `preview/app.ts:135` asks `video.noted`. The target is **the box selected in the workflow**, not the
   clicked item (`preview/video.ts:63-64, 78-83`).
3. The item's id survives only as words, "label (id)". The crop picture and the item's description are dropped.
4. If nothing is selected, the message goes to the side chat, a separate Claude with the edit tool. It changes the
   video itself; the agent that made it learns nothing, and no rule is kept.
5. A click on the timeline, with no film thing selected, picks "the newest change" by where boxes stand in the
   workflow drawing, not by what is at that second (`video.ts:74-76`).
6. For a crew, one helper is chosen only if the words name it ("Shot 3"); else all helpers work again.
7. For ways 2-9 there is nothing to click.

## 5. Four options

In every option, first do two small things (1 to 2 days together, a guess):
- send `touched` to the page, so a click writes the note to the agent that made that item, whatever is selected;
- play finished mp4 films in the PC page, with notes by second and by drawn box.

### A. One drawing program in the page; one data file per role
- **Written as:** a folder per video: a shared sheet (sizes, colours, names, seconds), then one small file per role,
  each a list of rows with ids. Example: `map` (where one may go), `cast` (looks), `moves`, `camera`, `words`.
  Times are ties to spoken words, as today (the best part of the current language; keep it). Shapes, paths and groups
  are real things. A joiner (code) turns the files into "what is seen at second t" and finds where two files disagree.
- **Preview:** one JavaScript program draws it in the page. Footage comes as today's extracted frames, sound as
  today's mix. A changed row shows at once. The final file is the SAME program in a hidden Chrome.
- **Click:** every drawn thing carries the files and rows it came from. A walking figure comes from several, so the
  page offers two or three chips: "its look" (Cast), "where it walks" (Moves), "when" (Timing). If you just write,
  the Sonnet manager picks the role from your words and the chips.
- **Group of agents:** one job (say the crew simulation) owns the folder; the click names job, role and row.
- **Fix:** the named role changes its rows. Code sees which rows changed and which roles read them; only those look,
  only at those rows. The final render could redo only the changed seconds and join them (extra work).
- **Kept:** the run engine (notes, gates, versions, sending back), chat and chips, box drawing, voice, word seconds,
  sound mix, the frame reader, the timeline, the explainer kit's drawing functions, the idea of undo.
- **Thrown away, in the end:** `draw.py`, most of `render.py` and `plan.py`, the `edit` calls, the editing skill,
  formats 2-5.
- **Size:** large, 10 to 15 days; the first kind working in about 5 (guess).
- **Cannot:** draw Minecraft or a real web page live (those stay film pieces, with words and marks live on top);
  draw what nobody has built a shape or a movement for; repeat old Among Us videos exactly without re-checking.

### B. Keep today's language and patch it
- **Written as:** `project.json`, plus shapes and paths, plus an owner (agent and role) on every item, and a rule that
  an agent changes only its own items.
- **Preview:** as today. **Click:** the owner field. **Fix:** as today, plus "who reads what changed".
- **Kept:** almost everything. **Thrown away:** little.
- **Size:** medium, 4 to 6 days (guess).
- **Cannot:** give each role its own file (one big file, shared ids); end the two drawing programs (every new shape is
  written twice); take in ways 2-9 without a translator for each.

### C. Agents write drawing code, played live in the page
- **Written as:** JavaScript, one file per role, on the explainer kit.
- **Preview:** the page runs the code in a closed frame that cannot reach the app or its key. **Click:** each drawn
  thing registers its box and file. **Fix:** the role edits its function; only that is drawn again.
- **Kept:** run engine, chat, the explainer kit and its checks. **Thrown away:** the editing language, `draw.py`.
- **Size:** large, 8 to 12 days (guess).
- **Cannot:** be trusted with Haiku (where Haiku was weakest); keep one role's error from breaking the picture
  without more work; be judged well by reading the code alone. Agent code running in your app is a safety risk.

### D. Keep every way; render only the changed piece, small
- **Written as:** as today, nine ways. Each tool also writes a list "this box, these seconds, this role".
- **Preview:** a half-size mp4 per shot; only changed shots are made again, joined and played in the page.
- **Click:** from the list each tool writes. **Fix:** the role edits; its shots are rendered again.
- **Kept:** everything. **Thrown away:** nothing.
- **Size:** small to medium, 3 to 5 days (guess; each way needs its own list).
- **Cannot:** show anything without rendering. Each change costs seconds to minutes on your brother's PC (one
  explainer film: 2 minutes alone, 24 with four side by side, `FAILURES.md` 17). The nine ways stay.

## 6. Side by side

| | A: one program, a file per role | B: patch today's | C: code played live | D: render changed pieces |
|---|---|---|---|---|
| Watch without render | yes | yes, way 1 only | yes | no, small renders |
| Kinds covered | drawn and footage, over time | footage and stickers | drawn kinds | all |
| Click finds the role | from file and row | from an owner field | from registered boxes | from lists |
| Cheap agents (Haiku) | best chance, small data | middling | worst | as today |
| A fix remakes | changed rows | changed items | changed functions | changed shots |
| Preview equals final | same program | two programs | same program | same files, smaller |
| Size (guess) | large, 10-15 days | medium, 4-6 | large, 8-12 | small-medium, 3-5 |
| What you lose | the old editor, in the end | little | the editor | nothing |

## 7. What I would choose, and why
**A, one kind first.** Your idea of roles that each keep one file IS this format: who owns a thing is then a fact of
the file, not a guess, and a click, a fix and "what else must look" all follow from it. It ends the two drawing
programs. It keeps cheap agents on small data with hard checks, which is where the tests with Haiku held.

Order: (1) the two small things; (2) the Among Us simulation in A, with its roles, nothing else moved; (3) you watch
it and click it; (4) only then decide whether footage videos move too. Old videos keep the old editor until then.

## 8. What I am not sure about
- Whether Haiku keeps several role files consistent. Not tested yet; the role tests now being run should answer
  first, and their file shapes should decide A's format, not the other way round.
- Whether a data format stays rich enough. Animations may look best where code is free. A may need a small "custom
  drawing" role on Sonnet, shut in as in C.
- Footage-heavy videos in one browser program: speed of the final filming is not measured.
- All day counts. None rests on a measurement.
- I did not watch the preview running; its speed is from `REPORT.md`, not from today.
