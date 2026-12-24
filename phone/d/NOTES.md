# Design D: one conversation
- The whole app is one talk with the lead. Decisions, approvals, videos and files arrive in it; there is no other place to look.
- One thing at a time: only one decision stands open, the others wait as one-line rows; a pill above the field counts them and jumps there.
  The newest decision, or what you just sent, gets the screen to itself; the older talk lies above it.
- Tap the lead's name: what is being made now. "Not yet" on an approval asks in the field what should change.

Default: dark. The videos are the only bright thing then, and it is the desktop's look. Light works too (`?theme=light`).

Addresses: `#lock #signin #pair #talk #talk/day #card/<id> #read/<id> #working #watch/<video> #account`.
`?demo=signed` starts inside. Without it, after pairing, the newest question arrives after four seconds (`&still` turns that off).
"Light or dark" and "Lock screen" on the account page exist in the demo only. `?pc=http://...` joins a real PC.
`single.html` is index.html + app.css + app.js + api.js pasted together: build it again after a change.

Weak
- Two open things have no line in the talk's data, so they are not shown: the credit warning (i4) and the missing recording (i6).
  The lead must bring them as lines. A file for the missing recording does list that video first.
- "Not yet" is remembered on this screen only; after a reload the approval is open again. The data has no "not yet".
- "Another one" lists existing videos; a new video is asked for in words.
- In the demo the lead's "Done: Fill the frame." repeats the row above it, and it says "Got ..." before the file is sent (both from api.js).
- The share of a video is the average over its agents, not time.
- Sign in is by email only; the scan of a code is left out.

Not checked: a real phone, its keyboard and safe areas, a real PC behind it, a real video file. Movement was checked by its states, not by eye.
