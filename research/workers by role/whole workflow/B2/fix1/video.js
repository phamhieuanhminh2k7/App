globalThis.ROLE_ERRORS = {};
const S = { col: {}, zone: {} };
try {
S.col = {bg:'#f4efe4', ground:'#c9b994', bank:'#2f5fb3', bankDark:'#1d3c75', mia:'#e2553d', people:'#6b6f7b', money:'#2e9e5b', paper:'#fffaf0', ink:'#1b1b22'};

S.ground = 1180; // street line; bank, Mia, the queue and houses stand on it

S.zone = {
  labels: {x0:40,  y0:90,   x1:1040, y1:420},  // text only; nobody else draws here
  bank:   {x0:40,  y0:440,  x1:620,  y1:1180}, // building, door and cash store, left side
  money:  {x0:640, y0:440,  x1:1040, y1:940},  // right side, above people: bakery, loans, sold assets, central bank, protection
  people: {x0:40,  y0:950,  x1:1040, y1:1360}  // Mia and queue, in front of the bank's base; heads stay below y 950
};
// Money may also travel across the bank zone (deposit: Mia to vault or door; payouts: vault to door to people; loan: vault to bakery).
// Houses and the bakery are drawn by money, inside zone.money, with their base at y 940.

S.door = {x:500, y:1180}; // bottom centre of the door, 140 wide x 220 high; queue head stands here

S.vault = {x:90, y:760, w:300, h:220}; // top-left and size: a window into the cash store, drawn by bank
// bank draws the cash inside the vault (10 of 100 kept, emptying, refilling); money draws only cash outside or in transit.
// People pass in front of the vault's lower edge at most: keep vault content readable above y 950.

S.mia = {x:760, y:1330, h:330}; // home spot; feet at y. She may walk to the door or queue and return.
// The queue starts at S.door.x and runs rightward, feet y 1210..1300; others are shorter than or equal to Mia (h 260..320).
// Draw order: bank, money, people, then labels (drawTop) on top.
// Keep the far right x 660..1040, y 950..1010 clear of tall money shapes: heads are there.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
globalThis.SHEET_COL = S.col;
S.events = {"ev_01": {"id": "ev_01", "line": 1, "word": "bank", "owner": "bank", "what": "The bank building stands in the centre, with its cash store visible inside."}, "ev_02": {"id": "ev_02", "line": 1, "word": "isn't", "owner": "money", "what": "Most of the coins inside the bank fade out, leaving only a few."}, "ev_03": {"id": "ev_03", "line": 2, "word": "Mia", "owner": "people", "what": "Mia walks up to the bank door and hands over her coins."}, "ev_04": {"id": "ev_04", "line": 2, "word": "100", "owner": "labels", "what": "A label reading 100 appears over Mia's coins as they go in."}, "ev_05": {"id": "ev_05", "line": 2, "word": "keeps", "owner": "money", "what": "Only 10 coins stay in the cash store; the rest are set aside."}, "ev_06": {"id": "ev_06", "line": 3, "word": "house", "owner": "money", "what": "The other 90 coins travel across the street and settle into a house."}, "ev_07": {"id": "ev_07", "line": 3, "word": "pull", "owner": "labels", "what": "A label reading LOCKED rides on the coins inside the house."}, "ev_08": {"id": "ev_08", "line": 4, "word": "few", "owner": "people", "what": "Only a few people stand at the counter asking for cash."}, "ev_09": {"id": "ev_09", "line": 5, "word": "cannot", "owner": "money", "what": "The loaned coins sit locked inside the bakery and do not come back."}, "ev_10": {"id": "ev_10", "line": 6, "word": "rumour", "owner": "labels", "what": "A speech bubble spreads a rumour from one person to the next."}, "ev_11": {"id": "ev_11", "line": 6, "word": "lacks", "owner": "bank", "what": "The bank's cash store looks half empty."}, "ev_12": {"id": "ev_12", "line": 7, "word": "queue", "owner": "people", "what": "A queue grows on the left side of the bank as more people arrive, and Mia joins its back."}, "ev_13": {"id": "ev_13", "line": 8, "word": "nothing", "owner": "people", "what": "People at the front receive coins while those at the back get empty hands."}, "ev_14": {"id": "ev_14", "line": 9, "word": "hurries", "owner": "people", "what": "The whole crowd rushes forward, pushing to reach the counter first."}, "ev_15": {"id": "ev_15", "line": 9, "word": "news", "owner": "labels", "what": "A headline reading NEWS pops up and more people run toward the bank."}, "ev_16": {"id": "ev_16", "line": 10, "word": "runs", "owner": "bank", "what": "The cash store empties completely as the crowd takes every last coin."}, "ev_17": {"id": "ev_17", "line": 10, "word": "loss", "owner": "money", "what": "The bank's houses and bonds are sold off cheaply, with coins falling short."}, "ev_18": {"id": "ev_18", "line": 10, "word": "fail", "owner": "bank", "what": "The bank building cracks and its doors close, though it was healthy before."}, "ev_19": {"id": "ev_19", "line": 11, "word": "repays", "owner": "money", "what": "A state shield pays coins back to Mia, up to a marked limit."}, "ev_20": {"id": "ev_20", "line": 12, "word": "lend", "owner": "money", "what": "Coins from the central bank flow into the bank's cash store."}, "ev_21": {"id": "ev_21", "line": 13, "word": "home", "owner": "people", "what": "Mia sits calmly at home while the queue has disappeared."}, "ev_22": {"id": "ev_22", "line": 13, "word": "safe", "owner": "bank", "what": "A protective shield hovers over the bank building, and the queue is gone."}};
S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };
const __d = {}, __top = {};
try { (() => {
// bank worker: draws only the bank building, its door, and its cash store.
// Events owned by bank: ev_01 (building), ev_11 (store half empty), ev_16 (store empties), ev_18 (cracks and closes), ev_22 (protective shield).

function draw(g, t) {
  // Building: visible from second 0 as the bank itself; ev_01 fades it in on its own word.
  const t01 = S.ev("ev_01");
  const k01 = t01 != null ? ease(t, t01 - 0.25, t01 + 0.5) : 1;

  g.at({ id: "bank" }, g => {
    g.rect(540, 830, 480, 660, { fill: S.col.bank, round: 14, opacity: k01 });
    g.rect(540, 500, 520, 60, { fill: S.col.bankDark, round: 10, opacity: k01 });
    for (let i = 0; i < 4; i++) {
      g.rect(330 + i * 140, 880, 26, 520, { fill: S.col.paper, round: 4, opacity: k01 });
    }
    g.rect(540, 1070, 160, 240, { fill: S.col.bankDark, round: 8, opacity: k01 });
    g.rect(540, 1080, 140, 220, { fill: S.col.bankDark, round: 6, opacity: k01 });
  });

  // Cash store window: visible on the front, left-centre.
  const vx = S.vault.x, vy = S.vault.y, vw = S.vault.w, vh = S.vault.h;
  const vaultCx = vx + vw / 2, vaultCy = vy + vh / 2;
  const y0 = vy;

  g.at({ id: "vault_frame" }, g => {
    g.rect(vaultCx, vaultCy, vw + 16, vh + 16, { fill: S.col.bankDark, round: 10, opacity: k01 });
    g.rect(vaultCx, vaultCy, vw, vh, { fill: S.col.paper, round: 8, opacity: k01 });
  });

  // Fill level: full at start, half-empty at ev_11, empty at ev_16.
  let fill = 1;
  const tLacks = S.ev("ev_11");
  const tRuns = S.ev("ev_16");
  if (tLacks != null) fill = lerpFill(fill, 0.5, tLacks, t, 0.6);
  if (tRuns != null) fill = lerpFill(fill, 0, tRuns, t, 0.9);
  fill = Math.max(0, Math.min(1, fill));

  g.at({ id: "vault_cash" }, g => {
    const h = vh * 0.8 * fill;
    if (h > 2) {
      g.rect(vaultCx, y0 + vh - 8 - h / 2, vw - 24, h, { fill: S.col.money, round: 6 });
    }
  });

  // ev_11: the bank's cash store looks half empty.
  const t11 = S.ev("ev_11");
  if (t11 != null && t >= t11 - 0.25) {
    const k = ease(t, t11 - 0.25, t11 + 0.5);
    g.at({ id: "ev_11" }, g => {
      g.rect(vaultCx, vaultCy, vw + 24, vh + 24, { fill: null, line: 6, color: S.col.ink, opacity: 0.5 * k });
    });
  }

  // ev_16: the cash store empties completely as the crowd takes every last coin.
  const t16 = S.ev("ev_16");
  if (t16 != null && t >= t16 - 0.25) {
    const k = ease(t, t16 - 0.25, t16 + 0.6);
    g.at({ id: "ev_16" }, g => {
      g.rect(vaultCx, vaultCy, vw - 8, vh - 8, { fill: S.col.bankDark, round: 8, opacity: 0.25 * k });
    });
  }

  // ev_18: building cracks and doors close, bank looks healthy before.
  const tFail = S.ev("ev_18");
  if (tFail != null && t >= tFail - 0.25) {
    const k = ease(t, tFail - 0.25, tFail + 0.5);
    g.at({ id: "cracks" }, g => {
      g.line([[600, 700], [630, 780], [610, 860], [650, 940]], { w: 8, color: S.col.ink, draw: k, soft: true });
      g.line([[470, 760], [490, 840], [460, 920]], { w: 6, color: S.col.ink, draw: k, soft: true });
    });
    g.at({ id: "door_closed" }, g => {
      g.rect(540, 1150, 150, 230, { fill: S.col.ink, round: 6, opacity: k });
    });
  }
}

function lerpFill(current, target, startT, t, dur) {
  if (t < startT) return current;
  const k = ease(t, startT, startT + dur);
  return current + (target - current) * k;
}

// ev_22: protective shield over the bank building, queue gone.
function drawTop(g, t) {
  const tSafe = S.ev("ev_22");
  if (tSafe == null || t < tSafe - 0.25) return;
  const k = ease(t, tSafe - 0.25, tSafe + 0.5);
  g.at({ id: "ev_22" }, g => {
    g.shape([[540, 470], [820, 560], [800, 760], [540, 840], [280, 760], [260, 560]], {
      fill: S.col.money, soft: true, opacity: 0.35 * k
    });
  });
}

if (typeof draw === 'function') __d["bank"] = draw; if (typeof drawTop === 'function') __top["bank"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bank"] = e.message; }
try { (() => {
function draw(g, t) {
  const fadeIn = (ev) => ease(t, S.ev(ev) - 0.25, S.ev(ev));
  const fadeOut = 1 - ease(t, S.ev("ev_21") - 0.5, S.ev("ev_21"));

  const miaPath = path(t, 720,
    [line(1).s, 200],
    [S.ev("ev_03"), 520],
    [S.ev("ev_12"), 1010],
    [S.ev("ev_21") - 0.25, 1010],
    [S.ev("ev_21"), 760, 0.3]);

  const miaMood = t < line(2).s ? "calm"
    : t < line(6).s ? "happy"
    : t < line(7).s ? "worried"
    : t < line(9).s ? "scared"
    : t < line(13).s ? "worried"
    : "calm";

  g.at({ id: "mia" }, g => {
    man(g, {
      id: "mia",
      go: miaPath,
      y: 1330,
      h: 330,
      shirt: "#e2553d",
      hair: "#3a2a20",
      skin: "#f1c9a5",
      style: "long",
      face: { mood: miaMood }
    });
  });

  g.at({ id: "people" }, g => {

    // Line 2: teller takes Mia's coins at the counter
    g.at({ id: "ev_03", a: fadeIn("ev_03") }, g => {
      man(g, {
        id: "teller",
        x: 380,
        y: 1300,
        h: 280,
        shirt: S.col.bankDark,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [point(ease(t, S.ev("ev_03") - 0.25, S.ev("ev_03") + 0.25), [520, 1250])],
        face: { mood: "calm" }
      });
    });

    // Line 4: a few people at the counter asking for cash
    g.at({ id: "ev_08", a: fadeIn("ev_08") * fadeOut }, g => {
      man(g, {
        id: "c0",
        x: 620,
        y: 1300,
        h: 270,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        face: { mood: "calm" }
      });
      man(g, {
        id: "c1",
        x: 720,
        y: 1300,
        h: 280,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        face: { mood: "calm" }
      });
    });

    // Line 7: the queue grows on the left side of the bank
    g.at({ id: "ev_12", a: fadeIn("ev_12") * fadeOut }, g => {
      man(g, {
        id: "q2",
        x: 820,
        y: 1300,
        h: 260,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        face: { mood: "worried" }
      });
      man(g, {
        id: "q3",
        x: 920,
        y: 1300,
        h: 290,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        face: { mood: "worried" }
      });
    });

    // Line 8: front receives coins, back gets empty hands
    g.at({ id: "ev_13", a: fadeIn("ev_13") * fadeOut }, g => {
      const k13 = ease(t, S.ev("ev_13") - 0.25, S.ev("ev_13") + 0.5);
      man(g, {
        id: "front",
        x: 620,
        y: 1300,
        h: 270,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [cheer(k13, t)],
        face: { mood: "happy" }
      });
      man(g, {
        id: "back1",
        x: 720,
        y: 1300,
        h: 280,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [shrug(k13)],
        face: { mood: "sad" }
      });
      man(g, {
        id: "back2",
        x: 820,
        y: 1300,
        h: 260,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [shrug(k13)],
        face: { mood: "sad" }
      });
      man(g, {
        id: "back3",
        x: 920,
        y: 1300,
        h: 290,
        shirt: S.col.people,
        hair: "#2a2a2a",
        skin: "#e8b990",
        style: "short",
        do: [shrug(k13)],
        face: { mood: "sad" }
      });
    });

    // Line 9: the whole crowd rushes toward the counter
    g.at({ id: "ev_14", a: fadeIn("ev_14") * fadeOut }, g => {
      const k = ease(t, S.ev("ev_14"), line(9).e);
      for (let i = 0; i < 4; i++) {
        const x = 620 + i * 100 - k * 80;
        man(g, {
          id: "rush" + i,
          x: x,
          y: 1300,
          h: 280,
          shirt: S.col.people,
          hair: "#2a2a2a",
          skin: "#e8b990",
          style: "short",
          do: [push(k, t)],
          face: { mood: "scared" }
        });
      }
    });

    // Line 13: Mia sits calmly at home, the queue has gone
    g.at({ id: "ev_21", a: fadeIn("ev_21") }, g => {
      man(g, {
        id: "home",
        x: 760,
        y: 1330,
        h: 330,
        shirt: "#e2553d",
        hair: "#3a2a20",
        skin: "#f1c9a5",
        style: "long",
        do: [sitPose(ease(t, S.ev("ev_21") - 0.25, S.ev("ev_21")))],
        face: { mood: "calm" }
      });
    });

  });
}

if (typeof draw === 'function') __d["people"] = draw; if (typeof drawTop === 'function') __top["people"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["people"] = e.message; }
try { (() => {
// money worker: draws only money and what money becomes.
// Zone: S.zone.money {x0:640,y0:440,x1:1040,y1:940}, plus coin travel across the bank zone.
// Events are drawn in their own groups; nothing shows before S.ev(id) - 0.25.

function coin(g, x, y, r) {
  g.circle(x, y, r, { fill: [S.col.money, dark(S.col.money)], line: 0 });
  g.circle(x, y, r * 0.55, { fill: null, line: 3, color: light(S.col.money) });
}

function coinRow(g, x, y, n, r) {
  for (let i = 0; i < n; i++) coin(g, x + (i % 5) * (r * 2.2), y - Math.floor(i / 5) * (r * 2.2), r);
}

function draw(g, t) {
  // ev_02: most coins inside the bank fade out, leaving only a few.
  g.at({ id: "ev_02" }, g => {
    const a = S.ev("ev_02") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.8);
    g.at({ x: 360, y: 880, a: 1 - k * 0.8 }, g => {
      coinRow(g, 0, 0, 10, 14);
    });
  });

  // ev_05: only 10 coins stay in the cash store; the rest are set aside.
  g.at({ id: "ev_05" }, g => {
    const a = S.ev("ev_05") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.8) * (1 - ease(t, S.ev("ev_06") - 0.25, S.ev("ev_06") - 0.05));
    coinRow(g, 170, 900, 2, 14);
    g.at({ x: 660, y: 720, a: k }, g => {
      coinRow(g, 0, 0, 9, 16);
    });
  });

  // ev_06: the other 90 coins travel across the street and settle into a house.
  g.at({ id: "ev_06" }, g => {
    const a = S.ev("ev_06") - 0.25;
    if (t < a) return;
    const hk = ease(t, a, a + 0.6);
    g.at({ x: 920, y: 600, a: hk }, g => {
      g.rect(0, -40, 150, 80, { fill: [S.col.paper, S.col.ground], round: 6 });
      g.shape([[-95, -80], [0, -150], [95, -80]], { fill: [S.col.bankDark, S.col.bank], line: 0 });
    });
    const p = ease(t, a, a + 1.6);
    const x = mix(700, 920, p);
    const y = mix(720, 575, p);
    g.at({ x, y }, g => {
      coinRow(g, -52, -12, 9, 12);
    });
  });

  // ev_07: a label reading LOCKED sits on the coins inside the house.
  g.at({ id: "ev_07" }, g => {
    const a = S.ev("ev_07") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.5);
    g.at({ x: 920, y: 578, a: k }, g => {
      g.text("LOCKED", 0, 0, { size: 44, color: S.col.ink, plate: S.col.paper });
    });
  });

  // ev_09: loaned coins sit locked inside the bakery and do not come back.
  g.at({ id: "ev_09" }, g => {
    const a = S.ev("ev_09") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.8);
    g.at({ x: 850, y: 800, a: k }, g => {
      g.rect(0, 0, 220, 150, { fill: [S.col.paper, S.col.ground], round: 14 });
      coinRow(g, -70, 10, 9, 14);
    });
  });

  // ev_17: houses and bonds sold off cheaply, coins falling short.
  g.at({ id: "ev_17" }, g => {
    const a = S.ev("ev_17") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 1.0);
    g.at({ x: 740, y: 560, a: k }, g => {
      g.rect(0, 0, 180, 120, { fill: [S.col.paper, S.col.ground], round: 12 });
      g.text("SOLD", 0, 0, { size: 60, color: S.col.bankDark, plate: null });
    });
    coinRow(g, 690, 700, 2, 14);
  });

  // ev_19: a state shield pays coins back to Mia, up to a marked limit.
  g.at({ id: "ev_19" }, g => {
    const a = S.ev("ev_19") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.9);
    g.at({ x: 930, y: 640, a: k }, g => {
      g.shape([[-60, -40], [60, -40], [60, 20], [0, 60], [-60, 20]], { fill: [S.col.bankDark, S.col.bank], line: 0 });
    });
    const p = ease(t, a + 0.4, a + 1.6);
    const x = mix(930, 640, p);
    const y = mix(640, 900, p);
    g.at({ x, y }, g => {
      coinRow(g, -40, 0, 4, 14);
    });
  });

  // ev_20: coins from the central bank flow into the bank's cash store.
  g.at({ id: "ev_20" }, g => {
    const a = S.ev("ev_20") - 0.25;
    if (t < a) return;
    const k = ease(t, a, a + 0.9);
    g.at({ x: 930, y: 640, a: k }, g => {
      g.circle(0, 0, 70, { fill: [S.col.bankDark, S.col.bank], line: 0 });
    });
    const p = ease(t, a + 0.4, a + 1.6);
    const x = mix(930, 420, p);
    const y = mix(640, 800, p);
    g.at({ x, y }, g => {
      coinRow(g, -30, 0, 3, 14);
    });
  });
}

function drawTop(g, t) {}

if (typeof draw === 'function') __d["money"] = draw; if (typeof drawTop === 'function') __top["money"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["money"] = e.message; }
try { (() => {
// labels: written labels and numbers only, top zone (y 90 to 420)

function drawTop(g, t) {
  // ev_04: "100" over Mia's coins as they go in; fades when line 2 ends
  g.at({ id: "ev_04" }, g => {
    if (t < S.ev("ev_04") - 0.25) return;
    const out = 1 - ease(t, line(2).e - 0.4, line(2).e);
    if (out <= 0) return;
    g.text("100", 240, 260, { size: 110, color: S.col.ink, plate: "#fffaf0", alpha: out });
  });

  // ev_07: "LOCKED" rides on the coins inside the house; starts after "100" has faded, fades when line 3 ends
  g.at({ id: "ev_07" }, g => {
    if (t < S.ev("ev_07") - 0.25) return;
    const k = ease(t, S.ev("ev_07"), S.ev("ev_07") + 1.2);
    const out = 1 - ease(t, line(3).e - 0.4, line(3).e);
    if (out <= 0) return;
    g.text("LOCKED", mix(240, 860, k), mix(260, 330, k), { size: 100, color: S.col.bankDark, plate: "#fffaf0", alpha: out });
  });

  // ev_10: "RUMOUR" bubble label; fades when line 6 ends
  g.at({ id: "ev_10" }, g => {
    if (t < S.ev("ev_10") - 0.25) return;
    const out = 1 - ease(t, line(6).e - 0.4, line(6).e);
    if (out <= 0) return;
    g.text("RUMOUR", 540, 200, { size: 90, color: S.col.ink, plate: "#fffaf0", alpha: out });
  });

  // ev_15: headline "NEWS"; fades when line 9 ends
  g.at({ id: "ev_15" }, g => {
    if (t < S.ev("ev_15") - 0.25) return;
    const k = pop(t, S.ev("ev_15"));
    const out = 1 - ease(t, line(9).e - 0.4, line(9).e);
    if (out <= 0) return;
    g.text("NEWS", 860, 130, { size: 150, color: S.col.bank, plate: "#fffaf0", alpha: out * k });
  });

  // ev_18: "FAILS" label; fades when line 10 ends
  g.at({ id: "ev_18" }, g => {
    if (t < S.ev("ev_18") - 0.25) return;
    const out = 1 - ease(t, line(10).e - 0.4, line(10).e);
    if (out <= 0) return;
    g.text("FAILS", 540, 200, { size: 130, color: S.col.mia, plate: "#fffaf0", alpha: out });
  });

  // ev_19: "LIMIT" label; fades when line 11 ends
  g.at({ id: "ev_19" }, g => {
    if (t < S.ev("ev_19") - 0.25) return;
    const out = 1 - ease(t, line(11).e - 0.4, line(11).e);
    if (out <= 0) return;
    g.text("LIMIT", 540, 200, { size: 110, color: S.col.money, plate: "#fffaf0", alpha: out });
  });

  // ev_20: "CENTRAL BANK" label; fades when line 12 ends
  g.at({ id: "ev_20" }, g => {
    if (t < S.ev("ev_20") - 0.25) return;
    const out = 1 - ease(t, line(12).e - 0.4, line(12).e);
    if (out <= 0) return;
    g.text("CENTRAL BANK", 540, 200, { size: 90, color: S.col.bankDark, plate: "#fffaf0", alpha: out });
  });

  // ev_22: "SAFE" label
  g.at({ id: "ev_22" }, g => {
    if (t < S.ev("ev_22") - 0.25) return;
    g.text("SAFE", 540, 200, { size: 130, color: S.col.money, plate: "#fffaf0" });
  });
}

function draw(g, t) {}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, TIMES.length, (g, t) => { g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of ["bank", "people", "money", "labels"]) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; } finally { g.c.restore(); } } });
