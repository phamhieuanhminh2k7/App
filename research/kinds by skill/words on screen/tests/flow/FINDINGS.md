# From one phrase to the next: ways in, camera, rhythm
Judged from pictures and numbers, not watched. Word times are guessed (178 words a minute). Frames at 30/s; "+3" = 3 after the word is heard. Run again: `build.py`, `measure.py`, `pics.py`, `even.py`. Which way fits is my opinion.

## Works
**Ways in** (`pairs sheet.png`)
| Way | Lasts | Thought it fits |
|---|---|---|
| clear | 6 | plain next thought; the usual one |
| cut | 0 | contradiction ("But numbers never...") |
| push | 11 | next step, a place above or below; peak 256 px a frame |
| turn | 11 | the sheet turns over; only onto another ground |
| zoom | 11 | into a word: "in your head" > "Ten" |
| flood | 11, burst 6 | one word takes everything |
| wipe up | 11 | something fills or rises; cleanest |

**A word that never leaves its spot** (`carry.mp4`). FOLD stands still over four screens. Heard again, it changes over unseen:
```
"enter":"clear", "lines":[{"say":"Every","xy":[520,560],"size":150}, {"show":"[fold]","xy":[520,760],"size":300,"colour":"accent"},
 {"say":"fold","xy":[520,760],"size":300,"colour":"accent","in":"cut"}],
"acts":[{"do":"fade","of":"fold","at":"fold#2-3","over":1}]   (+ {"do":"punch","of":"fold#2","at":"fold#2"})
```
**The poster** (`poster.mp4`): yes, 10.8 s on one screen, 6000 points tall, three journeys, then the whole. Aim the camera 96 points below the phrase's middle; grounds are huge `rect` shapes with `"in":"cut"`.
```
{"at":"Thirty-6","on":[540,-2620],"turn":-12,"over":10,"ease":"soft"}       a phrase lying 12 degrees askew
{"at":"Moon+18","zoom":0.24,"on":[540,-1900],"over":20,"ease":"soft"}       the whole poster
```
**Hold and burst** (`hold.mp4`, `moves.py`): small "And then it is", 26 frames without any change, then flood in 6 frames, slam, 16 copies up and down in 19 frames.
`"enter":{"how":"flood","from":"is","over":6}, "paint":"burst"`. The hold needs a silence in the voice: 0.95 s added gave 26 still frames, so ask for 1.1 s. Without it: 3 frames.

## Rules
- Plain words are readable at 0 to +1 and still at +2 to +3; words filling the line at +6 (overshoot).
- Camera: start 6 before the next word, 10 frames, `soft`; the word is readable at +5, still at +6. Starting 13 before left "hand." 3 still frames; now 10.
- Last word of a screen heard to first word of the next: 19 frames or more for push, turn, zoom or camera; else clear or cut.
- At 217 words a minute 3 to 5 words per clip stand still under 14 frames. Make fewer screens.
- Even movement: slow camera 0.857 px a frame asked, 0.858 measured (0.77 to 0.93), no repeated picture. Creep is rougher, no repeats.

## Looks cheap or does not work
- Push and turn: the new screen comes in EMPTY, its word pops at -2 on the way.
- Turn onto the same ground: blank paper for about 4 frames.
- Carried word through push: jumps out and returns from below. Flood, wipe: hidden until covered. Cut or clear with a new word in its path: they cross (`carry crossing sheet.png`). Carry only with clear, on one spot.
- Flood before a quiet sentence gives the big word away.
- Linear camera, 8 frames: starts and stops dead.

## What the tool lacks
- `_frames`: with push/turn the first word should ride in: `t.born = x.t0; t.how = "cut"`. Tried, better (`push ride sheet.png`).
- `busy`: ignores `x.cam`, so a camera at 200 px a frame has no blur.
- `picture`: 5 layers at 256 px a frame show as separate ghosts; 10 or more there.
- `check`: contrast uses the screen's ground, not the shape behind (11 false WRONG on the poster); frames before the camera leaves are not counted.
- `draw_word`: two `repeat` on one word: only the last counts.
- No carried word that is also spoken.

## Not tried
A real voice; sideways posters; other lengths of push and turn.

## My own wrong turns
- Camera 13 frames early, by feel. The count showed 3 still frames. Cost a round. Count first.
- FOLD flew through the new word. Seen in pictures. Draw the path first.
- The Moon covered words, twice. Look before filming.
- I changed scores while films were rendering: two filmed twice. Freeze first.
- Turn on equal ground, flood too early: seen only in the last sheet, left in ways1 and ways2.
