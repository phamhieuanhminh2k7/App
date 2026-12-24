module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = '#2b3a5c';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = '#9db4dd';
    ctx.lineWidth = 10;
    ctx.strokeRect(room.x + 5, room.y + 5, room.w - 10, room.h - 10);
    ctx.fillStyle = '#dfe8ff';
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
    ctx.scale(facing, 1);
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    const wob = phase > 0 ? Math.sin(phase * 10) * 3 : 0;
    ctx.fillStyle = '#cfefff';
    ctx.beginPath();
    ctx.ellipse(12, -8 + wob, 16, 11, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },
  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 40, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#334466';
    ctx.beginPath();
    ctx.ellipse(-8, -6, 8, 6, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },
  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.save();
    ctx.fillStyle = '#000000';
    ctx.fillRect(-62, -78, 124, 16);
    ctx.fillStyle = '#6cff8a';
    ctx.fillRect(-60, -76, 120 * p, 12);
    ctx.restore();
  },
  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = '#ffdd55';
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 20;
      ctx.beginPath();
      ctx.moveTo(x, -60);
      ctx.lineTo(x - 7, -48);
      ctx.lineTo(x + 7, -48);
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  },
  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = 'bold ' + size + 'px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineWidth = Math.max(2, size / 10);
    ctx.strokeStyle = '#000000';
    ctx.fillStyle = '#ffffff';
    ctx.strokeText(text, x, y);
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
