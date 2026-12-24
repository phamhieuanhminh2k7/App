# Trial t1b: words-on-screen, "how compound habits work"
VERDICT: close to smooth. The code chain ran first time (3 min). The picture then needed hand repair of faults its checks passed.
CLOCK: 22:17:43 to 22:41 (about 5 min waiting for the render lock, 10 min lost to my own hung render).
MONEY: $0.1086 (--sum: sonnet $0.1005 = plan .025 + drawing .075; haiku $0.008). $0.063 a video minute without the drawing (skill: 0.09-0.19).
RESULT: habits.mp4 (32.1 s, 1080x1920, silent), stills4.png, habits sheet.png. First pass: stills_all.png. Rebuild: repair.py.

## I had to decide
- Leader: Sonnet. Skill: "A new or uneven one: Opus" (the test forbids Opus).
- No sheet for the carried-thing version. "a cheaper model leads: give it the sheet INSTEAD of this skill": both named sheets are for other catalogues. I added rules from the skill to flow.py's own plan prompt.
- Word times: "a take already made; word seconds with it". Nothing on a silent video. kin.estimate at 156 wpm = 2.6 w/s; length 32.1 s, not 30.
- Repairs code did not flag (skill only has "Code repairs..." and fix-note for a user's note): by hand, no model. All labels off, "full" and "high" places to "low", two "lift" acts off, screen 4 lines set.
- Added "first list them" to the carrier order ("put them in the job texts": flow.py had not).
- Copied flow.py, stage.py, kin.py, paints.py; opus to sonnet; paints path; lock names.

## Wrong or unclear lines
- "`words D carried/flow.py make NAME TIMES.json`": it calls "opus" whatever the leader rule says, needs stage.py, kin.py and paints.py from a third folder, and writes runs beside itself.
- "Code checks, every frame": flow.py's check has no test for the 55 px least size, 13% filled, unchanged 3 s, contrast. Printed labels were about 15 px high and passed.
- "the same word never twice on screen, over all words and labels drawn (also "37%" beside "37")": label "37x" lay across "thirty-seven times better" at the peak; check said twice: 0, word_on_thing: 0.
- "A name on a drawing never repeats a spoken word of that screen": flow.py asks for printed numbers and enforces nothing ("+1%", "+1/3", "3x", "37x"). "3x" also showed before "not three".
- "place, size and speed carry over by themselves": size is refitted to each place, so growth is lost. The ball of day 2 looks as big as the ball of a year; 1 to 1.35 cannot be seen.
- "a new carried thing about 21 cents once": here 7.5.
- Nothing warns that a script importing flow.py needs a __main__ guard: the render's workers re-ran my script and hung 10 min.

## Disagreements
- words skill "CONSISTENT ... once its sheet exists and videos were accepted" vs orchestrator: sheet, five accepted, Opus check.
- Its agents table (Screen cutter, Reader, Colour, Motion, Shapes, Picture timer...) and "Only an agent the plan names works": flow.py has only carrier, layout, one reviewer, and always runs them.
- "The pictures that act" (number alone first, dots, bar, count): flow.py can do none; acts are press/spring/hit/shake/strike/punch/split/lift/lean.
- orchestrator "The one plan form" vs flow.py's own form.
- "Drawer ... (skill `drawer`)": not in .claude/skills at 22:19; it was there by 22:40. It says JavaScript pieces with card, piececheck and Haiku look; flow.py draws Python with only a sweep.

## The result, honestly
- Good: one snowball the whole way, type big and clear, strikes on "friends", "three", "big", the peak has its own ground and reads, the chain of links closes it.
- Weak: true scale is not felt (see above); the person beside the giant is the only size cue, labelled "PERSON".
- The ball is often a plain white circle, unchanged for seconds (0-8 s): "1%" and rings cannot be seen.
- 15-18 s: ball and crossed circle tiny in a mostly empty screen, words squeezed narrow at the right.
- 23-26 s: the ball turns gold for no reason a viewer would know; the cutaway lingers into "So do not look".
- Links read as grey coins until the end; "break" is not acted. The hollow under the ball reaches the right edge at the end.
- Still flagged: the thing jumps at frames 901-903; "ONE" is heard while nothing changes there (frame 10).
- Nothing was watched moving: judged from stills and counts only.
