function draw(g, t) {
  const F = S.geo.fridge;

  // Ground first, far to near.
  g.ground(1250, "#7cc36a", { hill: 30 });

  g.at({ id: "fridge" }, g => {
    // Cabinet walls, cut open at the front.
    g.rect(F.x, F.y, F.w, F.h, { fill: S.col.fridge, round: 40, line: 10, color: "#9aa6b2" });

    // Open inside cavity.
    g.rect(540, 670, 620, 720, { fill: "#e8f3fa", round: 28, line: 0 });

    // Shelf inside the cavity.
    g.rect(540, 820, 580, 14, { fill: "#b7c4cf", round: 6, line: 0 });
  });
}
