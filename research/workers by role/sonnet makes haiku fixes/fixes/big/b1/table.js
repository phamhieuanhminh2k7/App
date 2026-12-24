// Each row is one thing that happens. "part" = which part, "do" = what it does.
// WHEN (every time value): "6" = start of narrator line 6; "6.end" = end of line 6; "6:squeezes" = the moment that word begins in line 6;
//   "start" = second zero; "end" = end of the video; [WHEN, n] = n seconds after WHEN (negative = before).
// "in": [WHEN a, WHEN b] the effect grows from nothing to full between a and b. "out": [WHEN a, WHEN b] it fades away between a and b (leave out = stays).
// "dim": [a, b] with "dimBy": 0..1 = the effect loses that share between a and b.
// "spans": [[from, to], ...] the times in which it happens. "amount": how much a part grows while it pulses (0.06 = 6 %).
// "color": a colour name from LOOK_SHEET.colors. "place"/"point"/"text": a place name from LOOK_SHEET.places. "size": a size name from LOOK_SHEET.sizes.
// do "scene": the whole picture runs from line "from" to line "to" (line numbers).
// do "stop": the machine rests from "from" to "to": coolant stands still, compressor does not shake, thermostat lamp is red.
// do "swell": the part pulses in size during "spans".
// do "warm" (food): bowl and soup turn to their warm colours, grow by "grow", steam rises higher.
// do "frost" (evaporator): icy colour, thicker tube, snowflakes. do "glow" (condenser): hot colour, thicker tube; several glow rows: the strongest counts.
// do "liquid" (condenser): drops collect at the bottom. do "jet" (valve): warm colour, thicker. do "chill" (valve): icy colour, thicker, snowflakes.
// do "spray" (coolant): cold spray in the coil from "from" to "to", popping up at "popAt".
// do "needle" (thermostat): "keys" = [[WHEN, temperature 0..1], ...]; above 0.45 it shows hot, below cold.
// do "heat": heat arrows from "from" to "to" (to = null: until the end), fading in over "fadeIn" s and out over "fadeOut" s.
//   "streams": which arrow groups: "start" (out of the fridge at the start), "soup" (up from the soup), "drink" (into the cold coil), "back" (off the black coil), "inner" (into the cold coil while cycling).
// do "noCold": a snowflake pops at "popAt", is crossed out during "cross", leaves during "out"; only before "until".
// do "zoomSqueeze": round close-up of the piston; pops at "popAt", leaves during "out", piston pushes during "press", gas turns hot during "warm".
// do "zoomNarrow": round close-up of the narrow tube; pops at "popAt", leaves during "out", liquid squirts through during "squirt".
// do "label": a "word" shown from "from" until "to", written at "text", pointing to "point".
// do "card": hot gas against the kitchen; pops at "popAt", leaves during "out"; "gasRise" and "houseRise" = when the two thermometers climb to "gasLevel" [from, to] and "houseLevel" (0..1).
const TABLE = [
  { "part": "video", "do": "scene", "from": 1, "to": 15 },
  { "part": "compressor", "do": "stop", "from": "13:stops", "to": "14:starts" },
  { "part": "compressor", "do": "swell", "spans": [["start", "end"]], "amount": 0.08 },

  { "part": "food", "do": "warm", "in": [["2:warm", -0.3], ["2:warm", 0.3]], "out": ["2.end", ["2.end", 0.5]], "grow": 0.16, "color": "bowlWarm" },
  { "part": "food", "do": "swell", "spans": [["2", "2.end"]], "amount": 0.06 },

  { "part": "evaporator", "do": "frost", "in": [["4:cold", -0.2], ["4:spray", 0.3]], "out": ["6", ["6", 0.8]], "color": "evapIcy" },
  { "part": "evaporator", "do": "swell", "spans": [["4", "4.end"]], "amount": 0.07 },

  { "part": "condenser", "do": "glow", "in": ["8", ["8:leaks", 0.4]], "dim": ["9:turns", "9.end"], "dimBy": 0.6, "out": ["10", ["10", 0.6]] },
  { "part": "condenser", "do": "glow", "in": ["15", "15:warm"] },
  { "part": "condenser", "do": "swell", "spans": [["8", "8.end"], ["9", "9.end"], ["15", "end"]], "amount": 0.06 },
  { "part": "condenser", "do": "liquid", "in": [["9:turns", -0.4], "9.end"], "out": ["10", ["10", 0.6]], "color": "warmLiquid" },

  { "part": "valve", "do": "jet", "in": [["10:squirts", -0.3], ["10:squirts", 0.2]], "out": ["11", ["11", 0.5]], "color": "warmLiquid" },
  { "part": "valve", "do": "chill", "in": ["11:drops", ["11:freezing", 0.3]], "out": ["12", ["12", 0.8]], "color": "valveIcy" },
  { "part": "valve", "do": "swell", "spans": [["10", "10.end"], ["11", "11.end"]], "amount": 0.12 },

  { "part": "coolant", "do": "spray", "from": "4", "to": "6", "popAt": "4:spray", "color": "cold" },
  { "part": "coolant", "do": "spray", "from": "11", "to": "12", "popAt": "11:freezing", "color": "cold" },

  { "part": "thermostat", "do": "needle", "keys": [["start", 0.7], ["12", 0.7], ["13:cold", 0.2], ["14", 0.2], ["14:starts", 0.8]] },

  { "part": "heat", "do": "heat", "streams": ["start"], "from": "1:heat", "to": "2", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat" },
  { "part": "heat", "do": "heat", "streams": ["soup"], "from": ["2:heat", -0.5], "to": "4", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat" },
  { "part": "heat", "do": "heat", "streams": ["drink"], "from": "5:drinks", "to": "6", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat" },
  { "part": "heat", "do": "heat", "streams": ["back"], "from": "8:leaks", "to": "10", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat" },
  { "part": "heat", "do": "heat", "streams": ["back", "inner"], "from": ["12", 0.4], "to": "13:stops", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat" },
  { "part": "heat", "do": "heat", "streams": ["back", "inner"], "from": "14:starts", "to": "15", "fadeIn": 0.4, "fadeOut": 0.3, "color": "heat" },
  { "part": "heat", "do": "heat", "streams": ["back"], "from": "15", "to": null, "fadeIn": 0.5, "fadeOut": 0, "color": "heat" },

  { "part": "sign", "do": "noCold", "until": "2", "popAt": "1:make", "out": ["1:moves", ["1:moves", 0.3]], "cross": ["1:cold", ["1:cold", 0.4]], "place": "noCold" },

  { "part": "compressor", "do": "zoomSqueeze", "popAt": ["6", 0.2], "out": [["7:hot", -0.3], "7:hot"], "press": ["6:squeezes", ["6:squeezes", 1.1]], "warm": ["7", "7:hot"], "place": "squeezeLens", "point": "squeezeTarget", "size": "squeezeLens" },
  { "part": "valve", "do": "zoomNarrow", "popAt": ["10", 0.2], "out": [["11", -0.3], "11"], "squirt": [["10:squirts", -0.3], "10:squirts"], "place": "narrowLens", "point": "narrowTarget", "size": "narrowLens" },

  { "part": "compressor", "do": "label", "word": "compressor", "point": "onCompressor", "text": "textLow", "from": "3:carries", "to": ["4", -0.2] },
  { "part": "evaporator", "do": "label", "word": "cold coil", "point": "onColdCoil", "text": "textTopLeft", "from": ["5", 0.6], "to": ["6", -0.3] },
  { "part": "condenser", "do": "label", "word": "hot coil", "point": "onHotCoil", "text": "textTopRight", "from": ["9", 0.6], "to": ["10", -0.3] },
  { "part": "valve", "do": "label", "word": "capillary", "point": "onCapillary", "text": "textLow", "from": "10:squirts", "to": ["11", -0.3] },
  { "part": "coolant", "do": "label", "word": "coolant", "point": "onCoolant", "text": "textLow", "from": ["12", 0.5], "to": "12:carrying" },
  { "part": "thermostat", "do": "label", "word": "thermostat", "point": "onThermostat", "text": "textLow", "from": "12:carrying", "to": ["13", -0.3] },
  { "part": "compressor", "do": "label", "word": "resting", "point": "onMotor", "text": "textLow", "from": ["13:stops", 0.2], "to": "14" },
  { "part": "compressor", "do": "label", "word": "running", "point": "onMotor", "text": "textLow", "from": "14:starts", "to": ["15", -0.2] },

  { "part": "sign", "do": "card", "popAt": "7:hot", "out": [["8", -0.4], ["8", -0.1]], "gasRise": ["7:hot", ["7:hotter", 0.6]], "gasLevel": [0.35, 0.95], "houseRise": [["7:kitchen", -0.6], "7:kitchen"], "houseLevel": 0.38, "place": "card" }
];
