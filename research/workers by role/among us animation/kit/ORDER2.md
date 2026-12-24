# The harder order (every run of round 2 gets this same text)
Make a made-up top-down animation of exactly 20 seconds, upright 1080x1920, in the manner of crew-and-impostor
explainer videos. Own simple drawn shapes. No sound, no voice. The result is data files and one file of drawing code.

THE PLACE: a ship with five rooms, ids mess, lab, power, engine, store (names on screen MESS, LAB, POWER, ENGINE,
STORE), joined by corridors. mess is the meeting room. The POWER room lies in the LEFT half of the map.
World: 2000 wide, 2600 tall. x goes right, y goes down.
THE CREW: five, ids red, blue, green, yellow, purple. red is the impostor. A crew member is a circle of radius 40.
THE STORY:
1. At second 0 all five stand in mess.
2. They leave: blue and red go to power; green goes to lab and does a task there (at least 3 seconds, with a progress
   bar); yellow and purple go to other rooms.
3. red kills blue in power, when no other living crew member is in power.
4. red leaves power.
5. yellow walks into power, finds the body and reports it.
6. Meeting in mess: the four living crew vote; red is ejected.
CAMERA: starts wide showing the whole ship, moves in close for the task, for the kill and for the finding, shows the
meeting.
WORDS ON SCREEN: at least 3 short labels: one when the kill happens, "BODY FOUND" when the body is found, and
"RED WAS THE IMPOSTOR" after the ejection.

## Rules that code will test
- every crew circle stays wholly inside rooms and corridors at every moment (never through a wall), moves at most
  500 units a second; the one exception is the jump into the meeting. Corridors are at least 110 wide. Rooms do not overlap.
- two crew who stand still are never closer than 80.
- at the kill: red within 150 of blue, both in power, nobody else alive in power. blue never moves again. red is out of
  power before the report.
- at the report: yellow inside power within 220 of the body, at least 1 second after the kill.
- every living crew member stands in mess from the meeting until the ejection; each living one votes once, for a living
  one; red gets the most votes. The ejection is at second 19 at the latest.
- camera zoom 0.3 to 2.5 (screen pixels per world unit). At second 0 all rooms are on screen. At the middle of the
  task, at the kill and at the report the zoom is at least 0.9 and those concerned are on screen. At the meeting all
  living are on screen. The view centre moves at most 1500 units a second.
- labels: at most 30 characters, on screen at least 1.2 s, fully inside the frame, never two on top of each other,
  never covering the crew member or body the moment is about. The kill label starts within 1 s after the kill,
  "BODY FOUND" within 0.7 s after the report, "RED WAS THE IMPOSTOR" within 1 s after the ejection.

## Five more things, also tested
- THE DOOR: one corridor that leads into power has id "door". events.json says when it is shut: "door":{"from":..,"to":..}.
  It is shut at the moment of the kill, for at least 3 seconds in all. While it is shut no living crew circle may touch it.
- THE VENT: map.json has "vents":[{"room":"power","x":..,"y":..},{"room":"engine","x":..,"y":..}]. After the kill and
  before the report, red walks to the power vent and jumps (a key with "jump":true) to the engine vent. Only red.
- COMPANY: purple stays 80 to 300 from yellow at every moment from second 4 until the meeting.
- FOLLOWING THE IMPOSTOR: from 2 seconds before the kill until red jumps into the vent, red is on screen at every moment
  with zoom at least 0.8. The task does not overlap this stretch.
- No label ever covers any living crew member, at any second.
