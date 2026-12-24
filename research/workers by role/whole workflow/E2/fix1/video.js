globalThis.ROLE_ERRORS = {};
const S = { col: {}, zone: {} };
try {
S.col = {
  bg: "#F4EBD9", ground: "#C9B79A",
  bank: "#2457A6",      // bank building ONLY
  bankDark: "#163866",  // bank's door, store frame, cracks
  mia: "#E4572E",       // Mia's clothes ONLY
  people: "#6B5B7B",    // everyone else
  money: "#2E9E5B",     // coins, notes, cash stacks
  paper: "#FFFDF7", ink: "#1E1B18"
};
S.zone = {
  bank:   { x0: 60,  y0: 440,  x1: 660,  y1: 1000 }, // left and middle
  money:  { x0: 690, y0: 440,  x1: 1040, y1: 1000 }, // right column: houses, business, protection, central cash
  people: { x0: 40,  y0: 1010, x1: 1040, y1: 1360 }, // pavement in front of the bank; heads stay below y 1010
  labels: { x0: 40,  y0: 90,   x1: 1040, y1: 420 }
};
// Only MOVING money may cross zones (Mia -> door -> store, store -> right column, right -> store).
S.mia = { x: 170, y: 1310, h: 280 };          // y = her feet; her starting place, left of the queue
S.door = { x: 360, y: 1000 };                 // bottom centre of the door; door about 100 wide, 110 high
S.vault = { x: 200, y: 680, w: 320, h: 190 }; // x,y = top left; cash store seen as a window above the door
S.ground = 1000;                              // base of bank and houses; pavement lies below it
// The queue starts just below the door and runs to the right along the pavement.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
globalThis.SHEET_COL = S.col;
S.events = {"ev_01": {"id": "ev_01", "line": 1, "word": "die", "owner": "bank", "until": 1, "what": "The big blue bank, about 560 wide, standing bright on the left, suddenly shudders, goes dim and shows a crack, then recovers as the line ends, so the viewer fears it can die."}, "ev_02": {"id": "ev_02", "line": 2, "word": "100", "owner": "money", "until": 2, "what": "A large bundle of notes, about 250 wide, flies from Mia at bottom left through the door into the cash store: her 100 goes into the bank."}, "ev_03": {"id": "ev_03", "line": 2, "word": "keeps", "owner": "bank", "until": 3, "what": "The cash store window, 320 wide, shows ten slots with only one filled by a small stack: the bank keeps a tenth."}, "ev_04": {"id": "ev_04", "line": 2, "word": "10", "owner": "labels", "until": 2, "what": "A large label at the top reads KEEPS 10."}, "ev_05": {"id": "ev_05", "line": 3, "word": "sits", "owner": "money", "until": 5, "what": "A thick stream of nine bundles leaves the store to the right column and becomes a house above and a shop below, each about 260 wide: the money sits in them."}, "ev_06": {"id": "ev_06", "line": 3, "word": "house", "owner": "labels", "until": 3, "what": "A large label at the top reads SITS IN A HOUSE."}, "ev_07": {"id": "ev_07", "line": 4, "word": "few", "owner": "people", "until": 4, "what": "Only two calm people, about 270 tall, walk to the door on the pavement and leave content while Mia waits relaxed: only a few ask at once."}, "ev_08": {"id": "ev_08", "line": 5, "word": "back", "owner": "money", "until": 5, "what": "A big padlock snaps onto the house and the shop in the right column, and a coin tugging toward the bank springs back: the money is stuck there."}, "ev_09": {"id": "ev_09", "line": 6, "word": "bad", "owner": "people", "until": 6, "what": "A dark storm-like rumour bubble, about 300 wide, with a lightning shape and no words, passes over several people in the pavement zone; they and Mia turn worried."}, "ev_10": {"id": "ev_10", "line": 7, "word": "first", "owner": "people", "until": 13, "what": "A queue of people forms from below the door to the right; the front one comes away happy and those at the back look anxious."}, "ev_11": {"id": "ev_11", "line": 7, "word": "everything", "owner": "money", "until": 7, "what": "A fat bag of cash, about 250 wide, comes out of the door to the front person and leaves with them to the right: the first get all of it."}, "ev_12": {"id": "ev_12", "line": 8, "word": "hurries", "owner": "people", "until": 13, "what": "Mia, alarmed, dashes from the left into the queue with speed lines and others run in behind her: everybody hurries."}, "ev_13": {"id": "ev_13", "line": 9, "word": "queue", "owner": "people", "until": 13, "what": "Newcomers at the right edge point at the queue and join it until it fills the pavement width, packed in two rows: the queue itself draws more people."}, "ev_14": {"id": "ev_14", "line": 9, "word": "news", "owner": "labels", "until": 10, "what": "A large label at the top reads BANK RUN."}, "ev_15": {"id": "ev_15", "line": 10, "word": "cash", "owner": "bank", "until": 12, "what": "The stack in the cash store drains away and the store window stands empty and dark."}, "ev_16": {"id": "ev_16", "line": 10, "word": "sell", "owner": "money", "until": 10, "what": "A house, about 300 wide, appears in the right column with a blank sale tag, shrinks sharply and drops only a few coins toward the store: sold fast at a loss."}, "ev_17": {"id": "ev_17", "line": 11, "word": "fail", "owner": "bank", "until": 12, "what": "A big crack splits the whole bank from roof to door, it tilts and greys a little while staying recognisably blue: a healthy bank is failing."}, "ev_18": {"id": "ev_18", "line": 12, "word": "insurance", "owner": "money", "until": 14, "what": "A large shield with a tick, about 300 wide, rises in the upper right column with a small coin stack inside under a limit line: savings are promised up to a limit."}, "ev_19": {"id": "ev_19", "line": 12, "word": "limit", "owner": "labels", "until": 13, "what": "A label at the top reads INSURED UP TO A LIMIT."}, "ev_20": {"id": "ev_20", "line": 13, "word": "lend", "owner": "money", "until": 13, "what": "A broad stream of big cash bundles, at least 260 wide, pours from the lower right column, below the shield, into the cash store: the central bank lends cash."}, "ev_21": {"id": "ev_21", "line": 13, "word": "cash", "owner": "bank", "until": 14, "what": "The cash store fills up again, the crack closes and the bank stands upright and bright."}, "ev_22": {"id": "ev_22", "line": 14, "word": "run", "owner": "people", "until": 14, "what": "The queue breaks up and people stroll away calm, while Mia returns to her place at bottom left, about 280 tall, smiling: no reason to run."}};
S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };
const __d = {}, __top = {};
{ const at0 = Pen.prototype.at; Pen.prototype.at = function (o, draw) { const e = o && typeof o === 'object' && S.events[o.id]; if (e && (this.t < S.ev(o.id) - 0.25 || this.t > line(Math.min(TIMES.lines.length, e.until || e.line)).e + 0.35)) return; return at0.call(this, o, draw); }; }
try { (() => {
function draw(g, t) {
  const C = S.col, Z = S.zone;
  const bx = 360, by = 720, bw = 560, bh = 560;
  const topY = by - bh / 2;

  // bank building, always visible from second 0
  const shake = during(t, S.ev("ev_01"), S.ev("ev_01") + 0.8) ? Math.sin(t * 60) * 8 : 0;
  const tilt = 4 * ease(t, S.ev("ev_17"), S.ev("ev_17") + 0.6);
  const grey = 0.45 * ease(t, S.ev("ev_17"), S.ev("ev_17") + 0.6) * (1 - ease(t, S.ev("ev_21"), S.ev("ev_21") + 0.8));

  g.at({ id: "bank", x: bx + shake, y: by, r: tilt }, g => {
    g.rect(0, 0, bw, bh, { fill: C.bank, round: 14 });
    g.rect(0, -bh / 2 + 40, bw + 40, 60, { fill: C.bankDark, round: 8 });
    g.rect(0, -bh / 2 + 110, bw - 80, 14, { fill: C.bankDark, round: 6 });
    if (grey > 0) g.rect(0, 0, bw, bh, { fill: "#6b7a8f", round: 14, alpha: grey });
  });

  // ev_01: the bank shudders, dims and shows a crack
  g.at({ id: "ev_01" }, g => {
    const k = ease(t, S.ev("ev_01"), S.ev("ev_01") + 0.5);
    const dim = bump(t, S.ev("ev_01"), 1.0) * 0.35;
    g.at({ x: bx + shake, y: by }, g => {
      if (dim > 0) g.rect(0, 0, bw, bh, { fill: "#000", round: 14, alpha: dim });
      g.line([[-40, -bh / 2 + 20], [0, -40], [-20, 40], [30, bh / 2 - 20]], { w: 8, color: C.ink, draw: k });
    });
  });

  // door, bottom centre of bank
  g.at({ id: "door", x: S.door.x, y: S.door.y - 55 }, g => {
    g.rect(0, 0, 100, 110, { fill: C.bankDark, round: 10 });
  });

  // cash store window
  const vault = S.vault;
  const vx = vault.x + vault.w / 2, vy = vault.y + vault.h / 2;

  const drawSlots = (g, n) => {
    for (let i = 0; i < 10; i++) {
      const col = i % 5, row = Math.floor(i / 5);
      const sx = -vault.w / 2 + 40 + col * 56;
      const sy = -vault.h / 2 + 50 + row * 70;
      const on = i < n;
      g.rect(sx, sy, 40, 40, { fill: on ? C.money : tint(C.bankDark, C.bank, 0.3), round: 6 });
    }
  };

  // ev_03: the store keeps a tenth: one filled slot
  g.at({ id: "ev_03" }, g => {
    g.at({ x: vx, y: vy }, g => {
      g.rect(0, 0, vault.w, vault.h, { fill: C.bankDark, round: 12 });
      drawSlots(g, 1);
    });
  });

  // ev_15: the stack drains, store goes empty and dark
  g.at({ id: "ev_15" }, g => {
    const k = ease(t, S.ev("ev_15"), S.ev("ev_15") + 0.8);
    g.at({ x: vx, y: vy }, g => {
      g.rect(0, 0, vault.w, vault.h, { fill: C.bankDark, round: 12 });
      drawSlots(g, Math.round(1 - k));
      g.rect(0, 0, vault.w - 20, vault.h - 20, { fill: "#000", round: 10, alpha: 0.3 * k });
    });
  });

  // ev_21: the store fills up again, bank upright and bright
  g.at({ id: "ev_21" }, g => {
    const k = ease(t, S.ev("ev_21"), S.ev("ev_21") + 0.8);
    g.at({ x: vx, y: vy }, g => {
      g.rect(0, 0, vault.w, vault.h, { fill: C.bankDark, round: 12 });
      drawSlots(g, Math.round(10 * k));
    });
  });

  // ev_17: a thick, dark, jagged crack runs from the roof to the door
  g.at({ id: "ev_17" }, g => {
    const k = ease(t, S.ev("ev_17"), S.ev("ev_17") + 0.6);
    g.at({ x: bx, y: by, r: tilt }, g => {
      g.line([[-70, -bh / 2], [-30, -150], [20, -90], [-15, 0], [35, 110], [-10, 230], [25, bh / 2]], { w: 18, color: C.ink, draw: k });
    });
  });
}

if (typeof draw === 'function') __d["bank"] = draw; if (typeof drawTop === 'function') __top["bank"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bank"] = e.message; }
try { (() => {
function person(g, o) {
  g.at({ x: o.x, y: o.y, s: o.s == null ? 1 : o.s, a: o.a == null ? 1 : o.a }, gg => {
    man(gg, {
      x: 0, y: 0, h: o.h,
      shirt: o.shirt || S.col.people,
      hair: "#2b2230", skin: "#e8b48a", style: "long",
      turn: o.turn == null ? 0.3 : o.turn,
      face: { mood: o.mood || "calm" },
      do: o.do || []
    });
  });
}

function miaX(t) {
  const a = S.ev("ev_12"), b = S.ev("ev_22");
  return S.mia.x + 340 * ease(t, a, a + 0.6) - 340 * ease(t, b, b + 0.8);
}

function miaMood(t) {
  if (t < S.ev("ev_09")) return "calm";
  if (t < S.ev("ev_12")) return "worried";
  if (t < S.ev("ev_22")) return "scared";
  return "happy";
}

function draw(g, t) {
  man(g, {
    id: "mia",
    x: miaX(t), y: S.mia.y, h: S.mia.h,
    shirt: S.col.mia, hair: "#3b2619", skin: "#f2c9a0", style: "long",
    turn: 0.3,
    face: { mood: miaMood(t) }
  });

  g.at({ id: "people" }, pg => {

    // ev_07: only a few people ask at once
    pg.at({ id: "ev_07" }, gg => {
      const a = S.ev("ev_07");
      person(gg, { x: mix(760, 440, ease(t, a, a + 1.4)), y: 1340, h: 250, mood: "calm" });
      person(gg, { x: mix(860, 500, ease(t, a + 0.2, a + 1.6)), y: 1300, h: 230, mood: "calm" });
    });

    // ev_09: bad rumour spreads, people turn worried
    pg.at({ id: "ev_09" }, gg => {
      const a = S.ev("ev_09");
      const k = ease(t, a, a + 0.5);
      person(gg, { x: 520, y: 1320, h: 250, mood: "worried" });
      person(gg, { x: 660, y: 1290, h: 235, mood: "worried" });
      person(gg, { x: 800, y: 1320, h: 250, mood: "worried" });
      gg.bubble(640, 1030, 300, 110, [640, 1070], k, b => bolt(b, [-40, -35], [40, 40]), { think: true });
    });

    // ev_10: the queue forms, the front one leaves happy
    pg.at({ id: "ev_10" }, gg => {
      const a = S.ev("ev_10");
      const xs = [430, 600, 760, 900, 1000];
      xs.forEach((x, i) => {
        const front = i === 0;
        person(gg, {
          x: front ? mix(x, x + 60, ease(t, a + 1.2, a + 2)) : x,
          y: 1340, h: 250,
          s: pop(t, a + i * 0.15),
          mood: front ? "happy" : "worried"
        });
      });
    });

    // ev_12: Mia hurries into the queue, others run in behind her
    pg.at({ id: "ev_12" }, gg => {
      const a = S.ev("ev_12");
      const k = ease(t, a, a + 0.4);
      const mxv = miaX(t);
      [1180, 1230, 1280].forEach((yy, i) => {
        gg.line([[mxv - 110, yy], [mxv - 250 - i * 20, yy]], { w: 10, color: S.col.ink, soft: true, draw: k });
      });
      [{ x0: 60, y: 1330, h: 240 }, { x0: 110, y: 1290, h: 225 }].forEach(r => {
        person(gg, {
          x: mix(r.x0, 720, ease(t, a + 0.2, a + 1.2)),
          y: r.y, h: r.h,
          mood: "scared",
          do: [leanBy(1, 12)]
        });
      });
    });

    // ev_13: newcomers point at the queue and join it, two rows
    pg.at({ id: "ev_13" }, gg => {
      const a = S.ev("ev_13");
      [640, 780, 920].forEach((x, i) => {
        person(gg, { x, y: 1275, h: 230, s: pop(t, a + i * 0.2), mood: "calm" });
      });
      person(gg, {
        x: 1000, y: 1275, h: 230,
        s: pop(t, a),
        mood: "calm",
        do: [point(ease(t, a, a + 0.5), [-300, -60])]
      });
    });

    // ev_22: the queue breaks up, people stroll away calm
    pg.at({ id: "ev_22" }, gg => {
      const a = S.ev("ev_22");
      [
        { x: 600, y: 1330, h: 250, to: 80 },
        { x: 760, y: 1290, h: 230, to: 1000 },
        { x: 900, y: 1330, h: 250, to: 1020 },
        { x: 640, y: 1275, h: 230, to: 300 }
      ].forEach(p => {
        person(gg, { x: mix(p.x, p.to, ease(t, a, a + 1.4)), y: p.y, h: p.h, mood: "calm" });
      });
    });

  });
}

if (typeof draw === 'function') __d["people"] = draw; if (typeof drawTop === 'function') __top["people"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["people"] = e.message; }
try { (() => {
// Money role: coins, notes, loans, houses, cash sales, central bank cash, insurance.
// Zones: bank x 60-660, money x 690-1040 (y 440-1000), people y 1010-1360.

function draw(g, t) {
  // ev_02: a bundle of notes flies from Mia through the door into the cash store
  g.at({ id: "ev_02" }, g => {
    const k = ease(t, S.ev("ev_02"), S.ev("ev_02") + 0.6);
    const x = mix(260, 300, k);
    const y = mix(1180, 800, k);
    g.rect(x, y, 250, 90, { fill: S.col.money, round: 10 });
    g.text("100", x, y, { size: 56, color: S.col.paper });
  });

  // ev_05: nine bundles stream from the store into a house above and a shop below
  g.at({ id: "ev_05" }, g => {
    const k = ease(t, S.ev("ev_05"), S.ev("ev_05") + 0.6);
    const pts = [[500, 760], [700, 700], [880, 620]];
    g.line(pts, { w: 22, color: S.col.money, soft: true, draw: k, dash: [20, 16] });
    g.rect(880, 560, 260, 200, { fill: S.col.money, round: 16, line: 0 });
    g.rect(880, 880, 260, 180, { fill: S.col.money, round: 16, line: 0 });
    g.rect(880, 560, 260, 200, { fill: null });
    const bundles = [0, 1, 2, 3, 4, 5, 6, 7, 8];
    bundles.forEach((i) => {
      const p = clamp(k * 9 - i, 0, 1);
      const bx = mix(500, 880, p);
      const by = mix(760, 700, p);
      g.rect(bx, by, 60, 34, { fill: S.col.money, round: 6 });
    });
  });

  // ev_08: padlock snaps onto the house and shop; a coin springs back toward the bank
  g.at({ id: "ev_08" }, g => {
    const k = ease(t, S.ev("ev_08"), S.ev("ev_08") + 0.6);
    g.rect(880, 660, 260, 380, { fill: null, line: 0 });
    g.circle(960, 760, 26, { fill: S.col.money });
    const cx = mix(880, 690, k);
    const cy = mix(680, 640, k);
    g.circle(cx, cy, 22, { fill: S.col.money });
    g.rect(980, 780, 60, 50, { fill: S.col.money, round: 10 });
    g.circle(1010, 760, 22, { fill: null, line: 8, color: S.col.ink });
  });

  // ev_11: a fat bag of cash leaves the door to the front person and goes right
  g.at({ id: "ev_11" }, g => {
    const k = ease(t, S.ev("ev_11"), S.ev("ev_11") + 0.6);
    const x = mix(380, 760, k);
    const y = mix(1000, 1080, k);
    g.rect(x, y, 250, 130, { fill: S.col.money, round: 18 });
    g.text("CASH", x, y, { size: 48, color: S.col.paper });
  });

  // ev_16: a house with a blank sale tag shrinks and drops a few coins toward the store
  g.at({ id: "ev_16" }, g => {
    const k = ease(t, S.ev("ev_16"), S.ev("ev_16") + 0.6);
    const s = mix(1, 0.6, k);
    g.at({ x: 860, y: 740, s }, g => {
      g.rect(0, 0, 300, 220, { fill: S.col.money, round: 16 });
      g.rect(120, -90, 120, 60, { fill: S.col.paper, round: 8 });
    });
    const cx = mix(860, 620, k);
    const cy = mix(800, 880, k);
    g.circle(cx, cy, 16, { fill: S.col.money });
    g.circle(cx + 30, cy + 20, 16, { fill: S.col.money });
  });

  // ev_18: a shield with a tick rises in the upper right column, a coin stack inside under a limit line
  g.at({ id: "ev_18" }, g => {
    const k = ease(t, S.ev("ev_18"), S.ev("ev_18") + 0.6);
    const y = mix(900, 560, k);
    g.at({ x: 870, y, id: "shield" }, g => {
      g.shape([[0, -150], [150, -110], [130, 60], [0, 150], [-130, 60], [-150, -110]], { fill: S.col.money, soft: true });
      g.line([[-100, 0], [100, 0]], { w: 6, color: S.col.paper });
      g.rect(0, 40, 90, 40, { fill: S.col.paper, round: 8 });
      g.text("✓", 0, -30, { size: 90, color: S.col.paper });
    });
  });

  // ev_20: a broad stream of cash bundles pours from the lower right column into the cash store
  g.at({ id: "ev_20" }, g => {
    const k = ease(t, S.ev("ev_20"), S.ev("ev_20") + 0.6);
    const pts = [[860, 900], [700, 820], [520, 760]];
    g.line(pts, { w: 40, color: S.col.money, soft: true, draw: k, dash: [30, 20] });
    [0, 1, 2, 3].forEach((i) => {
      const p = clamp(k * 5 - i, 0, 1);
      const bx = mix(860, 520, p);
      const by = mix(900, 760, p);
      g.rect(bx, by, 90, 50, { fill: S.col.money, round: 8 });
    });
  });
}

if (typeof draw === 'function') __d["money"] = draw; if (typeof drawTop === 'function') __top["money"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["money"] = e.message; }
try { (() => {
function draw(g, t) {}

function drawTop(g, t) {
  g.at({ id: "ev_04", x: 540, y: 250, s: 0.6 + 0.4 * ease(t, S.ev("ev_04"), S.ev("ev_04") + 0.6) }, g => {
    g.text("KEEPS 10", 0, 0, { size: 150, color: S.col.ink, plate: S.col.paper });
  });

  g.at({ id: "ev_06", x: 540, y: 250, s: 0.6 + 0.4 * ease(t, S.ev("ev_06"), S.ev("ev_06") + 0.6) }, g => {
    g.text("SITS IN A HOUSE", 0, 0, { size: 100, color: S.col.ink, plate: S.col.paper });
  });

  g.at({ id: "ev_14", x: 540, y: 250, s: 0.6 + 0.4 * ease(t, S.ev("ev_14"), S.ev("ev_14") + 0.6) }, g => {
    g.text("BANK RUN", 0, 0, { size: 190, color: S.col.ink, plate: S.col.paper });
  });

  g.at({ id: "ev_19", x: 540, y: 250, s: 0.6 + 0.4 * ease(t, S.ev("ev_19"), S.ev("ev_19") + 0.6) }, g => {
    g.text("INSURED UP TO A LIMIT", 0, 0, { size: 64, color: S.col.ink, plate: S.col.paper });
  });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, TIMES.length, (g, t) => { g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of ["bank", "people", "money", "labels"]) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; } finally { g.c.restore(); } } });
