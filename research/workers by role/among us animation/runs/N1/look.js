module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = '#26324a';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = '#9fb4d9';
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x + 4, room.y + 4, room.w - 8, room.h - 8);
    ctx.fillStyle = '#d6e4ff';
    ctx.font = 'bold 60px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(room.name, room.x + room.w / 2, room.y + room.h / 2);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = '#1c2438';
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const walking = phase > 0;
    const step = walking ? Math.sin(phase * 10) : 0;
    const f = facing < 0 ? -1 : 1;

    // legs (kept inside radius 40)
    ctx.fillStyle = color;
    ctx.strokeStyle = '#111';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(-12 + step * 5, 24, 9, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(12 - step * 5, 24, 9, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // body
    ctx.beginPath();
    ctx.arc(0, 0, 38, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.strokeStyle = '#111';
    ctx.lineWidth = 4;
    ctx.stroke();

    // visor on the facing side
    ctx.fillStyle = '#a8d8ff';
    ctx.fillRect(f > 0 ? 2 : -24, -18, 22, 16);
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(0, 0, 40, 22, 0, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.strokeStyle = '#111';
    ctx.lineWidth = 4;
    ctx.stroke();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.save();
    ctx.fillStyle = '#333333';
    ctx.fillRect(-40, -62, 80, 10);
    ctx.fillStyle = '#66ff66';
    ctx.fillRect(-40, -62, 80 * p, 10);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = '#ff4d4d';
    for (let i = 0; i < count; i++) {
      const x = -((count - 1) * 8) + i * 16;
      ctx.fillRect(x - 5, -58, 10, 10);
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
