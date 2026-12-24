```javascript
// Water supply animation: fixed world, moving camera, flows along drawn pipes.

const LINES = [0, 4.5, 9, 13.5, 18.5, 23, 27.5, 32, 37, 42, 47, 52, 56];

// Camera per narrator line: centre x, centre y, width.
const CAMS = [
  { x: 200, y: 90, w: 380 },
  { x: 340, y: 120, w: 320 },
  { x: 400, y: 200, w: 300 },
  { x: 390, y: 260, w: 260 },
  { x: 500, y: 240, w: 300 },
  { x: 735, y: 280, w: 260 },
  { x: 735, y: 280, w: 260 },
  { x: 860, y: 300, w: 260 },
  { x: 600, y: 300, w: 300 },
  { x: 760, y: 370, w: 420 },
  { x: 430, y: 440, w: 560 },
  { x: 510, y: 240, w: 280 },
  { x: 665, y: 200, w: 640 },
];

const PIPES = {
  p_stream:  { pts: [[300, 120], [362, 120]], flows: [[4.5, 9]] },
  p_intake:  { pts: [[410, 150], [410, 230]], flows: [[9, 18.5]] },
  p_lift:    { pts: [[440, 262], [530, 262]], flows: [[18.5, 23], [52, 56]] },
  p_houses:  { pts: [[585, 270], [640, 285]], flows: [[23, 42]] },
  p_factory: { pts: [[585, 200], [850, 200], [850, 345], [862, 345]], flows: [[32, 37]] },
  p_leak:    { pts: [[612, 277.4], [625, 345]], flows: [[37, 42]] },
  p_drain:   { pts: [[665, 310], [665, 380]], flows: [[42, 47]] },
  p_waste:   { pts: [[860, 395], [700, 410]], flows: [[42, 47]] },
  p_out:     { pts: [[600, 428], [570, 480]], flows: [[47, 52]] },
};

const LABELS = [
  { id: "lbl_in",      x: 430, y: 50,  text: "900,000", at: 10 },
  { id: "lbl_houses",  x: 735, y: 232, text: "500,000", at: 29.5 },
  { id: "lbl_factory", x: 910, y: 310, text: "300,000", at: 34.5 },
  { id: "lbl_lost",    x: 520, y: 350, text: "100,000", at: 39.5 },
];

const DROPS_PER_PIPE = 5;
const DROP_SPEED = 25;

function clamp01(v) {
  return Math.max(0, Math.min(1, v));
}

function ease(u) {
  return u * u * (3 - 2 * u);
}

function segLengths(pts) {
  const out = [];
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const dx = pts[i + 1][0] - pts[i][0];
    const dy = pts[i + 1][1] - pts[i][1];
    const l = Math.sqrt(dx * dx + dy * dy);
    out.push(l);
    total += l;
  }
  return { out, total };
}

function pointAt(pts, d) {
  const { out, total } = segLengths(pts);
  let rem = Math.max(0, Math.min(d, total));
  for (let i = 0; i < out.length; i++) {
    if (rem <= out[i] || i === out.length - 1) {
      const f = out[i] > 0 ? Math.min(1, rem / out[i]) : 0;
      return [
        pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f,
        pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f,
      ];
    }
    rem -= out[i];
  }
  return pts[pts.length - 1];
}

function activeWindowStart(flows, t) {
  for (const [a, b] of flows) {
    if (t >= a && t <= b) return a;
  }
  return null;
}

function camera(t) {
  let i = 0;
  for (let k = 0; k < LINES.length; k++) {
    if (t >= LINES[k]) i = k;
  }
  const C = CAMS[i];
  const since = t - LINES[i];
  if (i > 0 && since < 1) {
    const P = CAMS[i - 1];
    const u = ease(since);
    return {
      x: P.x + (C.x - P.x) * u,
      y: P.y + (C.y - P.y) * u,
      w: P.w + (C.w - P.w) * u,
    };
  }
  return { x: C.x, y: C.y, w: C.w };
}

// Reservoir: rises in line 2 (inflow only), falls in lines 3-4 (outflow only).
function reservoirLevel(t) {
  if (t < 4.5) return 0.3;
  if (t < 9) return 0.3 + 0.3 * (t - 4.5) / 4.5;
  if (t < 18.5) return 0.6 - 0.2 * (t - 9) / 9.5;
  return 0.4;
}

// Tower: rises in lines 5 and 12 (p_lift in), falls 23-42 (houses/factory out).
function towerLevel(t) {
  if (t < 18.5) return 0.2;
  if (t < 23) return 0.2 + 0.4 * (t - 18.5) / 4.5;
  if (t < 42) return 0.6 - 0.4 * (t - 23) / 19;
  if (t < 52) return 0.2;
  if (t < 56) return 0.2 + 0.3 * (t - 52) / 4;
  return 0.5;
}

function rainItems(t) {
  const items = [
    { id: "rain_c1", thing: "rain", type: "rect", x: 100, y: 5, w: 120, h: 25, fill: "grey", stroke: "darkgrey" },
    { id: "rain_c2", thing: "rain", type: "rect", x: 300, y: 5, w: 150, h: 25, fill: "grey", stroke: "darkgrey" },
    { id: "rain_c3", thing: "rain", type: "circle", x: 250, y: 25, r: 15, fill: "grey", stroke: "darkgrey" },
  ];
  for (let k = 0; k < 8; k++) {
    const y = 35 + ((t * 40 + k * 17) % 90);
    items.push({
      id: "rain_" + k, thing: "rain", type: "rect",
      x: 60 + k * 36, y: y, w: 1.5, h: 8,
      fill: "lightblue", stroke: "lightblue",
    });
  }
  return items;
}

function hillItems() {
  return [
    { id: "hill_1", thing: "hills", type: "poly", pts: [[0, 140], [70, 62], [150, 140]], fill: "darkgreen", stroke: "darkgreen" },
    { id: "hill_2", thing: "hills", type: "poly", pts: [[110, 140], [200, 75], [300, 140]], fill: "green", stroke: "darkgreen" },
    { id: "hill_3", thing: "hills", type: "poly", pts: [[230, 140], [285, 92], [340, 140]], fill: "darkgreen", stroke: "darkgreen" },
  ];
}

function reservoirItems() {
  return [
    { id: "reservoir_body", thing: "reservoir", type: "rect", x: 360, y: 86, w: 110, h: 64, fill: "blue", stroke: "navy" },
    { id: "reservoir_water", thing: "reservoir", type: "rect", x: 364, y: 100, w: 102, h: 46, fill: "lightblue", stroke: "blue" },
    { id: "reservoir_wall", thing: "reservoir", type: "rect", x: 360, y: 86, w: 110, h: 6, fill: "grey", stroke: "darkgrey" },
  ];
}

function worksItems() {
  return [
    { id: "works_main", thing: "works", type: "rect", x: 340, y: 230, w: 100, h: 60, fill: "beige", stroke: "brown" },
    { id: "works_tank", thing: "works", type: "rect", x: 350, y: 240, w: 30, h: 40, fill: "grey", stroke: "darkgrey" },
    { id: "works_pump", thing: "works", type: "circle", x: 420, y: 255, r: 10, fill: "lightblue", stroke: "blue" },
  ];
}

function towerItems() {
  return [
    { id: "tower_tank", thing: "tower", type: "rect", x: 515, y: 180, w: 70, h: 40, fill: "lightblue", stroke: "navy" },
    { id: "tower_leg1", thing: "tower", type: "rect", x: 530, y: 220, w: 8, h: 80, fill: "grey", stroke: "darkgrey" },
    { id: "tower_leg2", thing: "tower", type: "rect", x: 562, y: 220, w: 8, h: 80, fill: "grey", stroke: "darkgrey" },
  ];
}

function houseItems(n, x0) {
  return [
    { id: "house" + n + "_wall", thing: "house" + n, type: "rect", x: x0, y: 270, w: 50, h: 40, fill: "beige", stroke: "brown" },
    { id: "house" + n + "_roof", thing: "house" + n, type: "poly", pts: [[x0 - 3, 270], [x0 + 25, 250], [x0 + 53, 270]], fill: "red", stroke: "brown" },
    { id: "house" + n + "_door", thing: "house" + n, type: "rect", x: x0 + 20, y: 290, w: 10, h: 20, fill: "brown", stroke: "brown" },
  ];
}

function factoryItems() {
  return [
    { id: "factory_main", thing: "factory", type: "rect", x: 860, y: 330, w: 100, h: 70, fill: "grey", stroke: "darkgrey" },
    { id: "factory_chimney", thing: "factory", type: "rect", x: 875, y: 350, w: 30, h: 50, fill: "darkgrey", stroke: "black" },
    { id: "factory_store", thing: "factory", type: "rect", x: 910, y: 350, w: 40, h: 30, fill: "beige", stroke: "brown" },
  ];
}

function sewageItems() {
  return [
    { id: "sewage_tank", thing: "sewage", type: "rect", x: 600, y: 380, w: 100, h: 60, fill: "darkgrey", stroke: "black" },
    { id: "sewage_basin", thing: "sewage", type: "rect", x: 610, y: 390, w: 80, h: 40, fill: "grey", stroke: "darkgrey" },
    { id: "sewage_filter", thing: "sewage", type: "circle", x: 650, y: 410, r: 10, fill: "green", stroke: "darkgreen" },
  ];
}

function riverItems() {
  return [
    { id: "river_main", thing: "river", type: "rect", x: 80, y: 470, w: 520, h: 30, fill: "blue", stroke: "navy" },
    { id: "river_flow", thing: "river", type: "rect", x: 100, y: 500, w: 400, h: 16, fill: "lightblue", stroke: "blue" },
    { id: "river_bank", thing: "river", type: "rect", x: 80, y: 514, w: 520, h: 6, fill: "navy", stroke: "navy" },
  ];
}

function pipeItems() {
  const out = [];
  for (const name of Object.keys(PIPES)) {
    const p = PIPES[name];
    out.push({
      id: name,
      type: "line",
      pts: p.pts.map(q => [q[0], q[1]]),
      width: 2.5,
      stroke: name === "p_leak" ? "orange" : "navy",
    });
  }
  return out;
}

function dropItems(t) {
  const out = [];
  for (const name of Object.keys(PIPES)) {
    const p = PIPES[name];
    const a = activeWindowStart(p.flows, t);
    if (a === null) continue;
    const L = segLengths(p.pts).total;
    for (let n = 0; n < DROPS_PER_PIPE; n++) {
      const phase = ((t - a) * DROP_SPEED / L + n / DROPS_PER_PIPE) % 1;
      const pt = pointAt(p.pts, phase * L);
      out.push({
        id: "drop-" + name + "-" + n,
        type: "circle",
        x: pt[0],
        y: pt[1],
        r: 2.2,
        fill: "lightblue",
        stroke: "blue",
      });
    }
  }
  return out;
}

function gaugeItems(t) {
  return [
    {
      id: "gauge_res", type: "rect", x: 480, y: 90, w: 14, h: 60,
      level: clamp01(reservoirLevel(t)), fill: "white", stroke: "black",
    },
    {
      id: "gauge_tower", type: "rect", x: 498, y: 180, w: 14, h: 60,
      level: clamp01(towerLevel(t)), fill: "white", stroke: "black",
    },
  ];
}

function labelItems(t) {
  const out = [];
  for (const L of LABELS) {
    if (t >= L.at) {
      out.push({
        id: L.id, type: "text", x: L.x, y: L.y,
        text: L.text, size: 20, fill: "black",
      });
    }
  }
  return out;
}

function frame(t) {
  const items = [];
  items.push({ id: "bg", type: "rect", x: -2000, y: -2000, w: 4000, h: 4000, fill: "sky", stroke: "sky" });

  for (const it of rainItems(t)) items.push(it);
  for (const it of hillItems()) items.push(it);
  for (const it of reservoirItems()) items.push(it);
  for (const it of worksItems()) items.push(it);
  for (const it of towerItems()) items.push(it);
  for (const it of houseItems(1, 640)) items.push(it);
  for (const it of houseItems(2, 710)) items.push(it);
  for (const it of houseItems(3, 780)) items.push(it);
  for (const it of factoryItems()) items.push(it);
  for (const it of sewageItems()) items.push(it);
  for (const it of riverItems()) items.push(it);
  for (const it of pipeItems()) items.push(it);
  for (const it of dropItems(t)) items.push(it);
  for (const it of gaugeItems(t)) items.push(it);
  for (const it of labelItems(t)) items.push(it);

  return {
    camera: camera(t),
    items: items,
  };
}
```