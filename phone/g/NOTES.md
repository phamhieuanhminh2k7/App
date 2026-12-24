# G: the four places, led by the pictures of the videos

The owner's bar: Profile, Lead (the tab takes `state.lead.name`), Notifications with its count, Projects.
A video is found by its picture before its words: in the notifications, on the lock screen, in the talk, in the folders
and in "Which video is it for?". Deciding happens in a sheet over Notifications; a script can also be approved in its row.

- Default theme: light. The phone is used in daylight and between other things, and this app is mostly short text and
  small pictures; the quiet tints also separate the projects better on light. Dark is in Profile (or `?theme=dark`).
- The made-up frames: two flat tints per project, the edge at a height of its own per video. Real posters replace them.
- A number on a frame says how many decisions wait in that video.
- "Not yet" asks "What should change?" and sends it as a note to the agent that made the thing (reach: this video).
- News (nothing to press) goes under Earlier, even when the PC still calls it open.
- "Start" / "Go on" on a new or stopped video is an addition: without it a video with no question could not be started.

Weak
- Notifications shows about 80 words, the talk about 75, with seven items (the brief says 60): each row names its agent and its video.
- The seven made-up titles were shortened by hand (`SHORT` in `app.js`). Agents must write titles of about five words.
- The API has no "not yet": the item moves to Earlier on this phone only and waits again after a reload.
- The chosen file goes through the demo's timer; the talk's answers are the made-up ones.
- There is no field for the PC's address (live mode) and no unpair apart from signing out.

Not checked
- A real phone, its keyboard, iOS Safari, real posters and video files, the live door on the PC.

`single.html` is `index.html` with `app.css`, `../api.js` and `app.js` pasted in: make it again after a change.
For pictures: `?demo=signed`, `&theme=dark`, `&news=1` (the banner).
