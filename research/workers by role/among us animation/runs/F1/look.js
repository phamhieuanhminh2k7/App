module.exports = {
  drawRoom(ctx, room) {
    const { x, y, w, h, name } = room;
    // floor
    ctx.fillStyle = "#2a3140";
    ctx.fillRect(x, y, w, h);
    // grid lines for texture
    ctx.strokeStyle = "#343c4e";
    ctx.lineWidth = 2;
    for (let gx = x + 60; gx < x + w; gx += 120) {
      ctx.beginPath();
      ctx.moveTo(gx, y);
      ctx.lineTo(gx, y + h);
      ctx.stroke();
    }
    for (let gy = y + 60; gy < y + h; gy += 120) {
      ctx.beginPath();
      ctx.moveTo(x, gy);
      ctx.lineTo(x + w, gy);
      ctx.stroke();
    }
    // walls
    ctx.strokeStyle = "#9aa6bf";
    ctx.lineWidth = 12;
    ctx.strokeRect(x + 6, y + 6, w - 12, h - 12);
    // name
    ctx.fillStyle = "#e6ecf7";
    ctx.font = "bold 44px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(name, x + w / 2, y + 60);
  },

  drawCorridor(ctx, c) {
    const { x, y, w, h } = c;
    ctx.fillStyle = "#222836";
    ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = "#3d4658";
    ctx.lineWidth = 6;
    ctx.strokeRect(x + 3, y + 3, w - 6, h - 6);
  },

  drawCrew(ctx, color, phase, facing) {
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 4 : 0;
    const legSwing = walking ? Math.sin(phase * 12) * 10 : 0;
    // body
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, bob, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.lineWidth = 4;
    ctx.strokeStyle = "rgba(0,0,0,0.45)";
    ctx.stroke();
    // visor
    ctx.fillStyle = "#bfe6ff";
    ctx.beginPath();
    ctx.ellipse(facing * 14, bob - 8, 18, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    // shine on visor
    ctx.fillStyle = "rgba(255,255,255,0.7)";
    ctx.beginPath();
    ctx.ellipse(facing * 18, bob - 12, 5, 3, 0, 0, Math.PI * 2);
    ctx.fill();
    // legs
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(-14 + legSwing * 0.3, 36 + bob * 0.2, 8, 6, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(14 - legSwing * 0.3, 36 + bob * 0.2, 8, 6, 0, 0, Math.PI * 2);
    ctx.fill();
  },

  drawBody(ctx, color) {
    // flat, lying body: a dimmed oval with a small visor cross
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 46, 26, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,0.5)";
    ctx.lineWidth = 4;
    ctx.stroke();
    ctx.strokeStyle = "rgba(0,0,0,0.6)";
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(-18, -8);
    ctx.lineTo(-6, 6);
    ctx.moveTo(-6, -8);
    ctx.lineTo(-18, 6);
    ctx.stroke();
    ctx.fillStyle = "rgba(0,0,0,0.35)";
    ctx.beginPath();
    ctx.ellipse(10, 0, 14, 9, 0, 0, Math.PI * 2);
    ctx.fill();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const bw = 120;
    const bh = 14;
    const by = -72;
    ctx.fillStyle = "rgba(0,0,0,0.6)";
    ctx.fillRect(-bw / 2 - 3, by - 3, bw + 6, bh + 6);
    ctx.fillStyle = "#3a4256";
    ctx.fillRect(-bw / 2, by, bw, bh);
    ctx.fillStyle = "#6fe07a";
    ctx.fillRect(-bw / 2, by, bw * p, bh);
  },

  drawVotes(ctx, count) {
    const n = Math.max(0, Math.floor(count));
    const spacing = 26;
    const startX = -((n - 1) * spacing) / 2;
    for (let i = 0; i < n; i++) {
      const vx = startX + i * spacing;
      const vy = -62;
      ctx.fillStyle = "#ffd54a";
      ctx.strokeStyle = "#3a2c00";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.arc(vx, vy, 10, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const padX = 24;
    const w = ctx.measureText(text).width + padX * 2;
    const h = size * 1.6;
    ctx.fillStyle = "rgba(10,14,22,0.85)";
    ctx.fillRect(x - w / 2, y - h / 2, w, h);
    ctx.strokeStyle = "#e6ecf7";
    ctx.lineWidth = 3;
    ctx.strokeRect(x - w / 2, y - h / 2, w, h);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
