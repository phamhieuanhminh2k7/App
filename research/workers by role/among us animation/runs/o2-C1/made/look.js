module.exports = {
  drawRoom(ctx, room) {
    ctx.save();
    ctx.fillStyle = "#2a3550";
    ctx.fillRect(room.x, room.y, room.w, room.h);
    ctx.strokeStyle = "#8fa3c7";
    ctx.lineWidth = 8;
    ctx.strokeRect(room.x, room.y, room.w, room.h);
    ctx.fillStyle = "#c9d6ef";
    ctx.font = "bold 48px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    ctx.fillText(room.name, room.x + room.w / 2, room.y + 16);
    ctx.restore();
  },

  drawCorridor(ctx, c) {
    ctx.save();
    ctx.fillStyle = "#1d2538";
    ctx.fillRect(c.x, c.y, c.w, c.h);
    ctx.restore();
  },

  drawCrew(ctx, color, phase, facing) {
    const walking = phase > 0;
    const bob = walking ? Math.sin(phase * 12) * 3 : 0;
    const f = facing >= 0 ? 1 : -1;
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(0, 0, 40, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#e8f1ff";
    ctx.beginPath();
    ctx.ellipse(f * 12, -6 + bob, 14, 9, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  },

  drawBody(ctx, color) {
    ctx.save();
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.ellipse(0, 0, 40, 20, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#1a1a1a";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(-12, -8);
    ctx.lineTo(0, 0);
    ctx.lineTo(-12, 8);
    ctx.stroke();
    ctx.restore();
  },

  drawTaskBar(ctx, progress) {
    const p = Math.max(0, Math.min(1, progress));
    ctx.save();
    ctx.fillStyle = "#222";
    ctx.fillRect(-50, -62, 100, 12);
    ctx.fillStyle = "#6be675";
    ctx.fillRect(-50, -62, 100 * p, 12);
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 2;
    ctx.strokeRect(-50, -62, 100, 12);
    ctx.restore();
  },

  drawVotes(ctx, count) {
    ctx.save();
    ctx.fillStyle = "#ff4d4d";
    for (let i = 0; i < count; i++) {
      const x = (i - (count - 1) / 2) * 22;
      ctx.beginPath();
      ctx.arc(x, -66, 7, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  },

  drawLabel(ctx, text, x, y, size) {
    ctx.save();
    ctx.font = "bold " + size + "px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    const w = ctx.measureText(text).width + 40;
    ctx.fillStyle = "rgba(0,0,0,0.7)";
    ctx.fillRect(x - w / 2, y - size * 0.7, w, size * 1.4);
    ctx.fillStyle = "#ffffff";
    ctx.fillText(text, x, y);
    ctx.restore();
  }
};
