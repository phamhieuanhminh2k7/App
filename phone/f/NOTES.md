# F: the owner's four places
Profile, the assistant (its tab carries its name), Notifications (with the count), Projects. Deciding happens only in
Notifications: the newest decision stands open with its buttons, the others are rows that open in place. An answered
one keeps its place, quiet, with what was chosen, until the screen is left. Projects are folders; a folder holds 9:16 tiles.
- Default theme: dark, as in E: the phone is mostly for looking at video. Light is in Profile (and `?theme=light`).
- "Not yet" asks "What should change?" and sends the words as a note to the agent that made the thing (`note`). The API
  has no "not yet", so after a reload the approval waits again.
- News (the voice limit, a video that is ready) does not count on the tab: nothing is asked.
- At most three waiting rows show; the rest lie behind "2 more waiting".
- Added beyond the brief: the video full screen (`#watch/v3`), "Start" on a new video, a banner when something arrives.
Weak
- Notifications hold about 75 to 95 words, above the 60 asked: every row names its agent, video and time.
- The made-up notifications were shortened by hand (`SHORT` in `app.js`). Real ones show their own title and two lines;
  agents should write short titles.
- Tiles and previews are flat colour (one per project): the demo has no pictures. An unknown project gets grey.
- Unpairing alone, and the field for the PC's address, are not on Profile.
Not checked
- A real phone, its keyboard, iOS Safari, a real video file, the live door on the PC.
For pictures: `?demo=signed` + a hash (`#lock`, `#notifications/i1`, `#text/i1`, `#assistant`, `#folder/mc`, `#new/mc`,
`#video/v2`, `#agent/v2/b5`, `#profile`), `&news=1` for the banner. `single.html` is `index.html` with the css, `api.js`
and the js pasted in: build it again after a change.
