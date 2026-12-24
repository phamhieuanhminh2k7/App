const LOOK_SHEET = {
  "colors": {
    "wallTop": "#f6ead2", "wallBottom": "#ead7b4", "floor": "#b98a5e",
    "fridge": "#e9eef2", "fridgeEdge": "#8d9aa6", "inside": "#d8effb", "insideWarm": "#f3ead9", "bay": "#59636e", "shelf": "#8fa9bb",
    "pipeEdge": "#2d3640", "condenser": "#15181c", "spray": "#3aa6ee", "coldGas": "#9fd4f7", "hotGas": "#e8432a", "warmLiquid": "#ef7b32", "coldLiquid": "#1d66cf",
    "heat": "#ff8a1f", "cold": "#2f86e0", "hot": "#e8502c",
    "bowl": "#f7f3ea", "soup": "#e85a24", "soupCool": "#d99a4e",
    "compressor": "#343c46", "compressorTop": "#4b5663", "window": "#eaf6ff", "piston": "#aab4bf",
    "thermostat": "#ffffff", "lampOn": "#3fbf5a", "lampOff": "#9aa0a6", "needle": "#d93a2b",
    "skin": "#f0b98d", "sleeve": "#4a7fc4", "card": "#ffffff", "ink": "#22303c", "mark": "#d93a2b", "flake": "#2f86e0"
  },
  "sizes": { "pipe": 30, "pipeInner": 17, "tube": 17, "tubeInner": 7, "dot": 8, "heatLine": 14, "label": 56, "sign": 76, "flake": 24 },
  "views": {
    "whole": { "focus": [540, 960], "at": [540, 960], "zoom": 1 },
    "inside": { "focus": [340, 720], "at": [540, 820], "zoom": 1.55 },
    "coil": { "focus": [500, 540], "at": [540, 820], "zoom": 1.8 },
    "pump": { "focus": [520, 1180], "at": [540, 850], "zoom": 2.1 },
    "hotpipe": { "focus": [640, 1100], "at": [540, 850], "zoom": 1.7 },
    "back": { "focus": [840, 640], "at": [540, 820], "zoom": 2 },
    "narrow": { "focus": [800, 1000], "at": [540, 850], "zoom": 2.2 }
  },
  "places": {
    "food": [250, 930], "thermostat": [175, 500], "compressor": [520, 1220], "shelfY": 1000,
    "evaporator": [[600, 400], [300, 400], [300, 485], [600, 485], [600, 570], [300, 570], [300, 655], [600, 655]],
    "suction": [[600, 655], [630, 655], [630, 1100], [485, 1100], [485, 1150]],
    "discharge": [[660, 1210], [730, 1210], [730, 400], [770, 400]],
    "condenser": [[770, 400], [910, 400], [910, 480], [770, 480], [770, 560], [910, 560], [910, 640], [770, 640], [770, 720], [910, 720], [910, 800], [770, 800], [770, 880], [910, 880]],
    "liquid": [[910, 880], [910, 1000], [900, 1040]],
    "valveStart": [900, 1040], "valveEnd": [780, 1040],
    "feed": [[780, 1040], [675, 1040], [675, 400], [600, 400]],
    "wire": [[175, 610], [175, 690], [62, 690], [62, 1200], [375, 1200]],
    "coolantPoint": [730, 600], "evaporatorPoint": [350, 655], "outletPoint": [660, 1210], "condenserPoint": [770, 560], "valvePoint": [840, 1040], "feedPoint": [720, 1040],
    "labelTopRight": [830, 300], "labelUnderCoil": [330, 1215], "labelAbovePump": [720, 520], "labelLeftBack": [210, 520], "labelAboveTube": [760, 620], "labelAboveFeed": [300, 620], "signBay": [225, 1270],
    "flakeSign": [200, 160], "gauge": [540, 420], "cardMiddle": [285, 565], "thermoRoom": [185, 680], "thermoPipe": [385, 680], "hand": [985, 640]
  },
  "heatSets": {
    "move": [[[380, 180], [920, 180]]],
    "soup": [[[170, 820], [170, 690]], [[260, 810], [280, 650]], [[345, 820], [420, 700]]],
    "intoCoil": [[[190, 640], [300, 590]], [[420, 800], [420, 680]], [[540, 800], [520, 680]], [[210, 370], [295, 420]]],
    "outBack": [[[930, 420], [1055, 385]], [[930, 530], [1060, 515]], [[930, 640], [1060, 640]], [[930, 750], [1060, 765]], [[930, 860], [1055, 895]]]
  }
};
