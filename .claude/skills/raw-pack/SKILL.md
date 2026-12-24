---
name: raw-pack
description: How to turn one person's raw phone footage into an upright short with clean cuts and subtitles only, as cheap as possible (almost all code, Haiku for the few judgements) - and how to READ a script, marking every sentence as talk, already shown, or wants a picture. Use when somebody wants only cuts and subtitles, wants "very little animation that keeps it raw", or when any workflow for raw footage has to know which sentences need something on screen.
---
# The pack: cuts and subtitles, nothing else

`P` = `research/raw to short/pack`, `K` = `research/raw to short/kit`. In the app it is a ready project ("Cut and subtitles"; the second one, "Cut, subtitles, a little animation", is the same plus a few small things). By hand it is the same eight steps.

## Before anything
- Work from the app's folder with RELATIVE, quoted paths, in the Bash tool. Films and stills of people go to `C:/Users/Quan/raw-work/`, never into the app's folder.
- **Every heavy program through** `python "research/raw to short/day in pieces/tool/slow.py" <program> ...`: it waits for the PC's one place for heavy work and leaves the PC usable. Written `slow` below.

## The steps
| | Call | Gives |
|---|---|---|
| 1 | `slow "K/see.py" raw.mp4 SEEN` | words with seconds, faces, silences |
| 2 | `slow "P/reading.py" stills SEEN` | a still where something is said: `SEEN/reading/sheet 1.jpg ...` |
| 3 | one Haiku per sheet answers `P/eyes.md`; all answers into `eyes.txt` | `7 | a man holds a grey box` |
| 4 | `"P/reading.py" script SEEN eyes.txt` | `SEEN/reading/script.txt`: the talk in numbered pieces |
| 5 | an agent with `P/reader.md` reads it; `"P/reading.py" take SEEN marks.txt` | `reading.json`; WRONG lines go back to the agent once |
| 6 | an agent with `P/cutter.md` reads `reading.txt`; `"P/pack.py" plan SEEN keep.txt settings.json plan.json` | the length in seconds; WRONG lines go back once |
| 7 | `slow "K/cut.py" SEEN plan.json base.mp4` | the cut, upright |
| 8 | `"P/pack.py" edit base.mp4 plan.json settings.json edit.json`, then `slow "K/make.py" film base.mp4 edit.json short.mp4`, `slow "P/pack.py" loud short.mp4` (their own sound, lifted), `slow "K/check.py" short.mp4` | the short; FAULT lines must go |

`"P/pack.py" settings "pace: tight; subtitles: big, yellow, top; animation: none" > settings.json`. A row it does not understand is named in `not understood`: tell the person, never guess.

**What a person may change:** pace (`tight`, `natural`, `breaths`), subtitles (font `clean hand serif heavy typewriter`; size `small medium big huge`; a colour; `bottom middle top`; `box`), animation (`none`, `little`). Also understood: `length: 40`, `picture: fill` or `whole`.

## The reading
The form is in `P/READING.md`. Marks: `talk`, `shown`, `picture` (with a kind: number, comparison, place, how, source, thing), `aside` (a word to a helper or a live chat, fumbling). `leave` says where nobody may lay anything: the first 3 seconds, a feeling, a joke.
- **Haiku is good enough for the pack**, which adds nothing: its mistakes there are mostly "talk" for something in the picture, and both mean "nothing". 
- **Sonnet when something will be laid in**: a false "wants a picture" becomes a needless thing on screen. Cheaper still: cut first, then let Sonnet read only what stayed.
- The pieces are cut by code, so two readers can be compared line by line.
- `picture` is a wish. The person's own habits and the limit a minute decide how many get anything.

## How a wide film gets upright (decided by code, `frame` in `pack.py`)
- A face there in at least 75% of the kept seconds, not too large, and little talk about things: the crop follows the face and fills the phone.
- Everything else (hands, a bench, a view): the picture stays, 810 or 960 of 1920 high, between two plain bars. Their colour is taken from the film itself and made dark. The subtitle stands right under the picture; picture and subtitle together stand in the middle, so there is no empty lower half.
- Why not always crop: it cuts off the very thing the talk is about. Why not a blurred copy round it: everybody has that.

## Very little animation
At most 3 to 4 a minute, never two within 9 seconds (5.5 in a short under 40 seconds), chosen by code from the reading: a number taped on when a number that matters is said; a small push-in (9%) on a stressed word; one word of the subtitle underlined by hand. Never in the first 3 seconds, on a `leave` moment, or on the face. Many talks get no number at all, and that is right.

## Look before you say it is good
Open `short.sheet.jpg` and `short.check.jpg`. Ask: does it begin and end on a whole thought? Is the thing they speak of in the frame? Does a subtitle lie on words that were laid over the footage before (the eyes mark them `[WORDS low]`; one they missed: use `top`)? Is a name heard wrongly (the reader's `FIX` lines)?

## Traps
- Do not cut an `aside` blindly: when somebody behind the camera asks and they answer for the film, it belongs to it.
- A stretch that ends on "and" or "but" is refused by the plan; end at a sentence.
- The short has no title, no music, no turns. If the person asks for more, it is another workflow, not more settings.
- A film in which nobody speaks: the pack has nothing to hold on to. Use `raw-watch`.
- A preview for the person before the full film: `P/preview.py` (first lines say how); the times are in `P/TIMES.md`.

## Not proven
Nobody has watched one of these shorts move or listened to one: only stills, numbers and machine-heard words.
