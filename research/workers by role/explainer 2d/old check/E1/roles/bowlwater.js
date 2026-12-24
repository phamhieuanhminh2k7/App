function draw(g, t) {
  // Water colour is the one water blue, rgb(74,168,234) = #4aa8ea, same as the tank water.
  // Surface height comes from S.bowlK (the shared sheet), so the bowl matches the pipe and flap timing.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: "#4aa8ea", glass: "rgba(255,255,255,0)" });
    const falling = t >= 5.9 && S.flapUp(t) > 0 && S.tankK(t) > 0.17;
    if (falling) {
      const top = S.geo.bowl[0][1] + 6;
      const surf = 1244 - S.bowlK(t) * 298;
      if (surf > top + 4) {
        g.line([[570, top], [570, surf]], { w: 60, color: "#4aa8ea" });
      }
    }
  });
}
