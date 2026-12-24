function disc(ctx, x, y, r, fill) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fillStyle = fill;
  ctx.fill();
}

module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = '#39475c';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = '#a9bbd6';
    ctx.lineWidth = 10;
    ctx.strokeRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = '#46566f';
    ctx.lineWidth = 4;
    ctx.strokeRect(room.x + 24, room.y + 24, room.w - 48, room.h - 48);
    ctx.fillStyle = '#dce6f5';
    ctx.font = 'bold 56px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 70);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = '#2f3a4c';
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const step = phase > 0 ? Math.sin(phase * 14) * 2 : 0;
    disc(ctx, -13, 27 + step, 8, '#1b1f2a');
    disc(ctx, 13, 27 - step, 8, '#1b1f2a');
    disc(ctx, 0, 0, 31, color);
    ctx.strokeStyle = '#10131a';
    ctx.lineWidth = 4;
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, -31);
    ctx.lineTo(-facing * 5, -36);
    ctx.stroke();
    disc(ctx, -facing * 5, -34, 5, color);
    disc(ctx, facing * 5, -7, 8, '#ffffff');
    disc(ctx, facing * 21, -7, 7, '#ffffff');
    disc(ctx, facing * 7, -7, 3, '#10131a');
    disc(ctx, facing * 22, -7, 3, '#10131a');
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = 'rgba(0,0,0,0.35)';
    ctx.fillRect(-36, 8, 72, 16);
    ctx.beginPath();
    ctx.moveTo(-34, 14);
    ctx.quadraticCurveTo(-30, -20, 0, -18);
    ctx.quadraticCurveTo(32, -16, 34, 14);
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.beginPath();
    for (const ex of [-11, 11]) {
      ctx.moveTo(ex - 5, -7);
      ctx.lineTo(ex + 5, 3);
      ctx.moveTo(ex + 5, -7);
      ctx.lineTo(ex - 5, 3);
    }
    ctx.stroke();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    ctx.save();
    const p = Math.max(0, Math.min(1, progress));
    ctx.fillStyle = '#10131a';
    ctx.fillRect(-66, -86, 132, 28);
    ctx.fillStyle = '#5be37a';
    ctx.fillRect(-60, -80, 120 * p, 16);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 34;
      disc(ctx, x, -68, 14, '#ffffff');
      ctx.strokeStyle = '#10131a';
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(x - 7, -68);
      ctx.lineTo(x - 2, -62);
      ctx.lineTo(x + 8, -74);
      ctx.stroke();
    }
    ctx.restore();
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = 'bold ' + size + 'px monospace';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const w = Math.min(1060, text.length * size * 0.6 + 30);
    ctx.fillStyle = 'rgba(10,12,20,0.85)';
    ctx.fillRect(x - w / 2, y - size * 0.7, w, size * 1.4);
    ctx.fillStyle = '#ffffff';
    ctx.fillText(text, x, y, 1040);
    ctx.restore();
  }
};
