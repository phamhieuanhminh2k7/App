// Shared sheet: geometry, colours and time functions for every role.
const rr = (t, a, b) => {
  const k = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return k * k * (3 - 2 * k);
};

S.geo = {
  fridge: { x: 540, y: 670, w: 680, h: 780 },        // cabinet cut open, y 280..1060
  food: { x: 400, y: 960, w: 300, h: 160 },          // bowl of soup, inside bottom-left
  thermostat: { x: 790, y: 600, w: 90, h: 120 },     // on the inside right wall
  evaporator: { x: 540, y: 430, w: 520, h: 120 },    // cold coil inside, top
  compressor: { x: 540, y: 1200, w: 400, h: 200 },   // humming box at the bottom, y 1100..1300
  condenser: { x: 960, y: 680, w: 80, h: 700 },      // black coil on the back, right side
  valve: { x: 700, y: 240, w: 200, h: 30 },          // very narrow tube, top
  pipes: {
    evapToComp: [[280, 430], [160, 430], [160, 1200], [340, 1200]],
    compToCond: [[740, 1200], [960, 1200], [960, 1030]],
    condToValve: [[960, 330], [960, 240], [800, 240]],
    valveToEvap: [[600, 240], [600, 370]],
  },
  labelBand: { x0: 40, x1: 1040, y0: 170, y1: 250 }, // labels go here (y under 250)
  forbidden: { y0: 1385, y1: 1515 },                 // subtitles, nothing here
};

S.col = {
  cold: "#3a8fd9",
  hot: "#e0532b",
  heat: "#ff9a2e",
  food: "#d9822b",
  fridge: "#f4f7fa",
  evaporator: "#5aa9e6",
  compressor: "#7a8491",
  condenser: "#222222",
  valve: "#9aa3ad",
  coolant: "#3a8fd9",
  label: "#1b1b1b",
};

// Compressor works from the spray (line 4) until the thermostat stops it (line 13),
// and runs again from line 14 to the end.
S.on = t => {
  if (t >= line(4).s && t < line(13).s) return 1;
  if (t >= line(14).s) return 1;
  return 0;
};

// Coolant distance moved in points, starting with the spray (line 3).
S.flow = t => Math.max(0, t - line(3).s) * 120;

// Gas heats up in the compressor (lines 6-7), cools as it gives up heat (line 9).
S.hotK = t => rr(t, line(6).s, line(7).e) * (1 - 0.7 * rr(t, line(9).s, line(9).e));

// Heat flows from food and inside air into the cold coil (lines 2-5).
S.heatIn = t =>
  Math.min(rr(t, line(2).s, line(2).s + 0.6), 1 - rr(t, line(5).e, line(5).e + 0.6));

// Heat leaves the black coil into the kitchen (line 8 onward).
S.heatOut = t => rr(t, line(8).s, line(8).s + 0.6);

// Coolant boils into gas in the evaporator (lines 4-5), stays gas until the condenser (line 9).
S.boil = t =>
  rr(t, line(4).e, line(5).s + 1) * (1 - rr(t, line(9).s, line(9).e));

// Freezing from the spray (line 4), warm during compression (6-7), freezing again after the valve (line 11).
S.cold = t => {
  const first = rr(t, line(4).s, line(4).s + 1) * (1 - rr(t, line(6).s, line(7).e));
  const again = rr(t, line(11).s, line(11).e);
  return Math.max(first, again);
};
