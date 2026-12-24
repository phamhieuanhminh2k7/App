module.exports = {
  drawRoom(ctx, room) {
    const { x, y, w, h, name } = room;
    // floor
    ctx.fillStyle = "#2b3a4a";
    ctx.fillRect(x, y, w, h);
    // subtle floor grid
    ctx.strokeStyle = "#34465a";
    ctx.lineWidth = 4;
    for (let gx = x + 100; gx < x + w; gx += 100) {
      ctx.beginPath();
      ctx.moveTo(gx, y);
      ctx.lineTo(gx, y + h);
      ctx.stroke();
    }
    for (let gy = y + 100; gy < y + h; gy += 100) {
      ctx.beginPath();
      ctx.moveTo(x, gy);
      ctx.lineTo(x + w, gy);
      ctx.stroke();
    }
    // walls
    ctx.strokeStyle = "#9fb3c8";
    ctx.lineWidth = 12;
    ctx.strokeRect(x + 6, y + 6, w - 12, h - 12);
    // name
    ctx.fillStyle = "#dfe8f1";
    ctx.font = "bold 64px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(name, x + w / 2, y + h / 2 - h * 0.36);
  },

  drawCorridor(ctx, c) {
    const { x, y, w, h } = c;
    ctx.fillStyle = "#222f3d";
    ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = "#7d91a6";
    ctx.lineWidth = 8;
    ctx.strokeRect(x + 4, y + 4, w - 8, h - 8);
  },

  drawCrew(ctx, color, phase, facing) {
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 6 : 0;
    const legSwing = walking ? Math.sin(phase * 12) * 10 : 0;
    // legs
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(-14 + legSwing * 0.3, 26 + bob * 0.5, 12, 16, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(14 - legSwing * 0.3, 26 - bob * 0.5, 12, 16, 0, 0, Math.PI * 2);
    ctx.fill();
    // body
    ctx.beginPath();
    ctx.arc(0, bob * 0.3, 40, 0, Math.PI * 2);
    ctx.fill();
    // visor
    ctx.fillStyle = "#cfe9ff";
    ctx.beginPath();
    ctx.ellipse(facing * 14, -6 + bob * 0.3, 22, 13, 0, 0, Math.PI * 2);
    ctx.fill();
    // visor shine
    ctx.fillStyle = "rgba(255,255,255,0.7)";
    ctx.beginPath();
    ctx.ellipse(facing * 18 - 4, -10 + bob * 0.3, 6, 4, 0, 0, Math.PI * 2);
    ctx.fill();
  },

  drawBody(ctx, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 10, 52, 26, 0, 0, Math.PI * 2);
    ctx.fill();
    // bone-like marks / x-eyes
    ctx.strokeStyle = "#101418";
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(-22, 2);
    ctx.lineTo(-10, 14);
    ctx.moveTo(-10, 2);
    ctx.lineTo(-22, 14);
    ctx.stroke();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const bw = 140;
    const bh = 20;
    const bx = -bw / 2;
    const by = -90;
    ctx.fillStyle = "#101418";
    ctx.fillRect(bx - 4, by - 4, bw + 8, bh + 8);
    ctx.fillStyle = "#3a4a5c";
    ctx.fillRect(bx, by, bw, bh);
    ctx.fillStyle = "#6fe38a";
    ctx.fillRect(bx, by, bw * p, bh);
  },

  drawVotes(ctx, count) {
    for (let i = 0; i < count; i++) {
      const vx = (i - (count - 1) / 2) * 34;
      const vy = -70;
      ctx.fillStyle = "#ffd24a";
      ctx.strokeStyle = "#101418";
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(vx, vy, 12, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineWidth = Math.max(4, size / 8);
    ctx.strokeStyle = "#101418";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
