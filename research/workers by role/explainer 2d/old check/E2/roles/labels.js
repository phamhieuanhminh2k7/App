function draw(g, t) {
  // labels only; no parts drawn here
}

function drawTop(g, t) {
  g.label("Water tank", [630, 360], [0, -110], { at: at("tank") });
  g.label("Handle", [280, 420], [-120, -150], { at: at("handle") });
  g.label("Rubber flap", [455, 752], [-190, -30], { at: at("flap") });
  g.label("Bowl", [600, 880], [0, -50], { at: at("bowl") });
  g.label("Bent pipe", [840, 930], [100, -80], { at: at("pipe") });
}
