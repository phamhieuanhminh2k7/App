module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = "#2a2f3d";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = "#8fa3c0";
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x, room.y, room.w, room.h);
    ctx.fillStyle = "#c8d4e6";
    ctx.font = "bold 48px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + room.h / 2);
    ctx.restore();
  },
  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = "#1c2130";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },
  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const bob = phase > 0 ? Math.sin(phase * 10) * 4 : 0;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, bob, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#cfe8ff";
    ctx.beginPath();
    ctx.ellipse(facing * 16, bob - 8, 16, 11, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },
  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 10, 44, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#1c2130";
    ctx.beginPath();
    ctx.ellipse(-10, 4, 12, 8, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },
  drawTaskBar(ctx, progress) {
    ctx.save();
    const w = 120, h = 16, y = -70;
    ctx.fillStyle = "#333";
    ctx.fillRect(-w / 2, y, w, h);
    ctx.fillStyle = "#6f6";
    ctx.fillRect(-w / 2, y, w * Math.max(0, Math.min(1, progress)), h);
    ctx.restore();
  },
  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = "#ff4d4d";
    for (let i = 0; i < count; i++) {
      ctx.beginPath();
      ctx.arc(-(count - 1) * 12 + i * 24, -62, 7, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  },
  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
