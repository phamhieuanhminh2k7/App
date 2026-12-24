globalThis.ROLE_ERRORS = {};
const S = { col: {}, zone: {} };
try {
S.col = {bg:'#FFF4E0', ground:'#C9B08A', bank:'#2F6BC9', bankDark:'#1D437F', mia:'#E8553D', people:'#7A6C8F', money:'#2FA36B', paper:'#FFFFFF', ink:'#1F2233'};
S.ground = 1180; // ground line: bank, Mia and queue stand on it
S.zone = {
  labels: {x0:40,  y0:90,   x1:1040, y1:420},  // only labels draw here
  bank:   {x0:40,  y0:560,  x1:560,  y1:1180}, // building, door, cash store; all stay inside
  people: {x0:420, y0:930,  x1:1040, y1:1360}, // Mia and queue; x<560 only at the door, below y 930
  money:  {x0:40,  y0:430,  x1:1040, y1:1360}  // money flies; see notes below
};
// Money zone use, so it does not cover others:
//  - loans, houses, businesses, central bank, protection: x 600..1040, y 430..900 (free sky, right of bank)
//  - coins/notes may cross the bank to reach S.vault or S.door, but do not rest on faces
//  - sold-off items and losses: x 40..400, y 1200..1360 (below ground, left)
//  - the protection shield sits in the right sky; it never covers the bank or people
S.door = {x:460, y:1180};  // x = centre of door, y = its bottom; door about 110 wide, 190 tall
S.vault = {x:90, y:930, w:270, h:220}; // cash store, top-left x,y; seen as a cutaway on the bank front
// bank draws the store and the cash stack INSIDE S.vault (how full it is); money draws only moving coins/notes
S.mia = {x:900, y:1180, h:240}; // her home spot and size; y = feet. She may walk left to the queue
// Queue: starts just right of S.door (x about 540) and grows rightward, feet on y 1180..1300
// Others are smaller than or equal to Mia (h 190..230) and never use the mia colour
// Money given to or by Mia starts/ends at (S.mia.x, S.mia.y - S.mia.h*0.5)
// bank: its biggest filled form is in S.col.bank; no text or numbers (labels draws all of them)

} catch (e) { ROLE_ERRORS.sheet = e.message; }
globalThis.SHEET_COL = S.col;
S.events = {"ev_01": {"id": "ev_01", "line": 1, "word": "bank", "owner": "bank", "what": "The bank building fills the frame while Mia stands at its door."}, "ev_02": {"id": "ev_02", "line": 2, "word": "puts", "owner": "money", "what": "Mia drops a stack of coins into the bank, and the coins slide into its cash store."}, "ev_03": {"id": "ev_03", "line": 2, "word": "100", "owner": "labels", "what": "The label 100 appears over the coins, then 10 and 90 split off beside them."}, "ev_04": {"id": "ev_04", "line": 3, "word": "few", "owner": "people", "what": "Only a few people stand at the door while most people walk past."}, "ev_05": {"id": "ev_05", "line": 4, "word": "cannot", "owner": "money", "what": "Loan coins go into a house and a shop, and a chain stops them from coming back out."}, "ev_06": {"id": "ev_06", "line": 5, "word": "rumour", "owner": "labels", "what": "A speech bubble with the word rumour drifts toward the bank."}, "ev_07": {"id": "ev_07", "line": 6, "word": "first", "owner": "people", "what": "A few people at the front of the queue reach the door and get their coins."}, "ev_08": {"id": "ev_08", "line": 6, "word": "nothing", "owner": "money", "what": "The coin slots at the back of the queue stay empty."}, "ev_09": {"id": "ev_09", "line": 7, "word": "hurries", "owner": "people", "what": "Mia runs to the front of a growing queue toward the door."}, "ev_10": {"id": "ev_10", "line": 8, "word": "news", "owner": "labels", "what": "A headline banner about the queue flashes above the bank."}, "ev_11": {"id": "ev_11", "line": 8, "word": "join", "owner": "people", "what": "More people see the banner and step into the queue."}, "ev_12": {"id": "ev_12", "line": 9, "word": "runs", "owner": "bank", "what": "The cash store empties onto the floor until it is bare."}, "ev_13": {"id": "ev_13", "line": 9, "word": "sells", "owner": "money", "what": "House and shop icons are pushed into a sale pile and pulled away at a lower price."}, "ev_14": {"id": "ev_14", "line": 10, "word": "healthy", "owner": "bank", "what": "The bank building, once solid, starts to crack and sag."}, "ev_15": {"id": "ev_15", "line": 10, "word": "fail", "owner": "bank", "what": "The bank's doors shut and a closed sign hangs in the window."}, "ev_16": {"id": "ev_16", "line": 11, "word": "insurance", "owner": "money", "what": "A protective shield forms over Mia's coins."}, "ev_17": {"id": "ev_17", "line": 11, "word": "limit", "owner": "labels", "what": "A limit line marks the top of the shield on a label."}, "ev_18": {"id": "ev_18", "line": 12, "word": "central", "owner": "money", "what": "A large central vault appears and coins flow from it into the bank."}, "ev_19": {"id": "ev_19", "line": 13, "word": "panic", "owner": "people", "what": "The crowd calms and Mia walks calmly away from the door."}, "ev_20": {"id": "ev_20", "line": 13, "word": "removes", "owner": "bank", "what": "The bank building stands whole again with its doors open."}};
S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };
const __d = {}, __top = {};
try { (() => {
function draw(g, t) {
  const B = S.col.bank, D = S.col.bankDark, I = S.col.ink, P = S.col.paper, M = S.col.money;
  const from = id => t >= S.ev(id) - 0.25;

  const grow = 0.8 + 0.2 * ease(t, line(1).s, line(1).e);
  const sagK = ease(t, S.ev("ev_14"), S.ev("ev_15"));
  const recov = ease(t, S.ev("ev_20"), S.ev("ev_20") + 0.8);
  const dmg = sagK * (1 - recov);
  const lvl = 1 - ease(t, S.ev("ev_12"), S.ev("ev_12") + 0.9);
  const shutK = ease(t, S.ev("ev_15"), S.ev("ev_15") + 0.4) * (1 - ease(t, S.ev("ev_20"), S.ev("ev_20") + 0.4));
  const openK = ease(t, S.ev("ev_20"), S.ev("ev_20") + 0.5);

  g.at({ x: 310, y: 1180, s: grow, r: -3 * dmg, sy: 1 - 0.04 * dmg, id: "bank" }, g => {
    // building body and roof
    g.rect(0, -260, 480, 520, { fill: B, round: 10 });
    g.shape([[-240, -520], [0, -600], [240, -520]], { fill: D });

    // windows
    for (const [x, y] of [[-160, -420], [-40, -420], [80, -420], [-160, -300], [80, -300]]) {
      g.rect(x, y, 70, 70, { fill: P, round: 6 });
    }

    // cash store (cutaway) and its stack
    g.rect(-85, -140, 270, 220, { fill: D, round: 8 });
    const H = 180 * lvl;
    if (H > 2) g.rect(-120, -40 - H / 2, 170, H, { fill: M, round: 6 });

    // door
    g.rect(150, -95, 110, 190, { fill: D, round: 6 });

    // ev_01: the bank holds the frame, light around the door
    g.at({ id: "ev_01" }, g => {
      if (!from("ev_01")) return;
      const k = pop(t, S.ev("ev_01"));
      if (k > 0.01) g.glow(150, -95, 90 * k, P);
    });

    // ev_12: cash spills from the store onto the floor
    g.at({ id: "ev_12" }, g => {
      if (!from("ev_12")) return;
      for (let i = 0; i < 9; i++) {
        const a = S.ev("ev_12") + i * 0.04;
        const k = ease(t, a, a + 0.5);
        const end = [-200 + i * 30, -14];
        const p = mix([-120, -120], end, k);
        g.circle(p[0], p[1], 14, { fill: M });
      }
    });

    // ev_14: cracks appear in the walls
    g.at({ id: "ev_14" }, g => {
      if (!from("ev_14") || t >= S.ev("ev_20")) return;
      const k = ease(t, S.ev("ev_14"), S.ev("ev_14") + 0.6);
      g.line([[-30, -500], [-12, -440], [-52, -390], [-22, -320], [-62, -260]], { w: 10, color: I, soft: true, draw: k });
      g.line([[120, -510], [100, -450], [140, -400]], { w: 10, color: I, soft: true, draw: k });
    });

    // ev_15: doors shut and a closed sign hangs in the window
    g.at({ id: "ev_15" }, g => {
      if (!from("ev_15")) return;
      const sh = 190 * shutK;
      if (sh > 2) g.rect(150, -190 + sh / 2, 110, sh, { fill: I, round: 4 });
      if (t < S.ev("ev_20")) {
        const k = pop(t, S.ev("ev_15"));
        if (k > 0.01) g.rect(-40, -300, 120 * k, 56 * k, { fill: P, round: 6 });
      }
    });

    // ev_20: the bank stands whole again, doors open
    g.at({ id: "ev_20" }, g => {
      if (!from("ev_20")) return;
      const pw = 110 - 70 * openK;
      g.rect(150, -95, 110, 190, { fill: P, round: 6 });
      g.rect(95 + pw / 2, -95, pw, 190, { fill: D, round: 6 });
    });
  });
}

if (typeof draw === 'function') __d["bank"] = draw; if (typeof drawTop === 'function') __top["bank"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bank"] = e.message; }
try { (() => {
const shirt = i => tint(S.col.people, "#ffffff", (i % 3) * .2);

function citizen(g, id, x, mood, col, gest) {
  man(g, {
    id, x, y: S.ground, h: 210, shirt: col, hair: "#4a3b2a", skin: "#e0b08a",
    style: "short", turn: .3, face: { mood }, do: gest || []
  });
}

function draw(g, t) {
  // Mia: always visible, from home to the front of the queue, then calmly away
  const go = path(t, 240, [0, 900], [S.ev("ev_09") + .6, 500], [S.ev("ev_19"), 500], [TIMES.length, 1000]);
  const miaMood = t < S.ev("ev_06") ? "calm" : t < S.ev("ev_09") ? "worried" : t < S.ev("ev_19") ? "scared" : "calm";

  g.at({ id: "mia" }, g => {
    man(g, {
      id: "mia", go, y: S.ground, h: 240, shirt: S.col.mia, hair: "#3a2416",
      skin: "#f2c9a0", style: "long", face: { mood: miaMood },
      do: [think(during(t, S.ev("ev_06"), S.ev("ev_07")), t)]
    });
  });

  // ev_04: a few stand at the door, most walk past
  g.at({ id: "ev_04" }, g => {
    const a = S.ev("ev_04") - .25;
    if (t < a) return;
    for (let i = 0; i < 4; i++) {
      const x = 1040 - ((t * 90 + i * 200) % 600);
      citizen(g, "walk" + i, x, "calm", shirt(i), null);
    }
    if (t < S.ev("ev_07") - .25) {
      citizen(g, "door0", 560, "calm", shirt(0), null);
      citizen(g, "door1", 620, "calm", shirt(1), null);
    }
  });

  // ev_07: the first two in line get their money, the rest wait worried
  g.at({ id: "ev_07" }, g => {
    const a = S.ev("ev_07") - .25;
    if (t < a || t >= S.ev("ev_19") - .25) return;
    const k = ease(t, a, a + .6);
    citizen(g, "got0", 560, "happy", shirt(0), [cheer(k, t)]);
    citizen(g, "got1", 620, "happy", shirt(1), [cheer(k, t)]);
    [680, 740, 800].forEach((x, i) => {
      citizen(g, "wait" + i, x, "worried", shirt(i + 2), null);
    });
  });

  // ev_09: Mia hurries toward the front of a growing queue
  g.at({ id: "ev_09" }, g => {
    const a = S.ev("ev_09") - .25;
    if (t < a || t >= S.ev("ev_19") - .25) return;
    [740, 800, 860].forEach((x, i) => {
      citizen(g, "hurry" + i, x, "worried", shirt(i + 1), null);
    });
  });

  // ev_11: more people see the banner and step into the queue
  g.at({ id: "ev_11" }, g => {
    const a = S.ev("ev_11") - .25;
    if (t < a || t >= S.ev("ev_19") - .25) return;
    [860, 920, 980].forEach((x, i) => {
      const xx = mix(1060, x, ease(t, a, a + 1.1));
      citizen(g, "join" + i, xx, "worried", shirt(i + 1), null);
    });
  });

  // ev_19: the crowd calms down
  g.at({ id: "ev_19" }, g => {
    const a = S.ev("ev_19") - .25;
    if (t < a) return;
    const k = ease(t, a, a + 1);
    [560, 620, 680, 740, 800, 860, 920, 980].forEach((x, i) => {
      citizen(g, "calm" + i, x, "calm", shirt(i), [shrug(k)]);
    });
  });

  // The queue group itself, drawn from the start of the video
  g.at({ id: "people" }, g => {
    if (t < S.ev("ev_04") - .25) return;
    citizen(g, "anchor", 1000, "calm", shirt(0), null);
  });
}

if (typeof draw === 'function') __d["people"] = draw; if (typeof drawTop === 'function') __top["people"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["people"] = e.message; }
try { (() => {
const M = S.col;
const ev = id => S.ev(id);

function houseIcon(g) {
  g.rect(0, 12, 70, 50, { fill: tint(M.money, M.ink, .35), round: 4 });
  g.shape([[-46, -10], [0, -52], [46, -10]], { fill: M.ink, soft: true });
}

function shopIcon(g) {
  g.rect(0, 10, 90, 56, { fill: dark(M.money), round: 6 });
  g.rect(0, -18, 110, 18, { fill: M.ink, round: 4 });
}

function draw(g, t) {
  // ev_02: Mia's coins slide into the bank's cash store
  g.at({ id: "ev_02" }, g => {
    const a = ev("ev_02");
    if (t < a - .25) return;
    for (let i = 0; i < 5; i++) {
      const s = a + i * .08;
      const k = ease(t, s, s + 1.0);
      const from = [880, 1060 - i * 26];
      const to = [150 + (i % 2) * 60, 1120 - i * 24];
      const p = arc(from, to, k, 160);
      g.circle(p[0], p[1], 24, { fill: M.money, line: 0 });
    }
  });

  // ev_05: loan coins go into a house and a shop; a chain stops them coming back
  g.at({ id: "ev_05" }, g => {
    const a = ev("ev_05");
    if (t < a - .25) return;
    const kk = pop(t, a);
    g.at({ x: 660, y: 880, s: kk }, g => houseIcon(g));
    g.at({ x: 940, y: 880, s: kk }, g => shopIcon(g));
    for (let i = 0; i < 3; i++) {
      const s = a + .1 + i * .1;
      const k1 = ease(t, s, s + .9);
      const p1 = arc([360, 1000], [660, 900], k1, 120);
      g.circle(p1[0], p1[1], 22, { fill: M.money, line: 0 });
      const k2 = ease(t, s + .1, s + 1.0);
      const p2 = arc([360, 1000], [940, 900], k2, 120);
      g.circle(p2[0], p2[1], 22, { fill: M.money, line: 0 });
    }
    const P = [630, 930], Q = [410, 1000];
    const ang = Math.atan2(Q[1] - P[1], Q[0] - P[0]) * 180 / Math.PI;
    for (let i = 0; i < 6; i++) {
      const f = i / 5;
      const x = P[0] + (Q[0] - P[0]) * f;
      const y = P[1] + (Q[1] - P[1]) * f;
      const sc = pop(t, a + .5 + i * .08);
      g.at({ x, y, s: sc, r: ang }, g => {
        g.rect(0, 0, 34, 16, { fill: M.ink, round: 8, line: 0 });
      });
    }
  });

  // ev_08: empty coin slots at the back of the queue
  g.at({ id: "ev_08" }, g => {
    const a = ev("ev_08");
    if (t < a - .25) return;
    const k = pop(t, a);
    for (let i = 0; i < 3; i++) {
      const x = 640 + i * 80;
      g.circle(x, 880, 30 * k, { fill: tint(M.money, M.ink, .5), line: 0 });
      g.circle(x, 880, 20 * k, { fill: M.bg, line: 0 });
    }
  });

  // ev_13: houses and shops pushed to a sale pile, pulled away cheaply
  g.at({ id: "ev_13" }, g => {
    const a = ev("ev_13");
    if (t < a - .25) return;
    const pile = [220, 1290];
    const items = [
      { from: [660, 880], shop: false, d: 0 },
      { from: [940, 880], shop: true, d: .15 },
    ];
    items.forEach(it => {
      const k = ease(t, a + it.d, a + it.d + .8);
      const p = arc(it.from, pile, k, 120);
      g.at({ x: p[0], y: p[1], s: 1 - .3 * k }, g => {
        if (it.shop) shopIcon(g); else houseIcon(g);
      });
    });
    for (let i = 0; i < 2; i++) {
      const s = a + .9 + i * .12;
      const k = ease(t, s, s + .7);
      const p = arc([220, 1300], [380, 1330], k, 60);
      g.circle(p[0], p[1], 16, { fill: M.money, line: 0 });
    }
  });

  // ev_16: a protective shield forms over Mia's coins (right sky)
  g.at({ id: "ev_16" }, g => {
    const a = ev("ev_16");
    if (t < a - .25) return;
    const k = pop(t, a);
    const cx = 950, cy = 700, r = 90 * k;
    const pts = [];
    for (let i = 0; i <= 24; i++) {
      const ang = Math.PI + i * Math.PI / 24;
      pts.push([cx + r * Math.cos(ang), cy + r * Math.sin(ang)]);
    }
    g.shape(pts, { fill: light(M.money), soft: true });
    g.circle(930, 700, 20 * k, { fill: M.money, line: 0 });
    g.circle(960, 700, 20 * k, { fill: M.money, line: 0 });
    g.circle(945, 672, 20 * k, { fill: M.money, line: 0 });
  });

  // ev_18: a large central vault; its coins flow into the bank
  g.at({ id: "ev_18" }, g => {
    const a = ev("ev_18");
    if (t < a - .25) return;
    const k = pop(t, a);
    g.at({ x: 730, y: 680, s: k }, g => {
      g.rect(0, 0, 180, 240, { fill: M.bankDark, round: 14 });
      g.circle(0, 0, 36, { fill: M.money, line: 0 });
    });
    for (let i = 0; i < 6; i++) {
      const s = a + .4 + i * .12;
      if (t < s) continue;
      const kk = ease(t, s, s + 1.0);
      const p = arc([640, 700 + i * 8], [360, 1010], kk, 140);
      g.circle(p[0], p[1], 20, { fill: M.money, line: 0 });
    }
  });
}

if (typeof draw === 'function') __d["money"] = draw; if (typeof drawTop === 'function') __top["money"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["money"] = e.message; }
try { (() => {
function draw(g, t) {
  // ev_03: the label 100 sits above the coins, then 10 and 90 split off beside them
  g.at({ id: "ev_03", a: ease(t, S.ev("ev_03") - .25, S.ev("ev_03") + .15) * (1 - ease(t, line(4).s - .3, line(4).s)) }, g => {
    const k = ease(t, S.ev("ev_03") + .3, S.ev("ev_03") + .8);
    const [x10, y10] = mix([240, 300], [170, 380], k);
    const [x90, y90] = mix([420, 300], [490, 380], k);
    g.text("100", 330, 200, { size: 100, color: S.col.ink, plate: "#fff" });
    g.text("10", x10, y10, { size: 84, color: S.col.ink, plate: "#fff" });
    g.text("90", x90, y90, { size: 84, color: S.col.ink, plate: "#fff" });
  });

  // ev_06: a speech bubble with a question drifts toward the bank, kept inside x 40..1040
  g.at({ id: "ev_06", a: ease(t, S.ev("ev_06") - .25, S.ev("ev_06")) * (1 - ease(t, line(6).e - .2, line(6).e)) }, g => {
    const k = ease(t, S.ev("ev_06"), line(5).e);
    const x = mix(760, 520, k);
    g.text("Still safe?", x, 300, { size: 60, color: S.col.ink, plate: "#fff" });
  });

  // ev_10: a headline banner about the queue appears above the bank at full size
  g.at({ id: "ev_10", a: ease(t, S.ev("ev_10") - .25, S.ev("ev_10")) * (1 - ease(t, line(9).s - .3, line(9).s)) }, g => {
    g.at({ x: 540, y: 240 }, g => {
      g.text("QUEUE OUTSIDE", 0, 0, { size: 80, color: S.col.ink, plate: "#fff" });
    });
  });

  // ev_17: a limit line marks the top of the shield, with a label
  g.at({ id: "ev_17", a: ease(t, S.ev("ev_17") - .25, S.ev("ev_17")) }, g => {
    g.line([[600, 400], [1000, 400]], { w: 8, color: S.col.ink, dash: [20, 16], draw: ease(t, S.ev("ev_17") - .25, S.ev("ev_17") + .5) });
    g.text("Up to this line", 790, 320, { size: 60, color: S.col.ink, plate: "#fff" });
  });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, TIMES.length, (g, t) => { g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of ["bank", "people", "money", "labels"]) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; } finally { g.c.restore(); } } });
