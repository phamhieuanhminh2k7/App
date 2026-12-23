scene(0, to(1), (g, t) => {
  g.fill(["#8cc6ea", "#dff0f7"]); g.cloud(230, 330, 300, { line: 0 }); g.ground(1150, "#dfe9f3", { hill: 40 }); g.ground(1290, "#ffffff", { hill: 30, seed: 3 });
  g.tree(470, 1300, 900, { id: "tree", face: { mood: ["calm", "cold", ease(t, at("cold") - .3, at("cold"))] } });
  const k = ease(t, at("walk") - .3, at("away") + .4); g.person({ id: "man", x: mix(760, 1000, k), y: 1330, h: 420, walk: k * 1.0, turn: 1, handL: null, face: { mood: "worried" } });
  g.falling("snow", 70);
});
scene(from(2), to(2), (g, t) => {
  const w = ease(t, at("waits"), at("sun")); g.fill([tint("#8cc6ea", "#7fd0ff", w), "#e8f4f0"]); g.ground(1250, tint("#ffffff", "#7cc36a", w), { hill: 30 });
  if (w) g.sun(820, mix(1300, 420, w), 110); g.ground(1290, tint("#ffffff", "#8fd07b", w), { hill: 30, seed: 3 }); g.tree(500, 1300, 950, { id: "tree", leaf: "#d8843a", full: 1 - ease(t, at("leaves") - .3, at("leaves") + .6), face: { mood: "sleepy" } });
  g.arrow([200, 700], [420, 860], { bend: 60, draw: out(t, at("leaves"), at("leaves") + .4), color: "#e8604c" }); g.text("leaves off", 230, 640, { size: 64, font: "hand", plate: "#fff" }); g.drop(200, 1200, 50); g.flake(320, 1150, 60, { color: "#4aa8ea" });
  g.lens(850, 1000, 150, g => { g.rect(0, 0, 400, 400, { fill: "#7a5238" }); g.circle(0, 0, 60, { fill: "#4aa8ea" }); }, { to: [510, 1150] });
});
