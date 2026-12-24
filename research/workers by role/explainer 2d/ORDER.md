# The order (the same for every run)

Make the picture of a 20.0 second upright video (1080 x 1920) that explains HOW A TOILET FLUSHES, as code for the
drawing kit on the card below. A cut-open side view: the water tank above, the bowl below it, the bent pipe (the trap)
behind the bowl, and a drawn person who pushes the handle. No camera cuts to other places: one cut-open view for the
whole video. Subtitles come by themselves at y 1385 to 1515: nothing of yours may be there.

The narrator (the lines and their seconds; the picture must ACT every one of them in its own seconds):
1. 0.3-2.6    "Why does one small push empty a whole toilet?"   the person moves, the toilet is full and quiet
2. 3.0-5.6    "The handle pulls a chain and lifts a rubber flap."   the person's hand pushes the handle, the handle turns, the chain pulls, the flap goes up
3. 6.0-8.4    "Water from the tank pours down into the bowl."   the tank water goes down, the bowl water goes up
4. 8.8-11.4   "The pipe behind the bowl fills and starts to suck."   water climbs into the bent pipe and over its top
5. 11.8-13.9  "Everything is pulled over the bend and away."   the bowl water goes down, pulled away through the pipe
6. 14.3-16.8  "The float drops and opens the tap."   the float is low on the low water, the tap pours into the tank; the flap is closed again
7. 17.2-19.6  "Water rises, lifts the float, and the tap closes."   the tank water goes up, the float rides up on it, the tap stops

## What must be there (so that code can check it)
Every part is drawn inside its own named group `g.at({ id: "NAME" }, g => { ... })` with exactly these names, and each
name is drawn only for that part:
tank, tankwater, bowl, bowlwater, pipe, pipewater, handle, chain, flap, float, tap, tapflow, person
- `tapflow` = the water coming out of the tap; draw it only while the tap is open (not before 14.0, gone before 19.9).
- A part that touches another in a real toilet touches it in the picture: the float rides ON the tank water's surface,
  the chain hangs from the handle to the flap, the closed flap sits on the tank's floor, water stays inside its tank,
  bowl or pipe, the pipe starts at the bowl, the tap sits at the tank's wall.
- The same part keeps the same colour and size from the first second to the last. All water is the same blue.
- At most 6 labels, 1 to 3 words each, inside x 40 to 1040, never over each other.
