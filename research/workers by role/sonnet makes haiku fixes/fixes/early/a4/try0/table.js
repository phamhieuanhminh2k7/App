// Each row is ONE CHANGE to one part. A part keeps its values until a later row for the same part changes them. Keep the rows of one part in time order.
// "when": "0" = the very start; "6" = start of narrator line 6; "6:off" = the moment the word "off" is said in line 6.
// "part": camera, machine, tank, pump, boiler, thermostat, basket, cup, water, heat, burnt, timer, label.
// "secs": how long the change takes (default 0.6). "place": a name from LOOK_SHEET.place. "size": 1 = normal (pipes do not move or grow with a part). "colour": a name from LOOK_SHEET.colour.
// camera: "place" = a view name (viewAll, viewTank, viewPump, viewFeed, viewBoiler, viewThermo, viewHot, viewPipe, viewBasket, viewPuck, viewCup).
// machine: "hum" 0..1 shaking and sound arcs. colour = casing.
// tank: "level" 0..1 water height. colour = its water.
// pump: "run" 0 still, 1 working. "force" 0..1 big push arrows. colour = pump case.
// boiler: "fill" 0..1 water inside. "warm" 0 water cold (blue), 1 hot (orange-red). "glow" 0..1 coil glow. colour = metal.
// thermostat: "on" 1 switch closed, 0 open. "temp" 0..1 needle (above 0.9 is too hot).
// water (in the pipes): "reach" 0 empty, 1 tank to pump, 2 up to boiler, 3 up to basket (fractions allowed). "move" 0 quiet, 1 flowing.
// heat: "k" 0..1 orange heat waves at the boiler.
// basket: "spray" 0..1 hot water from above. "soak" 0..1 how far water has fought down through the coffee. "extract" 0..1 flavour and oil drops pulled out.
// cup: "level" 0..1 coffee in the cup. "drip" 0..1 coffee falling.
// burnt (picture of a burnt cup) and timer (clock): "show" 0 hidden, 1 shown. timer also "turn" 0..1 (0.5 = half a minute).
// label: "text" 1 to 3 words, "place", "colour" (text colour), "until" = a "when" at which it goes away.
const TABLE = [
  {"when":"0","part":"camera","place":"viewAll"},
  {"when":"0","part":"machine","place":"machine","size":1,"colour":"casing","hum":0.4},
  {"when":"0","part":"tank","place":"tank","size":1,"colour":"cold","level":0.8},
  {"when":"0","part":"pump","place":"pump","size":1,"colour":"pumpBody","run":1,"force":0},
  {"when":"0","part":"boiler","place":"boiler","size":1,"colour":"steel","fill":1,"warm":1,"glow":1},
  {"when":"0","part":"thermostat","place":"thermostat","size":1,"colour":"white","on":1,"temp":0.75},
  {"when":"0","part":"water","reach":3,"move":1},
  {"when":"0","part":"heat","colour":"heat","k":1},
  {"when":"0","part":"basket","place":"basket","size":1,"colour":"grounds","spray":1,"soak":1,"extract":0.6},
  {"when":"0","part":"cup","place":"cup","size":1,"colour":"coffee","level":0.12,"drip":1},
  {"when":"0","part":"burnt","place":"burnt","size":1,"show":0},
  {"when":"0","part":"timer","place":"timer","size":1,"show":0,"turn":0},
  {"when":"1","part":"cup","level":0.35,"secs":4},
  {"when":"1:pushes","part":"pump","force":1,"secs":0.4},
  {"when":"1:pushes","part":"machine","hum":1,"secs":0.3},

  {"when":"2","part":"camera","place":"viewTank","secs":0.9},
  {"when":"2","part":"pump","run":0,"force":0},
  {"when":"2","part":"machine","hum":0},
  {"when":"2","part":"water","reach":0,"move":0,"secs":0.3},
  {"when":"2","part":"boiler","fill":0,"warm":0,"glow":0},
  {"when":"2","part":"heat","k":0},
  {"when":"2","part":"thermostat","on":0,"temp":0.1},
  {"when":"2","part":"basket","spray":0,"soak":0,"extract":0},
  {"when":"2","part":"cup","level":0,"drip":0},
  {"when":"2","part":"label","text":"reservoir","place":"rightHigh","colour":"cold","until":"3"},

  {"when":"3","part":"camera","place":"viewPump","secs":0.8},
  {"when":"3","part":"pump","run":1},
  {"when":"3:pulls","part":"water","reach":1,"move":1,"secs":0.8},
  {"when":"3:pulls","part":"tank","level":0.7,"secs":8},
  {"when":"3:squeezes","part":"water","reach":1.6,"secs":0.9},
  {"when":"3:squeezes","part":"pump","force":1,"secs":0.3},
  {"when":"3:squeezes","part":"label","text":"high pressure","place":"overPump","colour":"dark","until":"4"},

  {"when":"4","part":"camera","place":"viewFeed","secs":0.8},
  {"when":"4","part":"pump","force":0},
  {"when":"4:shoves","part":"water","reach":2,"secs":0.8},
  {"when":"4:boiler","part":"boiler","fill":1,"secs":2},

  {"when":"5","part":"camera","place":"viewBoiler","secs":0.8},
  {"when":"5","part":"thermostat","on":1},
  {"when":"5:glows","part":"boiler","glow":1,"secs":0.6},
  {"when":"5:glows","part":"heat","k":1},
  {"when":"5:water","part":"boiler","warm":1,"secs":1.8},
  {"when":"5:water","part":"thermostat","temp":0.78,"secs":2},
  {"when":"5:boiling","part":"label","text":"93 °C","place":"leftHigh","colour":"red","until":"6"},

  {"when":"6","part":"camera","place":"viewThermo","secs":0.8},
  {"when":"6:thermostat","part":"label","text":"tiny sensor","place":"overSensor","colour":"dark","until":"7"},
  {"when":"6:off","part":"thermostat","on":0,"temp":0.65,"secs":0.3},
  {"when":"6:off","part":"boiler","glow":0.05,"secs":0.3},
  {"when":"6:off","part":"heat","k":0.1,"secs":0.3},
  {"when":"6:on","part":"thermostat","on":1,"temp":0.76,"secs":0.3},
  {"when":"6:on","part":"boiler","glow":1,"secs":0.3},
  {"when":"6:on","part":"heat","k":1,"secs":0.3},

  {"when":"7","part":"camera","place":"viewHot"},
  {"when":"7","part":"thermostat","temp":1,"secs":1},
  {"when":"7:coffee","part":"burnt","show":1,"secs":0.4},
  {"when":"7:burnt","part":"thermostat","on":0,"secs":0.3},
  {"when":"7:burnt","part":"boiler","glow":0.15},
  {"when":"7:burnt","part":"heat","k":0.2},

  {"when":"8","part":"burnt","show":0,"secs":0.3},
  {"when":"8","part":"camera","place":"viewPipe","secs":0.8},
  {"when":"8","part":"thermostat","on":1,"temp":0.76},
  {"when":"8","part":"boiler","glow":0.8},
  {"when":"8","part":"heat","k":0.7},
  {"when":"8:leaves","part":"water","reach":3,"secs":2.8},

  {"when":"9","part":"camera","place":"viewBasket","secs":0.8},
  {"when":"9:hits","part":"basket","spray":1,"secs":0.3},
  {"when":"9:hits","part":"basket","soak":0.2,"secs":2},
  {"when":"9:basket","part":"label","text":"metal filter","place":"leftMid","colour":"dark","until":"10"},

  {"when":"10","part":"camera","place":"viewPuck","secs":0.8},
  {"when":"10:water","part":"basket","soak":0.85,"secs":2.8},
  {"when":"10:fight","part":"pump","force":1},
  {"when":"10:fight","part":"label","text":"9 bar","place":"topRight","colour":"red","until":"11"},

  {"when":"11","part":"basket","soak":1,"secs":1},
  {"when":"11:pulls","part":"basket","extract":1,"secs":1},
  {"when":"11:flavour","part":"label","text":"aroma","place":"leftHigh","colour":"coffee","until":"12"},

  {"when":"12","part":"camera","place":"viewCup","secs":0.9},
  {"when":"12","part":"pump","force":0},
  {"when":"11:pulls","part":"cup","drip":1,"secs":0.4},
  {"when":"11:flavour","part":"cup","level":0.4,"secs":2},

  {"when":"13","part":"timer","show":1,"secs":0.4},
  {"when":"13","part":"timer","turn":0.5,"secs":2.3},
  {"when":"13","part":"cup","level":0.92,"secs":2.3},
  {"when":"13:half","part":"label","text":"30 s","place":"underTimer","colour":"dark","until":"14"},

  {"when":"14","part":"timer","show":0,"secs":0.3},
  {"when":"14","part":"camera","place":"viewAll","secs":0.9},
  {"when":"14:stops","part":"pump","run":0},
  {"when":"14:stops","part":"cup","drip":0},
  {"when":"14:stops","part":"basket","spray":0,"extract":0},
  {"when":"14:stops","part":"water","move":0},
  {"when":"14:stops","part":"label","text":"motor off","place":"topMiddle","colour":"dark","until":"15"},

  {"when":"15","part":"cup","level":0.04,"secs":0.4},
  {"when":"15","part":"pump","run":1},
  {"when":"15","part":"water","move":1},
  {"when":"15","part":"basket","spray":1,"extract":0.6},
  {"when":"15","part":"cup","drip":1},
  {"when":"15:machine","part":"cup","level":0.12,"secs":2.5},
  {"when":"15:hums","part":"machine","hum":1,"secs":0.3},
  {"when":"15:hums","part":"label","text":"bzzz","place":"topMiddle","colour":"red","until":"end"},
  {"when":"15:pours","part":"machine","hum":0.4,"secs":1}
];
