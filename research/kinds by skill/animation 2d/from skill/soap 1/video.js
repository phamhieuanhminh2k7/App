// How soap cleans your hands. One picture per part of a line; every move hangs on a word of the script.
// Colours, one meaning each: blue = water, gold = grease, pink = soap, green = germs, skin = the hand.
const C = { water: "#4aa8ea", grease: "#e8b13a", soap: "#e77ab0", germ: "#7cc36a", skin: "#f2c49b", dirt: "#8a5a2a", ink: "#22304a" };
const BG = ["#ffe9cc", "#ffd9a8"];

// the room of every picture: the tiled wall, the skin floor, so no picture is one bare colour
function room(g) {
  g.fill(BG);
  g.rect(540, 600, 1080, 1200, { fill: "#e6f3f7", line: 0 });
  for (let x = 0; x <= 1080; x += 120) g.line([[x, 0], [x, 1240]], { w: 4, color: "#c4dfe8" });
  for (let y = 0; y <= 1240; y += 120) g.line([[0, y], [1080, y]], { w: 4, color: "#c4dfe8" });
  g.ground(1240, C.skin, { hill: 0 });
}

// the hand: skin, and the grease film on it (k 0 clean .. 1 full)
function hand(g, k) {
  room(g);
  g.rect(540, 600, 1080, 1200, { fill: "#e6f3f7", line: 0 });            // a tiled wall behind, so the top of the picture is not empty
  for (let x = 0; x <= 1080; x += 120) g.line([[x, 0], [x, 1240]], { w: 4, color: "#c4dfe8" });
  for (let y = 0; y <= 1240; y += 120) g.line([[0, y], [1080, y]], { w: 4, color: "#c4dfe8" });
  g.ground(1240, C.skin, { hill: 0 });
  if (k > 0) {
    const top = 1240 - 44 * k, pts = [];
    for (let x = -60; x <= 1140; x += 60) pts.push([x, top + 6 * Math.sin(x / 70)]);
    g.shape([...pts, [1140, 1240], [-60, 1240]], { fill: C.grease, line: 0 });
  }
}

// a wavy pool of a colour from y top down to the bottom of the picture
function pool(g, top, color) {
  const pts = [];
  for (let x = -60; x <= 1140; x += 60) pts.push([x, top + 8 * Math.sin(x / 90)]);
  g.shape([...pts, [1140, 1600], [-60, 1600]], { fill: color, line: 0 });
}

// the actor: a water drop with a face, standing on the hand (feet at y 1240)
function hero(g, t, o = {}) {
  return alive(g, { id: "hero", x: 540, y: 1240, w: 300, h: 380, legs: 150, limb: C.water, faceAt: [0, 60], faceSize: 150, ...o }, g => g.drop(0, 0, 150, { fill: C.water }));
}

// one soap molecule at x, y: a blue head (loves water, happy) and a gold tail (loves grease, joy); body pink
function soapMol(g, x, y, s = 1, o = {}) {
  const hx = x - 110 * s, tx = x + 110 * s;
  g.line([[hx, y], [tx, y]], { w: 34 * s, color: C.soap, soft: true });
  g.circle(hx, y, 74 * s, { fill: C.water });
  g.face(hx, y - 4 * s, 120 * s, { mood: o.headMood ?? "happy" });
  g.circle(tx, y, 58 * s, { fill: C.grease });
  g.face(tx, y - 2 * s, 96 * s, { mood: o.tailMood ?? "joy" });
}

// the grease ball with its heads outside: k 0 = the ring of heads has formed, 1 = all out
function ballHeads(g, cx, cy, k, mood, look) {
  g.circle(cx, cy, 170, { fill: C.grease, line: 0 });
  for (let i = 0; i < 12; i++) {
    const a = i / 12 * Math.PI * 2, d = mix(170, 290, k);
    const hx = cx + Math.cos(a) * d, hy = cy + Math.sin(a) * d;
    g.line([[hx, hy], [cx + Math.cos(a) * 150, cy + Math.sin(a) * 150]], { w: 12, color: C.soap, soft: true });
    g.circle(hx, hy, 46, { fill: C.water });
    g.face(hx, hy, 70, { mood, look });
  }
}

// a germ: green, spiky, with a face
function bug(g, x, y, r, mood) {
  g.at({ x, y }, g => {
    for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; g.line([[Math.cos(a) * r * .8, Math.sin(a) * r * .8], [Math.cos(a) * r * 1.3, Math.sin(a) * r * 1.3]], { w: 14, color: C.germ }); }
    g.circle(0, 0, r, { fill: C.germ });
    g.face(0, -r * .1, r * 1.2, { mood });
  });
}

// 1. "Water alone cannot clean your hands."
scene(from(1), to(1), (g, t) => {
  hand(g, 1);
  hero(g, t, { face: { mood: ["happy", "worried", ease(t, at("1:cannot") - .1, at("1:cannot") + .3)] }, do: [shrug(ease(t, at("1:cannot"), at("1:cannot") + .5))] });
});

// 2. "Because the dirt sits in a thin layer of grease, and water hates grease." (zoom in, then the drop leans back)
scene(from(2), at("2:hates"), (g, t) => {
  g.cam({ x: 540, y: 1100, zoom: mix(1, 1.45, ease(t, from(2), at("2:layer"))) }, g => {
    hand(g, 1);
    for (let i = 0; i < 14; i++) g.circle(60 + rnd(i) * 960, 1150 + rnd(i + 3) * 70, 9 + rnd(i + 5) * 8, { fill: C.dirt, line: 0 });
    hero(g, t, { face: { mood: ["worried", "scared", ease(t, at("2:hates") - .6, at("2:hates") - .2)] } });
  });
});
scene(at("2:hates"), to(2), (g, t) => {
  g.cam({ x: 540, y: 1100, zoom: 1.45 }, g => {
    hand(g, 1);
    for (let i = 0; i < 14; i++) g.circle(60 + rnd(i) * 960, 1150 + rnd(i + 3) * 70, 9 + rnd(i + 5) * 8, { fill: C.dirt, line: 0 });
    hero(g, t, { face: { mood: "scared" }, do: [leanBy(ease(t, at("2:hates"), at("2:hates") + .4), -14)] });
  });
});

// 3. "The drops just slide over it and run away."
scene(from(3), to(3), (g, t) => {
  hand(g, 1);
  const k = ease(t, at("3:slide"), at("3:away"));
  hero(g, t, { x: mix(540, 1200, k), face: { mood: ["worried", "sad", ease(t, at("3:slide"), at("3:slide") + .3)] } });
});

// 4. "But soap has two faces." The molecule pops up, big, with two faces.
scene(from(4), to(4), (g, t) => {
  room(g);
  const s = mix(.05, 1.6, ease(t, at("4:two") - .3, at("4:two") + .3));
  soapMol(g, 540, 900, s);
});

// 5. "Its head loves water, and its tail loves grease." The same molecule, two labels on its two ends.
scene(from(5), to(5), (g, t) => {
  room(g);
  soapMol(g, 540, 900, 1.6);
});

// 6. "So when you rub, thousands of tails dive into the grease."
scene(from(6), to(6), (g, t) => {
  room(g);
  pool(g, 1120, C.grease);
  for (let i = 0; i < 12; i++) {
    const gx = 110 + (i % 4) * 300 + rnd(i) * 50, gy0 = 380 + Math.floor(i / 4) * 150 + wave(t, 2, 10, rnd(i + 3));
    const k = ease(t, at("6:dive") + i * .03, at("6:dive") + .6 + i * .03);
    g.at({ x: gx, y: mix(gy0, 1080 + (i % 3) * 60, k), r: 90, s: .55 }, g => soapMol(g, 0, 0, 1, { headMood: "happy", tailMood: "joy" }));
  }
});

// 7. "They surround it, and pull it off your skin." The tails ring a gold blob, which lifts off the hand.
scene(from(7), to(7), (g, t) => {
  hand(g, 0);
  const lift = ease(t, at("7:pull"), at("7:pull") + 1.1), cy = mix(1150, 760, lift), ring = ease(t, at("7:surround") - .4, at("7:surround") + .4);
  g.circle(540, cy, 230, { fill: C.grease, line: 0 });
  for (let i = 0; i < 12; i++) {
    const a = i / 12 * Math.PI * 2, d = mix(950, 380, ring);
    g.at({ x: 540 + Math.cos(a) * d, y: cy + Math.sin(a) * d, r: (a + Math.PI) * 180 / Math.PI, s: .75 }, g => soapMol(g, 0, 0, 1));
  }
});

// 8a. "Now the grease is locked inside a tiny ball," the ball shrinks.
scene(from(8), at("8:heads"), (g, t) => {
  room(g);
  const r = mix(230, 170, ease(t, at("8:ball") - .3, at("8:ball")));
  g.circle(540, 760, r, { fill: C.grease, line: 0 });
});
// 8b. "with all the heads outside." The heads come out round the ball.
scene(at("8:heads"), to(8), (g, t) => {
  room(g);
  ballHeads(g, 540, 760, ease(t, at("8:heads"), at("8:heads") + .8), "happy", [0, 0]);
});

// 9. "And water loves those heads." The blue pool rises; the heads turn to it.
scene(from(9), to(9), (g, t) => {
  room(g);
  pool(g, mix(1400, 1120, ease(t, at("9:water") - .3, at("9:water") + .6)), C.water);
  ballHeads(g, 540, 760, 1, "joy", [0, 1]);
});

// 10a. "So it grabs the ball": the drop takes it into its arms.
scene(from(10), at("10:carries"), (g, t) => {
  room(g);
  const k = ease(t, at("10:grabs") - .4, at("10:grabs") + .3);
  const by = mix(760, 1100, k);
  hero(g, t, { face: { mood: "joy" }, do: [carry(k)] });
  g.circle(540 + 70, by, 150, { fill: C.grease, line: 0 });
});
// 10b. "and carries it down the drain."
scene(at("10:carries"), to(10), (g, t) => {
  room(g);
  const k = ease(t, at("10:carries"), at("10:drain") + .2), x = mix(540, 700, k);
  g.oval(780, 1290, 250, 80, { fill: "#5b6b7a", line: 0 });
  hero(g, t, { x, face: { mood: ["joy", "calm", ease(t, at("10:drain") - .2, at("10:drain") + .4)] }, do: [carry(1)] });
  g.circle(x + 70, 1010, 150, { fill: C.grease, line: 0 });
  g.oval(780, 1330, 250, 40, { fill: "#4a5a6a", line: 0 });
});

// 11. "Many germs have it even worse." Six germs; they shake on "worse".
scene(from(11), to(11), (g, t) => {
  room(g);
  const shake = wave(t, .15, 14) * ease(t, at("11:worse") - .3, at("11:worse"));
  const spots = [[190, 560], [540, 520], [890, 580], [300, 900], [760, 930], [540, 1130]];
  spots.forEach(([x, y], i) => bug(g, x + (i % 2 ? shake : -shake), y, 110, ["worried", "scared", "worried", "scared", "worried", "scared"][i]));
});

// 12a. "Their skin is made of grease": a big germ with a gold skin.
scene(from(12), at("12:tear"), (g, t) => {
  room(g);
  g.circle(540, 760, 290, { fill: C.grease, line: 0 });
  g.circle(540, 760, 250, { fill: C.germ, line: 0 });
  g.face(540, 740, 300, { mood: "happy" });
});
// 12b. "so the tails tear it open": gold tails push in, a crack opens.
scene(at("12:tear"), to(12), (g, t) => {
  room(g);
  g.circle(540, 760, 290, { fill: C.grease, line: 0 });
  g.circle(540, 760, 250, { fill: C.germ, line: 0 });
  g.face(540, 740, 300, { mood: ["happy", "worried", ease(t, at("12:tear"), at("12:tear") + .3)] });
  const push = ease(t, at("12:tear") - .5, at("12:tear") + .2);
  [0, 1, 2, 3].forEach(i => {
    const a = i * Math.PI / 2 + .4, d = mix(520, 300, push);
    g.line([[540 + Math.cos(a) * d, 760 + Math.sin(a) * d], [540 + Math.cos(a) * 230, 760 + Math.sin(a) * 230]], { w: 26, color: C.grease, soft: true });
  });
  const crack = [[440, 600], [500, 660], [455, 720], [520, 800], [470, 870], [520, 930]];
  g.line(crack, { w: 14, color: C.ink, draw: ease(t, at("12:tear"), at("12:open")) });
});

// 13a. "That takes a little time": the grease goes slowly, the hero is calm.
scene(from(13), at("13:sing"), (g, t) => {
  hand(g, 1 - ease(t, at("13:takes"), at("13:sing")));
  hero(g, t, { face: { mood: "calm" } });
});
// 13b. "so sing a song, and keep rubbing": clean skin, the hero cheers, the payoff of line 1.
scene(at("13:sing"), TIMES.length, (g, t) => {
  hand(g, 0);
  hero(g, t, { face: { mood: ["calm", "joy", ease(t, at("13:sing"), at("13:sing") + .3)] }, do: [cheer(lin(t, at("13:sing"), at("13:sing") + .6), t)] });
  for (let i = 0; i < 6; i++) g.circle(200 + rnd(i) * 680, 500 + rnd(i + 2) * 300, 12 + 6 * pop(t, at("13:sing") + i * .2), { fill: "#ffffff", line: 0 });
});
