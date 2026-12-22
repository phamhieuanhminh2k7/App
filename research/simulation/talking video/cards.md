# The cards, as the subagents wrote them (8 subagents, 41 cards)

---
<!-- cards-1-tools.md -->
## C1 the list of files
I MAKE: list; one line per file: kind (camera, microphone, slides, picture, logo), length, format, start time stamp, whose face or voice, order, shared session, what is broken or missing.
I NEED BEFORE I START:
All user files, original and complete, not re-compressed by a chat app. MUST HAVE
Permission to open and read every file, including a glance at frames and a listen to samples. MUST HAVE
Names of the people and which one is the main speaker. BETTER WITH
Original folders and file names (split camera cards). BETTER WITH
I CAN START WITH LESS IF: only some files have arrived; I list those, and add rows later. C2 must then be redone for new files.
I WOULD ASK THE USER: "Is this everything? Any second card, phone or microphone file?" saves a late restart; I assume yes. "Who is on which camera, and whose is the main voice?" saves guessing; I assume the one talking most.
WHAT I HAND ON MUST HOLD: stable id and path per file, duration, frame rate (fixed or varying), sound tracks and which channel holds which microphone, split parts joined in order, damaged stretches with times, labels marked "guessed" or "confirmed".
PER ITEM: yes: one inspection per file; all share the session and the list of people.
IF MY ORDER CANNOT BE FILLED: "file X cannot be opened" or "no usable speech in any file"; the user must send it again or another recording.
WHAT GOES WRONG MOST: split recordings taken as separate (code); wrong person on a camera (an agent that can look, else the user); the camera's poor sound chosen over the microphone (an agent that can listen); a silently missing file (only the user).
WHEN SOMETHING BEFORE ME CHANGES: a new or replaced file: keep the other rows, inspect that one.
I COST: little model work (a few frames and samples), no paid service, 1-5 minutes; light.

## C2 one common clock
I MAKE: list; per file its offset and drift correction on one master timeline, the covered spans, gaps, and a confidence.
I NEED BEFORE I START:
C1: ids, paths, durations, frame rates, split order. MUST HAVE
The sound track of every camera and microphone file, even if poor. MUST HAVE, unless the next need exists
Matching timecode, or a clap or other shared visible event. BETTER WITH (MUST HAVE for a file with no sound)
Which recording is the master (normally the separate microphone). BETTER WITH; I pick the longest clean one
I CAN START WITH LESS IF: two files with shared sound; others are added later without moving the master. A change of master shifts every time written afterwards.
I WOULD ASK THE USER: only when matching fails: "Which moment do both show?" saves a manual search; without an answer that file is left out.
WHAT I HAND ON MUST HOLD: a rule turning any file time into master time and back, accurate to about half a frame; which files exist at each moment; where recording stopped; lip sync checked at start, middle and end.
PER ITEM: yes: one match per file against the master; all share the master.
IF MY ORDER CANNOT BE FILLED: "file X shares no sound or event with the rest"; the user says where it belongs or it is dropped (C1 marks it).
WHAT GOES WRONG MOST: drift growing over an hour (code); a stopped-and-restarted camera treated as continuous (code); match on music or echo, so lips are off (an agent that can look and listen).
WHEN SOMETHING BEFORE ME CHANGES: keep offsets of unchanged files; redo the changed one, or all if the master changes.
I COST: almost no model work, free tools, 2-10 minutes; moderate on the PC for long files.

## C30 the draft to watch
I MAKE: clip; a low-size, quickly rendered version of the long video, and one per short, with a timecode and piece number burned in.
I NEED BEFORE I START:
C1 and C2: files and the clock. MUST HAVE
C17 and C19: exact start and end of each piece, in order, in master time. MUST HAVE (C11 passages do for a rough draft)
C18 camera per moment; C20 crop per moment. BETTER WITH
C21, C22 sound; C23 music. BETTER WITH; else raw master sound
C24 look, C25 covers, C26 colour, C27 cards, C28 captions, with times. BETTER WITH
C15 names and titles. BETTER WITH
I CAN START WITH LESS IF: I have C1, C2 and passage times: one camera, raw sound. Nothing is wasted; I render again as layers arrive. Sound and rhythm cannot be judged finally from it.
I WOULD ASK THE USER: "Watch now, or after captions and sound?" saves a round; I assume the checks look first.
WHAT I HAND ON MUST HOLD: the draft, plus a map from draft time to piece, source file and master time, and which layers are missing or placeholder.
PER ITEM: yes: one render per video (long, each clip); they share files, clock and look.
IF MY ORDER CANNOT BE FILLED: "piece 12 points outside any recording" or "no picture here"; C17, C18 or C25 must change it.
WHAT GOES WRONG MOST: lips out of sync (agent that looks and listens); clipped words and jumps (agent that listens/looks); missing file or wrong length (code); dull rhythm (only the user, or C36).
WHEN SOMETHING BEFORE ME CHANGES: keep rendered pieces that did not change; re-render changed ones and join.
I COST: no model work to speak of, free tools, 3-20 minutes; heavy on the PC.

## C31 the finished files
I MAKE: clip and text; the long video, each vertical clip, subtitle files for each, the cover picture, the title and description text, and the left-out list, in one folder.
I NEED BEFORE I START:
The approved draft's cut and layers (C17-C28), final versions, on one master time. MUST HAVE
Original full-quality files (C1) and clock (C2). MUST HAVE
C3 and C8 words and spellings, retimed to the cut, for subtitles. MUST HAVE
C15, C29, C37. MUST HAVE
C32-C35 passed, and the user's yes. MUST HAVE
Where it will be shown (C9): size, shape, frame rate, loudness, safe areas, length limits. BETTER WITH
Rights to music and pictures used. MUST HAVE if any
I CAN START WITH LESS IF: one approved video or clip can be finished alone; any later change means rendering that one again.
I WOULD ASK THE USER: "Where will you post?" saves a second render; I assume 1080p landscape and 1080x1920 clips. "Captions burned in or a separate file?" I assume burned on clips, a file for the long one.
WHAT I HAND ON MUST HOLD: the file list with length, size, shape, loudness; which approved draft each came from.
PER ITEM: yes: one render per video; they share sources, look, sound settings.
IF MY ORDER CANNOT BE FILLED: "source missing", "no approval" or "limit exceeded"; the user, or C16 with C13/C17, must act.
WHAT GOES WRONG MOST: finished file differs from the approved draft (code plus agent that looks); subtitle times drift after cuts (code); crop or captions hidden by the platform's buttons (agent that looks); too large to send (code).
WHEN SOMETHING BEFORE ME CHANGES: keep untouched videos; re-render the changed ones; text-only changes need no render.
I COST: little model work, free tools, 10-90 minutes; heavy on the PC.

---
<!-- cards-2-taking-in.md -->
## C3 the transcript
I MAKE: a list, every word with start and end time, a speaker slot, how sure I am; fillers, false starts and repeats kept as said. One for the whole talk, on the common clock.
I NEED BEFORE I START:
- the best speech recording of each person, original quality, and which it is (C1) - MUST HAVE
- the common clock, to tenths of a second or better (C2) - BETTER WITH
- the language or languages spoken - MUST HAVE (I can guess it by listening)
- names and special words (C8, or a user's list) - BETTER WITH
I CAN START WITH LESS IF: I begin from one camera's sound. I redo the times once the clock exists, and doubtful words from the better microphone.
I WOULD ASK THE USER:
- "Which languages are spoken?" Saves a wrong pass. Otherwise I detect them.
- "Any names, products or terms we should know?" Saves spelling fixes. Otherwise I flag them for C8.
WHAT I HAND ON MUST HOLD: exact word edges, unsure words marked, overlapping speech marked, source file per word, never tidied grammar.
PER ITEM: no; long footage can be split into pieces with overlap, sharing the clock and word list.
IF MY ORDER CANNOT BE FILLED: "these minutes are unintelligible", with times. The director drops them or the user gives a better recording.
WHAT GOES WRONG MOST: a lost "not" or a wrong word (an agent that listens; the user); names misspelled (the user); times drifting (code); words invented in silence (code and a listening agent).
WHEN SOMETHING BEFORE ME CHANGES: new clock: keep words, shift times. New recording: redo that stretch. New names: correct spellings only.
I COST: speech-to-text model or service; a few minutes per hour of sound; heavy on the PC if local.

## C4 who speaks when, and who they are
I MAKE: a list of turns (start, end, person), and one record per person: name, role, voice, face, microphone, off-camera or not.
I NEED BEFORE I START:
- the transcript with word times (C3) - BETTER WITH
- the sound of each microphone (C1) on the common clock (C2) - MUST HAVE
- which faces appear where and whose mouth moves (C6) - BETTER WITH
- names and roles, from the user, a slide, or said aloud - MUST HAVE for "who they are"
I CAN START WITH LESS IF: sound only, people as A, B, C. Names and faces are attached later; turns stay.
I WOULD ASK THE USER:
- "Who is in this, name and role?" (with a face picture each) Saves a wrong name on screen. Otherwise only what is said aloud, else no name.
- "Is anyone to stay unnamed or unseen?" Saves a privacy fault. Otherwise I mark non-main people for C35.
WHAT I HAND ON MUST HOLD: main speaker versus interviewer versus passer-by, overlaps, confidence, link from each voice to its face.
PER ITEM: no.
IF MY ORDER CANNOT BE FILLED: "voices cannot be told apart here" or "this person has no known name". User names them, or C15 and C27 leave the name out.
WHAT GOES WRONG MOST: short interjections given to the wrong person (listening agent); two similar voices swapped (listening and looking agent); wrong name or role (only the user).
WHEN SOMETHING BEFORE ME CHANGES: transcript fixes keep my turns; a new clock shifts them; new names change only the records.
I COST: small model or service, a few minutes; light to medium.

## C5 the sound notes
I MAKE: a list of timed events (pause with length and kind, laugh, breath, stumble, restart, mumble, noise, cough, clipping) and a note per passage on delivery: alive, flat, moved; how each sentence's voice ends.
I NEED BEFORE I START:
- every speech recording, original, uncleaned (C1) - MUST HAVE
- the common clock (C2) - MUST HAVE
- words with times (C3) - BETTER WITH
- turns (C4) - BETTER WITH
I CAN START WITH LESS IF: sound alone gives pauses, noises and laughs; stumbles and "thinking or dead pause" need the words and are redone.
I WOULD ASK THE USER: "Any habit of speech we should keep or soften?" Saves over-cutting. Otherwise I keep his way of talking.
WHAT I HAND ON MUST HOLD: exact edges, safe places to cut, room-only stretches usable as room sound (for C22), which noises overlap words, a strength score for openings.
PER ITEM: no.
IF MY ORDER CANNOT BE FILLED: "the sound here is broken or drowned". C11 avoids it, C21 tries repair, or the user gives another file.
WHAT GOES WRONG MOST: a thinking pause called dead air (listening agent; the user); delivery misjudged, especially across languages and temperaments (the user); missed noises (code finds level jumps, listening agent the rest).
WHEN SOMETHING BEFORE ME CHANGES: new transcript: redo stumbles only. New clock: shift. New recording: redo.
I COST: measuring code plus a listening model; several minutes per hour; medium.

## C6 the picture notes
I MAKE: per camera a timed list: who is seen, face box, eyes, shot size, focus, light, looking away, blinking, hands, things held, intruders, camera bumps, free areas; a usable/poor/unusable grade and sample frames.
I NEED BEFORE I START:
- the camera files and which is which (C1) - MUST HAVE
- the common clock (C2) - MUST HAVE to compare cameras
- names of the faces (C4) - BETTER WITH
I CAN START WITH LESS IF: faces numbered, each file on its own time; names and clock attached later.
I WOULD ASK THE USER: "Is there anything or anyone that must not be shown?" Saves a redone cut. Otherwise I flag screens, papers and bystanders.
WHAT I HAND ON MUST HOLD: face positions dense enough for the tall crop, bad stretches, matching moments between cameras, listener reactions, gestures that must not be cropped, colour and exposure per camera.
PER ITEM: yes: one per camera file; they share the clock and the people.
IF MY ORDER CANNOT BE FILLED: "no camera has a usable picture here". C18 or C25 covers it, or C11 drops it.
WHAT GOES WRONG MOST: soft focus called fine (agent that looks; code measures); a brief intruder missed between samples (looking agent); faces mixed up (looking agent; user); private thing unnoticed (the user).
WHEN SOMETHING BEFORE ME CHANGES: new clock: shift. New names: relabel. New file: only that camera.
I COST: face tracking code plus a vision model on samples; heavy on the PC for long footage.

## C7 the slides and the things shown
I MAKE: a list: each slide, photo or object, its picture, what it says, the times it is spoken of or shown, how sure.
I NEED BEFORE I START:
- the slide files and pictures (G2), or footage where they are visible - MUST HAVE
- transcript with times (C3) - MUST HAVE
- what the cameras see held or projected (C6) - BETTER WITH
- a screen recording or slide-change times - BETTER WITH (nobody above gives it)
I CAN START WITH LESS IF: I read the slides alone and match them after the transcript.
I WOULD ASK THE USER:
- "Can you send the slides or photos of what you mention?" Saves blurry screen grabs. Otherwise I use frames from the footage, or nothing.
- "May these be shown?" Saves a leak. Otherwise C35 checks each.
WHAT I HAND ON MUST HOLD: sharp picture, its words, start and end of relevance, "needed to understand" or "only nice", passages that point at something unavailable ("as you see here").
PER ITEM: yes: one per slide or thing; they share the transcript.
IF MY ORDER CANNOT BE FILLED: "he points at something we do not have". User sends it, or C11 cuts the passage.
WHAT GOES WRONG MOST: wrong slide for the sentence (agent that looks and reads; user); unreadable in the tall frame (looking agent).
WHEN SOMETHING BEFORE ME CHANGES: new transcript: redo matching. New slide file: redo that slide.
I COST: a little vision and text model work, minutes; light. Not needed when there is nothing shown.

## C8 the names and special words
I MAKE: a list: each term, right spelling, meaning in a line, the times said, source, confirmed or guessed.
I NEED BEFORE I START:
- the transcript with unsure words (C3) - MUST HAVE
- slides, logo, the user's wish (C7, G2, G3) - BETTER WITH
- a trusted source: the user's list, company website, public search - MUST HAVE for confirming
- the sound at each doubtful term (C1) - BETTER WITH
I CAN START WITH LESS IF: user and slides give a list before transcription, which I complete afterwards.
I WOULD ASK THE USER: "Are these spellings right?" (short list only) Saves a wrong name in captions. Otherwise I use the best source and mark guesses in C37.
WHAT I HAND ON MUST HOLD: every heard variant mapped to the right form, so captions, title and name cards use one spelling.
PER ITEM: no.
IF MY ORDER CANNOT BE FILLED: "this name cannot be confirmed". The user confirms, or C15, C27 and C28 avoid writing it.
WHAT GOES WRONG MOST: a plausible wrong spelling of a person's name (only the user); same term spelled two ways (code).
WHEN SOMETHING BEFORE ME CHANGES: keep confirmed terms; check only new words.
I COST: little model work, perhaps a search; minutes plus the user's answer; light.
This is small enough to be one maker with C3, but the confirmation with the user is its own step.

---
<!-- cards-3-story.md -->
## C9 The purpose
I MAKE: half a page of text, one for the job: the kind (testimonial, lesson, interview...), for whom, what the viewer should do or feel, the question the video answers, length range, where it is shown, how many clips, how freely the order may change; each line marked "guess" or "user's word".
I NEED BEFORE I START:
- the user's wish (G3), one sentence: BETTER WITH
- the whole transcript, rough words are enough: MUST HAVE
- who speaks, in what role (asks, answers, teaches): MUST HAVE
- the list of files (length, cameras, slides): MUST HAVE
- the user's relation to the speaker (himself, customer, guest): BETTER WITH
I CAN START WITH LESS IF: I have the wish and ten minutes of transcript; I would redo question and length later.
I WOULD ASK THE USER (one message, my guesses filled in, so "yes" is enough):
- "What is it for, who watches?" Saves a whole wrong edit. If none: my guess, marked.
- "Where will you put it?" Saves shape and clip count. If none: YouTube or a website, plus vertical clips.
- "Short, or nearly everything?" If none: the usual for the kind.
- "Anything that must be in, or must not?" If none: nothing.
WHAT I HAND ON MUST HOLD: one viewer, one aim, one question; length in minutes; places; permission to reorder; must-have and must-not lists; the guess marks.
PER ITEM: no.
IF MY ORDER CANNOT BE FILLED: if wish and footage do not meet (an advert, but the product is never named), I tell the user what the footage could carry. Only he changes the wish or records more.
WHAT GOES WRONG MOST: too wide ("for everybody"): an agent. A guess treated as the user's word: code sees the mark. The wrong aim: only the user.
WHEN SOMETHING BEFORE ME CHANGES: corrected words change nothing; a new wish or new footage: again. When I change, C11, C12, C13, C15 reopen; C10 mostly stays.
I COST: small model work, a minute or two; light on the PC.

## C10 The map of the talk
I MAKE: a list, one for the whole footage: topics in spoken order with start and end; under each the good passages: number, times, speaker, exact words, what it says in one line, why it is good (claim, story, number, feeling, laugh), how strong, how well said, what it leans on (earlier word, slide, question), other takes of the same thought.
I NEED BEFORE I START:
- the transcript with times per word: MUST HAVE
- who speaks when: MUST HAVE
- the sound notes, above all how a line is said: MUST HAVE for the strength
- the common clock: MUST HAVE
- which slide or object is meant: BETTER WITH; MUST HAVE for a lesson or talk
- names spelled right: BETTER WITH
- picture notes, only "usable or not": BETTER WITH
- the purpose: BETTER WITH; it orders passages, it does not decide what exists
I CAN START WITH LESS IF: I have transcript and speakers; I would redo the strength after the sound notes.
I WOULD ASK THE USER: nothing; the footage answers.
WHAT I HAND ON MUST HOLD: every topic, also dull ones; stable numbers; exact words; repeats grouped; false starts, "do not use this" and talk before and after the real start marked; doubtful words marked.
PER ITEM: yes: one per 15 to 20 minutes, overlapping; then one pass joins topics and finds repeats. Shared: the scale of strength, the topic list.
IF MY ORDER CANNOT BE FILLED: "only two good minutes here": to C16, who shortens the length or asks the user.
WHAT GOES WRONG MOST: tidied words, wrong times: code compares with the transcript. A quiet good passage missed: a second agent reading blind. Strong on paper, dead in sound: an agent that listens.
WHEN SOMETHING BEFORE ME CHANGES: a corrected word: that passage. A changed clock: code shifts times. A new file: its stretch and the joining pass. A new purpose: only the order.
I COST: the biggest reading of my group: a good model over the whole transcript, some minutes; light on the PC.

## C11 The paper edit
I MAKE: a list, one for the long video: the chosen passages in final order, each with number, first and last word with times, its job (question, claim, proof, turn, answer), its bridge to the next, its length. Above: the line of thought in at most five sentences. Below: strong passages left out, and why.
I NEED BEFORE I START:
- the purpose with length and permission to reorder: MUST HAVE
- the map: MUST HAVE
- the meaning notes for every passage I may use, not only those used: MUST HAVE
- how lines are said, and the pauses around them (can one cut there?): MUST HAVE
- passages without usable picture or sound: MUST HAVE
- a first warning of what may not be shown or said: MUST HAVE
- slides tied to passages: BETTER WITH; MUST HAVE for a lesson
I CAN START WITH LESS IF: I have purpose and map; I would redo joins that meaning or sound forbid.
I WOULD ASK THE USER: "Here is the video as text: right story, anything missing?" Saves cutting a wrong story. If none: I go on and say so.
WHAT I HAND ON MUST HOLD: only words that were said; order and times; conditions kept; at each join, whether time jumps or order changed, so a camera or covering picture can help; the summed length.
PER ITEM: no. One mind holds it.
IF MY ORDER CANNOT BE FILLED: "the answer was never clearly said" or "it holds only four minutes": to C16, who changes question or length; or the user records a sentence or allows a text card.
WHAT GOES WRONG MOST: two true sentences joined into a false one: an agent with the full transcript. "He" or "that" with nothing before it: a stranger agent. Too long: code. Not his message: only the user.
WHEN SOMETHING BEFORE ME CHANGES: a corrected word: check that piece. A forbidden passage: that piece and its two joins. A new purpose: all again.
I COST: a strong model, two or three rounds, some minutes; light on the PC.
Really two things: the first version, and the mending after the draft (C30) was heard.

## C12 The opening
I MAKE: a short piece of the paper edit, one for the long video: the first line (exact words, times), what follows until the viewer knows who speaks and about what, how it leads into the body, whether the line comes again later; one or two spare openings.
I NEED BEFORE I START:
- the paper edit, at least line of thought and answer: MUST HAVE
- the map's strongest lines: MUST HAVE
- how those lines are said: MUST HAVE
- their meaning notes: MUST HAVE; at the front a line loses all that stood before it
- the face at that moment (focus, eyes open): MUST HAVE
- the purpose and place: MUST HAVE
- the title idea, so both make one promise: BETTER WITH
I CAN START WITH LESS IF: I have map and purpose; I would check the promise again once the paper edit is done.
I WOULD ASK THE USER: nothing apart; he sees it inside the paper edit with the spares. If he does not choose: the first.
WHAT I HAND ON MUST HOLD: exact start and end words; moved from later, or in its own place; whether music, name or title comes over it, after which word; what must be understood by second 15; the passage that keeps the promise.
PER ITEM: no. Clips get their openings in C13.
IF MY ORDER CANNOT BE FILLED: "no line is strong and clear alone": I offer the clearest question, or a title card and a plain start; C16 decides.
WHAT GOES WRONG MOST: a line that meant something else in its place: an agent with the transcript. A promise never kept: a stranger agent. Strong text, weak voice: an agent that listens. The speaker made sensational: only the user.
WHEN SOMETHING BEFORE ME CHANGES: the middle of the paper edit: keep, check the promise. My line falls out or its meaning note changes: take the spare.
I COST: small model work plus listening to a few short pieces; minutes; light on the PC.

## C13 The list of short clips
I MAKE: a list, one entry per clip, best first, with two or three spares: working name, pieces with exact words and times, first line, last line, length, the one thought, speaker, why somebody stops for it, what text must tell the viewer (who he is, the question), where it goes.
I NEED BEFORE I START:
- the map of the whole footage, not only the paper edit: MUST HAVE
- the purpose: number, places, length limits: MUST HAVE
- the meaning notes of my candidates: MUST HAVE
- how lines are said, laughs: MUST HAVE
- picture notes: does the face fit a tall frame, is a slide needed: MUST HAVE
- a first warning of what may not be shown: MUST HAVE
- the paper edit, to see repeats: BETTER WITH
I CAN START WITH LESS IF: I have map and purpose; I would drop clips later, hence the spares.
I WOULD ASK THE USER: "These seven are possible; which five?" Saves making unwanted clips. If none: the first five, fewer if fewer are good.
WHAT I HAND ON MUST HOLD: each clip complete in itself; joins inside it marked; the condition or question that must stay, spoken or as text; no two clips with one thought.
PER ITEM: choosing is one work, since clips are compared; afterwards each clip is its own. Shared: look, names, purpose.
IF MY ORDER CANNOT BE FILLED: "only three stand alone": I give three; C16 lowers the number. I never fill up with weak ones.
WHAT GOES WRONG MOST: it needs the talk before it, or ends beside the point: a stranger agent reading only the clip. Sharper than he meant: an agent with the transcript. Too long: code. Embarrassing: only the user or speaker.
WHEN SOMETHING BEFORE ME CHANGES: a word or note: only the clips with that passage. The paper edit: only repeats. A new purpose: choose again from the same map.
I COST: middle-sized model work, some minutes; light on the PC.

## C14 The meaning notes
I MAKE: a list, one note per passage: what he meant in one plain sentence; what must stay with it (condition, "not", "I think", number with unit, joke, the question) with the times of those words; what it must not stand next to; whether he took it back later; how sure I am.
I NEED BEFORE I START:
- the whole transcript: MUST HAVE; the taking back may come forty minutes later
- who speaks: MUST HAVE
- the map with passage numbers: MUST HAVE
- how the line is said (irony, laugh, hesitation): MUST HAVE
- doubtful words checked by listening where a "not" or a number hangs on them: MUST HAVE
- the slide or object he points at: BETTER WITH; MUST HAVE when he says "this one"
- names and special words: BETTER WITH
I CAN START WITH LESS IF: I have transcript and map; I would redo jokes and doubtful words later.
I WOULD ASK THE USER: only when unsure and the passage is wanted: "Did he mean A or B?", with the piece to play. If none: not used, or used with all its surroundings.
WHAT I HAND ON MUST HOLD: passage number; the exact words that must stay, so code can look for them in the cut; the plain meaning, for C32; sure or unsure.
PER ITEM: yes: one per strong passage. Shared: the whole transcript.
IF MY ORDER CANNOT BE FILLED: "needs a minute of explanation": I lock it; C11 or C13 takes another; C16 decides if they insist.
WHAT GOES WRONG MOST: a later correction missed: a second agent searching only for that. Irony taken as earnest: an agent that listens. So careful that nothing can be cut: C16. My reading in place of his: only the speaker or user.
WHEN SOMETHING BEFORE ME CHANGES: a corrected word: that note and those leaning on it. Widened edges: a new note. A new order: only "not next to".
I COST: a good model with the whole transcript in view; some minutes; light on the PC.
Needed for each passage that may be used, not "each passage used": C11 chooses with it.

## C15 The words beside the video
I MAKE: text, one set for the long video: title with two spares, description, chapters with times, chapter titles for the picture, names and roles, a few words for the cover picture; per clip a title and a line of post text.
I NEED BEFORE I START:
- the purpose and places: MUST HAVE
- the paper edit: MUST HAVE
- the final cut's times: MUST HAVE for chapters, to the second
- names, roles, special words spelled right: MUST HAVE; a role is often never said
- the meaning notes, so no title claims more than he did: MUST HAVE
- the list of clips: MUST HAVE for their texts
- the opening: BETTER WITH
- link, date, offer: BETTER WITH; footage rarely holds them
- the room for a title in the picture: BETTER WITH
I CAN START WITH LESS IF: I have paper edit and purpose; chapter times come after the fine cut.
I WOULD ASK THE USER:
- "How are the names written, what is each one's role?" Saves a wrong name in the picture. If none: what is said or on a slide; else no role, or no name card.
- "Which link?" If none: no link, and I say so.
WHAT I HAND ON MUST HOLD: each text with its place and length limit; one spelling everywhere; chapters tied to passage numbers, so they move with the cut; every claim found in his words.
PER ITEM: yes: one for the long video, one per clip. Shared: names, tone, link.
IF MY ORDER CANNOT BE FILLED: "no role known": to the user. "No single thought to name": to C16; the paper edit has no line.
WHAT GOES WRONG MOST: a title louder than the content: an agent with the meaning notes. A misspelled name: only the user knows. Wrong chapter times, text too long: code. Tone: only the user.
WHEN SOMETHING BEFORE ME CHANGES: a moved cut: times by code. A new line of thought: title, description, chapters again. A corrected name: everywhere, also in drawn cards.
I COST: small model work, a minute or two; light on the PC.
Really two things: names and roles early, title and chapters late.

## C16 The director's decisions
I MAKE: a growing list, one for the job: each decision with number, what was in dispute, what was decided, why, who changes what. At the start, half a page: line of thought, tone, how freely to cut, what wins over what.
I NEED BEFORE I START:
- the purpose, with guess marks: MUST HAVE
- the map and the paper edit: MUST HAVE
- the meaning notes: MUST HAVE
- every "this cannot be done", with the maker's proposal: MUST HAVE
- all checks' findings in one form (time, what, how bad, who mends): MUST HAVE
- the draft, watched and heard: MUST HAVE for rhythm and picture
- what is already made and what a change costs: BETTER WITH
- the user's remarks with the moment he means: MUST HAVE once he has spoken
I CAN START WITH LESS IF: I have purpose and map: enough for the half page.
I WOULD ASK THE USER: only what nobody else may decide: a changed purpose, a passage that could hurt the speaker, other people's permission. Gathered at two stops: paper edit and draft. If none: the careful way (leave it out), written down.
WHAT I HAND ON MUST HOLD: clear orders, each to one maker, with passage number or time; what wins: his meaning, then what may be shown, then understood by a stranger, then length, then beauty; what is settled.
PER ITEM: no. One mind for video and clips.
IF MY ORDER CANNOT BE FILLED: after two rounds on one fault I take the smaller loss or drop the passage, and tell the user.
WHAT GOES WRONG MOST: orders against each other: an agent reading the list. Endless mending: code counts. Deciding from text what must be heard: an agent that listens. A mend breaks its neighbour: the checks run again there. Taste: only the user.
WHEN SOMETHING BEFORE ME CHANGES: only decisions naming the changed passage reopen. A new purpose reopens all but the meaning.
I COST: a strong model, called few times with much to read; light on the PC.
Really two things: the direction at the start and the judge of disputes later; one mind should hold both.

---
<!-- cards-4-cut.md -->
## C17 the fine cut
I MAKE: a change of the video: one cut list on the common clock (piece, in, out, pause lengths, what was removed and why), with a rough sound-and-picture preview.
I NEED BEFORE I START:
- recordings and the common clock, to a few milliseconds: MUST HAVE
- word times, exact to about 20 ms, stumbles and false starts written as said: MUST HAVE
- paper edit and opening, in order: MUST HAVE
- meaning notes (what must stay with each passage): MUST HAVE
- sound notes (pauses, breaths, laughs, noises): MUST HAVE
- purpose and target length: MUST HAVE
- picture notes (where a jump cannot be hidden): BETTER WITH
- each speaker on a separate sound track, for talking over each other: BETTER WITH
I CAN START WITH LESS IF: transcript and paper edit only; I cut at word edges, then redo every cut by listening to the wave.
I WOULD ASK THE USER: "Tight or natural rhythm?" saves a second pass; I assume natural. "Words or habits to keep or drop?" I keep habits, drop stumbles.
WHAT I HAND ON MUST HOLD: exact in/out per piece and per microphone, speaker, passage and text left after cutting, joins that need a picture cover, final times, removed items.
PER ITEM: no; it is one rhythm. Passages can be drafted separately and share the rhythm rules.
IF MY ORDER CANNOT BE FILLED: "No clean cut here" (words run together, noise, or the sentence only works with a removed part). The paper edit maker picks another passage; the director decides if length must give.
WHAT GOES WRONG MOST: clipped word starts or ends (agent that listens); breath or tone jump (agent that listens); lost "not" or condition (code compares text, agent judges); breathless rhythm (agent that listens, user); over target length (code).
WHEN SOMETHING BEFORE ME CHANGES: untouched passages keep their cuts; changed passages and their two joins are redone; a new clock means remapping all times by code.
I COST: medium model work, more if listening join by join; perhaps paid listening model; 5-20 minutes; light on PC.

## C18 camera choice
I MAKE: a list over the final timeline: from-to, camera or closer framing, reason.
I NEED BEFORE I START:
- fine cut with final times: MUST HAVE
- all cameras on the common clock, within one frame: MUST HAVE
- picture notes per camera (face, focus, look away, intruder): MUST HAVE
- who speaks when: MUST HAVE
- transcript and map, to find where the thought changes: MUST HAVE
- where covering pictures go: BETTER WITH
- camera resolution and delivery size, to know how far to zoom: MUST HAVE
I CAN START WITH LESS IF: cut and speakers only; I switch by speaker, then redo for focus faults and covers.
I WOULD ASK THE USER: "Is one camera or side preferred?" saves a redo; I assume the sharper frontal one.
WHAT I HAND ON MUST HOLD: camera, zoom and position per stretch; which joins are hidden; faults I could not avoid, needing a cover.
PER ITEM: no.
IF MY ORDER CANNOT BE FILLED: "No usable picture from-to". Covering-picture maker covers it, or C17 moves or drops the piece.
WHAT GOES WRONG MOST: jump cut with same framing (code); switching too often or mid-word (code, agent that looks); soft focus or blink (agent that looks); unflattering reaction shown, or a listener's nod moved to words he did not answer (agent that looks, user).
WHEN SOMETHING BEFORE ME CHANGES: keep choices for unchanged pieces; redo around changed cuts.
I COST: low to medium model work; minutes; light (previews heavier).

## C19 the clips' own cut
I MAKE: one cut list per clip, as C17's, with its camera choices.
I NEED BEFORE I START:
- clip list: best line, point, rough span: MUST HAVE
- word times, clock, sound notes: MUST HAVE
- meaning notes for these passages: MUST HAVE
- clip length limit and platform: MUST HAVE
- picture notes: MUST HAVE
- the long video's fine cut: BETTER WITH
I CAN START WITH LESS IF: clip list and transcript; I redo the edges and rhythm after the sound notes.
I WOULD ASK THE USER: "Where will clips be posted?" sets length; I assume vertical, up to 60 seconds.
WHAT I HAND ON MUST HOLD: in/out, camera per stretch, text per clip, final length, joins to cover.
PER ITEM: yes: one piece of work per clip; they share rhythm, look and meaning rules.
IF MY ORDER CANNOT BE FILLED: "Clip does not stand alone" or "cannot fit length"; the clip-list maker changes or replaces it.
WHAT GOES WRONG MOST: needs outside context (agent that never saw footage); slow start (agent that looks or listens); ends before the point (same); clipped words (agent that listens); too long (code).
WHEN SOMETHING BEFORE ME CHANGES: keep other clips; redo the affected one.
I COST: low per clip; a few minutes; light.
Note: this is C17 and C18 run once per clip with tighter rules; one maker could do all three.

## C20 the tall frame
I MAKE: per clip, a crop path: position and size at every moment, on source frames.
I NEED BEFORE I START:
- clip cut with camera per stretch: MUST HAVE
- face and hands positions over time, several times a second: MUST HAVE
- frame size of source and target: MUST HAVE
- caption and name places, platform button areas: MUST HAVE
- things shown or pointed at: BETTER WITH
I CAN START WITH LESS IF: face positions only; I redo once text places exist.
I WOULD ASK THE USER: nothing usually; if two people share one camera, "Follow the speaker or stack both?" I follow the speaker.
WHAT I HAND ON MUST HOLD: crop per frame range, free areas left for text, soft stretches from enlarging.
PER ITEM: yes: one per clip; shared rules.
IF MY ORDER CANNOT BE FILLED: "Face does not fit or is too soft". C19 picks another camera or C25 a cover, or layout changes to stacked or framed.
WHAT GOES WRONG MOST: head or chin cut off (agent that looks, face code); jittery following (code); captions over the face (code, agent); wrong person in frame (agent that looks).
WHEN SOMETHING BEFORE ME CHANGES: keep path for unchanged source ranges; redo new ranges or new text places.
I COST: low model work; face tracking moderately heavy on PC; minutes.

---
<!-- cards-5-sound.md -->
## C21 The clean voice
I MAKE: sound. One cleaned voice track per speaker, full length, on the common clock, same timing as the raw, plus a short text list of places that cannot be saved.
I NEED BEFORE I START:
- all recordings with sound, original quality (camera and separate microphone). MUST HAVE
- the common clock (C2), exact to a few milliseconds, drift included. MUST HAVE
- who speaks when (C4), to pick each person's best microphone. MUST HAVE with several speakers
- sound notes (C5): noises, mumbles, clipping, with times. BETTER WITH
- a stretch of room alone, a few seconds, with times. BETTER WITH
- the paper edit (C11), so hard repairs go only into used passages. BETTER WITH
- where it will be shown (C9). BETTER WITH
I CAN START WITH LESS IF: one microphone file is enough for a test of settings. If the source choice or clock changes, I process again.
I WOULD ASK THE USER: "Is there a better recording of the sound?" saves heavy repair; else I use what I have. "Which noises belong, such as applause or a place's sound?" saves wrong removal; else I keep applause and laughs and lower the rest.
WHAT I HAND ON MUST HOLD: unchanged timing; which source and which settings per stretch; times of damaged words; the room left at a steady, low level, not dead silence.
PER ITEM: yes, one per speaker or microphone; they share the target tone and clock.
IF MY ORDER CANNOT BE FILLED: "These words (times) cannot be made clear." The paper edit (C11) or director (C16) picks another passage or keeps it with subtitles. I never invent or re-speak words.
WHAT GOES WRONG MOST: metallic or underwater voice (listening agent, user); swallowed word ends and breaths (listening agent, transcript compared); echo of two microphones (listening agent); drift (code); change of tone between sources (listening agent).
WHEN SOMETHING BEFORE ME CHANGES: a new paper edit keeps my work; a new clock or speaker map means redoing the affected stretches.
I COST: little model work; a cleaning program or paid service; 5 to 30 minutes per hour of audio; medium to heavy on the PC.

## C22 The room sound under the cuts and the levels (the mix)
I MAKE: sound. The final soundtrack of the video and of each clip: voice, continuous room sound, joins, music, at one loudness.
I NEED BEFORE I START:
- clean voice (C21). MUST HAVE
- fine cut (C17) and clip cuts (C19), piece times to the millisecond. MUST HAVE
- room-alone samples per room and microphone. MUST HAVE (else I build them from pauses)
- music pieces and places (C23). MUST HAVE if there is music
- platform (C9) for the loudness target. BETTER WITH
- camera choice (C18), for picture and sound overlapping. BETTER WITH
- sounds of covering videos (C25). BETTER WITH
I CAN START WITH LESS IF: a rough cut and no music gives a draft mix (C30); joins and levels are redone when the cut settles.
I WOULD ASK THE USER: nothing usually. If there is no target: I assume about -14 LUFS for online, peaks under -1 dB.
WHAT I HAND ON MUST HOLD: exact length matching the picture; measured loudness and peak; times of every join, and doubtful joins flagged.
PER ITEM: yes, one per video and per clip; they share voice, room sample and target.
IF MY ORDER CANNOT BE FILLED: "This join at time X cuts a word or cannot be hidden." The fine cut (C17) moves it or keeps more pause.
WHAT GOES WRONG MOST: clicks and clipped words (code finds some, listening agent); holes or jumps in room sound (listening agent); uneven loudness (code); music covering voice (code and listening agent); unnatural rhythm (listening agent, user).
WHEN SOMETHING BEFORE ME CHANGES: a new cut means reassembling (cheap); room samples and settings stay.
I COST: little model work; no paid service; a few minutes; light.

## C23 The music
I MAKE: sound. Zero, one or two music pieces fitted to the opening and end, with a text note: title, source, licence, start, end, fades. "No music" is a valid result.
I NEED BEFORE I START:
- purpose, audience, place shown (C9). MUST HAVE
- mood of opening and ending, from paper edit (C11) and opening (C12). MUST HAVE
- lengths and times of opening and end in the cut (C17). BETTER WITH
- the user's own music or brand tune (G2). BETTER WITH
- a music source with licences covering this use. MUST HAVE
I CAN START WITH LESS IF: only purpose and mood: I choose a candidate and trim it later.
I WOULD ASK THE USER: "Music or none? Do you have your own?" saves choosing and rights trouble; else quiet, plain, licensed music under opening and end only. "May we pay for a track?" else free-licensed or generated only.
WHAT I HAND ON MUST HOLD: the licence proof and credit line for C35 and the description (C15); intended level under voice.
PER ITEM: yes, per video or clip needing music; they share the track.
IF MY ORDER CANNOT BE FILLED: "No licensed piece fits." The director (C16) goes without music or asks the user to pay or supply one.
WHAT GOES WRONG MOST: unclear rights (agent reading licence, user); wrong mood (listening agent, user); competes with voice (listening agent); ending cut off mid-phrase (listening agent).
WHEN SOMETHING BEFORE ME CHANGES: keep the track; redo trim and fades. A new purpose may mean a new track.
I COST: little model work; free or a paid track; a few minutes; light (heavier if generated locally).

---
<!-- cards-6-picture.md -->
## C24 The look
I MAKE: one style sheet for the video and its clips (text: letters, colours, sizes, places of text in wide and tall frame, how things appear and leave, slide and drawn-card style), plus a few sample pictures on real frames.
I NEED BEFORE I START:
- C9 purpose and where it is shown: text. MUST HAVE
- sample frames of every camera with face positions and free areas (C6): pictures and list. MUST HAVE
- G2 logo, brand colours, brand letters and their licence: files. BETTER WITH
- speaker's language and longest names and words (C8): text. BETTER WITH
- the areas each platform covers with its own buttons, per frame shape: list. BETTER WITH
I CAN START WITH LESS IF: I have C9 and one frame; places of text are redone when the tall crop (C20) and camera notes arrive.
I WOULD ASK THE USER:
- Do you have a logo, colours or letters? Saves a redo; else I pick plain, readable ones taken from the footage.
- Show two or three samples: which one? Saves restyling everything; else the calmest.
WHAT I HAND ON MUST HOLD: exact letter files, sizes, colours, safe boxes per frame shape, rules for caption lines (length, position, highlight), name card, chapter title, covering picture frame, cover picture.
PER ITEM: no; one look, two frame shapes.
IF MY ORDER CANNOT BE FILLED: "the brand letters lack this language or licence" or "no free area in this shot": user gives another letter; C18 or C20 changes the framing.
WHAT GOES WRONG MOST: text over face or under platform buttons (code with face boxes; looking agent); unreadable on a phone or bright background (looking agent); style unlike the speaker or brand (only the user).
WHEN SOMETHING BEFORE ME CHANGES: new purpose: check tone again. New cameras or crop: keep letters and colours, redo places.
I COST: little model work, a few sample renders, about 10 minutes; light.

## C25 The covering pictures
I MAKE: a list of covers, one per item: start and end on the final timeline, source, how it is placed (full, beside the face, inset), plus the picture itself, prepared.
I NEED BEFORE I START:
- C17 fine cut with word times on the new timeline. MUST HAVE (C11 is enough for a first plan)
- C7 which slide or object is meant when, with its content. MUST HAVE where slides exist
- G2 slides and photos as files, large enough. MUST HAVE to show them
- C14 meaning notes. MUST HAVE
- C18 camera choice, and where cuts need hiding (from C17). BETTER WITH
- C6 footage of the thing he talks about. BETTER WITH
- C24 look. MUST HAVE before drawing
I CAN START WITH LESS IF: paper edit and transcript give candidate moments; all times are redone after the fine cut.
I WOULD ASK THE USER:
- Have you a photo or screenshot of this thing (named per moment)? Saves drawing a figure; else I keep the speaker.
- Is this drawn figure with your numbers right? Saves a false picture; else I use only his exact words or nothing.
WHAT I HAND ON MUST HOLD: times, source and permission of each picture, text in it, whether a face is covered, which cut it hides.
PER ITEM: yes, per cover; shared look and timeline. Clips take their own.
IF MY ORDER CANNOT BE FILLED: "no true picture for this moment": the speaker stays; if a jump then shows, C17 or C18 must hide it another way. Never a random or invented picture.
WHAT GOES WRONG MOST: wrong slide or moment (looking and listening agent); shown too short to read (code); covers a laugh or key line (watching agent); picture that says something untrue or private (user).
WHEN SOMETHING BEFORE ME CHANGES: keep prepared pictures; re-time after any cut change; drop covers of removed passages.
I COST: moderate model work; minutes per drawn figure; no paid service needed; light.

## C26 The colour of the cameras matched
I MAKE: a change of the video: one correction setting per camera and lighting stretch (values or a lookup file), with before and after stills.
I NEED BEFORE I START:
- original camera files at full quality, with their colour profile. MUST HAVE
- C6 notes: where light changes, where faces are, with times. MUST HAVE
- C2 common clock, to compare cameras at the same instant. BETTER WITH
- the passages used (C17/C18). BETTER WITH
- a grey or white card or a reference photo of the speaker. BETTER WITH
I CAN START WITH LESS IF: a few frames per camera; new lighting stretches get their own setting after the cut.
I WOULD ASK THE USER:
- Which of these stills looks like you and the room? Saves wrong skin tone; else natural skin on the main camera is the reference.
WHAT I HAND ON MUST HOLD: setting per file and time range, order of applying (before text and crops), stretches that cannot be matched.
PER ITEM: yes, per camera and lighting stretch; one reference look.
IF MY ORDER CANNOT BE FILLED: "this shot is blown out or too dark to match": C18 uses it less or not at all.
WHAT GOES WRONG MOST: orange or grey skin (looking agent, user); visible jump at a switch (looking agent; code compares); light drifting mid-talk (code).
WHEN SOMETHING BEFORE ME CHANGES: settings stay if cuts change; new or replaced camera file means redoing that one.
I COST: little model work; measuring some minutes; applying is heavy on the PC but happens once at render.

## C27 The names, titles and drawn cards as pictures
I MAKE: pictures or short animations with transparency, one per item: name and role card, chapter titles, any opening or closing card.
I NEED BEFORE I START:
- C15 exact texts, names and roles. MUST HAVE
- C8 spelling. MUST HAVE
- C24 look. MUST HAVE
- C4 which face is which person. MUST HAVE
- first moment each person is seen in C17/C18, on the final timeline. MUST HAVE to place; drawing can start without
- face positions there (C6, C20). BETTER WITH
I CAN START WITH LESS IF: texts and look; times and positions set later.
I WOULD ASK THE USER:
- Is each name and role spelled right? Saves the worst mistake; else I mark them unconfirmed and leave unknown roles out.
WHAT I HAND ON MUST HOLD: file, size per frame shape, start, length, position, text as written.
PER ITEM: yes, per card and frame shape; shared look. Each clip may need its own name card.
IF MY ORDER CANNOT BE FILLED: "no confirmed name or role" or "text too long": user or C15 gives one.
WHAT GOES WRONG MOST: misspelled name or wrong role (only the user for sure); wrong person labelled (looking agent); over the face (code); gone before read (code).
WHEN SOMETHING BEFORE ME CHANGES: keep pictures unless text or look change; re-time after cut changes.
I COST: very little; a few minutes; light.

## C28 The captions
I MAKE: timed caption text for the long video and one per clip, plus the styled version (word by word on clips, quiet on the long one).
I NEED BEFORE I START:
- C3 every word with exact time. MUST HAVE
- C17 and C19 cuts as source-time to final-time lists. MUST HAVE
- C8 spellings. MUST HAVE
- C4 who speaks. BETTER WITH
- C24 caption style. MUST HAVE to style
- C14 meaning notes. BETTER WITH
- face positions and covers (C20, C25). BETTER WITH
I CAN START WITH LESS IF: corrected transcript only; re-timed once the cut is fixed.
I WOULD ASK THE USER:
- How are these unclear words said? Saves wrong captions; else I check the sound again and, if still unsure, flag them.
- Keep "um" and repeats in text? Else I leave them out of subtitles without changing words.
WHAT I HAND ON MUST HOLD: lines with times, speaker, flagged words, plain subtitle files, styled layer.
PER ITEM: yes, per video and clip; shared spelling and look.
IF MY ORDER CANNOT BE FILLED: "these words cannot be made out": C17 cuts them if meaning allows (C14), or the user tells them.
WHAT GOES WRONG MOST: misheard word, especially "not" or a number (listening agent, user); drift after a cut (code); bad line breaks (agent); covering face (code).
WHEN SOMETHING BEFORE ME CHANGES: keep text corrections; re-time automatically after cut changes.
I COST: moderate model work; minutes; light (burning in happens at render).

## C29 The video's cover picture
I MAKE: a picture, one for the video (plus one per clip if wanted), two or three choices.
I NEED BEFORE I START:
- C15 title, to add not repeat. MUST HAVE
- C9 purpose and place shown. MUST HAVE
- full-quality frames with alive, sharp, honest expressions (C6). MUST HAVE
- C26 colour. BETTER WITH
- C24 look. MUST HAVE
- G2 logo or a good photo. BETTER WITH
I CAN START WITH LESS IF: frames and purpose; words added after the title.
I WOULD ASK THE USER:
- Which one, and do you like how you look? Else I take the most natural face.
WHAT I HAND ON MUST HOLD: picture at required sizes, its words, the source frame time.
PER ITEM: yes, per video or clip; shared look.
IF MY ORDER CANNOT BE FILLED: "no sharp good frame": user gives a photo.
WHAT GOES WRONG MOST: unflattering or misleading expression (user); unreadable when small (looking agent); words promising what is not said (agent with C14).
WHEN SOMETHING BEFORE ME CHANGES: keep frame and layout; redo words if title changes; change frame if that passage is withdrawn.
I COST: little; a few minutes; light.

---
<!-- cards-7-checks.md -->
## C32 the check of meaning
I MAKE: a list, one item per passage, join, clip, title or caption that may mislead: pass or fail, what was said (with time), what the viewer would now understand, the smallest repair.
I NEED BEFORE I START:
- the draft as picture and sound, exactly as the viewer gets it: MUST HAVE
- the full transcript with exact word times and speakers, including everything left out: MUST HAVE
- the paper edit with the source time of every piece, to the word: MUST HAVE
- the meaning notes: BETTER WITH
- title, description, chapters, captions, covering pictures, cover picture: MUST HAVE before the final pass
- how a line was said (joke, irony): BETTER WITH
I CAN START WITH LESS IF: only the paper edit and transcript. I judge the words early, then recheck the cut for tone, joins and pictures.
I WOULD ASK THE USER: "Is there anything the speaker must not seem to claim, or has since corrected?" Saves a wrong release. If none: judge by the footage alone.
WHAT I HAND ON MUST HOLD: place in the draft and in the source, fault, severity (blocks or advice), who repairs.
PER ITEM: yes, one per video (long one and each clip); they share the full transcript.
IF MY ORDER CANNOT BE FILLED: "no honest version of this passage fits": the paper edit and director drop it or lengthen the video or clip.
WHAT GOES WRONG MOST: a lost "not" or condition; an answer put under another question; a clip missing its context; a joke read as serious; a title that overpromises. Code sees only that words match times; an agent sees most; the speaker alone knows what he meant.
WHEN SOMETHING BEFORE ME CHANGES: keep passed items whose words, neighbours and texts are unchanged; recheck changed pieces and their joins.
I COST: moderate model reading and listening; no paid service needed; 3 to 10 minutes; light on the PC.

## C33 the check by ear
I MAKE: a list of faults by time: heard, how bad, repair.
I NEED BEFORE I START:
- the mixed sound of each video at final quality: MUST HAVE
- the list of every cut point in the draft's time: MUST HAVE
- the original recordings around each cut: MUST HAVE
- the transcript of the intended cut: MUST HAVE
- sound notes: BETTER WITH
I CAN START WITH LESS IF: the fine cut with raw voice. I judge clipped words and rhythm; loudness, cleaning and music are checked again after the mix.
I WOULD ASK THE USER: "Listen to these marked places: does it still sound like him?" Saves over-cleaning. If none: keep cleaning mild.
WHAT I HAND ON MUST HOLD: exact time, type, repair maker (cut, clean voice, mix, music).
PER ITEM: yes, one per video; they share the voice reference.
IF MY ORDER CANNOT BE FILLED: "this word cannot be cut or cleaned without damage": the fine cut moves it, or the paper edit changes the passage.
WHAT GOES WRONG MOST: clipped syllables, clicks, room sound jumps, breaths cut away, robotic voice, music over words, unnatural pauses. Code finds levels, clicks, gaps; a listening agent finds clipped words and odd intonation; whether it is truly his voice, the user best.
WHEN SOMETHING BEFORE ME CHANGES: recheck changed cuts and their surroundings; a new mix or cleaning means a full recheck.
I COST: audio-model listening, possibly paid; 3 to 10 minutes; light.

## C34 the check by eye
I MAKE: a list of picture faults by time with a still or short piece and the repair.
I NEED BEFORE I START:
- the draft of each video at readable resolution, moving: MUST HAVE
- list of cuts, camera choices, crops, covers and texts with times: MUST HAVE
- the look, correct name spellings, transcript: MUST HAVE
- picture notes and slide meanings: BETTER WITH
I CAN START WITH LESS IF: a draft without colour, captions or cards. I judge cameras and jumps; text, covering and colour are redone later.
I WOULD ASK THE USER: "Anything in the picture that bothers you about yourself or the room?" Saves a redo. If none: ordinary taste.
WHAT I HAND ON MUST HOLD: time, frame, fault, severity, repair maker.
PER ITEM: yes, one per video, clips separately in the tall frame.
IF MY ORDER CANNOT BE FILLED: "no usable picture here": camera choice or covering pictures hide it, or the passage goes.
WHAT GOES WRONG MOST: jump cuts, wrong camera, face cropped or covered, soft focus, stale slide, wrong or late captions, colour mismatch. Code finds black frames and overlap with face boxes; a looking agent finds the rest, though brief flashes need dense frames; likeness and vanity only the user.
WHEN SOMETHING BEFORE ME CHANGES: recheck only changed stretches, unless the look or colour changes (then all).
I COST: much image-model work; 5 to 20 minutes; moderate on the PC.

## C35 the check of what may be shown
I MAKE: a list of risks, each: clear, must be removed, or needs the user's yes.
I NEED BEFORE I START:
- the draft, all texts, cover picture and clips: MUST HAVE
- transcript and speaker identities: MUST HAVE
- origin and licence of every picture, logo, font and music piece: MUST HAVE
- who consented to be filmed and published, and where it will be shown: MUST HAVE
- marks on the footage of off-record talk: BETTER WITH
I CAN START WITH LESS IF: transcript and footage only. Early flags; music, pictures and final frames are checked later.
I WOULD ASK THE USER: "Did everyone seen or named agree? Anything confidential or unannounced? Are the slides and logos yours to show?" Saves a takedown or harm. If none: I mark these unconfirmed and the files as not ready to publish.
WHAT I HAND ON MUST HOLD: place, risk, what clears it, user's answers.
PER ITEM: yes, one per video; consents and licences shared.
IF MY ORDER CANNOT BE FILLED: "may not be shown": paper edit drops it, picture makers blur or replace, music maker swaps.
WHAT GOES WRONG MOST: a screen or whiteboard with private data, a bystander or child, a named client, pre-recording chatter, unlicensed music. Code checks licence records; a looking and listening agent finds much; permission and secrecy only the user.
WHEN SOMETHING BEFORE ME CHANGES: keep answers and cleared items; check new material.
I COST: moderate model work; 3 to 10 minutes; light.

## C36 the check by a stranger
I MAKE: a text report per video: what I understood, the answer the video gives, where I got lost or bored (times), would I keep watching the start.
I NEED BEFORE I START:
- the draft with sound and captions: MUST HAVE
- one line saying the intended viewer and platform: MUST HAVE
- nothing else: no transcript, notes or footage, and no memory of them: MUST HAVE
I CAN START WITH LESS IF: the paper edit read as text. It tests only the line of thought; watching is still needed.
I WOULD ASK THE USER: nothing; the purpose maker supplies the viewer. If none: a curious outsider.
WHAT I HAND ON MUST HOLD: my retelling, weak places by time, severity; no repairs that need the footage.
PER ITEM: yes, one fresh stranger per video and clip; nothing shared.
IF MY ORDER CANNOT BE FILLED: "I cannot follow it": director and paper edit rework.
WHAT GOES WRONG MOST: undefined "it" or "that", slow start, repetition, clip ending before its point. An agent sees much; real interest only real viewers or the user.
WHEN SOMETHING BEFORE ME CHANGES: nothing is kept; a new stranger rewatches the changed video.
I COST: model watching once per video; 2 to 8 minutes; light.

## C37 the list of what was left out and changed
I MAKE: a short readable text: topics and strong passages left out (times, why), order changes, stumbles and pauses removed (summarised), covered stretches, cleaned sound, open questions.
I NEED BEFORE I START:
- transcript and topic map: MUST HAVE
- final paper edit and fine cut with source times: MUST HAVE
- reasons for leaving out: BETTER WITH
- open findings of C32 to C36: MUST HAVE
- covering pictures and sound changes: BETTER WITH
I CAN START WITH LESS IF: map and paper edit; counts and removed phrases are redone after the final cut.
I WOULD ASK THE USER: "Should the speaker approve before release?" Saves a surprise. If none: advise that he does.
WHAT I HAND ON MUST HOLD: what, where in the source, why, how to restore.
PER ITEM: no; one document covering video and clips.
IF MY ORDER CANNOT BE FILLED: "the cut cannot be traced to the source": the paper edit and cut makers supply times.
WHAT GOES WRONG MOST: stale list, too long to read, a removed qualification not flagged. Code compares times; an agent ranks importance; only the speaker knows what matters to him.
WHEN SOMETHING BEFORE ME CHANGES: rebuild the time comparison; keep reasons for untouched omissions.
I COST: little model work; 1 to 3 minutes; light.
It is a report, not a check: it belongs with C31's delivery, made after the other checks pass.

---
<!-- cards-8-second-round.md -->
## C38 the people record
I MAKE: a list: one line per person seen, heard or named (name, role, voice, face, microphone or channel, main speaker or not, may be shown, may be named, confirmed or guessed for each field). Text.
I NEED BEFORE I START:
MUST HAVE: voices with speaking times (C4), each tied to an id.
MUST HAVE: faces per camera with times (C6).
MUST HAVE: who each file belongs to and which microphone is where (C1), on one common clock (C2).
MUST HAVE: names said, with spelling (C3, C8).
MUST HAVE: roles and permissions from the user. No component gives these.
BETTER WITH: a still frame and voice sample per person, so the user can point; signed releases; the purpose (C9).
I CAN START WITH LESS IF: voices and faces only, "Person A, B". Names, roles, permissions and name titles are added later.
I WOULD ASK THE USER:
- "Who is each face (name, role)?" Saves wrong titles. If none: no name on screen unless clearly said, marked guessed.
- "Who is the main speaker?" If none: who speaks most and is filmed closest.
- "May everybody be shown and named? Any child?" If none: main speaker yes; others not named; bystanders flagged to C39; children not allowed.
WHAT I HAND ON MUST HOLD: stable id per person; voice, face, file and channel; spelling; role; permission to show, name, use voice; confirmed or guessed per field; a still; people only mentioned, marked absent.
PER ITEM: yes: one line per person; they share the clock and id list.
IF MY ORDER CANNOT BE FILLED: I write "identity unknown" or "permission unknown". The director (C16) asks the user or keeps the person unnamed or unshown; C18, C20, C27 change.
WHAT GOES WRONG MOST:
- Voice joined to wrong face, or people split or merged: an agent that can look and listen.
- Wrong spelling or old role: only the user.
- Guess treated as confirmed: code, if status is a field.
- Permission assumed: only the user.
WHEN SOMETHING BEFORE ME CHANGES: keep the user's answers and confirmed names. Redo the joins when C4 or C6 change or a file is added.
I COST: small model work, a few minutes, no paid service, light on the PC; needs one answer from the user.

## C39 the early warnings
I MAKE: a list: each item a passage, person, screen or paper that perhaps may not be shown or said, with time, reason and level (likely / maybe). Text.
I NEED BEFORE I START:
MUST HAVE: the transcript with times (C3) and who speaks (C4).
MUST HAVE: picture notes of screens, papers, bystanders and what is readable (C6, C7), with still frames.
BETTER WITH: the people record (C38), the purpose and where it will be shown (C9), the user's own list of secrets, sound notes (C5) for "don't put this in" and whispers.
I CAN START WITH LESS IF: transcript only. Picture warnings must be added later; I re-rank when the purpose is known.
I WOULD ASK THE USER:
- "Anything that must not come out (numbers, clients, plans, health, names)?" Saves building the story on a banned passage. If none: warn on all money, private life, other companies, unannounced plans.
- "Where will it be shown: inside or public?" If none: public.
- "Did you say anything off the record?" If none: whatever sounds off the record is marked likely.
WHAT I HAND ON MUST HOLD: start and end time; the exact words or a still with the region; kind of risk; level; who could release it; whether trimming or covering would solve it.
PER ITEM: yes: one per warning; they share the user's answers.
IF MY ORDER CANNOT BE FILLED: I cannot decide whether something is allowed, only flag it. If footage is unreadable or no transcript exists, I say which stretches were not checked; C16 tells the story maker to treat them as unchecked.
WHAT GOES WRONG MOST:
- Missing a secret only an insider knows: only the user.
- Too many warnings, so nobody reads them: an agent; code can count.
- A readable screen or paper overlooked: an agent that can look.
- Warnings read as bans: C16.
WHEN SOMETHING BEFORE ME CHANGES: keep the user's answers. Rescan only new or changed stretches; re-rank all if the purpose or audience changes.
I COST: moderate model work, one pass over transcript and frames, a few minutes, light on the PC.

## C40 the second reading
I MAKE: two lists: (a) later corrections, limits and retractions, each tied to the earlier statement; (b) quiet good passages. Text.
I NEED BEFORE I START:
MUST HAVE: the whole transcript with times and speakers (C3, C4), interviewer's questions included.
MUST HAVE: that I do not see the map C10.
BETTER WITH: sound notes (C5: lowered voice, laugh, long pause); names spelled (C8); the purpose (C9); access to the audio at chosen times.
I CAN START WITH LESS IF: a rough transcript without speakers. I must recheck quotes and times, and who corrected whom.
I WOULD ASK THE USER:
- "Did you change your mind or misspeak anywhere, or is a number wrong?" Saves publishing a taken-back claim. If none: the latest version counts and both are flagged.
- "Is there a moment you care about that might be missed?" If none: I choose by the purpose.
WHAT I HAND ON MUST HOLD: exact times and quotes of both ends of a pair; type (correction, limit, retraction, irony); whether the earlier one is usable alone or only with the later one; for quiet passages, why they are good and whether they stand alone.
PER ITEM: yes: one per finding; all share one reading of the whole.
IF MY ORDER CANNOT BE FILLED: if the transcript has unclear stretches I list them as unread. "Nothing found" is said plainly. An unclear correction goes to C16 and the user.
WHAT GOES WRONG MOST:
- A correction far later, worded differently, missed: an agent reading again; the user.
- A false contradiction: an agent; the user.
- A transcript error dropping a "not": an agent that can listen.
- Quiet passages picked for polish rather than substance: C36, the user.
WHEN SOMETHING BEFORE ME CHANGES: keep findings whose words are unchanged; re-time if the clock moves; reread where the transcript was corrected.
I COST: one large model pass over the full text, minutes, light on the PC.

## C41 the decided assumptions
I MAKE: one short list: main speaker; how tight the rhythm; which habits stay; how freely the order may change; what counts when no answer came; which makers may put a guess on screen. Each line says user's answer or default. Text.
I NEED BEFORE I START:
MUST HAVE: the user's wish if any (G3) and the kind of video and purpose (C9).
MUST HAVE: each maker's questions with their assumed answers, so I can settle conflicts.
BETTER WITH: the people record (C38), sound notes on his way of talking (C5), a short sample of a cut for him to hear.
I CAN START WITH LESS IF: defaults by kind of video. Cuts, captions and titles made on a default that changes must be redone.
I WOULD ASK THE USER:
- "Tight or natural?" If none: natural; remove stumbles and dead air only.
- "Any habit to keep or remove?" If none: keep all except stumbles.
- "May passages change order?" If none: yes between topics, never so that meaning or a question-answer pair changes.
- "Who is the main one?" If none: taken from C38.
(Asked once, together, with defaults shown.)
WHAT I HAND ON MUST HOLD: one value per point, its source, date or version, which makers it binds; rule: never guess names, roles or permissions on screen.
PER ITEM: no.
IF MY ORDER CANNOT BE FILLED: if two needs conflict, I write the conflict and C16 decides; the user is asked if it touches meaning or permission.
WHAT GOES WRONG MOST:
- A default the user dislikes, noticed only at the draft: only the user.
- A maker not reading it: code can check it is given to each; an agent checks results.
- List grows long and vague: code (length).
- Silent change midway: code (version).
WHEN SOMETHING BEFORE ME CHANGES: keep the user's answers; change only the affected lines and tell the makers bound by them.
I COST: very small model work, a minute, plus one question round; no load on the PC.
This could be part of C16 rather than its own maker, but it must exist as a written list.
