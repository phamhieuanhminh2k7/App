# H: E's blocks, the first round's substance, projects as pictures
The four buttons stay. A project is a big picture (its newest video's frame, on a small pile when it holds more than one);
touching it opens to smaller pictures; touching one opens the video, where the work is shown in full.
Dark only. Amber = waits for you, clay = working and the main action, green = done, teal = a crew.
- Video: the strip of all agents, the preview, who does what now, credits (white mark = expected, end of the bar = ceiling),
  Stop / Go on / Start / Watch, what waits (answered in place), then every agent. Touch an agent: its talk and a note.
- One thing waiting in a video stands open; several are closed rows, and answering one opens the next.
- Answering: the other buttons fade, then the block shrinks where it is into one quiet line with the choice.
- The assistant's sign of working is a small strip lighting up piece by piece, like the strip of agents.
- "Watching 2 videos" can be touched: it shows them. "Not yet" asks what should change and sends it as a note.

Weak
- The pictures are drawn stand-ins (`scenes.js`), only for the six made-up videos; any other gets plain blocks. A real
  `preview.poster` replaces them; a project shows its `cover`.
- The made-up notifications are shortened by hand (`SHORT` in `app.js`); real ones show their own title and two lines.
- "Not yet, without a note" puts the approval aside under "Not yet" (`aside`); it can be opened and approved later.
- News takes two short lines, not one. No field for the PC's address, no bills, no materials list.

Not checked
- A real phone, its keyboard, iOS Safari. (The live door: `node tools/test_phone_page.mjs`, pictures in `shots-live/`.) Movement was not watched, only its
  end states were pictured.

For pictures: `?demo=signed` + `#lock`, `#notifications`, `#text/i1`, `#notyet/i1`, `#assistant`, `#watching`, `#projects`,
`#skill/mc`, `#new/mc`, `#video/v2`, `#agent/v2/b7`, `#watch/v3`, `#profile`; `&news=1` shows the banner.
`single.html` is `index.html` with the css, `../api.js`, `scenes.js` and `app.js` pasted in: `python tools/phone_single.py` after a change.
Live: videos whose project is gone from the PC are not shown under Projects. "Change something" asks which agent, because nobody
answers for the assistant yet; what it says to a message stays on this phone until the page is loaded again.
