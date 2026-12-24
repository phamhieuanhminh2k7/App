// Shared sheet. Points, 1080 x 1920, y DOWN. Time = seconds of the video.
S.geo = {
  groundY: 1100,
  // tank: cut-open box; all tank water stays inside it
  tank: { x0: 300, y0: 330, x1: 700, y1: 640 },
  // bowl: closed outline standing on groundY
  bowl: [[350, 740], [650, 740], [660, 850], [625, 1000], [575, 1100], [425, 1100], [375, 1000], [340, 850]],
  // pipe (the trap): centre line starts inside the bowl, arches over its top near y 880
  pipe: { points: [[590, 1000], [690, 1010], [740, 960], [770, 880], [810, 880], [850, 960], [880, 1060]], w: 60 },
  // handle: lever pivoting on the tank wall. Inner end (inside the tank) is the chain top.
  // Pushed, the outer end goes down and the inner end goes up.
  handle: { pivot: [700, 420], inner: [560, 440], end: [790, 400], endPushed: [790, 460] },
  // chain: from the handle inner end down to the flap
  chain: { top: [560, 440], bottom: [500, 626] },
  // flap: rubber disc on the tank floor over the drain; closed, it sits on the floor at y1
  flap: { x: 500, y: 632, w: 120, h: 14 },
  // float: ball rides ON the tank water surface (its centre is at the surface); arm goes to the tap
  float: { x: 430, r: 30 },
  // tap: on the tank rim at the left wall; spout points into the tank
  tap: { x: 340, y: 326 },
  // person: stands on the ground, reaches the handle end
  person: { x: 900, base: 1100, h: 720 }
};

// One colour per kind; all water is the same blue.
S.col = {
  sky: "#8cc6ea", ground: "#7cc36a",
  tank: "#e9eef3", bowl: "#fbfcfd", pipe: "#b9c4cd",
  handle: "#6d7b87", chain: "#5b6670", flap: "#2f3b45",
  float: "#f2b33d", tap: "#b8c2cc",
  water: "#3c9ee6",
  ink: "#1d2a35"
};

// How full each part is (0 = empty, 1 = full), following the narrator's seconds.
S.tankK = t => 0.5 - 0.364 * ease(t, 6.0, 8.4) + 0.011 * ease(t, 14.3, 16.8) + 0.353 * ease(t, 17.2, 19.6);
S.bowlK = t => 0.6 + 0.25 * ease(t, 6.0, 8.4) - 0.83 * ease(t, 11.8, 13.9);
S.pipeK = t => ease(t, 8.8, 11.4) - ease(t, 13.2, 14.0);

// Flap: 0 closed, 1 fully up. Handle: 0 rest, 1 pushed.
S.flapUp = t => ease(t, 3.4, 4.6) - ease(t, 13.0, 14.2);
S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 4.6, 5.4);

// Tap: 0 closed, 1 open. Water stream only while tapOpen > 0.
S.tapOpen = t => ease(t, 14.3, 14.8) - ease(t, 19.0, 19.6);

// Float: y of the tank water surface, computed exactly as level() does
// (bottom + 14 - k * (bottom - top + 28)), with top = y0 and bottom = y1 of the tank.
S.floatY = t => {
  const T = S.geo.tank;
  const k = S.tankK(t);
  return T.y1 + 14 - k * (T.y1 - T.y0 + 28);
};
