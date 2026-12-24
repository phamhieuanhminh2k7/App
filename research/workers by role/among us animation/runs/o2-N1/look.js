module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = '#c9d3dc';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.lineWidth = 10;
    ctx.strokeStyle = '#4a5664';
    ctx.strokeRect(room.x + 5, room.y + 5, room.w - 10, room.h - 10);
    ctx.fillStyle = '#4a5664';
    ctx.font = 'bold 32px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 16);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = '#b4c0cb';
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    const f = facing < 0 ? -1 : 1;
    const s = phase > 0 ? Math.sin(phase * 10) : 0;
    ctx.save();
    // body
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    // legs (kept inside radius 40)
    ctx.fillStyle = 'rgba(0,0,0,0.35)';
    ctx.beginPath();
    ctx.arc(-10, 22 + s * 3, 6, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.arc(10, 22 - s * 3, 6, 0, Math.PI * 2);
    ctx.fill();
    // visor
    ctx.fillStyle = '#e8f4ff';
    ctx.beginPath();
    ctx.ellipse(f * 12, -6, 10, 7, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 40, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = 'rgba(0,0,0,0.35)';
    ctx.beginPath();
    ctx.ellipse(-8, -2, 6, 4, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const w = 100, h = 12, x = -50, y = -70;
    ctx.save();
    ctx.fillStyle = '#333333';
    ctx.fillRect(x, y, w, h);
    ctx.fillStyle = '#7cfc7c';
    ctx.fillRect(x, y, w * p, h);
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 3;
    ctx.strokeRect(x, y, w, h);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = '#ff3b3b';
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 22;
      ctx.beginPath();
      ctx.arc(x, -100, 8, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = 'bold ' + size + 'px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineWidth = Math.max(4, size / 8);
    ctx.strokeStyle = '#000000';
    ctx.strokeText(text, x, y);
    ctx.fillStyle = '#ffffff';
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
