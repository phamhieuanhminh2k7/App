# Walk: the talking video workflow

Read only from `talking video.md`. Where the file is silent, I say so.

## PART 1. Agent by agent

**1. Speech to text**
- GETS: yes. The recording's sound comes from the user.
- HANDS ON: a list of every word, each with its second and a speaker label.
- QUESTION: Who decides that two people speak, and what does the speaker label look like?

**2. Hand and face tracker**
- GETS: yes. The recording's picture comes from the user.
- HANDS ON: for each frame, where the hands and the face are. The shape of "where" (points, boxes, masks) is not said, nor the frame rate.
- QUESTION: With two people in frame, whose face is it? What shape is "where"?

**3. Watcher of the recording**
- GETS: yes. The recording (user) and the words with seconds (agent 1).
- HANDS ON: marks on words and stretches. The file gives no list of mark kinds, so I cannot say what a mark looks like.
- QUESTION: Are the marks a fixed list or free words? What decides a stretch "cannot be used"?

**4. Story editor**
- GETS: the words with seconds (1), the marks (3), the user's line (optional). Not in its In column: the speaker's name and role (needed for a name card), and any note sent back by 5 or 12.
- HANDS ON: the plan: passages by word number, in order; an opening; for each passage a laid-on choice (name card, key words, picture, nothing); a mood for each part.
- QUESTION: Where does a "picture" come from? Which words are "key words"? What values can a mood have? Where does it get the name for a name card?

**5. Meaning checker**
- GETS: yes. All the words (1) and the plan (4).
- HANDS ON: for each joint of the plan, "fine", or "this changes what he meant" with the words that must come back.
- QUESTION: What exactly is a "joint"? It does not get the marks from 3, so how does it judge a joke or a doubt? Who edits the plan after a send-back, and how many rounds?

**6. Cutter**
- GETS: the recording (user) and the plan (4 via 5): yes. Not in its In column: the second of each word. The plan is by word number, and a cut by words needs agent 1's seconds. Agent 1 lists 6 as a receiver, but 6's In column does not show it.
- HANDS ON: the rough cut (talk only) and a time map from old seconds to new seconds.
- QUESTION: Where does it get each word's second? What does it do if 5 never passes the plan?

**7. Sound cleaner**
- GETS: yes. The rough cut's sound (6).
- HANDS ON: a cleaned voice track.
- QUESTION: How does it tell noise from voice, and to what loudness does it level? The file names neither.

**8. Overlay maker**
- GETS: yes. The plan (4), the hand and face data (2) through the time map (6), the words (1). All lower numbers.
- HANDS ON: a list of overlays, each with what it shows, the word where it comes and goes, and where it sits or which hand it follows.
- QUESTION: What does an overlay look like (type, size, style)? Where do pictures come from? Who checks that nothing covers a hand or face, since rule 4 requires it and no agent checks it before 11?

**9. Caption maker**
- GETS: the words through the time map (1 and 6): yes. It has no hand or face data, which rule 4 concerns.
- HANDS ON: caption lines, each with a start and end second on the new timeline.
- QUESTION: Which words: only the kept passages? How does it keep captions off a hand or face with no tracking data? What does a caption look like (length, place)?

**10. Music picker**
- GETS: the moods from the plan (4): yes. Not there: the list of the music library. The user does not give it and no agent makes it. "Dips under the voice" needs the voice's timing, which is not in its In column.
- HANDS ON: one track, and where it rises and dips.
- QUESTION: Where does the music library come from? How does it know where the voice is?

**11. Assembler**
- GETS: the rough cut (6), the cleaned voice (7), the overlays (8), the captions (9), the music (10). Yes, all lower. But 13 sends clips back to it "once more, per clip" after 12 has already run.
- HANDS ON: the draft video, all layers together.
- QUESTION: Does the cleaned voice replace the rough cut's sound, or is it mixed? How does music line up with the voice? What does it do for each clip on the second run?

**12. Stranger**
- GETS: the draft from 11: yes.
- HANDS ON: an account of what it understood the video to say, and faults with seconds, each sent to 4, 6, 8 or 13.
- QUESTION: Which fault goes to which agent? A caption fault has no listed receiver, since 9 is not on the list. How many rounds of send-back are allowed?

**13. Clip picker**
- GETS: the plan (4) and the Stranger's account (12): yes. Not in its In column: the face and hand data from 2, which a "tall" crop would need.
- HANDS ON: clips, each as a word range and a tall shape.
- QUESTION: With no purpose line in its In column, what does it judge a good clip by? How does a tall crop keep the face in frame?

**14. Exporter**
- GETS: the draft "as passed by 12" and the clips from 13. Both are on its In column, but 12's receiver list does not include 14, and 13's receiver list (6, 9, 11) does not include 14 either.
- HANDS ON: the finished video and its clips, as files.
- QUESTION: What format, size and resolution? Does it take the clips from 13, or the ones 11 built per clip?

---

## PART 2. Five cases

### a. Agent 5 says one joint changes what the speaker meant

1. 5 marks that joint "this changes what he meant" and lists the words that must come back.
2. 5 sends it to 4. Its In column for 4 does not list 5's note: NOT SAID how the note reaches 4.
3. 5 also passes the plan on to 6: NOT SAID whether 6 waits for a fixed plan or runs on the faulty one.
4. 4 writes a new plan. NOT SAID whether it keeps its old reasons.
5. NOT SAID whether the new plan goes back to 5, and if so how many rounds are allowed.
6. The plan goes to 6, 8, 10 and 13. If the approval after 4 and 5 is on, the user sees the plan. NOT SAID whether that waits for 5's final verdict.

### b. Agent 12 says a caption does not match the voice at second 40

1. 12 writes a fault with second 40. NOT SAID which clock the 40 counts on. It sees only the draft.
2. 12 sends the fault to 4, 6 or 8. Agent 9 (captions) is not on that list. NOT SAID where a caption fault goes.
3. Suppose it goes to 6: NOT SAID what a cut can do about a caption. Suppose it goes to 4: NOT SAID how a plan change reaches 9.
4. NOT SAID whether the draft is passed on to 14 or held while the fault is open.
5. If the approval after 12 is on, the user sees the draft with the account. NOT SAID whether the caption fault is shown to him.

### c. Only the recording: no purpose line, no name

1. 1 writes the words with seconds. 2 tracks hands and face. 3 marks the passages.
2. 4 has no user line. The file says 4 "decides and says what it assumed". NOT SAID where that assumption is written, or whether the user sees it.
3. No name is given, so the file says no name card is made. NOT SAID how 4 fills the name-card choice in the plan.
4. 4 sets a mood for each part from its own assumption. 5 checks the joints. 6, 7, 8, 9 run as usual. 10 uses the moods.
5. 11 builds the draft. 12 sees only the draft. NOT SAID whether its account is compared with the assumed purpose. Its In column has no purpose.
6. 13 picks clips from the plan and 12's account. NOT SAID what it judges clips by, since it has no purpose.
7. 14 exports. NOT SAID whether the assumed purpose is delivered to the user anywhere.

### d. Approval after the plan is on; the user answers "cut the part about prices"

1. 4 writes the plan and 5 checks its joints. The user sees the passages played in a row with raw sound.
2. The file describes an approval, which is a yes. NOT SAID what happens to an answer that is a change.
3. "The part about prices" must become word numbers. NOT SAID how the user's words reach 4, since 4's In column has no such input. NOT SAID who matches the words to passages.
4. NOT SAID whether the plan goes back to 4 with the request.
5. If 4 re-plans, NOT SAID whether 5 checks the new plan. Cutting prices may break a joint, and 5 would have to say so. NOT SAID whether that happens.
6. NOT SAID whether the rest of the workflow waits for the answer, or for how long.
7. NOT SAID what happens when the user says no, or does not answer.

### e. Two people; one speaks over the other for ten seconds

1. 1 gives every word with a second and a speaker. NOT SAID how the ten overlapped seconds are written: as words, as one speaker, or as missing.
2. 2 gives the face and hands. The file says "the face", singular. NOT SAID which face counts as the speaker.
3. 3 may mark stretches "cannot be used" (noise). NOT SAID whether there is a mark for two voices at once. The mark list is not given at all.
4. 4 plans for "the speaker", singular. NOT SAID whether the plan may keep an overlap, or one voice from it. NOT SAID which name and role apply, since the user gives one speaker's name.
5. 5 checks joints using the words. NOT SAID whether it knows the overlapped words are unreliable.
6. 6 cuts the recording, which holds both voices. NOT SAID whether a cut can avoid the overlap.
7. 7 removes "noise". The second voice is not noise, but NOT SAID whether 7 keeps or removes it.
8. 8 places overlays by the face data. NOT SAID which face. NOT SAID whether a name card or picture may cover the other person's face.
9. 9 writes captions for the overlapped words. NOT SAID what text goes on screen.
10. 12 may hear the overlap and send a fault. NOT SAID anything beyond the gaps in case b.

---

## Holes (worst first)

1. No agent makes the music library list, and the user does not give it (agent 10).
2. The cutter (6) has no word seconds in its In column, so it cannot cut from the plan's word numbers.
3. 14 gets the draft from 12, but 12's receiver list does not include 14.
4. 14 gets the clips from 13, but 13's receiver list (6, 9, 11) does not include 14.
5. A caption fault from 12 has no receiver: 9 is not among 4, 6, 8 (case b).
6. 12 sends faults to 4, 6 or 8 with no rule for which one (case b).
7. How a send-back note reaches agent 4 is not in its In column (case a).
8. How many send-back rounds are allowed, and what happens when they run out (agents 5 and 12).
9. Whether 6 waits for the fixed plan or runs on the faulty one (case a).
10. Whether 5 checks the plan again after a fix (cases a and d).
11. How agent 1 writes the words of an overlap (case e).
12. Which face counts as the speaker in agent 2's output (case e).
13. Whether the plan may keep an overlap or one voice from it (case e).
14. Whether 7 keeps or removes the second voice (case e).
15. Whether a name card or picture may cover the other person's face (case e).
16. Agent 9 has no face or hand data, so it cannot keep captions off them (rule 4).
17. Who checks, before 11, that no overlay covers a hand or face (agent 8).
18. What a user answer that is a change (not yes) does at the approval after the plan (case d).
19. How "the part about prices" becomes word numbers, and how the user's words reach 4 (case d).
20. Whether the workflow waits for the approval, for how long, and what a no does (case d).
21. Whether the assumed purpose is written anywhere and shown to the user (case c).
22. Whether 12's account is compared with any purpose, since no purpose reaches 12 (case c).
23. What clips 13 judges good, with no purpose in its In column (agent 13, case c).
24. Whether the draft is passed on or held while a fault is open (case b).
25. Whether the approval after 12 shows the caption fault to the user (case b).
26. Which clock the second in a fault counts on (case b).
27. Where the name for a name card comes from in agent 4 (agent 4).
28. How agent 4 fills the name-card choice when there is no name (case c).
29. What the mood values are, and what 10 does with them (agents 4 and 10).
30. Where a "picture" comes from (agents 4 and 8).
31. Which words are "key words" (agent 4).
32. What the marks from 3 look like; there is no list of mark kinds (agent 3).
33. What "cannot be used" means and how 3 decides it (agent 3).
34. What a "joint" is (agent 5).
35. Agent 5 does not get the marks, so it cannot judge tone (agent 5).
36. What the speaker label looks like, and who decides that two people speak (agent 1).
37. What shape "where" takes (points, boxes, masks) and the frame rate (agent 2).
38. How agent 7 tells noise from voice, and its target loudness (agent 7).
39. Whether the cleaned voice replaces the rough cut's sound or is mixed with it (agent 11).
40. How music lines up with the voice, since 10 has no voice timing (agents 10 and 11).
41. What an overlay looks like: type, size, style (agent 8).
42. Which words captions use: only kept passages? What a caption looks like (agent 9).
43. How the tall crop keeps the face in frame with no face data (agent 13).
44. What 11 does per clip on its second run, after 12 (agent 11).
45. Format, size and resolution of the exported files (agent 14).
46. Whether the exporter takes the clips from 13 or from 11's per-clip runs (agent 14).
47. Whether a file-size limit applies to the export (agent 14).
