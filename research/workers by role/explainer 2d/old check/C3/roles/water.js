function draw(g, t) {
  const W = S.col.water;
  // Same blue as the tank water as seen on screen (the glassy light tint), used for every stream and fall.
  const WL = tint(W, "#ffffff", 0.4);

  // Tank water: the level falls from 6.0 to 14.0 and rises again from 14.3.
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, { k: S.tankK(t), color: W });
  });

  // Bowl water, plus the fall down the chute from the tank outlet while the tank drains.
  const bowlK = S.bowlK(t);
  const bowlTop = 970, bowlBot = 1200;
  const surfY = bowlBot + 14 - bowlK * (bowlBot - bowlTop + 28);
  const fall = ease(t, 5.9, 6.2) - ease(t, 13.7, 14.1);
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: bowlK, color: W });
    if (fall > 0.001) {
      const chuteTop = 880;
      const h = surfY - chuteTop;
      if (h > 0) g.rect(265, chuteTop + h / 2, 40, h, { fill: WL, line: 0, shade: false });
    }
  });

  // Pipe water: fills the trap, rises over its crest, and is pulled away.
  // The centre line is cut at y 1300 so the water (half width 33) stays above the subtitles at y 1385.
  const pipePts = [[295,1165],[240,1160],[215,1085],[180,1045],[140,1055],[125,1115],[125,1300]];
  g.at({ id: "pipewater" }, g => {
    pipe(g, pipePts, { w: S.geo.pipe.w, full: S.pipeK(t), color: W });
  });

  // Tap stream: only while the tap is open, from the tap mouth down to the float's water surface.
  if (t >= 14.0 && t <= 19.6 && S.tapOpen(t) > 0) {
    g.at({ id: "tapflow" }, g => {
      const mouthY = S.geo.tap.mouth[1];
      const len = Math.max(S.floatY(t) - mouthY, 0);
      g.rect(S.geo.tap.mouth[0], mouthY + len / 2, 14, len, { fill: WL, line: 0, shade: false });
    });
  }
}
