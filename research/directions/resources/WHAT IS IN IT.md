# What is in the resource database today?

**257 things in 16 of 17 sections, nearly all drawn by our own programs: enough for an animation, a map story, a data story and things on footage; almost nothing to hear, no photographs, no music.** They need little room: the drawing programs 1.7 MB, the files (two fonts, two sounds) 0.4 MB, the small pictures for looking 3.1 MB. A drawn thing is a few lines of code and not a picture file: that is why it can be recoloured and moved.

**How sure:** counted by code (`python engine/flow_tools_resources.py check`: no fault). Each drawn thing was drawn once by exactly the call that stands on its card, and an agent who had not made it looked at the still. Nobody saw one move. The two sounds were measured, nobody listened. You have judged none of it.

| Section | Things | Who uses it | For example |
|---|---|---|---|
| **characters** | 17 | animators | person-short-hair, person-long-hair-dress, person-older-bun-glasses, person-curly, person-bald-coat, person-hiker-pack, living-thing ... |
| **poses** | 32 | animators | wave, point-at, shrug, shiver, think, hands-on-hips, cheer ... |
| **clothes** | 7 | animators | hat-beanie, hat-straw, hat-top, hat-helmet, scarf, hold-notepad, hold-umbrella |
| **places** | 20 | animators | meadow-day, house-in-summer, meadow-evening, house-at-night, winter-snow, autumn-meadow, city-street ... |
| **things** | 42 | animators | house, car, phone, cup, book, lamp, window ... |
| **effects** | 20 | animators | dive-into, cut-open-peel, cut-open-doors, enlarged-window, pipe-filling, stream-of-dots, chain-snaps ... |
| **marks** | 23 | animators, effects agents | cross-red, tick-green, ring-around, underline-felt, arrow-bent, label-handwritten, speech-bubble ... |
| **stickers** | 9 | effects agents | price-tag-paper, number-card, number-sticker, sum-lines, check-list, bars-on-footage, picture-sticker ... |
| **transitions** | 20 | animators, effects agents | slide-between, dive-between, match-between, iris-between, page-between, turn-scribble, turn-rip ... |
| **looks** | 7 | effects agents, map agents | look-raw, look-clean, look-playful, look-calm, map-style-paper, map-style-night, map-style-atlas |
| **maps** | 16 | map agents | globe, school-map-flat, country-coloured, country-raised, land-hatched, border-traced, sea-route-ship ... |
| **signs** | 15 | map agents | sign-flag, sign-person, sign-question, sign-cross, sign-check, sign-ship, sign-plane ... |
| **charts** | 13 | chart agents | map-number, map-bars, huge-number-dots, hundred-people, standing-bars, bars-old-and-new, line-over-years ... |
| **words** | 12 | word agents | poster-words, quiet-line, word-struck-out, word-slams-in, word-tips-over, word-repeated, dots-share ... |
| **fonts** | 2 | every agent that writes in the picture | font-anton, font-patrick-hand |
| **sounds** | 2 | sound agents | sound-pencil-writing, sound-camera-shutter |
| **music** | 0 | sound agents | nothing yet |

## Whose they are
252 made here; 2 public domain; 2 OFL 1.1; 1 CC0. Each card says by whom, when, and where one can read the licence (`RIGHTS.md`).

## How an agent sees it
It asks "a small arrow that points left, hand drawn" and gets at most three cards: what it is, how it looks, the call that draws it, when it fits, when not, where it stands, what can be changed. Never a path. It sees only its own sections: an animator is not offered a map's ship.

## What was refused
- **12 drawings** by the ones who looked at them: bear-angry, clap, face-cold, face-think, glasses, hold-pencil, picture-sum, turn-hand, sign-car, sign-train, sign-box, letters-drop. Reasons in `resources/REFUSED.md`. Some that failed at first were drawn again with another size or moment and came in.
- **All letters the kits use now** (they are Windows'), **music and two sounds** whose page nobody could see a second time, **game artwork, memes, the looks of real people, other people's footage**.

## Weak, and still in
Some faces are nearly the same (sad, worried). A few movements cannot be recognised on a still (nodding, shaking the head). The autumn meadow is mostly green. The small signs for maps are plain. Everything drawn has ONE style: thick dark line, flat colours, round heads.

## Where it lies
`resources/` in the app's folder; its form in `resources/README.md`. The lists it was made from, and the programs that draw the stills again: `research/directions/resources/tool/`. The stills in larger size: `C:\Users\Quan\raw-work\resources\look\`.
