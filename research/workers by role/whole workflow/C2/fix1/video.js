globalThis.ROLE_ERRORS = {};
const S = { col: {}, zone: {} };
try {
S.col = {bg:'#f4ecdc', ground:'#c9b99a', bank:'#2f5fb3', bankDark:'#1d3d78', mia:'#e8543f', people:'#6b6577', money:'#2e9e5b', paper:'#fffaf0', ink:'#1f1b2d'};
// Canvas 1080x1920. y grows downward. Zones are x 40..1040, y 90..1360.
S.zone = {
  labels: {x0:40,  y0:90,  x1:1040, y1:420},  // text only, drawTop; nobody else draws here
  money:  {x0:40,  y0:440, x1:1040, y1:700},  // sky band: loans, houses, central bank, protection
  bank:   {x0:40,  y0:720, x1:620,  y1:1140}, // building, door, cash store
  people: {x0:40,  y0:1150,x1:1040, y1:1360}  // Mia and queue, standing on the ground
};
S.ground = 1340;                              // ground line; feet of everyone; bank base sits at 1140 on a plinth down to here
S.door = {x:500, y:1140};                     // bottom centre of the door (bank draws it); queue heads here
S.vault = {x:110, y:920, w:260, h:180};       // top-left + size; cash store inside the bank facade
// bank: draws the vault frame and the cash stack in it (stored cash only). Plinth/steps may fill y 1140..1340 for x 40..620.
// money: draws coins/notes only when MOVING or outside the vault; they may fly over the bank to reach S.vault or S.door.
// money: houses, sold-off things and central bank go in the money band, or x 660..1040, y 720..1140 (free space beside the bank).
S.mia = {x:700, y:1340, h:190};               // y = her feet; Mia stays within the people zone, visible always
// people: others are no taller than 170; the queue runs from below S.door rightward (x 500..1040), skipping a gap around Mia.
// people: draw no money in hands; money role draws it (Mia's hand is about x 740, y 1240).

} catch (e) { ROLE_ERRORS.sheet = e.message; }
globalThis.SHEET_COL = S.col;
S.events = {"ev_01": {"id": "ev_01", "line": 1, "word": "bank", "owner": "bank", "what": "Dark cracks spread across the bank building's facade."}, "ev_02": {"id": "ev_02", "line": 1, "word": "savings", "owner": "people", "what": "Mia stands at the bank door holding her savings book."}, "ev_03": {"id": "ev_03", "line": 2, "word": "100", "owner": "labels", "what": "The label 100 appears over Mia's coins going into the bank."}, "ev_04": {"id": "ev_04", "line": 2, "word": "lends", "owner": "money", "what": "Ninety coins slide out of the bank as a loan."}, "ev_05": {"id": "ev_05", "line": 3, "word": "house", "owner": "money", "what": "Coins of Mia's savings are shown locked inside a house, out of reach."}, "ev_06": {"id": "ev_06", "line": 4, "word": "houses", "owner": "money", "what": "Loaned coins turn into houses and stay locked in place."}, "ev_07": {"id": "ev_07", "line": 5, "word": "rumour", "owner": "labels", "what": "A speech bubble reading rumour drifts toward the bank."}, "ev_08": {"id": "ev_08", "line": 6, "word": "fears", "owner": "people", "what": "Mia's face tightens as she hears the rumour."}, "ev_09": {"id": "ev_09", "line": 7, "word": "First", "owner": "people", "what": "The first people rush through the bank door with bags."}, "ev_10": {"id": "ev_10", "line": 7, "word": "nothing", "owner": "money", "what": "A later person's money bag hangs empty."}, "ev_11": {"id": "ev_11", "line": 8, "word": "queue", "owner": "people", "what": "A long line of people forms outside the bank."}, "ev_12": {"id": "ev_12", "line": 8, "word": "news", "owner": "labels", "what": "A news headline flashes on a screen above the queue."}, "ev_13": {"id": "ev_13", "line": 9, "word": "sell", "owner": "money", "what": "The bank sells a house and cash flows out at a loss."}, "ev_14": {"id": "ev_14", "line": 10, "word": "fail", "owner": "bank", "what": "The bank building tilts and its doors slam shut."}, "ev_15": {"id": "ev_15", "line": 11, "word": "insurance", "owner": "money", "what": "A shield of state money appears around the bank's cash."}, "ev_16": {"id": "ev_16", "line": 11, "word": "calm", "owner": "people", "what": "Mia relaxes and stands calm by the door."}, "ev_17": {"id": "ev_17", "line": 12, "word": "central", "owner": "money", "what": "Cash flows from a central bank vault into the bank."}, "ev_18": {"id": "ev_18", "line": 13, "word": "money", "owner": "people", "what": "Mia keeps her money in her hands while calm people stay near the bank."}, "ev_19": {"id": "ev_19", "line": 13, "word": "reason", "owner": "people", "what": "Mia stands calm, holding her money as the crowd thins."}};
S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };
const __d = {}, __top = {};
try { (() => {
function bankTilt(t) {
  return -6 * ease(t, S.ev("ev_14"), S.ev("ev_14") + 1.2);
}

function bankStore(t) {
  var a = ease(t, line(9).s, line(9).e);
  var b = ease(t, line(12).s, line(12).e);
  var v = 1 - 0.85 * a + 0.85 * b;
  return Math.max(0, Math.min(1, v));
}

function draw(g, t) {
  // plinth, fixed to the ground
  g.rect(330, 1240, 580, 200, { fill: S.col.bankDark, round: 0 });

  // the bank building, pivot at its base centre
  g.at({ id: "bank", x: 330, y: 1140, r: bankTilt(t) }, g => {
    g.rect(0, -190, 520, 380, { fill: S.col.bank, round: 6 });
    g.shape([[-260, -380], [0, -420], [260, -380]], { fill: S.col.bankDark });

    // windows
    g.rect(-170, -300, 60, 70, { fill: S.col.paper });
    g.rect(170, -300, 60, 70, { fill: S.col.paper });

    // cash store (vault frame)
    g.rect(-90, -130, 260, 180, { fill: S.col.bankDark });

    // stored cash: six rows that empty and refill
    var store = bankStore(t);
    for (var i = 0; i < 6; i++) {
      var lv = Math.max(0, Math.min(1, store * 6 - i));
      if (lv > 0) {
        g.rect(-90, -52 - i * 28, 230, 22 * lv, { fill: S.col.money });
      }
    }

    // door
    g.rect(170, -85, 110, 170, { fill: S.col.bankDark, round: 0 });
  });

  // event 1: cracks spread across the facade
  g.at({ id: "ev_01", x: 330, y: 1140, r: bankTilt(t) }, g => {
    var a = S.ev("ev_01");
    if (t < a - 0.25) return;
    var k = ease(t, a, a + 1);
    g.line([[-210, -340], [-175, -300], [-195, -258], [-160, -225]], { w: 8, color: S.col.ink, draw: k });
    g.line([[70, -350], [100, -310], [78, -270]], { w: 8, color: S.col.ink, draw: k });
    g.line([[200, -330], [230, -300], [215, -265]], { w: 8, color: S.col.ink, draw: k });
  });

  // event 10: the bank tilts and its doors slam shut
  g.at({ id: "ev_14", x: 330, y: 1140, r: bankTilt(t) }, g => {
    var a = S.ev("ev_14");
    if (t < a - 0.25) return;
    var slam = -236 + 76 * ease(t, a, a + 0.4);
    g.rect(170, slam, 120, 16, { fill: S.col.ink });
  });
}

if (typeof draw === 'function') __d["bank"] = draw; if (typeof drawTop === 'function') __top["bank"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bank"] = e.message; }
try { (() => {
// people file: Mia and the queue. Only the people zone is drawn here.

function draw(g, t) {
  const L = (n) => line(n);
  const mood = (t < L(5).s) ? "calm"
    : (t < L(6).s) ? "calm"
    : (t < L(10).s) ? "worried"
    : (t < L(11).s) ? "scared"
    : (t < L(13).s) ? "calm"
    : "happy";

  // Mia: visible from second 0 to the end, stands at the door at the start
  g.at({ id: "mia" }, g => {
    const go = path(t, S.mia.x, [0, 0], [at("fears"), S.mia.x]);
    man(g, {
      id: "mia",
      x: S.mia.x,
      y: S.mia.y,
      h: S.mia.h,
      shirt: S.col.mia,
      hair: "#3a2a1f",
      skin: "#f2c9a0",
      style: "long",
      face: { mood: mood, talk: talking(t, L(1).s, L(13).e) },
      do: [
        point(land(t, "savings", "ease", .6), [S.door.x, 1200]),
        think(land(t, "fears"), t)
      ]
    });
  });

  // Ev 02: Mia at the door with her savings book
  g.at({ id: "ev_02" }, g => {
    if (t < S.ev("ev_02") - .25) return;
    g.rect(640, 1250, 60, 40, { fill: S.col.paper, round: 4 });
  });

  // Ev 08: Mia's face tightens on the rumour
  g.at({ id: "ev_08" }, g => {
    if (t < S.ev("ev_08") - .25) return;
    g.face(S.mia.x, S.mia.y - 600, 90, { mood: "worried" });
  });

  // Ev 09: first people rush through the door with bags, the queue of several grows from the two at the counter
  g.at({ id: "ev_09" }, g => {
    if (t < S.ev("ev_09") - .25) return;
    const k = ease(t, S.ev("ev_09"), S.ev("ev_09") + .8);
    man(g, { id: "f1", x: mix(980, 600, k), y: S.ground, h: 170, shirt: S.col.people, hair: "#333", skin: "#c99a70", style: "short", face: { mood: "scared" }, do: [] });
    man(g, { id: "f2", x: mix(1010, 680, k), y: S.ground, h: 170, shirt: S.col.people, hair: "#111", skin: "#e8bd95", style: "short", face: { mood: "scared" }, do: [] });
    man(g, { id: "f3", x: mix(1040, 760, k), y: S.ground, h: 170, shirt: S.col.people, hair: "#444", skin: "#b98a62", style: "short", face: { mood: "scared" }, do: [] });
  });

  // Ev 11: long queue forms outside the bank, filling the street in front of the bank
  g.at({ id: "ev_11" }, g => {
    if (t < S.ev("ev_11") - .25) return;
    const k = ease(t, S.ev("ev_11"), S.ev("ev_11") + 1.2);
    for (let i = 0; i < 7; i++) {
      const x = mix(1010, 540 + i * 80, k);
      man(g, { id: "qq" + i, x: x, y: S.ground, h: 170, shirt: S.col.people, hair: ["#222", "#555", "#333"][i % 3], skin: "#d9a777", style: "short", face: { mood: "worried" }, do: [] });
    }
  });

  // Ev 16: Mia relaxes, calm by the door
  g.at({ id: "ev_16" }, g => {
    if (t < S.ev("ev_16") - .25) return;
    g.face(S.mia.x, S.mia.y - 600, 90, { mood: "calm" });
  });

  // Ev 18/19: Mia holds her money, crowd thins, calm people stay near the bank
  g.at({ id: "ev_18" }, g => {
    if (t < S.ev("ev_18") - .25) return;
    const k = ease(t, S.ev("ev_18"), S.ev("ev_18") + 1);
    for (let i = 0; i < 4; i++) {
      man(g, { id: "calm" + i, x: mix(860 + i * 70, 620 + i * 90, k), y: S.ground, h: 170, shirt: S.col.people, hair: "#444", skin: "#e0b48a", style: "short", face: { mood: "calm" }, do: [] });
    }
  });

  g.at({ id: "ev_19" }, g => {
    if (t < S.ev("ev_19") - .25) return;
    g.face(S.mia.x, S.mia.y - 600, 90, { mood: "calm" });
  });
}

if (typeof draw === 'function') __d["people"] = draw; if (typeof drawTop === 'function') __top["people"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["people"] = e.message; }
try { (() => {
// money role file: coins, loans, houses, sold cash, central bank cash, insurance

function draw(g, t) {
  // ev_05 line 3: coins of Mia's savings are locked inside a house, out of reach
  g.at({ id: "ev_05" }, g => {
    if (t < S.ev("ev_05") - 0.25) return;
    const k = pop(t, S.ev("ev_05"));
    g.at({ x: 860, y: 600, s: k, id: "lockedHouse" }, g => {
      g.rect(0, 0, 110, 90, { fill: [S.col.paper, tint(S.col.paper, S.col.ground, .3)], round: 6 });
      g.shape([[-70, -45], [0, -105], [70, -45]], { fill: S.col.bankDark });
      for (let i = 0; i < 3; i++) {
        g.circle(-30 + i * 30, 12, 14, { fill: [S.col.money, dark(S.col.money)] });
      }
    });
  });

  // ev_04 line 2: ninety coins slide out of the bank as a loan
  g.at({ id: "ev_04" }, g => {
    if (t < S.ev("ev_04") - 0.25) return;
    const k = ease(t, S.ev("ev_04"), S.ev("ev_04") + 1.2);
    for (let i = 0; i < 9; i++) {
      const p = clamp(k * 1.4 - i * 0.08, 0, 1);
      const x = mix(560, 880, p);
      const y = mix(1000, 1240, p) + Math.sin(p * Math.PI) * -90;
      g.circle(x, y, 22, { fill: [S.col.money, dark(S.col.money)] });
    }
  });

  // ev_06 line 4: loaned coins turn into houses and stay locked in place
  g.at({ id: "ev_06" }, g => {
    const k = pop(t, S.ev("ev_06"));
    const houses = [[760, 880], [880, 880], [960, 930]];
    houses.forEach(([x, y], i) => {
      const s = clamp(k - i * 0.15, 0, 1);
      if (s <= 0) return;
      g.at({ x, y, s, id: "house" + i }, g => {
        g.rect(0, 0, 110, 90, { fill: [S.col.paper, tint(S.col.paper, S.col.ground, .3)], round: 6 });
        g.shape([[-70, -45], [0, -105], [70, -45]], { fill: S.col.bankDark });
        g.rect(0, 26, 26, 38, { fill: S.col.ink });
      });
    });
  });

  // ev_10 line 7: a later person's money bag hangs empty
  g.at({ id: "ev_10" }, g => {
    if (t < S.ev("ev_10") - 0.25) return;
    const k = pop(t, S.ev("ev_10"));
    g.at({ x: 900, y: 1200, s: k, id: "emptyBag" }, g => {
      g.line([[-6, -90], [0, -120], [6, -90]], { w: 6, color: S.col.ink });
      g.shape([[-40, -90], [40, -90], [52, 40], [-52, 40]], { fill: [S.col.paper, tint(S.col.paper, S.col.ground, .4)], soft: true });
      g.text("nothing", 0, -10, { size: 44, color: S.col.ink });
    });
  });

  // ev_13 line 9: the bank sells a house and cash flows out at a loss
  g.at({ id: "ev_13" }, g => {
    if (t < S.ev("ev_13") - 0.25) return;
    const k = ease(t, S.ev("ev_13"), S.ev("ev_13") + 1.4);
    const hx = mix(760, 1000, k);
    const hy = mix(880, 1200, k);
    g.at({ x: hx, y: hy, s: 1 - k * 0.4, id: "soldHouse" }, g => {
      g.rect(0, 0, 110, 90, { fill: [S.col.paper, tint(S.col.paper, S.col.ground, .3)], round: 6 });
      g.shape([[-70, -45], [0, -105], [70, -45]], { fill: S.col.bankDark });
    });
    for (let i = 0; i < 7; i++) {
      const p = clamp(k * 1.5 - i * 0.07, 0, 1);
      const x = mix(560, 240, p);
      const y = mix(1080, 1230, p) + Math.sin(p * Math.PI) * -60;
      g.circle(x, y, 20, { fill: [S.col.money, dark(S.col.money)] });
    }
  });

  // ev_15 line 11: a shield of state money appears around the bank's cash
  g.at({ id: "ev_15" }, g => {
    if (t < S.ev("ev_15") - 0.25) return;
    const k = ease(t, S.ev("ev_15"), S.ev("ev_15") + .8);
    g.ring(230, 1000, 170 * k, 170 * k, 1);
  });

  // ev_17 line 12: cash flows from a central bank vault into the bank
  g.at({ id: "ev_17" }, g => {
    if (t < S.ev("ev_17") - 0.25) return;
    const k = ease(t, S.ev("ev_17"), S.ev("ev_17") + 1.4);
    g.rect(960, 820, 130, 110, { fill: [S.col.bankDark, S.col.bank], round: 10 });
    g.text("CB", 960, 820, { size: 50, color: S.col.paper });
    for (let i = 0; i < 8; i++) {
      const p = clamp(k * 1.4 - i * 0.08, 0, 1);
      const x = mix(960, 620, p);
      const y = mix(860, 1040, p) + Math.sin(p * Math.PI) * -80;
      g.circle(x, y, 20, { fill: [S.col.money, dark(S.col.money)] });
    }
  });
}

if (typeof draw === 'function') __d["money"] = draw; if (typeof drawTop === 'function') __top["money"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["money"] = e.message; }
try { (() => {
function drawTop(g, t) {
  const a100 = S.ev("ev_03");
  const a90 = S.ev("ev_04");
  const a10 = (a100 + a90) / 2;
  const e2 = line(2).e;

  // 100: Mia's coins going in (line 2)
  g.at({ id: "ev_03", x: 700, y: 250, s: pop(t, a100) * (1 - ease(t, a10 - 0.15, a10)) }, g => {
    g.text("100", 0, 0, { size: 150, color: S.col.bank, plate: S.col.paper });
  });

  // 10: the part the bank keeps (line 2)
  g.at({ id: "lab_10", x: 560, y: 250, s: pop(t, a10) * (1 - ease(t, a90 - 0.15, a90)) }, g => {
    g.text("10", 0, 0, { size: 150, color: S.col.bankDark, plate: S.col.paper });
  });

  // 90: the part lent out (line 2)
  g.at({ id: "lab_90", x: 560, y: 250, s: pop(t, a90) * (1 - ease(t, e2, e2 + 0.2)) }, g => {
    g.text("90", 0, 0, { size: 150, color: S.col.money, plate: S.col.paper });
  });

  // rumour: speech bubble drifting toward the bank (line 5, gone by end of line 6)
  const a7 = S.ev("ev_07");
  const e6 = line(6).e;
  const p7 = ease(t, a7, a7 + 0.8);
  g.at({ id: "ev_07", x: mix(820, 560, p7), y: 200, s: pop(t, a7) * (1 - ease(t, e6 - 0.1, e6)) }, g => {
    g.text("rumour", 0, 0, { size: 110, color: S.col.ink, plate: S.col.paper });
  });

  // news headline flashing above the queue (line 8, gone by end of line 9)
  const a12 = S.ev("ev_12");
  const e9 = line(9).e;
  g.at({ id: "ev_12", x: 540, y: 230, s: pop(t, a12) * (1 - ease(t, e9 - 0.1, e9)) }, g => {
    g.text("NEWS", 0, 0, { size: 150, color: S.col.paper, plate: S.col.ink });
  });
}

function draw(g, t) {}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, TIMES.length, (g, t) => { g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of ["bank", "people", "money", "labels"]) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; } finally { g.c.restore(); } } });
