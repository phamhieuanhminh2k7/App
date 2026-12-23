# The phone app, second round: easy, not professional (2026-12-23)

Read `SPEC.md` first for what the app is, the data and the colours. THIS page replaces its "feeling" and its rules on
density. The first round (folders `a`, `b`, `c`: look at `a_sheet1.png`, `b_sheet1.png`, `c_sheet1.png` beside this
file) was refused by the owner:

"The design itself looks too dense. There are too many words in the space. And okay, I take my word back. Maybe making
it look easier, because no one wants to do a professional thing on a phone, right? Maybe give it limited functions to
make it feel convenient instead of professional." And the new idea: "there will be one agent that actually work with
me, like Claude Code ... I will just maybe message to it to tell it what to do, and then it will maybe send me
decisions to choose between several options, or to approve something or not." With notifications that the agent sent
you something, and movement like the Claude app has.

## What the phone does now (and nothing more)
1. Talk with ONE agent, the lead (`state.lead`: its name, what it does now, the lines of the talk). The user writes
   what he wants in plain words (`PhoneAPI.do("say", {text, file, video})`); the lead answers and brings what the
   agents on the PC need from him.
2. Decide: a line of the talk may carry `card` (an id in `state.inbox`): a question with a few choices (the guess
   marked), or an approval (yes / not yet, the text readable on demand). One tap answers
   (`PhoneAPI.do("answer"|"approve", ...)`). An answered card stays in the talk, quiet, showing what was chosen.
3. Send files to the PC from the talk (a real file input, `PhoneAPI.upload`), with calm progress.
4. Watch: a line may carry `video`: a 9:16 preview that can be opened large (no file in the demo: a frame
   placeholder), or, for a video still being made, its progress in ONE simple form (not a table of agents).
5. Notifications: draw the phone's lock screen with two notifications from the app (one decision, one "video ready"),
   as its own screen `#lock`, and an in-app banner when something new arrives while the app is open.
6. Sign in, pair with the PC (six digits), and a small account screen (credits left, the PC and whether it is on,
   sign out). Nothing else: no lists of agents, no materials, no credits tables, no projects screen, no filters.

## The feeling
- A person with a phone in one hand between other things. One thing per screen. Few words: a card's title is at most
  about 8 words and its body about 2 short lines (shorten the made-up text when you draw it; the full text opens on
  demand). Large, calm type (body 16-17 px, titles 20-28 px). Plenty of space. Thumb-size buttons (at least 48 px).
- Still the same product as the desktop: its colours and its clay accent (`SPEC.md`), thin lines, no decoration. Dark
  and light must both work; say in your notes which one you would make the default on a phone and why.
- Movement like a good chat app: the lead "working" shown by a small quiet animation; a new line arriving slides and
  fades in; a card that was answered settles into its quiet form; pressing gives feedback; a sheet rises from the
  bottom. All short (150-250 ms), nothing bouncing, and respect "reduce motion". No sound, no vibration.
- Still forbidden: emoji, gradients, glows, glass, mascots, illustrations, slogans, tips, tours, praise, any text that
  explains the app. Plain words. An empty talk shows only the field to write in.

## What you leave in your folder
`index.html` (+ css/js, plain, no build, classic scripts, hash navigation, `?demo=signed` as in `SPEC.md`), and ALSO
`single.html`: the same app as ONE self-contained file (your css, your js and `../api.js` pasted inline, no outside
request at all, `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`), so the
owner can open it on his real phone. `shots/` with: lock, signin, pair, talk (the top of the day), decision,
decision-answered, approve, approve-text-open, sending-a-file, video-ready, preview-large, working, account, and talk
+ decision in the other theme; all at 390 x 844. `NOTES.md` under 30 lines.
Take the pictures with headless Chrome as `SPEC.md` says, LOOK at every one, and count the words on each screen: if a
screen holds more than about 60 words, cut. Repair at least twice. The owner judges by the pictures on his phone.
