globalThis.ROLE_ERRORS = {};
const S = { col: {}, zone: {} };
try {
S.col = {
  bg: '#FFF4E0', ground: '#D9C4A0',
  bank: '#2F6BD8',      // bank building's main fill; nobody else uses this blue
  bankDark: '#1B3F85',
  mia: '#E8503A',       // Mia only
  people: '#6B5B8A',    // the others only
  money: '#2FA66A',     // coins, notes, cash in the vault
  paper: '#FFFFFF', ink: '#1E1E28'
};
S.ground = 1120;        // bank base, Mia's feet and the queue all stand on this line
S.zone = {
  bank:   {x0: 40,  y0: 440, x1: 600,  y1: 1120}, // whole building, roof to ground
  people: {x0: 560, y0: 830, x1: 1040, y1: 1140}, // Mia and the queue
  money:  {x0: 620, y0: 440, x1: 1040, y1: 800},  // loans, house, business, central bank, protection
  labels: {x0: 40,  y0: 90,  x1: 1040, y1: 420}   // text and numbers only here
};
S.door = {x: 510, y: 1120};   // x = door centre, y = door bottom; door about 110 wide, 210 high
S.vault = {x: 90, y: 800, w: 310, h: 260};  // top-left corner; a window into the bank's cash
S.mia = {x: 640, y: 1120, h: 270};  // x = centre, y = feet; home spot and head of the queue
// Queue: starts at Mia's spot by the door and grows RIGHT, feet on S.ground, others h 210..250,
// all inside x <= 1040. When Mia "joins the line" she may stand a few places back.
// Cash IN the vault (filling, emptying): bank role only. Money role never draws inside S.vault.
// Money in flight may leave its zone: Mia <-> door <-> vault, vault -> loan house/business,
// central bank -> vault. It starts or ends at the vault's right edge (x 400, y 930).
// Flying money stays below y 440 and clear of Mia's face. Resting objects stay in zone.money.
// Below y 1140 to 1360: plain ground; money role may show assets sold off there.
// No role except labels writes words or digits (coins and notes carry none).

} catch (e) { ROLE_ERRORS.sheet = e.message; }
globalThis.SHEET_COL = S.col;
S.events = {"ev_01": {"id": "ev_01", "line": 1, "word": "ten", "owner": "money", "what": "Ten coins stay in the bank's cash store while ninety coins drift out."}, "ev_02": {"id": "ev_02", "line": 2, "word": "Mia", "owner": "people", "what": "Mia walks in and deposits a stack of coins."}, "ev_03": {"id": "ev_03", "line": 2, "word": "lends", "owner": "money", "what": "Ninety coins leave the bank as a loan to a business."}, "ev_04": {"id": "ev_04", "line": 2, "word": "100", "owner": "labels", "what": "A label reads 100 above Mia's stack."}, "ev_05": {"id": "ev_05", "line": 3, "word": "house", "owner": "money", "what": "Coins slide into a house and stay there, locked in place."}, "ev_06": {"id": "ev_06", "line": 3, "word": "back", "owner": "people", "what": "Mia reaches for her money, and her hand stops short."}, "ev_07": {"id": "ev_07", "line": 4, "word": "sits", "owner": "money", "what": "The ninety coins sit locked inside a business building."}, "ev_08": {"id": "ev_08", "line": 5, "word": "rumour", "owner": "labels", "what": "A speech bubble reads: the bank may fail."}, "ev_09": {"id": "ev_09", "line": 5, "word": "enough", "owner": "bank", "what": "The cash store shows only a few coins, not enough."}, "ev_10": {"id": "ev_10", "line": 6, "word": "first", "owner": "people", "what": "The first people at the counter receive full stacks."}, "ev_11": {"id": "ev_11", "line": 6, "word": "later", "owner": "people", "what": "Later people get empty hands."}, "ev_12": {"id": "ev_12", "line": 7, "word": "hurries", "owner": "people", "what": "Everyone runs to the door, Mia among them."}, "ev_13": {"id": "ev_13", "line": 7, "word": "growing", "owner": "people", "what": "The line at the door grows longer and longer."}, "ev_14": {"id": "ev_14", "line": 8, "word": "news", "owner": "labels", "what": "A headline BANK RUN flashes on a screen."}, "ev_15": {"id": "ev_15", "line": 8, "word": "join", "owner": "people", "what": "Passers-by see the line and walk over to join."}, "ev_16": {"id": "ev_16", "line": 9, "word": "assets", "owner": "money", "what": "The bank sells its houses cheaply, at a loss."}, "ev_17": {"id": "ev_17", "line": 10, "word": "healthy", "owner": "bank", "what": "The building looks solid, then its door slams shut."}, "ev_18": {"id": "ev_18", "line": 10, "word": "nothing", "owner": "people", "what": "Mia leaves the counter with empty hands."}, "ev_19": {"id": "ev_19", "line": 11, "word": "limit", "owner": "labels", "what": "A label marks a ceiling on the repayment amount."}, "ev_20": {"id": "ev_20", "line": 11, "word": "central", "owner": "money", "what": "A central bank's cash pours in to refill the store."}, "ev_21": {"id": "ev_21", "line": 12, "word": "reason", "owner": "people", "what": "Mia calmly keeps her money, with no reason to run."}};
S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };
const __d = {}, __top = {};
try { (() => {
function draw(g, t) {
  // bank building: always visible from second 0
  g.at({ id: "bank" }, g => {
    g.rect(340, 780, 500, 680, { fill: S.col.bank, round: 14 });
    g.shape([[120, 440], [340, 300], [840, 300], [1060, 440]], { fill: S.col.bankDark });
    g.rect(340, 780, 500, 40, { fill: S.col.bankDark });
    g.rect(340, 1000, 540, 40, { fill: S.col.bankDark });
    g.rect(S.door.x, 1120 - 105, 110, 210, { fill: S.col.bankDark, round: 8 });
  });

  // cash store inside the vault window: fills and empties
  g.at({ id: "store" }, g => {
    g.rect(S.vault.x + S.vault.w / 2, S.vault.y + S.vault.h / 2, S.vault.w, S.vault.h, { fill: S.col.paper, round: 10, line: 0 });
    const level = 1 - (0.9 * lin(t, S.ev("ev_01") - .25, S.ev("ev_03") + .25) * 0 + 0.9 * ease(t, S.ev("ev_03") - .25, S.ev("ev_03") + .25));
    level;
  });

  // ev_09: cash store shows only a few coins
  g.at({ id: "ev_09" }, g => {
    if (t < S.ev("ev_09") - .25) return;
    const k = pop(t, S.ev("ev_09") - .25);
    g.rect(S.vault.x + S.vault.w / 2, S.vault.y + S.vault.h - 40, S.vault.w - 40, 60 * k, { fill: S.col.money, round: 6 });
  });

  // ev_16: bank sells assets at a loss (cash flows out, houses sold)
  g.at({ id: "ev_16" }, g => {
    if (t < S.ev("ev_16") - .25) return;
    const k = ease(t, S.ev("ev_16") - .25, S.ev("ev_16") + .6);
    g.rect(S.zone.money.x1 - 80, 620, 140, 90, { fill: S.col.bankDark, round: 8 });
    g.circle(S.zone.money.x1 - 80, 620, 20 * k, { fill: S.col.money });
  });

  // ev_17: building looks solid, then door slams shut
  g.at({ id: "ev_17" }, g => {
    if (t < S.ev("ev_17") - .25) return;
    const k = out(t, S.ev("ev_17"), S.ev("ev_17") + .4);
    g.rect(S.door.x, 1120 - 105, 110, 210 * (1 - k), { fill: S.col.bankDark, round: 8 });
  });

  // ev_20: central bank cash refills the store
  g.at({ id: "ev_20" }, g => {
    if (t < S.ev("ev_20") - .25) return;
    const k = ease(t, S.ev("ev_20") - .25, S.ev("ev_20") + .8);
    g.rect(S.vault.x + S.vault.w / 2, S.vault.y + S.vault.h - 40, S.vault.w - 40, 60 + 160 * k, { fill: S.col.money, round: 6 });
  });
}

if (typeof draw === 'function') __d["bank"] = draw; if (typeof drawTop === 'function') __top["bank"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bank"] = e.message; }
try { (() => {
function draw(g, t) {
  const live = id => t >= S.ev(id) - .25;
  const runK = ease(t, S.ev("ev_12"), S.ev("ev_12") + .6);
  const runX = S.mia.x - 20 * runK;
  const leaveK = ease(t, S.ev("ev_18"), S.ev("ev_18") + .9);
  const backK = ease(t, S.ev("ev_21"), S.ev("ev_21") + .8);
  const moodAt = t < S.ev("ev_05") ? "calm" : t < S.ev("ev_10") ? "worried" : "scared";

  // Mia's reach: first points at the door (ev_02), then reaches toward the vault
  // and her hand stops short (ev_06)
  const doorK = ease(t, S.ev("ev_02"), S.ev("ev_02") + .6);
  const reachK = ease(t, S.ev("ev_06"), S.ev("ev_06") + .6);
  const miaPoint = t < S.ev("ev_06")
    ? point(doorK, [S.door.x, 900])
    : point(reachK * .5, [420, 930]);

  // Mia at her home spot, the whole video until she leaves the counter (ev_18)
  if (t < S.ev("ev_18") - .25) {
    man(g, {
      id: "mia",
      x: runX,
      y: S.mia.y,
      h: S.mia.h,
      shirt: S.col.mia,
      hair: "#3a2a20",
      skin: "#f2c9a0",
      style: "long",
      face: { mood: moodAt, talk: talking(t, line(2).s, line(2).e) },
      do: [miaPoint]
    });
  }

  // Group "people": a calm watcher at the far end, always there
  g.at({ id: "people" }, g => {
    man(g, {
      id: "watcher",
      x: 1030,
      y: S.ground,
      h: 230,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "calm", talk: null },
      do: [wavePose(0, t)]
    });
  });

  // ev_02: Mia deposits a stack of coins
  g.at({ id: "ev_02" }, g => {
    if (!live("ev_02")) return;
    const x = mix(S.mia.x + 50, 580, ease(t, S.ev("ev_02"), S.ev("ev_02") + .8));
    for (let i = 0; i < 5; i++) {
      g.circle(x, 1000 - i * 18, 20, { fill: S.col.money, line: 0 });
    }
  });

  // ev_06: Mia reaches for her money, and her hand stops short
  g.at({ id: "ev_06" }, g => {
    if (!live("ev_06")) return;
    const k = ease(t, S.ev("ev_06"), S.ev("ev_06") + .6);
    g.circle(mix(S.mia.x - 40, 470, k), mix(960, 930, k), 14, { fill: S.col.money, line: 0 });
  });

  // ev_10: the first people at the counter receive full stacks of coins
  g.at({ id: "ev_10" }, g => {
    if (!live("ev_10")) return;
    [740, 792].forEach(x => {
      for (let i = 0; i < 4; i++) {
        g.circle(x + 28, 1100 - i * 16, 18, { fill: S.col.money, line: 0 });
      }
    });
  });

  // ev_11: later people get empty hands
  g.at({ id: "ev_11" }, g => {
    if (!live("ev_11")) return;
    man(g, {
      id: "later0",
      x: 844,
      y: S.ground,
      h: 235,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "sad", talk: null },
      do: [shrug(1)]
    });
    man(g, {
      id: "later1",
      x: 896,
      y: S.ground,
      h: 235,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "sad", talk: null },
      do: [shrug(1)]
    });
  });

  // ev_12: everyone runs to the door, Mia among them
  g.at({ id: "ev_12" }, g => {
    if (!live("ev_12")) return;
    const k = ease(t, S.ev("ev_12"), S.ev("ev_12") + .8);
    man(g, {
      id: "run0",
      x: mix(1040, 555, k),
      y: S.ground,
      h: 230,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "scared", talk: null },
      do: [push(k, t)]
    });
    man(g, {
      id: "run1",
      x: mix(1000, 600, k),
      y: S.ground,
      h: 230,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "scared", talk: null },
      do: [push(k, t)]
    });
  });

  // ev_13: the line at the door grows longer
  g.at({ id: "ev_13" }, g => {
    if (!live("ev_13")) return;
    man(g, {
      id: "grow0",
      x: 1000,
      y: S.ground,
      h: 240,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "worried", talk: null },
      do: [wavePose(0, t)]
    });
  });

  // ev_18: Mia leaves the counter with empty hands
  g.at({ id: "ev_18" }, g => {
    if (!live("ev_18")) return;
    man(g, {
      id: "mia_leave",
      x: runX + 120 * leaveK - 120 * backK,
      y: S.ground,
      h: 270,
      shirt: S.col.mia,
      hair: "#3a2a20",
      skin: "#f2c9a0",
      style: "long",
      face: { mood: backK > .5 ? "calm" : "sad", talk: null },
      do: [shrug(leaveK * (1 - backK))]
    });
  });

  // ev_21: Mia calmly keeps her money, with no reason to run
  g.at({ id: "ev_21" }, g => {
    if (!live("ev_21")) return;
    g.tick(800, 900, 40, pop(t, S.ev("ev_21")));
  });
}

function drawTop(g, t) {
  const live = id => t >= S.ev(id) - .25;

  // ev_15: passers-by see the line and walk over to join
  g.at({ id: "ev_15" }, g => {
    if (!live("ev_15")) return;
    const k = ease(t, S.ev("ev_15"), S.ev("ev_15") + .8);
    man(g, {
      id: "passer",
      x: mix(1040, 1010, k),
      y: S.ground,
      h: 230,
      shirt: S.col.people,
      hair: "#2a2030",
      skin: "#e8b890",
      style: "short",
      face: { mood: "shocked", talk: null },
      do: [wavePose(k, t)]
    });
  });
}

if (typeof draw === 'function') __d["people"] = draw; if (typeof drawTop === 'function') __top["people"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["people"] = e.message; }
try { (() => {
function draw(g, t) {
  // ev_01: ten coins stay, ninety drift out (line 1)
  g.at({ id: "ev_01" }, g => {
    if (t < S.ev("ev_01") - .25) return;
    const k = ease(t, S.ev("ev_01") - .25, S.ev("ev_01") + .6);
    for (let i = 0; i < 10; i++) {
      g.circle(120 + (i % 5) * 60, 700 + Math.floor(i / 5) * 60, 22, { fill: S.col.money, line: 0 });
    }
    for (let i = 0; i < 9; i++) {
      const dx = mix(0, 260 + (i % 3) * 40, k), dy = mix(0, -120 + (i % 4) * 40, k);
      g.circle(380 + dx + (i % 3) * 30, 800 + dy + Math.floor(i / 3) * 40, 20, { fill: S.col.money, line: 0 });
    }
  });

  // ev_03: ninety coins leave the bank as a loan to a business (line 2)
  g.at({ id: "ev_03" }, g => {
    const k = ease(t, S.ev("ev_03") - .25, S.ev("ev_03") + .8);
    if (t < S.ev("ev_03") - .25) return;
    for (let i = 0; i < 9; i++) {
      const p = mix([400, 880], [760, 620], k);
      g.circle(p[0] + (i % 3) * 26 - 26, p[1] + Math.floor(i / 3) * 26 - 26, 18, { fill: S.col.money, line: 0 });
    }
    g.rect(800, 560, 200, 150, { fill: S.col.bankDark, round: 8 });
    g.rect(800, 500, 200, 40, { fill: S.col.bank, round: 6 });
  });

  // ev_05: coins slide into a house and stay locked there (line 3)
  g.at({ id: "ev_05" }, g => {
    if (t < S.ev("ev_05") - .25) return;
    const k = ease(t, S.ev("ev_05") - .25, S.ev("ev_05") + .6);
    g.shape([[626, 695], [690, 655], [754, 695]], { fill: S.col.bank });
    g.rect(690, 740, 116, 90, { fill: S.col.bankDark, round: 6 });
    for (let i = 0; i < 9; i++) {
      const p = mix([400, 930], [690 + (i % 3) * 24 - 24, 760 + Math.floor(i / 3) * 24 - 12], clamp(k * 1.2 - i * .06, 0, 1));
      g.circle(p[0], p[1], 18, { fill: S.col.money, line: 0 });
    }
  });

  // ev_07: ninety coins sit locked inside a business building (line 4)
  g.at({ id: "ev_07" }, g => {
    const k = land(t, "sits", "ease", .4);
    if (t < S.ev("ev_07") - .25) return;
    g.rect(800, 560, 200, 150, { fill: S.col.bankDark, round: 8 });
    g.rect(800, 500, 200, 40, { fill: S.col.bank, round: 6 });
    g.rect(800, 600, 150, 40, { fill: S.col.bank, round: 4, line: 0 });
    for (let i = 0; i < 9; i++) {
      g.circle(760 + (i % 3) * 26, 660 + Math.floor(i / 3) * 26, 18, { fill: S.col.money, line: 0, alpha: k });
    }
  });

  // ev_16: bank sells its houses cheaply, at a loss (line 9)
  g.at({ id: "ev_16" }, g => {
    const k = ease(t, S.ev("ev_16") - .25, S.ev("ev_16") + .6);
    if (t < S.ev("ev_16") - .25) return;
    const x = mix(640, 820, k);
    g.rect(x, 1000, 90, 120, { fill: S.col.bankDark, round: 6 });
    g.rect(x + 160, 1000, 90, 120, { fill: S.col.bankDark, round: 6 });
    g.rect(x + 80, 1040, 4, 4, { fill: S.col.money, line: 0 });
    for (let i = 0; i < 6; i++) {
      g.circle(560 + i * 70, 960 + (i % 2) * 40 - k * 30, 20, { fill: S.col.money, line: 0 });
    }
  });

  // ev_20: central bank's cash pours in to refill the store (line 11)
  g.at({ id: "ev_20" }, g => {
    const k = ease(t, S.ev("ev_20") - .25, S.ev("ev_20") + .8);
    if (t < S.ev("ev_20") - .25) return;
    for (let i = 0; i < 12; i++) {
      const start = [1000, 460], end = [400, 930];
      const p = mix(start, end, clamp(k * 1.2 - i * .06, 0, 1));
      g.circle(p[0] + (i % 4) * 14, p[1] + Math.floor(i / 4) * 14, 18, { fill: S.col.money, line: 0 });
    }
    g.rect(640, 450, 180, 110, { fill: S.col.bankDark, round: 10 });
  });
}

if (typeof draw === 'function') __d["money"] = draw; if (typeof drawTop === 'function') __top["money"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["money"] = e.message; }
try { (() => {
function draw(g, t) {
  g.at({ id: "ev_04" }, g => {
    if (during(t, S.ev("ev_04"), line(3).s))
      g.label("100 coins", [640, 820], [-60, -420], { at: S.ev("ev_04") });
  });

  g.at({ id: "ev_08" }, g => {
    if (during(t, S.ev("ev_08"), line(6).s))
      g.bubble(520, 240, 440, 130, [560, 330], pop(t, S.ev("ev_08")), g =>
        g.text("the bank may fail", 0, 0, { size: 44, color: S.col.ink }));
  });

  g.at({ id: "ev_14" }, g => {
    if (during(t, S.ev("ev_14"), line(9).s))
      g.title(["BANK RUN"], 540, 250, { size: 120, color: S.col.ink, flash: true });
  });

  g.at({ id: "ev_19" }, g => {
    if (t >= S.ev("ev_19")) {
      g.line([[620, 380], [1000, 380]], {
        w: 8, color: S.col.ink, dash: [20, 16], draw: ease(t, S.ev("ev_19"), S.ev("ev_19") + .6), soft: true
      });
      g.label("ceiling", [1000, 380], [-150, -70], { at: S.ev("ev_19") });
    }
  });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, TIMES.length, (g, t) => { g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of ["bank", "people", "money", "labels"]) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; } finally { g.c.restore(); } } });
