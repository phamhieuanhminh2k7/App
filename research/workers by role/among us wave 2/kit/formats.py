# what each file looks like and who holds what
HEAD = ('Answer with only the JSON asked for. Names of rooms and people are ids: copy them letter for letter. Do not copy any example. '
        'Never give coordinates or pixels: code does all walking, seats and camera framing. Check every rule before you answer.')
MAP = """FILE map.json: {"rooms":[{"name":"<ROOM, capitals, at most 11 letters>","col":0|1|2,"row":0|1|2|3,"props":["<kind>","<kind>"]}],"links":[["<ROOM>","<ROOM>"],...],"meeting":"<ROOM>"}
8 to 11 rooms on a grid 3 wide, 4 high (one room per cell). A link is a corridor between two rooms whose cells are side by side (same row,
col differs by 1) or one above the other (same col, row differs by 1). Every room must be reachable. Give 2 or 3 props per room from:
table console engine crate bed reactor screen tank plant wires (pick what suits the room). The meeting room is near the middle."""
CAST = """FILE cast.json: {"crew":[{"name":"<short first name, capitals, at most 8 letters>","colour":"<colour>"}, ... exactly 8],"impostor":"<one of the names>"}
colours, each used once: red blue green yellow purple orange pink cyan white lime brown. The impostor's colour is red."""
STORY = """FILE story.json: WHAT HAPPENS and at which second of a 60 s video. {
"tasks":[{"who":"<name>","room":"<ROOM>","t0":<s>,"t1":<s>}, ...4 to 6, each a different person, never the impostor],
"lights":{"off":<s>,"on":<s>},
"kill1":{"t":<s>,"victim":"<name>","room":"<ROOM>"},
"found":{"t":<s>,"by":"<name>"},
"meeting":{"t":<s>},
"votes":[{"t":<s>,"who":"<name>","for":"<name>"}, ...one for EVERY living person (7), the impostor too],
"eject":{"t":<s>,"who":"<name>"},
"kill2":{"t":<s>,"victim":"<name>","room":"<ROOM>"},
"end":{"t":<s>} }
Rules in order of time: tasks start at 3 s or later and last 2 to 8 s; all 4+ tasks end before the first kill (people need about 4 s to walk to a room,
so a task starts around 5 to 8 s). lights off 10 to 18. kill1 1.5 to 5 s after the lights go off. lights on 1 to 4 s after kill1.
found 0.5 to 7 s after the lights are on. meeting 1 to 3 s after found. first vote at least 4 s after the meeting; votes one by one; the last vote
1.2 s or more before eject. eject.who is NOT the impostor, alive, and gets STRICTLY more votes than anyone else (nobody votes for himself,
nobody for the dead). kill2 6 to 12 s after eject, victim another living crew member (not the thrown-out one), in a room that is not the meeting room.
end at least 2.5 s after kill2 and at most 56. Kill rooms are never the meeting room."""
MOVES = """FILE moves.json: WHO GOES WHERE, by room name. {"moves":[{"who":"<name>","t":<second he SETS OFF>,"room":"<ROOM>"}, ...]}
All 8 start in the meeting room at second 0. A walk to a neighbour room takes about 1.7 s, each further room about 1.5 s more. He stays until his next move.
Code seats everyone for the meeting and puts the living back in the meeting room 4 s after the ejection: give no moves for that.
The story (given) must come true: each task-doer is in his room at t0 and stays to t1; impostor AND victim are in the kill room at the kill
(set off early enough); nobody else is in that room from 1 s before to 1.5 s after a kill; the impostor leaves after kill1; the finder arrives
in the kill1 room at found.t and not before. Also move the others around so the station feels alive (2 to 3 moves per person, before and after the meeting)."""
CAMERA = """FILE camera.json: {"shots":[{"t":<s>,"look":"map" | "<ROOM>" | "<name>" | ["<name>","<name>"],"zoom":"wide"|"mid"|"close"}, ...14 to 22 shots]}
A shot lasts until the next one; the camera glides between them and follows a named person while he walks. Show: the meeting room then the whole
map at the start; two or more tasks close while they are being done; close on impostor and victim at BOTH kills (start the shot 1 s before);
close on the finder when he finds the body; the whole map while people spread out; change at least every 9 s (not needed during the meeting)."""
WORDS = """FILE words.json: {"words":[{"t0":<s>,"t1":<s>,"text":"<line>"}, ...10 to 16 lines]}
The lines tell the story to a viewer with NO sound: who is who, what happens, what to notice. Each at most 34 letters, shown 1.5 to 5 s, never two at
once, never more than 7 s without one. A line must start within 2 s after: the lights go out, the first kill, the body is found, the ejection
(that line: "<NAME> was not the impostor" or your own words naming him), the second kill, the ending. Say near the start who the impostor is (by name)."""
FILES = {"map": MAP, "cast": CAST, "story": STORY, "moves": MOVES, "camera": CAMERA, "words": WORDS}
# way 5: one script of beats, code keeps every second
SCRIPT = """FILE script.json: a script of BEATS in order. You give NO seconds: code works out all time, walking and camera. {
"map": <as map.json below>, "cast": <as cast.json below>,
"beats":[
 {"do":"intro","say":"<line>"},
 {"do":"task","who":"<name>","room":"<ROOM>","say":"<line or empty>"},   4 to 6 of these, each another person, never the impostor
 {"do":"lights","say":"<line>"},
 {"do":"kill","victim":"<name>","room":"<ROOM>","say":"<line>"},
 {"do":"find","by":"<name>","say":"<line>"},
 {"do":"meeting","say":"<line>"},
 {"do":"votes","votes":[["<voter>","<voted for>"], ... one for EVERY living person, the impostor too],"say":"<line>"},
 {"do":"eject","who":"<name, not the impostor, strictly the most votes>","say":"<line: NAME was not the impostor>"},
 {"do":"calm","say":"<line>"},
 {"do":"kill","victim":"<another living name>","room":"<ROOM>","say":"<line>"},
 {"do":"end","say":"<line>"} ] }
Every "say" is at most 34 letters; the lines alone must tell the story to a viewer with no sound, and say early who the impostor is.
Kill rooms are not the meeting room. Nobody votes for himself or for the dead.
An optional "extra":<seconds> on any beat makes it last that much longer."""
