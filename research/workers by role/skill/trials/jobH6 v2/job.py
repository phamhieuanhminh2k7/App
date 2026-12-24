# Facts of the job (code writes them) and the orders. Designer: Sonnet.
LINES=[(0.5,4.5,"Day one. Four attackers reach the castle with a ram."),
(5.0,8.5,"The drawbridge is up. Three archers watch from above."),
(9.5,13.5,"Day four. The archers shoot, and one attacker falls."),
(14.0,17.5,"He does not get up again."),
(18.5,22.5,"Day nine. The drawbridge drops, and a horse rides out for help."),
(23.0,26.5,"The horse gallops away. The gate shuts behind it."),
(28.0,32.0,"Day twelve. The attackers cross the bridge with the ram."),
(32.5,36.5,"The ram hits the gate, and the gate cracks."),
(38.0,42.0,"Day fifteen. A ladder goes up against the left tower."),
(42.5,46.0,"An archer falls from the left tower."),
(47.5,51.5,"Day twenty. The ram strikes again, and the gate breaks."),
(52.0,55.5,"The king walks out through the broken gate."),
(56.0,59.5,"The castle has fallen. The gate stays broken.")]
COLOURS={"stone":"#9a9a9a","darkstone":"#5e5e66","wood":"#8b5a2b","iron":"#333333","skin":"#f0c08a","red":"#b8342c","blue":"#2f5aa8","gold":"#f2c230","white":"#ffffff","brown":"#6b4423"}
SKY="sky"
# drawing kinds: width, height, parts that must exist
KINDS={"tower":(160,600,["wall","window"]),"bridge":(300,40,["plank"]),"gate":(160,280,["door"]),"gate_cracked":(160,280,["door","crack"]),
"gate_broken":(160,280,["hole","splinter"]),"archer":(60,140,["head","body","bow"]),"king":(70,150,["head","body","crown"]),
"attacker":(70,140,["head","body","shield"]),"ram":(200,90,["log","wheel"]),"ladder":(90,600,["rail","rung"]),"horse":(180,150,["head","body","leg"])}
# things: kind, start x, level
THINGS={"tower_left":("tower",840,"ground"),"tower_right":("tower",1920,"ground"),"gate":("gate",1680,"ground"),"bridge":("bridge",550,"ground"),
"archer1":("archer",840,"tower"),"archer2":("archer",1920,"tower"),"archer3":("archer",1660,"wall"),"king":("king",1780,"wall"),
"attacker1":("attacker",-600,"ground"),"attacker2":("attacker",-500,"ground"),"attacker3":("attacker",-400,"ground"),"attacker4":("attacker",-300,"ground"),
"ram":("ram",-850,"ground"),"ladder":("ladder",-1100,"ground"),"horse":("horse",2050,"ground")}
BUILDINGS=["tower_left","tower_right","gate","bridge"]
VERBS={"walk":None,"fall":None,"aim":["archer"],"shoot":["archer"],"hit":["ram"],"raise":["ladder"],"open":["gate"],"close":["gate"],"crack":["gate"],"break":["gate"],"lower":["bridge"]}

SHEET="""THE JOB: a 60 second upright drawn animation (1080x1920), side view of a castle: a siege in six days. A narrator speaks 13 lines. You write data only; code draws, moves the camera, writes the day labels and captions.

NARRATOR (number, start-end seconds, words):
"""+"\n".join(f"{i+1}. {a}-{b} \"{t}\"" for i,(a,b,t) in enumerate(LINES))+"""

THE PLACE (x in world units, left to right): attackers come from the left. Moat from x=400 to 700. Drawbridge lies over the moat, hinged at x=700; it starts UP. Ground in front of the gate is x=700 to 1600. Left tower x=840 (background, people may walk in front of it). Gate x=1600 to 1760, starts CLOSED. Courtyard is right of the gate. Right tower x=1920.

THINGS (id, width, start x, where):
"""+"\n".join(f"{n}, {KINDS[k][0]}, {x}, {lv}" for n,(k,x,lv) in THINGS.items())+"""
"""

ACTION_RULES="""ACTIONS: a list of rows {"who":"ID","do":"VERB","start":S.S,"end":S.S,"x":NNN}
Verbs: walk (who moves to x; x is the centre; anyone but a building; a walking person on a wall or tower ends on the ground), fall (that one falls and lies on the ground at x for the rest of the video), aim and shoot (archers), hit (ram), raise (ladder stands up where it is), open/close/crack/break (gate), lower (bridge comes down). "x" only for walk and fall.

WHAT MUST HAPPEN, each as rows that start and end inside that line's seconds:
line 1: all four attackers and the ram walk in and stop left of the moat (x from -300 to 360; the ram and attackers in different places)
line 2: all three archers aim; the bridge stays up
line 3: at least one archer shoots; after that one attacker falls (x from -300 to 360)
line 4: nothing new
line 5: the gate opens, the bridge lowers, the horse starts walking out to the left (its walk may end as late as second 26.5)
line 6: the horse is at x=-900 or less (off screen) by second 26.5; the gate closes after the horse has passed it
line 7: the three living attackers and the ram walk over the bridge; attackers end at x 735 to 1270, the ram ends at x 1440 to 1500
line 8: the ram hits, then the gate cracks (the ram hits only while standing at x 1440 to 1500)
line 9: the ladder walks to x 930 to 1000, then is raised
line 10: archer1 falls (to the ground, x 735 to 1270)
line 11: the ram hits, then the gate breaks
line 12: the king walks out to x 735 to 1270
line 13: nothing new

RULES: A fallen one never does anything again. A broken gate stays broken (no more gate rows after break). Nobody is over the moat (x 400 to 700, counting half their width) unless the bridge is fully down. Nobody's centre passes x=1680 unless the gate is open or broken at that second. One thing does one row at a time. Walking speed at most 500 units a second, horse 900, ladder 900 (the ladder is off screen far left and someone's hands are implied). Two things that are STANDING or LYING on the ground at the same second never overlap (left-right, using their widths; anything wholly left of x=-350 is off screen and does not count; a lying one is as wide as its height; things that are walking may pass each other; buildings do not count). Times are between 0 and 60."""

SHOW_RULES="""SHOW (what the camera looks at, code frames it): one row per line {"line":N,"show":["ID",...]}. It must hold every thing the line speaks of (both buildings and people; "he" means the fallen attacker; "the archers" means all three in line 2 and the shooting one or more in line 3; line 3 also the falling attacker; line 7 the three living attackers, ram, bridge; line 12 the king and the gate). Only what the line speaks of. The listed things, at the middle of that line, span at most 2200 units left to right."""

DRAW_RULES="""DRAWINGS: one list of shapes for each kind, inside its own box: x from -width/2 to +width/2, y from -height (top) to 0 (feet). y is NEGATIVE going up.
Shapes: ["rect",part,colour,x,y,w,h]  (x,y = top left)   ["circle",part,colour,cx,cy,r]   ["poly",part,colour,[[x,y],[x,y],[x,y]]]   ["line",part,colour,x1,y1,x2,y2,thick]
Colours, only these names: """+", ".join(COLOURS)+""". The sky is the background and is not a colour you may use.
3 to 14 shapes a kind; the shapes together fill at least 80% of the box's width and height; every listed part name appears.
Kinds (width, height, parts that must appear):
"""+"\n".join(f"{k}: {w}, {h}, {', '.join(p)}" for k,(w,h,p) in KINDS.items())+"""
gate is a closed door; gate_cracked is the same door with dark crack lines; gate_broken is an open smashed hole with loose splinters. Side view: attackers face right; archers, king and horse face left."""

ONE_ORDER=SHEET+"\n"+DRAW_RULES+"\n\n"+ACTION_RULES+"\n\n"+SHOW_RULES+"""

ANSWER with only one JSON object, this form (values unusable):
{"drawings":{"tower":[["rect","wall","XXX",NN,NN,NN,NN]],"...":[]},"actions":[{"who":"XXX","do":"XXX","start":NN,"end":NN,"x":NN}],"show":[{"line":N,"show":["XXX"]}],"note":""}"""
