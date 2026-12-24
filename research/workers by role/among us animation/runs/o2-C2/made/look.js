module.exports = {
  drawRoom(ctx, room) {
    ctx.fillStyle = '#2b3a55';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = '#9fb3d1';
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x + 4, room.y + 4, room.w - 8, room.h - 8);
    ctx.fillStyle = '#c9d6ea';
    ctx.font = 'bold 40px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 16);
  },

  drawCorridor(ctx, c) {
    ctx.fillStyle = '#1d2638';
    ctx.fillRect(c.x, c.y, c.w, c.h);
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    const bob = phase > 0 ? Math.sin(phase * 10) * 2 : 0;
    ctx.beginPath();
    ctx.ellipse(facing * 10, -8 + bob, 13, 9, 0, 0, Math.PI * 2);
    ctx.fillStyle = '#e8f4ff';
    ctx.fill();
  },

  drawBody(ctx, color) {
    ctx.beginPath();
    ctx.ellipse(0, 0, 40, 18, 0, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    ctx.lineWidth = 3;
    ctx.strokeStyle = '#000000';
    ctx.stroke();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.fillStyle = '#333333';
    ctx.fillRect(-40, -64, 80, 10);
    ctx.fillStyle = '#66ff66';
    ctx.fillRect(-40, -64, 80 * p, 10);
    ctx.lineWidth = 2;
    ctx.strokeStyle = '#ffffff';
    ctx.strokeRect(-40, -64, 80, 10);
  },

  drawVotes(ctx, count) {
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 16;
      ctx.fillStyle = '#ff4444';
      ctx.fillRect(x - 6, -86, 12, 12);
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = 'bold ' + size + 'px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    const w = ctx.measureText(text).width;
    ctx.fillStyle = 'rgba(0,0,0,0.6)';
    ctx.fillRect(x - w / 2 - 16, y - size * 0.6, w + 32, size * 1.2);
    ctx.fillStyle = '#ffffff';
    ctx.fillText(text, x, y);
  }
};
