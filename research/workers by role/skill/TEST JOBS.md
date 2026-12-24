# Twelve jobs to hand the skill at random
None is a kind already tested. Each: the order to give word for word, and what a smooth run means. For all: no sound, no render, Haiku and Sonnet through `tools/role_run.py`, work in one folder; a smooth run also means: checks written before the runs, no crash, at most one repair round, the report says what is not checked.

**Every trial runs two lines: (a) ONE Haiku alone, the whole job, with the same checks and one repair call; (b) the skill's way.** Report both beside each other (faults, calls, dollars, minutes), and the designer's own written characters for each. (b) is only worth something where it beats (a).

## 1. Chalk-board lesson (animation)
Order: "A 20 second upright lesson drawn in chalk on a green board: why the sides of a right triangle give a squared plus b squared equals c squared, with a 3-4-5 triangle. Five narrator lines written out with seconds. Each thing appears as if drawn by hand."
Smooth: squares of sides 3, 4, 5 have true sizes; 9, 16, 25 appear when said; nothing erased early; all strokes inside the board; stroke order follows the lines.

## 2. Comic-strip story (animation)
Order: "A 20 second comic in four panels: a cat waits for the fridge to open, tries to open it, fails, gets the milk by looking sad. One panel at a time, speech bubbles, the camera moves panel to panel."
Smooth: the cat looks the same in all panels; bubbles never cover a face and stay long enough to read; panels do not overlap; four panels, four beats.

## 3. Countdown list (animation)
Order: "Top 5 deepest places in the ocean, 20 seconds, counting 5 to 1, each with its name and depth: 5 Java Trench 7290 m, 4 Puerto Rico Trench 8400 m, 3 Kuril-Kamchatka 9600 m, 2 Tonga 10820 m, 1 Challenger Deep 10935 m. A depth gauge goes down."
Smooth: only these numbers; gauge at the right depth per entry; order 5 to 1; number one gets the most time.

## 4. Timeline of a life (animation)
Order: "20 seconds: Marie Curie in five dates on a line the camera travels along: 1867 born in Warsaw, 1891 Paris, 1903 first Nobel, 1911 second Nobel, 1934 dies. A small drawn figure ages along the line."
Smooth: years in order and spaced by time; one label on screen per year, readable; figure changes only forward.

## 5. Recipe card (animation)
Order: "20 seconds: pancakes on a recipe card. 200 g flour, 2 eggs, 300 ml milk, a pinch of salt; whisk, rest 10 minutes, fry 1 minute a side. Ingredients fly onto the card, then the three steps with drawn icons."
Smooth: every amount exactly as given and on screen 1.5 s or more; ingredients before steps; nothing overlaps.

## 6. Sports result recap (animation)
Order: "20 seconds: made-up football match Harbor 3, Mill Town 2. Goals: 12' Mill Town (Okafor), 34' Harbor (Lind), 55' Harbor (Lind), 71' Mill Town (Reyes), 89' Harbor (Sato). A scoreboard that changes at each goal."
Smooth: score right after every goal; a team keeps its colour and side; names spelled right; final 3-2 held 3 s.

## 7. Chess game replay (animation)
Order: "20 seconds: replay the fool's mate on a drawn board: 1. f3 e5 2. g4 Qh4 mate. Pieces slide, the mating line lights up at the end."
Smooth: the starting position is right; every move legal and on the right squares; captured or passed pieces never doubled; board not mirrored (white at the bottom, queen on d8 at start).

## 8. Weather map (animation)
Order: "20 seconds: a made-up island with four towns (Aro north, Bex east, Cole south, Dun west). A rain front moves west to east over the video. Temperatures: Aro 12, Bex 15, Cole 18, Dun 11. Icons change from sun to rain as the front passes each town."
Smooth: rain reaches Dun first and Bex last; icon changes when the front is over the town; temperatures by their towns; all inside the island.

## 9. Floor-plan walk (animation)
Order: "20 seconds: top view of a flat with hall, kitchen, living room, bedroom, bath, joined by doors. A figure comes in at the front door, goes to the kitchen, then the living room, then the bedroom. Room names light up as entered."
Smooth: never walks through a wall; every move goes through a door; name lights within 0.5 s of entering; route in the order asked.

## 10. Subtitles with stressed words (not animation)
Order: "Make subtitle cards for this transcript, one JSON list: each card 1 to 4 words with start and end, and at most one stressed word per sentence. Transcript (second of each word): So(0.2) here's(0.5) the(0.8) thing.(1.0) Nobody(1.8) reads(2.3) the(2.7) manual.(2.9) Not(3.9) once.(4.2) I(5.0) checked(5.2) forty(5.7) houses(6.1) and(6.7) found(6.9) thirty-nine(7.3) manuals(8.1) still(8.8) sealed.(9.2) One(10.3) was(10.6) under(10.8) a(11.2) plant.(11.4) The(12.6) plant(12.8) was(13.3) doing(13.5) great.(13.9) Read(15.2) the(15.6) manual,(15.8) or(16.6) buy(16.9) a(17.2) plant.(17.4) Your(18.4) call.(18.7) Video ends at 19.5."
Smooth: every word once, in order, unchanged; no card starts before its first word or overlaps the next; no card under 0.3 s; stressed words carry the point (nobody, once, sealed, plant).

## 11. Cut list (not animation)
Order: "From this take, make a cut list (keep ranges in seconds) of at most 20 seconds that keeps one clear point. Lines: 0-3 'Uh, is this on? Okay.' 3-8 'I want to talk about why my bread was always flat.' 8-12 'Sorry, the dog. Hang on.' 12-17 'I blamed the flour for a month.' 17-20 'Where was I.' 20-26 'It was the water. Too hot, it killed the yeast.' 26-30 'Like, really hot. Tea hot.' 30-34 'So, flour, fine. Water, the problem.' 34-39 'Now I test it on my wrist first.' 39-43 'Anyway my sister says it is still flat.' 43-47 'Use lukewarm water. That is the whole trick.'"
Smooth: cuts only at line edges; total at most 20 s; keeps question, cause, fix; no dog, no 'where was I'; the result reads as sense.

## 12. Music and sound choices (not animation)
Order: "For this 20 second script choose one music piece and at most 4 sounds from `resources/` (read its list files; take nothing that is not listed), each sound with its second and why, and the music's level changes. Script: 0-4 'The museum closed at nine.' 4-8 'At nine-oh-three, one painting was gone.' 8-13 'The guard saw nothing. The cameras saw nothing.' 13-17 'The cat saw everything.' 17-20 'The cat is not talking.'"
Smooth: every id exists in `resources/`; kind matches (music as music, sound as sound); each sound has a cause in the script and its second lies inside that line; music never stops mid-word; nothing is played or opened as audio.

# Six HARD jobs (a full 60 seconds, many things that must agree)
Each has at least 8 moving things, a narrator with seconds, a camera and words on screen. Write the narrator's 12 to 14 lines with start and end seconds first (part of the job's order, the same for (a) and (b)). Smooth for all, besides the job's own line: every narrator line is acted inside its seconds; no two things in one place; the camera shows whatever the line speaks of, large enough; nothing on screen says a value before the voice; one fix touching one thing changes nothing else.

## H1 (hard). A morning rush at a bakery (animation)
Order: "60 seconds, top and side drawn bakery: baker, apprentice, three customers (red coat, green hat, old man with a dog), dog, delivery bike, oven, a tray of 12 loaves. Loaves are baked, carried, sold one by one; a count on the wall says how many are left; the queue moves up; the bike arrives at 40 s and takes 4."
Smooth also: the count is always 12 minus what has left the tray; nobody walks through the counter; the queue keeps its order.

## H2 (hard). A heist in a museum, told on a floor plan (animation)
Order: "60 seconds, floor plan of 6 rooms with doors: two guards on rounds, thief, lookout, cat, 4 cameras that sweep, 1 painting. The narrator tells the night; a clock shows the time; the camera follows whoever is spoken of."
Smooth also: walks only through doors; the thief is never inside a sweeping camera's cone; the painting moves only with who carries it; the clock only goes forward.

## H3 (hard). How a letter travels (animation)
Order: "60 seconds: a letter from a village to a city: writer, postbox, van, sorting hall with 3 belts, train, plane, postman on a bike, reader, a dog. A map strip at the top shows where the letter is; each stage has its label and the day."
Smooth also: exactly one letter at a time, always inside what carries it; map dot and picture show the same stage; days only rise.

## H4 (hard). A football attack replayed (animation)
Order: "60 seconds: a made-up move of 9 passes on a top-view pitch, 5 attackers, 4 defenders, a keeper, ball, referee; names and numbers on shirts; scoreboard 0-0 to 1-0; slow replay of the last pass."
Smooth also: the ball is always at a player or travelling between two; only the named passer passes; offside never (the scorer is level or behind at the pass); score changes when the ball crosses the line.

## H5 (hard). The water of a town (animation, data and motion)
Order: "60 seconds: rain, hills, reservoir, treatment works, water tower, 3 houses, a factory, a sewage plant, river. Level gauges at reservoir and tower, litres per day written: 900,000 in, 500,000 houses, 300,000 factory, 100,000 lost."
Smooth also: flows only along drawn pipes; gauges rise when in exceeds out; the numbers add up; no number before it is said.

## H6 (hard). A siege turn by turn (animation)
Order: "60 seconds, side view of a castle: gate, two towers, drawbridge, 3 archers, king, 4 attackers, a ram, a ladder, a horse. Six events in order, each with its day on screen; the camera moves to each."
Smooth also: what is broken stays broken; the fallen stay down; the bridge is up or down as told; attackers cross only when it is down.
