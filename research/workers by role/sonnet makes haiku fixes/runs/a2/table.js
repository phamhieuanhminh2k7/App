// One row per narrator line, in order. All places, colours and sizes are names from LOOK_SHEET.
// when: the line number as text ("1".."15"); the row's picture lasts for that line.
// Inner "when": "LINE:word" (the moment that word is said) or "LINE" (start of the line).
// view: camera: "whole", "inside", "coil", "pump", "hotpipe", "back", "narrow".
// compressor: state "run" (hums, flow moves), "stop" (flow freezes, from "when" on), "squeeze" (opens to show the piston pressing, from "when"); mood: a face ("happy","calm","sleepy","proud") or "" for none. "stop" and "run" stay until changed.
// food: "warm" or "cool". thermostat: needle goes from "from" to "to" (0 cold .. 1 warm) starting at "when".
// evaporator: "frost", "spray" (spray bursts in at "when"), "boil" (bubbles of gas from "when").
// condenser: state "liquefy" (from "when", liquid fills the black coil from the bottom up). Leave out for the usual look.
// valve: state "chill" (from "when", the narrow tube turns cold blue from its outlet end and frost appears). Leave out for the usual look.
// heat: list of {set, when}; set: "move", "soup", "intoCoil", "outBack", "ride" (heat carried inside the pipes).
// extras: list of {what, when, place}; what: "noCold" (crossed snowflake), "ring" (circle round a place, size = radius), "thermos" (room and pipe thermometers, words = their two names, levels = their heights 0..1), "gauge" (pressure needle falls), "hand" (touches the back).
// labels: list of {text, when, on (thing pointed at: a place name), place (where the word stands)}. 1 to 3 words.
// signs: list of {text, when, place, color}. leave: {view, before} = travel to that view, this many seconds before the video ends.
const TABLE = [
  { "when": "1", "view": "whole", "compressor": { "state": "run", "mood": "happy" }, "food": "warm", "thermostat": { "from": 0.5, "to": 0.5, "when": "1" }, "heat": [{ "set": "move", "when": "1:moves" }, { "set": "outBack", "when": "1:heat" }], "extras": [{ "what": "noCold", "when": "1:not", "place": "flakeSign" }] },
  { "when": "2", "view": "inside", "food": "warm", "heat": [{ "set": "soup", "when": "2:gives" }] },
  { "when": "3", "view": "whole", "compressor": { "state": "run", "mood": "calm" }, "food": "warm", "heat": [{ "set": "soup", "when": "3" }, { "set": "ride", "when": "3:carries" }], "labels": [{ "text": "refrigerant", "when": "3:coolant", "on": "coolantPoint", "place": "labelTopRight" }] },
  { "when": "4", "view": "coil", "food": "warm", "evaporator": { "state": "spray", "when": "4:enters" }, "labels": [{ "text": "evaporator", "when": "4:coil", "on": "evaporatorPoint", "place": "labelUnderCoil" }] },
  { "when": "5", "view": "coil", "food": "warm", "evaporator": { "state": "boil", "when": "5:boils" }, "heat": [{ "set": "intoCoil", "when": "5:drinks" }] },
  { "when": "6", "view": "pump", "compressor": { "state": "squeeze", "when": "6:squeezes", "mood": "" }, "labels": [{ "text": "high pressure", "when": "6:hard", "on": "outletPoint", "place": "labelAbovePump" }] },
  { "when": "7", "view": "hotpipe", "compressor": { "state": "squeeze", "when": "7", "mood": "" }, "heat": [{ "set": "ride", "when": "7:hot" }], "extras": [{ "what": "thermos", "when": "7:hot", "place": "cardMiddle", "words": ["room", "pipe"], "levels": [0.35, 0.92] }] },
  { "when": "8", "view": "back", "heat": [{ "set": "outBack", "when": "8:leaks" }], "labels": [{ "text": "condenser", "when": "8:coil", "on": "condenserPoint", "place": "labelLeftBack" }] },
  { "when": "9", "view": "back", "condenser": { "state": "liquefy", "when": "9" }, "heat": [{ "set": "outBack", "when": "9" }] },
  { "when": "10", "view": "narrow", "extras": [{ "what": "ring", "when": "10:narrow", "place": "valvePoint", "size": 90 }], "labels": [{ "text": "capillary", "when": "10:narrow", "on": "valvePoint", "place": "labelAboveTube" }] },
  { "when": "11", "view": "narrow", "valve": { "state": "chill", "when": "11:drops" }, "extras": [{ "what": "gauge", "when": "11:drops", "place": "gauge" }], "labels": [{ "text": "low pressure", "when": "11:drops", "on": "feedPoint", "place": "labelAboveFeed" }] },
  { "when": "12", "view": "whole", "compressor": { "state": "run", "mood": "happy" }, "food": "cool", "heat": [{ "set": "intoCoil", "when": "12" }, { "set": "ride", "when": "12:carrying" }, { "set": "outBack", "when": "12:outside" }] },
  { "when": "13", "view": "whole", "compressor": { "state": "stop", "when": "13:stops", "mood": "sleepy" }, "food": "cool", "thermostat": { "from": 0.6, "to": 0.12, "when": "13:cold" }, "extras": [{ "what": "ring", "when": "13:thermostat", "place": "thermostat", "size": 130 }], "signs": [{ "text": "OFF", "when": "13:stops", "place": "signBay", "color": "lampOff" }] },
  { "when": "14", "view": "whole", "compressor": { "state": "run", "when": "14:starts", "mood": "happy" }, "food": "cool", "thermostat": { "from": 0.12, "to": 0.85, "when": "14:warms" }, "heat": [{ "set": "outBack", "when": "14:starts" }], "extras": [{ "what": "ring", "when": "14:thermostat", "place": "thermostat", "size": 130 }], "signs": [{ "text": "ON", "when": "14:starts", "place": "signBay", "color": "lampOn" }] },
  { "when": "15", "view": "back", "heat": [{ "set": "outBack", "when": "15" }], "extras": [{ "what": "hand", "when": "15:back", "place": "hand" }], "leave": { "view": "whole", "before": 0.9 } }
];
