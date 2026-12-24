module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    // floor
    ctx.fillStyle = "#2a3140";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    // subtle grid
    ctx.strokeStyle = "#343c4f";
    ctx.lineWidth = 2;
    const step = 80;
    for (let gx = room.x + step; gx < room.x + room.w; gx += step) {
      ctx.beginPath();
      ctx.moveTo(gx, room.y);
      ctx.lineTo(gx, room.y + room.h);
      ctx.stroke();
    }
    for (let gy = room.y + step; gy < room.y + room.h; gy += step) {
      ctx.beginPath();
      ctx.moveTo(room.x, gy);
      ctx.lineTo(room.x + room.w, gy);
      ctx.stroke();
    }
    // walls
    ctx.strokeStyle = "#8a96ad";
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x + 4, room.y + 4, room.w - 8, room.h - 8);
    // name
    ctx.fillStyle = "#c9d3e6";
    ctx.font = "bold 44px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 60);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = "#1f2633";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.strokeStyle = "#596480";
    ctx.lineWidth = 6;
    ctx.strokeRect(c.x + 3, c.y + 3, c.w - 6, c.h - 6);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 4 : 0;
    const legSwing = walking ? Math.sin(phase * 12) * 10 : 0;
    const dir = facing === -1 ? -1 : 1;

    // legs
    ctx.strokeStyle = color;
    ctx.lineWidth = 9;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(-10, 18 + bob);
    ctx.lineTo(-10 + legSwing, 32);
    ctx.moveTo(10, 18 + bob);
    ctx.lineTo(10 - legSwing, 32);
    ctx.stroke();

    // body
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, bob, 26, 0, Math.PI * 2);
    ctx.fill();

    // visor
    ctx.fillStyle = "#cfe8ff";
    ctx.beginPath();
    ctx.ellipse(8 * dir, -6 + bob, 13, 9, 0, 0, Math.PI * 2);
    ctx.fill();

    // outline
    ctx.strokeStyle = "#111827";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(0, bob, 26, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 10, 34, 16, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#111827";
    ctx.lineWidth = 3;
    ctx.stroke();
    // X eyes
    ctx.strokeStyle = "#111827";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(-18, 4); ctx.lineTo(-10, 12);
    ctx.moveTo(-10, 4); ctx.lineTo(-18, 12);
    ctx.moveTo(6, 4); ctx.lineTo(14, 12);
    ctx.moveTo(14, 4); ctx.lineTo(6, 12);
    ctx.stroke();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const w = 100, h = 14, x = -50, y = -70;
    ctx.save();
    ctx.fillStyle = "#111827";
    ctx.fillRect(x - 3, y - 3, w + 6, h + 6);
    ctx.fillStyle = "#3a4256";
    ctx.fillRect(x, y, w, h);
    ctx.fillStyle = "#6ee7a0";
    ctx.fillRect(x, y, w * p, h);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = "#f5d142";
    ctx.strokeStyle = "#111827";
    ctx.lineWidth = 2;
    for (let i = 0; i < count; i++) {
      const x = -(count - 1) * 12 + i * 24;
      const y = -62;
      ctx.beginPath();
      ctx.arc(x, y, 9, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
    ctx.restore();
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const padX = size * 0.4;
    const w = ctx.measureText(text).width + padX * 2;
    const h = size * 1.4;
    ctx.fillStyle = "rgba(10, 12, 20, 0.85)";
    ctx.fillRect(x - w / 2, y - h / 2, w, h);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
