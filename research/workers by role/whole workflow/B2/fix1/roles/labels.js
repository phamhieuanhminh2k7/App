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
