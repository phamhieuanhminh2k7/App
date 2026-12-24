**SHARED SHEET** (world 2000x2600; t in seconds, 0–20; x,y = world units; rects are x,y,w,h = top-left and size; crew radius 40; red = impostor; colour names are CSS colours)

**MAP**
- Rooms: mess "MESS" 700,150,600,500 · power "POWER" 150,1000,600,500 · lab "LAB" 1250,1000,600,500 · engine "ENGINE" 150,1950,600,500 · store "STORE" 1250,1950,600,500
- Corridors: "door" 660,1170,200,160 · "c_mid" 770,1170,570,160 · "c_spine" 920,560,160,1720 · "c_low" 660,2120,680,160
- Vents: power 250,1400 · engine 300,2300

**EVENTS**
- Task: green at 1600,1250, t0 4.5, t1 7.8
- Door shut: from 8.8 to 12.2
- Kill 10.0 (red kills blue; body at 300,1250) · red jumps into vent 11.4 · report 14.0 by yellow · meeting 15.0 in mess
- Votes: 15.8 green→red · 16.3 yellow→red · 16.8 purple→red · 17.3 red→yellow · eject red 18.0

**PATHS** (t:x,y; straight and even between keys; hold where a point repeats and after the last key; J = key with "jump":true)
- red: 0:850,350 · 0.8:850,350 · 1.6:1000,580 · 3.3:1000,1250 · 4.4:600,1250 · 4.8:480,1150 · 9.3:480,1150 · 9.9:400,1250 · 10.4:400,1250 · 11.0:250,1400 · 11.4 J:300,2300 · 15.0 J:1000,260
- blue: 0:1000,300 · 0.5:1000,300 · 1.2:1000,580 · 2.9:1000,1250 · 4.7:300,1250 (never moves again, no jump)
- green: 0:1150,350 · 0.5:1150,350 · 1.1:1000,580 · 2.8:1000,1250 · 4.3:1600,1250 · 15.0 J:1180,400
- yellow: 0:900,480 · 0.5:900,480 · 1.0:1000,580 · 4.6:1000,2200 · 5.5:1400,2200 · 9.0:1400,2200 · 10.0:1000,2200 · 12.4:1000,1250 · 13.8:450,1250 · 15.0 J:820,400
- purple: 0:1100,480 · 0.9:1100,480 · 1.4:1000,580 · 5.0:1000,2200 · 5.7:1320,2200 · 6.2:1400,2050 · 9.4:1400,2050 · 9.8:1320,2200 · 10.6:1000,2200 · 13.0:1000,1250 · 14.0:620,1250 · 15.0 J:900,540

**CAMERA** (use exactly these keys, t:x,y,zoom)
- 0:1000,1300,0.5 · 1.5:1000,1300,0.5 · 4.5:1600,1250,1.2 · 6.6:1600,1250,1.2 · 8.0:450,1250,1.1 · 14.2:450,1250,1.1 · 15.0:1000,400,1.2 · 20:1000,400,1.2

**WORDS** (checked against the camera and paths; use exactly, t0–t1, screen y, size)
- "BLUE IS DOWN!" 10.2–11.7, y 350, size 72
- "BODY FOUND" 14.1–15.5, y 350, size 80
- "RED WAS THE IMPOSTOR" 18.3–20.0, y 1500, size 80

**LOOK**
- Crew, body, task bar and vote marks stay compact: task bar and votes sit just above the crew member (within 120 units of his centre). Label text must be readable on any background (dark outline), centred on x,y both ways.