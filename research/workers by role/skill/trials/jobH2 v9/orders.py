# The orders. A = the whole job (lone Haiku, lone Sonnet: no sheet technique of the skill). B = what the skill says.
import json
from heist import *

def world(J):
    return f"""THE MUSEUM (top view, pixels, x to the right, y DOWN). Six rooms, 400 high, 500 wide:
archive x 40-540 y 300-700; gallery x 540-1040 y 300-700; library x 40-540 y 700-1100; sculpture x 540-1040 y 700-1100; office x 40-540 y 1100-1500; entrance x 540-1040 y 1100-1500. Below y 1500 is outside (down to y 1620).
Walls run along x = 40, 540, 1040 and y = 300, 700, 1100, 1500. A wall is crossed only through a door (110 wide; keep the centre within 55 of the door's middle):
entrance-office (540,1300); office-library (290,1100); library-archive (290,700); library-sculpture (540,900); sculpture-entrance (790,1100); sculpture-gallery (790,700); archive-gallery (540,500); the front door entrance-outside (790,1500).
CAMERAS: 4, each sees only inside its own room, up to 330 px far, a cone of 36 degrees (18 to each side) that sweeps. Angle in degrees, 0 = east, 90 = down. Direction at second t = base + 35*sin(2*pi*t/period).
gallery camera at (1025,315) base 135 period 9; sculpture camera at (1025,715) base 135 period 8; library camera at (55,715) base 45 period 10; entrance camera at (1025,1115) base 135 period 7.
THE PAINTING hangs at {J.wall} in the {J.home}."""

def narration(J): return "\n".join(f"{k+1}. {a}-{b} s: \"{t}\"" for k,(a,b,t) in enumerate(J.lines))

def acts(J):
    return f"""WHAT EACH LINE MEANS ON SCREEN (walking is measured in px):
1: both guards walk at least 60 px between 0 and 4.5. 2: blue guard is in the office at 4.5 and in the library at 9. 3: green guard is in the sculpture room from 9.5 to 13.5.
4: lookout walks 60 px or more between 13.5 and 18 and at 18 stands outside the front door (within 130 of x 790 y 1550, y over 1500). 5: thief is outside at 18, in the entrance at 23. 6: thief is in the entrance at 23, in the sculpture room at 28.
7: cat is in the archive at 28, out of it at 33. 8: thief is not yet in the {J.home} at 33, within 90 px of the painting at 38. 9: the painting passes to the thief between 38 and 43. 10: blue guard walks at least 100 px between 43 and 48.
11: thief holds the painting from 48 to 53, walks at least 300 px and ends in another room. 12: the painting passes to the lookout between 53 and 57. 13: a guard is in the {J.home} (at the empty frame) between 57 and 60.
CAMERA: in each line, from 1 s after its start to its end, the named things are wholly in the picture, and the view is no wider than: line 1 both guards (1200); 2 blue guard (750); 3 green guard (750); 4 lookout (750); 5, 6 thief (750); 7 cat (750); 8, 9 thief and painting (750); 10 blue guard (750); 11 thief (750); 12 thief and lookout (750); 13 the empty frame = painting (1200)."""

RULES = """RULES: walk only through doors, never faster than 300 px a second. The thief is never inside a camera's cone, at any second. No two of the five moving ones have centres closer than 50 px (only thief and lookout may, from 53 to 57.5). The painting changes holder only when the taker is within 90 px of it. The clock only goes forward: it shows 23:00 at 0 s, not 23:30 or later before 18 s, shows 23:30 or later at 20 s, not 00:00 or later before 33 s, shows 00:00 or later at 35 s. Nobody may stand still while everybody else stands still for more than 4 s."""

FIGURES = """THE SIX DRAWINGS: guard_blue (mostly blue paint), guard_green (mostly green paint), thief, lookout, cat, painting (a framed picture). Each is a list of shapes around its own centre (0,0), y down, larger side 60 to 115 px, at least 4 shapes, every shape touches the others.
A shape is one of: ["circle",cx,cy,r,"colour"], ["rect",x,y,w,h,"colour"], ["poly",[[x,y],...],"colour"], ["line",[[x,y],...],width,"colour"].
Colours, only these names: """+", ".join(PAL)+". The floor is cream."

def order_full(J):
    return f"""Make the whole animation, 60 seconds, upright 1080x1920.
JOB: "60 seconds, floor plan of 6 rooms with doors: two guards on rounds, thief, lookout, cat, 4 cameras that sweep, 1 painting. The narrator tells the night; a clock shows the time; the camera follows whoever is spoken of." Also: walks only through doors; the thief is never inside a sweeping camera's cone; the painting moves only with who carries it; the clock only goes forward; every narrator line is acted inside its seconds; no two things in one place; the camera shows whatever the line speaks of, large enough; nothing on screen says a value before the voice.
The floor plan, the cameras, the room names, the clock face and the subtitles are drawn by the program. You give the drawings, the walks, the painting, the view and the clock.

{world(J)}

THE NARRATOR:
{narration(J)}

{acts(J)}

{RULES}

{FIGURES}

ANSWER WITH ONE JSON OBJECT ONLY:
{{"drawings":{{"guard_blue":[shapes],"guard_green":[...],"thief":[...],"lookout":[...],"cat":[...],"painting":[...]}},
"paths":{{"guard_blue":[[second,x,y],...],"guard_green":[...],"thief":[...],"lookout":[...],"cat":[...]}},   (walks straight from point to point; put a point at each door passed; to stand still repeat the place)
"painting":[[second,"holder"],...],   (holder is "wall", "thief" or "lookout"; the first row is [0,"wall"])
"view":[[second,centre_x,centre_y,width],...],   (the picture's height is width*16/9; at each row the camera glides there in 1 s; width 400 to 1300)
"clock":[[second,"HH:MM"],...]   (runs evenly between rows)}}"""

# ---------------- the skill's way ----------------
def order_drawer(J):
    return f"""You draw the six things of a 60 s upright animation: a night theft in a museum, seen as a floor plan from above; the figures are drawn standing, front view, like pieces on the plan. THE ONE THING the video is about: a thief carries the painting out of the {J.home}, past sweeping cameras, to a lookout at the front door before the guards notice.
The floor is cream (#eee7d4), walls dark. Figures are shown from 80 to 160 px tall on a phone, so big clear shapes: nothing thinner than 5, no detail under 7.
Parts and least counts: guard_blue and guard_green: a cap with a badge, a head with two eyes, a body, two arms, two legs, a torch in one hand; same build, one mostly blue and one mostly green. thief: black beanie, a mask band with two white eyes, striped top, two arms, two legs. lookout: a woman, red coat, hair, two eyes, two legs. cat: orange, head with two ears and two eyes, body, four legs, a tail. painting: gold frame, a picture inside with a hill and a sun.
{FIGURES}
Also say in "facing" which way each figure faces and in "hands" the point where a carried thing would be held for the thief and lookout.
Parts touch: every shape's box must touch another's. Check your answer against every rule before you give it.
ANSWER WITH ONE JSON OBJECT ONLY: {{"drawings":{{...six...}},"facing":{{...}},"hands":{{...}}}}"""

def sheet(J):
    return f"""SHEET (only these names exist).
The video: 60 s. THE ONE THING: the thief takes the painting from the {J.home} and hands it to the lookout at the front door before the guards see.
Rooms: archive, gallery, library, sculpture, office, entrance. Doors (you never write them; the program walks through them): entrance-office, office-library, library-archive, library-sculpture, sculpture-entrance, sculpture-gallery, archive-gallery, entrance-outside.
Places you may say in "to": a room name; "painting" (in front of the painting); "front_door" (outside, where the lookout waits); "handover" (inside the front door, beside the lookout); "street" (outside, far end).
People: guard_blue (starts in office), guard_green (starts in sculpture), thief (starts at street), lookout (starts at street), cat (starts in archive). The painting hangs in the {J.home}.
The program does by itself: the paths, the doors, keeping the thief out of the cameras (he waits), the clock, the camera movement, the subtitles.
NARRATOR:
{narration(J)}"""

def order_placer(J):
    return f"""{sheet(J)}

YOU MAKE: who walks where and when, what the camera shows, and who holds the painting.
What each line means, row by row:
1: both guards walk (a move each inside 0-4.5, to a room). 2: guard_blue office -> library inside 4.5-9. 3: guard_green is in sculpture during 9-13.5 (a move inside sculpture is fine: "to":"sculpture"). 4: lookout walks street -> front_door inside 13.5-18. 5: thief street -> entrance inside 18-23. 6: thief entrance -> sculpture inside 23-28. 7: cat archive -> another room inside 28-33. 8: thief -> painting inside 33-38. 9: the thief takes the painting between 38 and 43 (painting row). 10: guard_blue walks a long way (to another room) inside 43-48. 11: thief (with the painting) walks to the entrance inside 48-53, from another room. 12: thief -> handover inside 53-55; the lookout takes the painting between 55 and 57. 13: a guard -> {J.home}, arriving by 60 (start it early enough: a walk of one room takes 2 s or more, two rooms 4 s or more).
Also keep every gap short: somebody walks at all times (no pause of everybody over 4 s). A walk takes 2 s or more. A person cannot have two moves at the same time.
"show": for each line 1..13, the names the line speaks of (from guard_blue, guard_green, thief, lookout, cat, painting).
ANSWER WITH ONE JSON OBJECT ONLY:
{{"moves":[{{"who":"guard_blue","start":0.0,"end":4.5,"to":"office"}},...],"painting":[{{"t":39.0,"holder":"thief"}},{{"t":55.5,"holder":"lookout"}}],"show":{{"1":["guard_blue","guard_green"],...,"13":[...]}},"note":""}}
Check your answer against every rule before you give it."""
