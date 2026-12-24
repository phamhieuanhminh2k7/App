const LOOK_SHEET = {
  "colors": {
    "wallTop": "#f6ead2", "wallBottom": "#ead7b4", "floor": "#b98a5e",
    "cabinet": "#e9eef2", "insideWarm": "#ffe6c4", "insideCold": "#cfeaff", "machineRoom": "#8b96a3", "shelf": "#9fb3c2",
    "cold": "#2f86e0", "coldLight": "#9fd4ff", "hot": "#ee5a2a", "hotLight": "#ffb08a", "heat": "#ff9416",
    "coilInside": "#b9cbd8", "coilBlack": "#252a31", "pipe": "#5d6772", "tubeDark": "#eef6fc",
    "compBody": "#343b46", "compWindow": "#dfe8ee", "piston": "#8d99a6", "bowl": "#d9534a", "soup": "#f0a030", "steam": "#ffffff",
    "box": "#ffffff", "ink": "#1d2733", "on": "#35b764", "off": "#9aa3ad", "plate": "#ffffff", "white": "#ffffff"
  },
  "sizes": {
    "labelText": 60, "signText": 60, "pipeOuter": 30, "pipeInner": 18, "coilOuter": 46, "coilInner": 24, "tubeOuter": 18, "tubeInner": 9,
    "dot": 9, "heatWidth": 16, "heatHead": 34, "compW": 340, "compH": 220, "foodW": 280, "statW": 110, "statH": 150,
    "cameraMove": 0.6, "tempMove": 1.6, "flowSpeed": 150, "pulse": 10
  },
  "places": {
    "screenMiddle": [540, 800],
    "food": [370, 930], "thermostat": [190, 720], "compressor": [500, 1235],
    "labelRefrigerant": [380, 660], "pinRefrigerant": [595, 780],
    "labelEvaporator": [480, 560], "pinEvaporator": [370, 520],
    "labelPump": [300, 560], "pinPump": [370, 1145],
    "labelPressure": [400, 800], "pinPressure": [800, 1240],
    "labelCondenser": [360, 620], "pinCondenser": [760, 450],
    "labelCapillary": [400, 640], "pinCapillary": [240, 1062],
    "labelExpansion": [420, 560], "pinExpansion": [150, 320],
    "labelSwitch": [430, 660], "pinSwitch": [245, 720],
    "compare": [280, 390]
  },
  "cameras": {
    "full": [540, 800, 1.0], "soup": [550, 895, 1.18], "coldCoil": [548, 895, 1.18], "pump": [550, 890, 1.18],
    "hotPipe": [560, 890, 1.18], "backCoil": [570, 892, 1.18], "backLow": [565, 895, 1.18], "thinTube": [545, 895, 1.18], "inlet": [545, 895, 1.18]
  },
  "rings": {
    "soup": [370, 925, 190, 125], "coldCoil": [372, 420, 250, 165], "pump": [500, 1235, 220, 130],
    "hotPipe": [850, 1225, 140, 70], "backCoil": [785, 670, 150, 390], "backLow": [785, 870, 150, 200],
    "thinTube": [245, 1070, 160, 70], "inlet": [140, 320, 80, 80]
  },
  "shapes": {
    "evaporator": { "left": 180, "right": 565, "start": 150, "rows": [320, 420, 520], "bend": 36 },
    "condenser": { "left": 700, "right": 870, "start": 880, "rows": [340, 450, 560, 670, 780, 890, 1000], "bend": 36 },
    "suction": [[565, 520], [598, 530], [598, 1070], [580, 1100], [580, 1160]],
    "discharge": [[640, 1240], [950, 1240], [950, 340], [880, 340]],
    "valveIn": [[700, 1000], [668, 1000], [668, 1085], [340, 1085]],
    "valveCoil": { "from": 340, "to": 150, "y": 1085, "loops": 5, "r": 30 },
    "valveOut": [[150, 1085], [105, 1085], [105, 320], [150, 320]],
    "wire": [[190, 790], [190, 1040], [300, 1070], [380, 1150]]
  },
  "heatSets": {
    "soup": [[300, 850, 250, 680], [380, 840, 390, 660], [460, 850, 530, 690]],
    "intoCoil": [[230, 690, 250, 545], [370, 700, 370, 545], [510, 690, 490, 545]],
    "outBack": [[885, 395, 1045, 345], [885, 615, 1045, 565], [885, 835, 1045, 785]],
    "pumpWarm": [[380, 1130, 330, 1030], [500, 1120, 500, 1010], [620, 1130, 670, 1030]],
    "pumpToCoil": [[470, 1110, 470, 560]]
  }
};
