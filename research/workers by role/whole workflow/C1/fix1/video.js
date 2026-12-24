globalThis.ROLE_ERRORS = {};
const S = { col: {}, zone: {} };
try {
S.col = {
  bg: "#F6EFE2",       // sky / page
  ground: "#D9C7A3",   // pavement from S.ground downward
  bank: "#2F6BD8",     // main bank building fill only
  bankDark: "#173A7A", // bank roof, columns, door, vault frame
  mia: "#E4572E",      // Mia only, nobody else wears it
  people: "#6B6F7B",   // all other people
  money: "#2E9E5B",    // coins, notes, cash
  paper: "#FFFFFF",    // label cards, vault inside
  ink: "#1C1F2A"       // outlines and text
};
S.zone = {
  bank:   {x0: 440, y0: 440, x1: 1040, y1: 1040}, // building, roof to base
  money:  {x0: 40,  y0: 440, x1: 410,  y1: 1020}, // left side: borrowers, sold things, central bank, protection
  people: {x0: 40,  y0: 1055, x1: 1040, y1: 1360}, // Mia and queue, in front of the bank
  labels: {x0: 40,  y0: 90,  x1: 1040, y1: 420}
};
// Mia's starting spot, left of the queue. h = feet to top of head. Others stay shorter or equal.
S.mia = {x: 220, y: 1340, h: 270};
// Bottom centre of the bank door. Queue starts just below it and trails down and to the left.
S.door = {x: 740, y: 1040};
// Cash store (x,y = top left): a cutaway on the bank front, left of the door. "bank" draws the store and its cash pile.
S.vault = {x: 490, y: 780, w: 170, h: 200};
S.ground = 1040; // bank base and horizon; people's feet are lower (nearer the viewer)
// "money" draws only moving or outside money, never the pile inside S.vault.
// Money paths may cross zones while moving: start or end at S.vault (centre), S.door, or Mia's hand
// (about S.mia.x + 60, S.mia.y - 120, if she is at her starting spot). Nothing moving rises above y 440.
// Things that stay still remain inside their own zone.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
globalThis.SHEET_COL = S.col;
S.events = {"ev_01": {"id": "ev_01", "line": 1, "word": "healthy", "owner": "bank", "what": "The bank building stands solid, glowing in the morning light."}, "ev_02": {"id": "ev_02", "line": 2, "word": "Mia", "owner": "people", "what": "Mia walks up to the bank and deposits a stack of 100 coins."}, "ev_03": {"id": "ev_03", "line": 2, "word": "keeps", "owner": "money", "what": "Of the 100 coins, 10 slide into the bank's cash store."}, "ev_04": {"id": "ev_04", "line": 3, "word": "sits", "owner": "money", "what": "The other 90 coins leave the cash store and settle inside a house as a loan."}, "ev_05": {"id": "ev_05", "line": 3, "word": "somebody's", "owner": "people", "what": "A house owner appears, holding the loaned money."}, "ev_06": {"id": "ev_06", "line": 4, "word": "few", "owner": "people", "what": "Only two people stand at the counter asking for money."}, "ev_07": {"id": "ev_07", "line": 5, "word": "cannot", "owner": "money", "what": "The loan coins turn into a house and stay locked there."}, "ev_08": {"id": "ev_08", "line": 6, "word": "rumour", "owner": "labels", "what": "A speech bubble appears reading: the bank has no cash."}, "ev_09": {"id": "ev_09", "line": 6, "word": "bank", "owner": "bank", "what": "The bank building gets a thin crack down its front."}, "ev_10": {"id": "ev_10", "line": 7, "word": "Mia", "owner": "people", "what": "Mia turns, looks worried, and walks toward the door."}, "ev_11": {"id": "ev_11", "line": 7, "word": "fears", "owner": "money", "what": "Mia's coins flicker and shake as she clutches them."}, "ev_12": {"id": "ev_12", "line": 8, "word": "First", "owner": "people", "what": "The first person in line gets paid and walks away smiling."}, "ev_13": {"id": "ev_13", "line": 8, "word": "nothing", "owner": "labels", "what": "A sign appears reading: NOTHING LEFT for late ones."}, "ev_14": {"id": "ev_14", "line": 9, "word": "news", "owner": "labels", "what": "A headline flashes: BANK IN TROUBLE."}, "ev_15": {"id": "ev_15", "line": 9, "word": "joins", "owner": "people", "what": "Mia joins a long queue stretching out the bank door."}, "ev_16": {"id": "ev_16", "line": 10, "word": "runs", "owner": "bank", "what": "The cash store empties and the bank door slams shut."}, "ev_17": {"id": "ev_17", "line": 10, "word": "loss", "owner": "money", "what": "Houses and coins are sold cheap, and the pile shrinks."}, "ev_18": {"id": "ev_18", "line": 11, "word": "fail", "owner": "bank", "what": "The bank building cracks and sinks down into the ground."}, "ev_19": {"id": "ev_19", "line": 12, "word": "repays", "owner": "money", "what": "A state shield appears and coins flow back to Mia."}, "ev_20": {"id": "ev_20", "line": 12, "word": "limit", "owner": "labels", "what": "A line is drawn reading: SAFE UP TO THE LIMIT."}, "ev_21": {"id": "ev_21", "line": 13, "word": "reason", "owner": "money", "what": "A central bank cash pile arrives and fills the bank's store."}, "ev_22": {"id": "ev_22", "line": 14, "word": "calm", "owner": "people", "what": "Mia stands calm at the bank door as the queue quietly dissolves away."}};
S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };
const __d = {}, __top = {};
try { (() => {
function draw(g, t) {
  const Z = S.zone.bank;
  const cx = (Z.x0 + Z.x1) / 2;
  const cy = (Z.y0 + Z.y1) / 2;
  const bw = Z.x1 - Z.x0;
  const bh = Z.y1 - Z.y0;
  const V = S.vault;
  const D = S.door;

  g.at({ id: "bank" }, g => {
    g.rect(cx, cy, bw, bh, { fill: S.col.bank });
    g.rect(cx, Z.y0 + 28, bw, 56, { fill: S.col.bankDark });
    g.rect(470, cy + 40, 24, bh - 80, { fill: S.col.bankDark });
    g.rect(1010, cy + 40, 24, bh - 80, { fill: S.col.bankDark });
    g.rect(D.x, D.y - 90, 136, 180, { fill: S.col.bankDark });
    g.rect(D.x, D.y - 90, 120, 180, { fill: S.col.paper });
    g.rect(V.x + V.w / 2, V.y + V.h / 2, V.w + 12, V.h + 12, { fill: S.col.bankDark });
    g.rect(V.x + V.w / 2, V.y + V.h / 2, V.w, V.h, { fill: S.col.paper });
  });

  const kept = ease(t, S.ev("ev_03"), S.ev("ev_03") + .5);
  const emptied = ease(t, S.ev("ev_16"), S.ev("ev_16") + .8);
  const refilled = ease(t, S.ev("ev_21"), S.ev("ev_21") + .9);
  const coins = 2 * kept * (1 - emptied) + 10 * refilled;

  g.at({ id: "cash" }, g => {
    for (let i = 0; i < 12; i++) {
      const f = Math.max(0, Math.min(1, coins - i));
      if (f <= 0.02) continue;
      const x = V.x + 30 + (i % 6) * 22;
      const y = V.y + V.h - 24 - Math.floor(i / 6) * 22;
      g.circle(x, y, 11 * f, { fill: S.col.money });
    }
  });

  g.at({ id: "ev_01" }, g => {
    if (t < S.ev("ev_01") - .25) return;
    const k = pop(t, S.ev("ev_01"));
    g.glow(cx, cy - 40, 320 * k, tint(S.col.bg, S.col.bank, .3));
  });

  g.at({ id: "ev_09" }, g => {
    if (t < S.ev("ev_09") - .25) return;
    const k = ease(t, S.ev("ev_09"), S.ev("ev_09") + .5);
    g.line([[900, 520], [910, 600], [894, 660], [916, 740], [904, 820]],
      { w: 6, color: S.col.ink, draw: k });
  });

  g.at({ id: "ev_16" }, g => {
    if (t < S.ev("ev_16") - .25) return;
    const k = ease(t, S.ev("ev_16"), S.ev("ev_16") + .3);
    if (k <= 0) return;
    g.rect(D.x - 60 + 60 * k, D.y - 90, 120 * k, 180, { fill: S.col.bankDark });
  });

  g.at({ id: "ev_18" }, g => {
    if (t < S.ev("ev_18") - .25) return;
    const k = ease(t, S.ev("ev_18"), S.ev("ev_18") + 1.2);
    if (k <= 0) return;
    const h = bh * k;
    g.rect(cx, Z.y1 - h / 2, bw, h, { fill: S.col.ground, line: 0 });
  });
}

if (typeof draw === 'function') __d["bank"] = draw; if (typeof drawTop === 'function') __top["bank"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bank"] = e.message; }
try { (() => {
function draw(g, t) {
  const SK = "#e8c39e", HR = "#3a2e26";
  const P = (gg, id, x, y, h, o) => man(gg, Object.assign({ id, x, y, h, shirt: S.col.people, hair: HR, skin: SK, style: "short", face: { mood: "calm" } }, o || {}));
  const ev = (gg, id, fn) => {
    const a = S.ev(id) - .25;
    if (t < a) return;
    gg.at({ id }, g2 => fn(g2));
  };

  const a2 = S.ev("ev_02"), a10 = S.ev("ev_10"), a15 = S.ev("ev_15"), a22 = S.ev("ev_22");
  const mx = mix(mix(S.mia.x, 600, ease(t, a10, a10 + 1)), 500, ease(t, a15, a15 + 1.2));
  const my = mix(S.mia.y, 1325, ease(t, a15, a15 + 1.2));
  const mood = t < line(7).s ? "calm" : t < line(9).s ? "worried" : t < line(14).s ? "scared" : "calm";
  const pointK = ease(t, a2 - .4, a2 + .2);
  const shaking = during(t, line(7).s, line(9).s);
  const dis = ease(t, a22, a22 + 1.5);
  const walk = mix(740, 420, ease(t, S.ev("ev_12"), S.ev("ev_12") + 1.6));

  // Mia, visible from second 0 and walking through the whole video
  g.at({ id: "mia" }, g2 => {
    man(g2, {
      id: "mia", x: mx, y: my, h: S.mia.h, shirt: S.col.mia, hair: HR, skin: SK, style: "long",
      face: { mood },
      do: [point(pointK, [S.door.x, S.door.y]), shiver(shaking, t)]
    });
  });

  // All other people, the queue and Mia's events
  g.at({ id: "people" }, gp => {
    // ev_02: Mia holds a purse of 100 coins until she walks off to the queue
    ev(gp, "ev_02", g2 => {
      g2.at({ x: mx + 60, y: my - 120, a: 1 - ease(t, a10 - .4, a10 + .2) }, g3 => {
        g3.oval(0, 0, 90, 50, { fill: S.col.mia });
        g3.oval(0, -18, 70, 20, { fill: "#f4d35e" });
      });
    });

    // ev_05: a house owner appears, holding the loaned money
    ev(gp, "ev_05", g2 => {
      P(g2, "owner", 920, 1320, 260, { shirt: "#8a6d3b", face: { mood: "happy" } });
      g2.at({ x: 960, y: 1200 }, g3 => {
        g3.oval(0, 0, 110, 40, { fill: S.col.money });
        g3.oval(0, -14, 90, 18, { fill: "#f4d35e" });
      });
    });

    // ev_06: only two people at the counter
    ev(gp, "ev_06", g2 => {
      P(g2, "c1", 880, 1180, 245, { face: { mood: "calm" } });
      P(g2, "c2", 970, 1180, 245, { face: { mood: "calm" } });
    });

    // ev_10: Mia turns worried, a sweat drop appears, fades once she is calm
    ev(gp, "ev_10", g2 => {
      g2.at({ x: mx + 70, y: my - S.mia.h + 40, s: pop(t, a10), a: 1 - ease(t, a22 - .6, a22) }, g3 => {
        g3.circle(0, 0, 14, { fill: "#7fb8e6" });
      });
    });

    // ev_12: the first person in line is paid and walks away; the rest wait
    ev(gp, "ev_12", g2 => {
      g2.at({ a: 1 - dis }, g3 => {
        P(g3, "q1", walk, 1100, 250, { face: { mood: "happy" } });
        P(g3, "q2", 690, 1160, 250, { face: { mood: "worried" } });
        P(g3, "q3", 610, 1220, 250, { face: { mood: "worried" } });
        P(g3, "q4", 530, 1280, 250, { face: { mood: "scared" } });
      });
    });

    // ev_15: queue stretches further out; Mia joins at its end
    ev(gp, "ev_15", g2 => {
      g2.at({ a: 1 - dis }, g3 => {
        P(g3, "q5", 450, 1340, 250, { face: { mood: "worried" } });
      });
    });

    // ev_22: Mia stands calm at the door; a soft calm glow rises behind her
    ev(gp, "ev_22", g2 => {
      g2.at({ x: mx, y: my - S.mia.h / 2, a: ease(t, a22 - .5, a22 + .5) * .5 }, g3 => {
        g3.circle(0, 0, 130, { fill: "#FFFFFF", line: 0 });
      });
    });
  });
}

if (typeof draw === 'function') __d["people"] = draw; if (typeof drawTop === 'function') __top["people"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["people"] = e.message; }
try { (() => {
function draw(g, t) {
  const M = S.col.money;
  const INK = S.col.ink;
  const BD = S.col.bankDark;

  // ev_03: 10 coins slide from Mia's stack into the cash store (keeps)
  g.at({ id: "ev_03" }, g => {
    if (t < S.ev("ev_03") - 0.25) return;
    const k = ease(t, S.ev("ev_03"), S.ev("ev_03") + 0.9);
    for (let i = 0; i < 10; i++) {
      const p = mix([S.mia.x + 60, S.mia.y - 120], [S.vault.x + 85, S.vault.y + 150], k);
      g.circle(p[0] + (i % 5) * 14 - 28, p[1] - Math.floor(i / 5) * 14 - k * 40, 14, { fill: M, line: 3 });
    }
  });

  // ev_04: 90 coins leave the cash store as a loan (lends)
  g.at({ id: "ev_04" }, g => {
    if (t < S.ev("ev_04") - 0.25) return;
    const k = ease(t, S.ev("ev_04"), S.ev("ev_04") + 1.0);
    const from = [S.vault.x + 85, S.vault.y + 150];
    const to = [240, 700];
    const p = arc(from, to, k, 120);
    for (let i = 0; i < 9; i++) {
      const d = i * 0.04;
      const kk = clamp(k - d, 0, 1);
      const q = arc(from, to, kk, 120);
      g.circle(q[0] + (i % 3) * 16, q[1] - Math.floor(i / 3) * 16, 14, { fill: M, line: 3 });
    }
  });

  // ev_07: loan coins turn into a house and stay locked there (cannot)
  g.at({ id: "ev_07" }, g => {
    if (t < S.ev("ev_07") - 0.25) return;
    const k = ease(t, S.ev("ev_07"), S.ev("ev_07") + 0.8);
    const cx = 240, cy = 700;
    g.at({ x: cx, y: cy, s: 0.4 + 0.6 * k }, g => {
      g.rect(0, 40, 160, 110, { fill: "#D9A441", round: 6, line: 4 });
      g.shape([[-100, -10], [0, -90], [100, -10]], { fill: BD, line: 4 });
      g.rect(0, 50, 36, 56, { fill: BD, round: 4, line: 3 });
    });
    g.lock = true;
  });

  // ev_11: Mia's coins flicker and shake as she clutches them (fears)
  g.at({ id: "ev_11" }, g => {
    if (t < S.ev("ev_11") - 0.25) return;
    const k = ease(t, S.ev("ev_11"), S.ev("ev_11") + 0.6);
    const sh = wave(t, 0.08, 6) * k;
    const bx = S.mia.x + 60 + sh;
    const by = S.mia.y - 120;
    for (let i = 0; i < 6; i++) {
      const fl = Math.sin(t * 40 + i * 2) > 0 ? 1 : 0.4;
      g.circle(bx + (i % 3) * 12 - 12, by - Math.floor(i / 3) * 12, 13, { fill: M, line: 3, alpha: fl });
    }
  });

  // ev_17: houses and coins sold cheap, pile shrinks (loss)
  g.at({ id: "ev_17" }, g => {
    if (t < S.ev("ev_17") - 0.25) return;
    const k = ease(t, S.ev("ev_17"), S.ev("ev_17") + 1.2);
    const n = Math.max(0, Math.round(10 * (1 - k)));
    for (let i = 0; i < n; i++) {
      const p = arc([S.vault.x + 85, S.vault.y + 150], [120, 900], k, 100);
      g.circle(p[0] + (i % 4) * 14, p[1] - Math.floor(i / 4) * 14, 14, { fill: M, line: 3 });
    }
  });

  // ev_19: state shield repays, coins flow back to Mia (repays)
  g.at({ id: "ev_19" }, g => {
    if (t < S.ev("ev_19") - 0.25) return;
    const k = ease(t, S.ev("ev_19"), S.ev("ev_19") + 1.2);
    const from = [200, 760];
    const to = [S.mia.x + 60, S.mia.y - 120];
    for (let i = 0; i < 8; i++) {
      const kk = clamp(k - i * 0.05, 0, 1);
      const p = arc(from, to, kk, 140);
      g.circle(p[0] + (i % 4) * 14, p[1] - Math.floor(i / 4) * 14, 14, { fill: M, line: 3 });
    }
  });

  // ev_21: central bank cash pile arrives and fills the bank's store (reason)
  g.at({ id: "ev_21" }, g => {
    if (t < S.ev("ev_21") - 0.25) return;
    const k = ease(t, S.ev("ev_21"), S.ev("ev_21") + 1.0);
    const from = [100, 560];
    const to = [S.vault.x + 85, S.vault.y + 150];
    const p = arc(from, to, k, 120);
    for (let i = 0; i < 12; i++) {
      const kk = clamp(k - i * 0.03, 0, 1);
      const q = arc(from, to, kk, 120);
      g.circle(q[0] + (i % 4) * 14, q[1] - Math.floor(i / 4) * 14, 14, { fill: M, line: 3 });
    }
  });
}

if (typeof draw === 'function') __d["money"] = draw; if (typeof drawTop === 'function') __top["money"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["money"] = e.message; }
try { (() => {
function draw(g, t) {}

function drawTop(g, t) {
  const items = [
    { id: "ev_08", next: "ev_13", kind: "bubble", text: "THE BANK HAS NO CASH" },
    { id: "ev_13", next: "ev_14", kind: "sign", text: "NOTHING LEFT" },
    { id: "ev_14", next: "ev_20", kind: "news", text: "BANK IN TROUBLE" },
    { id: "ev_20", next: null, kind: "line", text: "SAFE UP TO THE LIMIT" }
  ];

  items.forEach(it => {
    const start = S.ev(it.id);
    const gone = it.next ? ease(t, S.ev(it.next) - .6, S.ev(it.next) - .2) : 0;
    const show = pop(t, start) * (1 - gone);

    g.at({ id: it.id, a: show }, g => {
      if (t < start - .25) return;

      if (it.kind === "bubble") {
        g.rect(540, 250, 640, 150, { fill: S.col.paper, line: 6, round: 40 });
        g.shape([[460, 322], [420, 400], [520, 322]], { fill: S.col.paper, line: 6 });
        g.text(it.text, 540, 255, { size: 60, color: S.col.ink });
      }

      if (it.kind === "sign") {
        g.rect(540, 250, 640, 130, { fill: S.col.paper, line: 8, round: 14 });
        g.text(it.text, 540, 250, { size: 70, color: S.col.bankDark });
      }

      if (it.kind === "news") {
        g.rect(540, 250, 900, 130, { fill: S.col.bankDark, round: 14 });
        g.text(it.text, 540, 250, { size: 76, color: S.col.paper });
      }

      if (it.kind === "line") {
        g.rect(540, 250, 920, 120, { fill: S.col.paper, line: 6, round: 60 });
        g.text(it.text, 540, 250, { size: 60, color: S.col.ink });
      }
    });
  });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, TIMES.length, (g, t) => { g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of ["bank", "people", "money", "labels"]) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; } finally { g.c.restore(); } } });
