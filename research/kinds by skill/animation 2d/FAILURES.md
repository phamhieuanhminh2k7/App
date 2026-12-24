# Wrong turns, as types (2D explainer animation)

1. **A stale picture passed for the new one.** The drawing program stopped with an error, and the old `look.jpg` from the run before was opened and looked at.
   *Noticed:* only because the old faults were still in it. *Cost:* one round. *Type:* a failed step leaves the last good result lying where the new one is expected. *Prevents it:* the tool deletes its old output before it starts; done in `film.mjs`.
2. **A helper function used the shared "current path" of the pen.** Shading inside a shape replaced the shape's outline, so every shape got a big stray rectangle.
   *Noticed:* at the first look. *Cost:* small. *Type:* one step silently changes a hidden state the next step relies on. *Prevents it:* each step keeps its own copy (Path2D); look at the smallest test before building on it.
3. **The check said "nothing found" about a picture with stray boxes, angry faces meant to be worried, and an empty lower third.**
   *Noticed:* by looking. *Type:* a check that finds nothing is read as "good", though it never tested that fault. *Prevents it:* the check's own words now say what it cannot see; one more test (bare strip) was added.
4. **A sign was turned round: "worried" was drawn as "angry".** *Noticed:* by looking. *Type:* a word and its number disagree; code runs well with either sign. *Prevents it:* a sheet with every named state beside its name, before anybody uses the names.

## The five testing helpers (their own words, shortened; more in each `tests/*/FINDINGS.md`)
5. **The effect came before its cause.** Cells turned brown before any needle existed: a needle of length 0 already "touched". Two looks missed it, eight pictures close together showed it. *Cost:* a round. *Type:* a rule is wrong at its zero value. *Prevents:* always look just before the cause.
6. **A name that fits two things silently took the first.** `at("grows")` meant the word of an earlier line; it hit four of nine helpers, one of them although he had read the warning. *Cost:* a round each. *Type:* an unclear name is answered with a guess and without a word. *Prevents:* the tool now names every such word; the texts always write the line's number.
7. **An odd detail was explained away.** Shadows lay hundreds of points from the feet; for two rounds the streaks were called "a flat shadow". *Type:* the maker finds a reason for what he sees instead of asking whether it is right. *Prevents:* say beforehand where an effect must be, then look there.
8. **The slow last step before the quick check.** Three helpers filmed (5 to 24 minutes) and then acted on faults the check had already listed. *Type:* the costly step is run while cheap answers are still open. *Prevents:* every line of the check is answered before filming.
9. **A repair moved the fault next door.** Nailed feet made the head fall 76 points; better subtitles left a hole after cuts. Found by luck (a second number had been added). *Type:* only the repaired place is looked at. *Prevents:* measure the neighbours of a repair too.
10. **The same new names in five places.** Five helpers built parts side by side; `alive`, `earth`, `bubble`, `vessel` existed twice with different meanings. *Noticed:* I listed all names before joining. *Cost:* four names changed. *Type:* parallel work without a common list of names. *Prevents:* each part in a room of its own, and one list at the joining.
11. **Two folders that look the same.** A full path with accents led into a twin folder; empty folders were made there. *Type:* two places look alike and the tool takes either. *Prevents:* relative paths only.
12. **"Reading" that writes.** A helper ran the film command on a folder that was not his to compare speed. *Type:* a command thought harmless leaves files. *Prevents:* copy first.

## The four remakes
13. **The same place for nine seconds.** All four stayed in the blue pipes for three sentences, though each scene alone was good. *Noticed:* only on the sheet of the whole. *Type:* parts are judged one by one, the sum by nobody. *Prevents:* a question in the plan: is this picture different from the one before?
14. **Reasons thought of afterwards.** Each left 9 to 48 lines of the check standing "on purpose"; some were real (faces under the subtitles in three of four). *Type:* a warning is argued with instead of tested. *Prevents:* fewer false alarms (done: joined lines, wanted shivers left out), and a written reason for each line.
15. **A wrapper lost part of the request.** A short name for a function dropped its second argument, the ice came two seconds early. *Type:* a shortcut passes on less than it was given.
16. **Broken numbers drew nothing, without an error**: arms vanished. *Type:* a failure without a voice. *Prevents:* the kit now stops and says which number.

## My own
17. **I started filming four videos side by side with everybody else on the PC.** The first took 24 minutes, alone it takes 2. The app has one lock for heavy work; my program did not ask for it and nobody was told. *Type:* a shared machine is used as if it were one's own. *Prevents:* the tools in the app take the lock; helpers film one at a time.
18. **A helper was sent off before what he needed was there.** The voice's word times waited behind the lock for 20 to 30 minutes; the Haiku helper waited 35 minutes and stopped. *Type:* two steps started at once although one needs the other. *Prevents:* start the second when the first has arrived; or give the helper an estimated stand-in.
19. **The check knew nothing about "poor".** Haiku's video had small things on an empty wall; the check named single bare parts but not that. *Noticed:* by looking. *Type:* a check made on good work does not know what bad work looks like. *Prevents:* run a new check on a bad example too: two tests (SMALL, BARE) now separate the three videos cleanly (bare: 4 to 16% drawn against 20 to 69%).

## The app run
20. **Paid before the free rehearsal had finished.** The rehearsal hung in the queue of the PC; I started the real run and it broke at the second step with a fault the rehearsal would have shown. *Cost:* two minutes, no credits. *Type:* the cheap test is overtaken by the dear one. *Prevents:* the real run starts only on the rehearsal's last line.
21. **An example was copied as if it were the order.** Two of 24 workers gave their work the number of the example. *Noticed:* by the tool. *Type:* a sample value in an instruction looks like a real one. *Prevents:* a placeholder nobody can mistake (NN), and code that knows the right number.
22. **One word in a remark spoke to everybody.** 24 workers were asked again instead of about ten, twice: several thousand credits. The remark's writer had been told the forbidden words. *Type:* the address of a message is guessed from its wording. *Prevents:* a field for the address; a rule in words does not hold.
23. **A judge's fault stays when only its symptom is described.** "It looks like a spear" came back three times. *Type:* a remark says what is wrong but not what to do. *Prevents:* the judge must name the change with numbers, or the piece is planned anew.
