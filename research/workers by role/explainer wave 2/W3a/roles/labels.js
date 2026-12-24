// Labels only. The parts are drawn elsewhere; these words name them while the picture shows them.
function draw(g, t) {
  // no parts drawn here
}

function drawTop(g, t) {
  // food: the warm bowl inside the fridge
  g.label("Food", [540, 800], [-230, 0], { at: line(2).s });

  // evaporator: the cold coil inside; label sits just below the coil, clear of the pipes
  g.label("Evaporator", [540, 420], [0, 140], { at: line(4).s });

  // coolant: what flows inside the pipes
  g.label("Coolant", [845, 1250], [0, 0], { at: line(4).s });

  // compressor: the humming machine at the bottom
  g.label("Compressor", [540, 1200], [-340, 0], { at: line(7).s });

  // condenser: the black hot coil on the back; label up and right, above the pipe
  g.label("Condenser", [955, 300], [-55, -140], { at: line(8).s });

  // valve: the very narrow tube; label moved left, clear of the motor and the pipes
  g.label("Valve", [300, 1050], [-110, 0], { at: line(10).s });

  // thermostat: the switch inside the fridge; label sits just above it, clear of the evaporator coil
  g.label("Thermostat", [740, 380], [0, -80], { at: line(12).s });
}
