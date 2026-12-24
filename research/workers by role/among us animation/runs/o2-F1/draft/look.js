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
    ctx.lineWidth = 8;
    ctx.strokeRect(x + 4, y + 4, w - 8, h - 8);
    // name
    ctx.fillStyle = "#e6eef7";
    ctx.font = "bold 44px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(name, x + w / 2, y + 60);
  },

  drawCorridor(ctx, c) {
    const { x, y, w, h } = c;
    ctx.fillStyle = "#222f3d";
    ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = "#6f8396";
    ctx.lineWidth = 6;
    ctx.strokeRect(x + 3, y + 3, w - 6, h - 6);
  },

  drawCrew(ctx, color, phase, facing) {
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 10) * 4 : 0;
    const legSwing = walking ? Math.sin(phase * 10) * 8 : 0;
    // body circle (radius 40)
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, bob, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,0.35)";
    ctx.lineWidth = 4;
    ctx.stroke();
    // visor
    ctx.fillStyle = "#cfe8ff";
    ctx.beginPath();
    const vx = facing >= 0 ? 10 : -10;
    ctx.ellipse(vx, bob - 8, 20, 13, 0, 0, Math.PI * 2);
    ctx.fill();
    // legs
    ctx.strokeStyle = color;
    ctx.lineWidth = 8;
    ctx.beginPath();
    ctx.moveTo(-12, 30 + bob * 0.5);
    ctx.lineTo(-12 + legSwing * 0.3, 44);
    ctx.moveTo(12, 30 + bob * 0.5);
    ctx.lineTo(12 - legSwing * 0.3, 44);
    ctx.stroke();
  },

  drawBody(ctx, color) {
    // flat, lying body: an ellipse fitting radius 40
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 10, 40, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,0.4)";
    ctx.lineWidth = 4;
    ctx.stroke();
    // a small cross mark on the body
    ctx.strokeStyle = "#7a1212";
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(-14, 2);
    ctx.lineTo(10, 18);
    ctx.moveTo(10, 2);
    ctx.lineTo(-14, 18);
    ctx.stroke();
  },

  drawTaskBar(ctx, progress) {
    // origin is the crew member; bar sits above the head, within 120 of centre
    const p = Math.max(0, Math.min(1, progress));
    const w = 120, h = 16, x = -w / 2, y = -78;
    ctx.fillStyle = "rgba(0,0,0,0.6)";
    ctx.fillRect(x - 2, y - 2, w + 4, h + 4);
    ctx.fillStyle = "#3ddc84";
    ctx.fillRect(x, y, w * p, h);
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 2;
    ctx.strokeRect(x, y, w, h);
  },

  drawVotes(ctx, count) {
    // origin is the voted crew member; vote marks above him
    const n = Math.max(0, Math.floor(count));
    const spacing = 22;
    const startX = -((n - 1) * spacing) / 2;
    for (let i = 0; i < n; i++) {
      const cx = startX + i * spacing;
      const cy = -92;
      ctx.fillStyle = "#ff4d4d";
      ctx.beginPath();
      ctx.arc(cx, cy, 8, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 2;
      ctx.stroke();
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const padX = size * 0.5;
    const width = ctx.measureText(text).width;
    const boxH = size * 1.5;
    ctx.fillStyle = "rgba(0,0,0,0.7)";
    ctx.fillRect(x - width / 2 - padX, y - boxH / 2, width + padX * 2, boxH);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
