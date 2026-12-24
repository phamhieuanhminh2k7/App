const ramp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const active = (t, a, b) => Math.max(0, Math.min(t, b) - a);

S.geo = {
  fridge: { x: 540, y: 630, w: 600, h: 740 },
  food: { x: 540, y: 800, w: 300, h: 120 },
  thermostat: { x: 740, y: 380, w: 120, h: 160 },
  evaporator: { x: 540, y: 420, w: 440, h: 150 },
  compressor: { x: 540, y: 1200, w: 380, h: 220 },
  condenser: { x: 955, y: 630, w: 110, h: 660 },
  valve: { x: 300, y: 1050, w: 40, h: 180 },
  pipes: {
    evapToComp: [[700, 495], [700, 1090]],
    compToCond: [[730, 1180], [960, 1180], [960, 960]],
    condToValve: [[955, 300], [955, 220], [120, 220], [120, 960], [300, 960]],
    valveToEvap: [[300, 960], [300, 420], [320, 420]]
  },
  labels: {
    top: [540, 200],
    left: [120, 600],
    right: [1000, 300],
    bottom: [540, 1330]
  }
};

S.col = {
  cold: "#3a8fd8",
  hot: "#e8502e",
  heat: "#ff9a2e",
  pipe: "#7a8590",
  black: "#1c1c1c",
  fridge: "#f2f4f6",
  food: "#e8a04a",
  ground: "#d8d2c4",
  text: "#1a1a1a"
};

// compressor runs from the coolant start, stops while the thermostat is off (line 13 to 14)
S.on = t => {
  const runA = t >= line(3).s && t < line(13).s;
  const runB = t >= line(14).s;
  return runA || runB ? 1 : 0;
};

// coolant distance moved, 120 points per second while circulating
S.flow = t =>
  120 * (active(t, line(3).s, line(13).s) + active(t, line(14).s, Infinity));

// gas is hot from compression until it has lost its heat
S.hotK = t =>
  ramp(t, line(6).s, line(7).e) * (1 - ramp(t, line(9).s, line(9).e));

// heat from food and inside air enters the cold coil while the compressor runs
S.heatIn = t => S.on(t) * ramp(t, line(4).s, line(5).e);

// heat leaves through the black coil once the gas is hot
S.heatOut = t => S.on(t) * ramp(t, line(8).s, line(8).e);

// spray boils into gas in the evaporator, until the gas condenses again
S.boil = t =>
  ramp(t, line(5).s, line(5).e) * (1 - ramp(t, line(9).s, line(9).e));

// inside gets cold from the freezing spray, dipping while the gas is hot
S.cold = t =>
  ramp(t, line(4).s, line(4).e) * (1 - S.hotK(t));
