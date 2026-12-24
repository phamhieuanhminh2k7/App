globalThis.ROLE_ERRORS = {};
const S = { col: {}, zone: {} };
try {
S.col = {
  bg: "#F6EFE2", ground: "#C9BBA3",
  bank: "#c8453c",      // bank building ONLY; nobody else uses this blue
  bankDark: "#8a2a25",  // bank's door, roof edge, cash store frame
  mia: "#E4572E",       // Mia only
  people: "#6B6F7B",    // everyone else
  money: "#2E9E5B",     // notes, coins, cash
  paper: "#FFFDF7", ink: "#1E2229"
};
S.zone = {
  bank:   { x0: 60,  y0: 440,  x1: 660,  y1: 1045 },
  money:  { x0: 690, y0: 440,  x1: 1040, y1: 1045 }, // resting place of houses, shield, central bank
  people: { x0: 40,  y0: 1055, x1: 1040, y1: 1360 }, // street in front of the bank
  labels: { x0: 40,  y0: 90,   x1: 1040, y1: 420 }
};
// Only moving money may cross zones (Mia <-> store <-> loans). It must not stop on a face or on the store's contents.
S.ground = 1045; // foot of the bank and houses; the street runs below it
S.mia = { x: 170, y: 1340, h: 270 };   // start spot, y = feet; the queue forms to the right of the door
S.door = { x: 360, y: 1045 };          // bottom centre of the door; door at most 180 wide, 130 high
S.vault = { x: 180, y: 660, w: 360, h: 230 }; // window into the cash store on the bank front, above the door

} catch (e) { ROLE_ERRORS.sheet = e.message; }
globalThis.SHEET_COL = S.col;
S.events = {"ev_01": {"id": "ev_01", "line": 1, "word": "bank", "owner": "bank", "until": 13, "what": "The blue bank, about 600 wide and 600 high, stands from second 0 with its cash store window showing ten equal stacks of cash, and it shudders once to show it is under threat."}, "ev_02": {"id": "ev_02", "line": 1, "word": "fail", "owner": "labels", "until": 1, "what": "A large label 'CAN IT FAIL?' at the top poses the threat."}, "ev_03": {"id": "ev_03", "line": 2, "word": "puts", "owner": "money", "until": 2, "what": "A note marked 100, about 250 wide, flies from Mia at the lower left into the cash store, showing her money goes into the bank."}, "ev_04": {"id": "ev_04", "line": 2, "word": "keeps", "owner": "bank", "until": 5, "what": "In the store window only one of ten stack places stays filled and nine are empty outlines, showing how little is kept."}, "ev_05": {"id": "ev_05", "line": 2, "word": "lends", "owner": "money", "until": 3, "what": "Nine stacks of notes stream from the store to the right side, showing that 90 is lent out."}, "ev_06": {"id": "ev_06", "line": 3, "word": "works", "owner": "labels", "until": 4, "what": "A label 'KEEPS 10 \u00b7 LENDS 90' appears at the top."}, "ev_07": {"id": "ev_07", "line": 3, "word": "few", "owner": "people", "until": 3, "what": "On the street, one or two people about 260 high calmly receive a note at the door while Mia waits relaxed at the left, showing that few ask at once."}, "ev_08": {"id": "ev_08", "line": 4, "word": "houses", "owner": "money", "until": 8, "what": "In the right zone a house and a shop, together about 340 wide and 500 high, take the lent cash inside and a lock closes on them, showing it cannot come back quickly."}, "ev_09": {"id": "ev_09", "line": 5, "word": "rumour", "owner": "people", "until": 10, "what": "A whisper bubble passes between people on the street, and their faces and Mia's turn worried."}, "ev_10": {"id": "ev_10", "line": 6, "word": "First", "owner": "people", "until": 6, "what": "At the door the first person walks off with a full money bag while the last one, at the right, holds an empty bag about 250 high with its mouth open, showing late comers may get nothing."}, "ev_11": {"id": "ev_11", "line": 7, "word": "hurries", "owner": "people", "until": 10, "what": "Mia, anxious, runs toward the door and several others rush after her, forming a queue along the street to the right."}, "ev_12": {"id": "ev_12", "line": 8, "word": "queue", "owner": "people", "until": 12, "what": "More people with phones see the queue and join until it fills the whole street width, showing the queue itself spreads the panic."}, "ev_13": {"id": "ev_13", "line": 9, "word": "cash", "owner": "bank", "until": 11, "what": "The last stack in the store window vanishes and the store flashes empty."}, "ev_14": {"id": "ev_14", "line": 9, "word": "sells", "owner": "money", "until": 10, "what": "The house and shop get a slashed price tag and shrink away, giving back only a small pile of cash about 250 wide, showing a sale at a loss."}, "ev_15": {"id": "ev_15", "line": 10, "word": "fail", "owner": "bank", "until": 11, "what": "A big crack splits the bank front and a shutter drops over its door, showing even a healthy bank can fail."}, "ev_16": {"id": "ev_16", "line": 11, "word": "insurance", "owner": "money", "until": 11, "what": "A large protective shield with a tick, about 320 wide and 400 high, appears in the right zone holding coins up to a marked limit line, showing the state's promise to repay."}, "ev_17": {"id": "ev_17", "line": 11, "word": "insurance", "owner": "labels", "until": 11, "what": "A label 'DEPOSIT INSURANCE' appears at the top."}, "ev_18": {"id": "ev_18", "line": 12, "word": "central", "owner": "money", "until": 13, "what": "The shield gives way to a central bank cash case, about 320 wide, in the right zone, which sends a thick stream of notes into the bank's store."}, "ev_19": {"id": "ev_19", "line": 12, "word": "lend", "owner": "bank", "until": 13, "what": "The store window fills with stacks, the crack closes and the shutter lifts, showing the loan of cash rescues the bank."}, "ev_20": {"id": "ev_20", "line": 12, "word": "central", "owner": "labels", "until": 12, "what": "A label 'CENTRAL BANK' appears at the top."}, "ev_21": {"id": "ev_21", "line": 13, "word": "Mia", "owner": "people", "until": 13, "what": "Mia, smiling and about 270 high, steps out of the queue to her starting spot while the others calmly walk away, showing nobody needs to run."}, "ev_22": {"id": "ev_22", "line": 13, "word": "reason", "owner": "labels", "until": 13, "what": "A label 'NO REASON TO RUN' appears at the top, answering the opening threat."}};
S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };
const __d = {}, __top = {};
{ const at0 = Pen.prototype.at; Pen.prototype.at = function (o, draw) { const e = o && typeof o === 'object' && S.events[o.id]; if (e && (this.t < S.ev(o.id) - 0.25 || this.t > line(Math.min(TIMES.lines.length, e.until || e.line)).e + 0.35)) return; return at0.call(this, o, draw); }; }
try { (() => {
function draw(g, t) {
  // the bank building: visible from second 0, shudders once when the threat is named
  const shake = bump(t, S.ev("ev_01"), 0.6) * Math.sin(t * 60) * 6;
  g.at({ id: "bank", x: shake, y: 0 }, g => {
    g.rect(360, 740, 600, 600, { fill: S.col.bank, round: 14 });
    g.rect(360, 470, 600, 60, { fill: S.col.bankDark, round: 8 });
    g.rect(360, 1045, 600, 20, { fill: S.col.bankDark, line: 0 });
    // the door, centre (360, 980), 180 x 130
    g.rect(360, 980, 180, 130, { fill: S.col.paper, line: 4, color: S.col.bankDark, round: 6 });
  });

  // stack fill for the nine lent places: 1 = full, 0 = gone
  // full until ev_04, shrinks to an outline at ev_04, refills at ev_19
  const k1 = ease(t, S.ev("ev_04"), S.ev("ev_04") + 0.3);
  const k2 = ease(t, S.ev("ev_19"), S.ev("ev_19") + 0.6);
  const fillLent = Math.max(0, Math.min(1, 1 - k1 + k2));

  // cash store window, centre (360, 775), 360 x 230, with ten stack places
  g.at({ id: "ev_01", x: shake, y: 0 }, g => {
    g.rect(360, 775, 360, 230, { fill: S.col.paper, line: 4, color: S.col.bankDark });
    for (let i = 0; i < 10; i++) {
      const col = i % 5, row = Math.floor(i / 5);
      const sx = 210 + col * 60, sy = 700 + row * 110;
      const f = i === 0 ? 1 : fillLent;
      if (f <= 0.02) continue;
      const h = 70 * f;
      g.rect(sx, sy + 35 - h / 2, 44, h, { fill: S.col.money, round: 4, line: 0 });
    }
  });

  // ev_04: nine stack places become empty outlines, only one stays filled
  g.at({ id: "ev_04" }, g => {
    for (let i = 1; i < 10; i++) {
      const col = i % 5, row = Math.floor(i / 5);
      const x = 210 + col * 60, y = 700 + row * 110;
      g.rect(x, y, 44, 70, { fill: S.col.paper, line: 3, color: S.col.bankDark, round: 4 });
    }
  });

  // ev_13: the store flashes empty, its frame flares; the last stack is gone
  g.at({ id: "ev_13" }, g => {
    const k = ease(t, S.ev("ev_13"), S.ev("ev_13") + 0.25);
    g.rect(360, 775, 360, 230, { fill: S.col.paper, line: 3 + 5 * k, color: S.col.bankDark, round: 6 });
  });

  // ev_15: a crack splits the front and a shutter drops over the door
  g.at({ id: "ev_15" }, g => {
    const k = ease(t, S.ev("ev_15") - 0.25, S.ev("ev_15") + 0.6);
    g.line([[420, 760], [470, 880], [440, 960], [500, 1040]], { w: 10, color: S.col.bankDark, draw: k });
    g.rect(360, 915 + 65 * k, 180, 130 * k, { fill: S.col.bankDark, round: 6 });
  });

  // ev_19: the crack closes and the shutter lifts; the store refills on ev_01
  g.at({ id: "ev_19" }, g => {
    const k = ease(t, S.ev("ev_19") - 0.25, S.ev("ev_19") + 0.6);
    g.line([[420, 760], [470, 880], [440, 960], [500, 1040]], { w: 10, color: S.col.bankDark, draw: 1 - k });
    g.rect(360, 915 + 65 * (1 - k), 180, 130 * (1 - k), { fill: S.col.bankDark, round: 6 });
  });
}

if (typeof draw === 'function') __d["bank"] = draw; if (typeof drawTop === 'function') __top["bank"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bank"] = e.message; }
try { (() => {
function draw(g, t) {
  const C = S.col;

  // ---- Mia: visible through the whole video ----
  g.at({ id: "mia" }, g => {
    const worried = during(t, S.ev("ev_09") - 0.25, S.ev("ev_12") + 0.5);
    const mood = worried ? "worried" : (t > S.ev("ev_21") - 0.25 ? "happy" : "calm");
    const hurry = ease(t, S.ev("ev_11"), S.ev("ev_11") + 0.6);
    const x = mix(S.mia.x, 520, hurry);
    const y = S.mia.y;
    const wait = t >= S.ev("ev_21") - 0.25 ? ease(t, S.ev("ev_21") - 0.25, S.ev("ev_21") + 0.6) : 0;
    const finalX = mix(x, S.mia.x, wait);
    alive(g, {
      id: "mia_body",
      x: finalX, y, w: 170, h: 215, legs: 80,
      limb: C.mia, shirt: C.mia,
      faceAt: [0, 34],
      do: [
        shiver(worried ? 1 : 0, t),
        cheer(wait, t)
      ],
      face: { mood }
    }, g2 => g2.drop(0, 0, 86));
  });

  // ---- Others: queue, street, houses (people zone only) ----
  g.at({ id: "people" }, g => {
    // ev_07: few people at the door, calm
    g.at({ id: "ev_07" }, g2 => {
      const k = ease(t, S.ev("ev_07") - 0.25, S.ev("ev_07") + 0.5);
      alive(g2, { id: "p_a", x: mix(580, 620, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "calm" } }, g3 => g3.drop(0, 0, 86));
      alive(g2, { id: "p_b", x: mix(680, 720, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "calm" } }, g3 => g3.drop(0, 0, 86));
    });

    // ev_09: rumour, faces turn worried
    g.at({ id: "ev_09" }, g2 => {
      const k = ease(t, S.ev("ev_09") - 0.25, S.ev("ev_09") + 0.6);
      alive(g2, { id: "r_a", x: mix(540, 560, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "worried" } }, g3 => g3.drop(0, 0, 86));
      alive(g2, { id: "r_b", x: mix(780, 760, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "worried" } }, g3 => g3.drop(0, 0, 86));
      g2.bubble(660, 1180, 220, 110, [660, 1240], ease(t, S.ev("ev_09"), S.ev("ev_09") + 0.4), g3 => {}, { think: false });
    });

    // ev_10: first walks off with full bag, last has empty bag
    g.at({ id: "ev_10" }, g2 => {
      const walk = ease(t, S.ev("ev_10"), S.ev("ev_10") + 1.5);
      alive(g2, { id: "first", x: mix(420, 340, walk), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], hold: g3 => {}, face: { mood: "happy" } }, g3 => g3.drop(0, 0, 86));
      alive(g2, { id: "last", x: 930, y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "sad" } }, g3 => g3.drop(0, 0, 86));
    });

    // ev_11: others rush after Mia, forming a queue to the right
    g.at({ id: "ev_11" }, g2 => {
      const k = ease(t, S.ev("ev_11") - 0.25, S.ev("ev_11") + 0.6);
      for (let i = 0; i < 4; i++) {
        const x = mix(300 + i * 40, 560 + i * 110, k);
        alive(g2, { id: "q" + i, x, y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "worried" } }, g3 => g3.drop(0, 0, 86));
      }
    });

    // ev_12: queue spreads as more join with phones
    g.at({ id: "ev_12" }, g2 => {
      for (let i = 0; i < 6; i++) {
        const a = S.ev("ev_12") + i * 0.1;
        const kk = ease(t, a - 0.25, a + 0.4);
        const x = mix(300 + i * 130 - 80, 300 + i * 130, kk);
        alive(g2, { id: "j" + i, x, y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "worried" } }, g3 => g3.drop(0, 0, 86));
      }
    });

    // ev_21: others calmly walk away (kept inside the street, right edge under 1040)
    g.at({ id: "ev_21" }, g2 => {
      const k = ease(t, S.ev("ev_21"), S.ev("ev_21") + 1.2);
      alive(g2, { id: "c_a", x: mix(640, 880, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "calm" } }, g3 => g3.drop(0, 0, 86));
      alive(g2, { id: "c_b", x: mix(700, 940, k), y: 1300, w: 170, h: 215, legs: 80, limb: C.people, faceAt: [0, 34], face: { mood: "calm" } }, g3 => g3.drop(0, 0, 86));
    });
  });
}

if (typeof draw === 'function') __d["people"] = draw; if (typeof drawTop === 'function') __top["people"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["people"] = e.message; }
try { (() => {
function draw(g, t) {
  // ev_03: Mia's note flies into the bank's cash store
  g.at({ id: "ev_03" }, g => {
    const k = ease(t, S.ev("ev_03"), S.ev("ev_03") + 0.6);
    const x = mix(S.mia.x + 120, S.vault.x, k);
    const y = mix(S.mia.y - 150, S.vault.y, k);
    g.rect(x, y, 250, 120, { fill: S.col.money, round: 14 });
    g.text("100", x, y, { size: 80, color: S.col.paper });
  });

  // ev_05: nine stacks stream from the store to the right side
  g.at({ id: "ev_05" }, g => {
    for (let i = 0; i < 9; i++) {
      const k = ease(t, S.ev("ev_05") + i * 0.12, S.ev("ev_05") + i * 0.12 + 0.6);
      const x = mix(S.vault.x + 120, 860, k);
      const y = mix(S.vault.y + 40 + i * 6, 720 + i * 30, k);
      g.rect(x, y, 90, 40, { fill: S.col.money, round: 8 });
    }
  });

  // ev_08: lent cash goes into houses and a lock closes on them
  g.at({ id: "ev_08" }, g => {
    const k = ease(t, S.ev("ev_08"), S.ev("ev_08") + 0.6);
    const lock = ease(t, S.ev("ev_08") + 0.8, S.ev("ev_08") + 1.4);
    g.rect(800, 800, 180, 260, { fill: S.col.people, round: 10 });
    g.rect(915, 860, 150, 200, { fill: S.col.bankDark, round: 10 });
    g.rect(800, 810, 340 * k + 1, 20, { fill: S.col.money, round: 6, line: 0 });
    g.circle(860, 900, 18 * lock + 6, { fill: S.col.ink });
  });

  // ev_14: house and shop shrink and sell at a loss
  g.at({ id: "ev_14" }, g => {
    const k = ease(t, S.ev("ev_14"), S.ev("ev_14") + 0.8);
    const s = mix(1, 0.2, k);
    g.at({ x: 860, y: 900, s }, g => {
      g.rect(-90, -130, 180, 260, { fill: S.col.people, round: 10 });
      g.rect(55, -70, 150, 200, { fill: S.col.bankDark, round: 10 });
    });
    const tag = ease(t, S.ev("ev_14") + 0.4, S.ev("ev_14") + 0.9);
    g.rect(860, 740, 120, 50, { fill: "#D9534F", round: 8 });
    g.text("SOLD LOW", 860, 740, { size: 44 * tag + 2, color: S.col.paper });
    g.rect(860, 900, 250 * k + 10, 120, { fill: S.col.money, round: 14, line: 0 });
  });

  // ev_16: protective shield with tick and limit line
  g.at({ id: "ev_16" }, g => {
    const k = ease(t, S.ev("ev_16"), S.ev("ev_16") + 0.6);
    g.at({ x: 860, y: 850, s: k }, g => {
      g.shape([[-160, -200], [160, -200], [160, 60], [0, 200], [-160, 60]], { fill: S.col.bankDark });
      g.line([[-120, 0], [120, 0]], { w: 6, color: S.col.paper, dash: [14, 10] });
      g.tick(0, -60, 50, 1);
      g.circle(-70, 40, 22, { fill: S.col.money });
      g.circle(0, 60, 22, { fill: S.col.money });
      g.circle(70, 40, 22, { fill: S.col.money });
    });
  });

  // ev_18: central bank cash case sends notes into the bank's store
  g.at({ id: "ev_18" }, g => {
    const k = ease(t, S.ev("ev_18"), S.ev("ev_18") + 0.6);
    g.at({ x: 860, y: 850, s: 1 }, g => {
      g.rect(-160, -110, 320, 220, { fill: S.col.bankDark, round: 16 });
      g.rect(-120, -70, 240, 40, { fill: S.col.money, round: 8 });
    });
    for (let i = 0; i < 6; i++) {
      const j = ease(t, S.ev("ev_18") + i * 0.1, S.ev("ev_18") + i * 0.1 + 0.6);
      const x = mix(780, S.vault.x + 150, j);
      const y = mix(820 - i * 12, S.vault.y + 40 + i * 8, j);
      g.rect(x, y, 80, 36, { fill: S.col.money, round: 8 });
    }
  });

  // ev_19: store window fills, crack closes, shutter lifts
  g.at({ id: "ev_19" }, g => {
    const k = ease(t, S.ev("ev_19"), S.ev("ev_19") + 0.8);
    for (let i = 0; i < 10; i++) {
      const row = Math.floor(i / 5);
      const col = i % 5;
      g.rect(S.vault.x - 140 + col * 70, S.vault.y - 50 + row * 60, 56, 40, { fill: S.col.money, round: 6, line: 0, alpha: k });
    }
    g.rect(S.door.x, S.door.y - 60 + 130 * k, 180, 130 * (1 - k) + 2, { fill: S.col.bankDark, round: 6 });
  });
}

function drawTop(g, t) {
  // ev_03 and others: money stacks in the store window are shown by bank owner; drawTop reserved for money overlays
}

if (typeof draw === 'function') __d["money"] = draw; if (typeof drawTop === 'function') __top["money"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["money"] = e.message; }
try { (() => {
function draw(g, t) {}

function drawTop(g, t) {
  const C = S.col;
  const show = (id, str, size, until) => {
    const a = S.ev(id);
    const b = until !== undefined ? S.ev(until) : null;
    const grow = 0.9 + 0.1 * ease(t, a, a + 0.6);
    g.at({ id, x: 540, y: 260 }, g => {
      g.text(str, 0, 0, { size, color: C.ink, plate: C.paper, s: Math.max(0.01, grow) });
    });
  };
  show("ev_02", "CAN IT FAIL?", 110);
  show("ev_06", "KEEPS 10 · LENDS 90", 80);
  show("ev_17", "DEPOSIT INSURANCE", 80);
  show("ev_20", "CENTRAL BANK", 120);
  show("ev_22", "NO REASON TO RUN", 90);
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, TIMES.length, (g, t) => { g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of ["bank", "people", "money", "labels"]) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; } finally { g.c.restore(); } } });
