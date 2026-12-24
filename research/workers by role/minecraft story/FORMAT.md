# The data format (JSON). Code turns it into the film job; nobody writes frames by hand.

Coordinates are Minecraft blocks. Film only inside x 2985..3015 and z -15..20. The ground is already there; the first free
layer is y = -60 (feet of a figure), a two-block-high thing fills y -60 and -59. A block at x=3000 fills 3000..3001, so
its middle is 3000.5; put figures at middles (x.5). z grows to the SOUTH. Yaw: 0 = faces south (+z), 90 = west (-x),
180 = north (-z), -90 = east (+x). Times are seconds from 0 to 20.

"characters": [ {"id":"pip","name":"Pip","skin":{"skin_colour":"#rrggbb","hair_colour":"#rrggbb","hair_style":"words",
   "eye_colour":"#rrggbb","top_colour":"#rrggbb","top_detail":"words: what is drawn on the top, where, which colour",
   "legs_colour":"#rrggbb","shoes_colour":"#rrggbb","mark":"one thing that makes him known from far, words"}} ]   (4 of them)

"door": {"x":[2999,3000], "z":8}     the two doorway blocks in x, and the z of the wall they are in

"sets": [ "fill x1 y1 z1 x2 y2 z2 minecraft:bricks", "setblock x y z minecraft:lantern",
   "summon text_display 3000.000 -57.000 7.900 {text:{text:\"HALE BANK\",color:\"#ffe14d\"},billboard:\"center\"}" ]
   only the commands fill, setblock, summon text_display, summon block_display; whole numbers in fill and setblock;
   common block ids only; one fill at most 32768 blocks. "fill ... air" empties.

"lines": [ {"t0":0.3,"t1":3.4,"text":"...","about":["pip","mara"]} ]   5 to 7 narrator lines, no overlap, at most 2.6 words a
   second, "about" = ids of the characters the line speaks of. In at least two lines the narrator calls somebody by the
   colour of what he wears (the colour must be true).

"actors": [ {"id":"pip","at":[3010.5,2.5],"yaw":90,
   "moves":[{"t0":0.5,"t1":3.0,"to":[3002.5,2.5]}],      walks in a straight line, at 1 to 4.3 blocks a second; faces where he walks
   "looks":[{"t":3.1,"at":"mara"}],                       turns to face a character (or "yaw":90)
   "acts":[{"t":3.2,"do":"swing"}] } ]                    do: swing, crouch, stand
   ("at" is x,z where the figure stands at second 0; all four stand somewhere at second 0, hale inside the bank)

"events": [ {"t":18.5,"cmd":"fill 2999 -60 8 3000 -59 8 minecraft:dark_oak_planks"} ]   changes of the blocks during the film

"shots": [ {"t0":0,"t1":3.5,"from":[3006,-58,-6],"to":null,"look":"pip","fov":50} ]   the camera, no holes from 0 to 20,
   at least 5 shots. "from" = where the camera's eye is [x,y,z]; "to" = where it has moved to at the end, or null;
   "look" = [x,y,z] or a character id (the camera follows him); fov 30..90 is the vertical angle (the picture is upright
   and narrow: sideways it sees little more than half as wide as it is high). The character a line speaks of must be seen
   during that line, big enough (not farther than about 12 blocks), and not hidden by a wall. Subtitles cover the screen a
   little below the middle: do not put a face there (look at the chest or lower, so faces are in the upper half).
