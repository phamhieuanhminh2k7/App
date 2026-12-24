function draw(g, t) {
  // labels only; nothing drawn here
}

function drawTop(g, t) {
  if (during(t, 3.0, 5.6))
    g.label("Flush valve", t => [500, 632 - 60 * S.flapUp(t)], [-260, 60], { at: 3.0 });

  if (during(t, 6.0, 8.4))
    g.label("Gravity drop", [640, 700], [150, -10], { at: 6.0 });

  if (during(t, 8.8, 11.4))
    g.label("Siphon starts", [790, 870], [-40, -90], { at: 8.8 });

  if (during(t, 11.8, 13.9))
    g.label("Down the drain", [425, 1100], [-180, 60], { at: 11.8 });

  if (during(t, 14.3, 16.8))
    g.label("Fill valve", [340, 326], [-120, -90], { at: 14.3 });

  if (during(t, 17.2, 19.6))
    g.label("Shut-off", t => [430, S.floatY(t)], [-220, -40], { at: 17.2 });
}
