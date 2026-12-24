module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = '#2a3445';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = '#8fa3bf';
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x + 4, room.y + 4, room.w - 8, room.h - 8);
    ctx.fillStyle = '#c9d6e8';
    ctx.font = 'bold 70px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 20);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = '#1f2736';
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.strokeStyle = '#5d6b82';
    ctx.lineWidth = 6;
    ctx.strokeRect(c.x + 3, c.y + 3, c.w - 6, c.h - 6);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const walking = phase > 0;
    const swing = walking ? Math.sin(phase * 12) * 3 : 0;
    const bob = walking ? Math.abs(Math.sin(phase * 12)) * -3 : 0;
    ctx.strokeStyle = '#111';
    ctx.lineWidth = 3;
    ctx.fillStyle = color;
    // legs
    ctx.fillRect(-12 + swing, 14, 10, 22);
    ctx.fillRect(2 - swing, 14, 10, 22);
    ctx.strokeRect(-12 + swing, 14, 10, 22);
    ctx.strokeRect(2 - swing, 14, 10, 22);
    // body
    ctx.beginPath();
    ctx.arc(0, -4 + bob, 30, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    // visor
    ctx.fillStyle = '#bfe9ff';
    ctx.beginPath();
    ctx.arc(facing * 12, -8 + bob, 11, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.strokeStyle = '#111';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.ellipse(0, 8, 32, 14, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(-14, 2); ctx.lineTo(-6, 10);
    ctx.moveTo(-6, 2); ctx.lineTo(-14, 10);
    ctx.moveTo(6, 2); ctx.lineTo(14, 10);
    ctx.moveTo(14, 2); ctx.lineTo(6, 10);
    ctx.stroke();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    const w = 100, h = 12, x = -50, y = -70;
    ctx.save();
    ctx.fillStyle = '#333';
    ctx.fillRect(x, y, w, h);
    ctx.fillStyle = '#6f6';
    ctx.fillRect(x, y, w * p, h);
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.strokeRect(x, y, w, h);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = '#ffd34d';
    ctx.strokeStyle = '#111';
    ctx.lineWidth = 2;
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 18;
      const y = -64;
      ctx.fillRect(x - 6, y - 6, 12, 12);
      ctx.strokeRect(x - 6, y - 6, 12, 12);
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
