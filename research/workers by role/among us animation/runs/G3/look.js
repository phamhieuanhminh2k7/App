module.exports = {
  drawRoom(ctx, room) {
    const { x, y, w, h, name } = room;
    // floor
    ctx.fillStyle = "#2b3a4a";
    ctx.fillRect(x, y, w, h);
    // subtle grid
    ctx.strokeStyle = "rgba(255,255,255,0.05)";
    ctx.lineWidth = 2;
    for (let gx = x + 60; gx < x + w; gx += 60) {
      ctx.beginPath();
      ctx.moveTo(gx, y);
      ctx.lineTo(gx, y + h);
      ctx.stroke();
    }
    for (let gy = y + 60; gy < y + h; gy += 60) {
      ctx.beginPath();
      ctx.moveTo(x, gy);
      ctx.lineTo(x + w, gy);
      ctx.stroke();
    }
    // walls
    ctx.strokeStyle = "#9fb3c8";
    ctx.lineWidth = 10;
    ctx.strokeRect(x + 5, y + 5, w - 10, h - 10);
    // name
    ctx.fillStyle = "#e6eef7";
    ctx.font = "bold 56px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(name, x + w / 2, y + 60);
  },

  drawCorridor(ctx, c) {
    const { x, y, w, h } = c;
    ctx.fillStyle = "#33465a";
    ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = "#7d91a6";
    ctx.lineWidth = 6;
    ctx.strokeRect(x + 3, y + 3, w - 6, h - 6);
  },

  drawCrew(ctx, color, phase, facing) {
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 4 : 0;
    const legSwing = walking ? Math.sin(phase * 12) * 10 : 0;
    const f = facing === -1 ? -1 : 1;

    // legs
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(-14 + legSwing * 0.3, 26 + bob * 0.2, 10, 16, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.ellipse(14 - legSwing * 0.3, 26 - bob * 0.2, 10, 16, 0, 0, Math.PI * 2);
    ctx.fill();

    // body
    ctx.beginPath();
    ctx.arc(0, bob * 0.5, 30, 0, Math.PI * 2);
    ctx.fill();

    // visor, placed on facing side
    ctx.fillStyle = "#c9e6ff";
    ctx.beginPath();
    ctx.ellipse(f * 12, bob * 0.5 - 6, 14, 9, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,0.35)";
    ctx.beginPath();
    ctx.ellipse(f * 10 - 3, bob * 0.5 - 9, 4, 2.5, 0, 0, Math.PI * 2);
    ctx.fill();

    // outline to keep the circle readable against dark floor
    ctx.strokeStyle = "rgba(0,0,0,0.35)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(0, bob * 0.5, 30, 0, Math.PI * 2);
    ctx.stroke();
  },

  drawBody(ctx, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 6, 40, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,0.5)";
    ctx.lineWidth = 3;
    ctx.stroke();
    // bone/x marks on the visor area
    ctx.strokeStyle = "#c9e6ff";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(-22, -4);
    ctx.lineTo(-8, 8);
    ctx.moveTo(-8, -4);
    ctx.lineTo(-22, 8);
    ctx.stroke();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const bw = 120;
    const bh = 16;
    const bx = -bw / 2;
    const by = -70;
    ctx.fillStyle = "rgba(0,0,0,0.6)";
    ctx.fillRect(bx - 3, by - 3, bw + 6, bh + 6);
    ctx.fillStyle = "#3a3a3a";
    ctx.fillRect(bx, by, bw, bh);
    ctx.fillStyle = "#6fe06f";
    ctx.fillRect(bx, by, bw * p, bh);
  },

  drawVotes(ctx, count) {
    const n = Math.max(0, count | 0);
    const spacing = 22;
    const startX = -((n - 1) * spacing) / 2;
    ctx.fillStyle = "#ff4d4d";
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 2;
    for (let i = 0; i < n; i++) {
      const vx = startX + i * spacing;
      const vy = -90;
      ctx.beginPath();
      ctx.arc(vx, vy, 9, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineWidth = Math.max(4, size / 8);
    ctx.strokeStyle = "rgba(0,0,0,0.8)";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
