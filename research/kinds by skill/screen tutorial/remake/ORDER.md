# The order: remake one screen tutorial, alone
Three helpers make the same film, each in a different way; I lay them side by side. Do not play safe: make the best film you can and say where it is weak.

**The model:** Exceljet's page "How to freeze columns or rows in a list" (its order of ideas, read, not watched: `tests/words/FINDINGS.md`): the trouble shown first, the fix through the menu, the fix proven, the undo. Nobody here has seen its picture.
**The program shown** is our own small page `pages/sheet.html`, standing for a spreadsheet (Excel needs an account). It behaves as Excel does: *Freeze panes* keeps the rows above and the columns left of the chosen cell.
**The words** are fixed, 112 of them, because one real voice has been made for them (the tool finds it by the words): the lines of `remake/freeze_model.json`, in that order. You may cut them into steps differently and put `^` and stars elsewhere, but never change, add or drop a word or a comma, or the film turns silent.

**Rules of the model and of this kind** (tick off each one against your film)
1. The trouble is seen before the fix; the first second already shows something worth staying for.
2. One act a sentence, pressed on its word; the viewer sees where, then the press, then what changed.
3. Names on the screen and in the words are the same.
4. Everything that matters can be read on a phone: letters 28 px or more in the picture.
5. The result is proven by doing the thing that failed before.
6. The undo is shown. The last picture is a good one to end on.
7. The camera is calm; nothing important is hidden by pointer, box, label or caption.
8. 45 to 60 seconds; no stretch where words or picture stand still for no reason.

**How:** read `CARD.md` and the FINDINGS of `tests/camera`, `tests/actions`. Your folder: `remake/<your name>/`; your orders are called `<your name>_....json` (the name is the work folder). Copy `pages/sheet.html` into your folder if you want to change how the page looks (its behaviour stays true). You may write a copy of the tool (in your folder, `tool/`; keep `APP` right) and change how it draws. Do not touch the shared `tool/`. `map`, `try`, LOOK, `make`, LOOK at the sheet AND at single pictures of full size around each press (ffmpeg, into your work folder), run `python "research/kinds by skill/screen tutorial/tests/camera/smooth.py" <film>`; repair; at least one whole round of repairs.
This PC is shared and slow now: run `try` and `make` in the background and wait for them; one at a time.
Rules: relative paths; nothing heard is made (the voice is laid in by the tool); never call the voice service or `voice`; no git; no installs; stop only what you started.

**Leave** `film.mp4` + `film.png`, your order, `NOTES.md` (at most 400 words): the eight rules ticked or not, what is good, what is weak and why, what the tool could not do, your own wrong turns (what, how noticed, cost, the type said without naming this kind of video, what would have prevented it). Last message: five lines at most.
