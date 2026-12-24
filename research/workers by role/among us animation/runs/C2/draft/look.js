module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = '#2a3442';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = '#8fa3b8';
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x + 4, room.y + 4, room.w - 8, room.h - 8);
    ctx.fillStyle = '#c9d6e3';
    ctx.font = 'bold 48px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 50);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = '#1f2834';
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const f = facing === -1 ? -1 : 1;
    const step = phase > 0 ? Math.sin(phase * 10) * 4 : 0;
    // body circle, radius 40
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    // visor, kept inside the circle
    ctx.fillStyle = '#bfe6ff';
    ctx.beginPath();
    ctx.ellipse(f * 12, -8 + step * 0.2, 18, 11, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    // crossed-out eyes
    ctx.strokeStyle = '#1a1a1a';
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(-22, -12); ctx.lineTo(-8, 2);
    ctx.moveTo(-8, -12); ctx.lineTo(-22, 2);
    ctx.moveTo(8, -12); ctx.lineTo(22, 2);
    ctx.moveTo(22, -12); ctx.lineTo(8, 2);
    ctx.stroke();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.save();
    ctx.fillStyle = '#333333';
    ctx.fillRect(-50, -70, 100, 12);
    ctx.fillStyle = '#5be35b';
    ctx.fillRect(-50, -70, 100 * p, 12);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = '#ff4d4d';
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 18;
      ctx.beginPath();
      ctx.arc(x, -62, 6, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = 'bold ' + size + 'px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const w = ctx.measureText(text).width;
    const h = size * 1.4;
    ctx.fillStyle = 'rgba(0,0,0,0.6)';
    ctx.fillRect(x - w / 2 - 14, y - h / 2, w + 28, h);
    ctx.fillStyle = '#ffffff';
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
