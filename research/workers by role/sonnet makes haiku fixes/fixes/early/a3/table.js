// Each row is one change. A change lasts until a later row changes the same thing.
// "when": "6" = the start of line 6 of the narrator. "6:squeezes" = the moment that word is said in line 6.
// "part" and "do", with the other columns each one uses:
//   camera     do "look"  : place = a name in LOOK cameras (full, soup, coldCoil, pump, hotPipe, backCoil, backLow, thinTube, inlet). Use a plain line number for "when".
//   compressor do "run" or "stop" : the machine and the flow move or stand still. The thermostat switch follows.
//   compressor do "squeeze" : state 1 = show big arrows pushing the gas, 0 = no arrows.
//   valve      do "spray" : state 0 = quiet thin tube, 1 = the tube turns cold blue, swells and squirts a freezing spray into the cold coil (any number between).
//   inside     do "temp"  : state 0 = warm inside, 1 = cold inside (any number between).
//   food       do "warm"  : state 0 = no steam, 1 = much steam. size = 1 is normal. color = a LOOK colour name for the soup.
//   heat       do "on" or "off" : place = a name in LOOK heatSets (soup, intoCoil, outBack, pumpWarm). color = colour name. size = 1 is normal.
//   compare    do "on" or "off" : two thermometers (hot pipe and room). state = how full the room one is, 0..1. place = a LOOK place.
//   label      do "show"  : text = 1 to 3 words. place = LOOK place of the words (on screen). pin = LOOK place of the thing (in the drawing). It stays until its line ends.
const TABLE = [
  { "when": "1", "part": "camera", "do": "look", "place": "full" },
  { "when": "1", "part": "compressor", "do": "run" },
  { "when": "1", "part": "inside", "do": "temp", "state": 0.5 },
  { "when": "1", "part": "food", "do": "warm", "state": 0.8, "size": 1, "color": "soup" },
  { "when": "1", "part": "heat", "do": "on", "place": "outBack", "color": "heat", "size": 1 },

  { "when": "2", "part": "camera", "do": "look", "place": "soup" },
  { "when": "2", "part": "food", "do": "warm", "state": 1, "size": 1.05, "color": "soup" },
  { "when": "2", "part": "inside", "do": "temp", "state": 0.1 },
  { "when": "2:heat", "part": "heat", "do": "on", "place": "soup", "color": "heat", "size": 1.1 },

  { "when": "3", "part": "camera", "do": "look", "place": "full" },
  { "when": "3:coolant", "part": "label", "do": "show", "text": "refrigerant", "place": "labelRefrigerant", "pin": "pinRefrigerant" },

  { "when": "4", "part": "camera", "do": "look", "place": "coldCoil" },
  { "when": "4", "part": "heat", "do": "off", "place": "soup" },
  { "when": "4:coil", "part": "label", "do": "show", "text": "evaporator", "place": "labelEvaporator", "pin": "pinEvaporator" },
  { "when": "4:freezing", "part": "valve", "do": "spray", "state": 1 },

  { "when": "5", "part": "camera", "do": "look", "place": "coldCoil" },
  { "when": "5:heat", "part": "heat", "do": "on", "place": "intoCoil", "color": "heat", "size": 1.1 },
  { "when": "5", "part": "food", "do": "warm", "state": 0.5, "size": 1, "color": "soup" },
  { "when": "5:boils", "part": "inside", "do": "temp", "state": 0.6 },

  { "when": "6", "part": "camera", "do": "look", "place": "pump" },
  { "when": "6", "part": "heat", "do": "off", "place": "intoCoil" },
  { "when": "6", "part": "valve", "do": "spray", "state": 0 },
  { "when": "6:squeezes", "part": "compressor", "do": "squeeze", "state": 1 },
  { "when": "6:humming", "part": "label", "do": "show", "text": "motor pump", "place": "labelPump", "pin": "pinPump" },

  { "when": "7", "part": "camera", "do": "look", "place": "hotPipe" },
  { "when": "7:hot", "part": "heat", "do": "on", "place": "pumpWarm", "color": "hot", "size": 1 },
  { "when": "7:hot", "part": "compare", "do": "on", "state": 0.35, "place": "compare" },
  { "when": "7:Squeezed", "part": "label", "do": "show", "text": "high pressure", "place": "labelPressure", "pin": "pinPressure" },

  { "when": "8", "part": "camera", "do": "look", "place": "backCoil" },
  { "when": "8", "part": "compare", "do": "off" },
  { "when": "8", "part": "compressor", "do": "squeeze", "state": 0 },
  { "when": "8", "part": "heat", "do": "off", "place": "pumpWarm" },
  { "when": "8", "part": "heat", "do": "off", "place": "outBack" },
  { "when": "8:black", "part": "label", "do": "show", "text": "condenser", "place": "labelCondenser", "pin": "pinCondenser" },
  { "when": "8:leaks", "part": "heat", "do": "on", "place": "outBack", "color": "heat", "size": 1.2 },

  { "when": "9", "part": "camera", "do": "look", "place": "backLow" },

  { "when": "10", "part": "camera", "do": "look", "place": "thinTube" },
  { "when": "10:narrow", "part": "label", "do": "show", "text": "capillary", "place": "labelCapillary", "pin": "pinCapillary" },

  { "when": "11", "part": "camera", "do": "look", "place": "inlet" },
  { "when": "11", "part": "valve", "do": "spray", "state": 0.45 },
  { "when": "11:drops", "part": "label", "do": "show", "text": "expansion", "place": "labelExpansion", "pin": "pinExpansion" },
  { "when": "11:drops", "part": "valve", "do": "spray", "state": 1 },

  { "when": "12", "part": "camera", "do": "look", "place": "full" },
  { "when": "12", "part": "valve", "do": "spray", "state": 0 },
  { "when": "12", "part": "heat", "do": "on", "place": "intoCoil", "color": "heat", "size": 1 },

  { "when": "13", "part": "camera", "do": "look", "place": "full" },
  { "when": "13", "part": "inside", "do": "temp", "state": 1 },
  { "when": "13", "part": "food", "do": "warm", "state": 0, "size": 1, "color": "soup" },
  { "when": "13:stops", "part": "compressor", "do": "stop" },
  { "when": "13:stops", "part": "heat", "do": "off", "place": "intoCoil" },
  { "when": "13:stops", "part": "heat", "do": "off", "place": "outBack" },
  { "when": "13:stops", "part": "label", "do": "show", "text": "OFF", "place": "labelSwitch", "pin": "pinSwitch" },

  { "when": "14", "part": "inside", "do": "temp", "state": 0.2 },
  { "when": "14:starts", "part": "compressor", "do": "run" },
  { "when": "14:starts", "part": "heat", "do": "on", "place": "outBack", "color": "heat", "size": 1 },
  { "when": "14:starts", "part": "label", "do": "show", "text": "ON", "place": "labelSwitch", "pin": "pinSwitch" },

  { "when": "15", "part": "camera", "do": "look", "place": "full" },
  { "when": "15", "part": "inside", "do": "temp", "state": 0.5 },
  { "when": "15", "part": "food", "do": "warm", "state": 0.8, "size": 1, "color": "soup" },
  { "when": "15:warm", "part": "heat", "do": "on", "place": "outBack", "color": "heat", "size": 1.25 }
];
