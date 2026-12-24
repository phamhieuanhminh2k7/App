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
