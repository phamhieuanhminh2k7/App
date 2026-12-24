S.art = {
  pot(g, level) {
    const L = Math.max(0, Math.min(1, level));
    const wh = L * 100;

    g.group("body", () => {
      g.rect(-100, -240, 200, 240, { fill: "#C8643C", r: 24 });
    });

    g.group("rim", () => {
      g.rect(-120, -276, 240, 36, { fill: "#1F2A24", r: 12 });
    });

    g.group("window", () => {
      g.rect(-34, -200, 68, 112, { fill: "#1F2A24", r: 10 });
      g.rect(-28, -194, 56, 100, { fill: "#F6F1E7", r: 6 });
    });

    g.group("water", () => {
      if (wh > 0) {
        g.rect(-28, -94 - wh, 56, wh, { fill: "#3B86C8" });
      }
    });

    g.group("plant", () => {
      g.line(0, -276, 0, -350, { stroke: "#3E8E55", width: 10 });
      g.ellipse(-34, -326, 36, 18, { fill: "#3E8E55", turn: -30 });
      g.ellipse(34, -352, 36, 18, { fill: "#3E8E55", turn: 30 });
    });
  },

  picture1(g, k) {
    const K = Math.max(0, Math.min(1, k));
    const n = Math.floor(K * 30);
    for (let i = 0; i < 30; i++) {
      const col = i % 6;
      const row = Math.floor(i / 6);
      const x = -227 + col * 78;
      const y = -188 + row * 78;
      if (i < n) {
        g.rect(x, y, 64, 64, { fill: "#3E8E55", r: 8 });
      } else {
        g.rect(x, y, 64, 64, { fill: "#1F2A24", r: 8, alpha: 0.15 });
      }
    }
  },

  picture2(g, k) {
    const K = Math.max(0, Math.min(1, k));
    const level = 0.9 - 0.6 * K;
    const H = level * 320;
    const py = 160 - H;

    g.rect(-70, -170, 140, 340, { fill: "#1F2A24", r: 20 });
    if (H > 0) {
      g.rect(-60, 160 - H, 120, H, { fill: "#3B86C8" });
    }
    [-160, -53, 53, 160].forEach((ty) => {
      g.line(62, ty, 68, ty, { stroke: "#F6F1E7", width: 3 });
    });
    g.poly([[84, py - 12], [112, py], [84, py + 12]], { fill: "#C8643C" });
  },

  picture3(g, k) {
    const K = Math.max(0, Math.min(1, k));

    // battery
    g.rect(-260, -60, 200, 120, { fill: "#1F2A24", r: 16 });
    g.rect(-60, -40, 20, 80, { fill: "#1F2A24" });

    // plug
    g.rect(120, -60, 120, 120, { fill: "#3E8E55", r: 20 });
    g.rect(150, -110, 14, 50, { fill: "#1F2A24" });
    g.rect(186, -110, 14, 50, { fill: "#1F2A24" });

    // loose cord ending in the open air
    g.line(180, 60, 180, 150, { stroke: "#1F2A24", width: 12, alpha: 0.6 });

    // cross over the battery, growing with k
    g.line(-250, -50, -70, 50, { stroke: "#C8643C", width: 16, alpha: K });
    g.line(-70, -50, -250, 50, { stroke: "#C8643C", width: 16, alpha: K });
  }
};

S.artBox = {
  pot: { w: 240, h: 420 },
  picture1: { w: 600, h: 420 },
  picture2: { w: 600, h: 420 },
  picture3: { w: 600, h: 420 }
};
