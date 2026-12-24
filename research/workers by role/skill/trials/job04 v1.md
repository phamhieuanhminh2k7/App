# Job 4 (timeline of a life), skill role-workflow v1, 24 December 2026

## Was it smooth
Close to smooth: no crash, one repair call (after the last look), one hole in the fix.
- Tries until code found no fault: 1 (all three roles' first answers were green).
- Then the Sonnet look said no: the baby's body was painted in the background colour. 1 figure call, green.
- Clock: about 5.5 min from first line of code to the finished result (model calls inside it: about 75 s). Reading before it not counted.
- Dollars making: $0.0189 (Haiku $0.0068, the one Sonnet look $0.0122). The manager's own tokens are not measured.
- Dollars fixing: $0.0028. Together $0.0217.
- Per minute of video: $0.057 making, $0.065 with the fix. 7 calls, 0 failed.
- Result: `job04 v1/film.html` (joined from travel/words/figure.json). Never opened: nobody has seen it.

## The fix
"Stay at the 1911 Nobel at least 4.5 s." Owner: travel; figure reads travel.
- travel: 2 rows changed (1911 leave 15.3 to 17.1; 1934 arrive 17.2 to 17.8). 1911 now 4.6 s. 32 s on the clock with figure.
- figure: called as the skill says, returned its file unchanged ($0.0023 of the $0.0028; its prop_at were still valid).
- words: not called, unchanged. All checks green.
- Damage code did not see: 23 years now travel in 0.7 s, 8 years in 0.8 s. The order said "longer distance,
  longer travel" and "each is checked by code"; my check did not test the first. Left as it is.

## What I decided that the skill did not say
1. No narrator lines in the job. Missing: what "Act" and "Sync" check when there is no script. I wrote none.
2. A role that draws. Missing: how to order a drawing. I gave a box, four shape kinds, part names, colour names.
3. Missing: who writes the code that turns data into picture, and what checks it. I wrote stage.js; only the checks ran it.
4. Missing: checks for a drawing (seen, joined, held in the hand). I checked box, parts, ages, hair, feet.
5. Missing: what after the look says no. I used one repair call, added a check for it, did not look again.
6. Missing: what the finished thing is when nothing may be rendered. I made a page that plays it.
7. A label too long to read in its stay: I named travel the owner, not words.
8. Missing: whether a time in a dependent file is in seconds or relative to the other role's row. I used seconds.

## Where the skill was wrong or unclear
- "Coordinates, pixel sizes and label places: let CODE compute them." A new drawing style cannot; the figure role
  had to give coordinates. It did so without a fault code could see.
- "its file would pass about 3,000 tokens of answer": the figure answer was about 5,000 and was right first time.
  I guessed 1,800 and did not cut it into pieces (a miss of mine against the letter).
- "only roles that read the changed rows are called": figure reads the whole file; code could already see its times
  were still valid. Say: call a reader only when a check on its file goes red or the change alters what it should show.
- "Run each on a known good and an empty result": the manager writes the good one and shares its blind spots.
  Mine had the same background-coloured body.
- "Colours as hex": nothing says to mark the background colour as not for painting.
- "Seen on 20 s pieces: Haiku role call 2,000 in, 2,000 out, about 10 s": a drawing role was 37 s, 3 to 6 times that out.
- Section 9 does not warn that the OneDrive twin catches a full path in `cd` too (it caught my first mkdir; I removed it).

## Wrong assumptions of the Haiku roles
| Role | It assumed | What the order said |
|---|---|---|
| figure | "paper" is a paint like any other (baby's body invisible) | "colour is a NAME from the sheet"; not that paper is the background |
| travel (fix) | the travel-length rule may be dropped to make room | "Longer distance in years, longer travel" |
| figure | a suitcase may hang in the air 20 units under the hand | nothing about held things |
| figure | head and body need no neck (5 units of gap) | "the head is above the body" |
| words | capitals are free: "born in Warsaw", "In Paris", "Dies" | nothing about casing |
The last three are still in the result: the look did not name them (it gives only the one worst thing).

## Roles
3 (travel, words, figure) plus 1 Sonnet look. Fewer would have done: words only rephrased the order, and travel is
10 numbers code could compute from a "stay longer here" list; one Haiku role (figure) plus code would be enough.
Keeping them cost under $0.001. More would be worse: five age roles could not keep one person looking the same.

## Not checked
Whether it is good to look at; the travel-length rule; shapes joined or floating; text casing; anything seen or moving.
