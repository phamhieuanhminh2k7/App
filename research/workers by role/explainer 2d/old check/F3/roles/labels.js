function draw(g, t) {}

function drawTop(g, t) {
  const L = (word, x, y, a, b) => {
    if (during(t, a, b)) g.text(word, x, y, { size: 60, color: "#3b4650", plate: "#ffffff" });
  };
  L("Tank", 135, 460, 0.3, 2.6);
  L("Bowl", 125, 880, 0.3, 2.6);
  L("Handle", 750, 255, 0.3, 2.6);
  L("Float", 560, 256, 0.3, 2.6);
  L("Trap", 480, 1270, 8.8, 11.4);
  L("Flap", 115, 658, 11.8, 13.9);
}
