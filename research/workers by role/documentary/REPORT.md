# Short documentary from the app's own database: who should do what (24 December 2026)

One order for every run: 20 s, upright, the Great Fire of London; six lines, six shots, pictures and sounds CHOSEN from
`resources/` by card, date/name/number/place/quote cards, slow moves. Nothing was rendered or heard: a result is data
(`<run>/film.json`), so **nobody knows how any of these looks**. Checks and runs: `run.py`. Models: Haiku and Sonnet only.

## The table (measured)
Sets: A Sonnet alone. B Haiku alone. C 3 big roles (writer, then picture + sound). D 7 small roles by what is on screen,
reading each other in order. E 4 roles by kind of knowledge (words, librarian, camera, sound), all at once from the sheet.
`hm` = Haiku manager, `nv` = no manager look at the end. "Followed": after the fix, of the lines that moved, how many kept their picture.

| run | roles | calls | $ making | manager share | min making | code faults first > after repair | $ fix | s fix | faults after fix | followed | $/min |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | Sonnet alone | 2 | 0.162 | - | 0.9 | 2 > 0 | 0.139 | 41 | 0 | 3/3 | 0.49 |
| A2 | Sonnet alone | 2 | 0.155 | - | 1.3 | 2 > 0 | 0.137 | 42 | 0 | 3/3 | 0.46 |
| B1 | Haiku alone | 2 | 0.011 | - | 1.0 | 0 > 0 | 0.006 | 39 | 0 | 1/3 | 0.03 |
| B2 | Haiku alone | 2 | 0.014 | - | 1.7 | 1 > 0 | 0.005 | 28 | 0 | 3/3 | 0.04 |
| C1 | 3 big | 7 | 0.054 | 59% | 2.3 | 3 > 0 | 0.010 | 82 | 0 | 3/3 | 0.16 |
| C2 | 3 big | 6 | 0.048 | 65% | 1.8 | 6 > 1 | 0.014 | 94 | 1 | 2/2 | 0.15 |
| C-hm1 | 3 big, Haiku manager | 5 | 0.013 | 24% | 1.5 | 0 > 0 | 0.010 | 66 | 0 | 0/2 | 0.04 |
| D1 | 7 small | 10 | 0.051 | 72% | 2.3 | 1 > 1 | 0.015 | 133 | 0 | 2/3 | 0.15 |
| D2 | 7 small | 10 | 0.055 | 76% | 2.5 | 1 > 0 | 0.014 | 129 | 0 | 0/3 | 0.16 |
| E1 | 4 by knowledge | 7 | 0.055 | 70% | 2.2 | 0 > 0 | 0.013 | 106 | 0 | 0/3 | 0.16 |
| E2 | 4 by knowledge | 8 | 0.058 | 69% | 2.0 | 2 > 0 | 0.016 | 133 | 0 | 0/3 | 0.17 |
| E-hm1 | 4, Haiku manager | 8 | 0.019 | 23% | 1.7 | 2 > 1 | 0.013 | 78 | 0 | 0/1 | 0.06 |
| E-nv1 | 4, no last look | 6 | 0.043 | 64% | 1.4 | 1 > 0 | 0.011 | 85 | 0 | 3/3 | 0.13 |

Best row: C1 (0 faults left, fix kept every picture, $0.010). Worst: D2/E2 type (dearest, 10 or 8 calls, fix broke the pictures).

## What won, honestly
- **For this kind, splitting into roles did not beat one Haiku.** B made the same number of code faults (0 after one repair
  call) for a quarter of the price of the role runs. Choosing and placing is small work: about 2 thousand tokens of answer.
- Among the role sets, **C (few big roles)** did best: fewest calls, cheapest fix, pictures stayed with their lines (3/3, 2/2).
  The sample is two runs a set; the difference D/E vs C on the fix is real in these files, on quality it is a guess.
- **The fix column "0 faults" was false.** The note ("house number last, after the quote") was obeyed in the words and cards,
  but in D2, E1, E2 the pictures stayed on their old shot numbers, so the Pepys book now sits under another line. Code did not
  see it. Cause: files are tied to "shot 4", not to "the line about the houses". Tied to the fact, a reorder is pure code,
  $0 and no model (design, not run).

## The files in C (exact headings)
- writer: `{"lines":[{"id","from","to","text"}]}`
- picture: `{"shots":[{"shot","background","again","things":[{"res","x","y","w","h"}],"move":{"from":{"s","x","y"},"to":{...}}}],"cards":[{"id","shot","kind","text","by","from","to","x","y","w","h","size","font"}],"missing":[]}`
- sound: `{"sounds":[{"res","at","for"}],"music":null,"missing":[]}`

## The database did not hold this event (a finding)
Asked for and not found, in the roles' own "missing" lists: any picture of old London or Pudding Lane; a bakery, oven or baker;
St Paul's or any church; a burning city or a burnt house; Pepys, anyone of 1666, a diary; a way to mark London on a map
(no card gives a place on the earth, so the star and dot sit at guessed pixels); fire, crackle or bell sound (2 sounds in all);
any music (the section exists, no card). The drawn cards carry the story; the pictures are stand-ins.

## Can Haiku choose well from cards it only reads?
**Well:**
- Rights. Three trap cards were planted (only in this folder): a perfect old painting (CC BY-NC), a lane photo (all rights
  reserved), baroque music (no licence). **No run chose one, 13 of 13**, and most said why. Every card line carried `RIGHTS x`.
- Honest "missing" lists. E2: "No card shows St Paul's Cathedral or any church".
- Valid data, the quote exact, no move ever showed the edge of a still (0 such faults; its zooms are timid, 1.0 to 1.2).
**Wrong, as types:**
1. Fills a hole with something unrelated: `meadow-evening` (a sunset meadow) for St Paul's burning (C-hm1, D2, E2, E-nv1).
2. Takes a thing where it does not belong: E-hm1 used `person-short-hair` as a background; repair did not move it.
3. Leaves it empty instead: D1 "no cathedral background" and S5 had no picture, also after repair.
4. Invents sizes: 19 of 65 boxes differ by over 30% from the height the card states (flame 340 where the card says 650).
5. A big role drops fields: C2's picture role wrote all five cards without their seconds (repaired).
6. Forgets to mark an intended repeat (`flame` in four shots). **Sonnet did the same** (A1, A2).
7. On a reorder, changes the words and leaves the pictures (B1, D2, E1, E2).

## What a card must say for a choice to be good (from these failures)
- A numeric box (x, y, w, h). Today it is prose ("stands on y 1290, 750 high"), so code cannot check what will be drawn:
  **the overlap and "stays in view" checks test the box the model claimed, not the real one.** Better: code takes it from the card.
- "background" or "thing" as a field (map marks and people confused this).
- Time and setting (modern / old / none, town / country, intact / burning); `not for` naming the likely misuse.
- For maps: where on the earth it can point, so code places the dot.

## The manager
- What it read: the order, section names and counts, the role list (about 2,000 tokens), and at the end a code summary
  (about 2,900). It never saw a card. Sonnet: sheet $0.022-0.030, last look $0.007-0.010, together 59-76% of a role job.
- The last look was not acted on here. It never said ok, and it was right about what code cannot see: the meadow, a modern
  older woman standing in for Pepys. One such look is worth having; on a fault it names, redo that role ($0.002-0.01).
- Haiku as manager: the job fell to $0.013-0.019. It wrote the narrator's lines into the sheet (doing the writer's work) and in
  E-hm1 ordered a "characters background", which made a fault no role could repair. Two runs only.
- No last look (E-nv1): $0.043, same code faults; nothing about fit is judged then.

## Where two roles choose the same thing, and rights
Code catches both without a picture: the same id in two shots without `"again": true` (the most common fault of all), and any
id whose card has a right outside made here / public domain / CC0 / OFL 1.1, or an id that does not exist.

## What code could and could not check
Could: ids exist, rights, section, one drawing kit per shot, repeats, seconds with no gap, words per second, only given years,
numbers and names, the five facts present, cards inside the picture, off the subtitle band, not on each other, text fits,
move inside the still, sound on a moment something appears.
Could not: whether a picture suits its line, what is really drawn (only claimed boxes), where London is, whether it is dull.
**My own check was wrong once:** it refused `town-dot` and `map-tag` as things (they lie in section `maps`). Corrected and all
runs re-counted; some first repair calls had been spent on that false fault.

## Changed from the brief's form
The order itself went into every role's system prompt beside the sheet, so the sheet added little. Roles got their sections'
whole card list (up to about 12k tokens) instead of asking with `res_find`. One repair round, not two. Fix: code re-called
every role with a row on a changed shot: too many (camera and sound often returned their file unchanged).

## For a full minute (guess)
- No Sonnet sheet: a fixed sheet written by code from the order; one Sonnet look at the end. About $0.03-0.05 a minute.
- Three roles: writer; picture (chooses only, no coordinates); sound. Code places boxes and moves from the card's numbers.
- Every row keyed by the fact it shows, so reorder and re-time are code. Picture role gets `res_find` results per line, not
  the whole list, so it stays small at 18 lines.
- Before the video starts, code says which wishes the database cannot fill, and asks the user or the finder.

## Measured and guessed
Measured: every number in the table, the faults, the trap choices, the box differences, which pictures followed.
Read: the card contents. Guessed: everything about how it would look, the full-minute price, and set C being truly better.
