The page: one canvas 1080x1920. Your file is plain browser JavaScript (no libraries, no images, no sound, no external fetch, no Math.random - frames must be the same every time) and defines two globals:
  window.render(ctx, t)  draws the whole frame at second t (0..60). The page then draws the narrator's subtitle itself over y 1750..1900: keep that band free.
  window.report(t)       tells what the frame at t shows (truthfully): {
    boxes: {name:[x,y,w,h] in SCREEN pixels, only for things visible on screen at t}
       names: station, truck1, truck2, pole, lamp, map, bakery, fire, hydrant, hose, cat, R1, R2 (red helmets), Y1, Y2 (yellow), C (chief, white)
    crew: {R1,R2,Y1,Y2,C: one of "upstairs","pole","station","truck1","truck2","hydrant","front","roof","moving"},
    lamp: true if flashing, hose: true if the hose is joined to the hydrant, water: true if water is flowing,
    fire: size 0..1, cat: "roof"|"carried"|"ground"|"truck", clock: "HH:MM" }
Rules a code check runs every 0.1 s:
- In the second half of every narrator line, each thing the line speaks of is visible, inside the frame, and at least one of them is at least 220 px wide or tall (a person or cat at least 150 px tall).
- No two firefighters overlap by more than 35% of the smaller box; the two trucks never overlap.
- Lamp never flashes before second 9. Fire is not shown before second 18. Water only while hose is true. Fire never gets smaller before water first flows. Fire is 0 at second 55.
- Clock starts 21:00 and never shows 23:00 or later before second 56.
- crew at the end of the line: line 1 none on trucks; line 6 all on truck1/truck2; line 8 Y1 at hydrant; line 9 R1,R2 at front; line 11 C climbs: crew.C is "roof" for part of the line, and brings the cat down; line 13 all at station/upstairs/truck.
- A firefighter is never on a roof unless the story says (only C). The whole night is acted: every line changes something inside its seconds.
