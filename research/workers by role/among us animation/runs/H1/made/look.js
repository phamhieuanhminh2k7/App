module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = "#2b3a4a";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = "#9fb3c8";
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x + 4, room.y + 4, room.w - 8, room.h - 8);
    ctx.fillStyle = "#e6edf3";
    ctx.font = "bold 40px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 16);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = "#1d2a36";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    ctx.save();
    const step = phase > 0 ? Math.sin(phase * 8) : 0;
    const bob = step * 3;
    // body, fits radius 40
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    // visor on the facing side
    ctx.beginPath();
    ctx.ellipse(facing * 12, -6 + bob * 0.2, 20, 12, 0, 0, Math.PI * 2);
    ctx.fillStyle = "#cfe8ff";
    ctx.fill();
    // small backpack-like highlight that moves with the walk
    ctx.beginPath();
    ctx.ellipse(-facing * 14, 12 + bob * 0.3, 8, 6, 0, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(0,0,0,0.25)";
    ctx.fill();
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.beginPath();
    ctx.ellipse(0, 0, 36, 20, 0, 0, Math.PI * 2);
    ctx.fillStyle = color;
    ctx.fill();
    // cross-out marks
    ctx.strokeStyle = "#1a1a1a";
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(-16, -8);
    ctx.lineTo(-4, 4);
    ctx.moveTo(-4, -8);
    ctx.lineTo(-16, 4);
    ctx.stroke();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.save();
    ctx.fillStyle = "#333333";
    ctx.fillRect(-50, -70, 100, 12);
    ctx.fillStyle = "#6be675";
    ctx.fillRect(-50, -70, 100 * p, 12);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    const startX = -((count - 1) * 8);
    for (let i = 0; i < count; i++) {
      ctx.beginPath();
      ctx.arc(startX + i * 16, -62, 6, 0, Math.PI * 2);
      ctx.fillStyle = "#ff4d4d";
      ctx.fill();
    }
    ctx.restore();
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.lineWidth = Math.max(2, size / 12);
    ctx.strokeStyle = "#000000";
    ctx.fillStyle = "#ffffff";
    ctx.strokeText(text, x, y);
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
