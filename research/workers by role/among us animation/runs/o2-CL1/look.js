module.exports = {
  drawRoom(ctx, room) {
    ctx.fillStyle = "#2a2f3a";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = "#8fa3bf";
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x, room.y, room.w, room.h);
    ctx.fillStyle = "#c9d6e8";
    ctx.font = "bold 40px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 16);
  },
  drawCorridor(ctx, c) {
    ctx.fillStyle = "#1c2029";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.strokeStyle = "#5d6b80";
    ctx.lineWidth = 4;
    ctx.strokeRect(c.x, c.y, c.w, c.h);
  },
  drawCrew(ctx, color, phase, facing) {
    const bob = phase > 0 ? Math.sin(phase * 12) * 6 : 0;
    const f = facing < 0 ? -1 : 1;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#e8f4ff";
    ctx.beginPath();
    ctx.ellipse(f * 14, -8 + bob, 14, 10, 0, 0, Math.PI * 2);
    ctx.fill();
  },
  drawBody(ctx, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 40, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#e8f4ff";
    ctx.beginPath();
    ctx.moveTo(-20, -4);
    ctx.lineTo(-6, -4);
    ctx.lineTo(-10, 6);
    ctx.closePath();
    ctx.fill();
  },
  drawTaskBar(ctx, progress) {
    const w = 120, h = 14;
    ctx.fillStyle = "#333";
    ctx.fillRect(-w / 2, -70, w, h);
    ctx.fillStyle = "#6f6";
    ctx.fillRect(-w / 2, -70, w * Math.max(0, Math.min(1, progress)), h);
  },
  drawVotes(ctx, count) {
    ctx.fillStyle = "#ff5a5a";
    for (let i = 0; i < count; i++) {
      ctx.beginPath();
      ctx.arc(-(count - 1) * 12 + i * 24, -62, 7, 0, Math.PI * 2);
      ctx.fill();
    }
  },
  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
