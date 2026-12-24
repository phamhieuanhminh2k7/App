# every order, written before the first run
import json
from common import TEXT

JOB = '"20 seconds: pancakes on a recipe card. 200 g flour, 2 eggs, 300 ml milk, a pinch of salt; whisk, rest 10 minutes, fry 1 minute a side. Ingredients fly onto the card, then the three steps with drawn icons."'

FORM = """Answer with ONLY one JSON object, no other text:
{"background":"#rrggbb","card":"#rrggbb",
 "parts":{"<name>":[shape,...],...},
 "items":[{"id":"title","text":"Pancakes","tx":0,"ty":0,"font":100,"at":0},
   {"id":"flour","text":"...","part":"<name>","x":0,"y":0,"size":200,"tx":0,"ty":0,"font":56,"at":1,"dur":1,"from":[0,0]}, ...],
 "note":""}
A shape is one of: {"t":"rect","x","y","w","h","r","fill"}, {"t":"circle","cx","cy","r","fill"}, {"t":"ellipse","cx","cy","rx","ry","fill"}, {"t":"line","x1","y1","x2","y2","stroke","width"}, {"t":"poly","pts":[[x,y],...],"fill"}. Every number of a shape is inside a box 0..100 by 0..100; colours are #rrggbb; only these shape kinds and keys exist. Shapes are painted in the order listed.
An item: x,y = top-left corner of its icon on the frame, size = side of the square icon in px; tx,ty = top-left of its text, font = text size in px; at = second it appears; dur = seconds it takes to fly from "from" (the icon's top-left at the start; the text flies with it) to x,y. Steps need no dur or from."""

RULES = """RULES (a program checks them):
1. Frame 1080x1920, time 0 to 20 s, no sound. The program draws the recipe card at x 60..1020, y 100..1820 in your "card" colour, "background" around it. Text is one line, Arial Bold, dark brown #3a2a1a (so the card must be light).
2. Items have exactly the ids title, flour, eggs, milk, salt, whisk, rest, fry, with exactly these texts: "Pancakes", "200 g flour", "2 eggs", "300 ml milk", "Pinch of salt", "Whisk", "Rest 10 minutes", "Fry 1 minute a side".
3. Every item except title has its own icon (part) of at least 4 shapes, at least 2 of them clearly different from the card colour. Icon size 140 or more. Font 46 or more, title 80 or more. A text of font f is about 0.55 * f px wide per letter and 1.2 * f px high.
4. The ingredients fly in (from at least 300 px away, dur 0.5 to 2 s), one after another in the order flour, eggs, milk, salt. All have landed before the first step appears. The steps appear in the order whisk, rest, fry, at least 1 s apart.
5. Everything stays. Every item is settled by 18.5 s. The title appears at 1 s or before. Never more than 4 s without something new appearing, up to the last one.
6. Nothing overlaps at any moment, also while flying (icons and texts). Everything settled is inside x 70..1010, y 110..1810.
7. Each text is nearer its own icon than any other icon. At the end the things cover at least 60% of the card's height."""

PLAIN = f"Make this animation as data for a drawing program.\nThe job: {JOB}\n\n{FORM}\n\n{RULES}"

def repair(order, old, faults):
    return f"{order}\n\nYour file:\n{old}\n\nA program found these faults:\n" + "\n".join("- " + f for f in faults) + "\n\nChange only what these need, keep everything else letter for letter, and answer with the whole file."

# ---------- the skill's way ----------
POINT = "THE ONE THING this video is about: pancakes are 200 g flour, 2 eggs, 300 ml milk and a pinch of salt; whisk, rest 10 minutes, fry 1 minute a side."
BG, CARDC = "#7a3e2b", "#fff4dd"
SHEET = f"""SHEET (facts; {POINT})
Film: 20 s, upright 1080x1920, silent. A recipe card in {CARDC} on a background {BG}. Text is dark brown #3a2a1a, Arial Bold.
Palette for drawing: brown #3a2a1a, tan #d9a86c, gold #e8a317, yellow #ffd23f, red #c8462c, blue #4f86c6, light blue #bfe0f5, grey #8a8f98, white #ffffff, cream #f6e2b3, green #5a8f4e.
Ingredients in order: flour "200 g flour", eggs "2 eggs", milk "300 ml milk", salt "Pinch of salt". Steps in order: whisk "Whisk", rest "Rest 10 minutes", fry "Fry 1 minute a side"."""

DRAW = SHEET + """

You draw the icons. Only the icons: another worker places them.
Make 7 icons: flour (an open flour sack with flour), eggs (TWO eggs, it says 2 eggs), milk (a jug or bottle with milk), salt (a salt shaker with a few grains, a pinch), whisk (a balloon whisk in a bowl), rest (a covered bowl beside a clock), fry (a frying pan with a pancake, seen from the side and above).
Each icon is drawn in its own box 0..100 by 0..100, fills most of it, has 8 to 25 shapes, parts that belong together overlap (touching edges are not joined), outlines in brown #3a2a1a with stroke width 2 to 4 so it reads on the cream card at 200 px. Nothing painted only in the card colour. Colour names from the palette only.
A shape is one of: {"t":"rect","x","y","w","h","r","fill","stroke","width"}, {"t":"circle","cx","cy","r","fill","stroke","width"}, {"t":"ellipse","cx","cy","rx","ry","fill","stroke","width"}, {"t":"line","x1","y1","x2","y2","stroke","width"}, {"t":"poly","pts":[[x,y],...],"fill","stroke","width"}. Only these shape kinds and keys exist; stroke and width are optional except on a line. Painted in the order listed. All numbers inside 0..100.
The form, shown with another subject (a teacup; do not copy its words or shape):
{"parts":{"teacup":[{"t":"ellipse","cx":50,"cy":85,"rx":40,"ry":8,"fill":"#8a8f98"},{"t":"poly","pts":[[25,40],[75,40],[65,82],[35,82]],"fill":"#4f86c6","stroke":"#3a2a1a","width":3}]}}
Answer with ONLY the JSON {"parts":{"flour":[...],"eggs":[...],"milk":[...],"salt":[...],"whisk":[...],"rest":[...],"fry":[...]}}.
Check your answer against every rule before you give it."""

PLACE = SHEET + """

You place finished icons on the card and say when each comes. Code writes each text beside its icon (to the right of it, or under it), chooses its size, draws the title at the top (y 110 to 320) and makes the flight.
For each of the 7 ids flour, eggs, milk, salt, whisk, rest, fry give: x, y (top-left of the icon on the frame), size (side of the square icon, 140 to 260; bigger reads better), at (second it appears), and for the four ingredients from ("left", "right" or "bottom": the side it flies in from).
Rules:
- Icons lie inside x 90..990, y 340..1780, none overlaps another. Leave the text room: to the right of an icon a text needs about 30 + 0.55*56*letters px wide ("Fry 1 minute a side" is about 600 px).
- Use the whole card height: from near the top to near the bottom.
- Ingredients come one after another in the order flour, eggs, milk, salt, each flight takes 1 s. The first at 1 s or later. All have landed (at + 1) before the first step.
- Steps come in the order whisk, rest, fry, at least 2 s apart. The last one at 16 s or before. Never more than 4 s with nothing new, from second 0 on.
- A flying icon must not cross one that is already there: an icon flying from the left or right crosses its whole row, one from the bottom crosses everything under it.
Only these keys exist. Answer with ONLY {"items":[{"id":"flour","x":0,"y":0,"size":0,"at":0,"from":"left"},...],"note":""}
Check your answer against every rule before you give it."""

LOOK = """You look once at the finished files of a 20 s silent recipe-card animation before stills are taken. {point}
The order: {job}
Code already checked and found none of: wrong texts, overlaps, things outside the card, texts under 46 px, order of ingredients and steps.
Limits the code uses: card x 60..1020, y 100..1820; icons at least 140 px; everything settled by 18.5 s; text to the right of or under its icon.
An icon is a list of shapes in a box 0..100; an item's x,y,size place that box on the frame.
The placed items:
{items}
The icons:
{parts}
Say up to three things a viewer would notice as wrong: [{{"change":"...","where":"an item id or icon name"}}] or []. None may break a rule of the order. Answer with only that JSON list."""
