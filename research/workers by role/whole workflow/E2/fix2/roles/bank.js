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
