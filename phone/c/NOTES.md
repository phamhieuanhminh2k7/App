# Direction C: the workflow upright

The desktop's graph turned to stand on its end: one line down the page, the agents as the desktop's boxes, the things
they give as pills between them, the wire lit as far as the work has come. What an agent wants from the user hangs on
the line right below it (a gate has its diamond) and is answered there. The strip of one piece per agent says the same in 5 px.

Files: `line.js` (the drawing), `app.js` (screens and hands), `style.css`. `?demo=signed`, `?theme=light`.
Addresses: `#home #inbox #new #account #video/v2 #video/v2/i2` (jumps to that spot) `#agent/v2/b7 #read/v1/m2 #preview/v2`.

## Weak
- The data gives agents in an order, not what each reads, so the line is one row: agents that work side by side stand
  below each other, and a reviewer sending work back is not drawn.
- A long workflow with two open questions is about three screens high; the button "2 wait" goes from one to the next.
- With nothing filmed the preview is an empty black frame, and its play control only moves the time.
- A note can be written to a tool (code, no model), because the API takes it; whether a tool can use it is not known.
- "Scan" on the pairing screen is drawn and switched off.

## In the data
- A project says 7 agents where its videos hold 9 or 4; both are shown as given.
- There is no expected number of credits per agent, so only the video has its bar.
- `new_video` gives no `needs` back, so files chosen on the new page are sent without saying which material they are.
- An approved material keeps `state: "approval"`; the page goes by the inbox item instead.
- `uploads` of the state is not drawn; the page shows the files it sends itself.

## Not checked
- A real phone, iOS Safari, a real keyboard over the fields, safe areas, touch scrolling. Only headless Chrome, 390 x 844 and 360 x 740.
- The live mode against the PC, and the preview with a real video file.
- The strip that tells of a new inbox item: the demo never brings one.
