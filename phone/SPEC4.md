# The phone app, fourth round (2026-12-23)

Read `SPEC.md` (the app, the data, the colours), `SPEC2.md` (the easy feeling) and `SPEC3.md` (the owner's layout of
four buttons: Profile, the assistant under its name, Notifications, Projects; that layout STAYS). This page says what
changes. Look at the sheets beside this file: `d_sheet1.png`, `d_sheet2.png`, `e_sheet1.png`, `e_sheet2.png` (the
feeling he wants), `a_sheet1.png`, `b_sheet1.png`, `c_sheet1.png` (the first round, "too professional" alone, but now
wanted as an ingredient), `f_sheet1.png`, `f_sheet2.png`, `g_sheet1.png`, `g_sheet2.png` (the last round, too simple).

## His words on the last round
"I could want you to use the feeling that the two previous design bring me [D and E] ... It feels more like Claude.
It feels more like convenient. It's just about interaction. It's about how you design the block, how you design each
block. And another thing is that it needs to look complicated where it is complicated. I'm not saying that it's gonna
be very complicated ... For example, the file. I look at the ... project page, and it just looked hard to interact. I
wanted to look like how it is in the computer ... You got the skill like a big photo, and when you click on the big
photo, there are smaller photo inside it ... You're gonna to combine a little bit of the first and second design you
made ... I don't want it to look too simple but not too professional as well. Bring the convenient feeling, yeah,
without making it feel too simple. And also design in dark mode too. I don't like light mode."

## What that means here
- **Dark only.** No light theme, no theme switch.
- **Each block is designed like D and E's blocks**: a calm card with a clear title, its one main action in clay, the
  rest quiet; sheets that rise; things that settle after an answer; the Claude-like talk. That is the "convenient".
- **Where the thing is complicated, show it** (the ingredient from round one). Concretely:
  - A video's page is where the work lives: the preview, then the agents as real rows with what round one had: a
    state dot and word, the share as a thin bar, the one line of what it is doing now, crews marked in teal, tools
    plain; a thin strip of all agents' states at the top (as in `a_sheet1.png`); credits used against expected in one
    line; what waits for the user in this video as blocks answerable in place. Touching an agent opens its talk/note
    sheet with the reach (this video / this kind / always).
  - Notifications: blocks like E's cards but more of them visible: the waiting ones each show their choices or their
    Approve / Not yet directly (as in `b_sheet1.png`, but with D/E's larger type and fewer words), which agent and
    which video, and the one line of what a wrong yes costs. News is one quiet line. Filter chips: Waiting / All.
  - The assistant's talk as in D, with its state line.
- **Projects like on the computer.** Look at how the desktop's home shows projects and videos (`preview/list.ts`,
  `preview/style.css`, `design/index.html`) and carry that structure over: each skill is a BIG picture tile (a cover
  made from its newest video's frame, the skill's name, how many videos, how many wait, a thin strip of what is
  working); touching it opens the skill, where its videos are SMALLER picture tiles in a grid (three to a row or two,
  your call), each with its title, state dot and word, a thin progress line while working, a badge if something
  waits; "New video" there. It must look easy to touch: whole tile is the target, clear pressed state.
  The made-up data has no pictures: draw quiet stand-in frames as inline SVG (simple blocky scenes, different per
  video, tinted per project) so tiles read as pictures, not as flat colour. They are stand-ins for real frames, not
  decoration; keep them plain and do not imitate any existing game's characters or art.
- Not too simple, not too professional: a screen may now hold up to about 110 words where the thing is complicated
  (a video, notifications), and should stay under about 60 elsewhere.

## What you leave
As before: `index.html`, `single.html` (self-contained, starts at sign in, no query string needed, hash names never
`settings`/`sidebar`/`customize`/`upgrade`/`downloads`), `NOTES.md`, and `shots/` at 390 x 844: lock, signin, pair,
notifications, notification-answered, approve-text-open, assistant, assistant-sending-a-file, projects, skill (the
grid of videos), new-video, video (top), video-agents (scrolled), video-waiting-block, agent-sheet, preview-large,
profile. Also `sheet1.png` and `sheet2.png`: four screens side by side each (notifications, assistant, projects,
skill; then video, video-agents, agent-sheet, profile). Look at every picture; repair at least twice; compare with
the D/E sheets for the feeling and with the A sheet for the substance.
