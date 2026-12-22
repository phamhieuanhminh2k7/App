# The talking video: a person speaking to the camera

Domain study, 2026-12-22. Signs of how sure I am: **[several]** seen in several sources, **[one]** in one source, **[mine]** my own
conclusion, **[measured]** measured on this PC. I read pages about the examples and tools; I did not watch the videos or try the tools.
No media was downloaded; one study was read as a PDF (1.6 MB).

**In five lines**
- The words are the footage here. Editors read a transcript, choose, order, listen, and only then think about pictures. The app can do this well.
- The first thing the owner approves is not a script but a **cut on paper**: which of the speaker's own sentences stay, in what order.
- One new thing decides everything: **a cut made of words**. Each word has a number and a time in the recording, and a film is a list of those numbers. An agent then *cannot* make the speaker say a word he did not say.
- It can still make him *mean* something else. So code finds every joint, a second agent judges it, and the owner sees all of them on one page.
- An hour of footage costs this laptop about 15 to 30 minutes of speech-to-text. That is bearable. The real limits are hearing (no agent hears tone) and disk space.

---

## 1. The kind of video

Somebody talks: a founder, a customer, a teacher, two people in an interview, a speaker on a stage. The user brings long footage, one or
several cameras, sometimes a separate microphone, sometimes slides. He wants one finished video and often five to ten short clips.

| Example | Kind | What to learn from it |
|---|---|---|
| [Ken Robinson, "Do schools kill creativity?"](https://www.youtube.com/watch?v=iG9CE55wbtY) (TED) | a talk | TED edits [lightly](https://www.ted.com/about/our-organization/ted-talks): the warm-up chatter and too many "um"s go, the meaning is not touched |
| [Patrick Winston, "How to Speak"](https://www.youtube.com/watch?v=Unzc731iCUY) (MIT) | a lecture | one teacher and his board; the content carries it |
| ["So Yeah, We Tried Slack..."](https://www.youtube.com/watch?v=B6zVzWU95Sw) (made by Sandwich) | a customer's story as a video | the customer's doubt comes first. It is a polished production, not a plain testimonial from raw footage |
| [The Diary of a CEO](https://www.youtube.com/@TheDiaryOfACEO) | interview with several cameras | each episode opens with a trailer cut from the talk: [about 90 seconds, a whole small story, changing angles and reactions, tested in versions](https://www.journalism.co.uk/doacs-anthony-smith-on-creating-podcast-trailers/) |
| [OpenSesame's launch](https://x.com/jai_mansukhanii/status/1948398075791253853) | a founder's announcement | sincere words straight to the camera, [script written first](https://speedrun.substack.com/p/how-to-make-a-viral-launch-video) |

**What separates the good ones**
1. **They start where it takes off.** TED tells its organisers to [cut the greeting and open on the most compelling line: 5 to 10 seconds to hold a viewer](https://www.ted.com/participate/organize-a-local-tedx-event/tedx-organizer-guide/video-photography/video/video-editing) [one, and it fits all the others].
2. **One spine.** A long recording holds a [much shorter story](https://www.descript.com/blog/article/how-to-edit-an-interview-video-making-a-captivating-narrative); the rest goes, even when it is good [several].
3. **It still sounds like a person.** NPR's trainers [leave some stammers in](https://www.npr.org/sections/npr-training/2025/05/29/g-s1-65686/how-to-decide-what-to-cut-or-not-in-an-interview) on purpose [read as a search extract].
4. **The sound is clear.** Bad picture is forgiven sooner than bad sound [mine; often said].
5. **The right length for its use.** Lessons: under 6 minutes; people often leave before half of a video longer than 9 ([study of 6.9 million viewings](https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf)). Testimonials: [around 2 minutes](https://www.heavybit.com/library/article/how-to-film-your-first-customer-testimonial) [several, all advice].
6. **The person is happy to be in it.** NPR: nobody should be surprised by what they hear themselves saying.

---

## 2. How makers make it today

| # | Step | Who, with what | Notes |
|---|---|---|---|
| 1 | Name and sort the files; line up cameras and microphone | assistant; Premiere, Resolve | By a clap, timecode or the shape of the sound. Two devices also **drift apart**: one camera was measured at [33 parts in a million, out of sync after about 8 minutes](https://hackaday.io/project/176196/log/196203); that is 0.12 s in an hour, so one sync point at the start is not enough [several] |
| 2 | Transcript | service, a person, or the editing program | Names and jargon come out wrong [several] |
| 3 | **Read it all and mark every good line**, generously | the editor | [Boruff](https://toddboruff.substack.com/p/my-interview-editing-process), [an accepted answer in Adobe's forum](https://community.adobe.com/questions-729/how-do-you-turn-a-45-minute-multicam-interview-into-a-3-minute-video-without-missing-the-best-parts-1656532) |
| 4 | **Paper edit**: put the lines in order, like cards on a table | the editor, sometimes with the client | Shows what is missing and how long it will be. **The story is decided here** |
| 5 | String the lines together and **watch them** | editing program | A line that reads well may be mumbled, and a flat line may be strong on camera: "transcript for structure, ears for delivery" [several] |
| 6 | **Radio edit**: cut until it works with eyes closed | the editor | Stumbles and pauses go here. **The rhythm is decided here** |
| 7 | Choose cameras | by hand, or by a program that follows who speaks | Story and camera are not chosen at the same time (same forum answer) |
| 8 | Lay pictures over (b-roll) | editor | One editor would [rather keep a jump cut than cover it with a random picture](https://www.nyfa.edu/student-resources/how-to-edit-an-interview-for-a-documentary/) [one] |
| 9 | Names, titles, captions | | TED's rule for its own talks: no text over the talk, slides shown full frame |
| 10 | Sound, colour, music | last, when the picture is fixed [several] | Order for sound: noise, then tone, then level |
| 11 | Approval | the client, most often at rough cut and fine cut; [2 to 4 rounds](https://beverlyboy.com/film-technology/the-revision-cycle-how-feedback-refines-film-and-video/) | One producer gets the [sound bites approved first](https://creativecow.net/?p=791549), before any rough cut [one] |
| 12 | Clips | editor or a clip finder | |

**Time.** No good survey exists. TED: [a full day for an 18-minute talk](https://www.ted.com/about/our-organization/ted-talks). A one-hour podcast
with several cameras: from 2 hours to 8, by different sellers and hosts [weak].

### The tools made for this
| Tool | Does well | Gets wrong, and what people complain about |
|---|---|---|
| **Descript** (edit the text, the video follows; an agent called Underlord) | Deleting words is the most natural way to edit speech; a removed word can stay visible, struck through | [Chopped cuts after removing "um"; pauses after a full stop shortened like all others, so speech sounds rushed; laughter removed as silence](https://feedback.descript.com/feature-requests/p/filler-words-dont-ignoreremove-unless-they-can-be-cleanly-removed). It answered with ["avoid harsh cuts"](https://help.descript.com/script-editing/filler-words.md): a word that cannot come out cleanly stays. A reviewer: the agent [removes repeats that were meant](https://chasejarvis.com/blog/descript-underlord-ai/). Its strong noise cleaner can [leave silence where speech was in very loud recordings](https://help.descript.com/hc/en-us/articles/12951174804621) |
| **Premiere**, text-based editing | Inside a full editor; pauses and "um"s as things you can search | [Adobe admits](https://community.adobe.com/bug-reports-728/known-issue-inaccuracies-in-pause-and-filler-filtering-and-language-detection-in-premiere-26-2-26-5-27-0-1629693) that pauses and fillers are found less well since version 26.2; users lost words when cutting pauses |
| **Resolve 20** | [SmartSwitch](https://www.blackmagicdesign.com/media/partial/release/20250404-02) picks the camera of who speaks; IntelliScript builds a cut from a *script* | IntelliScript does not help when no script exists |
| **AutoPod** | Fast camera switching, $29 a month | [Needs one microphone track per person; cannot tell a meant pause from dead air; reactions still need a person](https://diyai.io/ai-tools/video-generation/reviews/autopod-review/) |
| **Opus Clip** and other clip finders | Ideas in minutes | [Cuts before the punchline, drops the sentence that gives sense; the "virality score" does not predict](https://www.eesel.ai/blog/opusclip-reviews); captions with errors [several] |

**What the complaints have in common [mine]:** the tools judge *sound* (silence, loudness) or *text*, never both, and none says what it
did to the meaning. That is the opening for this app: slower, but it knows why each cut is there and can show it.

---

## 3. The workflow in the app's logic

**No script comes first. What that changes**
- *The first gate is a cut on paper* (`story`): the film in one sentence, then the speaker's own sentences in order with their seconds. The owner approves **a choice**, not a text somebody wrote. He cannot rewrite a sentence there, only choose others or ask for a new recording.
- *The second gate is the talk itself* (`rough`): the cut with main camera, no pictures, no music. Paper cannot show delivery and no agent can hear it, so he must listen here, before money goes into camera and pictures.
- *The brief takes the place of the idea.* Without "who watches and what should they do after", every choice is a guess.
- *A note names a subject, not a second.* "Cut the part about prices": every sentence has a number and the readers' notes give each stretch a subject. The story editor finds all places (said, meant, on a slide, in a title, in a clip), shows the list, changes the cut list; the agents after it adjust only where those sentences were.
- *Everything points back to the source.* A second of the film always knows its second in the recording, so "what did he say after that?" can be answered by opening the source there.

**The order**
1. Keeper -> speech to text, sound cleaner, watchers -> measures, transcript keepers -> readers -> **Story editor: GATE 1, the cut on paper**.
2. Story editor writes the cut list -> **Meaning keeper** (sends back) -> **Fine cutter: GATE 2, the rough cut**. At the same time: clip finder -> clip meaning keeper -> clip makers -> **GATE 3, the clips**.
3. The speaker's pack goes to the speaker, by the owner. His answer may take days; the work goes on, only the final review waits.
4. Camera and picture planner -> picture layer -> titles; sound and colour -> workflow reviewer (sends back) -> **Final reviewer: GATE 4, the final video** -> packager.

**Why he approves there:** 1 is cheap and decides the most; 2 is the first moment a human ear is possible; 3 and 4 are what goes out. If the owner is
the speaker himself, the speaker's answer is "go without".

| Resource | Type | Kind | Gate | What it holds |
|---|---|---|---|---|
| Brief (`brief`) | given | text |  | what it is for, who watches, length, sizes (16:9, 9:16), names spelled right, what must be in, what must not, who the speaker is and what he agreed to |
| Camera footage (`cameras`) | given | video |  | one or more cameras, whole recordings |
| Separate microphones (`mics`) | given | sound |  | one file per person if there is one; may be empty |
| Slides or screen recording (`screen`) | given | video |  | may be empty |
| Owner's pictures and clips (`own`) | given | video |  | product shots, place, logo; may be empty |
| One clock (`clock`) | made | list |  | every file with its start, drift, holes, size, picture and sound faults; the best sound per person |
| Small copies (`small`) | made | video |  | 360p copies of all cameras and the screen, on the one clock |
| Original voice (`voice_raw`) | made | sound |  | the best microphone per person, on the one clock, untouched; kept for ever |
| Words (`words`) | made | list |  | every word: number, seconds, speaker, how sure; and every stretch of voice that has no word |
| Marks (`marks`) | made | list |  | measured per sentence: silences, speed, loudness, pitch; laughter guesses; jumps |
| Cleaned voice (`voice_clean`) | made | sound |  | same length as the original; per stretch the original may be used instead |
| Cleaning: log (`clean_log`) | made | log |  | what was done, levels before and after, whether the words heard are still the same |
| Transcript (`transcript`) | made | text |  | numbered sentences S0001... with speaker, seconds and word numbers; doubtful words marked |
| Reader's notes (`reader_notes`) | made | list |  | per stretch: subjects, claims, strong lines, second takes, limits, private things |
| Picture notes (`picture_notes`) | made | list |  | per camera and stretch: framing, eyes, hands, faults; each slide with its words and seconds; each own picture |
| Cut on paper (`story`) | made | text | **yes** | the film in one sentence; the chosen sentences in order; left out; moved; one other film; doubts |
| Cut list (`cut_words`) | made | list |  | the film as word numbers from the source, in order: nothing else can be spoken |
| Joints (`joints`) | made | list |  | every joint: source words, what was taken out, words now, colour, reason |
| Change: the rough cut (`rough`) | made | change | **yes** | the film as talk: main camera, no pictures, no music, joints beside it |
| Words of the film (`film_words`) | made | list |  | each kept word with its second in the film and its second in the source |
| Camera: change (`cam`) | made | change |  |  |
| Camera: log (`cam_log`) | made | log |  |  |
| Picture wishes (`wishes`) | made | list |  | per sentence that needs one: what must be seen, true picture or mood, from where |
| Picture request (`ask`) | made | list |  | what only the owner has, at most five; may be empty |
| Asked pictures (`asked`) | given, asked for in the run | video |  | what he brings; go without is allowed |
| Pictures: change (`pics`) | made | change |  |  |
| Pictures: log (`pics_log`) | made | log |  |  |
| Titles and captions: change (`titles`) | made | change |  |  |
| Titles and captions: log (`titles_log`) | made | log |  |  |
| Sound and colour: change (`fin`) | made | change |  |  |
| Sound and colour: log (`fin_log`) | made | log |  |  |
| Clip list (`clip_list`) | made | list |  | per clip: word numbers, first line, title, why a stranger understands it |
| Clip joints (`clip_joints`) | made | list |  | as Joints, for the clips |
| Clips (`clips`) | made | video | **yes** | finished short clips, each one alone |
| For the speaker (`pack`) | made | text |  | all words of the film and the clips, joints first, and the small video |
| Speaker's answer (`speaker_ok`) | given, asked for in the run | text |  | yes, or his changes; go without when the owner is the speaker |
| Workflow review (`review`) | made | list |  |  |
| Final video (`final`) | made | video | **yes** |  |
| Post text (`post`) | made | text |  | title, description, chapters, the names, the words 'edited for length' |
| Subtitle file (`subs`) | made | text |  |  |

| Agent | Kind | Reads | Works, in order | Gives |
|---|---|---|---|---|
| **Footage keeper** | tool | cameras, mics, screen | line up all files at start and end; correct the drift; make small copies; choose the best sound | clock, small, voice_raw |
| **Speech to text** | tool | voice_raw, brief | write down every word with its seconds; who speaks; mark voice without a word | words |
| **Voice measures** | tool | voice_raw, words | measure silences, speed, loudness and pitch | marks |
| **Sound cleaner** | tool | voice_raw | take noise away; even the level; compare the words heard before and after | voice_clean, clean_log |
| **Transcript keepers** | Sonnet crew: 1 per 10 minutes | words, brief | mend names and wrong words; make sentences; mark doubts | transcript |
| **Readers** | Sonnet crew: 1 per 10 minutes | transcript, brief | map the subjects; mark strong lines, second takes and limits | reader_notes |
| **Watchers** | Sonnet crew: 1 per 10 minutes and camera | small, clock, screen, own | look at sheets of stills; write what is seen | picture_notes |
| **Story editor** | Opus | brief, transcript, reader_notes, marks | read everything; find the film; order the sentences **After approval:** write the cut as word numbers; mend what the meaning keeper sends back | story / cut_words |
| **Meaning keeper** | Opus, reviewer | cut_words, transcript | judge every joint against the source; read the whole cut as the speaker would | joints |
| **Fine cutter** | Opus | cut_words, joints, marks, words, voice_clean, clock | choose the stumbles that go; set the silences; cut the talk; listen again by transcript | rough, film_words |
| **Clip finder** | Opus | story, transcript, reader_notes, marks, brief | find moments that stand alone; choose start and end by words | clip_list |
| **Clip meaning keeper** | Opus, reviewer | clip_list, transcript | judge every clip against the source | clip_joints |
| **Clip makers** | Sonnet crew: 1 per clip | clip_list, clip_joints, words, voice_clean, clock, small, picture_notes | cut the clip; frame the face for 9:16; captions and a title | clips |
| **Speaker's pack** | tool | rough, joints, clip_list, clip_joints | write the words of film and clips on one page; make a small video | pack |
| **Camera director** | Opus | rough, film_words, clock, small, picture_notes, transcript | choose the camera per sentence; steps in and out; cover the joints honestly | cam, cam_log |
| **Picture planner** | Opus | rough, film_words, transcript, picture_notes, brief | say which sentences need a picture; write the request to the owner | wishes, ask |
| **Picture layer** | Opus | wishes, asked, own, cam, film_words | lay the pictures over his words | pics, pics_log |
| **Titles and captions** | Sonnet | pics, cam, film_words, transcript, brief | name and role; titles for questions and parts; captions | titles, titles_log |
| **Sound and colour** | Sonnet | pics, cam, film_words, clean_log | match the cameras; music under speech; levels | fin, fin_log |
| **Workflow reviewer** | Opus, reviewer | cam_log, pics_log, titles_log, fin_log, titles, fin, joints | read every change log; find what overlaps; check that pictures and titles are fair | review |
| **Final reviewer** | Opus, reviewer | review, joints, speaker_ok, clips, fin, titles, transcript | watch as a stranger; watch as the speaker; check his answer was followed | final |
| **Packager** | Sonnet | final, transcript, film_words, brief | title, description, chapters; subtitle file | post, subs |
**Fixed resources:** Shapes per use (Story editor); the owner's look (Titles); music with licences (Sound and colour).

**Crews.** Transcript keepers, readers and watchers get one subagent per 10 minutes, with 30 seconds shared with the neighbours so that no sentence
is cut in two; clip makers one per clip. Transcript keepers return only corrections, not the text again: cheaper, and nothing is quietly rewritten.

**Reviewers.** Meaning keeper -> Story editor; Clip meaning keeper -> Clip finder; Workflow reviewer -> Camera, Pictures, Titles, Sound and colour.
Two rounds each. The meaning keepers are never given `story`, because it holds the editor's reasons.

**How an agent looks at an hour it cannot watch.** It reads it: an hour is about 9,000 words. Beside it lie numbers per sentence (silence before,
speed, loudness, pitch) and stills: one every 10 seconds is 360 stills, 18 sheets of 20. That finds subjects, faults, slides and closed eyes. It does not
find a warm voice, irony or a tired face between two stills. There the agent writes "listen" and a human decides.

**The tools**

| Tool | State | The code must |
|---|---|---|
| `footage_keeper` | new | read size, rate and length of each file (turn uneven phone rates into an even clock); find offsets by comparing sound at start, middle and end; correct drift; mark holes; make 360p copies; pick the best microphone per person; never copy the originals |
| `speech_to_text` | new here; a working one exists in 'clipping channels' | local program by pieces of 10 minutes with resume, word times, names given beforehand; speaker by microphone if separate, else by voice; mark voice without a word; optional service, only after the owner's yes |
| `voice_measures` | new | silence, words per minute, loudness and pitch per sentence; guesses of laughter from the shape of the loudness |
| `sound_cleaner` | new | filters that only take away or change level; same length; compares words heard before and after; keeps the original |
| `only_source_words` | new | refuse a cut list with a word number that is not in the source or with changed spelling |
| `joint_finder` | new | list every joint with 20 seconds of source on both sides; colour floor by rules: same sentence or not, moved or not, same answer or not, a guarded word removed (not, no, never, but, if, only, unless, about, think, maybe, almost, for us, numbers), silence shortened by more than 1.5 s, laughter removed |
| `cut_talk` | new | make sound and picture from word numbers: cut in the quietest place near the word edge, 10 to 30 ms cross-fade, silences as ordered, the room's own silence in joints; write film seconds against source seconds; works on the edit, not on a rendered file, so any joint can be opened again |
| `heard_equals_list` | part exists (listening by transcript) | write down the finished sound again and compare with the list of words; show each difference with its second |
| `joints_fair` | new | refuse the cut while a joint is RED or not judged |
| `text_places` | exists in part (fit check) | no text over a face, another text or outside the frame |
| `speaker_pack` | new | one page with joints, all words, and a small video; made only, never sent |
| `captions` | exists | captions from word times; must take film_words |
| `colour_match` | new | measure exposure and white of each camera at the same moment and bring them together |
| `loudness` | new or part | measure and set the whole film's loudness; keep voice above music by a set distance |
| `fit_check` | exists | overlaps and lengths |
| `final_words` | new | all words heard, titles and captions of the finished film against the source and the joints |
| `subtitle_file` | new | srt from film_words |
| `look` | exists | any moment of the video as a picture; must also open a source file at a second and give a sheet of stills |
| `edit` | exists | change the video |
---

## 4. The three agents that decide the quality

The transcript and the camera must be right; the film is good or bad, honest or not, in these three.

### 4.1 Story editor: what the film is

You find the film inside the recording. You write nothing: every word you use was said, and you point to it by its sentence number.
- **Say the film in one sentence first**, from the brief: who watches, and what they should think or do after. "A bakery owner sees that switching took a weekend, not a month." A line that does not serve it goes, however good.
- **Read everything before choosing.** Mark generously (three times the length you need), then cut down. The best line often comes late, when the speaker has warmed up, or in the answer to "anything else?".
- **Open on the strongest line that a stranger understands.** No greeting, no "so, um, my name is". "We nearly closed in March" opens; "Yeah, so that's when it changed" does not, because nobody knows what changed.
- **Shapes that work.** Customer: life before, the doubt, the moment of trying, what changed, one concrete number he said. Announcement: what it is, why now, what the viewer does next. Lesson: the question, the idea, one example, the usual mistake; one idea per video. Interview or podcast: keep the order it was spoken in, remove weak stretches whole.
- **Concrete beats general.** "I stopped taking the laptop to bed" beats "it really improved my work-life balance". Of two takes of the same thought use one: the clearer whole one, not a mixture.
- **An answer must stand alone.** If it needs the question, keep the question or put its true meaning on screen in a short title. Never put the answer under another question.
- **Whole sentences.** Choose sentences, not halves. Two pieces of one answer may be joined if everything left out between them would not surprise the speaker. A claim made by joining halves of two sentences is forbidden, even when he would agree with it. Say "missing: he never says the price in one sentence" and ask for a new recording.
- **Keep his limits.** "For us", "I think", "in most cases", "not yet", a condition, a number's "about": they stay with their sentence.
- **Moving a part** is allowed when the thought does not depend on the time. List every move. In an argument, a complaint, an apology or a story told in time, do not move.
- **Paper lies about delivery.** Look at the marks (long silence before, very fast, laughter, voice without a word) and at a still. Where you cannot tell how it was said, write "listen: S0412". Never write that a line is moving or sincere.
- **What you hand over:** the sentence of the film; the lines in order with number, speaker, seconds and words; the length; what was left out in five lines, with the reason; every move; one other film that could be made; open doubts (names, facts, anything he may not want public).
- **A note names a subject, not a second.** "Cut the part about prices": find every place where it is said, meant or shown (a number, "expensive", a slide), list them with their seconds, take out what is about prices, and check that what remains still makes sense: "that's why we changed" may now point at nothing.

### 4.2 Meaning keeper: that he meant it

You did not make this cut, and you work for the person who spoke. You get the recording's own words around every joint and the words as they are now. You are not told why the cut was made. One question: **would he say "yes, that is what I said and what I meant"?**
- **Read the source first, then the cut.** Write in one line what he meant in the source and in one line what a stranger takes from the cut. If the two lines differ, it fails.
- **GREEN, honest without asking:** an "um", a false start ("we went, we decided to..."), a repeated word, a throat cleared, the first of two takes when the second is whole, a silence made shorter, a whole part left out that changes nothing in what stays.
- **YELLOW, the owner looks:** words taken out inside a sentence; two pieces of one answer joined; a whole answer moved; a question removed; a title in place of a question; a long silence before a hard answer made short (the hesitation was part of the answer); laughter removed after a line (the line was a joke).
- **RED, it goes back:** one claim made from pieces of two; a limit removed ("it works" from "it works if you have a small team"); "not", "but", "if", "only", "I think", "about", "for us" gone; an answer under another question; "yes" cut to agree with something else; two interviews shown as one; a silence made longer or a listener's face from another moment, so that he seems to have no answer; a word made from sounds; the only criticism left out of a testimonial that then sounds like pure praise.
- Example. Source: "Honestly the first month was awful, but the support team, they fixed it, and now I'd recommend it to a small shop." Honest: "The first month was awful, but the support team fixed it, and now I'd recommend it to a small shop." Red: "The support team... I'd recommend it."
- **Code's colours are the floor.** You may make a joint worse, never better. RED cannot be approved by an agent; the owner cannot wave it through for another person either: he asks that person.
- **Whole-film test.** Joints can each be fair and the film false. Read the cut alone from start to end: is he surer, angrier, happier or more of an expert than in the recording? What would he miss most? Write it on top.
- **Pictures and captions speak too.** Later you read the finished words, titles and laid-over pictures: a title that says more than he said is a RED.
- **Answer per joint:** number, colour, the source words with the removed ones marked, the words now, one reason in plain words, and what would repair it. At most two rounds; what is still RED is taken out of the film.

### 4.3 Fine cutter: that it still sounds like him

You make the chosen sentences sound like one person talking without being touched. You decide which stumbles go and how long the silences are; code makes each cut in the sound.
- **The aim is a good day, not a machine.** Take out what a listener would notice. Leave some "um"s where he is thinking. If all are gone and all pauses are equal, it sounds cut, and rushed.
- **Take out:** a filler with silence on at least one side; a false start; a word said twice by accident; a cough. **Leave:** a filler glued to the next word ("umwe"), unless the whole phrase goes; a repeat said for weight ("never, never"); laughter; a breath before a big line.
- **"No word" is not "nothing there".** The transcript leaves out many "um"s, laughs and words said low. Where code marks voice without a word, treat it as something said until a second reading or the owner says otherwise. Never cut it as silence.
- **Silences.** Inside a sentence 0.1 to 0.3 s; between sentences 0.3 to 0.6; after a thought that must land 0.8 to 1.2; before a hard answer keep the true length. Never cut to zero, never make one longer than it was, except to give a joint between two parts up to the length of his own usual pause.
- **Where to cut:** in the silence before the breath, so that the breath belongs to the sentence that follows it. Not inside a word, not in an "s", not with the tail of the room's echo cut off. Two breaths in a row means a bad joint.
- **The tune.** A sentence that ended going up, followed by a new beginning, sounds broken. Code marks a jump of pitch, loudness or speed over a joint; choose another take, or put a change of camera and a normal pause there.
- **The picture at the joint** (when no other camera exists): a small step in or out of 15 to 25 per cent, on a new thought, not at every "um". Three small jumps in one sentence: put a stumble back, or cover that sentence with a true picture. Never a computer-made face between two cuts.
- **Show or hide.** A removed stumble may be hidden. Where meaning was left out or a part was moved, let it be seen: another camera, a clear step, a title. Do not lay a picture over a YELLOW joint to make it disappear.
- **His voice stays his.** No change of pitch, no stretching, no words made, no pace step like the narrator's.
- **After each version** code writes down again what is heard and compares it with the list of words. Any difference is a fault of the cut. Say the three joints you trust least, with their seconds, so that the owner listens there first.

---

## 5. New functions the app needs

I did not read the app's code (the brief), so sizes are estimates.

| # | Function | Which step fails without it | Size | A way around it |
|---|---|---|---|---|
| 1 | **A cut made of words**: a film is a list of word numbers from a source; the app makes sound and picture from it and always knows the source second. Joints can be opened again | everything | **large** | cut by seconds as today: works for one short film, but no proof that the words are his |
| 2 | **Speech to text for the owner's own footage**: in pieces, goes on after a stop, names given, voice without a word marked | everything | medium: a working one is in `clipping channels\scripts\` | that script run by hand |
| 3 | **Joint finder and joint page**: all joints with source words, removed words, colour, and two buttons: play the source, play the film | meaning keeper, gates 1 and 2 | medium | a text list with seconds; he will not check it properly |
| 4 | **Lining up cameras and microphones**, with drift | any film with two devices | medium | the owner lines them up elsewhere and gives finished files |
| 5 | **Long recordings**: used where they lie, small copies, the player on an hour | everything over about 15 minutes | medium; how the player does with an hour is untested | the owner cuts the file into parts first |
| 6 | **Voice cleaning that only takes away** | bad rooms | small to medium | give a clean recording |
| 7 | **A page where the text is the film**: read, strike out a sentence, move a part, note on a word | gates 1 and 2 | medium | notes in words ("take out S0412") |
| 8 | **Clips as several results of one video**, each with its own size, note and approval | clips | medium | one project per clip |
| 9 | **Speaker's pack** | approval by another person | small | he writes the mail and exports a video himself |
| 10 | **Camera match and loudness** | several cameras | small | by hand per clip |

**Build 1, 2 and 3 first.** They already make a useful product: one camera, one person, honest cuts. **Not needed:** a computer-made face between
two cuts, corrected eye contact, a copied voice, a score that promises success.

---

## 6. Weak parts of the app's logic

`workflow.json` passed my own check: each resource made once, every read exists, nothing waits in a circle. It has not been loaded into the engine.

| # | What cannot be expressed | Where it bites | The smallest change |
|---|---|---|---|
| 1 | **A list whose items live alone** (the two finished studies say the same) | one refused joint or clip sends all back; six clips share one approval | items with their own state, version, note and approval |
| 2 | **A note that belongs to another agent.** It goes to the maker of the thing | "cut the prices", said on the rough cut, goes to the Fine cutter, but it is the Story editor's work | the agent that gets a note may hand it back up the line, with its reason; the owner sees where it went |
| 3 | **One note, several places** | the prices are in the film, in clip 4, on a slide and in the description | a note on a *subject*: code finds all items made from those sentences and wakes only their agents |
| 4 | **The code's no.** A gate asks only the owner; a reviewer is a model | a RED joint must not pass because an agent was persuaded | a step may have a check by code that no agent can pass over |
| 5 | **An agent that must not see something** | a meaning keeper who reads the editor's reasons will agree with them | "hidden from" on an agent; the page shows exactly what it got |
| 6 | **Approval by somebody who is not the owner** | the speaker, a client, a lawyer | today a variable resource asked for in the run does it (as drawn). Better: a gate with a name on it: "waits for: Anna" |
| 7 | **Work that lasts days** | her answer comes on Thursday | the run may stand still at one resource while the rest goes on; this seems to work today, to be tested over days and a restart |
| 8 | **Empty is fine** | no slides, no second microphone, no request | a mark "may be empty": the readers start without it |
| 9 | **A choice between paths** | one person: no camera changes; a talk: no story search, only trimming; a podcast: nearly everything stays | branches of the skill: "announcement", "testimonial", "lesson", "interview and podcast", "talk" |
| 10 | **One recording, many films** | an hour gives a film today and three more next month | a video may take transcript and copies from another video, without making them again |
| 11 | **No end to sending back** | story and meaning may disagree for ever | a number of rounds; what is still RED is taken out |
| 12 | **The owner cannot answer an agent in the middle** | "is his name Nguyen or Ngyuen?" | doubts stand on top of gate 1 with a place to answer |

If only three: **1, 3 and 4.**

---

## 7. Real boundaries

### The speaker's words: what is honest
The line in one sentence, from [PBS](https://www.pbs.org/standards/blogs/standards-memos/handling-quotations): shortening is allowed, making a statement that was never said is not.
American advertising rules say the same of customers: a testimonial may not be [put out of context or reworded so that it distorts his opinion](https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-255).
Which law holds for the owner's own cases I did not study.

| Edit | Honest? | What the app does |
|---|---|---|
| "um", false start, doubled word, cough | yes | does it, counts it |
| Silence made shorter | yes; not when the hesitation was part of the answer | yellow above 1.5 s |
| A subject left out whole | yes, if it changes nothing in what stays | yellow or green |
| Two pieces of the same answer joined | only if the meaning in between is the same | yellow, seen on the joint page |
| An answer moved to another place | sometimes; editors [disagree](https://ethics.journalists.org/topics/audio/) | yellow, listed, never in an argument |
| Halves of two sentences made into one claim | **no** | red, code finds it, cannot pass |
| "if", "not", "I think", "for us" taken away | **no** | red |
| Answer under another question; a longer silence; a face from another moment | **no**. A film on guns added [eight seconds of silence](https://www.pbs.org/standards/blogs/standards-case-studies/ethically-editing-an-interview) after a question that had been answered at once | red |
| A new word, a repaired word, his voice in another language, moved lips | **no**, whatever he signs | does not exist in the app |

**Two schools, and a choice.** Companies hide joints under pictures. PBS says a joint hidden under b-roll is not open enough: use a change of camera or a visible sign.
I took the middle: a removed stumble may be hidden; a joint where meaning was left out is seen.

**How the line is held:** code allows only words that exist in the source and guards the small words; a second agent judges without knowing the editor's
reasons; the finished sound is written down again and compared; the owner sees each joint; the speaker says yes. **What still gets through [mine]:** irony, a joke taken
seriously, and a film in which every joint is fair but the whole is not. Only people see those.

### Sound: where cleaning ends and making begins
| Side | What |
|---|---|
| **Editing a real recording** (allowed) | choosing the better microphone; taking away hum, hiss, rumble; tone and level; cross-fades of a few hundredths of a second; the room's own silence from the same recording in a joint |
| **The border: his decision** | a noise remover that has *learnt* what a voice is, but only turns parts of the recording down. [DeepFilterNet](https://arxiv.org/pdf/2305.08227) is of this kind and light: about a fifth of the recording's length on one laptop core |
| **Making sound** (not allowed) | programs that build the voice anew from the noisy one. A [study](https://arxiv.org/html/2606.02913) found few wrong words in ordinary noise, but sound that was never there in very loud noise. Also: a word typed and spoken in his voice, a filled gap, a dubbed language, a longer silence made to mean something |

A test that needs no ears: the words heard before and after cleaning must be the same. The untouched recording is kept.

### Speech to text on this laptop
Figures from `D:\Claude\clipping channels\README.md`, **[measured]** there in November (Core Ultra 5 125H, 15.5 GB, no NVIDIA card):

| Way | One hour of footage | Memory | Good for |
|---|---|---|---|
| small English model, 3 at once | about **14 minutes** (4 h 52 min took 67) | about 9 GB free | finding the subjects in many hours |
| large turbo model, one | about **30 minutes** (half the length; measured on a 42 s clip, so an estimate for an hour) | about 3 GB | the transcript one cuts by; other languages |
| + exact word times | up to 25 minutes more if done for all (from 18 s for that clip, loading included); only for chosen sentences: a few minutes | 1.2 GB | the cut itself |
| A service, for example [AssemblyAI](https://www.assemblyai.com/pricing.md) | minutes; **$0.23** with speakers, $50 free at the start | none | many hours, several speakers; [keeps "um"s](https://www.assemblyai.com/docs/pre-recorded-audio/include-filler-words) |

- A service means **the recording leaves the PC**. The app's rule says recordings are private, so this needs his yes, and for a customer or patient also theirs.
- Whisper [leaves out many "um"s and repeats](https://arxiv.org/html/2408.16589v1). The version made to keep them, CrisperWhisper, is [not for commercial use](https://github.com/nyrahealth/CrisperWhisper). So "voice without a word" is found by loudness, not by the transcript.
- It also invents words in noise and gets names wrong (learnt in the clipping channel). Captions of a real person need his eye on names.
- Each repeat costs the time again: keep the transcript for ever.

### Everything else
| Boundary | What it costs him |
|---|---|
| **No agent hears.** Tone, warmth, a click at a joint | one full listen at gate 2 and one at gate 4: with a 10-minute film about 30 minutes |
| **Disk.** An hour of video at 50 million bits a second is 22 GB, at 100 it is 45. Two such cameras: 90 GB. Free now: D 112 GB, C 31 GB [measured] | an outside disk for footage; the app uses files where they lie. Small copies are about 0.3 GB an hour |
| **Weak laptop.** Speech to text, small copies, colour, export: one after another | the first hour or so of a long recording is waiting; start it and go away. Copy and export times are not measured |
| **Bad recording.** Echo, both voices in one microphone, out of focus | cannot be repaired honestly; record again. A page "how to record" would save more than any cleaner |
| **Consent.** The speaker says yes to *this* cut and these uses. In the EU a yes may be [taken back](https://www.edpb.europa.eu/system/files/2026-11/edpb_guidelines-at-a-glance_consent-regulation_en.pdf) (search extract; ask a lawyer) | a signed page per person; be able to take a film down |
| **Rights** in slides, logos, music heard in the room | the owner of the talk must have cleared them |
| **Politicians and strong claims.** The owner's rule: no politics. NPR [does not cut inside a president's remarks at all](https://www.npr.org/2025/11/14/nx-s1-5609180/how-npr-edits-remarks-by-the-president) (search extract) | refuse such work |
| **Health, money, results** said by a customer | the words are his, but the company answers for them: he checks |
| **To install:** nothing new for a first version; the speech program and ffmpeg are already here. A learnt noise remover: he installs it himself | an evening at most |
| **Sending and posting** | always him |

---

## 8. How near to full automation

| Step | Today | With section 5 | Needs the owner |
|---|---|---|---|
| Brief | no | no | writes five lines |
| Line up, copies, cleaning | no | yes | – |
| Transcript | exists beside the app | yes | names |
| Finding the story | an agent can, given a text | yes | **approves; the main choice** |
| Cut by words, stumbles, silences | by seconds only | yes; how often a joint is audible must be tested | listens |
| Fairness | no | finds and shows | judges yellow; asks the speaker |
| Cameras, steps in | crop and move exist | yes | – |
| Pictures over speech | yes, from given files | yes | brings them |
| Names, captions | yes | yes | – |
| Music | library | yes | listens |
| Clips | by hand | yes | picks |
| Speaker's approval | no | prepares it | **sends it, waits** |
| Posting | no | no | always |

**In short:** nearly all the *work* can be automated. Four things stay human: what the film is for, how it was said, whether it is fair, and the speaker's yes.

**Credits: one hour, two cameras -> a 10-minute film and 6 clips [estimate, not measured; right within a factor of two].**
Prices as in the two other studies: Opus 5.6 $4 in and $20 out per million tokens, Sonnet 5.6 $2 and $10; 1,000 credits = $1. An hour of speech is about 15,000 tokens with its
numbers; a sheet of 20 stills is [about 1,100 to 1,500 tokens](https://platform.claude.com/docs/en/build-with-claude/vision).

| Part | Credits |
|---|---|
| Transcript keepers and readers, 6 + 6 | 1,000 |
| Watchers, 12 to 14 | 800 |
| Story editor | 1,500 |
| Meaning keepers, film and clips | 1,600 |
| Fine cutter | 800 |
| Camera, pictures | 2,000 |
| Titles, sound and colour | 900 |
| Clip finder, 6 clip makers | 2,600 |
| Two reviewers, packager | 1,600 |
| Sent back, notes, about 20% | 2,500 |
| **Total** | **about 15,000 ($15); expect 10,000 to 25,000** |

A 90-second announcement from 10 minutes, one camera, no clips: about 3,000 to 5,000. For comparison, the app's one whole Short cost 7,780 with all its rounds.
No voice service is paid here. Cheapest saving: no clips, or watchers only for the chosen sentences.

**Minutes.** Speech to text 30 (or 14), small copies and lining up: not measured. The agents' writing along the longest line is about 120,000 tokens, 15 minutes;
with their looking and tools I expect about an hour. Export of 10 minutes: not measured. The owner: 10 minutes at gate 1, 20 at gate 2, 10 for the clips, 20 at the end: **about an hour**,
against a full day for an editor on an 18-minute talk. The speaker's answer: days.

---

## 9. Questions for the owner

1. **May a joint be hidden?** I chose: stumbles yes, left-out meaning no. A stricter or looser rule changes the Fine cutter, Camera and Picture layer.
2. **May a recording leave this PC** for a speech-to-text service (about $0.23 an hour), or always the slow way here?
3. **Is a noise remover that has learnt voices allowed**, if it only turns noise down and the words stay the same?
4. **Which kind first?** I advise one person, one camera, 5 to 15 minutes (an announcement or testimonial): it needs only functions 1, 2 and 3.
5. **Who approves for the speaker?** Must the app refuse a final video without his yes, or only say it is missing?

## Not found out
How TED or The Diary of a CEO work inside, step by step (articles closed or short). A measured count of how often such cuts go wrong. The tools' own success rates.
How the app's player and export behave with an hour. How well speech to text does in Vietnamese on this PC. Laws on consent where the owner's users live.
Several sources were read only as search extracts: NPR (its page did not open for me), the EU guideline, the advertising rules, the CrisperWhisper paper and licence.
