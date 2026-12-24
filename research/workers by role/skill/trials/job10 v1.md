# Job 10 (subtitle cards), skill role-workflow v1, one run (24 December)

## Was it smooth
Smooth by the job's own list, with one miss. No crash. Checks written before the first call.
- Making: code found no fault on the FIRST try (0 code repair rounds). The Sonnet look asked for one change
  ("buy" to "plant"), one Haiku call did it. 5 calls, $0.0072 ($0.0054 of it the one Sonnet look), 66 s first to last call.
- Fix ("at most 2 words on a card"): 13 to 21 cards, first try, 2 calls (cards, holds), $0.0017, 13 s.
  Stress was not called. 3 cards unchanged, none of their holds moved. One card that already obeyed
  ("doing great.") was regrouped as "was doing / great." because its neighbour had to split.
- Dollars per minute of video: $0.022 making, $0.028 with the fix (19.5 s of video).
- Clock for me as manager, reading to end of the comparison: about 4 minutes (5 with this report). My own tokens are NOT in any figure.
- Result: every word once and in order, no overlap, shortest card 0.4 s. Stressed: once, sealed, plant, but
  NOT "nobody" (Haiku took "manual"; the look missed it).
- Not checked: whether breaks read well, whether the stress is the right one, anything seen on a screen.

## Roles: 3 (cards, stress, holds reading cards). Fewer would have been better
One Haiku doing all of it (run afterwards for comparison, folder `job10 v1/one/`): 0 faults, 1 call, $0.0013,
15.5 s; the three roles cost $0.0016 in Haiku. Same miss on "nobody". The holds role is nearly a rule code
could apply (stay up inside a sentence, clear at its end). More roles: no thing left to own. n = 1 each.

## Decisions the skill did not make (the missing thing)
1. Skill §0 says "a captions file ... ONE Haiku"; my order asked for a group with roles. Is captions PLUS stressed
   words "one kind of thing"? I ran roles as ordered and the single Haiku as a comparison.
2. After the look says no: nothing says what to do, how many rounds, or whether to look again. I sent its line
   to the named role once, reran the checks, did not look again.
3. Whether a user's fix gets a new look: not said. I did not.
4. A fix that changes a SHEET rule ("1 to 4 words"): nothing says to edit the sheet, the role order and the
   check. I edited all three; only cards and holds were called.
5. Row ids across a change: not said. I made a card's id its first word's number, so unchanged cards kept their
   ids. With c1, c2, c3 every row after the first split would have "changed".
6. Where a fact table goes when it passes the sheet limit (39 words with seconds). I pasted it into two orders.
7. Which owner for a fault two roles can cause (card under 0.3 s). I chose by rule in code.
8. Job choices the skill gives no help with: a card ends at the next card or 0.7 s after its last word starts;
   a card never joins two sentences; a list of small words that may not be stressed.
9. The manager's cost: no way to count it, though the skill calls it most of the money.

## Where the skill is wrong or unclear (the line)
- "Under about one screen of output and one kind of thing (...): ONE Haiku" against §2 "Start with 3 roles": no
  word on how to count "kinds". The JSON here (cards, stress, holds) was about one screen.
- "Numbers that are facts: give them as a table" against "Under 200 words" (the sheet): both cannot hold here.
- "It gets old file + note. Then code compares old and new, and only roles that read the changed rows are called":
  silent on the sheet, on stable ids, and on what the reading role gets (I gave it its old file and the changed ids).
- "Code green: ONE Sonnet look ..." stops at the verdict.
- "Each fault line names: ... ONE owner role": a timing fault can have two.
- Section 6's checks are all for pictures (Inside, Apart, Act, Same, Allowed). Nothing for text jobs: a lone
  small word on a card, a number cut from its noun, reading speed.
- "about $0.002 a role": here about $0.0009 a role (not wrong, only high).

## Wrong assumptions of the Haiku roles
| role | it assumed | the order said |
|---|---|---|
| stress | the noun "manual" carries "Nobody reads the manual." | "Stress the word a viewer must not miss" |
| stress | the verb "buy" carries "or buy a plant." (look caught it) | the same |
| cards (fix) | "under" and "Read" may stand alone on a card (0.4 s each); "So here's / the thing." is a good break | "Break where a speaker would breathe ... do not leave a lonely small word at the end of a card" |
| cards (making) | "thirty-nine" may be cut from "manuals" | "Break where a speaker would breathe or where the meaning turns" |
| holds | nothing wrong that I saw | |
No invented names, no digits, no broken JSON, no use of ids that were not given.

## Files (in `job10 v1/`)
`subtitles.json` (after the fix), `subtitles.before_fix.json`, `checks.py`, `run.py`, `make.py`, `fix.py`,
`run/ledger.jsonl` with every prompt and answer, `ledger_making.jsonl`.
