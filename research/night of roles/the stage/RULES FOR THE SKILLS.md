# Rules for the skills, ready to paste (24 December 2026, the stage)

Each rule is an order with the number code holds it to. They are for any video that is a page with a timeline.
The numbers are this lead's measured starting values, judged on stills; the owner has judged none.

## For the orchestrator (what the plan must say)
1. Say for every moment what FILLS the frame. Code requires: at least 13% of the frame holds something, and what is there
   spans at least 30% of it; never less for 1 s or more.
2. A moment whose only content is type must be set large enough for rule 1, or be given a picture, or be joined to its neighbour.
3. Never open a screen on one little word (a, and, but, you, then, or 3 letters or fewer) alone for more than 0.3 s: the next
   word of the phrase may come up to 0.4 s early to stand with it.
4. Never let the picture stand unchanged for 3 s, nor a drawing for 4 s. For every drawing on screen longer than that,
   name what changes on which word.
5. Every word has ONE owner at every second. If a drawing carries a label, the line leaves that word out; if the line says
   it, the drawing has no label.
6. A word is seen from the moment it is heard (at most 0.45 s before) until at least 0.5 s after it appeared.
7. A new screen clears the old one. No word of the phrase before may be visible 0.3 s after the next phrase's first word;
   a thing that is carried over is named as carried.
8. No text under 55 px high on a 1920 px tall picture (31 px on a 1080 px tall one). No thing that matters under 90 px.
9. Name each state of a thing with a word, and the script word it arrives on. A state never says the opposite of the voice
   ("empty" on "fill"), and stays at least 1 s. The next state arrives no sooner than 1 s later.
10. Say for each moment what may lie on what. By default nothing lies on a word or a face.

## For a piece (its fixed form: what it must report about itself)
11. Draw only through the app's surface. The surface records every word and shape with its box: a piece computes nothing.
12. Text a piece letters in its own way (letters bent onto a face, drawn as shapes) must be reported: word, spoken number,
    box. Without this the word counts as "not reported", and no check covers it.
13. A piece says for each word it draws: LINE (the narrator's words), LABEL (names a thing), TAG (rides on a figure) or MARK
    (fixed furniture, such as a watermark). Code judges doubles and timing by this.
14. A piece says which spoken word number each word, thing and state belongs to.
15. A thing with states reports its name and its state number at every frame, and says when it is between two states.
16. Rows of the same token drawn on purpose (x2 x2 x2) are reported as one thing, a pattern.
17. A word previewed in dim type before it is said is reported as "not yet said".

## For a fix (a note from the user)
18. A fix names what may change: screens, word numbers, things, attributes (place, size, colour, time, drawing). Nothing else.
19. Code traces before and after with the SAME code and lists every change. A change outside the list refuses the fix and
    sends back the list: "you also changed <what> on screen <n>; keep it as it was".
20. An empty list of changes means "I could not": never say done.
21. A fix writes an absolute value into the table ("size 300"), never "bigger". The note has a number of its own, and code
    refuses to apply it a second time.
22. "Longer" for one thing names what gives up those seconds; if something is lost, ask the user first.
