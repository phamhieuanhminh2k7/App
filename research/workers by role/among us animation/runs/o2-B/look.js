module.exports = {
  drawRoom(ctx, room) {
    ctx.fillStyle = '#243049';
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.lineWidth = 10;
    ctx.strokeStyle = '#7d93b8';
    ctx.strokeRect(room.x + 5, room.y + 5, room.w - 10, room.h - 10);
    ctx.fillStyle = '#c9d6ea';
    ctx.font = 'bold 44px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 40);
  },
  drawCorridor(ctx, c) {
    ctx.fillStyle = '#161e2e';
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.lineWidth = 4;
    ctx.strokeStyle = '#4a5f80';
    ctx.strokeRect(c.x + 2, c.y + 2, c.w - 4, c.h - 4);
  },
  drawCrew(ctx, color, phase, facing) {
    const bob = phase > 0 ? Math.sin(phase * 10) * 4 : 0;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#cfe3ff';
    ctx.beginPath();
    ctx.ellipse(facing * 14, -6 + bob, 16, 10, 0, 0, Math.PI * 2);
    ctx.fill();
  },
  drawBody(ctx, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 8, 38, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#1a1a1a';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(-20, 0);
    ctx.lineTo(-8, 14);
    ctx.moveTo(-8, 0);
    ctx.lineTo(-20, 14);
    ctx.stroke();
  },
  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.fillStyle = '#000000';
    ctx.fillRect(-50, -64, 100, 12);
    ctx.fillStyle = '#66ff66';
    ctx.fillRect(-50, -64, 100 * p, 12);
  },
  drawVotes(ctx, count) {
    for (let i = 0; i < count; i++) {
      ctx.fillStyle = '#ffd54a';
      ctx.fillRect(-30 + i * 16, -90, 10, 18);
    }
  },
  drawLabel(ctx, text, x, y, size) {
    ctx.font = 'bold ' + size + 'px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.lineWidth = Math.max(2, size / 8);
    ctx.strokeStyle = '#000000';
    ctx.strokeText(text, x, y);
    ctx.fillStyle = '#ffffff';
    ctx.fillText(text, x, y);
  }
};
