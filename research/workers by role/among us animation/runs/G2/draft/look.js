module.exports = {
  drawRoom(ctx, room) {
    const { x, y, w, h, name } = room;
    // floor
    ctx.fillStyle = "#2b3a4a";
    ctx.fillRect(x, y, w, h);
    // subtle floor tiles
    ctx.strokeStyle = "#34465a";
    ctx.lineWidth = 2;
    const step = 80;
    for (let gx = x + step; gx < x + w; gx += step) {
      ctx.beginPath();
      ctx.moveTo(gx, y);
      ctx.lineTo(gx, y + h);
      ctx.stroke();
    }
    for (let gy = y + step; gy < y + h; gy += step) {
      ctx.beginPath();
      ctx.moveTo(x, gy);
      ctx.lineTo(x + w, gy);
      ctx.stroke();
    }
    // walls
    ctx.strokeStyle = "#8fa3b8";
    ctx.lineWidth = 8;
    ctx.strokeRect(x + 4, y + 4, w - 8, h - 8);
    // name
    ctx.fillStyle = "#dfe8f1";
    ctx.font = "bold 40px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(name, x + w / 2, y + h / 2);
  },

  drawCorridor(ctx, c) {
    const { x, y, w, h } = c;
    ctx.fillStyle = "#223040";
    ctx.fillRect(x, y, w, h);
    ctx.strokeStyle = "#3d5268";
    ctx.lineWidth = 4;
    ctx.strokeRect(x + 2, y + 2, w - 4, h - 4);
  },

  drawCrew(ctx, color, phase, facing) {
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 3 : 0;
    const legSwing = walking ? Math.sin(phase * 12) * 10 : 0;
    // body
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, bob, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,0.35)";
    ctx.lineWidth = 3;
    ctx.stroke();
    // visor
    ctx.fillStyle = "#cfe8ff";
    ctx.beginPath();
    ctx.ellipse(facing * 12, bob - 6, 18, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    // backpack-like shape
    ctx.fillStyle = "rgba(0,0,0,0.25)";
    ctx.fillRect(-facing * 40 - (facing > 0 ? 8 : 0), bob - 18, 8, 26);
    // legs
    ctx.strokeStyle = color;
    ctx.lineWidth = 0;
    ctx.fillStyle = color;
    ctx.fillRect(-18 + legSwing * 0.3, 28, 12, 10);
    ctx.fillRect(6 - legSwing * 0.3, 28, 12, 10);
  },

  drawBody(ctx, color) {
    // flat dead body: a half-ellipse shape on the floor
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 10, 46, 20, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,0.4)";
    ctx.lineWidth = 3;
    ctx.stroke();
    // bone-like mark
    ctx.fillStyle = "rgba(0,0,0,0.35)";
    ctx.beginPath();
    ctx.ellipse(-10, 4, 8, 4, 0, 0, Math.PI * 2);
    ctx.fill();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const w = 120;
    const h = 14;
    const x = -w / 2;
    const y = -80;
    ctx.fillStyle = "rgba(0,0,0,0.6)";
    ctx.fillRect(x - 3, y - 3, w + 6, h + 6);
    ctx.fillStyle = "#3a3f47";
    ctx.fillRect(x, y, w, h);
    ctx.fillStyle = "#5ee06a";
    ctx.fillRect(x, y, w * p, h);
  },

  drawVotes(ctx, count) {
    const n = Math.max(0, Math.floor(count));
    const markW = 16;
    const gap = 8;
    const total = n * markW + Math.max(0, n - 1) * gap;
    let x = -total / 2;
    const y = -70;
    ctx.fillStyle = "#ffd54a";
    ctx.strokeStyle = "#7a5a00";
    ctx.lineWidth = 2;
    for (let i = 0; i < n; i++) {
      ctx.beginPath();
      ctx.rect(x, y, markW, markW);
      ctx.fill();
      ctx.stroke();
      x += markW + gap;
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const padX = size * 0.5;
    const padY = size * 0.3;
    const width = ctx.measureText(text).width;
    ctx.fillStyle = "rgba(0,0,0,0.7)";
    ctx.fillRect(x - width / 2 - padX, y - size / 2 - padY, width + padX * 2, size + padY * 2);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
