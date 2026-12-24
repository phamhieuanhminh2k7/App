// MOTION. Puts the clock and the drawings together, second by second.
// Labels are added over everybody in drawTop.

// Runs one drawing step. Returns true when it finished, false when it threw,
// so one bad part cannot stop the parts drawn after it.
function motionTry(fn) {
  try {
    fn();
    return true;
  } catch (e) {
    return false;
  }
}

function motionFine(p) {
  return !!p && isFinite(p[0]) && isFinite(p[1]);
}

// True when the handle, chain and flap all have finite points at pressure k.
function motionMechanismOk(k) {
  const c = S.pts.chain(k);
  const h = S.pts.handleLine(k)[1];
  const f = S.pts.flap(k);
  return motionFine(c.top) && motionFine(c.bottom) && motionFine(h) && isFinite(f.y);
}

function draw(g, t) {
  const raw = S.handleTurn(t);
  const k0 = isFinite(raw) ? Math.min(1, Math.max(0, raw)) : 0;
  const k = motionMechanismOk(k0) ? k0 : 0;   // fall back to the rest pose if a point is bad

  motionTry(() => S.art.tank(g));
  motionTry(() => S.art.tankwater(g, t));
  motionTry(() => S.art.bowl(g));
  motionTry(() => S.art.pipe(g));
  motionTry(() => S.art.bowlwater(g, t));
  motionTry(() => S.art.pipewater(g, t));

  // Chain, handle and flap share the same pressure k; if one fails, draw the rest pose.
  if (!motionTry(() => S.art.chain(g, k))) motionTry(() => S.art.chain(g, 0));
  if (!motionTry(() => S.art.handle(g, k))) motionTry(() => S.art.handle(g, 0));
  if (!motionTry(() => S.art.flap(g, k))) motionTry(() => S.art.flap(g, 0));

  motionTry(() => S.art.float(g, t));
  motionTry(() => S.art.tap(g));
  motionTry(() => S.art.tapflow(g, t));
  motionTry(() => S.art.person(g, t));
}

function drawTop(g, t) {
  // Label 1: line 1 (0.3-2.6), the full quiet toilet.
  if (t >= 0.3 && t <= 2.6) {
    g.label("full tank", [300, 300], [-180, -80], { at: at("1:full") });
  }
  // Label 2: line 2 (3.0-5.6), the flap lifts.
  if (t >= 3.0 && t <= 5.6) {
    g.label("flap lifts", [430, 480], [-200, -150], { at: at("2:flap") });
  }
  // Label 3: line 3 (6.0-8.4), the water pours down.
  if (t >= 6.0 && t <= 8.4) {
    g.label("tank water", [340, 560], [-170, -60], { at: at("3:pours") });
  }
  // Label 4: line 4 (8.8-11.4), the trap fills.
  if (t >= 8.8 && t <= 11.4) {
    g.label("trap", [580, 910], [140, -110], { at: at("4:pipe") });
  }
  // Label 5: line 5 (11.8-13.9), pulled away.
  if (t >= 11.8 && t <= 13.9) {
    g.label("pulled away", [640, 1080], [170, 60], { at: at("5:away") });
  }
  // Label 6: lines 6-7 (14.3-16.8), the float.
  if (t >= 14.3 && t <= 16.8) {
    g.label("float", [300, 520], [-170, -110], { at: at("6:float") });
  }
}
