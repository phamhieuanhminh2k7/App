// Money role: coins, notes, loans, houses, cash sales, central bank cash, insurance.
// Zones: bank x 60-660, money x 690-1040 (y 440-1000), people y 1010-1360.

function draw(g, t) {
  // ev_02: a bundle of notes flies from Mia through the door into the cash store
  g.at({ id: "ev_02" }, g => {
    const k = ease(t, S.ev("ev_02"), S.ev("ev_02") + 0.6);
    const x = mix(260, 300, k);
    const y = mix(1180, 800, k);
    g.rect(x, y, 250, 90, { fill: S.col.money, round: 10 });
    g.text("100", x, y, { size: 56, color: S.col.paper });
  });

  // ev_05: nine bundles stream from the store into a house above and a shop below
  g.at({ id: "ev_05" }, g => {
    const k = ease(t, S.ev("ev_05"), S.ev("ev_05") + 0.6);
    const pts = [[500, 760], [700, 700], [880, 620]];
    g.line(pts, { w: 22, color: S.col.money, soft: true, draw: k, dash: [20, 16] });
    g.rect(880, 560, 260, 200, { fill: S.col.money, round: 16, line: 0 });
    g.rect(880, 880, 260, 180, { fill: S.col.money, round: 16, line: 0 });
    g.rect(880, 560, 260, 200, { fill: null });
    const bundles = [0, 1, 2, 3, 4, 5, 6, 7, 8];
    bundles.forEach((i) => {
      const p = clamp(k * 9 - i, 0, 1);
      const bx = mix(500, 880, p);
      const by = mix(760, 700, p);
      g.rect(bx, by, 60, 34, { fill: S.col.money, round: 6 });
    });
  });

  // ev_08: padlock snaps onto the house and shop; a coin springs back toward the bank
  g.at({ id: "ev_08" }, g => {
    const k = ease(t, S.ev("ev_08"), S.ev("ev_08") + 0.6);
    g.rect(880, 660, 260, 380, { fill: null, line: 0 });
    g.circle(960, 760, 26, { fill: S.col.money });
    const cx = mix(880, 690, k);
    const cy = mix(680, 640, k);
    g.circle(cx, cy, 22, { fill: S.col.money });
    g.rect(980, 780, 60, 50, { fill: S.col.money, round: 10 });
    g.circle(1010, 760, 22, { fill: null, line: 8, color: S.col.ink });
  });

  // ev_11: a fat bag of cash leaves the door to the front person and goes right
  g.at({ id: "ev_11" }, g => {
    const k = ease(t, S.ev("ev_11"), S.ev("ev_11") + 0.6);
    const x = mix(380, 760, k);
    const y = mix(1000, 1080, k);
    g.rect(x, y, 250, 130, { fill: S.col.money, round: 18 });
    g.text("CASH", x, y, { size: 48, color: S.col.paper });
  });

  // ev_16: a house with a blank sale tag shrinks and drops a few coins toward the store
  g.at({ id: "ev_16" }, g => {
    const k = ease(t, S.ev("ev_16"), S.ev("ev_16") + 0.6);
    const s = mix(1, 0.6, k);
    g.at({ x: 860, y: 740, s }, g => {
      g.rect(0, 0, 300, 220, { fill: S.col.money, round: 16 });
      g.rect(120, -90, 120, 60, { fill: S.col.paper, round: 8 });
    });
    const cx = mix(860, 620, k);
    const cy = mix(800, 880, k);
    g.circle(cx, cy, 16, { fill: S.col.money });
    g.circle(cx + 30, cy + 20, 16, { fill: S.col.money });
  });

  // ev_18: a shield with a tick rises in the upper right column, a coin stack inside under a limit line
  g.at({ id: "ev_18" }, g => {
    const k = ease(t, S.ev("ev_18"), S.ev("ev_18") + 0.6);
    const y = mix(900, 560, k);
    g.at({ x: 870, y, id: "shield" }, g => {
      g.shape([[0, -150], [150, -110], [130, 60], [0, 150], [-130, 60], [-150, -110]], { fill: S.col.money, soft: true });
      g.line([[-100, 0], [100, 0]], { w: 6, color: S.col.paper });
      g.rect(0, 40, 90, 40, { fill: S.col.paper, round: 8 });
      g.text("✓", 0, -30, { size: 90, color: S.col.paper });
    });
  });

  // ev_20: a broad stream of cash bundles pours from the lower right column into the cash store
  g.at({ id: "ev_20" }, g => {
    const k = ease(t, S.ev("ev_20"), S.ev("ev_20") + 0.6);
    const pts = [[860, 900], [700, 820], [520, 760]];
    g.line(pts, { w: 40, color: S.col.money, soft: true, draw: k, dash: [30, 20] });
    [0, 1, 2, 3].forEach((i) => {
      const p = clamp(k * 5 - i, 0, 1);
      const bx = mix(860, 520, p);
      const by = mix(900, 760, p);
      g.rect(bx, by, 90, 50, { fill: S.col.money, round: 8 });
    });
  });
}
