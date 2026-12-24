// ===== role "motion": the picture of every second (uses S.art and the S.* clocks only) =====
const A = S.art;

// the person is moved 60 px left as a whole, so his right edge stays inside 1060 during the push (3.0-5.6 s)
const PERSON_DX = -60;

function draw(g, t) {
  const turn = S.handleTurn(t);                 // handle push 3.0-5.6
  const up = S.flapUp(t);                       // flap lift 3.2-4.2, closes 13.8-14.6
  const tk = S.tankK(t);                        // tank drains 6.0-8.4, refills 14.3-19.6
  const bk = S.bowlK(t);                        // bowl level
  const pk = S.pipeK(t);                        // pipe fill and empty
  const pour = Math.max(0, Math.min(1, (t - 6.0) / 0.4, (8.4 - t) / 0.4));  // stream down the neck 6.0-8.4
  const open = S.tapOpen(t);                    // tap 14.0-19.6
  const surf = S.floatY(t);                     // float rides on the tank water

  A.ground(g);
  A.pipe(g);
  A.pipewater(g, pk, t);
  A.bowl(g);
  A.bowlwater(g, bk, pour);
  A.tank(g);
  A.tankwater(g, tk);
  A.flap(g, up);
  A.chain(g, turn, up);
  A.float(g, surf);
  A.tap(g, open);
  A.tapflow(g, t, open, surf);
  A.handle(g, turn);
  // the person is moved left as a whole so his right edge stays inside the frame during the handle push
  g.at({ x: PERSON_DX, y: 0 }, g => A.person(g, t, turn));
}

// labels lie over everybody; each is 1-3 words and shown only in its own window
function drawTop(g, t) {
  if (t >= 0.3 && t < 2.7)
    g.label("Cistern", [460, 600], [0, -70], { at: 0.3 });
  if (t >= 3.0 && t < 5.7)
    g.label("Lever", [700, 665], [-40, -120], { at: 3.0 });
  if (t >= 3.0 && t < 5.7)
    g.label("Seal", [455, 900], [-200, -30], { at: 3.0 });
  if (t >= 8.8 && t < 14.0)
    g.label("Trap", [785, 1050], [-40, -70], { at: 8.8 });
  if (t >= 14.3 && t < 17.0)
    g.label("Spout", [270, 632], [-40, -70], { at: 14.3 });
}
