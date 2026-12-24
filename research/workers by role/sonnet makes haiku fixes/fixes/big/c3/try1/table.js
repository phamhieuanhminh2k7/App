const TABLE = {
  "rows": [
    { "part": "backdrop", "from": "start", "to": "end" },
    { "part": "machine", "from": "start", "to": "end" },
    { "part": "tank", "from": "start", "to": "end", "state": { "level": 0.8 }, "changes": [
      { "at": "2", "state": { "level": 0.2 }, "over": 0.4 },
      { "at": "2:water", "state": { "level": 0.86 }, "over": 1.8 },
      { "at": "3:pulls", "state": { "level": 0.55 }, "over": 8 },
      { "at": "14", "state": { "level": 0.8 }, "over": 3 }
    ] },
    { "part": "water", "from": "start", "to": "end", "state": { "a": 1, "b": 1, "c": 1, "drip": 1, "flow": 1 }, "changes": [
      { "at": "2", "state": { "a": 0, "b": 0, "c": 0, "drip": 0, "flow": 0 }, "over": 0.4 },
      { "at": "3:pulls", "state": { "a": 1, "flow": 1 }, "over": 0.9 },
      { "at": "3:squeezes", "state": { "b": 1 }, "over": 1.3 },
      { "at": "8:rushes", "state": { "c": 1 }, "over": 1.2 },
      { "at": "11:pulls", "state": { "drip": 0.4 }, "over": 1 },
      { "at": "12", "state": { "drip": 1 }, "over": 0.6 },
      { "at": "14:stops", "state": { "flow": 0, "drip": 0 }, "over": 0.7 },
      { "at": "15", "state": { "flow": 1, "drip": 1 }, "over": 0.6 }
    ] },
    { "part": "boiler", "from": "start", "to": "end", "state": { "fill": 1, "hot": 1 }, "changes": [
      { "at": "2", "state": { "fill": 0, "hot": 0 }, "over": 0.4 },
      { "at": "4:shoves", "state": { "fill": 1 }, "over": 2.4 },
      { "at": "5:water", "state": { "hot": 1 }, "over": 2 }
    ] },
    { "part": "heat", "from": "start", "to": "end", "state": { "glow": 1 }, "changes": [
      { "at": "2", "state": { "glow": 0 }, "over": 0.4 },
      { "at": "5:glows", "state": { "glow": 1 }, "over": 0.6 },
      { "at": "6:off", "state": { "glow": 0 }, "over": 0.3 },
      { "at": "6:on", "state": { "glow": 1 }, "over": 0.3 },
      { "at": "7:hot", "state": { "glow": 0 }, "over": 0.4 },
      { "at": "8", "state": { "glow": 1 }, "over": 0.4 }
    ] },
    { "part": "thermostat", "from": "start", "to": "end", "place": "thermoAt", "state": { "temp": 0.6, "on": 1 }, "changes": [
      { "at": "2", "state": { "temp": 0.1, "on": 0 }, "over": 0.4 },
      { "at": "5:glows", "state": { "temp": 0.6, "on": 1 }, "over": 2 },
      { "at": "6:off", "state": { "on": 0, "temp": 0.5 }, "over": 0.3 },
      { "at": "6:on", "state": { "on": 1, "temp": 0.65 }, "over": 0.3 },
      { "at": "7:hot", "state": { "temp": 0.9, "on": 0 }, "over": 0.5 },
      { "at": "8", "state": { "temp": 0.6, "on": 1 }, "over": 0.6 }
    ] },
    { "part": "pump", "from": "start", "to": "end", "place": "pumpPoint", "size": 1.4, "color": "case", "state": { "on": 1 }, "changes": [
      { "at": "2", "state": { "on": 0 }, "over": 0.4 },
      { "at": "3:pump", "state": { "on": 1 }, "over": 0.3 },
      { "at": "14:stops", "state": { "on": 0 }, "over": 0.5 },
      { "at": "15:hums", "state": { "on": 1 }, "over": 0.3 }
    ] },
    { "part": "basket", "from": "start", "to": "end", "state": { "spray": 1 }, "changes": [
      { "at": "2", "state": { "spray": 0 }, "over": 0.4 },
      { "at": "9:hits", "state": { "spray": 1 }, "over": 0.3 },
      { "at": "14:stops", "state": { "spray": 0 }, "over": 0.5 },
      { "at": "15", "state": { "spray": 1 }, "over": 0.5 }
    ] },
    { "part": "cup", "from": "start", "to": "end", "place": "cupAt", "state": { "fill": 0.45 }, "changes": [
      { "at": "2", "state": { "fill": 0 }, "over": 0.4 },
      { "at": "12:falls", "state": { "fill": 0.45 }, "over": 3 },
      { "at": "13", "state": { "fill": 1 }, "over": 2.6 },
      { "at": "14.end", "state": { "fill": 0.2 }, "over": 0.4 },
      { "at": "15", "state": { "fill": 0.45 }, "over": 3.5 }
    ] },
    { "part": "dial", "as": "thermostat", "from": "6", "to": "7.end", "place": "lens", "state": { "temp": 0.55, "on": 1 }, "changes": [
      { "at": "6:off", "state": { "on": 0, "temp": 0.45 }, "over": 0.4 },
      { "at": "6:on", "state": { "on": 1, "temp": 0.65 }, "over": 0.4 },
      { "at": "7:hot", "state": { "temp": 0.95, "on": 0 }, "over": 0.6 }
    ], "lens": { "target": "thermoAt", "r": 235 } },
    { "part": "puck", "as": "basket", "from": "10", "to": "11.end", "place": "lens", "state": { "through": 0, "oils": 0 }, "changes": [
      { "at": "10:water", "state": { "through": 1 }, "over": 2.2 },
      { "at": "11:pulls", "state": { "oils": 1 }, "over": 0.8 }
    ], "lens": { "target": "basketAt", "r": 235 } },
    { "part": "timer", "from": "13", "to": "13.end", "place": "lens", "lens": { "target": "cupAt", "r": 200 } },
    { "word": "ESPRESSO", "from": "start", "to": "1.end", "place": "title" },
    { "label": "reservoir", "from": "2", "to": "2.end", "place": "lReservoir", "point": "tankPoint" },
    { "label": "pump", "from": "4", "to": "4.end", "place": "lPump", "point": "pumpPoint" },
    { "label": "boiler", "from": "5", "to": "5.end", "place": "lBoiler", "point": "boilerPoint" },
    { "label": "thermostat", "from": "7", "to": "7.end", "place": "lThermo", "point": "thermoPoint" },
    { "label": "portafilter", "from": "9", "to": "9.end", "place": "lPorta", "point": "portaPoint" },
    { "label": "9 bar", "from": "10:packed", "to": "10.end", "place": "lBar", "point": "barPoint" },
    { "label": "crema", "from": "12", "to": "12.end", "place": "lCrema", "point": "cremaPoint" },
    { "label": "30 seconds", "from": "13", "to": "13.end", "place": "lTime", "point": "timePoint" },
    { "label": "bzzz", "from": "15:hums", "to": "15.end", "place": "lPump", "point": "pumpPoint" }
  ]
}
