const BLUE = "#3f9fe0", WHITE = "#f7f7f2", HOLLOW = "#d5e3ec";
const PIPE = [[640, 1110], [718, 1110], [788, 1018], [830, 996], [868, 1022], [890, 1110], [890, 1345]];
const BOWL = [[430, 968], [705, 968], [698, 1085], [668, 1145], [565, 1152], [485, 1100]];

function poly(g, pts, draw) {
  g.inside(c => {
    c.moveTo(pts[0][0], pts[0][1]);
    pts.slice(1).forEach(p => c.lineTo(p[0], p[1]));
    c.closePath();
  }, draw);
}

function part(a, b) {
  const L = [0];
  for (let i = 1; i < PIPE.length; i++) L.push(L[i - 1] + Math.hypot(PIPE[i][0] - PIPE[i - 1][0], PIPE[i][1] - PIPE[i - 1][1]));
  const T = L[L.length - 1];
  const at_ = d => {
    let i = 1;
    while (i < PIPE.length - 1 && L[i] < d) i++;
    return mix(PIPE[i - 1], PIPE[i], clamp((d - L[i - 1]) / (L[i] - L[i - 1]), 0, 1));
  };
  const out = [at_(a * T)];
  for (let i = 1; i < PIPE.length - 1; i++) if (L[i] > a * T && L[i] < b * T) out.push(PIPE[i]);
  out.push(at_(b * T));
  return out;
}

scene(0, TIMES.length, (g, t) => {
  const tankY = keys(t, [5.9, 600], [8.4, 845], [14.8, 845], [16.8, 790], [19.1, 600]);
  const bowlY = keys(t, [6.2, 1040], [8.4, 995], [11.9, 995], [13.6, 1125], [14.8, 1125], [19.0, 1040]);
  const push_ = ease(t, 3.5, 4.0) - ease(t, 5.2, 5.6);
  const lift = ease(t, 4.0, 4.9) - ease(t, 8.4, 9.0);
  const hr = -25 * push_ * Math.PI / 180;
  const tip = [545 - 105 * Math.cos(hr), 580 - 105 * Math.sin(hr)];
  const inner = [545 + 100 * Math.cos(hr), 580 + 100 * Math.sin(hr)];
  const fa = 72 * lift * Math.PI / 180;
  const flapEnd = [695 - 100 * Math.cos(fa), 866 - 100 * Math.sin(fa)];

  g.fill(["#f3dfc4", "#f8ecd9"]);
  for (let x = 90; x < 1080; x += 180) g.line([[x, 0], [x, 1340]], { w: 4, color: "#ead3b4", line: 0 });
  g.rect(540, 1630, 1120, 580, { fill: "#b9825a", line: 0 });
  g.line([[0, 1342], [1080, 1342]], { w: 12, color: "#8a5c3d", line: 0 });

  g.at({ id: "pipe" }, g => {
    g.line(PIPE, { w: 108, color: WHITE });
  });
  g.at({ id: "bowl" }, g => {
    g.shape([[398, 945], [736, 945], [732, 1095], [685, 1180], [645, 1210], [665, 1340], [495, 1340], [525, 1205], [448, 1125]], { fill: WHITE });
    g.shape(BOWL, { fill: HOLLOW });
    g.rect(645, 940, 74, 66, { fill: HOLLOW, line: 0 });
    g.rect(415, 952, 42, 24, { fill: WHITE, round: 10 });
  });
  g.at({ id: "pipe" }, g => {
    g.line(PIPE, { w: 72, color: HOLLOW, line: 0 });
  });

  g.at({ id: "bowlwater" }, g => {
    poly(g, BOWL, g => g.rect(570, bowlY + 150, 340, 300, { fill: BLUE, line: 0 }));
  });

  g.at({ id: "pipewater" }, g => {
    g.inside(c => c.rect(662, bowlY, 138, 1180 - bowlY), g => {
      g.line(part(0, .45), { w: 70, color: BLUE, line: 0 });
    });
    const head = ease(t, 8.9, 10.8);
    const tail = ease(t, 13.2, 14.0);
    if (t > 8.9 && t < 14.0) {
      g.line(part(tail, Math.max(tail + .01, mix(.2, 1, head))), { w: 70, color: BLUE, line: 0 });
    }
    if (t > 10.2 && t < 13.5) {
      for (let i = 0; i < 6; i++) {
        const k = (i / 6 + t * .6) % 1;
        if (k >= tail && k <= mix(.2, 1, head)) {
          const p = part(k, Math.min(1, k + .01))[0];
          g.circle(p[0], p[1], 10, { fill: "#d8f0ff", line: 0 });
        }
      }
    }
  });

  g.at({ id: "tank" }, g => {
    g.rect(740, 700, 450, 405, { fill: WHITE, round: 24 });
    g.rect(740, 700, 390, 350, { fill: HOLLOW, round: 8 });
    g.rect(645, 888, 80, 34, { fill: HOLLOW, line: 0 });
    g.rect(740, 492, 480, 34, { fill: WHITE, round: 14 });
  });

  g.at({ id: "tankwater" }, g => {
    g.rect(740, (tankY + 875) / 2, 390, 875 - tankY, { fill: BLUE, line: 0 });
    const pour = during(t, 5.9, 8.5);
    if (pour > 0 && t > 5.9 && t < 8.5) {
      g.rect(645, 935, 66, 120, { fill: BLUE, line: 0 });
      for (let i = 0; i < 7; i++) {
        const k = (i / 7 + t * 2.2) % 1;
        g.circle(625 + 40 * rnd(i), 890 + k * (bowlY - 890), 9, { fill: "#d8f0ff", line: 0 });
      }
    }
  });

  g.at({ id: "flap" }, g => {
    g.at({ x: 695, y: 866, r: 72 * lift }, g => {
      g.rect(-52, 0, 112, 22, { fill: "#e0524a", round: 10 });
    });
    g.circle(695, 866, 10, { fill: "#9c332e" });
  });

  g.at({ id: "chain" }, g => {
    const sag = 18 * (1 - push_);
    for (let i = 0; i <= 14; i++) {
      const k = i / 14;
      const p = mix(inner, flapEnd, k);
      g.oval(p[0] + Math.sin(k * Math.PI) * sag, p[1], i % 2 ? 10 : 16, 26, { fill: "#8d949c" });
    }
  });

  g.at({ id: "tap" }, g => {
    g.rect(908, 710, 30, 330, { fill: "#9aa6b0", round: 8 });
    g.rect(868, 548, 134, 32, { fill: "#9aa6b0", round: 10 });
    g.rect(806, 560, 36, 40, { fill: "#77838e", round: 8 });
  });

  if (t >= 14.8 && t < 19.3) {
    g.at({ id: "tapflow" }, g => {
      const end = Math.max(590, tankY + 4);
      const top = 578;
      const w = 22 * (1 - ease(t, 19.0, 19.3));
      g.rect(806, (top + end) / 2, w, end - top, { fill: BLUE, line: 0 });
      for (let i = 0; i < 5; i++) {
        const k = (i / 5 + t * 2) % 1;
        g.circle(806 + (i - 2) * 18 * k, end - 28 * Math.sin(k * Math.PI), 7, { fill: BLUE, line: 0 });
      }
    });
  }

  g.at({ id: "float" }, g => {
    g.line([[880, 548], [858, tankY - 6]], { w: 10, color: "#5d6770" });
    g.circle(855, tankY - 4, 34, { fill: "#f4a632", shade: true });
  });

  g.at({ id: "handle" }, g => {
    g.line([tip, [545, 580], inner], { w: 18, color: "#c3ccd4" });
    g.circle(545, 580, 20, { fill: "#aab4bd" });
    g.circle(tip[0], tip[1], 19, { fill: "#c3ccd4" });
  });

  const go = path(t, 800, [0, 90], [2.2, 265, 1]);
  const reach = ease(t, 2.8, 3.5) - ease(t, 5.3, 5.9);
  man(g, {
    id: "person", go, y: 1340, h: 800, shirt: "#e8604c", hair: "#4a2f23", skin: "#f1bd95",
    face: { mood: t < 2.6 ? "think" : t < 9 ? "calm" : "happy", look: [1, 0] },
    do: [think(during(t, 2.0, 2.8), t), point(reach, tip)]
  });

  if (t > 6.0 && t < 8.4) g.arrow([575, 905], [575, 1000], { color: "#1d6fb0", w: 14, draw: ease(t, 6.0, 6.6) });
  if (t > 10.2 && t < 13.8) g.arrow([770, 955], [935, 1055], { bend: -75, color: "#1d6fb0", w: 14, draw: ease(t, 10.2, 10.9) });
  if (t > 17.2 && t < 19.2) g.arrow([750, 760], [750, 650], { color: "#ffffff", w: 14, draw: ease(t, 17.3, 18.0) });

  if (t > .7 && t < 2.8) {
    g.label("tank", [850, 495], [0, -120], { at: .7 });
    g.label("bowl", [500, 1130], [-20, 140], { at: 1.3 });
  }
  if (t > 8.9 && t < 11.5) g.label("trap", [840, 975], [120, -40], { at: 8.9 });
  if (t > 11.9 && t < 14.0) g.label("siphon", [890, 1180], [-110, 90], { at: 11.9 });
  if (t > 14.5) g.label("fill valve", [925, 548], [-60, -170], { at: 14.5 });
});
