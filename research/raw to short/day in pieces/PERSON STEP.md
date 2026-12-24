# The step "from old videos to a look and rules" (general)
What was missing in the app (`WHY ONLY CAPTIONS.md`, cause 3). Made once by hand for `jason` (`PERSON.md`, `looks/jason.json`).

## Order
| | Who | Does |
|---|---|---|
| 1 | code | for each of 5 to 8 earlier videos: length, cuts, words with seconds, silences, shares of face and talk (`tool/analyse.py`), and one sheet with a still a second |
| 2 | an agent with eyes | reads the sheets and numbers; writes the rules in the form below |
| 3 | the same agent | takes the nearest of the four looks and changes only what a rule asks for; every change names its rule |
| 4 | code | checks 1 to 4 below; one answer back |
| 5 | a second agent that did not write it | checks 5 and 6 |

## What it reads
The person's 5 to 8 EARLIER finished videos, never the new raw take (its habits are not yet edited). Numbers first, then stills. The licence line. Fewer than 4 videos: every rule becomes a guess and the look stays the nearest base look.

## What it gives
1. **Rules**, at most 6 *always*, 6 *never*, 6 *prefers*. One line each: a name (A1, N1, P1), a thing an editor can do or leave, the video and second that shows it. No adjectives alone ("authentic"): write what is DONE.
2. **Four numbers**: events a minute, longest stretch without an event, words a minute, share of time without words; measured, and the limit for the new short.
3. **A look file** for the kit: letters, colours measured from their OWN signs (logo, tags) before their landscape, joins, pace, limits.
4. **What OUR short adds that they never do** (upright, captions, lower part), said openly, and how it is kept small.
5. **Guesses**, marked.

## Where to look for a person's own signs (this gave the most here)
- The first 10 and last 15 seconds: title, logo, frame, stamp, closing line. Their COLOURS are there.
- Every still with text: letters, ground, place, how long it stays, how it comes. Copy the form, not the words.
- What they add when the picture lacks something (here: a second picture, a counted drive time). That is their own kind of insert: use it before any of ours.
- What is absent in ALL of them. An absence in one video is no rule.

## How the result is checked
1. Each rule names at least one video that is there, and a second inside its length (code). "Never" names how many videos were looked at.
2. The look file is accepted by the kit (`core.look`), and `limits.moves_a_minute` holds the measured middle of their videos (code).
3. The rules do not collide: a stranger reads them all at once and names pairs that cannot both be kept (here: "never captions" against a phone without sound).
4. No rule is a wish of ours: words like "should pop", "engaging" send it back.
5. **Blind test:** open the still at the named second without knowing the rule; is it there?
6. **Swap test:** would the rule be true of the two nearest other people too? If all rules are, they describe a kind and not a person. (`jason` against `swann`: A2, P1, P4, P6, N2 are his alone; A3, A4 both.)

## Not solved
A habit out of convenience looks like a choice. Only the person can tell: show him the rules once, as a list with one still each, and let him strike lines out.
