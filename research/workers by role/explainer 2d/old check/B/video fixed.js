const BLUE = "#2f8fd8";
const TANK_PTS = [[320, 510], [760, 510], [760, 790], [320, 790]];
const BOWL_PTS = [[380, 960], [700, 960], [660, 1150], [600, 1190], [480, 1190], [420, 1150]];
const PIPE_PTS = [[540, 1180], [540, 1240], [640, 1240], [640, 1100], [740, 1240], [740, 1300]];

function draw(g, t) {
  const tankK = .5 - .45 * ease(t, 6, 8.4) + .45 * ease(t, 14.3, 19.6);
  const bowlK = .7 + .25 * ease(t, 6, 8.4) - .6 * ease(t, 11.8, 13.9);
  const pipeK = ease(t, 8.8, 11.4) - ease(t, 12, 13.9);
  const flapK = ease(t, 3.4, 4.4) - ease(t, 14.3, 15.0);
  const handleA = 30 * ease(t, 3.2, 3.9) - 30 * ease(t, 14.2, 15.0);
  const th = handleA * Math.PI / 180;

  const tankSurf = 804 - 308 * tankK;
  const bowlSurf = 1204 - 258 * bowlK;
  const flapY = 784 - 90 * flapK;
  const tipX = 772 - 40 * Math.cos(th);
  const tipY = 620 - 40 * Math.sin(th);

  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(1300, "#7cc36a");

  g.at({ id: "pipe" }, g => {
    g.line(PIPE_PTS, { w: 70, color: "#c3cdd3" });
  });
  g.at({ id: "pipewater" }, g => {
    pipe(g, PIPE_PTS, { w: 56, full: pipeK, color: BLUE });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(BOWL_PTS, { fill: "#f7fbfc" });
  });
  g.at({ id: "bowlwater" }, g => {
    level(g, BOWL_PTS, { k: bowlK, color: BLUE });
  });

  g.at({ id: "tank" }, g => {
    g.rect(540, 650, 460, 300, { fill: "#e9f3f8", round: 18 });
  });
  g.at({ id: "tankwater" }, g => {
    level(g, TANK_PTS, { k: tankK, color: BLUE });
    if (t >= 4.6 && t <= 8.6) {
      g.line([[540, 800], [540, bowlSurf]], { w: 40, color: BLUE, soft: true });
    }
  });

  g.at({ id: "flap" }, g => {
    g.rect(540, flapY, 120, 24, { fill: "#d9534a", round: 10 });
  });
  g.at({ id: "chain" }, g => {
    g.line([[tipX, tipY], [540, flapY - 12]], { w: 6, color: "#6b7780" });
  });
  g.at({ id: "handle", x: 772, y: 620, a: handleA }, g => {
    g.line([[-40, 0], [40, 0]], { w: 14, color: "#6b7780" });
    g.circle(40, 0, 13, { fill: "#4d5a63" });
  });

  g.at({ id: "float", x: 650, y: tankSurf - 22 }, g => {
    g.circle(0, 0, 24, { fill: "#f2c14e" });
  });

  g.at({ id: "tap" }, g => {
    g.rect(792, 530, 44, 22, { fill: "#9aa6ae", round: 6 });
    g.rect(750, 530, 44, 14, { fill: "#9aa6ae", round: 6 });
  });
  if (t >= 14 && t <= 19.9) {
    g.at({ id: "tapflow" }, g => {
      g.line([[728, 537], [728, tankSurf]], { w: 12, color: BLUE, soft: true });
    });
  }

  man(g, {
    id: "person",
    x: 880 + 40 * bump(t, 0.3, 2.3),
    y: 1300,
    h: 720,
    shirt: "#e8604c",
    hair: "#2b2b2b",
    skin: "#f1c9a5",
    style: "long",
    face: { mood: "calm" },
    do: [push(bump(t, 3.0, 2.6), t)]
  });

  g.label("tank", [310, 600], [-150, -70], { at: at("tank") });
  g.label("bowl", [400, 1060], [-200, 40], { at: at("bowl") });
  g.label("trap pipe", [580, 1240], [-220, 60], { at: at("pipe") });
  g.label("handle", [812, 620], [110, -110], { at: at("handle") });
}

scene(from(1), TIMES.length, (g, t) => draw(g, t));
