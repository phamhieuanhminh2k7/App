module.exports = {
  drawRoom(ctx, room) {
    ctx.fillStyle = "#2b3a55";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = "#9fb3d1";
    ctx.lineWidth = 12;
    ctx.strokeRect(room.x + 6, room.y + 6, room.w - 12, room.h - 12);
    ctx.fillStyle = "#e6eefc";
    ctx.font = "bold 48px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + room.h / 2);
  },

  drawCorridor(ctx, c) {
    ctx.fillStyle = "#34465f";
    ctx.fillRect(c.x, c.y, c.w, c.h);
  },

  drawCrew(ctx, color, phase, facing) {
    const lx = phase > 0 ? Math.sin(phase * 10) * 6 : 0;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(0,0,0,0.25)";
    ctx.fillRect(-16 + lx, 18, 10, 14);
    ctx.fillRect(6 - lx, 18, 10, 14);
    ctx.fillStyle = "#cfe8ff";
    ctx.beginPath();
    ctx.ellipse(facing * 12, -8, 18, 12, 0, 0, Math.PI * 2);
    ctx.fill();
  },

  drawBody(ctx, color) {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 40, 22, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#101820";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(-18, -10); ctx.lineTo(-8, 0);
    ctx.moveTo(-8, -10); ctx.lineTo(-18, 0);
    ctx.moveTo(8, -10); ctx.lineTo(18, 0);
    ctx.moveTo(18, -10); ctx.lineTo(8, 0);
    ctx.stroke();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.fillStyle = "#222222";
    ctx.fillRect(-50, -72, 100, 14);
    ctx.fillStyle = "#5cff7a";
    ctx.fillRect(-50, -72, 100 * p, 14);
  },

  drawVotes(ctx, count) {
    ctx.fillStyle = "#ff4444";
    for (let i = 0; i < count; i++) {
      const x = -((count - 1) * 14) + i * 28;
      ctx.beginPath();
      ctx.arc(x, -60, 8, 0, Math.PI * 2);
      ctx.fill();
    }
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineWidth = size / 6;
    ctx.strokeStyle = "#000000";
    ctx.strokeText(text, x, y);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
  }
};
