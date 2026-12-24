globalThis.ROLE_ERRORS = {};
const S = { col: {}, zone: {} };
try {
S.col = {
  bg: "#dcefff",
  ground: "#b9d99a",
  bank: "#b02a37",
  bankDark: "#701a26",
  glass: "#3f6fc4",
  mia: "#e8574a",
  people: "#8a7bb8",
  money: "#f6c336",
  paper: "#fffaf0",
  ink: "#22283a"
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
globalThis.SHEET_COL = S.col;
S.events = {"ev_01": {"id": "ev_01", "line": 1, "word": "money", "owner": "money", "what": "Mia's coins fly into the bank door and she keeps a passbook."}, "ev_02": {"id": "ev_02", "line": 1, "word": "not", "owner": "bank", "what": "The cash store opens and most of its coin places are empty."}, "ev_03": {"id": "ev_03", "line": 2, "word": "100", "owner": "labels", "what": "A big 100 appears, later split into 10 and 90."}, "ev_04": {"id": "ev_04", "line": 2, "word": "keeps", "owner": "bank", "what": "A gold frame holds the few coins that stay."}, "ev_05": {"id": "ev_05", "line": 2, "word": "lends", "owner": "money", "what": "Coins fly out of the bank to a house and a shop."}, "ev_06": {"id": "ev_06", "line": 3, "word": "few", "owner": "people", "what": "Two people walk up to the door."}, "ev_07": {"id": "ev_07", "line": 3, "word": "want", "owner": "money", "what": "Each of the two gets a coin from the bank."}, "ev_08": {"id": "ev_08", "line": 4, "word": "houses", "owner": "money", "what": "The lent coins show locked inside the house and the shop."}, "ev_09": {"id": "ev_09", "line": 4, "word": "slow", "owner": "money", "what": "A slow clock appears over the loans."}, "ev_10": {"id": "ev_10", "line": 5, "word": "rumour", "owner": "people", "what": "A dark rumour cloud appears and whispers hop to the people."}, "ev_11": {"id": "ev_11", "line": 6, "word": "Early", "owner": "money", "what": "The first in line gets a full money bag."}, "ev_12": {"id": "ev_12", "line": 6, "word": "nothing", "owner": "money", "what": "The later one is left with an empty purse."}, "ev_13": {"id": "ev_13", "line": 7, "word": "hurries", "owner": "people", "what": "Mia runs to the queue, with a doubting thought."}, "ev_14": {"id": "ev_14", "line": 8, "word": "news", "owner": "labels", "what": "A newspaper shows the queue."}, "ev_15": {"id": "ev_15", "line": 8, "word": "rush", "owner": "people", "what": "More people run in and join."}, "ev_16": {"id": "ev_16", "line": 9, "word": "cash", "owner": "bank", "what": "The cash store drains and is crossed out."}, "ev_17": {"id": "ev_17", "line": 9, "word": "sells", "owner": "money", "what": "Price tags pointing down hang on the house and shop, and little cash comes back."}, "ev_18": {"id": "ev_18", "line": 10, "word": "fail", "owner": "bank", "what": "The bank cracks and a shutter drops over its door."}, "ev_19": {"id": "ev_19", "line": 11, "word": "insurance", "owner": "money", "what": "A protecting shield with a tick appears."}, "ev_20": {"id": "ev_20", "line": 11, "word": "repay", "owner": "labels", "what": "The word GUARANTEED appears under the shield."}, "ev_21": {"id": "ev_21", "line": 12, "word": "cash", "owner": "money", "what": "A central bank pours cash into the cash store."}, "ev_22": {"id": "ev_22", "line": 13, "word": "Mia", "owner": "people", "what": "Mia leaves the queue calmly with a tick over her head."}};
S.ev = id => { const e = S.events[id]; if (!e) throw Error("there is no event " + id); return at(e.line + ":" + e.word); };
const __d = {}, __top = {};
try { (() => {
function draw(g, t) {
  const C = S.col;
  const E = id => S.ev(id);
  const ev = (id, fn) => g.at({ id: id }, g => {
    const a = E(id);
    if (t < a - .25) return;
    fn(g, a, pop(t, a - .25));
  });
  const coin = (g, x, y, r) => {
    g.circle(x, y, r, { fill: C.money, line: r > 14 ? 4 : 0 });
    if (r > 14) g.circle(x, y, r * .5, { fill: light(C.money), line: 0 });
  };

  const l13 = line(13).s;
  const miaT = [[0, 900, -.6], [E("ev_13") - .1, 900, -1], [E("ev_13") + 1.1, 165, 1], [l13 + .1, 165, 1], [l13 + 1.6, 880, .3]];
  const back = line(5).e - .7;
  const p1T = [[0, 80, .6], [E("ev_06") - .2, 80, 1], [E("ev_06") + .8, 465, .8], [line(3).e, 465, .3], [line(4).e, 80, .6], [back, 80, 1], [E("ev_11"), 465, .8], [l13 + .4, 465, -1], [l13 + 2, 70, .5]];
  const p2T = [[0, 190, .4], [E("ev_06"), 190, 1], [E("ev_06") + 1, 365, .8], [line(3).e + .1, 365, .3], [line(4).e + .1, 190, .4], [back + .1, 190, 1], [E("ev_11") + .2, 365, .8], [l13 + .5, 365, -1], [l13 + 2.1, 190, .4]];
  const p3T = [[0, 1010, -.6], [back, 1010, -1], [E("ev_11") + .6, 265, .8], [l13 + .2, 265, 1], [l13 + 1.8, 680, .3]];
  const xOf = list => keys(t, ...list.map(p => [p[0], p[1]]));
  const mx = xOf(miaT), x1 = xOf(p1T), x2 = xOf(p2T), x3 = xOf(p3T);

  g.fill(C.bg);
  g.ground(1150, C.ground, { hill: 0 });
  g.rect(540, 1275, 1180, 180, { fill: tint(C.paper, C.ink, .12), line: 0 });

  g.at({ id: "bank" }, g => {
    g.rect(540, 860, 500, 580, { fill: C.bank, round: 8 });
    g.shape([[262, 575], [540, 400], [818, 575]], { fill: C.bank });
    g.rect(540, 582, 540, 36, { fill: C.bankDark });
    coin(g, 540, 505, 38);
    g.rect(325, 875, 36, 530, { fill: light(C.bank) });
    g.rect(755, 875, 36, 530, { fill: light(C.bank) });
    g.rect(540, 760, 344, 228, { fill: C.bankDark, round: 18 });
    g.circle(540, 760, 62, { fill: C.bank });
    g.line([[490, 760], [590, 760]], { w: 12, color: C.paper });
    g.line([[540, 710], [540, 810]], { w: 12, color: C.paper });
    g.rect(540, 1035, 176, 230, { fill: C.bankDark, round: 14 });
    g.circle(595, 1045, 10, { fill: C.money });
    g.rect(540, 1160, 550, 32, { fill: C.bankDark, round: 8 });
  });

  ev("ev_02", (g, a, k) => {
    g.at({ x: 540, y: 760, s: k }, g => {
      g.rect(0, 0, 340, 224, { fill: C.ink, round: 16 });
      const full = during(t, E("ev_03"), E("ev_05"));
      const gone = t >= E("ev_16");
      for (let j = 0; j < 10; j++) for (let i = 0; i < 10; i++) {
        const x = -144 + i * 32, y = -90 + j * 20;
        let has = full || t < a + .15 || j === 9;
        if (gone && j === 9) has = t < E("ev_16") + i * .08;
        if (has) coin(g, x, y, 10);
        else g.circle(x, y, 7, { fill: tint(C.ink, C.paper, .25), line: 0 });
      }
    });
  });

  ev("ev_04", (g, a, k) => {
    g.at({ x: 540, y: 850, s: k }, g => {
      g.line([[-162, -18], [162, -18], [162, 16], [-162, 16], [-162, -18]], { w: 8, color: C.money });
    });
  });

  ev("ev_16", (g, a, k) => {
    g.line([[368, 646], [712, 646], [712, 874], [368, 874], [368, 646]], { w: 10, color: C.paper, draw: ease(t, a - .25, a + .3) });
    if (t < E("ev_21")) g.cross(540, 760, 80, ease(t, a, a + .5));
    for (let i = 0; i < 6; i++) {
      const u = lin(t, a + i * .15, a + .8 + i * .15);
      if (u > 0 && u < 1) {
        const p = arc([540, 850], [180 + i * 55, 1060], u, 160);
        coin(g, p[0], p[1], 20);
      }
    }
  });

  ev("ev_18", (g, a, k) => {
    const open = ease(t, E("ev_19"), E("ev_19") + .8);
    g.line([[660, 590], [625, 660], [690, 720], [640, 830], [705, 920], [670, 990]], { w: mix(12, 5, open), color: C.ink, draw: ease(t, a - .25, a + .4) });
    const h = mix(220 * ease(t, a - .25, a + .25), 26, open);
    g.rect(540, 920 + h / 2, 188, h + 4, { fill: tint(C.ink, C.paper, .45), round: 6 });
    for (let y = 945; y < 920 + h; y += 30) g.line([[452, y], [628, y]], { w: 5, color: C.ink });
  });

  ev("ev_05", (g, a, k) => {
    g.at({ x: 150, y: 1150, s: k }, g => {
      g.rect(0, -80, 190, 160, { fill: C.paper });
      g.shape([[-115, -155], [0, -260], [115, -155]], { fill: C.mia });
      g.rect(-45, -48, 46, 96, { fill: C.ink });
      g.rect(38, -90, 62, 58, { fill: light(C.glass) });
    });
    g.at({ x: 930, y: 1150, s: k }, g => {
      g.rect(0, -90, 196, 180, { fill: C.paper });
      g.rect(0, -175, 210, 46, { fill: C.people, round: 10 });
      g.rect(-30, -80, 100, 80, { fill: light(C.glass) });
      g.rect(62, -55, 46, 110, { fill: C.ink });
    });
    for (let i = 0; i < 18; i++) {
      const u = lin(t, a + i * .06, a + .7 + i * .06);
      if (u > 0 && u < 1) {
        const p = arc([540, 760], i % 2 ? [930, 1050] : [150, 1050], u, 220);
        coin(g, p[0], p[1], 22);
      }
    }
  });

  ev("ev_08", (g, a, k) => {
    [[188, 1060], [900, 1070]].forEach(p => {
      g.at({ x: p[0], y: p[1], s: k }, g => {
        coin(g, -10, 8, 22);
        coin(g, 14, -8, 22);
      });
    });
  });

  ev("ev_09", (g, a, k) => {
    g.at({ x: 930, y: 850, s: k }, g => {
      g.clock(0, 0, 62, 1 + Math.max(0, t - a) * .25);
    });
  });

  ev("ev_17", (g, a, k) => {
    [150, 930].forEach(x => {
      g.at({ x: x, y: 1105, s: k * mix(1, .75, ease(t, E("ev_19"), E("ev_19") + .6)), a: 1 }, g => {
        g.circle(0, 0, 46, { fill: C.money });
        g.arrow([0, -28], [0, 30], { color: C.mia, w: 14 });
      });
    });
    for (let i = 0; i < 4; i++) {
      const u = lin(t, a + i * .18, a + .8 + i * .18);
      if (u > 0 && u < 1) {
        const p = arc(i % 2 ? [930, 1050] : [150, 1050], [540, 850], u, 190);
        coin(g, p[0], p[1], 15);
      }
    }
  });

  const moodOthers = t < line(5).s ? "calm" : t < line(9).s ? "worried" : t < E("ev_19") ? "scared" : "happy";
  const person = (g, list, y, h, k) => {
    man(g, { go: path(t, h, ...list), y: y, h: h, shirt: tint(C.people, C.paper, k), face: { mood: moodOthers } });
  };

  g.at({ id: "people" }, g => {
    person(g, p3T, 1285, 285, .3);
    person(g, p2T, 1290, 295, .15);
    person(g, p1T, 1295, 305, 0);
  });

  const miaMood = t < E("ev_02") ? "happy" : t < line(5).s ? "calm" : t < line(9).s ? "worried" : t < E("ev_19") ? "scared" : t < l13 ? "calm" : "happy";
  man(g, { id: "mia", go: path(t, 370, ...miaT), y: 1355, h: 370, shirt: C.mia, style: "long", face: { mood: miaMood }, do: [cheer(ease(t, l13 + 1.7, l13 + 2.2), t)] });

  ev("ev_15", (g, a, k) => {
    const rush = (to, end, d, h, shade) => {
      const show = ease(t, a - .25 + d, a + d);
      if (show <= 0) return;
      g.at({ a: show }, g => {
        person(g, [[0, 990, -1], [a - .25 + d, 990, -1], [a + .9 + d, to, -.8], [l13 + .3 + d, to, .3], [l13 + 1.9 + d, end, .3]], 1340, h, shade);
      });
    };
    rush(650, 590, 0, 270, .4);
    rush(770, 770, .25, 280, .2);
    rush(890, 990, .5, 265, .45);
  });

  ev("ev_01", (g, a, k) => {
    for (let i = 0; i < 4; i++) {
      const u = lin(t, a - .25 + i * .12, a + .55 + i * .12);
      if (u > 0 && u < 1) {
        const p = arc([870, 1140], [540, 1020], u, 180);
        coin(g, p[0], p[1], 28);
      }
    }
    g.at({ x: mx + 70, y: 1235, s: k, r: -8 }, g => {
      g.rect(0, 0, 60, 76, { fill: C.paper, round: 8 });
      coin(g, 0, -10, 17);
      g.line([[-18, 20], [18, 20]], { w: 6, color: C.ink });
    });
  });

  ev("ev_06", (g, a, k) => {
    [x1, x2].forEach(x => {
      g.at({ x: x, y: 1310, s: k }, g => {
        g.oval(0, 0, 80, 18, { fill: C.money, line: 0 });
      });
    });
  });

  ev("ev_07", (g, a, k) => {
    [x1, x2].forEach((x, i) => {
      const u = ease(t, a - .25 + i * .15, a + .7 + i * .15);
      const p = arc([540, 1010], [x, 955], u, 90);
      coin(g, p[0], p[1], 24);
    });
  });

  ev("ev_11", (g, a, k) => {
    const u = ease(t, a - .25, a + .5);
    const p = arc([540, 1000], [x1 + 20, 900], u, 100);
    g.at({ x: p[0], y: p[1], s: k }, g => {
      g.shape([[-18, -40], [18, -40], [10, -20], [42, 24], [0, 40], [-42, 24], [-10, -20]], { fill: C.money, soft: true });
      coin(g, 0, 10, 17);
    });
  });

  ev("ev_12", (g, a, k) => {
    g.at({ x: x3, y: 915, s: k }, g => {
      g.rect(0, 0, 76, 58, { fill: C.paper, round: 18 });
      g.cross(0, 0, 22, 1);
    });
  });

  ev("ev_13", (g, a, k) => {
    for (let i = 0; i < 5; i++) {
      const u = pop(t, a - .25 + i * .2);
      if (u > 0) g.at({ x: 800 - i * 135, y: 1368, s: u }, g => {
        g.oval(0, 0, 40, 14, { fill: tint(C.mia, C.paper, .3), line: 0 });
      });
    }
    if (t < line(8).s) g.bubble(170, 650, 180, 150, [mx, 990], pop(t, a - .25), g => {
      if (t >= a + .15) g.text("?", 0, 0, { size: 100, color: C.mia });
    }, { think: true });
  });

  ev("ev_10", (g, a, k) => {
    const small = ease(t, E("ev_19"), E("ev_19") + .8);
    g.at({ x: 885, y: 320, s: k * mix(1, .6, small) }, g => {
      const c = tint(C.ink, C.paper, .3);
      g.circle(-70, 15, 60, { fill: c, line: 0 });
      g.circle(70, 15, 60, { fill: c, line: 0 });
      g.circle(0, -25, 85, { fill: c, line: 0 });
      g.rect(0, 40, 160, 72, { fill: c, line: 0 });
    });
    if (t >= a) g.text("?!", 885, 320, { size: mix(90, 54, small), color: C.paper });
    [[80, 960], [190, 970], [mx, 940]].forEach((q, i) => {
      const u = lin(t, a + .1 + i * .25, a + 1 + i * .25);
      if (u > 0 && u < 1) {
        const p = arc([860, 470], q, u, -120);
        g.circle(p[0], p[1], 34, { fill: C.paper });
        g.text("!", p[0], p[1], { size: 48, color: C.mia });
      }
    });
  });

  ev("ev_19", (g, a, k) => {
    g.at({ x: 915, y: 545, s: k }, g => {
      g.shape([[-90, -95], [0, -120], [90, -95], [80, 25], [0, 105], [-80, 25]], { fill: C.money });
      g.shape([[-62, -68], [0, -86], [62, -68], [55, 15], [0, 70], [-55, 15]], { fill: C.paper });
      g.tick(0, -8, 45, ease(t, a, a + .5));
    });
  });

  ev("ev_21", (g, a, k) => {
    g.at({ x: 150, y: 620, s: k }, g => {
      g.rect(0, 20, 180, 110, { fill: C.paper });
      g.shape([[-108, -32], [0, -105], [108, -32]], { fill: C.money });
      [-54, 0, 54].forEach(x => g.rect(x, 24, 22, 92, { fill: C.people }));
      g.rect(0, 80, 210, 22, { fill: C.ink });
    });
    for (let i = 0; i < 14; i++) {
      const u = lin(t, a + i * .09, a + .7 + i * .09);
      if (u > 0 && u < 1) {
        const p = arc([200, 600], [540, 760], u, 150);
        coin(g, p[0], p[1], 24);
      }
    }
    const rows = Math.floor(lin(t, a + .5, a + 1.8) * 6);
    for (let j = 0; j < rows; j++) for (let i = 0; i < 10; i++) coin(g, 396 + i * 32, 850 - j * 24, 12);
  });

  ev("ev_03", (g, a, k) => {
    const num = (s, x, y, size, start) => {
      if (t < start) return;
      const u = out(t, start, start + .25);
      g.at({ x: x, y: y + (1 - u) * 24 }, g => {
        g.text(s, 0, 0, { size: size, color: C.ink, plate: C.paper });
      });
    };
    if (t < E("ev_04")) num("100", 540, 290, 150, a - .25);
    else if (t < E("ev_16")) num("10", 540, 635, 66, E("ev_04"));
    if (t >= E("ev_05")) num("90", 150, 830, 90, E("ev_05"));
  });

  ev("ev_14", (g, a, k) => {
    const small = ease(t, E("ev_19"), E("ev_19") + .8);
    g.at({ x: 190, y: 320, s: k * mix(1, .85, small), r: -6 }, g => {
      g.rect(0, 0, 280, 230, { fill: C.paper, round: 10 });
      if (t >= a) g.text("TODAY", 0, -70, { size: 56, color: C.ink });
      g.line([[-115, -30], [115, -30]], { w: 6, color: C.ink });
      for (let i = 0; i < 5; i++) {
        g.circle(-92 + i * 46, 18, 16, { fill: C.people, line: 0 });
        g.rect(-92 + i * 46, 62, 30, 52, { fill: C.people, line: 0, round: 12 });
      }
    });
  });

  ev("ev_20", (g, a, k) => {
    g.at({ x: 860, y: 695 + (1 - out(t, a - .25, a)) * 24 }, g => {
      g.text("GUARANTEED", 0, 0, { size: 46, color: C.ink, plate: C.paper });
    });
  });

  ev("ev_22", (g, a, k) => {
    g.at({ x: mx, y: 930, s: k }, g => {
      g.circle(0, 0, 48, { fill: C.paper });
      g.tick(0, 0, 30, ease(t, a, a + .4));
    });
  });
}

if (typeof draw === 'function') __d["all"] = draw; if (typeof drawTop === 'function') __top["all"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["all"] = e.message; }
scene(0, TIMES.length, (g, t) => { g.fill(S.col.bg || '#d6e8f5'); for (const set of [__d, __top]) for (const n of ["all"]) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = ROLE_ERRORS[n] || e.message + ' (second ' + t.toFixed(1) + ')'; } finally { g.c.restore(); } } });
