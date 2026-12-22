# The cards, first round (seven subagents, 38 components)

## 1 The sources
```
I MAKE: a set of saved sources, one per item: a local copy (page snapshot, PDF, book scan or excerpt) with its text, plus a card: id S01.., title, author, publisher, date, link, date fetched, language, kind (original record / first-hand account / later scholarship / press / encyclopedia), how far to trust it and why, which other sources it merely copies, reuse rights as far as visible. About 15-60 sources.
I NEED BEFORE I START:
- the subject, one line. MUST HAVE
- the angle. BETTER WITH
- web search and page saving (NOT IN THE LIST). MUST HAVE
- access to archives, libraries, books and paywalled papers (NOT IN THE LIST). BETTER WITH
- eyes to read scans and ears for interviews/broadcasts (NOT IN THE LIST). BETTER WITH
- the draft question and chapters (4, 5), to dig where the story goes. BETTER WITH
I CAN START WITH LESS IF: subject only: a broad first pass of 8-12 sources; once 4 and 5 exist, a second, narrow pass fills the holes.
I WOULD ASK THE USER:
- "What angle, or what made you curious?" Saves a broad search. Else I search wide and offer 3 angles to component 4.
- "Do you own books or files on it, or have logins/a budget for paid sources?" Saves weak substitutes. Else free open sources only.
- "Which languages or countries matter?" Else English plus the subject's home language, translated, marked as translated.
WHAT I HAND ON MUST HOLD: id, exact page/paragraph/timecode reachable, saved text that stays if the link dies, trust level, copy-of links, the pictures, films and documents each source shows or credits (leads for 10-13), gaps I could not fill.
PER ITEM: yes, one fetch-and-card per source; shares the subject, the source list (no duplicates) and the trust rules.
IF MY ORDER CANNOT BE FILLED: "Not enough trustworthy material on X: found N, mostly copies of one origin." The user (and 4) must narrow or change the subject or angle, or supply material.
WHAT GOES WRONG MOST: many sites repeating one claim counted as many (agent); paywalled or half-saved page (code checks length; agent reads); weak or machine-written site trusted (agent); missing the key book (only an expert or the user); made-up or dead link (code).
WHEN SOMETHING BEFORE ME CHANGES: new angle: keep all saved sources, add a search. New subject: redo.
I COST: large model reading (0.5-2 million tokens); search service, possibly paid books; 15-60 minutes; light on the PC.
```

## 2 The fact table
```
I MAKE: a list, one row per claim: id F001.., one plain sentence, exact quote from the source, source id and place, kind (fact / number / quote / opinion / legend), state (two independent sources / one / disputed / refuted), who disputes and what they say, date, people, places, "surprising" mark. About 150-500 rows.
I NEED BEFORE I START:
- saved sources with text and trust level (1). MUST HAVE
- the question and outline (4, 5), to rank rows. BETTER WITH
I CAN START WITH LESS IF: 5 good sources; each new source adds rows and may flip states, so states are provisional until 1 closes.
I WOULD ASK THE USER:
- "May the video tell disputed or legendary things if labelled?" Saves rewriting. Else yes, said aloud as disputed.
WHAT I HAND ON MUST HOLD: stable ids (6, 17, 31, 33 point to them), verbatim quote and page for marking on screen, numbers with unit and year, state, requests back to 1 for single-source key claims.
PER ITEM: yes, one extraction per source, then one merge of all; shares the id register and names spelling (3).
IF MY ORDER CANNOT BE FILLED: "This claim the story needs has no proof." 4/5 must change the question or chapter, or 1 searches again.
WHAT GOES WRONG MOST: claim stronger than the source says (agent with the quote); quote not really in the text (code); wrong numbers from scans (agent that looks); copies counted as confirmation (agent); translation shifts (agent or user).
WHEN SOMETHING BEFORE ME CHANGES: keep every row whose source stands; add rows, recompute states. A withdrawn source: recheck only its rows.
I COST: 0.2-1 million tokens; no paid service; 10-30 minutes; light.
```

## 3 The time line, people and places
```
I MAKE: three linked lists. Events: id, date with precision (day/month/year/about), what, place id, people ids, fact ids. People: id, name as to be shown, other spellings, years, role in one line, how to say the name, look (age, dress) for rebuilding, known portraits. Places: id, name then and now, coordinates, borders of the period.
I NEED BEFORE I START:
- the fact table (2). MUST HAVE
- the sources (1), for spellings, looks, plans of places. MUST HAVE
- a gazetteer, historical maps and pronunciation source (NOT IN THE LIST). BETTER WITH
I CAN START WITH LESS IF: a partial table; rows are added later, no redo.
I WOULD ASK THE USER:
- "Which spelling or name for contested places or people?" Else the most common in English scholarship, the other said once.
WHAT I HAND ON MUST HOLD: coordinates and period borders (15), dates and name tags (19), pronunciations (21), looks and places (10, 11, 18), order and causes (5), conflicts left open, each entry's fact ids.
PER ITEM: no; one pass, updated.
IF MY ORDER CANNOT BE FILLED: "Date/place unknown or sources conflict." 6 must say "about", 15/18 must show it as uncertain or not at all.
WHAT GOES WRONG MOST: two people with one name merged (agent); impossible order or ages (code); wrong coordinates or modern borders on an old map (agent that looks, with a map); old/new calendar mix (agent); wrong pronunciation (only someone who hears).
WHEN SOMETHING BEFORE ME CHANGES: redo only entries tied to changed fact ids.
I COST: about 50-200 thousand tokens; no paid service; 5-10 minutes; light.
```

## 4 The question, angle and promise
I MAKE: one text, under 1 page: the question (1 sentence, can be answered), the angle (1 sentence), the promise the viewer hears in the first 30 s (1-2 sentences), the answer in 1-3 sentences with fact ids, what is left out, 3 working titles, target length in minutes. I first offer 3 candidates, then one is chosen.
I NEED BEFORE I START:
- MUST HAVE: the subject, in the user's words.
- MUST HAVE: a first reading of the subject: 1-2 pages, 20-40 rough facts with links, the disputes, the surprises (NOT IN THE LIST: a scouting round before the full sources and fact table).
- MUST HAVE: picture scout: per candidate, which archive film, photographs and documents seem to exist and be usable, counted roughly (NOT IN THE LIST).
- BETTER WITH: which videos already exist on this subject, their titles, angles and views (NOT IN THE LIST).
- BETTER WITH: who watches: channel, language, knowledge, earlier films (NOT IN THE LIST).
I CAN START WITH LESS IF: I have only the subject; candidates are then guesses, and the choice is redone after the scouting.
I WOULD ASK THE USER:
- Which of these 3 angles? Saves the most expensive redo of all. Assumed: the one with the strongest proof and pictures.
- For whom, how long, what language? Assumed: curious adults without prior knowledge, 12 minutes, the user's language.
- Anything to avoid or a view you hold? Assumed: neutral, no accusation beyond the sources.
WHAT I HAND ON MUST HOLD: a question the facts really answer; the answer itself (outline and thumbnail need it); limits of the subject; how sure the answer is (settled / disputed).
PER ITEM: no, one per film.
IF MY ORDER CANNOT BE FILLED: "the sources do not answer this" or "nothing can be shown". I return the nearest question that can be answered; the user confirms if his own angle must change.
WHAT GOES WRONG MOST:
- Too wide, or a topic instead of a question: an agent that reads.
- Promise larger than the answer: fact checker, fresh viewer.
- Dull to the intended audience: only the user.
WHEN SOMETHING BEFORE ME CHANGES: new facts that support the answer: keep all. A fact that overturns the answer: make again, and everything after me is in doubt. Wording of the title can change freely until the end.
I COST: small model work with a strong model, a few minutes; the scouting costs more than I do. Light on the PC.

## 5 The outline
I MAKE: one list: opening scene, 4-8 chapters, answer, close. Per chapter: id (C1...), the small question it answers, the question it opens next, 3-8 beats (id C1.B1..., one sentence each) with fact ids, its strongest picture, mood, target seconds and words.
I NEED BEFORE I START:
- MUST HAVE: question, angle, promise, answer and target length (4).
- MUST HAVE: fact table: id, one fact per row, source id, exact place in the source, sureness, disputed or not (2).
- MUST HAVE: time line, people (name, role, how to say it) and places (3).
- MUST HAVE: list of the strongest pictures and clips found so far, with id, what is seen, date, seconds, likely rights (NOT IN THE LIST as an early, unfinished list; 10, 11, 13 come later).
- BETTER WITH: scene material: who was where, what they saw, said and did, weather, objects, with sources (NOT IN THE LIST; a fact table usually loses it).
- BETTER WITH: narrator's real words per minute (NOT IN THE LIST before the voice).
I CAN START WITH LESS IF: half the fact table is there. I leave marked holes; order and lengths are redone when filled. Without pace I assume 165 words a minute.
I WOULD ASK THE USER: "Here is the film in 10 lines: is this the story you want?" Saves rewriting a script. Assumed: yes, go on.
WHAT I HAND ON MUST HOLD: every beat has a fact id or the mark "opinion/link"; seconds add up to the target; each chapter's turn; where the archive clip speaks; the heavy moments (music rests there); where the answer falls.
PER ITEM: no. One mind orders the whole; chapters cannot be outlined apart.
IF MY ORDER CANNOT BE FILLED: "chapter C4 lacks a fact for X" goes to research with an exact question; "no scene to open with" goes to research or 18 (rebuilt scene); "not enough for 12 minutes" goes to 4 / the user, to shorten.
WHAT GOES WRONG MOST:
- A list of facts in date order, no pull: an agent that reads.
- Answer given too early; two chapters saying the same: an agent.
- Beats without a fact id, wrong sum of seconds: code.
- The picture is thin in one chapter: an agent comparing with the picture list.
WHEN SOMETHING BEFORE ME CHANGES: one fact falls: only its beats, unless the chapter's turn stood on it. New question: all again. Lost picture: only the opening or the picture-led beats.
I COST: medium model work, strong model, several minutes; light on the PC.

## 6 The script
I MAKE: one text of 1,300-3,700 words, cut into numbered lines (S001..., 1-2 sentences, 5-30 words). Per line: chapter and beat id, who speaks (narrator / quote / archive clip), fact ids, sureness, reading notes (pause, stress, how to say a name). Quotes word for word; clip lines carry clip id and in/out seconds.
I NEED BEFORE I START:
- MUST HAVE: outline with beats and target words (5).
- MUST HAVE: fact table with source ids (2) and the saved source text around each fact, not only the row (1).
- MUST HAVE: exact quotes: original words, speaker, date, source, translation if any (NOT IN THE LIST as its own thing).
- MUST HAVE, if clips speak: written words of each clip with in/out to 0.1 s (NOT IN THE LIST; 22 covers only the narrator).
- BETTER WITH: voice sheet: tone, person (I / we / none), forbidden phrases, a sample the user likes (NOT IN THE LIST).
- BETTER WITH: narrator chosen, with measured pace.
- BETTER WITH: the pictures already in hand, so that I can point at them.
I CAN START WITH LESS IF: clips are not found yet: I write the line so that it stands without them. Lines pointing at a picture are redone if it is not found.
I WOULD ASK THE USER:
- Read it, or its first 45 seconds, before the voice is paid? Saves voice and all timing. Assumed: yes after the fact check passes.
- A film whose narration you like? Assumed: calm, plain, no "I".
WHAT I HAND ON MUST HOLD: lines with fixed ids that never get renumbered; fact ids on every claim; numbers and names in spoken form plus the written form for captions; marked pauses, rebuilt scenes and guesses said as such.
PER ITEM: no for the first draft: one writer, one voice. Repairs: yes, per line or chapter, with neighbours visible.
IF MY ORDER CANNOT BE FILLED: "beat C3.B2 has no source for what it says": to research; if nothing is found, the outline drops it. Too long: I name the beats to cut, 9 decides.
WHAT GOES WRONG MOST:
- Claim slightly stronger than its source: an agent with the source text (33).
- Missing ids, length, line too long: code.
- Machine-like phrases, flat rhythm: agent partly, the user best.
- Hard to say aloud: an agent that listens, after the voice.
WHEN SOMETHING BEFORE ME CHANGES: keep all lines not carrying the changed fact; repair those and neighbours. After the voice, each changed line costs new voice, times, shots and captions.
I COST: the most careful model work here, 2-3 rounds; light on the PC.

## 7 The shot list
I MAKE: one table, 80-250 rows. Per shot: id, script line id and the first and last word covered, planned seconds, what is seen (1 sentence), kind (10-13, 15-18), PROVES or SETS THE MOOD, asset id or an exact order, second choice, move, text on the picture, source label, "not the real thing" mark, sound (clip sound / silent), link to the next shot.
I NEED BEFORE I START:
- MUST HAVE: script that passed the fact check, with fixed line ids (6, 33).
- MUST HAVE: look and picture idea with its rules (8).
- MUST HAVE: catalogue of what was found: id, what is really seen, date, place, usable seconds in/out, size in pixels, rights state (NOT IN THE LIST as one catalogue across 10-13).
- MUST HAVE: what the drawing and map makers can do, with cost per shot (NOT IN THE LIST: a list of abilities and budget).
- BETTER WITH: time of every spoken word, to 0.1 s (22).
I CAN START WITH LESS IF: no voice yet: seconds from word count (165 a minute). Order and kinds stay; lengths and splits are redone with 22. No catalogue: I write orders, then bind them to what is found in a second round.
I WOULD ASK THE USER: do you own pictures or film of this? Saves search and rights. Assumed: none. Are generated pictures allowed? Assumed: drawings yes, false photographs no.
WHAT I HAND ON MUST HOLD: every spoken word covered once, no holes; for each maker his own orders, complete without reading the script; needed seconds plus 1 s spare at each end; free space for text.
PER ITEM: yes, per chapter, after one pass over the whole; shared: look, catalogue, list of pictures already used. Orders to makers: one per shot.
IF MY ORDER CANNOT BE FILLED: the maker returns shot id + "not found / not allowed / too small". I take the second choice, then another kind (map, document, drawing), then ask 6 to reword the line. 9 rules if a proof is lost.
WHAT GOES WRONG MOST:
- Holes, overlaps, repeats, too long on one picture: code.
- Picture illustrates a word, not the meaning; mood picture passes as proof: an agent that looks (34).
- Ten stills in a row, chapter all alike: code by kind, agent by eye.
WHEN SOMETHING BEFORE ME CHANGES: changed line: only its shots and the two at its edges. New voice timing: lengths by code, splits by me. New look: orders for made pictures again, archive choice stays.
I COST: large in words, medium model, some looking at pictures; light on the PC.

## 8 The picture idea and look of the film
I MAKE: one text page of rules plus 3-5 sample stills at 1920x1080: picture idea in one sentence and how it changes by chapter; colours (codes), fonts and sizes, map, chart, document and drawing style, treatment of archive (frame, grain, colour), text places, moves and joins allowed, how "not the real thing" looks, thumbnail direction.
I NEED BEFORE I START:
- MUST HAVE: question and angle (4), outline with moods and turns (5).
- MUST HAVE: 10-20 real pictures from the scouting, viewable, to see their colour, shape and quality (NOT IN THE LIST at this early point).
- MUST HAVE: what the picture machines can really draw and move (NOT IN THE LIST).
- BETTER WITH: the channel's existing look, logo, fonts (NOT IN THE LIST).
- BETTER WITH: the script; style examples the user likes.
I CAN START WITH LESS IF: I have only the question and era: I fix colours and fonts. The picture idea is redone if the outline does not carry it.
I WOULD ASK THE USER:
- Which of 2-3 sample sets? Saves redrawing up to a hundred made shots. Assumed: the most readable.
- Do you have a channel look or a film to resemble? Assumed: none, own calm look.
WHAT I HAND ON MUST HOLD: values, not adjectives: colour codes, pixel sizes, seconds, safe areas (captions and player bar kept free); one example per kind of shot; fonts with licence and all needed letters; the settings or reference picture for drawings so that people and places stay alike.
PER ITEM: no. Samples: one per kind of shot, sharing the same rules.
IF MY ORDER CANNOT BE FILLED: "this idea needs drawings nobody here can make": I choose a simpler idea; if the user asked for that style, he chooses.
WHAT GOES WRONG MOST:
- Rules too vague, each maker differs: an agent looking at shots side by side.
- Text too small on a phone, weak contrast: code, and an agent on a small copy.
- Picture idea forgotten after chapter 2: an agent on the shot list.
- Ugly or not his taste: only the user.
WHEN SOMETHING BEFORE ME CHANGES: script changes: keep all. Outline changes: check the idea's steps by chapter. New angle: the idea again, colours and fonts may stay.
I COST: small model work, a few test pictures (perhaps a paid service), minutes; light to medium on the PC.

## 9 The director
I MAKE: decisions, not material: one film brief (1 page: question, answer, feeling, length, look, limits, budget), then at each gate a list: "accepted" or "change <id>: what, why, who". Also one record of decisions, versions and what is out of date (NOT IN THE LIST).
I NEED BEFORE I START:
- MUST HAVE: subject, the user's wishes and limits.
- MUST HAVE: budget: money, paid services allowed, time, disk space (NOT IN THE LIST).
- MUST HAVE: which makers exist and what each can and cannot do (NOT IN THE LIST).
- MUST HAVE at each gate: the thing itself, viewable or readable, plus the check reports with ids and seconds (33-38).
- BETTER WITH: earlier films and what the user disliked (NOT IN THE LIST).
I CAN START WITH LESS IF: I have only the subject; I assume the rest, write the assumptions down, and redo the brief after the angle is chosen.
I WOULD ASK THE USER, bundled in as few stops as possible:
- Angle, length, language, budget (start). Assumed: 12 minutes, only free sources.
- Script and look sample (before money is spent). Assumed: approved if checks pass, but paid services wait for his yes.
- Final film. No assumption: he publishes.
WHAT I HAND ON MUST HOLD: one current version of every thing; orders with ids; a reason for each change; which fault matters most; who wins when two needs clash: truth, then rights, then clarity, then beauty.
PER ITEM: no. One director for the film; one short decision per gate: angle, outline, script, look + shot list, rough cut, final cut.
IF MY ORDER CANNOT BE FILLED: a maker says so with id, reason and a replacement. I accept it, change the nearest earlier thing, or go to the user if promise, cost or length changes. After 2 failed rounds on the same item I must drop or replace it.
WHAT GOES WRONG MOST:
- Endless rounds: code counting them.
- Late change breaks finished work unnoticed: code comparing versions.
- Judging from reports without watching: an agent that looks and listens, to the whole film in order.
- Good parts, dull whole: fresh viewer (36), finally the user.
WHEN SOMETHING BEFORE ME CHANGES: keep the brief unless the question changes; I name everything that hangs on the changed thing and only that is made again.
I COST: strong model, little text but called 6-10 times; watching the cuts costs most. Light on the PC.

## 10 archive film
```
I MAKE: clips, one per archive shot: the video file plus a note (id, shot id, in/out seconds in the original, what it shows, real date and place, holding archive, page link, licence, its own sound yes/no)
I NEED BEFORE I START:
 - shot list: shot id, the words, seconds wanted, PROVES or MOOD, person/place/date to be shown - MUST HAVE
 - time line, people and places with other names and spellings, in the original language too - MUST HAVE
 - film archives I can search and fetch from, and eyes to watch what comes back (NOT IN THE LIST) - MUST HAVE
 - the sources (where footage is mentioned) - BETTER WITH
 - look: frame shape, black bars or crop, smallest height, colour - BETTER WITH
I CAN START WITH LESS IF: I have only subject, time line and names: I make a "what exists" list. Picking in/out points is redone once the shot list and word times are there.
I WOULD ASK THE USER:
 - Will the video earn money? Saves picking material that is non-commercial only. Assume yes.
 - May you pay for archive licences, how much? Assume nothing.
 - Do you own any footage or know a collection? Assume no.
 - Is "fair use" of short clips acceptable to you? His risk. Assume only free or openly licensed.
WHAT I HAND ON MUST HOLD: usable length, spare seconds each side, width x height, frame rate, licence with credit wording and saved proof, evidence for what it shows, sound and words spoken in it, watermarks
PER ITEM: yes: one search per subject/event, serving several shots; shares the found-footage pool and rights rules
IF MY ORDER CANNOT BE FILLED: per shot: "none exists / exists but not usable / costs X", with the nearest thing I have. The shot list changes the picture (photo, map, rebuilt scene); if the outline or script leans on seeing it, the script changes.
WHAT GOES WRONG MOST: wrong event, year or place shown as real (agent that looks, with the archive's description; not always certain); re-upload with false licence (agent); too low resolution, too short (code); watermark (agent)
WHEN SOMETHING BEFORE ME CHANGES: the pool and proofs stay; new in/out points for new word times; new search only for new subjects
I COST: much model work (looking at footage); licences possibly paid; 20-60 minutes; big downloads, 1-3 GB
```

## 11 photographs
```
I MAKE: pictures, one per photo shot: original file at full size plus note (id, shot id, caption from the holder, date, place, people left to right, author, archive, link, licence)
I NEED BEFORE I START:
 - shot list with shot id, subject, PROVES or MOOD, seconds on screen - MUST HAVE
 - people and places with dates of life and other spellings - MUST HAVE
 - photo archives and web image search, and eyes (NOT IN THE LIST) - MUST HAVE
 - look and the kind of move planned (zoom needs more pixels) - BETTER WITH
I CAN START WITH LESS IF: names and time line only: collect per person and place; assignment to shots and resolution check redone later
I WOULD ASK THE USER:
 - Money-earning video? Paid photos allowed? Assume yes / no.
 - Own photos? Assume none.
 - May restored or colourised versions be used? Assume no.
WHAT I HAND ON MUST HOLD: pixel size, where the face or important part is (for crop and moves), the free area for text, what is proven and what only claimed, credit line, licence proof
PER ITEM: yes: one search per person/place/object; shares pool and rights rules
IF MY ORDER CANNOT BE FILLED: "no usable photo of X at date Y"; shot list picks a drawing, document or map, or a stand-in marked as not the real thing
WHAT GOES WRONG MOST: wrong person with the same name, wrong year, AI or edited image (agent, sometimes unsure); too small (code); same photo used twice (code); false licence (agent)
WHEN SOMETHING BEFORE ME CHANGES: pool stays; new crops, new assignment; search only new names
I COST: medium model work; 10-30 minutes; light on the PC
```

## 12 stock footage
```
I MAKE: clips for MOOD shots only: file plus note (id, shot id, seconds, what it shows, site, link, licence)
I NEED BEFORE I START:
 - shot list: which shots are mood, the feeling and thing wanted, seconds - MUST HAVE
 - stock library with search and download, and eyes (NOT IN THE LIST) - MUST HAVE
 - period and country of the story, so nothing modern or foreign slips in - MUST HAVE
 - colour look, frame size - BETTER WITH
I CAN START WITH LESS IF: the chapter moods from the outline: collect a pool; pick per shot later
I WOULD ASK THE USER: paid stock subscription? Assume free libraries only. Are AI-made stock clips acceptable? Assume no.
WHAT I HAND ON MUST HOLD: "not the real thing" flag, usable seconds, size, licence, whether faces or brands are recognisable
PER ITEM: yes: one search per mood or motif; shares pool and look
IF MY ORDER CANNOT BE FILLED: I say so; director or shot list swaps for a still, map or drawing
WHAT GOES WRONG MOST: anachronism, wrong country, looks like proof when it is not, generic repeats (agent that looks); short or small (code)
WHEN SOMETHING BEFORE ME CHANGES: pool stays; re-cut lengths
I COST: light to medium; free or subscription; 10-20 minutes; downloads under 1 GB
```

## 13 documents and pages to be shown
```
I MAKE: pictures, one per document: page image or capture at high resolution plus note (id, source id, fact ids, page number, the exact sentence in original wording and its box in pixels, translation, link, capture date, licence)
I NEED BEFORE I START:
 - the sources as saved files with links, not just summaries - MUST HAVE
 - fact table linking each fact to source, page and exact quote - MUST HAVE
 - shot list naming which facts get a document on screen - MUST HAVE
 - a way to render pages, capture web pages, read scans, fetch originals (NOT IN THE LIST) - MUST HAVE
 - look, frame shape - BETTER WITH
I CAN START WITH LESS IF: fact table and sources only: capture the key documents of the angle; trim later
I WOULD ASK THE USER: Do you have papers or books to scan yourself? May a later reprint or our own re-typeset quote stand in, marked? Assume only marked.
WHAT I HAND ON MUST HOLD: exact sentence and box, whether original or copy, translation, printed source line, readable text size
PER ITEM: yes: one per document; several marks may share one page; shares look
IF MY ORDER CANNOT BE FILLED: "original not reachable / paywalled / sentence does not say that"; fact table and script must change, or show the source line as text instead
WHAT GOES WRONG MOST: sentence not actually on the page, or cut from its context (agent); wrong box (code and agent); unreadable (agent)
WHEN SOMETHING BEFORE ME CHANGES: captures stay; new marks and boxes when facts or script change
I COST: medium; 10-30 minutes; light; paid articles possible
```

## 14 the rights list
```
I MAKE: a table, one row per outside thing: id, kind, shot id, author, holder, licence and version, commercial use, changes allowed, credit wording, link, saved proof of the licence page with date, price paid, risk (free / fair-use claim / unclear / not allowed)
I NEED BEFORE I START:
 - every outside item with its note: 10, 11, 12, 13, and also map base data, chart data, fonts, music, effects, archive sound, quotes, AI voice terms - MUST HAVE
 - the user's choices: earning money, fair use or not, budget - MUST HAVE
 - the licence pages as readable files (web) (NOT IN THE LIST) - MUST HAVE
 - where and in which countries it will be published - BETTER WITH
 - length of each use in the cut - BETTER WITH (MUST HAVE for fair-use items)
I CAN START WITH LESS IF: the rules alone ("what is allowed"), handed to all finders before they search; rows are added as items arrive
I WOULD ASK THE USER: earns money? accept fair-use risk? permission letters he holds? Assume yes / no / none.
WHAT I HAND ON MUST HOLD: exact credit lines for description and on-screen, list of items to replace, share-alike duties
PER ITEM: yes: one row per item; shares the rules. I am one list.
IF MY ORDER CANNOT BE FILLED: "item X may not be used"; its finder replaces it, else shot list changes
WHAT GOES WRONG MOST: licence assumed from a re-upload (agent); items missing from the list (code, comparing with the cut); share-alike or non-commercial missed (code); real legal risk: only the user can accept
WHEN SOMETHING BEFORE ME CHANGES: rows stay; drop unused ones, check new ones
I COST: light model work; a few minutes; no paid service; not heavy
```

## 15 maps
```
I MAKE: one moving-map clip per map shot (wide 16:9, 3-20 s, no sound), plus its editable map data (places, borders, routes, year, camera path, label list).
I NEED BEFORE I START:
 Map shot list: id, length in s, the exact words spoken, what must be seen change - MUST HAVE
 Places from the time line: id, name as of that year, coordinates, date, route order, how certain, source ids - MUST HAVE
 Historic borders and coastlines for the year, as geographic data with licence (NOT IN THE LIST) - MUST HAVE for border claims
 Look sheet: colours, fonts, map style, safe areas, frame rate and size - MUST HAVE
 Word times in ms, so a route arrives when the place is named - BETTER WITH
 A map drawing machine and elevation/base map data (NOT IN THE LIST) - MUST HAVE
I CAN START WITH LESS IF: I have places and estimated length (words / 2.8 per s). Camera and route timing are redone after the voice.
I WOULD ASK THE USER: "Modern or period country names?" saves relabelling (assume period, modern in small type). "Any disputed borders to show your way?" (assume shown dashed, as disputed, no side taken).
WHAT I HAND ON MUST HOLD: shot id, length, event times (s), each label and where it sits, source ids, licences, "approximate" flag, empty zones for tags.
PER ITEM: yes: one per map shot; they share base map, style and projection.
IF MY ORDER CANNOT BE FILLED: "Place/border unknown for that year: ids". Fact table or time line adds it, or shot list swaps the picture.
WHAT GOES WRONG MOST: wrong year's border (agent with sources); wrong coordinates (code against a gazetteer); labels overlap or too small (code, looking agent); too fast to follow (looking agent, user).
WHEN SOMETHING BEFORE ME CHANGES: timing change: re-time only. Place change: that map. Look change: re-render all, keep data.
I COST: about 5-20k tokens a map; base data free; 1-5 min render each, heavy on the PC.
```

## 16 charts
```
I MAKE: one animated chart clip per chart shot (16:9, 4-15 s) plus its data table and spec.
I NEED BEFORE I START:
 Chart shot: id, length, the one sentence the chart must prove - MUST HAVE
 The full data series as numbers: value, unit, year, source id and page, not only the number spoken - MUST HAVE (NOT IN THE LIST as a data table; the fact table holds single facts)
 Comparability notes: definitions changed, money adjusted or not, gaps - MUST HAVE
 Look sheet: colours and what each means, fonts - MUST HAVE
 Word times of the key figure - BETTER WITH
I CAN START WITH LESS IF: I have the series and an estimated length; timing is redone later.
I WOULD ASK THE USER: "Which currency and units?" (assume US dollars, today's value stated on screen, metric).
WHAT I HAND ON MUST HOLD: shot id, length, reveal times, the numbers shown, unit, printed source line, caveat.
PER ITEM: yes: one per chart; share style and colour meaning.
IF MY ORDER CANNOT BE FILLED: "No series behind this sentence / sources disagree". Research finds it, or the script weakens the sentence.
WHAT GOES WRONG MOST: typed number differs from source (code); cut axis or unfair comparison (checking agent); unreadable on a phone (looking agent); chart shows something other than what is said (agent).
WHEN SOMETHING BEFORE ME CHANGES: timing: re-time. A number: that chart. Look: re-render, keep tables.
I COST: 3-10k tokens a chart; no paid service; under 2 min render, light.
```

## 17 document shots with the marked sentence
```
I MAKE: one clip per shot (16:9, 4-12 s): the real page, camera push-in, the sentence highlighted as it is spoken.
I NEED BEFORE I START:
 The real page as image or PDF page, at least 2000 px wide (from component 13) - MUST HAVE
 The exact sentence in the original wording, page number, fact id - MUST HAVE
 The box of each line of that sentence on the page (text reading / OCR with positions) (NOT IN THE LIST) - MUST HAVE
 Translation, if not English, marked as translation - MUST HAVE in that case
 Name, date and author of the document; rights note - MUST HAVE
 Word times of the quote - BETTER WITH
I CAN START WITH LESS IF: I have page and sentence; highlight timing is redone after the voice.
I WOULD ASK THE USER: "Do you own copies of any documents?" saves searching (assume no).
WHAT I HAND ON MUST HOLD: shot id, length, highlight start and end (s), quoted words, source line, rights status, free zone for tags.
PER ITEM: yes: one per shot; share highlight style and source line.
IF MY ORDER CANNOT BE FILLED: "Only a retelling exists, not the page" or "sentence not on this page". Fact check corrects the source; I never typeset a fake page. Director may allow a quote card marked as text.
WHAT GOES WRONG MOST: highlight on wrong lines (looking agent); words differ from script quote (code); scan unreadable (looking agent); meaning cut out of context (agent reading the whole page).
WHEN SOMETHING BEFORE ME CHANGES: timing: re-time. Sentence: new boxes. Page replaced: redo the shot.
I COST: 3-8k tokens with vision; under 1 min render, light.
```

## 18 rebuilt scenes
```
I MAKE: per shot, a drawn picture or short animated clip (16:9, 3-10 s), in separate layers, visibly marked "Reconstruction".
I NEED BEFORE I START:
 Shot: id, length, words spoken, proof or mood - MUST HAVE
 Scene sheet: who, where, when, time of day, what happens, each detail marked known (source id) or unknown (NOT IN THE LIST) - MUST HAVE
 Reference pictures of people, clothes, buildings, objects of that date (NOT IN THE LIST) - MUST HAVE for real people and places
 One look sheet and recurring character/place sheets (NOT IN THE LIST) - MUST HAVE
 A drawing or image-making machine (NOT IN THE LIST) - MUST HAVE
I CAN START WITH LESS IF: I have the look and scene sheet; rough sketches first. Finals wait for references and approved characters.
I WOULD ASK THE USER: "Which of these 2-3 styles?" saves redoing every scene (assume flat, plainly drawn, not photo-like). "May real people be shown with faces?" (assume simple, from behind or silhouette where unsure).
WHAT I HAND ON MUST HOLD: shot id, length, layers, what is sourced and what invented, the mark, free zones.
PER ITEM: yes: one per shot; share characters, places, style.
IF MY ORDER CANNOT BE FILLED: "No source says what this looked like" or "would show something unproven (a violent or private act)". Shot list picks another picture.
WHAT GOES WRONG MOST: invented detail presented as fact (checking agent against scene sheet); character changes between shots, broken hands, wrong period (looking agent); ugly or childish (only the user).
WHEN SOMETHING BEFORE ME CHANGES: timing: keep picture. Fact: redraw that layer. Style: all again.
I COST: the dearest of mine: 10-40k tokens drawn by code, or paid image generation; 5-20 min a scene; heavy if rendered locally.
```

## 19 text on the picture (tags, dates, quotes, titles)
```
I MAKE: a list of text items (type, exact words, start and end s, position, shot id) and their transparent animated layers.
I NEED BEFORE I START:
 Script and shot list with ids - MUST HAVE
 Names, roles, dates, places spelled as in the fact table - MUST HAVE
 Word times in ms - MUST HAVE for timing
 The finished picture per shot, or its free zones - MUST HAVE (NOT IN THE LIST)
 Look sheet: fonts, sizes, colours, caption area kept free - MUST HAVE
 Source and credit line per shot - MUST HAVE
I CAN START WITH LESS IF: words only from script and facts; timing and position redone on the rough cut.
I WOULD ASK THE USER: "Channel font or colours?" (assume one clean font, white with dark backing). "Date format?" (assume 12 March 1921).
WHAT I HAND ON MUST HOLD: every string with its fact id, times, box on screen.
PER ITEM: yes: one per text item (maybe 60-200); share style; done as one list.
IF MY ORDER CANNOT BE FILLED: "No room / shot too short to read (under 1 s per 3 words)". Shot list lengthens or director drops the text.
WHAT GOES WRONG MOST: typos, name mismatch (code); covers a face or captions (looking agent); too short to read (code).
WHEN SOMETHING BEFORE ME CHANGES: new voice: re-time by word ids. New picture: re-place. Wording: that item.
I COST: 10-20k tokens in all; no service; minutes, light.
```

## 20 the thumbnail
```
I MAKE: 3 candidate pictures, 1280x720, under 2 MB, at most 5 words, editable layers.
I NEED BEFORE I START:
 Working title, question and promise - MUST HAVE
 The answer, so it is not given away - MUST HAVE
 The strongest real pictures of the film, high resolution, with rights (cleared for thumbnail use) - MUST HAVE
 Look sheet - BETTER WITH
 What similar videos' thumbnails look like (web) (NOT IN THE LIST) - BETTER WITH
I CAN START WITH LESS IF: title and subject only, as sketches; picture swapped in once footage is found.
I WOULD ASK THE USER: "Pick one of three" (assume the first ranked). "A face or logo of yours?" (assume none).
WHAT I HAND ON MUST HOLD: file, words on it, pictures used with rights, reconstruction flag, which title it pairs with.
PER ITEM: no: one job, 3 variants.
IF MY ORDER CANNOT BE FILLED: "No usable picture". Photo maker searches again, or I draw and it must not look like a real photo.
WHAT GOES WRONG MOST: promises what the film does not show (agent); unreadable at phone size (looking agent); dull (only user, or click numbers later).
WHEN SOMETHING BEFORE ME CHANGES: title: new words only. Angle: all again.
I COST: 10-20k tokens with vision; image generation optional paid; minutes, light.
```

## 21 The voice
```
I MAKE: sound. One WAV per script paragraph (15-60 s, 48 kHz mono) from a voice service, plus a take sheet: paragraph id, exact text sent, spoken form, length in s.
I NEED BEFORE I START:
 - script split into paragraphs with fixed ids, narrator words apart from clips, quotes and chapter titles: MUST HAVE
 - facts checked and script frozen: BETTER WITH
 - pronunciation list: every name, place, foreign word, year, number, abbreviation, written as it is said: MUST HAVE (NOT IN THE LIST)
 - one chosen voice, language/accent, pace (150-185 words/min): MUST HAVE (NOT IN THE LIST)
 - delivery marks per paragraph (calm, heavy, question, pause in s): BETTER WITH (NOT IN THE LIST)
 - ears to check the takes: MUST HAVE (NOT IN THE LIST)
I CAN START WITH LESS IF: the script is a draft. I voice one 30 s sample to fix voice and pace. Draft takes are redone for every changed paragraph.
I WOULD ASK THE USER:
 - Which of 3 samples? Saves re-voicing everything. Else: a calm mid-low voice, about 165 words/min.
 - Is paying for the service fine, up to what sum? Else: I stop before paying.
 - How do you say the hard names? Else: the sources' own language or a dictionary, flagged.
WHAT I HAND ON MUST HOLD: files named by paragraph id; text as written beside text as spoken; length; voice and settings, so a retake matches.
PER ITEM: yes, one job per paragraph; they share voice, settings, pronunciation list.
IF MY ORDER CANNOT BE FILLED: "name or line X cannot be said right after 3 tries". The script maker rewords it, or the user gives the pronunciation. "Service unavailable or over budget": the director and user.
WHAT GOES WRONG MOST: wrong names (listener, user); years and numbers misread, skipped or doubled words (code with speech-to-text); tone drifting between takes (listener, user); clipped starts (code). Whether it sounds good: only the user.
WHEN SOMETHING BEFORE ME CHANGES: changed paragraph: remake only that one. Changed voice or pace: all. Changed order: nothing remade.
I COST: paid service, 1,300-3,700 words (about 8,000-23,000 characters) plus retakes; 5-20 min; little model work; light.
```

## 22 The time of every spoken word
```
I MAKE: a list per paragraph: word id, word as in the script, start and end in s from the take's start (0.05 s), confidence.
I NEED BEFORE I START:
 - the accepted voice takes: MUST HAVE
 - the exact script text and spoken forms: MUST HAVE
 - a speech-to-text / alignment tool: MUST HAVE (NOT IN THE LIST)
I CAN START WITH LESS IF: there is no voice yet: estimate at 165 words/min, marked ESTIMATE. All shot times and cue points are then redone.
I WOULD ASK THE USER: nothing.
WHAT I HAND ON MUST HOLD: script word ids, so shot list, text, captions and music cues point at words, not seconds; pauses over 0.4 s; a list of mismatches between heard and written.
PER ITEM: yes, per take; they share the tool.
IF MY ORDER CANNOT BE FILLED: "words do not match the take": the voice is retaken. Code turns paragraph times into film times once the order and gaps are known from the rough cut.
WHAT GOES WRONG MOST: names and numbers misaligned (code, by comparing texts); timing drift after a long pause (code).
WHEN SOMETHING BEFORE ME CHANGES: keep untouched paragraphs; realign retaken ones only.
I COST: no paid service if run locally; 3-15 min; heavy on the PC.
```

## 23 The music
```
I MAKE: a cue list (cue id, from word id to word id, mood, energy 1-3, track, start offset, rests) and the licensed audio files. Tracks are picked from a library, not invented.
I NEED BEFORE I START:
 - outline with chapters and mood of each, heavy moments marked: MUST HAVE
 - picture idea and tone: BETTER WITH
 - word times: MUST HAVE for final cue points
 - times of archive clips and quotes: MUST HAVE
 - a music library with licence terms: MUST HAVE (NOT IN THE LIST)
 - ears, or a tool giving tempo, energy, vocals: MUST HAVE (NOT IN THE LIST)
I CAN START WITH LESS IF: only the outline: pick tracks and moods; redo all cue points later.
I WOULD ASK THE USER:
 - Free-with-credit or paid library? Else: free, commercial use and monetising allowed.
 - A reference mood or channel? Else: restrained, instrumental.
WHAT I HAND ON MUST HOLD: per cue: file, in/out, fades, licence, credit line, link (for rights list and credits); tracks long enough or loop points.
PER ITEM: yes, one choice per chapter (4-8 cues); they share one sound family.
IF MY ORDER CANNOT BE FILLED: "no licensed track for this mood": director changes the mood or allows silence.
WHAT GOES WRONG MOST: copyright claim despite licence (user, after upload); vocals or busy melody under narration, mood wrong (listener, user); no rest at heavy moments (code against marks).
WHEN SOMETHING BEFORE ME CHANGES: keep tracks and moods; move cue points. New chapter: one new cue.
I COST: little model work; 10-30 min; library may be paid; light.
```

## 24 The sound effects and room tone
```
I MAKE: an effect list (id, word id or shot id, offset in s, file, level hint) and audio files; 5-25 effects and 1-4 room tones.
I NEED BEFORE I START:
 - shot list with what is seen and moving (map line, paper, rebuilt scene): MUST HAVE
 - word times: MUST HAVE
 - rebuilt scenes and moves, with the second of each event: BETTER WITH
 - effect library with licences: MUST HAVE (NOT IN THE LIST)
 - ears: MUST HAVE (NOT IN THE LIST)
I CAN START WITH LESS IF: script and outline only: gather likely sounds; placement is redone.
I WOULD ASK THE USER: Effects sparing or rich? Else: sparing. No effect that pretends to be a real recording of the event.
WHAT I HAND ON MUST HOLD: exact hit point inside each file, placement, licence, credit, "made sound, not a recording".
PER ITEM: yes, per effect; they share the library and level.
IF MY ORDER CANNOT BE FILLED: drop that effect and tell the director.
WHAT GOES WRONG MOST: late by a few frames (code with hit points); cartoonish or repeated (listener, user); misleading realism (checker).
WHEN SOMETHING BEFORE ME CHANGES: keep files; move placements; new shots need new picks.
I COST: little model work; 10-20 min; free or paid library; light.
```

## 25 The sound of the archive clips
```
I MAKE: a trimmed WAV per used clip that speaks or sounds, with its transcript and word times.
I NEED BEFORE I START:
 - the archive film files with original sound: MUST HAVE
 - which sentence or moment the script uses, with in/out to 0.1 s: MUST HAVE (NOT IN THE LIST as a clip-quote choice; it must be made before the script is final)
 - rights verdict per clip, audio included: MUST HAVE
 - speaker, date, source: MUST HAVE
 - speech-to-text and ears: MUST HAVE (NOT IN THE LIST)
I CAN START WITH LESS IF: only links or descriptions: list candidates; cuts wait for the files.
I WOULD ASK THE USER: Do you have recordings of your own? May rough sound stay, with captions? Else: only cleared public recordings; yes.
WHAT I HAND ON MUST HOLD: clip id, in/out in the original, exact words, translation if foreign, noise level, source line.
PER ITEM: yes, per clip; they share target loudness and cleaning rules.
IF MY ORDER CANNOT BE FILLED: "clip says something else / unintelligible / not cleared": script maker changes to a quote read as text on screen. Never imitate the person's voice.
WHAT GOES WRONG MOST: cut mid-word (code); words or speaker misattributed (checker with ears); music inside the clip causing claims (listener, user); cleaning that distorts (listener, user).
WHEN SOMETHING BEFORE ME CHANGES: keep trims whose clip and words stay.
I COST: speech-to-text on the PC (heavy), 2-5 min per clip; no paid service unless the archive charges.
```

## 26 The sound mix
```
I MAKE: one stereo WAV the exact length of the cut (48 kHz), about -14 LUFS, peak under -1 dB, plus a mix sheet (every sound: file, film time, gain, fades).
I NEED BEFORE I START:
 - rough cut timeline with the film time of every shot, chapter gap and clip: MUST HAVE
 - voice takes, clip sounds, music cues, effects, room tone: MUST HAVE
 - word times in film time: MUST HAVE (for ducking music)
 - ears: BETTER WITH (NOT IN THE LIST)
I CAN START WITH LESS IF: voice alone gives a timing track for the rough cut; the full mix is made again after.
I WOULD ASK THE USER: After a 60 s sample: is the music too loud? Saves a full redo. Else: music about 20 dB under the voice.
WHAT I HAND ON MUST HOLD: the WAV, the sheet, measured loudness and peaks, separate voice/music/effects tracks so one can be changed.
PER ITEM: no; one mix, though rendered in chapters.
IF MY ORDER CANNOT BE FILLED: "clip and narration overlap" or "gap too short": the rough cut or script changes.
WHAT GOES WRONG MOST: music masking words (code partly, by speech-to-text on the mix; user); clip far louder than voice, clipping, clicks at joins (code); heavy moment not left to rest (code against marks).
WHEN SOMETHING BEFORE ME CHANGES: the sheet is re-run: keep gains, move times. Cheap if times are tied to word ids.
I COST: mostly code; 3-10 min per full render; medium on the PC; no paid service.
```

## 27 the rough cut
```
I MAKE: one watchable, low-resolution video (narration plus one picture per shot, placeholders allowed, no music) and its edit list: shot id, word ids covered, start/end in frames, file, in-point, status real/placeholder.
I NEED BEFORE I START:
MUST HAVE: narration audio, final takes, one file or chapter files (21)
MUST HAVE: start/end of every spoken word, within 0.05 s (22)
MUST HAVE: shot list with stable ids, each tied to word ids, not seconds (7)
MUST HAVE: the frame: 1920x1080, one frame rate (I assume 30) (8)
BETTER WITH: picture files named by shot id (10-18); else grey cards with the description
BETTER WITH: length and place of each archive sound clip, which pauses the narrator (25)
BETTER WITH: intended gaps at chapter turns and heavy moments (9)
I CAN START WITH LESS IF: a machine-read voice and estimated word times; all timing is redone with the real voice.
I WOULD ASK THE USER: "Do you want to watch the rough version before finishing?" Saves finishing a wrong film. No answer: a fresh viewer (36) watches, I go on.
WHAT I HAND ON MUST HOLD: edit list by ids, chapter start times, placeholders and too-short clips listed, total length.
PER ITEM: yes: one placement per shot; shots share the clock and frame. Assembly is one job.
IF MY ORDER CANNOT BE FILLED: "Shot S has no picture / its clip is 3 s for 7 s of words." Shot list (7) splits or re-pictures it; if the words are unfilmable, the script (6).
WHAT GOES WRONG MOST: picture late or early against the word (code); clip frozen or looped (code); wrong file in shot (agent that looks); dull stretches (agent, user).
WHEN SOMETHING BEFORE ME CHANGES: new picture: swap one shot. New words: that chapter's voice, times and shots; later chapters just shift.
I COST: little model work; no paid service; 5-20 minutes of low-resolution render, medium-heavy.
```

## 28 the final cut
```
I MAKE: the finished picture timeline: every shot at full quality with moves, transitions, text layers and chapter cards, locked in frames, ready to join the mix.
I NEED BEFORE I START:
MUST HAVE: rough cut and edit list (27)
MUST HAVE: all pictures at 1920x1080 or larger; no placeholders (10-18)
MUST HAVE: text items: words, shot id, word it appears on, position zone (19)
MUST HAVE: move per still (29)
MUST HAVE: look rules: fonts, colours, transitions, grade, how unreal pictures are marked (8)
MUST HAVE: fixes from fact, picture and rights checks and fresh viewer (33-37)
BETTER WITH: music hit points and chapter rests (23)
BETTER WITH: where faces and key detail sit in each picture, so text covers nothing (NOT IN THE LIST)
I CAN START WITH LESS IF: one finished chapter; others follow. If the look changes, all re-render.
I WOULD ASK THE USER: "Anything to change after watching?" Saves a second full render. No answer: proceed.
WHAT I HAND ON MUST HOLD: locked length, chapter times, what is on screen at each second with file id, printed source and mark.
PER ITEM: yes: one render per chapter (or shot); shared look and clock.
IF MY ORDER CANNOT BE FILLED: "Picture too small / unmarked rebuild / text does not fit." To the picture's maker (10-18), 19 or 8.
WHAT GOES WRONG MOST: text covering faces, unreadably brief, overflowing (agent that looks; duration by code); black or flash frames (code); missing source line (code); tasteless pacing (user).
WHEN SOMETHING BEFORE ME CHANGES: keep untouched chapters; re-render only changed ones; a length change moves music, mix, captions, chapters.
I COST: little model work; 30-90 minutes render; heavy on the PC.
```

## 29 the moves on still pictures
```
I MAKE: one move per still: start box, end box, duration, easing (text); not a clip.
I NEED BEFORE I START:
MUST HAVE: the still and its pixel size (11, 13)
MUST HAVE: seconds the shot lasts, from word times (22, 27)
MUST HAVE: what the words point at, as a box or description, with the word it is named on (7)
MUST HAVE: whether it is proof or mood (7): proof must not crop away context that changes meaning
BETTER WITH: face and text boxes found by an eye (NOT IN THE LIST)
BETTER WITH: move style (8), neighbouring moves
I CAN START WITH LESS IF: a gentle centre zoom for all; redone for key shots.
I WOULD ASK THE USER: nothing.
WHAT I HAND ON MUST HOLD: shot id, both boxes in pixels, what stays visible, any enlargement beyond 100%.
PER ITEM: yes: one per still; share style, speed limit and variety rule.
IF MY ORDER CANNOT BE FILLED: "Too small to push in on the detail." 11/13 finds a larger scan, or 7 drops the detail.
WHAT GOES WRONG MOST: heads cut off, target missed (agent that looks); soft from over-enlarging, too fast (code); seasick sameness (agent, user).
WHEN SOMETHING BEFORE ME CHANGES: new duration: keep boxes, retime. New picture: redo.
I COST: one look per still; no paid service; light.
```

## 30 the captions
```
I MAKE: a caption file (SRT) in the narration language: lines of at most 42 characters, two lines, 1-6 s each.
I NEED BEFORE I START:
MUST HAVE: the text as actually spoken, with correct spelling of names and figures (6)
MUST HAVE: word times on the final timeline (22, moved by 28)
MUST HAVE: transcript and times of archive clips and quotes with their own voice (25) (NOT IN THE LIST as a transcript)
BETTER WITH: where on-picture text sits low (19)
I CAN START WITH LESS IF: narrator only; add clip speech and retime after the lock.
I WOULD ASK THE USER: "Other languages too?" Saves a later pass. No answer: one language.
WHAT I HAND ON MUST HOLD: timed lines matching the final file.
PER ITEM: no (one per language).
IF MY ORDER CANNOT BE FILLED: "Clip speech cannot be made out." 25 or 10 supplies a transcript, or it is marked inaudible.
WHAT GOES WRONG MOST: drift (code); written script differs from spoken audio, misheard names (agent that listens); bad line breaks (agent).
WHEN SOMETHING BEFORE ME CHANGES: text kept, times recomputed; changed sentences redone.
I COST: trivial; code; light.
```

## 31 description, chapters, source list and credits
```
I MAKE: text: description (under 5,000 characters) with timestamped chapters (first at 0:00), public source list, credits, and an end credit card if the licences require on-screen credit.
I NEED BEFORE I START:
MUST HAVE: title and promise (4), chapter names (5)
MUST HAVE: chapter start times from the locked cut (28)
MUST HAVE: sources with author, title, date, public address (1), and which were actually used (2)
MUST HAVE: per asset actually on screen or heard: maker, licence, exact required credit wording (14, 35)
BETTER WITH: list of rebuilt or generated pictures, for the disclosure
I CAN START WITH LESS IF: everything but times and credits; those after the lock.
I WOULD ASK THE USER: "Links, sponsor or channel text to include?" and "Name to credit?" No answer: none.
WHAT I HAND ON MUST HOLD: paste-ready text; disclosure of synthetic voice or pictures; a separate full list address if too long.
PER ITEM: no.
IF MY ORDER CANNOT BE FILLED: "Asset has no credit or licence." 14 supplies it, or the cut (28) replaces the asset. A list too long needs a web page (NOT IN THE LIST).
WHAT GOES WRONG MOST: missing or surplus credit (code, comparing used ids with rights list); wrong times (code); dead links (web); private file paths leaking (code).
WHEN SOMETHING BEFORE ME CHANGES: regenerate; near free.
I COST: little; light.
```

## 32 the final video file
```
I MAKE: one MP4 (H.264, 1920x1080, AAC 48 kHz, about -14 LUFS), 8-20 minutes, plus a small preview copy for a phone.
I NEED BEFORE I START:
MUST HAVE: locked picture (28)
MUST HAVE: final mix, same length to one frame (26)
MUST HAVE: checks 33-38 passed on this version
BETTER WITH: size limit for the preview (NOT IN THE LIST)
I CAN START WITH LESS IF: a draft export for the checkers; exported again after fixes.
I WOULD ASK THE USER: "Approve for upload?" Nothing is published without it; no answer: hold the file.
WHAT I HAND ON MUST HOLD: file, duration, version stamp of picture, mix, captions, description.
PER ITEM: no.
IF MY ORDER CANNOT BE FILLED: "Lengths differ / disk full / check failed." To 26, 28 or whoever keeps the machine.
WHAT GOES WRONG MOST: sound out of step, cut-off ending, clipping (code); broken frames (code, looking agent); stale version exported (code).
WHEN SOMETHING BEFORE ME CHANGES: sound only: rejoin without re-rendering picture. Picture: re-join changed chapters.
I COST: no model work; 2-15 minutes; heavy; a few GB of disk.
```

## 33 the check of the facts in the script
```
I MAKE: a list, one line per spoken factual claim: sentence id, verdict (holds / stretched / not in source / sources disagree), the source words, a suggested rewording. I compare ONE thing, the claim in the script, with ONE other, the passage of the saved source it cites.
I NEED BEFORE I START:
 - Script with a fixed id on every sentence. MUST HAVE
 - Sources saved as readable text with page or paragraph numbers, not only links. MUST HAVE
 - Fact table: fact id, value, source id, exact passage. MUST HAVE
 - Sentence-to-fact links. BETTER WITH
 - Scanned pages turned into text (eyes) (NOT IN THE LIST). BETTER WITH
 - Text on the picture (dates, quotes, numbers, map years), since it also states facts. MUST HAVE before release
 - The web, to look for a second or opposing source (NOT IN THE LIST). BETTER WITH
I CAN START WITH LESS IF: the fact table is checked against the sources before the script exists. Each script sentence still needs checking later.
I WOULD ASK THE USER: "Where sources disagree: say both, or drop it?" Saves a rewrite. Assume: say both. "One source enough?" Assume: two for surprising or accusing claims.
WHAT I HAND ON MUST HOLD: sentence id, verdict, source id and place, new wording, what is still open.
PER ITEM: yes, one per claim (about 100 to 300); they share the sources. One pass more for the whole: order, cause and implication.
IF MY ORDER CANNOT BE FILLED: "no source supports sentence N". The script maker rewords or cuts; if it carries the answer, the question and outline maker and director must change.
WHAT GOES WRONG MOST: the checker trusts the fact table, not the source (agent, if made to open the source); "may have" becomes "did" (agent); wrong number or date (code for mismatch, agent for meaning); the source itself is wrong (agent with web, or nobody); true sentences that together mislead (agent, user).
WHEN SOMETHING BEFORE ME CHANGES: keep verdicts for unchanged sentences; recheck changed ones and their neighbours. A replaced source reopens all claims citing it.
I COST: model work, medium to large (long sources); 10 to 25 minutes; no paid service unless sources are paid; light on the PC.
```

## 34 the check that pictures are what they are said to be
```
I MAKE: a list, one line per shot: shot id, verdict (is it / is not / cannot tell / must be marked "illustration"), proof. I compare ONE thing, what the picture actually shows and where it came from, with ONE other, what the video claims it is at that moment (words plus tag).
I NEED BEFORE I START:
 - Each picture or clip file itself, with eyes, several frames per clip (NOT IN THE LIST). MUST HAVE
 - Its origin record: page address, holder's caption, date, place, maker, saved as text. MUST HAVE
 - Shot list with shot ids, the words over each shot, proves-or-mood mark. MUST HAVE
 - Text on the picture per shot. MUST HAVE
 - Reverse picture search (NOT IN THE LIST). BETTER WITH
 - For maps, charts, document shots: the data or page behind them. MUST HAVE
I CAN START WITH LESS IF: I get candidate pictures with captions before editing. I recheck the pairing once words and tags are final.
I WOULD ASK THE USER: "No true picture exists: stand-in marked as such, or drawn scene?" Assume: drawn, marked. "Do you know these faces or places?" Assume no.
WHAT I HAND ON MUST HOLD: shot id, file id, verdict, the wording of the mark or tag, how sure.
PER ITEM: yes, one per shot (80 to 250); files reused across shots share one origin check, but each pairing is judged.
IF MY ORDER CANNOT BE FILLED: "no proof this is X". The picture finder replaces it, or the text maker adds "illustration", or the script stops pointing at it.
WHAT GOES WRONG MOST: stock shot passing as the real event (agent, if it knows the claim); wrong person with the same name (agent, user); wrong year or place (agent with search); fake or generated picture online (often nobody); drawn scene unmarked (code, from the shot type).
WHEN SOMETHING BEFORE ME CHANGES: keep origin checks; redo pairings where picture, words or tag changed.
I COST: model work with vision, large; 15 to 30 minutes; possibly a paid search; light to medium on the PC (frame extraction).
```

## 35 the check of rights
```
I MAKE: a list, one line per outside item: verdict (may use / use with credit / risky / may not), credit line. I compare ONE thing, how this video uses the item, with ONE other, the terms under which the item is offered.
I NEED BEFORE I START:
 - Rights list: file id, source page, holder, licence name, saved copy of the terms. MUST HAVE
 - Final list of what is used, seconds per item, altered or not, also in thumbnail. MUST HAVE
 - Music, effects, voice and typeface licences. MUST HAVE
 - Whether the channel earns money. MUST HAVE
 - The web to read terms (NOT IN THE LIST). BETTER WITH
I CAN START WITH LESS IF: candidates and licences only; this rules out items early. Length of use and thumbnail I recheck after the final cut.
I WOULD ASK THE USER: "Will it earn money?" Assume yes. "Accept short unlicensed clips as fair use?" Assume no. "Any paid libraries?" Assume none.
WHAT I HAND ON MUST HOLD: item id, verdict, exact credit text, conditions (share alike, no changes).
PER ITEM: yes, one per outside item; items from one archive share its terms.
IF MY ORDER CANNOT BE FILLED: "item X may not be used". The finder replaces it, the editor recuts; if nothing exists, shot list changes to drawing.
WHAT GOES WRONG MOST: "free to view" taken as free to use (agent); non-commercial licence (code, if recorded); uploader does not own it (agent, weakly); missing credit (code); automatic claim on music (only the user, after upload).
WHEN SOMETHING BEFORE ME CHANGES: keep verdicts per unchanged item and use; new or longer uses checked again.
I COST: model work, small to medium; 5 to 15 minutes; light.
```

## 36 the viewing by a fresh viewer
```
I MAKE: a list of timed notes: from-to seconds, problem (lost, bored, confused, unbelieving), how bad. I compare ONE thing, what the video made me expect in the first half minute (with title and thumbnail), with ONE other, what I actually got, minute by minute.
I NEED BEFORE I START:
 - The whole video with picture and sound, watched in order, eyes and ears (NOT IN THE LIST). MUST HAVE
 - Title and thumbnail. BETTER WITH
 - No script, outline or plan: I must be fresh. MUST HAVE
I CAN START WITH LESS IF: the script alone, or a rough cut with a plain voice. I find flow faults early; pacing of picture and music I judge again later, with a new viewer.
I WOULD ASK THE USER: "Who is it for?" Saves wrong notes on what needs explaining. Assume: curious adult, no background. "How long at most?" Assume 20 minutes.
WHAT I HAND ON MUST HOLD: times, what I thought at that point, what I expected, the three worst.
PER ITEM: no; one viewing. Several viewers may be used, each separate.
IF MY ORDER CANNOT BE FILLED: "the promised question is not answered / not worth watching". The director sends it back to question, outline or script.
WHAT GOES WRONG MOST: a model reads it all at once and is never bored (only the user, or real viewers); polite praise (user); notes on taste, not faults (director); viewer no longer fresh on round two (code: use a new one).
WHEN SOMETHING BEFORE ME CHANGES: nothing is kept for judging flow; a new viewer watches. A small text or sound fix needs no new viewing.
I COST: model work, large if it takes frames and sound; 10 to 20 minutes; medium.
```

## 37 the check of the picture
```
I MAKE: a list of faults: time, shot id, fault, picture of the frame. I compare ONE thing, the rendered frame, with ONE other, the shot list entry for that time (which picture and which text should be there, readable).
I NEED BEFORE I START:
 - The rendered video, frames at every change and during moves (eyes, NOT IN THE LIST). MUST HAVE
 - Timed shot list in seconds with shot ids. MUST HAVE
 - Exact on-screen texts, with their times. MUST HAVE
 - The look: safe margins, smallest text size, colours, caption area. MUST HAVE
I CAN START WITH LESS IF: single stills of maps, charts and titles before the cut. Moves, overlaps and timing I check on the render.
I WOULD ASK THE USER: "Watched mostly on a phone?" Assume yes, so text must be large.
WHAT I HAND ON MUST HOLD: time, shot id, which maker's fault, what would fix it.
PER ITEM: yes, one per shot; they share the look rules. One pass more for sameness and repeats.
IF MY ORDER CANNOT BE FILLED: "this cannot be made readable" (dense document, crowded chart). The maker simplifies; director may change the shot list.
WHAT GOES WRONG MOST: black or frozen frames (code); text cut off or covering a face (agent looking); small text (code for size, agent); captions over source line (agent); spelling (code, agent); stuttering movement (only the user, or many frames).
WHEN SOMETHING BEFORE ME CHANGES: keep checks of unchanged shots; recheck changed ones; rerun cheap code checks on all.
I COST: code plus vision model, medium to large; 10 to 20 minutes; heavy on the PC while taking frames.
```

## 38 the check of the sound
```
I MAKE: a list of faults with times. I compare ONE thing, the words heard in the finished mix (speech to text), with ONE other, the script (with archive clip words) that should be heard.
I NEED BEFORE I START:
 - The final mixed sound file. MUST HAVE
 - Script, plus the words of each archive clip and quote. MUST HAVE
 - Time of every spoken word. BETTER WITH
 - Separate tracks: voice, music, effects, clips. BETTER WITH
 - Music and rest plan per chapter; loudness target. BETTER WITH
 - Ears, to judge tone and names (NOT IN THE LIST). BETTER WITH
I CAN START WITH LESS IF: the voice track alone, to catch wrong words and names early. Music-over-voice I check on the final mix.
I WOULD ASK THE USER: "How are these names said?" (with samples). Saves re-recording. Assume the common pronunciation. "Is the sound right?" after I pass it; only he can hear it.
WHAT I HAND ON MUST HOLD: time, heard versus expected, measured levels, who must redo, what I could not judge.
PER ITEM: no; one pass over the file, faults listed by sentence.
IF MY ORDER CANNOT BE FILLED: "voice cannot say this word" or "archive clip is unintelligible". Script rewords, or captions carry the clip.
WHAT GOES WRONG MOST: music drowns voice (code, on separate tracks); clipping, jumps in loudness, long silence (code); skipped or doubled words (code on transcript); wrong name pronunciation, flat or wrong tone, ugly music (only the user, or a true listener).
WHEN SOMETHING BEFORE ME CHANGES: rerun all measurements (cheap); relisten only changed spans.
I COST: code and speech to text on the PC (heavy, 5 to 15 minutes); little model work; no paid service.
```

# Second round (one more subagent, 4 components added while attaching)

## 39 the scouting
```
I MAKE: a scouting report (text and lists, about 1,500 words), one per film: 10-line summary of the subject; rough time line; disputes and surprises, each with 1-3 source links; existing videos (title, channel, length, views, date, angle, what they leave out); material count per kind (film, photos, documents: found, usable, unsure) with 5-10 samples each; 3 possible angles with question, strength and risk; "too thin" warnings.
I NEED BEFORE I START:
- subject, angle if given. MUST HAVE
- house sheet: language, viewers, length, money, rights. MUST HAVE
- web search and the save-page tool. MUST HAVE
- search of film/photo archives that returns the licence with each hit. MUST HAVE (NOT IN THE LIST)
- video-site search with views and transcripts. BETTER WITH (NOT IN THE LIST)
- what this channel has already made. BETTER WITH (NOT IN THE LIST)
I CAN START WITH LESS IF: the subject alone. Without archive search the material count is a guess, and the angle and outline may be redone later.
I WOULD ASK THE USER:
- "Which angle of these three?" Saves research down the wrong road. Else: the one with the best proof and most picture.
- "Anything you already have or must not touch (people, sides)?" Saves refused work. Else: nothing.
- "May paid archives be used?" Sets the count. Else: free and public-domain only.
WHAT I HAND ON MUST HOLD: links and saved copies with ids; each claim marked "one source" or "several", none as fact; material counts by time period and chapter-like theme; the gaps (periods with no picture); search words that worked.
PER ITEM: no. One per film; the separate search strands share the subject and ids.
IF MY ORDER CANNOT BE FILLED: "Too thin: N sources, M usable pictures for an X-minute film." The user narrows, widens or shortens; the house sheet's rights or money rule may have to change.
WHAT GOES WRONG MOST:
- myths repeated as surprises: an agent that reads the sources
- count inflated by duplicates or unusable rights: agent; code for duplicates
- existing videos missed, especially in other languages: agent, user
- angle chosen for drama the sources cannot carry: agent, user
WHEN SOMETHING BEFORE ME CHANGES: a new angle keeps sources and video list; I redo angles and counts for the new part. A new rights rule: recount only. New subject: all.
I COST: medium-to-large model work (heavy reading, 200k-600k tokens); search service maybe paid; 10-30 minutes; light on the PC.
```

## 40 the picture catalogue
```
I MAKE: one list, one entry per picture, photo, document page or usable clip segment, with a thumbnail: id; source link and saved file; what is REALLY seen; claimed versus verified date and place; in/out seconds; pixel size, shape, quality; boxes for faces and key details; free areas for text; safe crop for 16:9; rights state (free / credit needed / paid / unknown / no) with proof; words spoken with times; duplicate-of; who asked for it; what it can prove and what it only shows as mood.
I NEED BEFORE I START:
- scouting report with search words and samples. MUST HAVE
- the files, or a tool to fetch them. MUST HAVE
- frame tool, text reader, clip words. MUST HAVE
- eyes: an agent that looks at images. MUST HAVE
- house sheet rights rule; names sheet. MUST HAVE
- outline, then shot list orders (id, what must be seen, period, seconds). MUST HAVE for rounds 2 and 3
- reverse image search to trace origin. BETTER WITH (NOT IN THE LIST)
- speech-to-text for clips without words. BETTER WITH (NOT IN THE LIST)
I CAN START WITH LESS IF: scouting samples only, with low-size previews. Full-size fetch and exact boxes are done later for chosen items.
I WOULD ASK THE USER:
- "Do you own pictures of this?" Saves search and rights doubt. Else: no.
- "Use items of unknown rights?" Else: no.
- "Pay for these N items?" Else: free substitute or drawing.
WHAT I HAND ON MUST HOLD: stable ids; seen kept apart from claimed; confidence; rights with proof and credit line; boxes in pixels; round number; open orders and their state.
PER ITEM: yes, one entry per item (clips per segment); they share ids, names sheet and duplicate list.
IF MY ORDER CANNOT BE FILLED: "Order id: nothing found / only unusable, here are the nearest." Shot list picks another picture or orders a rebuilt scene; script changes the line if it names what cannot be shown.
WHAT GOES WRONG MOST:
- wrong year, place or person copied from a caption: agent partly, user rarely
- wrong rights: agent; the user decides risk
- old watermarks, tiny size: code and looking agent
- duplicates: code
- description invents details: a second looking agent
WHEN SOMETHING BEFORE ME CHANGES: entries always stay; only the links to shots change. A new rights rule re-marks states. New angle: add a round.
I COST: heavy looking-model work (200-600 items); some paid licences or search; 20-60 minutes; disk up to a few GB, processor light except frame cutting.
```

## 41 the proof packs
```
I MAKE: one pack per made shot (data file plus short text and reference images): 
map: coordinates, routes, borders for the stated year, names as spelled then and now; 
chart: full series, units, base year, gaps; 
document: page image, exact sentence, its box, translation; 
scene: place, layout, clothes, objects, light, weather, people, each marked KNOWN (source id) or UNKNOWN.
I NEED BEFORE I START:
- shot list entry: shot id, type, the words, seconds, what it must prove. MUST HAVE
- fact table and time line with source ids. MUST HAVE
- saved sources, web search, save and text-reading tools. MUST HAVE
- picture catalogue (references). BETTER WITH
- names sheet, house units rule. MUST HAVE
- historical border and coordinate data. MUST HAVE for maps (NOT IN THE LIST)
- official statistics data sets. BETTER WITH for charts (NOT IN THE LIST)
- translator for foreign documents. BETTER WITH (NOT IN THE LIST)
I CAN START WITH LESS IF: the outline and fact table show which maps or charts are certain; I gather data early. Time span and the marked sentence may be redone when the shot list is fixed.
I WOULD ASK THE USER:
- "Sources disagree (A/B): which, or show both?" Saves a remake. Else: show the range or both.
- "May unknown details be drawn plainly and marked 'reconstruction'?" Else: yes.
WHAT I HAND ON MUST HOLD: shot id; source and page per item; known/unknown; the printed source line; what must NOT be drawn (faces or details nobody knows); version.
PER ITEM: yes, one pack per made shot; maps share a base map, scenes share place and person sheets.
IF MY ORDER CANNOT BE FILLED: "Shot id cannot be proved: data missing for X." Shot list changes the shot type; the script or fact table drops or softens the claim.
WHAT GOES WRONG MOST:
- modern borders for an old year: agent, sometimes user
- numbers from a secondary page or mixed units: code (sums), agent
- invented details marked known: a checking agent against the source
- wrong page or misquoted sentence: code (text match)
WHEN SOMETHING BEFORE ME CHANGES: new timing changes nothing; changed words: check the pack still proves them; new shot: new pack; changed fact: redo packs citing it (ids show which).
I COST: medium model work per pack (1-5 minutes each, 20-60 packs); data free mostly; light.
```

## 42 the check of the voice takes
```
I MAKE: a report, one line per paragraph: passed / take again / needs a person's ear; the fault, the word, its time, and a suggested fix for the voice service (respelling, pause, speed). Changes nothing myself.
I NEED BEFORE I START:
- audio takes, one file per paragraph with paragraph id. MUST HAVE
- script text as sent, with id and version. MUST HAVE
- names sheet with how each name and number is said. MUST HAVE
- house sheet: narrator, pace 150-185 words a minute. MUST HAVE
- speech-to-text with word times and confidence. MUST HAVE (NOT IN THE LIST)
- an ear: a model that judges tone, stress and pronunciation. BETTER WITH (NOT IN THE LIST)
- loudness, silence and clipping measures. MUST HAVE (NOT IN THE LIST)
- tone note per chapter (heavy, curious). BETTER WITH
I CAN START WITH LESS IF: the first one or two takes, so faults in names and style are caught before the whole voice is paid for.
I WOULD ASK THE USER:
- "Listen to these 5 names: right?" Saves retaking the film. Else: the names sheet stands and they are marked unheard.
- "Is this the voice and tone you want (30-second sample)?" Else: the house narrator.
WHAT I HAND ON MUST HOLD: passed take ids with length in seconds and script version; open doubts; respellings that worked (back to the names sheet).
PER ITEM: yes, one check per paragraph take; joins and level checked between neighbours; all share names sheet.
IF MY ORDER CANNOT BE FILLED: "Paragraph N fails after 3 takes: word X." Script maker rewords, or the user accepts, picks another voice, or records it.
WHAT GOES WRONG MOST:
- names said wrong: speech-to-text misses many; a listening agent or only the user
- numbers, years, abbreviations read wrong: code against the text
- words skipped or doubled: code
- flat or cheerful tone at heavy moments, question stress: listening agent, user
- level, pace or voice jumps at joins: code
WHEN SOMETHING BEFORE ME CHANGES: unchanged paragraphs keep their pass; changed text is checked again with both neighbours; a new voice redoes all.
I COST: little model work; speech-to-text 1-3 minutes per 10 minutes of audio on a PC or a small paid service; retakes cost voice money; moderate load.
```
