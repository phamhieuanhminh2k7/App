module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = '#3b4663';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = '#2f3952';
    ctx.lineWidth = 3;
    for (let gx = room.x + 100; gx < room.x + room.w; gx += 100) {
      ctx.beginPath();
      ctx.moveTo(gx, room.y);
      ctx.lineTo(gx, room.y + room.h);
      ctx.stroke();
    }
    ctx.strokeStyle = '#9aa8c7';
    ctx.lineWidth = 12;
    ctx.strokeRect(room.x + 6, room.y + 6, room.w - 12, room.h - 12);
    if (room.id === 'mess') {
      ctx.fillStyle = '#6b5a48';
      ctx.beginPath();
      ctx.arc(room.x + room.w / 2, room.y + 250, 70, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.fillStyle = '#e8eefc';
    ctx.font = 'bold 54px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 52);
    ctx.restore();
  },
  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = '#4a5470';
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },
  drawCrew(ctx, color, phase, facing) {
    const f = facing === -1 ? -1 : 1;
    const step = phase > 0 ? Math.sin(phase * 14) * 4 : 0;
    ctx.save();
    ctx.scale(f, 1);
    ctx.fillStyle = color;
    ctx.strokeStyle = '#111522';
    ctx.lineWidth = 4;
    ctx.fillRect(-19, 18, 14, 13 + Math.min(0, step));
    ctx.fillRect(5, 18, 14, 13 + Math.min(0, -step));
    ctx.fillRect(-33, -12, 12, 26);
    ctx.strokeRect(-33, -12, 12, 26);
    ctx.beginPath();
    ctx.ellipse(0, -4, 25, 31, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#bfefff';
    ctx.beginPath();
    ctx.ellipse(12, -13, 17, 10, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.restore();
  },
  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.strokeStyle = '#111522';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.ellipse(0, 10, 34, 18, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(-12, -24);
    ctx.lineTo(12, 0);
    ctx.moveTo(12, -24);
    ctx.lineTo(-12, 0);
    ctx.stroke();
    ctx.restore();
  },
  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.save();
    ctx.fillStyle = '#111522';
    ctx.fillRect(-70, -88, 140, 26);
    ctx.fillStyle = '#55e66b';
    ctx.fillRect(-65, -83, 130 * p, 16);
    ctx.restore();
  },
  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = '#ffffff';
    ctx.strokeStyle = '#111522';
    ctx.lineWidth = 4;
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 34;
      ctx.beginPath();
      ctx.arc(x, -68, 13, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
    }
    ctx.restore();
  },
  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = 'bold ' + size + 'px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineJoin = 'round';
    ctx.lineWidth = size * 0.18;
    ctx.strokeStyle = '#000000';
    ctx.strokeText(text, x, y, 1040);
    ctx.fillStyle = '#ffffff';
    ctx.fillText(text, x, y, 1040);
    ctx.restore();
  }
};
