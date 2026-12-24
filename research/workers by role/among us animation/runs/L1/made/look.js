module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = '#26324d';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.lineWidth = 8;
    ctx.strokeStyle = '#8fa6c9';
    ctx.strokeRect(room.x + 4, room.y + 4, room.w - 8, room.h - 8);
    ctx.fillStyle = '#c9d6ea';
    ctx.font = 'bold 56px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(room.name, room.x + room.w / 2, room.y + room.h / 2);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = '#1d2740';
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const walking = phase > 0;
    const s = walking ? Math.sin(phase * 12) : 0;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#d6f1ff';
    ctx.beginPath();
    ctx.ellipse(facing * 14, -8, 18, 12, 0, 0, Math.PI * 2);
    ctx.fill();
    if (walking) {
      ctx.fillStyle = 'rgba(0,0,0,0.35)';
      ctx.beginPath();
      ctx.ellipse(-10 + 6 * s, 22, 6, 4, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(10 - 6 * s, 22, 6, 4, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 40, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#1a1a1a';
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.strokeStyle = '#e6f7ff';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(-18, -8);
    ctx.lineTo(-6, 4);
    ctx.moveTo(-6, -8);
    ctx.lineTo(-18, 4);
    ctx.stroke();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    ctx.save();
    const p = Math.max(0, Math.min(1, progress));
    ctx.fillStyle = 'rgba(0,0,0,0.6)';
    ctx.fillRect(-50, -72, 100, 14);
    ctx.fillStyle = '#5cff8a';
    ctx.fillRect(-50, -72, 100 * p, 14);
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.strokeRect(-50, -72, 100, 14);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 22;
      ctx.beginPath();
      ctx.arc(x, -62, 8, 0, Math.PI * 2);
      ctx.fillStyle = '#ffd23f';
      ctx.fill();
      ctx.strokeStyle = '#000000';
      ctx.lineWidth = 2;
      ctx.stroke();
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
