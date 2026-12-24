const LOOK_SHEET = {
  "colors": {
    "ink": "#2b2f3a", "hot": "#f0502e", "cold": "#2f8fe8", "heat": "#ff8a1e", "white": "#ffffff", "plate": "#fff",
    "wallTop": "#f6e7cf", "wallBottom": "#f1dcbc", "floor": "#b98a62",
    "metal": "#8b95a5", "fridgeBody": "#dfe6ee", "insideTop": "#cfeaff", "insideBottom": "#eef8ff", "shelf": "#9fb6c9",
    "bowl": "#e8604c", "bowlWarm": "#ff3b1f", "soup": "#f2a23c", "soupWarm": "#ffc04a", "pea": "#6cab4a", "corn": "#f6d36b", "steam": "#f08a5a",
    "suctionPipe": "#d5e6f5", "dischargePipe": "#f6d3c4", "liquidPipe": "#f7ddc4", "backPipe": "#cfe4fa",
    "evapEdge": "#1f62ab", "evapFill": "#bfe0ff", "evapIcy": "#5fb4ff",
    "rail": "#555b66", "condEdge": "#15161a", "condFill": "#4a4648", "condGlow": "#ff5a2a", "warmLiquid": "#ff8a45",
    "valveEdge": "#7a4a22", "valveFill": "#f1c99a", "valveIcy": "#5fc0ff",
    "evapGas": "#c8ecff", "suctionGas": "#a9dcff", "condEnd": "#ff9a55",
    "wireOn": "#f2b92c", "gaugeBack": "#e3e8ee", "lampOn": "#4ac26b", "lampOff": "#d9534a",
    "compressorBody": "#d8362a", "compressorTop": "#f0695a",
    "lensBack": "#4b566b", "cylinderCool": "#eaf5ff", "cylinderHot": "#ffd8c8", "molecule": "#8fd0ff", "piston": "#c3cad6",
    "narrowBack": "#f6e7cf", "wideTube": "#f7ddc4", "thinTube": "#f1c99a"
  },
  "letters": { "label": 52 },
  "sizes": {
    "flowSpeed": 140, "shake": 2.5, "dotGap": 56,
    "suctionPipe": 34, "dischargePipe": 34, "liquidPipe": 28, "backPipe": 24,
    "evapTube": 50, "evapFrostExtra": 12, "condTube": 48, "condGlowExtra": 12, "valveTube": 17, "valveExtra": 8,
    "evapFlake": 30, "valveFlake": 30, "condDrop": 22,
    "heatArrow": 18, "noColdFlake": 110, "noColdCross": 130,
    "squeezeLens": 340, "narrowLens": 320,
    "labelLine": 7, "labelDot": 11
  },
  "places": {
    "camera": [550, 920], "floor": [540, 1930],
    "duct": [88, 1185], "cabinet": [395, 600], "shelf": [390, 1005],
    "soup": [330, 900], "soupSwell": [330, 990], "evaporatorSwell": [385, 390], "condenserSwell": [880, 560], "valveSwell": [350, 1138],
    "thermostat": [545, 790], "compressor": [805, 1215],
    "evapFlakes": [190, 260], "evapFlakesLow": [235, 520], "valveFlakes": [190, 1045], "condDrops": [815, 860],
    "spray": [180, 290], "noCold": [390, 700],
    "squeezeLens": [400, 610], "squeezeTarget": [795, 1250], "narrowLens": [400, 610], "narrowTarget": [310, 1170],
    "card": [540, 430],
    "labelShift": [-10, 40],
    "textLow": [300, 1335], "textTopLeft": [360, 110], "textTopRight": [800, 110],
    "onCompressor": [660, 1215], "onColdCoil": [380, 290], "onHotCoil": [850, 260], "onCapillary": [320, 1120], "onCoolant": [500, 1180], "onThermostat": [545, 790], "onMotor": [700, 1200]
  },
  "pipes": {
    "evap": { "x0": 170, "x1": 600, "y": 290, "gap": 100, "rows": 3, "startLeft": true },
    "cond": { "x0": 790, "x1": 970, "y": 260, "gap": 100, "rows": 7, "startLeft": false },
    "valve": { "x": 500, "run": 300, "y": 1190, "loop": 52, "wobble": 30, "turns": 10 },
    "suction": [[600, 490], [650, 500], [650, 1090], [690, 1165]],
    "comp": [[690, 1200], [950, 1200]],
    "disch": [[950, 1200], [1030, 1180], [1030, 260], [970, 260]],
    "liq": [[790, 860], [745, 900], [745, 1075], [560, 1095], [500, 1190]],
    "back": [[200, 1190], [125, 1190], [125, 290], [170, 290]],
    "wire": [[545, 790], [545, 1035], [700, 1150]],
    "rails": { "xs": [820, 940], "top": 235, "bottom": 885 }
  },
  "dots": {
    "evap": { "r": [10, 15], "color": ["cold", "evapGas"] },
    "suction": { "r": 13, "color": "suctionGas" },
    "disch": { "r": 12, "color": "hot" },
    "cond": { "r": [15, 12], "color": ["hot", "condEnd"] },
    "liq": { "r": 10, "color": "warmLiquid" },
    "valve": { "r": 6, "color": ["warmLiquid", "cold"] },
    "back": { "r": 9, "color": "cold" }
  },
  "heatStreams": {
    "start": { "count": 3, "at": [520, 420], "step": [0, 200], "move": [320, -30], "moveStep": [0, 0] },
    "soup": { "count": 3, "at": [250, 830], "step": [90, 0], "move": [-100, -220], "moveStep": [100, 0] },
    "drink": { "count": 4, "at": [220, 700], "step": [115, 0], "move": [0, -170], "moveStep": [0, 0] },
    "back": { "count": 5, "at": [850, 300], "step": [0, 130], "move": [170, -50], "moveStep": [0, 0] },
    "inner": { "count": 3, "at": [230, 760], "step": [120, 0], "move": [0, -190], "moveStep": [0, 0] }
  }
};
