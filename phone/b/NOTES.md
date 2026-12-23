# Direction B: what waits for you

The app opens on one queue: what holds up running work comes first, and each block is answered where it stands.
Under it: news, the agents working now, what was answered. Four places: Queue, Videos, New, Account.
The PC's state, its limits and any file being sent are always in the top line.

## How it behaves
- Order: videos that run before videos that do not; then what truly holds agents, by how many wait behind it; then what
  goes on by itself (a question with a guess, a credit warning). "7 agents wait" is counted from the agents' states.
- An answer, an approval or a stop leaves after four seconds, with Undo; leaving the app sends it at once.
- A question's free answer goes as `answer {text}`. Any other note goes to the agent and the item stays open.
- Watching: a tap on an agent's name starts a note to it with the time in it ("At 0:12: ").
- Addresses: #queue, #queue/i1, #videos, #video/v2, #watch/v2, #agent/v2/b7, #new, #new/mc, #account.
  `?demo=signed` starts signed in and paired; `&theme=light` or `dark` forces a theme.

## Weak
- One block fills more than half a screen: with twenty waits the row of names on top is the only overview.
- The queue does not group two waits of one video, and nothing can be put off for later except by scrolling past.
- "About 7,800" for a new video is taken from another video of that project: the data has no figure per project.
- A new video cannot know which materials it needs: the data gives needs only on an existing video.
- The workflow shows as a list in order, not as the drawing with its branches.
- `state().uploads` is not drawn (its form is not in the contract): only files sent from this open page show progress.
- Closing the app stops an upload. Choosing the file again starts it from the beginning.
- In the demo a note does not make a new version, and "Set builder" keeps its old text after "Go on" (both in api.js).

## Not checked
- A real phone: the keyboard, the safe areas, the thumb, how it scrolls. Only Chrome on this PC, 390 x 844 and 360 x 740.
- The real PC behind it (`engine/phone_app.py`): only the demo, and an address where nobody answers.
- A real preview file: none exists in the demo.
