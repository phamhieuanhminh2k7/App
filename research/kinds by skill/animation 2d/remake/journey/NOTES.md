# Notes, helper `journey` (one world, one camera, no hard cut)

Judged by stills and numbers; nobody saw it move. `film sheet.jpg` is from the finished film; `sheet 1`, `sheet 2` are from before the last repairs.

**Good**
- No hard cut: 4 dives in, 4 out, 2 slides.
- Things that come back: angry cloud Winter; the gravestone (lands on "kill", falls on "dead"); "no coat" answered by the wax, "a coat!".
- Clear without sound: drop frozen, bubble pushed out of its arms; the thread bent round the bubble, torn; the cell sucked dry; the cup refused.

**Weak**
- Many dives: the ring may tire.
- 13 to 22 s is nine seconds of blue pipes.
- 40.1 to 42.4: the tiny bubbles are there under a second; the lower third is only earth.
- Dives into bark or a branch are nearly one colour for 0.2 s (8.6, 38.3, 48.5).
- Winter on a green tree, then autumn colour: right for the story, not for the calendar.
- Check: 48 lines, not all false: our drop loses its small arms at 15.4; pad numbers cross the subtitles at 29.2; faces pass under the subtitles.

**The kit could not**
- `outdoors` is one picture wide: own `world` in parts.js, with depth and any camera.
- `cells` has no free gaps for ice outside: own `cell`, `iceChunk`.
- No bud, needle, gravestone, blowing cloud: in parts.js.

**Faults of the kit, repair**
1. `stand`: the lit edge draws a line round the picture when the actor passes its border. Fade it by zoom: `lit` in parts.js.
2. `pin` + `tag` inside `slide`: the line points wrong, moved twice. Give `tag` a fixed [x, y].
3. `falling` snows under the ground: clip at the ground line.

**Wrong turns**
1. My short name for `at` dropped the second argument; ice came two seconds early. Seen on the first look; one round. *A wrapper silently loses part of the request.* Prevents: pass everything on.
2. Colour from green to orange went through mud, from blue to orange through grey. *Both ends judged, not the way between.* Prevents: look at the middle.
3. The needle looked like one more pipe. *Correct part, no recognisable outline.*
4. Film took 9 minutes with later steps chained to it; the command ran over its limit. *Slow step chained to quick ones.* Prevents: run it alone.
