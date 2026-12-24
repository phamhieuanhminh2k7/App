# E: one thing at a time

The home holds ONE thing: the next decision the lead brought. Answer it and the next slides in ("2 of 3").
When nothing waits, the video being made fills the middle; when none is being made, the newest finished one.
The lead is the field at the bottom: touching it raises the talk over whatever is open. A swipe left shows the videos.

- Default theme: dark. The phone is mostly used to look at video, and the frames stand out on a dark ground. Light is
  in Account (and `?theme=light`).
- "Not yet" opens the talk with "What should change?"; the words go to the lead (`say`, with the video). The API has no
  "not yet", so the card is only put aside on this phone and comes back after a reload.
- In the talk only the newest open card is drawn whole; older ones are one row that leads to the home.
- A file asks "Which video is it for?" before it is sent, because `upload` needs the video.

Weak
- The three made-up cards were shortened by hand (`SHORT` in `app.js`). Real cards show their own title and two lines
  of text, the rest behind "More"; agents should write short titles.
- Only cards in the lead's lines count. The credit warning and the missing recording are in `inbox` but the lead has
  no line for them, so they do not appear.
- The frames are flat colour (one per project) with the title, since the demo has no pictures.
- `home-nothing-waits` says what is being made twice: the line under the frame and "Watching 2 videos".

Not checked
- A real phone, its keyboard, iOS Safari, a real video file, the live door on the PC (there is no field for its address).
- The banner in the demo comes when the lead answers while the talk is closed; `&news=1` forces one for the picture.

For pictures: `?demo=signed`, `&day=clear` (all answered), `&day=ready` (and nothing being made), `&news=1`.
