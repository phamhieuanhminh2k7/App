from h3 import *
NARR="\n".join(f"{i+1}. {a}-{b} s: {s}" for i,(a,b,s) in enumerate(NAR))
RANGES="\n".join(f"{n}: w {w[0]}-{w[1]}, h {h[0]}-{h[1]}, at least {k} shapes" for n,(w,h,k) in SIZE.items())
DRAWRULES=f"""A drawing is {{"w": width, "h": height, "shapes": [...]}}. Shape coordinates are local: x from 0 (left) to w, y from 0 (top) to h (bottom, where it stands). Four shape forms only:
["rect",x,y,width,height,"colour"]  ["circle",centre_x,centre_y,radius,"colour"]  ["line",x1,y1,x2,y2,thickness,"colour"]  ["poly",[x1,y1,x2,y2,x3,y3,...],"colour"]
Colours, only these names: {", ".join(COL)}.
Sizes of the 20 drawings (all 20 are needed):
{RANGES}
Every shape stays inside its box and is at least 6 units wide and high. The shapes together span at least 75% of w and of h. Every shape touches another shape of its drawing (except in sea, city, sun). Every drawing but sun uses 2 or more colours. The largest shape of the postbox is red or dark_red; of the door blue or dark_blue. Vehicles, people and the dog face right."""
PLAIN=f"""Make this animation as one JSON file that a drawing program will play.
ORDER: "{ORDER}"
NARRATOR (14 lines, seconds):
{NARR}

FILE FORM:
{{"things": {{name: drawing, ...20}}, "start": {{name: [x,y], ... every thing except letter}}, "lines": [14 entries, one per narrator line: {{"line":1,"day":1,"label":"...","map":"home","camera":[centre_x,centre_y,width],"move":{{name:[x,y]}},"holder":"writer","do":{{name:verb}}}}]}}
Names: {", ".join(SIZE)}.
{DRAWRULES}

THE WORLD: one wide side view. x grows to the right, y grows downwards, the ground is y=1000, sky above. A position [x,y] is the middle of the thing's bottom edge. y of every thing 100 to 1050. "move" gives new positions; the thing glides there from 35% to 95% of the line and stays.
THE CAMERA: [centre x, centre y, width 500-3000]; the view is 1.25 times as high as wide and is shown 1080 pixels wide. It glides to its new place in the first 30% of the line. The things a line speaks of are fully in view and each at least 120 pixels wide on screen (pixels = w*1080/camera width). Main things per line: {"; ".join(f"{i+1}: {', '.join(m)}" for i,m in enumerate(MAIN))}. Also in view: line 5 van, 7 hills, 8 sea, 10 sun, 12 city.
THE LETTER: the program draws it on its holder. holder is, per line in order: {json.dumps(HOLD)} (the list in line 6 means the three belts one after another). The holder changes at 25% of the line, or at 96% if the old holder moves in that line; at that moment old and new holder are within 200 units of each other. The holder stays in view.
"map" is the stop where the letter is at the end of the line: {", ".join(STOPS)} (writer is home, sorting_hall and belts are hall, bike is bike).
"day": lines 1-6 day 1, 7-10 day 2, 11-14 day 3. "label": the stage, 1-22 characters, no numbers and not the word day (the program writes the day).
"do" verbs: {", ".join(VERBS)}. In every line a main thing moves, takes the letter, or has a "do".
MUST: van moves in lines 3 and 4; train in 7 and 8; plane rises 300 or more in line 9 and lands (y 950-1050) in line 10; sun goes down 100 or more in line 10; bike moves in line 12. The three belts stand inside the sorting_hall box, belt1 left, belt2 middle, belt3 right. No two of these stand in the same place: writer, postbox, dog, van, train, plane, postman, bike, reader, belts (postman may sit on the bike). house, sorting_hall, hills, sea, city, sun, door are backgrounds.
Answer with only the JSON."""
SHEET=f"""SHEET. You draw the pictures and write the stage labels of a 60 second animation. A program does everything else (places, moving, camera, the letter's path, map, days).
THE ONE THING: one letter goes from Nora in a village to Sam in a city in three days, and you can always see who carries it.
Order: "{ORDER}"
Narrator:
{NARR}

{DRAWRULES}

Frame 1080x1920, a flat cartoon on a light blue sky (#bfe3f5) and a pale green ground (#cfe0a8); do not use white for a thing that stands against nothing but sky unless it has a dark part around it.
What each must show: writer = Nora, a woman with head, hair, body, arms, legs, a pen. letter = an envelope with a flap and a stamp. house = a village cottage with roof, door, window. postbox = a red pillar box with a slot. dog = body, head, ears, 4 legs, tail. van = a post van with cab, window, 2 wheels. sorting_hall = a big building seen from inside: back wall, roof, windows, floor; keep its lower middle plain so three belts stand out against it. belt1, belt2, belt3 = a conveyor belt with rollers and legs; each with its own colour. hills = green hills. train = engine and wagon with wheels and windows. sea = blue water with waves. plane = side view with fuselage, wing, tail, windows. sun = a yellow disc. postman = a man with cap, bag, head, body, legs. bike = 2 wheels, frame, seat, handlebar. city = several tall buildings side by side, each with many windows. door = a blue door in a frame with a knob. reader = Sam, a man with head, hair, body, arms, legs.
A named part is not enough as one or two of it: give the parts listed, thick enough to see on a phone, touching each other. Draw richly: more parts than the least. Only these names and keys exist.
Labels: 14 strings, one per narrator line, 1-22 characters, the name of the stage or what happens ("At the postbox"); no numbers, not the word day.

FILE FORM (answer with only this JSON):
{{"drawings": {{name: drawing, ...all 20}}, "labels": [14 strings], "note": ""}}
Example of one drawing of another subject, do not copy its words or shape: "mug": {{"w":100,"h":120,"shapes":[["rect",10,10,60,110,"orange"],["rect",70,30,30,12,"orange"],["rect",88,30,12,60,"orange"],["rect",70,78,30,12,"orange"],["rect",10,10,60,14,"cream"]]}}
Check every rule before you answer."""
