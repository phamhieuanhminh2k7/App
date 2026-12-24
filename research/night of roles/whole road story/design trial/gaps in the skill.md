# Gaps in the designer skill, met on one silent story (version 5)
1. "the spoken words with their seconds" / measure.py reads `words.txt`: this reference had `caption words.txt`, numbered from 0; the check wants 1 to N. No line says where numbering starts. I renumbered a copy.
2. "save them as `caption words.txt` ... `number<tab>start<tab>end<tab>word`": start and end were the LINE's seconds; not said whether a word needs its own, though every worker anchors on a word.
3. Section 5 "Order in a run: voice seconds; cut into numbered words": a silent kind has no voice. Who makes the seconds is said only as "longest of reading, walking and acting time", with no numbers. I invented a clock tool and 0.35 s a word.
4. "Say what takes the script's place next time (a brief...)": no seat WRITES the script. The seats list has no writer; I added one with its rules inside `flow.json`, since the file table has no place for story rules. `design.json` cannot name a second strong agent (crew models: haiku or sonnet only).
5. "The flow needs a tool that replays the plan in that world": no form for it, no place in "The floor's tools", and not whether it replays the story or the plan. I replay the story first, then check the plan against it.
6. Seconds WITHOUT words (17.3 to 19.7, 50.3 to 52.3): "one line a call Name first last" cannot say "between two captions". I put a `+` line over the caption before it.
7. A `+` line that changes the state (the light returns under the same caption): the check says a line laid on top "changes no state"; the skill says nothing. The join is then not checked.
8. "States ... or `any` / `same`": the setting may change what is left (light goes / returns). No rule for that; I made two abilities.
9. `facts`: "the columns of facts.txt, one row a line". For a story one table must hold people, things, acts, claims, votes. The skill shows only "id, what, said by". Seven columns are mine.
10. `least_letter` is one number: "a TAG may be smaller" cannot be said. `except` takes ability names only, never a tag, while section 8 demands "a named exception".
11. "Checks, one of: ... `at_least` tag `of_frame`": of the area, the height or the width? Not said. I took area.
12. `count_of` has no `when`, so "one leading row while voting" cannot be written; "N is what the replay says" neither. The most important check here (counts true) stays prose.
13. "The leader's targets are fact ids" but two or three per line are needed (doer, victim, room, act). Order inside target: invented, put in `lead_rules`.
14. Section 5 `flow.json`: "keep these keys and no others" and "at most one repair": no way to draw the way back from a check to an agent. I wrote it as words in the tool's `works`.
15. `design.json` jobs and `flow.json` crew texts hold the same text twice ("the text of design.json"): which one is read? I copied by code.
16. "A piece not drawn yet stands in the list marked `not drawn`": when designing, NOTHING is drawn. I marked only what the first videos do not need; then "needed for the FIRST video" (PIECES) and `not drawn` say two things.
17. File table: "write the files in this order" LOOK, CATALOGUE, flow, design ...; section 10: "LOOK, CATALOGUE, SHEET, design.json ... THEN flow.json". They contradict; I took section 10.
18. The table omits files the text asks for: `plan.txt`, `facts.txt`, `caption words.txt`, the cold text, the asset file. Nothing says the first three hold the reference's subject and must be hidden from the leader.
19. "Never copy the reference's pictures ... name mark": for the user's OWN video, may his map, figures and names be used again? Not said. I kept the map, not the people's names, and asked for his drawings.
20. "With one video, mark each rule `kind` or `maybe only this text`": with an own series, the user's word ("each a different mystery") is better proof than the video, and no rule says how to weigh it.
21. "a word of the reference's SUBJECT may not": in a game-like kind the kind's words are the subject's words (thrown out, dark, vote). The line between them is left to taste.
22. "no rule may fix the reference's ORDER": but a STORY kind needs some shape. How much is allowed was my guess.
23. "the picture never unchanged for 3 s": the reference stood still 8.7 s, seen by eye; measure.py printed "longest quiet stretch: 0.5 s", because small movement or noise breaks its 0.6 limit. It misled.
24. Colours: "It prints exact colours" but only twelve by area; a person's colour or a thin outline needed code of my own.
25. A colour that is a person's AND means harm (red): "what happens with a third case" does not cover one colour with two owners where it would give the secret away.
26. "No base and no list of workflows given to you ... name the likely base in words": possible only because the skills' names stood in my context.
27. "Step 1 ... ONLY LOOK, CATALOGUE, SHEET and a new short text": a planner of this kind also needs the fact table and its ids. I wrote both into `cold text.txt`.
