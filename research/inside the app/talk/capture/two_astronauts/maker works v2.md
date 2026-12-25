Where I give a count, it comes from the record or the code. The record groups many steps in one entry, so some counts are missing. "Eye" means somebody who judges pictures as I had to.

## The works

**1. Survey of the footage**
- **In:** footage, plan, face boxes, word times.
- **Out:** for each row, the usable frame, the areas free for words, and the path of patches and hands.
- **Before it:** the plan.
- **Check:** draw the areas over the footage and look at each row's start, middle and end.
- **Usual faults:** I tracked only the name patch, and only for row 2. White words then ran over patches in four passages.
- **How often:** once for all 20 rows.
- **Who:** code for faces, a helper for patches and free areas.

**2. Cut-outs of the speaker**
- **In:** the seconds where something stands behind her, or where her room is darkened.
- **Out:** see-through pictures.
- **Before it:** 1.
- **Check:** hair and hands, large, on the real new background.
- **Usual faults:** blue seam at the hair; draft hair edge at 15.5–17.2 s.
- **How often:** 5 calls.
- **Who:** code makes them, a helper checks them.

**3. The stage** (light, camera, shadow, motion blur, paper, night, last grading)
- **In:** the style and the list of scenes.
- **Out:** `gl.js`, `main.js`.
- **Before it:** the plan.
- **Check:** one test scene per world, then consecutive pictures of a fast movement.
- **Usual faults:** footage mirrored beyond its edge gave a second Jessica in row 3 and the half faces at 4 s. Fine stripes in fast blur remain.
- **How often:** built once, repaired in at least two correction rounds.
- **Who:** the next short can copy it by code. Extending it needs a skilled graphics programmer.

**4. The things** (chair solid and as a line of light, table, window ring, card letters, map, pins, threads, cord)
- **In:** the plan's description and the stage's light.
- **Out:** one model per thing (`geo.js`, `map.js`, the builders in `shots.js`).
- **Before it:** 3.
- **Check:** large stills from the angle and size used in the film.
- **Usual faults:** ribbed letter sides, a torn knot.
- **How often:** about ten things; the knot was reworked three times.
- **Who:** a skilled modeller; the eye accepts each one. Different things can be made side by side.

**5. Word timing**
- **In:** spoken words with their seconds.
- **Out:** each word's entry and each phrase's exit.
- **Before it:** the plan's phrases.
- **Check:** compare every entry with the voice; no two phrases overlap.
- **Usual faults:** "that" came late; two phrase changes overlapped; "because" is still about 0.1 s late.
- **How often:** every row, plus at least three repairs.
- **Who:** code.

**6. Letters and their places**
- **In:** 1 and 5.
- **Out:** size, line breaks and place of every word.
- **Before it:** 1, 5, and the framing from 7.
- **Check:** word boxes against faces, patches and things; then a look at phone size.
- **Usual faults:** words over patches, touching a chin, white on pale paper, too small (raised from 66 to 80 px).
- **How often:** all rows; places corrected in three of the correction entries.
- **Who:** a helper with free areas and fixed sizes; the eye for the big words.

**7. Framing and grading the footage**
- **In:** footage, 1, the plan's views.
- **Out:** view, slow push, and one grade for each room.
- **Before it:** 1.
- **Check:** beside the bare footage, and against the neighbouring rows.
- **Usual faults:** a colour jump at the window flight was a risk; I compared it and saw none.
- **How often:** six rows of plain footage (6, 8, 12, 14, 17, 18), and the footage in six others.
- **Who:** a helper with the numbers; the eye sets each grade once.

**8. Staging the drawn rows**
- **In:** 3, 4, 5, and the row's purpose.
- **Out:** camera, movement, and the action at the stressed word.
- **Before it:** 3 and 4; also 2 where she stands in the picture.
- **Check:** can a stranger understand it in half a second? Then consecutive pictures.
- **Usual faults:** the second "dream" showed too early; threads crossed the big word; a chair seemed to stand instead of float; things overlapped or were cut by the edge.
- **How often:** 14 rows: eight fully drawn, four with things around the speaker, two with labels.
- **Who:** eye.

**9. Passages between rows**
- **In:** both finished neighbours.
- **Out:** the join.
- **Before it:** 7 and 8 for both rows.
- **Check:** every single picture from about 0.2 s before the cut to 0.3 s after.
- **Usual faults:** half faces, a blurred ghost of her, words from the next row on the old background.
- **How often:** 19 joins; the one at 4 s took three versions in the last round.
- **Who:** eye. Code can do plain cuts and flashes.

**10. First second and last picture**
- **In:** the film's strongest image.
- **Out:** a first picture that stops a stranger, and an end that answers it.
- **Before it:** 4 and a first version of 8.
- **Check:** picture 0 alone, small, without sound.
- **Usual faults:** I kept to the plan and let the first second stay weak; the user had to say so.
- **How often:** the opening was made twice.
- **Who:** eye.

**11. Filming and checking by code**
- **In:** the whole page.
- **Out:** all pictures and a list of faults.
- **Before it:** all rows standing.
- **Check:** plant known faults and see whether it finds them.
- **Usual faults:** it reported nothing wrong while a second Jessica, words on patches and half faces were there.
- **How often:** 5 calls; the last two took about three minutes each.
- **Who:** code. Add tests for words over faces or patches, contrast, word times, and a second face.

**12. Looking as a stranger**
- **In:** the filmed whole.
- **Out:** a short list of faults with second, cause and weight.
- **Before it:** 11.
- **Check:** a second person who does not know the plan.
- **Usual faults:** I listed "in the same flight." touching the patch as weak and still handed it over. My consecutive pictures began at 4.0 s, after most of the throw.
- **How often:** 2 entries.
- **Who:** eye, preferably not the maker's.

**13. Correction**
- **In:** the list from 12 or the user's note.
- **Out:** the changed row.
- **Before it:** 12.
- **Check:** the same second before and after, its neighbours, then 11 again.
- **Usual faults:** repairing one place and not the cause. I removed the mirroring from the cut-out but left it in the footage.
- **How often:** 6 entries, and 5,341 of 10,199 credits by the app's count, so better work in 1, 6 and 9 should save the most.
- **Who:** whoever made the part; a helper if the order names place and value.

**14. Record**
- **In:** each finished work.
- **Out:** one entry: what was seen, made, checked, changed.
- **Before it:** the work it describes.
- **Check:** an entry claims only what was really looked at.
- **Usual faults:** entries too large; the first covers the stage, the things and all 20 rows.
- **How often:** 9 entries.
- **Who:** code for seconds and files, the maker for the judgement.

## Order
- Start 1, 3 and 5 together.
- Then 2, 4 and 7 side by side, then 6 and 8.
- Then 9 and 10, then 11, 12 and 13 in a loop. The record runs along.

## What must stay in one hand
- The staging of all drawn rows, the passages, and the first and last picture.
- The story of the blue chair from row 1 to row 20.
- Accepting every thing, big word and grade, and the decision that the film is done.
- Changes to `gl.js`: one person only, because each change touches every row.

## What stays the same through the whole short
- **The chair:** one model with the same wear. Blue is for Jessica's chair, one of the two threads, and the big words on paper.
- **Light:** from the upper left in every drawn scene.
- **Worlds:** grey paper for what was, blue-black night for up there.
- **Letters:** Bahnschrift bold narrow for running words, mostly 80–88 px; Sitka for the big word; the stressed word slanted.
- **Movement of words:** with the voice; big words mostly land about 1.25 times too large and settle in about a third of a second.
- **Footage:** one grade per room; station never closer than 1.6, studio never below 1.03.
- **People:** no word or thing on a face, no word on a patch.
- **Technique:** 1920 × 1080, 30 pictures a second, every picture computed from its second alone.

Counted by the app
| Kind of work (the log's words) | Log entries | Messages | Tool calls | Pictures seen | Tokens in, new | Tokens in, read again | Tokens out | Credits |
|---|---|---|---|---|---|---|---|---|
| correction | 6 | 121 | 96 | 92 | 373,115 | 3,952,014 | 78,653 | 5,341 |
| framework | 1 | 55 | 45 | 26 | 222,053 | 1,054,914 | 104,566 | 4,079 |
| final look | 2 | 26 | 23 | 24 | 55,546 | 1,001,391 | 4,435 | 733 |
| after the last entry | 0 | 3 | 0 | 0 | 1,562 | 267,471 | 4,766 | 161 |
| All | 9 | 205 | 164 | 142 | 652,276 | 6,275,790 | 192,420 | 10,314 |
Tool calls: look 67, change 34, log 11, read 11, store 9, write 8, footage 7, cutout 5, film 5, files 2, words 2, draw 2, shelf 1