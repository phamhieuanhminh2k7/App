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
