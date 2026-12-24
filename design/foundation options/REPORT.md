# Page options: report (25 December 2026, finished early on the pace order)

1. Eight moments, three options each, desktop and phone: 55 pictures.
2. Open `all.html`. It is one file with every picture inside, so it can be sent to the phone.
3. `OPTIONS.md` says for each option what differs, what it costs in clicks and reading, and what is no longer seen.
4. No real page was changed. Everything lies in `design/foundation options/`.
5. The pictures were NOT corrected against tonight's other reports: the pace order said to skip that. Most numbers in moments 5 to 8 are invented examples. The end of `OPTIONS.md` lists what is real.

## How it was checked
- I looked at every option on a picture while building it.
- Two cheap agents (Haiku) looked at all pictures as strangers. They found a sum that did not add up, an approval drawn on the wrong line, the unexplained mark on the memory bar, colours without meaning. I repaired these and more.
- They still stumbled over words the app itself uses: "Lead", "tool", the model names, "credits".
- After the repairs no stranger looked again, and I looked at only part of the pictures again.
- Money: no paid run through the ledger. Two Haiku helpers, about 333,000 tokens together.

## Decided by me
| Decision | Why |
|---|---|
| All options use one example project, "Parts that act" | so that only the layout differs, never the content |
| Our own bread video plays the stranger's reference | no other person's video may enter the folder |
| "Like" (the reference) and "about" (the topic) have separate places in 1B and 1C | in tonight's user walk the app took the example video for the topic |
| A cheaper way is shown after it happened, with a way back | it must never be a question about models |
| The new agent of moment 6 is for music | in the user walk, music was a wish no agent owned |
| Two Haiku readers instead of a helper for every two moments | the pages were quicker made in one hand; the pace order then stopped all helpers |

## Needs the owner
| What | Why |
|---|---|
| Which parts of which options he likes | it is taste, and he designs the app; parts of different options can be joined |
| Option 7C asks for his time ("Which one did you approve?") | it is the most honest test, but it is work for the user |

## What is not proven
- No real user and not the owner has seen any of it.
- These are pictures: nothing can be clicked, nothing is joined to the engine.
- Whether the functions built tonight give back what the pictures show (names, prices, memory, coverage) was not compared.
- Long names, many agents, an empty project and an error are not drawn.

## Where things are
| Place | What |
|---|---|
| `all.html` | every picture in order, for the phone |
| `OPTIONS.md` | the 24 options in tables |
| `pictures/` | one PNG each (desktop 1280 x 800 and phone 390 x 844 points, saved larger so they stay sharp) |
| `pages/` | the mock page behind each picture |
| `base/` | what they are built from. `node "design/foundation options/base/build.mjs" 5a` makes one again; `python "design/foundation options/base/join.py"` joins them |
| `base/numbers.mjs` | the invented numbers of moment 5; the other moments keep theirs in `base/m<number>.mjs` |
