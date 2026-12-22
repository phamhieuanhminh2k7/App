# The cards, as each subagent wrote them

One subagent per component; each saw the finished video, the names of the components and the card, not the others' answers. The recording (1) has no card: the user gives it. Opus: 04, 05, 06, 09, 19. Sonnet: the rest.


## 02 the footage log

I MAKE: the footage log, one for the whole recording. A timed text list (start–end) of what is on screen, plus a few still frames as proof.

I NEED BEFORE I START:
- The full recording file, original resolution and frame rate, with its sound. I watch it and sample frames; small text (names, chat) must be readable.
- One unbroken game, or told where it starts and ends. I log only that.
- Which crewmate is him (colour, name). I mark "me" in every entry.
- Map, player list with name–colour pairs, game version or mods. I can read these myself, but guesses cause wrong names (need nobody else gives).

I CAN START WITH LESS IF: a low-resolution copy lets me log rooms, meetings and movement; I redo names, chat moments and body details from the original. With his colour unknown I guess it from the camera centre and relabel later.

I WOULD ASK THE USER:
- "Which colour were you?" Saves wrong "me" everywhere. Else: the player the camera follows.
- "Any part to leave out (private names, notifications, other apps)?" Saves showing it. Else: I flag what I see.
- "Did you die and watch as a ghost?" Else: I read it from the screen.

WHAT I HAND ON MUST HOLD:
- Exact times (about 0.25 s for kills, vents, bodies, reveals; 1 s elsewhere).
- Per entry: phase (play, task, meeting, ejection, end screen), room, who is visible by colour and name, what each does.
- Where each thing sits in the frame (box), so it can be cropped and zoomed.
- Kills, vents, bodies, sabotages, reports, task bar, lights/vision limits.
- Times of chat and vote screens (their text belongs to component 3).
- Sounds heard.
- Seen versus inferred, and "unsure" marked. No conclusions about who did what off screen.
- Clean, clear stretches and bad ones (menus, lag, covered view).

PER ITEM: no. One game, one log. It can be split into time chunks that share the name–colour list, then joined.

WHAT GOES WRONG MOST:
- Colours or names mixed up, above all in dark or lights-out (agent that can look; user).
- A short vent or kill missed between sampled frames (agent re-looking densely; user).
- Times off (code against scene changes; agent).
- Guesses written as seen (agent checker; user).
- Gaps or overlaps in the timeline (code).
- Wrong room (agent with map; user).

WHEN SOMETHING BEFORE ME CHANGES: new recording: redo all. Same recording trimmed: shift times. Corrected colour or name: relabel, no re-watching.

I COST (guess): heavy model work with many images, roughly 10–30 minutes. No paid service beyond the model. Frame extraction is moderately heavy on the PC.


## 03 the meeting record

```
I MAKE: text, one record per meeting:
- start/end time, who called it, which body
- who is alive (colour + name)
- every chat line: speaker, exact words, time, plain reading of slang
- votes (who for whom, if shown), counts, ejection, role reveal if shown
- marks: unreadable or never on screen
I NEED BEFORE I START:
- the recording, chat text readable; my only source of words and votes
- chat opened and scrolled to the bottom in each meeting; unseen lines are lost, nobody can give them later
- meeting times from the footage log, about 1 s; tells me where to look
- the user's colour/name; marks "I"
- game settings (anonymous votes, confirm ejects); says what can be known
- the chat's language
I CAN START WITH LESS IF: no footage log: I find meetings myself (double work). No user name: I guess from chat bubble side, relabel later.
I WOULD ASK THE USER:
- "Which colour are you?" saves a wrong "I"; else inferred
- "Was there voice chat? What was said?" saves missing arguments; else chat only
- only for a gap that matters: "What did this line say?"; else unknown
WHAT I HAND ON MUST HOLD:
- time and screen area of each line and vote, for cards and clips
- exact spelling, kept apart from my reading
- who accused, defended or claimed what, in order
- certain / guessed / missing on each item
PER ITEM: yes, per meeting; shared: player list, earlier deaths, settings.
WHAT GOES WRONG MOST:
- misread text or names: agent looking at frames
- lines missed (scroll, closed chat): agent sees some; only the user knows the content
- wrong speaker (similar colours): agent
- wrong votes: code checks totals; agent looks
- missed meeting: code, against footage log
- invented or tidied lines: agent comparing with frames
WHEN SOMETHING BEFORE ME CHANGES: new recording: all again. Times fixed: keep text, redo times. Name corrected: relabel.
I COST: reading 50-200 frames (guess); no extra paid service; 3-10 minutes (guess); light on the PC.
```


## 04 the truth of the game

I MAKE: one text for the whole game, in four lists. (a) Cast: every player, colour, name, role. (b) Timeline: what happened, when, where. (c) What he knew: each clue, the second he got it, what it proves. (d) Holes: what nobody can know. Every fact is marked seen / worked out / guess.

I NEED BEFORE I START:
- Footage log, whole game: who is in view, room, action, to the second (to 1 s near kills, bodies, vents). I build the timeline and alibis from it.
- Meeting record: every chat line word for word with its speaker, who called it, which body, each vote, who was thrown out, any role shown. I use it for claims, lies and deaths.
- The role screen and the end screen, read exactly. They fix his role and the killers.
- The game's settings: map, number of Impostors, special roles, whether throwing out shows the role. They decide what a clue proves. Nobody in the list clearly gives this.
- The recording itself, to look again at doubtful seconds.

I CAN START WITH LESS IF: I have the log and the end screen. I redo the clues and suspicions when the meeting record comes.

I WOULD ASK THE USER:
- "Who were the killers?" only if the end screen is missing. If no answer: marked unknown.
- "What did you suspect, and when?" Saves guessing his thoughts. If no answer: I list only what he could have known.

WHAT I HAND ON MUST HOLD:
- One fixed name and colour per player.
- For each fact: its second in the recording, or "not on film" (that needs a drawn scene).
- What he knew at the time kept apart from what came out later.
- Each deduction as clue, then what it rules out, then who is left.
- His own kills, vents and lies if he was Impostor.
- Who was alive in each round.

PER ITEM: no. One piece for the whole game; clues cross rounds.

WHAT GOES WRONG MOST:
- Colours mixed up: an agent that looks.
- He "knows" something before he saw it: code, by comparing seconds.
- A guess written as fact: an agent that checks it against the footage.
- A clue that does not prove what I say: a second agent that argues against it.
- Unseen kills given a false time or killer: an agent; sometimes only the user.
- His real thoughts wrong: only the user.

WHEN SOMETHING BEFORE ME CHANGES: a corrected log or chat line: I redo that round and every deduction resting on it; the rest stays. A changed role or killer: I redo all deductions. A new recording: everything.

I COST: one long run of a strong model, plus a second look at doubtful moments. Guess: 5 to 15 minutes. No paid service. Light on the PC.


## 05 the story angle

I MAKE: one text of about a page for the whole video: the story in one sentence; the hook (the claim and the moment behind it); the chain of beats, round by round (saw / what it proves / did); the turn; the end; what is left out.

I NEED BEFORE I START:
- Truth of the game: his role, the killers, each death (who, where, when, by whom), the result. Must be certain; unsure facts marked. I choose the story from it.
- What he could have known, and when, kept apart from what is only known afterwards. To the second. Each deduction rests on it.
- Meeting record: every line and vote, exact words, speaker, order. I find lies, slips and the vote that turned the game.
- Footage log with times: what is visible, and how clear. A beat needs a moment to show, or a mark that it must be drawn.
- The game's settings and map (killers, vents, visual tasks, cooldown). Proofs depend on them. No component is named for this.
- The channel's taste: stories he liked, angles already used. Nobody in the list gives this.

I CAN START WITH LESS IF: I have the truth and the meetings but only a rough log. I would recheck the hook and any beat whose moment is not visible.

I WOULD ASK THE USER:
- Nothing is required. I do not ask him to pick the story.
- Optional: "Was there a moment you were proud of, or a reason we cannot see?" Saves guessing his thoughts. If no answer: I use only reasons the footage supports.

WHAT I HAND ON MUST HOLD:
- One story, one viewpoint, with hook and end.
- Each beat: time in the recording, the evidence, what it proves, what he did, how sure.
- For each deduction: why the other explanations fail.
- What the viewer knows at each point, and what is held back until when.
- Beats with no footage, marked.
- Mood per beat; rough share of the 2 to 3 minutes.

PER ITEM: no. One per video.

WHAT GOES WRONG MOST:
- Weak reasoning: the clue does not prove it (an agent that checks against the truth).
- He "knows" something too early (code if times are listed; else an agent).
- A hook the game does not pay off (an agent).
- A retelling of the whole game, too many beats (an agent; code can count).
- A clever reason he never had (only the user).
- True but dull (only the user, finally).

WHEN SOMETHING BEFORE ME CHANGES:
- Killer, role or result: start again.
- One death, time or chat line: recheck the beats using it and all that follow from them; keep the rest.
- Log times shift: keep the story, update the times.

I COST: one strong model, one long think plus a check of the logic. Text only, no paid service, light on the PC. A few minutes (guess).


## 06 the script

I MAKE: one text: the numbered lines the narrator says, grouped by round (hook, rounds, end), about 350-500 words (guess). Beside each line, not spoken: the recording time or meeting line it rests on, and its mood.

I NEED BEFORE I START:
- Story angle: the hook, the end, the 3-5 turns between, what to leave out. Text. I build the order on it.
- Truth of the game: role, killers, each death (who, where, when), and what he knew at each moment, apart from what came out later. Exact. Every deduction rests on it.
- Footage log: who he saw, where, doing what, with times to about 1 second, unsure sightings marked. For true details, and to know what can be shown.
- Meeting record: chat word for word, who said it, who voted for whom, who left. Exact. For quotes and turns.
- Game facts: map, room distances, vents, kill cooldown, visual tasks, this lobby's settings. No component gives this. Without it, "he could not have got there in time" is a guess.
- Voice speed: words per minute of the chosen voice, to fit the length. A number; roughly is enough.
- Two or three scripts the user likes, for tone. No component gives this.

I CAN START WITH LESS IF: I have angle, truth and meeting record. Without the full log I redo the details and recording times.

I WOULD ASK THE USER:
- "What were you thinking at the key moment?" Saves inventing his reasons. If no answer: I use only what the screen supports.
- "May the narrator sound cleverer than you were?" If no answer: yes for the reasoning, never for events.

WHAT I HAND ON MUST HOLD: final spoken words, stable line numbers, one idea per line, source time per line, a mark on lines with no footage, chat quotes marked, names and colours always the same, hard-to-say names spelled for the voice, mood changes, the reveal line.

PER ITEM: no. One piece: each clue must pay off later. A single line can be rewritten afterwards.

WHAT GOES WRONG MOST:
- Weak reasoning: the proof does not prove it. An agent that checks each deduction against the truth; finally the user.
- He knows something too early. Agent with the truth.
- Event, name or quote wrong. Agent; code for exact quotes.
- Too long. Code.
- Slow hook, dull middle, stiff speech. Agent partly; the user really.
- A line nothing can show. The shot plan maker.

WHEN SOMETHING BEFORE ME CHANGES:
- Angle: write again.
- Truth: recheck every deduction; rewrite that round and what leans on it.
- Log or a quote: fix those lines only.
- Voice speed: trim.
Unchanged lines keep their numbers and words, so their voice can stay.

I COST: model work only, by a strong model: a draft, a reasoning check, one or two rewrites. A few minutes (guess). No paid service. Not heavy on the PC.


## 07 the voice

```
I MAKE: the narration sound: one clean spoken track, one audio file per script line (plus a joined preview), with a list of line number, file, length.
I NEED BEFORE I START:
  the final script, as text split into numbered lines (one breath/idea each), spoken words exactly as to be read; I read them
  delivery notes per line or section: hook, calm reasoning, tension, reveal, joke, win; where to pause or stress; I set tone and pace from them
  how to say odd words: player names, colour names, room names, slang, "vent", "sus"; written as they sound
  the chosen voice (name, language, accent) and base speed; a user decision, kept the same across videos (no component gives this)
  target total length (2 to 3 min) and words-per-minute budget; I check the fit (no component clearly owns this)
  access to a voice service (key) and the user's yes to pay, or his own recorded voice (nobody gives this)
I CAN START WITH LESS IF: the hook and a few sample lines are enough to audition voices and measure real speed. A draft script can be voiced, but changed lines must be redone, and timings and shot plan after them.
I WOULD ASK THE USER:
  which voice, or your own? Saves redoing the whole track. Default: one energetic male English narrator (guess)
  may I spend on a paid voice? Default: no spend until yes
  how are names said / may real player names be spoken? Default: use colours, not names
WHAT I HAND ON MUST HOLD: audio per line tied to the line number; exact length of each; the exact text spoken; trimmed silence, with intended pauses stated; even loudness; no music or effects mixed in; voice, speed and settings used, so a line can be redone to match.
PER ITEM: yes: one piece of work per script line; they share voice, speed, loudness and pronunciation list.
WHAT GOES WRONG MOST:
  names or game words said wrong: agent that can listen; the user
  flat or wrong emotion, hook with no punch: the user, partly a listening agent
  skipped, doubled or garbled words: code (speech-to-text compare), listening agent
  too long for the Short, or dragging: code
  uneven loudness, clipped starts, dead air: code
  a redone line not matching its neighbours: listening agent, user
  sounds robotic: only the user
WHEN SOMETHING BEFORE ME CHANGES: unchanged lines are kept; changed or new lines are voiced again. A new voice, speed or pronunciation fix redoes all affected lines. A reorder keeps files, though joins may need a relisten. Any new length moves word timings, shot plan and captions.
I COST: little model work; paid voice service, cents to under a dollar per video with retakes (guess); 1 to 5 minutes; light on the PC.
```


## 08 the word timings

I MAKE: a list, one per film: every spoken word of the narration with its start and end time (seconds), in order, plus the start and end of each script line and the pauses.

I NEED BEFORE I START:
- The voice: the final narration audio (one file, or one per line with their order and the gaps between). I measure times from it.
- The script: the exact text the voice read, split into lines with stable line numbers. I use it for spelling and to attach each word to its line.
- How names and odd words are written versus spoken (player names, colours, "sus", numbers). I show the written form and time the spoken one.
- The final pace and pauses of the voice (speed-up, silence trimming) done before me, or the list of what was changed.

I CAN START WITH LESS IF:
- Audio without the script: speech-to-text gives rough words; I redo the spelling and line links.
- Script without audio: estimated times from reading speed (guess: off by 0.5 s or more per line); everything timed gets redone.

I WOULD ASK THE USER:
- Nothing. (Guess: how words look on screen belongs to the captions maker.)

WHAT I HAND ON MUST HOLD:
- Per word: written text, start, end, line number.
- Per line: start, end; the total length of the narration.
- Which audio file and version the times belong to, and whether times count from that file or from the film.
- Words I am unsure of, flagged.
- Accuracy: within about 0.1 s (guess), good enough for word captions, cuts, sound effects and arrows.

PER ITEM: no; one job per film. If the voice comes line by line: one per line, sharing the name spellings and line order.

WHAT GOES WRONG MOST:
- Player names or game words misheard or missed: code (compare with script).
- Missing, extra or overlapping words, zero length: code.
- Times drifting or shifted against the audio: an agent that can listen, partly code (speech against silence).
- The voice said something other than the script: code flags it, a listener confirms.
- Times from an old audio version: code, if the version is recorded.

WHEN SOMETHING BEFORE ME CHANGES:
- A line re-recorded: redo that line, shift the later ones.
- Voice sped up or slowed evenly: scale the times; no new listening.
- New voice: all again.
- Script spelling only: keep times, swap the text.

I COST: little model work; no paid service needed with local speech alignment (guess); under 2 minutes for a 3 minute narration; moderately heavy on the PC, so run it alone.


## 09 the shot plan

I MAKE: One list for the whole video, one row per shot (guess: 70 to 120): words covered, start-end, picture kind (footage / card / drawn / meme), recording from-to, zoom target, speed, marks, sound effect, music mood.

I NEED BEFORE I START:
- Final script, lines numbered, each marked seen / worked out / out of his sight: decides the picture kind.
- Word timings, to 0.1 s: I cut and place marks on words.
- Footage log, to 0.5 s: who is visible, where on screen, what happens.
- Meeting record: exact lines and votes, with recording times.
- Truth of the game: names, colours, roles, deaths. No picture may lie or reveal early.
- Story angle: hook, reveal, end get the strongest pictures.
- Look rules (nobody listed gives these): zoom limit, caption area, drawn style, meme count.
- Eyes on the recording: a log is not enough for framing.

I CAN START WITH LESS IF: No voice yet. I guess times from word count, then redo times and split or join shots.

I WOULD ASK THE USER:
- A Short whose look he likes? Saves guessing style. If none: a change every 2 s, few memes.
- May other players' names show? If none: labels use colours, chat stays as it is.

WHAT I HAND ON MUST HOLD:
- Fixed shot numbers; no gaps or overlaps.
- Clips: from-to, target and its place, speed, length.
- Cards: exact lines, highlight, reading time.
- Drawn scenes: who, place, action, what it must prove.
- Memes: feeling, length.
- Captions: areas to keep free.
- Music, effects: mood changes, exact hits.
- Why each picture fits its line.

PER ITEM: No. One maker, so pictures do not repeat and pace varies.

WHAT GOES WRONG MOST:
- Gaps, long shots, short clips, repeated footage: code.
- Picture does not match the line; wrong player: an agent that looks.
- Killer revealed early: an agent with the truth.
- Card too short to read: code roughly, an agent that looks.
- Dull, unfunny: only the user.

WHEN SOMETHING BEFORE ME CHANGES:
- One line: remake its shots, shift later times.
- New voice: keep pictures, redo times.
- Log or truth corrected: recheck shots using it.
- New angle: start again.

I COST: Model work: one long pass, 50 to 100 stills (guess). No paid service. Light on PC.


## 10 the footage clips

I MAKE: one tall (9:16) silent-picture clip per footage shot: cut from the recording, cropped, zoomed, speed-changed or frozen, exact to the shot's length. Plus a short note per clip: source times, crop path, where the target sits on screen.

I NEED BEFORE I START:
- The recording, original file at full resolution and frame rate, unedited. I cut from it.
- Shot plan, per footage shot: id, length in seconds (0.1 s), which moment (source in/out, to 0.2 s), what to aim at (which player/body/vent/face), move (hold, push in, follow, freeze, slow/fast), the line it serves. My order.
- Footage log with positions: where the target is in the wide frame over time (boxes a few times a second). I build the crop from it. (Guess: a second-by-second text log is not exact enough; this is a likely gap.)
- Names matched to colours/looks, so "Red" is the right crewmate. From log or truth of the game.
- Screen areas to keep or keep out (HUD, task list, buttons, any private name or overlay), and the zones captions, arrows and name labels will cover. Nobody clearly gives the zones.
- Frame rate and size of the final video.

I CAN START WITH LESS IF: moments and targets are known but lengths are not: I mark source ranges and crop paths with a few seconds of slack. Later I retrim to the voice; speed changes and zoom timing are redone.

I WOULD ASK THE USER:
- Is there anything on the recording that must never show (names, chat, notifications)? Saves a remake. Assume: hide only obvious personal popups.
- Is the recording the highest quality you have? Saves soft zooms. Assume yes.

WHAT I HAND ON MUST HOLD: shot id; exact duration and frame rate; source in/out; speed; the target's on-screen position over time in the 9:16 frame (for arrows, circles, labels); moments of kill/vent/reveal inside the clip (for sound effects and zooms); flags: weak zoom, moment not found, footage too short.

PER ITEM: yes, one job per footage shot. They share the recording, output settings, look of zooms and the colour-name table. Neighbouring shots must not repeat the same footage or framing.

WHAT GOES WRONG MOST:
- Target out of frame or crop lags it: agent that looks.
- Wrong player, body or instant: agent that looks, against the truth of the game.
- Zoom too soft: agent that looks; code can flag zoom factor.
- Clip too short, long or off by frames: code.
- Footage gives away what the line should not yet show (a kill he never saw): agent with the truth of the game.
- Dead or static picture: code (motion) and agent.
- Feels dull or jumpy: agent partly, the user best.

WHEN SOMETHING BEFORE ME CHANGES:
- Line reworded, same moment, new length: keep crop path, retrim and retime.
- Shot's moment or target changes: remake that clip only.
- Order changes: keep clips, recheck repeats.
- Recording replaced or output shape changes: remake all.

I COST: (guess) little model work if positions come ready; moderate if I must look at frames to find targets (about 30 to 80 shots). No paid service. A few to 20 minutes of rendering; medium-heavy on the PC, one job at a time.


## 11 the chat and vote cards

I MAKE: chat and vote cards, tall 9:16 layer, one per meeting moment the script calls for. Animated clip or picture series (bubbles appear, votes drop in, ejection result), with a list of where each line sits and when it appears.

I NEED BEFORE I START:
- Meeting record: every chat line in exact wording and order, sender name and colour, dead or alive, who called the meeting; every vote (voter, target, skip), tally, result. Exact to the letter. It is all I show.
- Shot plan: which meeting, which lines, which to highlight, show order, hold time, space left for captions. I cut down to these.
- Word timings: the second each highlighted line or vote is spoken, to about 0.1 s. I time reveals to it.
- Recording (frames of each meeting screen): to copy the look, avatars and hats, and check the record.
- Truth of the game: what may be revealed at that moment (anonymous votes, a role). I avoid spoiling.
- A look guide (nobody gives this, guess): fonts, colours, crewmate art, card style, safe areas, shared with captions and drawn scenes.
- Rule on names and rude chat (nobody gives this): whether other players' names or words are hidden or changed.

I CAN START WITH LESS IF: meeting record plus script lines only. I make still cards at full length; timing, crop and highlight are redone once the shot plan and word timings arrive.

I WOULD ASK THE USER:
- Show other players' real names? Saves a privacy redo. Default: show colour names only.
- Real chat screen cropped, or clean redrawn cards? Sets the whole method. Default: redrawn in the game's style.
- Was voting anonymous, if unreadable? Default: show only what the screen showed.

WHAT I HAND ON MUST HOLD: per card: meeting number, script line it serves, file, length, size and see-through background, screen area used, reveal times (for sound effects and captions), highlighted line and its position (for arrows and zooms).

PER ITEM: yes: one piece of work per meeting moment. They share the look guide, player colours and names, and one card template.

WHAT GOES WRONG MOST:
- Wrong or paraphrased line, wrong voter or colour: code against the record; record errors need an agent looking at the frames.
- Too small or too much to read on a phone: agent that looks.
- Text overflow, emoji or non-English letters missing: code and agent.
- Reveal out of step with the voice: code.
- Hidden under captions: code (areas) and agent.
- Gives away the answer early: agent.
- Does not feel like the game: only the user.

WHEN SOMETHING BEFORE ME CHANGES:
- New word timings or voice: keep the art, redo timing only.
- Script or shot plan: keep the template; remake affected cards.
- Meeting record fix: remake that meeting's cards.
- Look guide: restyle all.

I COST: template once: moderate model work. Each card: little, mostly code. No paid service. A few minutes of rendering, light to medium on the PC (guess).


## 12 the drawn scenes

I MAKE: short drawn crewmate scenes; one tall 9:16 clip (about 1-6 s, guess) per item, silent, movement included; plus a note of its key moments.

I NEED BEFORE I START:
- Shot plan, the drawn lines only: id, exact length (to 0.1 s), the line, what must be seen and what it means (deduction, unseen event, comparison). I draw to it.
- Word timings for those lines (within 0.1 s): reveals land on the word.
- Truth of the game: who (colour, name, hat/skin), where, who was alive or dead, order of events; and whether it is fact or the narrator's guess. A guess must look like one.
- A crewmate art kit and map rooms in the game's look (nobody on the list gives this).
- One style sheet: colours, line, how guesses, flashbacks and names look; shared with cards and arrows (nobody gives it).
- Caption safe area: where I must keep faces and action clear.
- Footage stills of the players and rooms, to match looks.
- Who draws name labels and arrows (me or the cut), so none are doubled.

I CAN START WITH LESS IF: script, truth and estimated lengths: I can draw characters, rooms and storyboards. I redo timing when the voice arrives; whole scenes if the line changes.

I WOULD ASK THE USER:
- A style or example you like? Saves redrawing all. Else: flat, game-like.
- Have you character art, or may we use the game's look? Saves a rights and style redo. Else: I draw my own crewmates in that look (guess that this is acceptable).

WHAT I HAND ON MUST HOLD: scene id and script line; clip length and frame rate; key moment times (for sound effects, zooms); safe area kept; labels already drawn; fact or guess; a still for checking.

PER ITEM: yes: one piece of work per drawn scene; they share the art kit, rooms, style and player colours.

WHAT GOES WRONG MOST:
- Wrong colour, room, body or who is alive: agent against the truth.
- Shows something that never happened, or a guess as fact: agent.
- Wrong length or size: code. Action off the word: code if moments are listed, else agent watching.
- Unclear at phone size, too busy or too still: agent looking.
- Style clashing with footage, stiff or not funny: agent partly, really only the user.

WHEN SOMETHING BEFORE ME CHANGES: art kit, rooms and style stay. Timing change: retime. Line wording only: often keep. Truth or angle change: remake the affected scenes; other scenes stay.

I COST: model work moderate to high, most on the first kit, then little per scene (guess 3-10 scenes, 2-10 min each). No paid service. Rendering light to medium on the PC, one at a time.


## 13 the memes

```
I MAKE: the memes: one per meme shot; a picture or a short clip (1-2 s), tall-safe, with its own text if it has any and a note of where it came from. Also "no meme fits" for a line.
I NEED BEFORE I START:
- Shot plan: the list of meme shots: id, the line spoken, the seconds it lasts, what is on screen before and after. I pick one meme per shot.
- Script: the whole text, so the joke fits the line and doesn't spoil a later reveal.
- Story angle: the tone (cocky, tense, funny) and who is being mocked.
- Word timings: the word the punchline lands on, to 0.1 s (guess: needed for clips only).
- A meme supply: a library with tags (feeling, meaning, length), or permission to download. Nobody in the list gives this.
- Rights rule: what may be used in a posted video (guess: most memes are other people's work). Nobody gives this.
- Frame rule: tall size, where captions sit, so I don't get covered. Nobody clearly gives this.
- List of memes used in earlier videos, to avoid repeats. Nobody gives this.
I CAN START WITH LESS IF: script and angle only: I suggest memes per line by feeling. Lengths, trim and punchline timing are redone once the shot plan and voice exist.
I WOULD ASK THE USER:
- Have you a meme folder, or may I download? Saves hunting; if silent: download nothing, leave the shot to a drawn scene.
- Which kind of memes, and any you hate? Saves swaps; if silent: well-known, clean, no real people in politics.
- May others' film or TV clips appear? Saves claim trouble; if silent: still pictures or own-made only.
WHAT I HAND ON MUST HOLD: shot id; file; exact length and in/out; the moment of the punchline inside it; size and safe crop; whether it has sound (default muted); text burned in; source and rights.
PER ITEM: yes: one piece of work per meme shot; they share the library, the tone and the no-repeat list.
WHAT GOES WRONG MOST:
- Joke doesn't fit the line or feels forced: agent that can look; finally the user.
- Stale or cringe meme: mostly the user.
- Too long, cut before the punchline: code for length, agent for punchline.
- Text unreadable or cropped, under captions: agent that looks; code partly.
- Same meme twice: code.
- Rights claim: only shows after posting (source note: code).
- Meme sound fights the voice: code measures, user hears.
WHEN SOMETHING BEFORE ME CHANGES: line reworded, same meaning: keep the meme, retrim. Meaning or tone changes: pick again. Voice retimed: only retrim. Shot dropped: discard, keep in library.
I COST: guess: little model work (looking at candidates), under 1-3 minutes per video with a tagged library; much more if hunting the web. No paid service. Light on the PC. Building the library the first time is the real cost.
```


## 14 the captions

```
I MAKE: a change of the video: captions word by word, burnt over the picture. Also a timed text list (word or small group, start, end, style, position). One per video.
I NEED BEFORE I START:
 - The word timings (8): every spoken word with start and end, within about 0.1 s, timed on the final voice. Sets when each word shows.
 - The script (6): exact text with punctuation. Fixes mishearings and splits lines.
 - The names list (from 3/4): right spelling and colour of every player, and who "I" is. For spelling and colouring names.
 - The shot plan (9) with timing on the final voice: per moment, what is on screen (chat card, vote, drawn scene, meme, footage) and which areas must stay clear (faces, bodies, labels, card text). Sets position, or no caption.
 - Labels and arrows with their place and time (no component clearly makes them: a finding).
 - One caption style: font, size, colours, outline, emphasis words, the phone app's safe areas. Nobody gives this: a finding. It should hold across videos.
I CAN START WITH LESS IF: script only, I can choose word groups and emphasis; timings are added later. Without the shot plan I use a default lower-middle position and move captions afterwards.
I WOULD ASK THE USER:
 - "Which caption look? (show 3 samples)" Saves restyling every video. Default: big bold white, black outline, spoken word highlighted, names in player colour, 1 to 3 words at once.
 - "Any swearing or words to soften on screen?" Default: show what is said.
 Both asked once, then remembered.
WHAT I HAND ON MUST HOLD: each caption's text, start, end, position box, emphasised words. The cut needs the layer to drop in; the shot plan, cards and drawn scenes need the reserved caption area; the check needs the list to compare with the voice.
PER ITEM: no (one pass over the video). Shares the one style.
WHAT GOES WRONG MOST:
 - Captions late or early, drifting: code (against timings), and an agent listening.
 - Wrong words or player names: code (against script).
 - Covering a face, body, chat or vote; hidden under the app's buttons: agent looking at frames.
 - Text too long for the width, flashing too fast: code.
 - Unreadable on bright footage, ugly or dull style: agent partly; taste only the user.
WHEN SOMETHING BEFORE ME CHANGES: style is always kept. New voice or script line: retime and regroup those lines (code). Changed shot: only move positions there.
I COST: little model work (picking groups and emphasis, a few cents, guess); no paid service; layout is code, under a minute; burning in is part of the render, light to moderate on the PC (guess).
```


## 15 the music

I MAKE: the music: one sound track as long as the video, cut and faded to the mood changes, plus a list (mood, start, end, level, track, licence/source). One per video.

I NEED BEFORE I START:
- Script, final, split into parts marked with mood (hook, calm, suspicion, meeting, kill, reveal, win/loss): I choose a mood per part.
- Story angle (role, tone, ending): sets the overall feel and last cue.
- Word timings of the final voice, to about 0.1 s: I place changes, drops and pauses between words.
- Shot plan with exact times of kills and reveals, and meme or game sounds that carry their own audio: I duck or stop there.
- Sound effects list with times: so hits do not clash.
- The voice sound itself: to set the music under it.
- A library of tracks cleared for monetised use on the target platforms, with mood, tempo and licence (nobody in the list gives this).
- The channel's taste: a reference Short or a usual style (nobody gives this).

I CAN START WITH LESS IF: the script with moods and a guessed length: I pick the tracks. Cuts, fades and levels must be redone once real timings exist.

I WOULD ASK THE USER:
- Where do your tracks come from, or may we use a free or paid library? Saves copyright claims. Default: free tracks cleared for monetised use.
- Any music you like or hate (a sample Short)? Saves redoing the mood choice. Default: light sneaky for play, tense for suspicion, drop before reveals.
- Post with music, or add a platform sound yourself? Saves wasted work. Default: music baked in.

WHAT I HAND ON MUST HOLD: the track from 0 to the end, exact change points, level relative to voice, where it goes silent, and each track's licence and credit line.

PER ITEM: no: one track per video. Picking per mood can be separate; they share the library and loudness.

WHAT GOES WRONG MOST:
- Music drowns the voice: code (levels), user by ear.
- Changes land off the story beat: code, if beats are marked; a listening agent.
- Mood feels wrong or cheesy: mostly the user (guess).
- Ugly cuts or loops, silent gaps: code finds gaps; ears find bad joins.
- Copyright claim: code checks the licence list; the platform's own matching may only show after upload.
- Too many changes, restless: listening agent, user.

WHEN SOMETHING BEFORE ME CHANGES:
- Voice retimed: keep tracks; redo cut points and ducking.
- Script lines added or removed: keep tracks where moods stand; recut.
- Story angle changes: choose again.
- Only pictures change: keep all, unless beats move.

I COST (guess): little model work; no paid service with a free library (paid: a subscription); 1 to 3 minutes; light on the PC.


## 16 the sound effects

I MAKE: sound effects placed on the timeline: one short sound per marked moment (kill, zoom, reveal, pop-in, vote, ejection, win), plus a cue list (sound, exact time, loudness). A change to the video's audio track, delivered as separate clips or one effects track.

I NEED BEFORE I START:
- A library of effects I may use (licence clear for YouTube), tagged by use. No component gives this. I pick from it.
- Shot plan: for each line, what happens on screen and which moments deserve a sound (kill, zoom, reveal, meme, card). I choose sounds from it.
- Exact times of those moments on the final timeline, within about 0.1 s: clip cuts, zoom starts, arrow/card pop-ins, the kill frame. Taken from the footage clips, cards, drawn scenes or the cut.
- Word timings: so a hit lands on the key word and does not cover speech.
- The voice audio and its loudness: to set effect levels under it.
- The music plan (mood changes, stops, loudness): so effects and music do not clash.
- The script and story angle (tone per part): to know a suspense moment from a joke.
- Whether the footage keeps its own game sound, and where: to avoid doubling a kill or report sound.

I CAN START WITH LESS IF:
- Script plus shot plan: I pick the sounds and pin them to words. I redo only the times once clips and cut exist.

I WOULD ASK THE USER:
- How busy: sparing or meme-style? Saves a whole redo. Default: moderate, about one every 3 to 5 s (guess).
- Do you have sounds you like or a channel to match? Saves a redo. Default: common free effects.
- May I use the game's own sounds? Default: only what is already in your recording (guess that this is safe).

WHAT I HAND ON MUST HOLD: each effect's file, start time, length, loudness, the event or word it is tied to (so it can move with it), its source and licence, and where the music or footage sound should dip.

PER ITEM: yes: one small piece per marked moment; they share the library, the loudness level and the style. Best done in one pass so sounds do not repeat.

WHAT GOES WRONG MOST:
- Late or early hit: code (against event times), an agent that looks at frames and timings.
- Drowns the voice, or clips: code (loudness measure).
- Too many, or the same sound over and over: code counts; taste is the user's.
- Wrong mood (joke sound on a serious reveal): an agent that reads script and cues; really only the user hears it.
- Doubled with the game's own sound: an agent that can listen.
- Unlicensed sound: code, if the library records licences.

WHEN SOMETHING BEFORE ME CHANGES:
- Voice or cut retimed: keep the choices, move the times by their tied word or event.
- Script lines or shots changed: redo only those moments.
- Angle or tone changed: repick all.
- New music: recheck levels only.

I COST: little model work (one short pass, guess under a minute of thinking per video); no paid service if the library is free or already owned; a few minutes to place and mix; light on the PC. Building the library is a one-time job.


## 17 the cut

I MAKE: a change of the video: the finished 9:16 Short (one file, picture and mixed sound) plus its editable timeline.

I NEED BEFORE I START:
- Shot plan: each line's picture, sounds, layers, zoom target, tied to word numbers. My timeline.
- Voice: final audio, even level. Sets all timing.
- Word timings: to about 0.05 s; place cuts and hits.
- Footage clips: per shot, sharp, 0.5 s spare each end, game sound separate, with the target's position over time.
- Chat/vote cards: phone-readable, transparent.
- Drawn scenes and memes: clips at planned length.
- Captions: overlay layer, or style and word grouping.
- Arrows, circles, labels: what, where over time, when. No component clearly makes these (finding); I assume I draw them from the shot plan.
- Music: tracks and mood change times. Effects: files and exact moments.
- Layout and sound rules: safe zones, caption and card areas, loudness, frame rate. Nobody gives this (finding).

I CAN START WITH LESS IF: voice, timings and shot plan exist: rough cut with grey boxes; swap pictures in later. A draft voice means redoing timing.

I WOULD ASK THE USER:
- Game sound under the narrator? Saves a remix. Default: quiet, louder on kills.
- Show players' names? Saves blurring later. Default: keep.
- Which app? Saves moving captions. Default: safe for all big ones.

WHAT I HAND ON MUST HOLD: video; each line's time and sources; missing or stand-in items; length, loudness, stretches over 3 s with no change.

PER ITEM: no, one video. Rounds could be built separately, sharing voice, music and style.

WHAT GOES WRONG MOST:
- Black frames, gaps, clipping, wrong length: code.
- Picture does not match line, crop loses target, arrow off: agent that looks.
- Captions cover faces or cards: agent that looks.
- Music or effects drown voice: code measures, user truly hears.
- Dull pace: agent partly, user finally.

WHEN SOMETHING BEFORE ME CHANGES: keep untouched shots. New picture: swap, re-render. Revoiced line: re-time it, shift the rest, redo its captions and effects, check music. New angle or script: nearly all again.

I COST: small to medium model work if the shot plan is exact; no paid service; 5 to 15 minutes per full render (guess), heavy on the PC.


## 18 the check

I MAKE: a fault list (text), one line per fault: the time or item, what is wrong, how bad (must fix / should / small), who owns the fix; plus pass or fail. One list per check, of a part or of the finished cut.

I NEED BEFORE I START:
- The thing to check: the file as made (video, sound, card, text); I look and listen
- The truth of the game, with times and how sure each fact is: every claim is compared to it
- Meeting record, exact words, names, votes: compare the cards
- Story angle and final script: does the story hold, hook in 3 s, end on vote or win
- Shot plan with start and end per line: what should be seen and heard when
- Word timings: captions against voice
- The original recording: confirm the footage shows what is claimed
- Which source recording and time each clip came from
- A written standard with limits (readable text size, loudness, longest still moment, safe zones) - nobody listed gives this (finding)
- The user's taste: what he rejected before - nobody gives this (finding)
- A way to hear the sound, not only measure and transcribe it - may be missing (finding)

I CAN START WITH LESS IF: I have script + truth only (logic and fact check before anything is made), or one part alone. The finished cut still needs a full pass later.

I WOULD ASK THE USER:
- "Watch it once: does the voice, music and pace feel right?" Saves publishing a bad-sounding video. If none: I say sound is unjudged, measured only.
- "May the narrator claim more than you knew or did that game?" Saves a script rewrite. Assume: the thinking may be sharper, events never changed.

WHAT I HAND ON MUST HOLD: exact time or item id; a frame or quote as proof; expected against found; owner component; blocking or not; what I could not check.

PER ITEM: yes, one check per part and one of the whole cut; they share the truth, script, shot plan and the standard. The whole-cut pass cannot be split fully.

WHAT GOES WRONG MOST (my faults):
- Passing a false claim or a timing impossibility: an agent, if the truth is right
- Missing the crop off the subject, unreadable chat: agent looking at frames
- Missing faults between sampled frames: code (every frame for black, freezes, loudness, caption sync)
- Weak hook, dull, voice or humour off: mostly only the user
- Inventing faults or nitpicking, causing endless redo: the director, the user
- Trusting a wrong truth: only the user

WHEN SOMETHING BEFORE ME CHANGES: keep the standard and checks of untouched parts; recheck the changed part, its neighbours, and the whole cut (quick pass for timing, sound, captions). A truth or script change means checking all again.

I COST: model work high for the full cut (guess: many frames, 5-15 min); parts small. Speech-to-text and frame pulling are moderately heavy on the PC, one at a time. No paid service needed (guess).


## 19 the director

I MAKE: decisions, as text. One short direction sheet at the start (promise, mood, length, limits), then a decision list: what disagreed, who is right, who redoes what. At the end: "ready to show the user" or not.

I NEED BEFORE I START:
- The user's wishes: text; length, language, taste, spending limit. They settle ties. No component gives this.
- Truth of the game: text with times, each fact marked seen / worked out / guess. Exact. It wins every quarrel about facts.
- Story angle: a few lines (hook, turns, end). I approve it before the script.
- Script: numbered lines, each pointing to its proof. I approve it before the voice is paid for.
- Shot plan: list by script line. I approve it before pictures are made.
- The check's findings: list with time, fault, how bad, which part. I send each to its maker.
- Which version of each part was made from which version of the others. No component gives this.

I CAN START WITH LESS IF: I have only the wishes and the recording's length and result. I write a rough sheet, and redo it once truth and angle exist.

I WOULD ASK THE USER:
- "Is this the story you want?" (angle, hook, end). Saves a whole wrong video. No answer: I take the angle with the strongest proof.
- "May we spend on the voice, and how much?" No answer: no spending; work stops before the voice.
- "Any video whose feel you want?" Saves taste rounds. No answer: fast, clever, a bit funny (guess).
- "Is the finished cut right?" No answer: it stays unapproved.

WHAT I HAND ON MUST HOLD: each decision with its reason, the part and line or time it touches, who must act, what stays untouched. One current version only.

PER ITEM: no; one director per video. Small work per quarrel; all share the direction sheet.

WHAT GOES WRONG MOST:
- Approving a claim the footage does not prove: an agent that can look.
- Clever-sounding but weak deductions: an agent partly; the user best.
- Old and new versions mixed: code.
- Endless redoing: code (count rounds; I suggest two, a guess).
- Fixing the part where the fault shows, not where it began: an agent.
- Dull, or music and voice feel wrong: only the user.

WHEN SOMETHING BEFORE ME CHANGES:
- Wishes or truth: recheck the sheet and every decision resting on them.
- Angle: keep wishes and limits; redo the rest.
- Script line: keep all but that line's voice, timings, shots and captions; later times shift.
- One picture or sound: keep everything; recheck that moment.

I COST: model work only: about 4 to 6 short readings with a strong model, more per repair round (guess). Few minutes each. No paid service. Not heavy on the PC.
