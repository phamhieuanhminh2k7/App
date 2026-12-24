// Each row is one thing that happens. Rows are independent; to change the timing, change "when"/"from"/"to"/"appear".
// WHEN values (used in from, to, when, appear, leave, gone, cross, and inside keys):
//   "6" = the start of narrator line 6; "6.end" = the end of line 6; "6:squeezes" = the moment the word "squeezes" of line 6 begins;
//   "start" = the start of the video; "end" = the end of the video; ["6:squeezes", -0.2] = that moment plus or minus seconds.
// part = who acts. do = what it does. from / to = the row is active between these. appear = when the thing pops in (null = already fully there).
// color = a name in LOOK_SHEET.colors. size = a name in LOOK_SHEET.sizes. place / target = a name in LOOK_SHEET.places. set = a name in LOOK_SHEET.arrow_sets.
// Allowed rows (part / do):
//   fridge / warm_up: the inside air turns warm colour from "from" to "to", cold again from "coolFrom" to "coolTo".
//   food, thermostat, condenser, valve / highlight: the part swells and moves to draw the eye. Any number of rows, only these four parts.
//   food / cool: the soup loses its hot colour between from and to (one row).
//   compressor / stop and compressor / start: "when" it halts and runs again (one row each; flow inside the pipes pauses too).
//   compressor / squeeze: the piston gas turns hot (one row). compressor / press_arrows: two arrows push on it. compressor / crossed_out: a red cross on it.
//   thermostat / signal: yellow dots run down its wire from "from" while the compressor runs. thermostat / needle: "keys" = [[when, angle]], angle -0.9 (cold side) to 0.9 (warm side).
//   valve / turn_cold: the narrow tube turns cold colour between from and to, and back between offFrom and offTo.
//   heat / arrows: looping arrows of "set". heat / arrows_down_pipe: arrows ride down the return pipe. heat / arrows_out: like arrows, only one such row shows at a time (from or to may be left out = no limit).
//   coolant / spray_out: droplets spray into the cold coil; flakes true adds snowflakes.
//   hand / touch_back: a hand comes to feel the warm back coil.
//   sign / no_cold: a snowflake sign that pops at "appear", is crossed at "cross", shrinks between "leave" and "gone".
//   zoom / spray, boil, squeeze, condense, narrow: a round close-up (spray has "frost" true/false; squeeze has "moveFrom","moveTo" for its piston). target = the spot it points to.
//   card / compare_heat: two thermometers, the gas ("hotFrom" to "hotTo", rising from "riseFrom" to "riseTo") and the kitchen ("kitchenLevel", popping at "kitchenAppear").
//   card / inside_temperature: one thermometer, "keys" = [[when, level 0..1]].
//   label / show: "text" (1 to 3 words) at "place", pointing to "target", between from and to.
const TABLE = [
  {"part": "fridge", "do": "warm_up", "from": ["13:stops", 0.6], "to": "14:starts", "coolFrom": ["14:starts", 0.3], "coolTo": ["14:starts", 3]},
  {"part": "food", "do": "highlight", "from": "2", "to": "2.end"},
  {"part": "food", "do": "cool", "from": "2:gives", "to": "2.end"},
  {"part": "compressor", "do": "stop", "when": "13:stops"},
  {"part": "compressor", "do": "start", "when": "14:starts"},
  {"part": "compressor", "do": "squeeze", "from": ["6:squeezes", -0.2], "to": ["6:squeezes", 0.6]},
  {"part": "thermostat", "do": "highlight", "from": "13", "to": "13.end"},
  {"part": "thermostat", "do": "highlight", "from": "14", "to": "14.end"},
  {"part": "thermostat", "do": "signal", "from": "13"},
  {"part": "thermostat", "do": "needle", "keys": [["13", 0.9], ["13:stops", -0.9], ["14", -0.7], ["14:starts", 0.9]]},
  {"part": "condenser", "do": "highlight", "from": "8", "to": "8.end"},
  {"part": "condenser", "do": "highlight", "from": "9", "to": "9.end"},
  {"part": "condenser", "do": "highlight", "from": "15", "to": "15.end"},
  {"part": "valve", "do": "highlight", "from": "10", "to": "10.end"},
  {"part": "valve", "do": "highlight", "from": "11", "to": "11.end"},
  {"part": "valve", "do": "turn_cold", "from": "11:drops", "to": ["11:freezing", 0.5], "offFrom": "12", "offTo": ["12", 0.5]},

  {"part": "heat", "do": "arrows", "set": "from_soup", "from": "2", "to": ["2.end", 0.3], "appear": "2:gives", "color": "heat"},
  {"part": "heat", "do": "arrows_down_pipe", "from": "3", "to": "3.end", "appear": "3:carries", "color": "heat"},
  {"part": "heat", "do": "arrows", "set": "into_coil", "from": "5", "to": "6", "appear": "5:drinks", "color": "heat"},
  {"part": "heat", "do": "arrows_out", "set": "into_room", "to": "2", "appear": "1:moves", "color": "heat"},
  {"part": "heat", "do": "arrows_out", "set": "into_room", "from": "8", "to": "10", "appear": "8:heat", "color": "heat"},
  {"part": "heat", "do": "arrows_out", "set": "into_room", "from": "12", "to": "13:stops", "appear": null, "color": "heat"},
  {"part": "heat", "do": "arrows_out", "set": "into_room", "from": "14:starts", "appear": "14:starts", "color": "heat"},
  {"part": "heat", "do": "arrows", "set": "carried", "from": "12", "to": "13", "appear": "12:carrying", "color": "heat"},
  {"part": "heat", "do": "arrows", "set": "from_pump", "from": "6", "to": "8.end", "appear": "6", "color": "heat"},

  {"part": "coolant", "do": "spray_out", "from": "4", "to": "5", "appear": "4:spray", "flakes": false, "color": "cold", "place": "spray_mouth"},
  {"part": "coolant", "do": "spray_out", "from": "11", "to": "12", "appear": "11:freezing", "flakes": true, "color": "cold", "place": "spray_mouth"},
  {"part": "compressor", "do": "press_arrows", "from": "6", "to": "7", "appear": "6:squeezes", "color": "ink"},
  {"part": "compressor", "do": "crossed_out", "from": "13:stops", "to": "14:starts", "appear": "13:stops"},
  {"part": "hand", "do": "touch_back", "from": "15", "to": ["end", 1], "appear": "15:back"},

  {"part": "sign", "do": "no_cold", "to": "2", "appear": "1:make", "cross": "1:not", "leave": ["1:moves", -0.2], "gone": ["1:moves", 0.2], "place": "sign"},

  {"part": "zoom", "do": "spray", "from": "4", "to": "5", "place": "zoom_spray", "size": "lens_spray", "target": "at_coil_inlet", "frost": false},
  {"part": "zoom", "do": "boil", "from": "5", "to": "6", "place": "zoom_boil", "size": "lens_boil", "target": "at_coil_bottom"},
  {"part": "zoom", "do": "squeeze", "from": "6", "to": "7", "place": "zoom_squeeze", "size": "lens_squeeze", "target": "at_compressor_top", "moveFrom": ["6:squeezes", -0.1], "moveTo": ["6:squeezes", 1.6]},
  {"part": "zoom", "do": "condense", "from": "9", "to": "10", "place": "zoom_condense", "size": "lens_condense", "target": "at_condenser"},
  {"part": "zoom", "do": "narrow", "from": "10", "to": "11", "place": "zoom_narrow", "size": "lens_narrow", "target": "at_valve_coil"},
  {"part": "zoom", "do": "spray", "from": "11", "to": "12", "place": "zoom_frost", "size": "lens_frost", "target": "at_coil_inlet", "frost": true},

  {"part": "card", "do": "compare_heat", "from": "7", "to": "8", "appear": ["7", 0.1], "place": "compare_card", "riseFrom": ["7:hot", -0.2], "riseTo": ["7:hot", 0.9], "hotFrom": 0.2, "hotTo": 0.95, "kitchenAppear": "7:kitchen", "kitchenLevel": 0.4},
  {"part": "card", "do": "inside_temperature", "from": "13", "to": "15", "place": "level_card", "keys": [["13", 0.6], ["13:stops", 0.2], ["14", 0.22], ["14:starts", 0.75], ["15", 0.5]]},

  {"part": "label", "do": "show", "text": "coolant", "target": "tag_coolant_on", "place": "tag_coolant", "from": "3:pipes", "to": "3.end"},
  {"part": "label", "do": "show", "text": "evaporator", "target": "tag_evaporator_on", "place": "tag_evaporator", "from": "4:coil", "to": "5"},
  {"part": "label", "do": "show", "text": "high pressure", "target": "tag_pressure_on", "place": "tag_pressure", "from": "6:squeezes", "to": "7"},
  {"part": "label", "do": "show", "text": "condenser", "target": "tag_condenser_on", "place": "tag_condenser", "from": "8:coil", "to": "9"},
  {"part": "label", "do": "show", "text": "valve", "target": "tag_valve_on", "place": "tag_valve", "from": "10:narrow", "to": "11"},
  {"part": "label", "do": "show", "text": "thermostat", "target": "tag_thermostat_on", "place": "tag_thermostat", "from": ["12:round", 0.4], "to": "12:carrying"},
  {"part": "label", "do": "show", "text": "compressor", "target": "tag_compressor_on", "place": "tag_compressor", "from": ["12:carrying", 0.1], "to": "13"}
];
