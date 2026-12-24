globalThis.ROLE_ERRORS = {};
const S = { col: {}, zone: {} };
try {
S.col = {bg:'#f6efe2', ground:'#c9b79c', bank:'#2f5fb3', bankDark:'#1d3d78', mia:'#e8543f', people:'#7a6f86', money:'#2e9e5b', paper:'#fffaf0', ink:'#1f1b24'};
// Layout, top to bottom: labels, then money in the sky, then bank and people on the ground.
S.ground = 1240;
S.zone = {
  labels: {x0:40, y0:90, x1:1040, y1:420},   // text only
  money:  {x0:40, y0:440, x1:1040, y1:720},  // sky band above the roof: loans, houses, shops, central bank, protection
  bank:   {x0:40, y0:730, x1:600, y1:1240},  // whole building, including roof
  people: {x0:610, y0:930, x1:1040, y1:1360} // Mia and the queue, right of the bank
};
S.door = {x:500, y:1240};                    // bottom centre of the door, on the right side of the facade
S.vault = {x:90, y:990, w:290, h:200};       // cash store: a cutaway window on the facade, left of the door
S.mia = {x:700, y:1240, h:260};              // y = feet; her home spot, nearest the door
// bank: draws the empty/filling store inside S.vault, including the stacks of cash that stay in it.
// money: draws only cash that travels or leaves. It may pass over the bank between S.vault and the sky band,
//        and between S.door / Mia's hands and the vault; it must not leave static art on the facade.
// money: the protection (shield, central bank) stays in the money band; do not cover Mia or the labels.
// people: the queue starts at S.door and runs right; extra rows go lower (y 1240..1360), never left over the bank.
// people: others are smaller or equal to Mia and use S.col.people; only Mia uses S.col.mia.
// people: Mia stays visible and unhidden at all times; when she deposits she may step to S.door.
// Coins and notes use S.col.money; no role except labels writes words or numbers (no signs on the bank).

} catch (e) { ROLE_ERRORS.sheet = e.message; }
globalThis.SHEET_COL = S.col;
S.events = {"ev_01": {"id": "ev_01", "line": 1, "word": "vanish", "owner": "money", "what": "Mia's coin pile shakes and starts to fade at its edges."}, "ev_02": {"id": "ev_02", "line": 1, "word": "scared", "owner": "people", "what": "Neighbours turn toward Mia, looking worried and whispering."}, "ev_03": {"id": "ev_03", "line": 2, "word": "100", "owner": "money", "what": "One coin stack of 100 slides through the bank's door."}, "ev_04": {"id": "ev_04", "line": 2, "word": "10", "owner": "bank", "what": "The stack splits: 10 stays inside the visible cash store."}, "ev_05": {"id": "ev_05", "line": 3, "word": "money", "owner": "money", "what": "The coins leave the bank's cash store and travel right toward a house."}, "ev_06": {"id": "ev_06", "line": 3, "word": "house", "owner": "money", "what": "A house appears on the right and the coins settle inside it, stuck there."}, "ev_07": {"id": "ev_07", "line": 4, "word": "few", "owner": "people", "what": "Only two or three people walk up to the bank door."}, "ev_08": {"id": "ev_08", "line": 5, "word": "quickly", "owner": "money", "what": "Loan coins stay locked in houses and shops, with a blocked return arrow."}, "ev_09": {"id": "ev_09", "line": 6, "word": "rumour", "owner": "labels", "what": "The written word RUMOUR appears in the top band."}, "ev_10": {"id": "ev_10", "line": 6, "word": "enough", "owner": "bank", "what": "The visible cash store shrinks, looking low."}, "ev_11": {"id": "ev_11", "line": 7, "word": "queue", "owner": "people", "what": "A long queue of people forms from the door downward-left."}, "ev_12": {"id": "ev_12", "line": 8, "word": "first", "owner": "money", "what": "The first person in line receives a full coin stack."}, "ev_13": {"id": "ev_13", "line": 8, "word": "nothing", "owner": "people", "what": "Later people in line reach the door with empty hands."}, "ev_14": {"id": "ev_14", "line": 8, "word": "hurries", "owner": "people", "what": "The whole queue speeds up and pushes forward."}, "ev_15": {"id": "ev_15", "line": 9, "word": "join", "owner": "people", "what": "More people from the side step into the queue."}, "ev_16": {"id": "ev_16", "line": 10, "word": "loss", "owner": "money", "what": "A house or shop is hurriedly sold and returns a visibly smaller coin stack than its loan."}, "ev_17": {"id": "ev_17", "line": 10, "word": "fail", "owner": "bank", "what": "The cash store empties and the bank's door shuts."}, "ev_18": {"id": "ev_18", "line": 11, "word": "limit", "owner": "labels", "what": "The label INSURED UP TO A LIMIT appears in the top band."}, "ev_19": {"id": "ev_19", "line": 11, "word": "central", "owner": "money", "what": "A central bank block appears and sends cash back into the bank."}, "ev_20": {"id": "ev_20", "line": 12, "word": "stay", "owner": "money", "what": "Mia's coin pile turns solid again and sits safely back in the bank."}};
S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };
const __d = {}, __top = {};
try { (() => {
function draw(g, t) {
  const C = S.col;
  const cl = v => Math.max(0, Math.min(1, v));
  const UX = 240, UW = 240, BASE = 1180, STEP = 18, UH = 16;

  const e4 = S.ev("ev_04"), e10 = S.ev("ev_10"), e17 = S.ev("ev_17");
  const fillK = ease(t, e4, e4 + .6);
  const drainK = ease(t, e10, e10 + .7);
  const emptyK = ease(t, e17, e17 + .8);

  function unit(g, i, a, dx, dy) {
    if (a <= 0) return;
    const h = UH * a;
    const bottom = BASE - i * STEP + dy;
    g.rect(UX + dx, bottom - h / 2, UW, h, { fill: C.money, round: 4, line: 0 });
  }

  g.at({ id: "bank" }, g => {
    g.shape([[40, 830], [320, 740], [600, 830]], { fill: C.bankDark });
    g.rect(320, 1035, 520, 410, { fill: C.bank, round: 8 });
    g.rect(320, 830, 560, 24, { fill: C.bankDark, round: 6 });
    g.rect(410, 1045, 22, 390, { fill: C.paper, round: 4 });
    g.rect(235, 1090, 310, 220, { fill: C.paper, round: 18 });
    g.rect(235, 1090, 290, 200, { fill: C.bankDark, round: 14 });
    g.rect(500, 1140, 122, 212, { fill: C.paper, round: 8 });
    g.rect(500, 1140, 110, 200, { fill: C.bankDark, round: 6 });
  });

  g.at({ id: "ev_04" }, g => {
    for (let i = 0; i < 10; i++) {
      const full = cl(10 * fillK - i);
      const a = i < 3
        ? full * (1 - emptyK)
        : full * (1 - drainK) * (1 - emptyK);
      unit(g, i, a, 0, 0);
    }
  });

  g.at({ id: "ev_10" }, g => {
    const fall = ease(t, e10, e10 + .7);
    if (fall <= 0 || fall >= 1) return;
    for (let i = 3; i < 10; i++) {
      const present = cl(10 * fillK - i);
      unit(g, i, (1 - fall) * present, 260 * fall, 120 * fall);
    }
  });

  g.at({ id: "ev_17" }, g => {
    const k = ease(t, e17, e17 + .6);
    if (k <= 0) return;
    const h = 200 * k;
    g.rect(500, 1040 + h / 2, 110, h, { fill: C.bank, round: 6, line: 0 });
  });
}

if (typeof draw === 'function') __d["bank"] = draw; if (typeof drawTop === 'function') __top["bank"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bank"] = e.message; }
try { (() => {
// people: Mia and the queue. Events: ev_02, ev_07, ev_11, ev_13, ev_14, ev_15.

const PAL = [
  { hair: "#3b2a20", skin: "#f1c9a5" },
  { hair: "#1f1b24", skin: "#c68a5f" },
  { hair: "#6b4a33", skin: "#e0b08a" },
  { hair: "#2a2a2a", skin: "#8d5a3b" }
];

function person(g, o) {
  const p = PAL[o.i % PAL.length];
  const base = {
    id: o.id, y: o.y, h: 230, shirt: S.col.people,
    hair: p.hair, skin: p.skin, turn: -1, face: { mood: "calm" }
  };
  if (o.x !== undefined) base.x = o.x;
  if (o.go) base.go = o.go;
  if (o.face) base.face = o.face;
  if (o.do) base.do = o.do;
  man(g, base);
}

function moodMia(t) {
  if (t < line(2).s) return "scared";
  if (t < line(6).s) return "calm";
  if (t < line(9).s) return "worried";
  if (t < line(11).s) return "scared";
  if (t < line(12).s) return "calm";
  return "happy";
}

function gestureMia(t) {
  if (t >= line(12).s) return [cheer(during(t, line(12).s, TIMES.length), t)];
  if (t < line(2).s) return [shiver(during(t, line(1).s, line(2).s), t)];
  return [push(during(t, S.ev("ev_14"), line(9).s), t)];
}

// queue slots (row 1 feet y 1240, row 2 feet y 1340)
const QUEUE_ON_11 = [
  { x: 640, y: 1240, i: 2 },
  { x: 790, y: 1240, i: 3 },
  { x: 690, y: 1340, i: 0 }
];
const BACK_ON_13 = [
  { x: 880, y: 1240, i: 1 },
  { x: 970, y: 1240, i: 2 },
  { x: 790, y: 1340, i: 3 }
];

function draw(g, t) {
  // Mia: always visible, goes through the whole video
  g.at({ id: "mia" }, g => {
    man(g, {
      id: "mia", x: S.mia.x, y: S.mia.y, h: S.mia.h,
      shirt: S.col.mia, hair: "#2b1d16", skin: "#f1c9a5",
      turn: -1, face: { mood: moodMia(t) }, do: gestureMia(t)
    });
  });

  // the others: the whole queue and the neighbours, drawn as group "people"
  g.at({ id: "people" }, g => {

    // ev_02: neighbours turn toward Mia, worried, whispering
    g.at({ id: "ev_02" }, g => {
      if (t < S.ev("ev_02") - .25) return;
      const k = ease(t, S.ev("ev_02"), S.ev("ev_02") + .6);
      const talk = talking(t, S.ev("ev_02"), line(2).s);
      person(g, { id: "n0", x: 880, y: 1340, i: 1, turn: mix(.3, -1, k),
        face: { mood: "worried", talk }, do: [leanBy(k, 12)] });
      person(g, { id: "n1", x: 990, y: 1340, i: 2, turn: mix(.3, -1, k),
        face: { mood: "worried", talk }, do: [leanBy(k, 12)] });
    });

    // ev_07: two people walk up to the bank door
    g.at({ id: "ev_07" }, g => {
      if (t < S.ev("ev_07") - .25) return;
      const a = S.ev("ev_07") - .25, b = S.ev("ev_07") + 1.6;
      person(g, { id: "w0", y: 1240, i: 0,
        go: path(t, 230, [a, 1000], [b, 600, -1]) });
      person(g, { id: "w1", y: 1340, i: 3,
        go: path(t, 230, [a, 1010], [b, 560, -1]) });
    });

    // ev_11: the queue forms from the door, front slots
    g.at({ id: "ev_11" }, g => {
      if (t < S.ev("ev_11") - .25) return;
      const shift = 40 * ease(t, S.ev("ev_14"), S.ev("ev_14") + .6);
      QUEUE_ON_11.forEach((q, n) => {
        person(g, { id: "q" + n, x: q.x - shift, y: q.y, i: q.i,
          do: [push(during(t, S.ev("ev_14"), line(9).s), t)] });
      });
    });

    // ev_13: the later people reach the door with empty hands
    g.at({ id: "ev_13" }, g => {
      if (t < S.ev("ev_13") - .25) return;
      const shift = 40 * ease(t, S.ev("ev_14"), S.ev("ev_14") + .6);
      const k = during(t, S.ev("ev_13"), line(9).s);
      BACK_ON_13.forEach((q, n) => {
        person(g, { id: "b" + n, x: q.x - shift, y: q.y, i: q.i,
          face: { mood: "worried" }, do: [shrug(k)] });
      });
    });

    // ev_14: the whole queue speeds up and pushes forward
    g.at({ id: "ev_14" }, g => {
      if (t < S.ev("ev_14") - .25) return;
      const k = during(t, S.ev("ev_14"), line(9).s);
      g.line([[620, 1310], [650, 1310]], { w: 8, color: S.col.ink, draw: k });
      g.line([[620, 1330], [660, 1330]], { w: 8, color: S.col.ink, draw: k });
    });

    // ev_15: more people from the side step into the queue
    g.at({ id: "ev_15" }, g => {
      if (t < S.ev("ev_15") - .25) return;
      const a = S.ev("ev_15") - .25, b = S.ev("ev_15") + 1.4;
      person(g, { id: "s0", y: 1340, i: 1,
        go: path(t, 230, [a, 1060], [b, 720, -1]),
        do: [push(during(t, S.ev("ev_15"), line(10).s), t)] });
    });
  });
}

if (typeof draw === 'function') __d["people"] = draw; if (typeof drawTop === 'function') __top["people"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["people"] = e.message; }
try { (() => {
function stack(g, x, y, n, col) {
  for (let i = 0; i < n; i++) g.oval(x, y - i * 9, 44, 15, { fill: col, line: 0 });
}

function house(g) {
  g.rect(0, 30, 130, 100, { fill: S.col.paper });
  g.shape([[-75, -20], [0, -80], [75, -20]], { fill: S.col.bank });
  g.rect(0, 62, 34, 46, { fill: S.col.bankDark });
}

function shop(g) {
  g.rect(0, -10, 120, 30, { fill: S.col.bankDark });
  g.rect(0, 50, 110, 100, { fill: S.col.paper });
  g.rect(0, 62, 46, 46, { fill: S.col.money });
}

function draw(g, t) {
  const vx = S.vault.x + S.vault.w / 2;
  const vy = S.vault.y + S.vault.h / 2;
  const top = [vx, S.vault.y];
  const mia = [800, 640];

  // ev_01: Mia's coin pile shakes and fades at its edges
  const a1 = S.ev("ev_01");
  const a3 = S.ev("ev_03");
  const b4 = S.ev("ev_04");
  if (t >= a1 - .25 && t < a3) {
    const shake = Math.sin(t * 50) * 9 * ease(t, a1, a1 + .3);
    const fade = 1 - .35 * ease(t, a1, a1 + 1.2);
    g.at({ id: "ev_01", x: mia[0] + shake, y: mia[1], a: fade }, g => {
      stack(g, 0, 0, 10, S.col.money);
    });
  }

  // ev_03: one stack of 100 slides through the door into the store
  if (t >= a3 - .25) {
    const k = ease(t, a3, b4);
    const p = along([[800, 660], [640, 1000], [500, 1200], [vx, vy]], k);
    g.at({ id: "ev_03", x: p[0], y: p[1], a: 1 - ease(t, b4, b4 + .3) }, g => {
      stack(g, 0, 0, 10, S.col.money);
    });
  }

  // ev_05: the 90 coins leave the bank, travel right toward the house, and settle inside it, stuck there
  const a5 = S.ev("ev_05");
  if (t >= a5 - .25) {
    g.at({ id: "ev_05" }, g => {
      for (let i = 0; i < 9; i++) {
        const k = ease(t, a5 + i * .1, a5 + i * .1 + 1.6);
        if (k <= 0 || k >= 1) continue;
        const p = arc(top, [830, 640], k, 170);
        g.oval(p[0], p[1], 40, 15, { fill: S.col.money, line: 0 });
      }
      g.at({ x: 830, y: 700, a: ease(t, a5 + 1.6, a5 + 2.5) }, g => {
        stack(g, 0, 0, 9, S.col.money);
      });
    });
  }

  // ev_06: a house appears on the right and receives the coins
  const a6 = S.ev("ev_06");
  if (t >= a6 - .25) {
    g.at({ id: "ev_06" }, g => {
      g.at({ x: 830, y: 640, s: pop(t, a6) }, g => house(g));
    });
  }

  // ev_08: loan coins stay locked in houses and shops; the return arrow is blocked
  const a8 = S.ev("ev_08");
  if (t >= a8 - .25) {
    g.at({ id: "ev_08" }, g => {
      g.at({ x: 975, y: 620, s: pop(t, a8) }, g => shop(g));
      const k = ease(t, a8, a8 + .6);
      g.arrow([780, 690], [340, 690], { bend: -40, draw: k, color: S.col.ink, w: 10 });
      g.cross(560, 690, 36, ease(t, a8 + .4, a8 + .9));
    });
  }

  // ev_12: the first person in line receives a full coin stack at the door
  const a12 = S.ev("ev_12");
  if (t >= a12 - .25) {
    g.at({ id: "ev_12" }, g => {
      const k = ease(t, a12 - .2, a12 + .2);
      const p = mix([500, 1210], [600, 1150], k);
      stack(g, p[0], p[1], 10, S.col.money);
    });
  }

  // ev_16: a house is sold in a hurry and returns a smaller stack than its loan
  const a16 = S.ev("ev_16");
  if (t >= a16 - .25) {
    g.at({ id: "ev_16" }, g => {
      const k = ease(t, a16, a16 + 1.3);
      g.at({ x: 830, y: 700, a: 1 - k }, g => {
        stack(g, 0, 0, 9, tint(S.col.money, S.col.paper, .6));
      });
      const p = arc([830, 640], top, k, 120);
      stack(g, p[0], p[1], 6, S.col.money);
    });
  }

  // ev_19: a central bank block appears and sends cash back into the bank
  const a19 = S.ev("ev_19");
  if (t >= a19 - .25) {
    g.at({ id: "ev_19" }, g => {
      g.at({ x: 170, y: 600, s: pop(t, a19) }, g => {
        g.rect(0, 0, 200, 120, { fill: S.col.bankDark, round: 14 });
      });
      for (let i = 0; i < 6; i++) {
        const k = ease(t, a19 + .3 + i * .1, a19 + 1.4 + i * .1);
        if (k <= 0 || k >= 1) continue;
        const p = arc([170, 660], top, k, 140);
        g.oval(p[0], p[1], 40, 15, { fill: S.col.money, line: 0 });
      }
    });
  }

  // ev_20: Mia's pile turns solid again and sits safely back in the bank
  const a20 = S.ev("ev_20");
  if (t >= a20 - .25) {
    g.at({ id: "ev_20" }, g => {
      const k = ease(t, a20 + .6, a20 + 1.8);
      const p = arc(mia, [vx, vy], k, 160);
      g.at({ x: p[0], y: p[1], s: pop(t, a20) }, g => {
        g.rect(0, 0, 150, 46, { fill: S.col.money, round: 12 });
      });
    });
  }
}

if (typeof draw === 'function') __d["money"] = draw; if (typeof drawTop === 'function') __top["money"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["money"] = e.message; }
try { (() => {
function drawTop(g, t) {
  // One label at a time. ev_09 (RUMOUR) gives way to ev_18 (INSURED UP TO A LIMIT).
  const start9 = S.ev("ev_09") - 0.25;
  const out9Start = S.ev("ev_18") - 0.6;
  const out9End = S.ev("ev_18") - 0.3;
  const start18 = S.ev("ev_18") - 0.25;

  const in9 = ease(t, start9, S.ev("ev_09") + 0.15);
  const out9 = 1 - ease(t, out9Start, out9End);
  const in18 = ease(t, start18, S.ev("ev_18") + 0.15);

  g.at({ id: "ev_09", x: 540, y: 250, a: in9 * out9 }, g => {
    if (t >= start9) {
      g.text(0, 0, "RUMOUR", { size: 120, color: S.col.ink, plate: S.col.paper });
    }
  });

  g.at({ id: "ev_18", x: 540, y: 250, a: in18 }, g => {
    if (t >= start18) {
      g.text(0, 0, "INSURED UP TO A LIMIT", { size: 90, color: S.col.ink, plate: S.col.paper });
    }
  });
}

function draw(g, t) {}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, TIMES.length, (g, t) => { g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of ["bank", "people", "money", "labels"]) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; } finally { g.c.restore(); } } });
